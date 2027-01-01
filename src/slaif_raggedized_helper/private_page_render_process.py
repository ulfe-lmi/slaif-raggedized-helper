"""Private, offline full-page rendering with an independently approved runtime."""

import hashlib
import math
import os
import re
import stat
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path
from time import monotonic

from .private_online_page_image import _MAX_PNG_BYTES

_TOOL = "/usr/bin/pdftoppm"
_MAX_TOOL_BYTES = 8 * 1024**2
_FAILURE = "private page render unavailable"
_DIGEST = re.compile(r"[0-9a-f]{64}")
_RUNTIME_MOUNTS = (
    "/usr/lib/x86_64-linux-gnu",
    "/usr/lib64",
    "/etc/fonts",
    "/usr/share/fonts",
    "/usr/share/fontconfig",
    "/usr/share/poppler",
)


def _remaining(end: float) -> float:
    remaining = end - monotonic()
    if remaining <= 0.0:
        raise ValueError
    return remaining


def _approved_tool(tool_sha256: str, end: float) -> bytes:
    _remaining(end)
    def open_tool(path, flags):
        return os.open(path, flags | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK)

    tool = open(_TOOL, "rb", opener=open_tool)
    with _owned_cleanup(tool.close):
        info = os.fstat(tool.fileno())
        if (
            not stat.S_ISREG(info.st_mode)
            or not info.st_mode & 0o111
            or not 1 <= info.st_size <= _MAX_TOOL_BYTES
        ):
            raise ValueError
        data = tool.read(info.st_size + 1)
    _remaining(end)
    if len(data) != info.st_size or hashlib.sha256(data).hexdigest() != tool_sha256:
        raise ValueError
    return data


def _argv(tool: Path, source: Path, page: int) -> list[str]:
    argv = [
        "/usr/bin/prlimit", "--as=268435456", "--cpu=5", "--nofile=32",
        f"--fsize={_MAX_PNG_BYTES}", "--core=0", "--",
        "/usr/bin/bwrap", "--unshare-user", "--unshare-pid", "--unshare-net",
        "--unshare-ipc", "--unshare-uts", "--disable-userns", "--cap-drop", "ALL",
        "--die-with-parent", "--new-session", "--clearenv", "--setenv", "LANG", "C",
        "--setenv", "HOME", "/tmp", "--setenv", "XDG_CACHE_HOME", "/tmp",
        "--ro-bind", str(tool), "/pdftoppm", "--ro-bind", str(source), "/input.pdf",
    ]
    for path in _RUNTIME_MOUNTS:
        argv.extend(("--ro-bind", path, path))
    # Apply the process limit at the parser boundary, after bwrap sets up isolation.
    argv.extend((
        "--ro-bind", "/usr/bin/prlimit", "/prlimit",
        "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
        "--proc", "/proc", "--dev", "/dev", "--size", "16777216", "--tmpfs", "/tmp",
        "--chdir", "/tmp", "--", "/prlimit", "--nproc=1", "--",
        "/pdftoppm", "-png", "-r", "72", "-f", str(page),
        "-l", str(page), "-singlefile", "/input.pdf",
    ))
    return argv


def _settle(child: subprocess.Popen) -> None:
    if child.poll() is None:
        try:
            child.kill()
        except ProcessLookupError:
            pass
        # The renderer has been stopped. This bounded reap never extends
        # the caller's deadline for a successful render.
        child.wait(timeout=0.5)


@contextmanager
def _owned_cleanup(action):
    try:
        yield
    except BaseException as primary:
        try:
            action()
        except BaseException as cleanup:
            if isinstance(primary, Exception) and not isinstance(cleanup, Exception):
                raise
        raise
    else:
        action()


def _render(directory: Path, pdf: bytes, tool: bytes, page: int, end: float) -> bytes:
    executable = directory / "pdftoppm"
    source = directory / "input.pdf"
    executable.write_bytes(tool)
    executable.chmod(0o500)
    source.write_bytes(pdf)
    source.chmod(0o400)
    # A regular stdout file makes the child's kernel file-size limit apply
    # to the PNG, including output from a renderer that never exits.
    output = tempfile.TemporaryFile(dir=directory)
    with _owned_cleanup(output.close):
        argv = _argv(executable, source, page)
        _remaining(end)
        child = subprocess.Popen(
            argv, cwd=directory, env={}, stdin=subprocess.DEVNULL, stdout=output,
            stderr=subprocess.DEVNULL, close_fds=True,
        )
        with _owned_cleanup(lambda: _settle(child)):
            if child.wait(timeout=_remaining(end)) != 0:
                raise ValueError
            _remaining(end)
            size = os.fstat(output.fileno()).st_size
            if not 33 <= size <= _MAX_PNG_BYTES:
                raise ValueError
            output.seek(0)
            data = output.read(size + 1)
            if len(data) != size:
                raise ValueError
        return data


def render_page_bytes(pdf: bytes, page: int, *, tool_sha256: str, end: float) -> bytes:
    """Render one page at 72 DPI from immutable, operator-approved PDF bytes.

    Trust the fixed Linux isolation tools and independently approve the
    system libraries, font configuration and fonts. The executable digest
    binds the copied renderer only. The caller verifies the original,
    approves its processing and use rights, validates the complete returned
    PNG and records provenance. This optional offline preparation supplies
    no authorization or qualification. The finite absolute monotonic end
    must be within 30 seconds; ordinary failures give one content-free error.
    """
    try:
        if (
            type(pdf) is not bytes
            or not 1 <= len(pdf) <= 2_000_000
            or type(page) is not int
            or not 1 <= page <= 32
            or type(tool_sha256) is not str
            or not _DIGEST.fullmatch(tool_sha256)
            or type(end) is not float
            or not math.isfinite(end)
            or not 0.0 < end - monotonic() <= 30.0
        ):
            raise ValueError
        tool = _approved_tool(tool_sha256, end)
        _remaining(end)
        temporary = tempfile.TemporaryDirectory(prefix="slaif-page-render-", dir="/tmp")
        with _owned_cleanup(temporary.cleanup):
            data = _render(Path(temporary.name), pdf, tool, page, end)
        _remaining(end)
        return data
    except Exception:
        pass
    raise ValueError(_FAILURE)
