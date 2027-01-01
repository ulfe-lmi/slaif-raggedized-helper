"""Checked no-clobber export using synthetic private files and batch references."""

from dataclasses import dataclass, replace
from hashlib import sha256
import json
import os
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import cli
from slaif_raggedized_helper import private_document_export_cli as export
from slaif_raggedized_helper.private_online_serving_job_batch_wire import (
    prepare_serving_job_batch_wire,
)
from slaif_raggedized_helper.private_online_serving_job_inputs import ApprovedServingJobInput
from slaif_raggedized_helper.schema import Capability, ModelIdentity

_REFUSED = '{"schema":1,"status":"export_refused"}\n'


@dataclass(frozen=True, slots=True, repr=False)
class _FixtureExport:
    directory: str
    directory_identity: tuple[int, int]
    files: tuple[tuple[str, bytes], ...]
    jobs_bytes: bytes
    jobs_sha256: str


@pytest.fixture
def prepared(tmp_path, monkeypatch):
    folder = tmp_path / "input"
    folder.mkdir(mode=0o700)
    directory = tmp_path / "export"
    directory.mkdir(mode=0o700)
    file = folder / "manifest.json"
    manifest = b'{"schema":1,"synthetic":true}'
    file.write_bytes(manifest)
    file.chmod(0o600)
    pin = sha256(manifest).hexdigest()
    files, refs = [], []
    model = ModelIdentity(
        name="synthetic", adapter="gateway-responses",
        declared_capabilities=frozenset({Capability.TEXT}),
    )
    for n in (1, 2):
        plan = json.dumps({"fixture": n}, separators=(",", ":")).encode()
        decl = f"declaration-{n:03}.json"
        files.extend(((f"plan-{n:03}.json", plan), (decl, b'{"schema":1}')))
        refs.append(ApprovedServingJobInput(
            declaration_path=str(directory / decl), job_id="sha256:" + str(n) * 64,
            chunk_id="sha256:" + str(n + 2) * 64, bundle_id="e" * 64,
            plan_sha256=sha256(plan).hexdigest(), model=model, output_reserve=16,
            journal_root=str(tmp_path / "journal"), journal_identity=(1, 2),
        ))
    st = directory.stat()
    jobs, digest = prepare_serving_job_batch_wire(tuple(refs))
    candidate = _FixtureExport(
        str(directory), (st.st_dev, st.st_ino), tuple(files), jobs, digest,
    )
    state = SimpleNamespace(candidate=candidate, calls=[], hook=None)

    def prepare(path, expected, end):
        assert path == str(file) and expected == pin
        assert type(end) is float and 0 < end - monotonic() <= 30
        state.calls.append(end)
        return state.hook() if state.hook is not None else state.candidate

    monkeypatch.setattr(export, "_prepare", prepare)
    argv = ["document", "export", "--input", str(file), "--input-sha256", pin]
    return SimpleNamespace(
        state=state, argv=argv, directory=directory, file=file, candidate=candidate,
    )


def _refuses(prepared, capsys):
    assert cli.main(prepared.argv) == 2
    captured = capsys.readouterr()
    assert captured.out == _REFUSED and captured.err == ""


def test_installed_help_is_input_free(capsys, monkeypatch):
    def unexpected(*args):
        pytest.fail("the help case reached preparation")

    monkeypatch.setattr(export, "_prepare", unexpected)
    assert cli.main(["document", "export", "--help"]) == 0
    assert capsys.readouterr().out == export._HELP + "\n"


def test_exact_protected_export_at_fixed_end(prepared, capsys, monkeypatch):
    records = []
    transact = export.publication._transact

    def place(parts, name, data, end, **kwargs):
        records.append((name, end, len(prepared.state.calls)))
        return transact(parts, name, data, end, **kwargs)

    monkeypatch.setattr(export.publication, "_transact", place)
    assert cli.main(prepared.argv) == 0
    digest = prepared.candidate.jobs_sha256
    captured = capsys.readouterr()
    assert captured.out == (
        f'{{"batch_sha256":"{digest}","rows":2,"schema":1,"status":"PREPARED"}}\n'
    )
    assert captured.err == ""
    end, repeated_end = prepared.state.calls
    assert repeated_end is end
    expected = (*prepared.candidate.files, ("jobs.json", prepared.candidate.jobs_bytes))
    assert set(os.listdir(prepared.directory)) == {name for name, _ in expected}
    assert [name for name, _, _ in records] == [name for name, _ in expected]
    assert all(cutoff is end for _, cutoff, _ in records)
    assert [calls for _, _, calls in records] == [1, 1, 1, 1, 2]
    for name, body in expected:
        p = prepared.directory / name
        assert p.read_bytes() == body
        assert p.stat().st_mode & 0o777 == 0o400 and p.stat().st_nlink == 1


@pytest.mark.parametrize("kind", ["existing", "open-mode", "linked", "wrong-identity"])
def test_directory_admission_refuses_without_placement(prepared, capsys, kind):
    p = prepared.directory
    other = p.with_name("other")
    if kind == "existing":
        (p / "existing").write_bytes(b"synthetic caller file")
    elif kind == "open-mode":
        p.chmod(0o750)
    elif kind == "linked":
        p.rename(other)
        p.symlink_to(other, target_is_directory=True)
    else:
        prepared.state.candidate = replace(prepared.candidate, directory_identity=(0, 0))
    _refuses(prepared, capsys)
    assert not (p / "jobs.json").exists()
    if kind == "existing":
        assert list(p.iterdir()) == [p / "existing"]
        assert (p / "existing").read_bytes() == b"synthetic caller file"
    else:
        assert list(p.iterdir()) == []


def test_existing_identical_leaf_cannot_count_as_new(prepared, capsys, monkeypatch):
    transact = export.publication._transact
    records = []

    def collision(parts, name, data, end, **kwargs):
        records.append(name)
        path = prepared.directory / name
        path.write_bytes(data)
        path.chmod(0o400)
        return transact(parts, name, data, end, **kwargs)

    monkeypatch.setattr(export.publication, "_transact", collision)
    _refuses(prepared, capsys)
    assert records == ["plan-001.json"]
    assert (prepared.directory / "plan-001.json").read_bytes() == prepared.candidate.files[0][1]
    assert not (prepared.directory / "jobs.json").exists()


@pytest.mark.parametrize("name", ["declaration-001.json", "jobs.json"])
@pytest.mark.parametrize("linked", [False, True])
def test_one_placement_fault_withholds_result_and_keeps_private_files(
    prepared, capsys, monkeypatch, name, linked,
):
    real_link = os.link
    calls = []

    def link(source, destination, **kwargs):
        calls.append(destination)
        if destination != name or linked:
            real_link(source, destination, **kwargs)
        if destination == name:
            raise OSError("synthetic private placement failure")

    monkeypatch.setattr(export.publication.os, "link", link)
    _refuses(prepared, capsys)
    assert calls[-1] == name and calls.count(name) == 1
    assert (prepared.directory / name).exists() is linked
    assert (prepared.directory / "plan-001.json").is_file()
    if name != "jobs.json":
        assert not (prepared.directory / "jobs.json").exists()


@pytest.mark.parametrize("drift", ["source", "directory", "leaf", "deadline"])
def test_reconfirmation_withholds_batch(prepared, capsys, monkeypatch, drift):
    def prepare():
        if len(prepared.state.calls) == 2:
            if drift == "source":
                files = prepared.candidate.files
                return replace(
                    prepared.candidate, files=(*files[:-1], (files[-1][0], b"changed")),
                )
            if drift == "directory":
                moved = prepared.directory.with_name("retained")
                prepared.directory.rename(moved)
                prepared.directory.mkdir(mode=0o700)
            if drift == "leaf":
                path = prepared.directory / "plan-001.json"
                path.chmod(0o600)
                path.write_bytes(b"changed")
                path.chmod(0o400)
            if drift == "deadline":
                end = prepared.state.calls[0]
                monkeypatch.setattr(export.publication, "time", SimpleNamespace(
                    monotonic=lambda: end,
                ))
        return prepared.candidate

    prepared.state.hook = prepare
    _refuses(prepared, capsys)
    assert len(prepared.state.calls) == 2 and not (prepared.directory / "jobs.json").exists()


def test_input_pin_mismatch_is_refused_before_preparation(prepared, capsys):
    prepared.file.write_bytes(b"synthetic changed input")
    _refuses(prepared, capsys)
    assert prepared.state.calls == []
    assert list(prepared.directory.iterdir()) == []


def test_interruption_preserves_exact_identity_and_withholds_output(prepared, capsys, monkeypatch):
    interrupt = KeyboardInterrupt("synthetic export interruption")
    real = export.publication._transact

    def place(parts, name, data, end, **kwargs):
        if name == "declaration-001.json":
            raise interrupt
        return real(parts, name, data, end, **kwargs)

    monkeypatch.setattr(export.publication, "_transact", place)
    with pytest.raises(KeyboardInterrupt) as caught:
        cli.main(prepared.argv)
    assert caught.value is interrupt
    captured = capsys.readouterr()
    assert captured.out == captured.err == ""
    assert {p.name for p in prepared.directory.iterdir()} == {"plan-001.json"}
