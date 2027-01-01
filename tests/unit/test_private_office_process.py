"""Fixed Office process wiring with owned synthetic files and child fixtures."""

from hashlib import sha256
import os
import stat
from time import monotonic

import pytest

from slaif_raggedized_helper import private_office_process as office

_SOURCE = b"PK\x03\x04synthetic approved bytes"
_PDF = b"%PDF-1.7\nsynthetic candidate\n%%EOF\x00 \r\n\t\x0c"
_FAILURE = "private office conversion unavailable"
_LAUNCHER = b"synthetic launcher"
_BINARY = b"synthetic binary"


@pytest.fixture
def runtime(tmp_path, monkeypatch):
    launcher = tmp_path / "oosplash"
    binary = tmp_path / "soffice.bin"
    for path, data in ((launcher, _LAUNCHER), (binary, _BINARY)):
        path.write_bytes(data)
        path.chmod(0o500)
    monkeypatch.setattr(office, "_LAUNCHER", str(launcher))
    monkeypatch.setattr(office, "_BINARY", str(binary))
    return launcher, binary


def _convert(data=_SOURCE, extension="docx", **overrides):
    options = dict(
        original_sha256=sha256(data).hexdigest(),
        launcher_sha256=sha256(_LAUNCHER).hexdigest(),
        binary_sha256=sha256(_BINARY).hexdigest(),
        end=monotonic() + 10.0,
    )
    return office.convert_office_bytes(data, extension, **(options | overrides))


def _fixed(caught):
    assert caught.value.args == (_FAILURE,)
    assert caught.value.__cause__ is caught.value.__context__ is None


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded fixture reached an unexpected process operation")


class Child:
    def __init__(self, *, code=0, fault=None):
        self.code = code
        self.fault = fault
        self.settled = False
        self.events = []

    def wait(self, *, timeout):
        self.events.append(("wait", timeout))
        if self.fault is not None and not self.settled:
            raise self.fault
        self.settled = True
        return self.code

    def poll(self):
        self.events.append(("poll", None))
        return self.code if self.settled else None

    def kill(self):
        self.events.append(("kill", None))
        self.settled = True


def _install_child(monkeypatch, *, pdf=_PDF, code=0, fault=None, before_wait=None):
    child = Child(code=code, fault=fault)
    calls = []

    def spawn(argv, **kwargs):
        calls.append((argv, kwargs))
        kwargs["stdout"].write(pdf)
        kwargs["stdout"].flush()
        if before_wait is not None:
            before_wait()
        return child

    monkeypatch.setattr(office.subprocess, "Popen", spawn)
    return child, calls


def _closed(calls):
    (_, kwargs), = calls
    assert kwargs["stdout"].closed and not kwargs["cwd"].exists()


@pytest.mark.parametrize(("extension", "filter_name"), [
    ("docx", "Office Open XML Text"),
    ("pptx", "Impress MS PowerPoint 2007 XML"),
    ("xlsx", "Calc Office Open XML"),
])
def test_exact_isolated_argv_and_read_only_input(runtime, monkeypatch, extension, filter_name):
    checked = []
    real_check = office._check_executable
    cutoff = monotonic() + 10.0
    child = Child()
    calls = []

    def check(path, digest, end):
        assert end is cutoff
        checked.append((path, digest))
        return real_check(path, digest, end)

    def spawn(argv, **kwargs):
        calls.append((argv, kwargs))
        directory = kwargs["cwd"]
        source = directory / f"input.{extension}"
        assert source.read_bytes() == _SOURCE
        assert stat.S_IMODE(directory.stat().st_mode) == 0o700
        assert stat.S_IMODE(source.stat().st_mode) == 0o400
        assert list(directory.iterdir()) == [source]
        info = os.fstat(kwargs["stdout"].fileno())
        assert stat.S_ISREG(info.st_mode) and info.st_nlink == 0
        assert kwargs.keys() == {"cwd", "env", "stdin", "stdout", "stderr", "close_fds"}
        assert kwargs["env"] == {} and kwargs["close_fds"] is True
        assert kwargs["stdin"] == kwargs["stderr"] == office.subprocess.DEVNULL
        prefix = [
            "/usr/bin/prlimit", "--cpu=30", "--as=6442450944", "--fsize=2000000",
            "--core=0", "--nofile=256", "--",
            "/usr/bin/bwrap", "--unshare-user", "--unshare-pid", "--unshare-net",
            "--unshare-ipc", "--unshare-uts", "--disable-userns", "--cap-drop", "ALL",
            "--die-with-parent", "--new-session", "--clearenv",
            "--setenv", "HOME", "/tmp", "--setenv", "TMPDIR", "/tmp",
            "--setenv", "LANG", "C.UTF-8", "--setenv", "SAL_USE_VCLPLUGIN", "svp",
            "--setenv", "PATH", "/usr/bin",
        ]
        mounts = (
            "/usr/lib/libreoffice", "/usr/lib/x86_64-linux-gnu", "/usr/lib64",
            "/usr/share/fonts", "/usr/share/fontconfig", "/etc/fonts",
            "/etc/libreoffice", "/usr/share/libreoffice", "/usr/share/liblangtag",
            "/usr/share/glib-2.0", "/usr/bin/dash", "/usr/bin/cat",
        )
        expected_mounts = [arg for path in mounts for arg in ("--ro-bind", path, path)]
        assert argv[:len(prefix) + len(expected_mounts)] == prefix + expected_mounts
        assert argv[len(prefix) + len(expected_mounts):] == [
            "--symlink", "usr/bin", "/bin", "--symlink", "usr/lib", "/lib",
            "--symlink", "usr/lib64", "/lib64", "--dev", "/dev", "--proc", "/proc",
            "--size", "67108864", "--tmpfs", "/tmp", "--chdir", "/tmp",
            "--ro-bind", str(source), f"/input.{extension}", "/usr/bin/dash", "-c",
            "/usr/lib/libreoffice/program/oosplash -env:UserInstallation=file:///tmp/profile "
            f'--headless --nologo --nodefault --norestore "--infilter={filter_name}" '
            f"--convert-to pdf --outdir /tmp /input.{extension} "
            ">&2 && exec /usr/bin/cat /tmp/input.pdf",
        ]
        kwargs["stdout"].write(_PDF)
        kwargs["stdout"].flush()
        return child

    monkeypatch.setattr(office, "_check_executable", check)
    monkeypatch.setattr(office.subprocess, "Popen", spawn)
    assert _convert(extension=extension, end=cutoff) == _PDF
    assert checked == [
        (str(runtime[0]), sha256(_LAUNCHER).hexdigest()),
        (str(runtime[1]), sha256(_BINARY).hexdigest()),
    ] * 2
    assert [action for action, _ in child.events] == ["wait", "poll"]
    assert 0 < child.events[0][1] <= 10
    _closed(calls)


@pytest.mark.parametrize("overrides", [
    {"data": b""}, {"data": b"PK\x05\x06empty"}, {"data": bytearray(_SOURCE)},
    {"data": _SOURCE.ljust(2_000_001, b"x")}, {"extension": "odt"}, {"extension": "DOCX"},
    {"extension": "docx/other"}, {"extension": b"docx"}, {"original_sha256": "0" * 64},
    {"launcher_sha256": "A" * 64}, {"binary_sha256": "0" * 63},
    {"end": 1}, {"end": 0.0}, {"end": float("inf")}, {"end": float("nan")},
])
def test_invalid_input_refuses_before_tool_reads(monkeypatch, overrides):
    monkeypatch.setattr(office, "_check_executable", _unexpected)
    monkeypatch.setattr(office.subprocess, "Popen", _unexpected)
    with pytest.raises(ValueError) as caught:
        _convert(**overrides)
    _fixed(caught)


@pytest.mark.parametrize(("tool", "condition"), [
    (0, "digest"), (1, "digest"), (0, "symlink"), (1, "directory"),
    (1, "nonexecutable"), (1, "oversize"),
])
def test_invalid_runtime_refuses_before_process(runtime, tmp_path, monkeypatch, tool, condition):
    path = runtime[tool]
    if condition == "digest":
        path.chmod(0o700)
        path.write_bytes(b"synthetic replacement")
    elif condition == "symlink":
        target = tmp_path / "other"
        path.rename(target)
        path.symlink_to(target)
    elif condition == "directory":
        path.unlink()
        path.mkdir()
    elif condition == "nonexecutable":
        path.chmod(0o400)
    else:
        path.chmod(0o700)
        with path.open("r+b") as output:
            output.truncate(office._MAX_EXECUTABLE_BYTES + 1)
    monkeypatch.setattr(office.subprocess, "Popen", _unexpected)
    with pytest.raises(ValueError) as caught:
        _convert()
    _fixed(caught)


@pytest.mark.parametrize("pdf", [
    b"", b"not a PDF%%EOF", b"%PDF-1.7\nmissing marker", b"%PDF-1.7\n%%EOFx",
    pytest.param(_PDF.ljust(2_000_001, b" "), id="over-cap"),
])
def test_bad_candidate_is_refused_and_resources_close(runtime, monkeypatch, pdf):
    child, calls = _install_child(monkeypatch, pdf=pdf)
    with pytest.raises(ValueError) as caught:
        _convert()
    _fixed(caught)
    assert child.settled
    _closed(calls)


def test_exact_pdf_and_source_caps(runtime, monkeypatch):
    source = _SOURCE.ljust(2_000_000, b"x")
    pdf = _PDF.ljust(2_000_000, b" ")
    _, calls = _install_child(monkeypatch, pdf=pdf)
    assert _convert(data=source) == pdf
    _closed(calls)


def test_nonzero_process_refuses_even_with_pdf_bytes(runtime, monkeypatch):
    child, calls = _install_child(monkeypatch, code=1)
    with pytest.raises(ValueError) as caught:
        _convert()
    _fixed(caught)
    assert [action for action, _ in child.events] == ["wait", "poll"]
    _closed(calls)


@pytest.mark.parametrize("fault", [
    office.subprocess.TimeoutExpired("synthetic", 1), KeyboardInterrupt(),
])
def test_timeout_or_interrupt_settles_owned_child(runtime, monkeypatch, fault):
    child, calls = _install_child(monkeypatch, fault=fault)
    if isinstance(fault, KeyboardInterrupt):
        with pytest.raises(KeyboardInterrupt) as caught:
            _convert()
        assert caught.value is fault
    else:
        with pytest.raises(ValueError) as caught:
            _convert()
        _fixed(caught)
    assert [action for action, _ in child.events] == ["wait", "poll", "kill", "wait"]
    assert child.events[-1] == ("wait", 0.5)
    _closed(calls)


def test_expiry_after_spawn_stops_before_initial_wait(runtime, monkeypatch):
    end = monotonic() + 10.0

    def expire():
        monkeypatch.setattr(office, "_remaining", lambda _: (_ for _ in ()).throw(ValueError()))

    child, calls = _install_child(monkeypatch, before_wait=expire)
    with pytest.raises(ValueError) as caught:
        _convert(end=end)
    _fixed(caught)
    assert [action for action, _ in child.events] == ["poll", "kill", "wait"]
    _closed(calls)


def test_changed_binary_during_conversion_withholds_candidate(runtime, monkeypatch):
    def replace_binary():
        _, binary = runtime
        binary.chmod(0o700)
        binary.write_bytes(b"synthetic changed binary")

    child, calls = _install_child(monkeypatch, before_wait=replace_binary)
    with pytest.raises(ValueError) as caught:
        _convert()
    _fixed(caught)
    assert child.settled
    _closed(calls)


def test_expiry_after_cleanup_withholds_candidate(runtime, monkeypatch):
    _, calls = _install_child(monkeypatch)
    end = monotonic() + 10.0
    check = office._check_executable
    observations = []

    def expire_after_recheck(path, pin, deadline):
        observation = check(path, pin, deadline)
        observations.append(observation)
        if len(observations) == 4:
            _closed(calls)
            monkeypatch.setattr(office, "_remaining", lambda _: (_ for _ in ()).throw(ValueError()))
        return observation

    monkeypatch.setattr(office, "_check_executable", expire_after_recheck)
    with pytest.raises(ValueError) as caught:
        _convert(end=end)
    _fixed(caught)
    assert len(observations) == 4
