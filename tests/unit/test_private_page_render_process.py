"""Bounded renderer admission and lifecycle tests with a synthetic process."""

import hashlib
import subprocess
from pathlib import Path
from time import monotonic

import pytest

from slaif_raggedized_helper import private_page_render_process as render

PDF = b"%PDF-1.4 synthetic input"
TOOL = b"synthetic executable bytes"
PIN = hashlib.sha256(TOOL).hexdigest()
MATERIAL = b"synthetic stdout material" * 2
REFUSAL = "^private page render unavailable$"


@pytest.fixture
def executable(tmp_path, monkeypatch):
    path = tmp_path / "synthetic-tool"
    path.write_bytes(TOOL)
    path.chmod(0o500)
    monkeypatch.setattr(render, "_TOOL", str(path))
    return path


def _render(**options):
    args = dict(pdf=PDF, page=2, tool_sha256=PIN, end=monotonic() + 10.0)
    return render.render_page_bytes(**(args | options))


def _unexpected(*args, **kwargs):
    pytest.fail("operation started before admission")


class Finished:
    def __init__(self, status=0):
        self.status = status

    def wait(self, *, timeout):
        assert timeout > 0
        return self.status

    def poll(self):
        return self.status


def test_exact_verified_executable_pdf_and_fixed_argv(executable, monkeypatch):
    directories = []

    def launch(argv, *, cwd, env, stdin, stdout, stderr, close_fds):
        directories.append(cwd)
        assert cwd.stat().st_mode & 0o777 == 0o700
        assert env == {} and close_fds
        assert stdin == stderr == subprocess.DEVNULL
        assert argv == [
            "/usr/bin/prlimit", "--as=268435456", "--cpu=5", "--nofile=32",
            f"--fsize={render._MAX_PNG_BYTES}", "--core=0", "--",
            "/usr/bin/bwrap", "--unshare-user", "--unshare-pid", "--unshare-net",
            "--unshare-ipc", "--unshare-uts", "--disable-userns", "--cap-drop", "ALL",
            "--die-with-parent", "--new-session", "--clearenv", "--setenv", "LANG", "C",
            "--setenv", "HOME", "/tmp", "--setenv", "XDG_CACHE_HOME", "/tmp",
            "--ro-bind", str(cwd / "pdftoppm"), "/pdftoppm",
            "--ro-bind", str(cwd / "input.pdf"), "/input.pdf",
            "--ro-bind", "/usr/lib/x86_64-linux-gnu", "/usr/lib/x86_64-linux-gnu",
            "--ro-bind", "/usr/lib64", "/usr/lib64",
            "--ro-bind", "/etc/fonts", "/etc/fonts",
            "--ro-bind", "/usr/share/fonts", "/usr/share/fonts",
            "--ro-bind", "/usr/share/fontconfig", "/usr/share/fontconfig",
            "--ro-bind", "/usr/share/poppler", "/usr/share/poppler",
            "--ro-bind", "/usr/bin/prlimit", "/prlimit",
            "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
            "--proc", "/proc", "--dev", "/dev", "--size", "16777216", "--tmpfs", "/tmp",
            "--chdir", "/tmp", "--", "/prlimit", "--nproc=1", "--",
            "/pdftoppm", "-png", "-r", "72", "-f", "2",
            "-l", "2", "-singlefile", "/input.pdf",
        ]
        # A changed installed path at launch does not change the pinned copy.
        executable.unlink()
        executable.write_bytes(b"synthetic replacement")
        approved_copy = cwd / "pdftoppm"
        pdf_copy = cwd / "input.pdf"
        assert approved_copy.read_bytes() == TOOL
        assert approved_copy.stat().st_mode & 0o777 == 0o500
        assert pdf_copy.read_bytes() == PDF
        assert pdf_copy.stat().st_mode & 0o777 == 0o400
        stdout.write(MATERIAL)
        stdout.flush()
        return Finished()

    monkeypatch.setattr(render.subprocess, "Popen", launch)
    assert _render() == MATERIAL
    assert len(directories) == 1 and not directories[0].exists()


@pytest.mark.parametrize("overrides", [
    {"pdf": b""}, {"pdf": bytearray(PDF)}, {"pdf": b"x" * 2_000_001},
    {"page": False}, {"page": 0}, {"page": 33}, {"page": 2.0},
    {"tool_sha256": PIN.upper()}, {"tool_sha256": b"a" * 64}, {"tool_sha256": "a" * 63},
    {"end": 0.0}, {"end": 10}, {"end": float("inf")}, {"end": float("nan")},
])
def test_bad_arguments_refuse_before_tool_read(monkeypatch, overrides):
    monkeypatch.setattr(render, "_approved_tool", _unexpected)
    with pytest.raises(ValueError, match=REFUSAL) as error:
        _render(**overrides)
    assert error.value.__cause__ is None and error.value.__context__ is None


@pytest.mark.parametrize("kind", ["mismatch", "symlink", "oversize", "not-executable"])
def test_tool_refusal_precedes_workspace(executable, monkeypatch, kind):
    pin = PIN
    if kind == "mismatch":
        pin = "0" * 64
    elif kind == "symlink":
        real = executable.with_suffix(".real")
        executable.rename(real)
        executable.symlink_to(real)
    elif kind == "oversize":
        monkeypatch.setattr(render, "_MAX_TOOL_BYTES", len(TOOL) - 1)
    else:
        executable.chmod(0o400)
    monkeypatch.setattr(render.tempfile, "TemporaryDirectory", _unexpected)
    with pytest.raises(ValueError, match=REFUSAL):
        _render(tool_sha256=pin)


def test_same_deadline_prevents_launch_after_expired_verification(executable, monkeypatch):
    end = 50.0
    ticks = iter((40.0, 40.0, 50.0))
    monkeypatch.setattr(render, "monotonic", lambda: next(ticks))
    monkeypatch.setattr(render.tempfile, "TemporaryDirectory", _unexpected)
    with pytest.raises(ValueError, match=REFUSAL):
        _render(end=end)


@pytest.mark.parametrize("payload,status", [(b"x" * 32, 0), (b"x" * 65, 0), (MATERIAL, 1)])
def test_bad_output_or_status_refuses_and_removes_workspace(
    executable, monkeypatch, payload, status,
):
    directories = []
    monkeypatch.setattr(render, "_MAX_PNG_BYTES", 64)

    def launch(argv, *, cwd, stdout, **kwargs):
        directories.append(cwd)
        stdout.write(payload)
        stdout.flush()
        return Finished(status)

    monkeypatch.setattr(render.subprocess, "Popen", launch)
    with pytest.raises(ValueError, match=REFUSAL):
        _render()
    assert len(directories) == 1 and not directories[0].exists()


def test_inner_launcher_refusal_removes_private_workspace(executable, monkeypatch):
    launches = []
    statuses = []

    class Refused(Finished):
        def wait(self, *, timeout):
            status = super().wait(timeout=timeout)
            statuses.append(status)
            return status

    def launch(argv, *, cwd, stdout, stderr, **kwargs):
        launches.append((argv, cwd, cwd.stat().st_mode & 0o777, stdout, stderr))
        return Refused(126)

    monkeypatch.setattr(render.subprocess, "Popen", launch)
    with pytest.raises(ValueError, match=REFUSAL) as caught:
        _render()
    assert caught.value.__cause__ is caught.value.__context__ is None
    (argv, workspace, mode, output, stderr), = launches
    sandbox = argv.index("/usr/bin/bwrap")
    boundary = argv.index("--", sandbox)
    assert argv[boundary + 1:boundary + 5] == ["/prlimit", "--nproc=1", "--", "/pdftoppm"]
    assert mode == 0o700 and stderr == subprocess.DEVNULL
    assert statuses == [126]
    assert output.closed and not workspace.exists()


@pytest.mark.parametrize("interrupt", [False, True])
def test_wait_fault_settles_owned_process_and_keeps_interruption(
    executable, monkeypatch, interrupt,
):
    first = KeyboardInterrupt("synthetic interrupt") if interrupt else subprocess.TimeoutExpired(
        "synthetic process", 1,
    )
    events = []
    directories = []

    class Child:
        def wait(self, *, timeout):
            events.append("wait")
            if len(events) == 1:
                raise first
            assert timeout == 0.5
            raise OSError("synthetic non-authoritative cleanup marker")

        def poll(self):
            return None

        def kill(self):
            events.append("kill")

    def launch(argv, *, cwd, **kwargs):
        directories.append(cwd)
        return Child()

    monkeypatch.setattr(render.subprocess, "Popen", launch)
    if interrupt:
        with pytest.raises(KeyboardInterrupt) as caught:
            _render()
        assert caught.value is first
    else:
        with pytest.raises(ValueError, match=REFUSAL) as caught:
            _render()
        assert caught.value.__context__ is None
    assert events == ["wait", "kill", "wait"]
    assert len(directories) == 1 and not directories[0].exists()


@pytest.mark.parametrize("cleanup_fault", [False, True])
def test_no_success_at_cleanup_cutoff_or_close_fault(executable, monkeypatch, cleanup_fault):
    end = 50.0
    monkeypatch.setattr(render, "monotonic", lambda: 40.0)
    real_temporary = render.tempfile.TemporaryDirectory
    paths = []

    def directory(*args, **kwargs):
        temp = real_temporary(*args, **kwargs)
        cleanup = temp.cleanup
        paths.append(Path(temp.name))

        def close():
            cleanup()
            if cleanup_fault:
                raise OSError("synthetic non-authoritative cleanup marker")
            monkeypatch.setattr(render, "monotonic", lambda: end)

        temp.cleanup = close
        return temp

    def launch(argv, *, stdout, **kwargs):
        stdout.write(MATERIAL)
        stdout.flush()
        return Finished()

    monkeypatch.setattr(render.tempfile, "TemporaryDirectory", directory)
    monkeypatch.setattr(render.subprocess, "Popen", launch)
    with pytest.raises(ValueError, match=REFUSAL) as caught:
        _render(end=end)
    assert caught.value.__context__ is None
    assert len(paths) == 1 and not paths[0].exists()
