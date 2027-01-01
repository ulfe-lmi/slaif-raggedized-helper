"""Private Office command with synthetic files and the isolated child fixture."""

from hashlib import sha256
import json
import os
import stat
import subprocess
import sys
from unittest.mock import Mock

import pytest

from slaif_raggedized_helper import cli, private_office_cli as command
from slaif_raggedized_helper import private_office_process as process
from slaif_raggedized_helper import private_page_render_process as render
from test_private_office_process import (
    _BINARY,
    _LAUNCHER,
    _PDF,
    _SOURCE,
    _closed,
    _install_child,
    runtime,  # noqa: F401
)


def _pin(data):
    return sha256(data).hexdigest()


@pytest.fixture
def prepared(tmp_path):
    source, output = tmp_path / "synthetic.input", tmp_path / "candidate.pdf"
    source.write_bytes(_SOURCE)
    args = [
        "office", "convert", "--input", str(source), "--format", "docx",
        "--source-sha256", _pin(_SOURCE), "--launcher-sha256", _pin(_LAUNCHER),
        "--binary-sha256", _pin(_BINARY), "--output", str(output), "--approved",
    ]
    return args, source, output


def _refusal(capsys):
    captured = capsys.readouterr()
    assert captured.out == "" and captured.err == "private office conversion unavailable\n"


@pytest.mark.parametrize("extension", ["docx", "pptx", "xlsx"])
def test_conversion_receipt_and_original_deadline(
    prepared, runtime, monkeypatch, capsys, extension,  # noqa: F811
):
    args, source, output = prepared
    args[args.index("--format") + 1] = extension
    now = [100.0]
    for module in (command, process, render):
        monkeypatch.setattr(module, "monotonic", lambda: now[0])
    _, calls = _install_child(monkeypatch, before_wait=lambda: now.__setitem__(0, 105.0))
    real_read, real_convert, real_publish = (
        command._read_input, command.convert_office_bytes, command._publish_pdf,
    )

    def read(path, end):
        assert end == 130.0
        data = real_read(path, end)
        now[0] = 102.0
        return data

    convert = Mock(wraps=real_convert)
    publish = Mock(wraps=real_publish)
    monkeypatch.setattr(command, "_read_input", read)
    monkeypatch.setattr(command, "convert_office_bytes", convert)
    monkeypatch.setattr(command, "_publish_pdf", publish)

    assert cli.main(args) == 0
    captured = capsys.readouterr()
    expected = {
        "status": "provisional", "format": extension,
        "source_sha256": _pin(_SOURCE), "pdf_sha256": _pin(_PDF), "pdf_bytes": len(_PDF),
        "launcher_sha256": _pin(_LAUNCHER), "binary_sha256": _pin(_BINARY),
    }
    assert captured.out == json.dumps(expected, separators=(",", ":")) + "\n"
    assert captured.err == ""
    convert.assert_called_once_with(
        _SOURCE, extension, original_sha256=_pin(_SOURCE), launcher_sha256=_pin(_LAUNCHER),
        binary_sha256=_pin(_BINARY), end=130.0,
    )
    publish.assert_called_once_with(str(output), _PDF, 130.0)
    assert source.read_bytes() == _SOURCE and output.read_bytes() == _PDF
    assert stat.S_IMODE(output.stat().st_mode) == 0o600
    assert not list(output.parent.glob(".office-pdf-*"))
    assert len(calls) == 1
    _closed(calls)


def test_help_loads_no_input_or_conversion(monkeypatch, capsys):
    read = Mock(side_effect=AssertionError("unexpected input read"))
    monkeypatch.setattr(command, "_read_input", read)
    with pytest.raises(SystemExit) as closed:
        cli.main(["office", "convert", "--help"])
    assert closed.value.code == 0
    help_text = capsys.readouterr().out
    assert all(value in help_text for value in ("--approved", "--source-sha256", "docx,pptx,xlsx"))
    read.assert_not_called()


@pytest.mark.parametrize("fault", [
    "missing-approval", "duplicate-approved", "duplicate-input", "duplicate-format",
    "duplicate-source-sha256", "duplicate-launcher-sha256", "duplicate-binary-sha256",
    "duplicate-output", "unknown", "abbreviation", "format", "digest",
])
def test_argument_refusals_do_no_file_work(prepared, monkeypatch, capsys, fault):
    args, source, output = prepared
    if fault == "missing-approval":
        args.remove("--approved")
    elif fault.startswith("duplicate-"):
        option = "--" + fault.removeprefix("duplicate-")
        index = args.index(option)
        args.extend([option] if option == "--approved" else [f"{option}={args[index + 1]}"])
    elif fault == "abbreviation":
        args[args.index("--source-sha256")] = "--source-sha"
    elif fault == "format":
        args[args.index("--format") + 1] = "odt"
    elif fault == "digest":
        args[args.index("--source-sha256") + 1] = "A" * 64
    else:
        args.append("--extra")
    read = Mock(side_effect=AssertionError("unexpected input read"))
    monkeypatch.setattr(command, "_read_input", read)
    assert cli.main(args) == 1
    _refusal(capsys)
    read.assert_not_called()
    assert source.read_bytes() == _SOURCE and not output.exists()


@pytest.mark.parametrize("kind", ["empty", "large", "directory", "symlink", "fifo", "changed"])
def test_input_refusals_never_convert(prepared, tmp_path, monkeypatch, capsys, kind):
    args, source, output = prepared
    source.unlink()
    if kind == "empty":
        source.touch()
    elif kind == "large":
        with source.open("wb") as file:
            file.truncate(2_000_001)
    elif kind == "directory":
        source.mkdir()
    elif kind == "symlink":
        target = tmp_path / "target"
        target.write_bytes(_SOURCE)
        source.symlink_to(target)
    elif kind == "fifo":
        os.mkfifo(source)
    else:
        source.write_bytes(_SOURCE)
        real_read = os.read
        changed = False

        def read(fd, count):
            nonlocal changed
            result = real_read(fd, count)
            if result and not changed:
                changed = True
                source.write_bytes(b"X" * len(_SOURCE))
            return result

        monkeypatch.setattr(command.os, "read", read)
    convert = Mock(side_effect=AssertionError("unexpected conversion"))
    monkeypatch.setattr(command, "convert_office_bytes", convert)
    assert cli.main(args) == 1
    _refusal(capsys)
    convert.assert_not_called()
    assert not output.exists()


@pytest.mark.parametrize("kind", ["source", "launcher", "binary"])
def test_wrong_pin_refuses_before_child(prepared, runtime, monkeypatch, capsys, kind):  # noqa: F811
    args, _, output = prepared
    args[args.index(f"--{kind}-sha256") + 1] = "0" * 64
    spawn = Mock(side_effect=AssertionError("unexpected child"))
    monkeypatch.setattr(process.subprocess, "Popen", spawn)
    assert cli.main(args) == 1
    _refusal(capsys)
    spawn.assert_not_called()
    assert not output.exists()


@pytest.mark.parametrize("fault", ["existing", "racing", "symlink", "write", "late"])
def test_publication_refusal_keeps_existing_files_and_cleans_stage(
    prepared, runtime, monkeypatch, capsys, fault,  # noqa: F811
):
    args, _, output = prepared
    old = b"existing synthetic bytes"
    other = output.with_name("untouched")
    other.write_bytes(old)
    _, calls = _install_child(monkeypatch)
    if fault == "existing":
        output.write_bytes(old)
    elif fault == "symlink":
        output.symlink_to(other)
    elif fault == "racing":
        link = os.link

        def competing_link(source, destination, **kwargs):
            output.write_bytes(old)
            return link(source, destination, **kwargs)

        monkeypatch.setattr(command.os, "link", competing_link)
    elif fault == "write":
        write = Mock(side_effect=OSError("synthetic private detail"))
        monkeypatch.setattr(command.os, "write", write)
    else:
        now = [100.0]
        for module in (command, process, render):
            monkeypatch.setattr(module, "monotonic", lambda: now[0])
        fsync = os.fsync

        def late_sync(fd):
            fsync(fd)
            now[0] = 130.0

        monkeypatch.setattr(command.os, "fsync", late_sync)
    assert cli.main(args) == 1
    _refusal(capsys)
    assert other.read_bytes() == old
    if fault in ("existing", "racing", "symlink"):
        assert output.read_bytes() == old
        assert output.is_symlink() == (fault == "symlink")
    else:
        assert not output.exists()
    assert not list(output.parent.glob(".office-pdf-*"))
    _closed(calls)


def test_reporting_fault_preserves_complete_publication(
    prepared, runtime, monkeypatch, capsys,  # noqa: F811
):
    args, _, output = prepared
    _install_child(monkeypatch)

    def report(*args, file=None, **kwargs):
        if file is None:
            raise OSError("synthetic private report detail")
        print(*args, file=file, **kwargs)

    monkeypatch.setattr(command, "print", report, raising=False)
    assert cli.main(args) == 1
    _refusal(capsys)
    assert output.read_bytes() == _PDF
    assert not list(output.parent.glob(".office-pdf-*"))


def test_interrupted_publication_cleans_owned_stage(
    prepared, runtime, monkeypatch, capsys,  # noqa: F811
):
    args, _, output = prepared
    _install_child(monkeypatch)
    interrupt = KeyboardInterrupt("synthetic interruption")
    monkeypatch.setattr(command.os, "link", Mock(side_effect=interrupt))
    with pytest.raises(KeyboardInterrupt) as caught:
        cli.main(args)
    assert caught.value is interrupt
    assert capsys.readouterr() == ("", "")
    assert not output.exists() and not list(output.parent.glob(".office-pdf-*"))


def test_root_help_does_not_import_office():
    result = subprocess.run(
        [sys.executable, "-B", "-c", """
import sys
from slaif_raggedized_helper import cli
try:
    cli.main(["--help"])
except SystemExit as result:
    assert result.code == 0
assert "slaif_raggedized_helper.private_office_cli" not in sys.modules
assert "slaif_raggedized_helper.private_office_process" not in sys.modules
"""],
        capture_output=True, text=True, timeout=5, check=True,
    )
    assert "office" in result.stdout and result.stderr == ""
