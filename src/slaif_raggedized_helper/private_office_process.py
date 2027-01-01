"""Private offline preparation of one provisional Office-to-PDF derivative.

The operator independently verifies the approved OOXML format, exact source
and conversion rights, and the complete stable read-only installed runtime,
including isolation tools, libraries, configuration and fonts. The two
executable pins identify only the launcher and binary. The returned bytes
require structural and fidelity inspection and confer no approval to use or
release a derivative.
"""

from hashlib import sha256
import math
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile
from time import monotonic

from .private_page_render_process import _owned_cleanup, _remaining, _settle

_LAUNCHER = "/usr/lib/libreoffice/program/oosplash"
_BINARY = "/usr/lib/libreoffice/program/soffice.bin"
_DIGEST = re.compile(r"[0-9a-f]{64}")
_MAX_BYTES = 2_000_000
_MAX_EXECUTABLE_BYTES = 8 * 1024**2
_READ_BLOCK = 64 * 1024
_PDF_WHITESPACE = b"\x00\t\n\x0c\r "
_FAILURE = "private office conversion unavailable"
_RUNTIME_MOUNTS = (
    "/usr/lib/libreoffice",
    "/usr/lib/x86_64-linux-gnu",
    "/usr/lib64",
    "/usr/share/fonts",
    "/usr/share/fontconfig",
    "/etc/fonts",
    "/etc/libreoffice",
    "/usr/share/libreoffice",
    "/usr/share/liblangtag",
    "/usr/share/glib-2.0",
    "/usr/bin/dash",
    "/usr/bin/cat",
)
_CONVERT = (
    "/usr/lib/libreoffice/program/oosplash -env:UserInstallation=file:///tmp/profile "
    "--headless --nologo --nodefault --norestore "
)
_SEND_PDF = " >&2 && exec /usr/bin/cat /tmp/input.pdf"
_COMMANDS = {
    "docx": _CONVERT + '"--infilter=Office Open XML Text" '
    "--convert-to pdf --outdir /tmp /input.docx" + _SEND_PDF,
    "pptx": _CONVERT + '"--infilter=Impress MS PowerPoint 2007 XML" '
    "--convert-to pdf --outdir /tmp /input.pptx" + _SEND_PDF,
    "xlsx": _CONVERT + '"--infilter=Calc Office Open XML" '
    "--convert-to pdf --outdir /tmp /input.xlsx" + _SEND_PDF,
}


def _signature(info: os.stat_result) -> tuple[int, ...]:
    return (
        info.st_dev, info.st_ino, info.st_mode, info.st_uid, info.st_gid,
        info.st_size, info.st_mtime_ns, info.st_ctime_ns,
    )


def _check_executable(path: str, expected: str, end: float) -> tuple[int, ...]:
    _remaining(end)
    fd = os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK)
    with _owned_cleanup(lambda: os.close(fd)):
        info = os.fstat(fd)
        if (
            not stat.S_ISREG(info.st_mode)
            or not info.st_mode & 0o111
            or not 1 <= info.st_size <= _MAX_EXECUTABLE_BYTES
        ):
            raise ValueError
        signature = _signature(info)
        digest = sha256()
        unread = info.st_size
        while unread:
            _remaining(end)
            block = os.read(fd, min(_READ_BLOCK, unread))
            if not block:
                raise ValueError
            digest.update(block)
            unread -= len(block)
        _remaining(end)
        if (
            os.read(fd, 1)
            or _signature(os.fstat(fd)) != signature
            or _signature(os.stat(path, follow_symlinks=False)) != signature
            or digest.hexdigest() != expected
        ):
            raise ValueError
    _remaining(end)
    return signature


def _argv(source: Path, extension: str) -> list[str]:
    argv = [
        "/usr/bin/prlimit", "--cpu=30", "--as=6442450944", "--fsize=2000000",
        "--core=0", "--nofile=256", "--",
        "/usr/bin/bwrap", "--unshare-user", "--unshare-pid", "--unshare-net",
        "--unshare-ipc", "--unshare-uts", "--disable-userns", "--cap-drop", "ALL",
        "--die-with-parent", "--new-session", "--clearenv",
        "--setenv", "HOME", "/tmp", "--setenv", "TMPDIR", "/tmp",
        "--setenv", "LANG", "C.UTF-8", "--setenv", "SAL_USE_VCLPLUGIN", "svp",
        "--setenv", "PATH", "/usr/bin",
    ]
    for path in _RUNTIME_MOUNTS:
        argv.extend(("--ro-bind", path, path))
    argv.extend((
        "--symlink", "usr/bin", "/bin", "--symlink", "usr/lib", "/lib",
        "--symlink", "usr/lib64", "/lib64", "--dev", "/dev", "--proc", "/proc",
        "--size", "67108864", "--tmpfs", "/tmp", "--chdir", "/tmp",
        "--ro-bind", str(source), f"/input.{extension}", "/usr/bin/dash", "-c",
        _COMMANDS[extension],
    ))
    return argv


def _convert(directory: Path, data: bytes, extension: str, end: float) -> bytes:
    _remaining(end)
    source = directory / f"input.{extension}"
    source.write_bytes(data)
    source.chmod(0o400)
    _remaining(end)
    # Regular anonymous stdout applies the process file-size limit to the PDF.
    output = tempfile.TemporaryFile(dir=directory)
    with _owned_cleanup(output.close):
        _remaining(end)
        child = subprocess.Popen(
            _argv(source, extension), cwd=directory, env={},
            stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.DEVNULL, close_fds=True,
        )
        with _owned_cleanup(lambda: _settle(child)):
            if child.wait(timeout=_remaining(end)) != 0:
                raise ValueError
            _remaining(end)
            info = os.fstat(output.fileno())
            if not stat.S_ISREG(info.st_mode) or not 1 <= info.st_size <= _MAX_BYTES:
                raise ValueError
            output.seek(0)
            pdf = output.read(info.st_size + 1)
            if (
                len(pdf) != info.st_size or not pdf.startswith(b"%PDF-")
                or not pdf.rstrip(_PDF_WHITESPACE).endswith(b"%%EOF")
            ):
                raise ValueError
        return pdf


def convert_office_bytes(
    data: bytes,
    extension: str,
    *,
    original_sha256: str,
    launcher_sha256: str,
    binary_sha256: str,
    end: float,
) -> bytes:
    """Convert exact approved bytes within one absolute monotonic budget."""
    try:
        if (
            type(end) is not float or not math.isfinite(end)
            or not 0 < end - monotonic() <= 30
            or type(data) is not bytes or not 1 <= len(data) <= _MAX_BYTES
            or not data.startswith(b"PK\x03\x04")
            or type(extension) is not str or extension not in _COMMANDS
            or not all(type(pin) is str and _DIGEST.fullmatch(pin)
                       for pin in (original_sha256, launcher_sha256, binary_sha256))
            or sha256(data).hexdigest() != original_sha256
        ):
            raise ValueError

        pins = ((_LAUNCHER, launcher_sha256), (_BINARY, binary_sha256))
        before = tuple(_check_executable(path, pin, end) for path, pin in pins)
        _remaining(end)
        scratch = tempfile.TemporaryDirectory(prefix="slaif-office-convert-", dir="/tmp")
        with _owned_cleanup(scratch.cleanup):
            candidate = _convert(Path(scratch.name), data, extension, end)
        after = tuple(_check_executable(path, pin, end) for path, pin in pins)
        if after == before:
            _remaining(end)
            return candidate
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
