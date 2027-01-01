"""Private in-memory export of pinned synthetic completed jobs."""

from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_document_export as export
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_online_serving_document_packet import (
    PreparedServingDocumentPacket,
)
from slaif_raggedized_helper.private_online_serving_job_inputs import ApprovedServingJobInput
from test_document_reopen import _MEMBER, _POLICY, _write, case  # noqa: F401


@pytest.fixture
def prepared(case, tmp_path, monkeypatch):  # noqa: F811
    dest = tmp_path / "export"
    dest.mkdir(mode=0o700)
    stat = dest.stat()
    rows = [
        dict(
            approval_path=pin[0], approval_sha256=pin[1], job_id=row.job_id,
            member_sha256=_MEMBER, output_root=str(tmp_path / f"output-{index}"),
        )
        for index, (pin, row) in enumerate(zip(case.args["approval_pins"], case.rows, strict=True))
    ]
    manifest = dict(
        schema=1, selection_path=case.args["input_path"],
        selection_sha256=case.args["input_sha256"],
        directory=str(dest), directory_device=stat.st_dev, directory_inode=stat.st_ino,
        jobs=rows,
    )
    opened, packets = [], []
    actual_open = Store._open_existing

    def open_store(root, *, end):
        store = actual_open(root, end=end)
        opened.append(store)
        return store

    def packet(original, derived, bundle, chunk, **options):
        packets.append((chunk, options))
        approval = options["approval"]
        selected, = (row for row in case.rows if row.chunk_id == chunk)
        assert selected.job_id == approval.job_id
        reference = ApprovedServingJobInput(
            options["declaration_path"], approval.job_id, chunk, bundle, approval.plan_sha256,
            approval.model, approval.output_reserve, approval.journal_root,
            (approval.journal_device, approval.journal_inode), options["native_page_sha256"],
        )
        authority = json.loads(case.paths["authority"].read_bytes())
        raw = json.dumps({
            "schema": 1, "mode": "gateway", "config": options["config_path"],
            "paths": dict(
                original=original, bundle=derived, output=options["output_root"],
                journal=approval.journal_root, plan=options["plan_path"],
            ),
            "bundle": bundle, "target": chunk, "parent_view_fingerprint": "sha256:" + "a" * 64,
            "grants": authority["grants"], "restrictions": authority["restrictions"],
            "policy": authority["policy"], "runtime": authority["runtime"],
            "adapter_allowance": 0, "transport_allowance": 1,
        }, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("ascii")
        return PreparedServingDocumentPacket(selected.plan_bytes, raw, reference)

    monkeypatch.setattr(Store, "_open_existing", staticmethod(open_store))
    monkeypatch.setattr(export, "prepare_serving_document_packet", packet)
    fixture = SimpleNamespace(
        case=case, dest=dest, input=tmp_path / "export-input", manifest=manifest,
        opened=opened, packets=packets,
    )
    yield fixture
    assert all(store._closed for store in opened)


def _prepare(prepared, *, end=None):
    if end is None:
        end = monotonic() + 10
    pin = _write(prepared.input, prepared.manifest)
    return export.prepare_document_export(str(prepared.input), pin, end=end)


def _refused(prepared, **options):
    with pytest.raises(
        export.DocumentExportRefused, match="^private document export refused$",
    ) as err:
        _prepare(prepared, **options)
    assert err.value.__cause__ is err.value.__context__ is None


@pytest.mark.parametrize("order", [(1, 0), (1,)])
def test_exact_ordered_packet_and_repeatable_export(prepared, order):
    rows = prepared.manifest["jobs"]
    prepared.manifest["jobs"] = [rows[index] for index in order]
    end = monotonic() + 10.0
    result = _prepare(prepared, end=end)
    assert type(result) is export.PreparedDocumentExport
    assert result.directory == str(prepared.dest)
    assert result.directory_identity == (
        prepared.manifest["directory_device"], prepared.manifest["directory_inode"],
    )
    assert result.jobs_sha256 == sha256(result.jobs_bytes).hexdigest()
    jobs = export.batch_file._decode(result.jobs_bytes)
    expected_files = []
    for position, (target, job) in enumerate(zip(order, jobs, strict=True), 1):
        row = prepared.case.rows[target]
        plan, declaration = f"plan-{position:03d}.json", f"declaration-{position:03d}.json"
        expected_files.extend((plan, declaration))
        assert job.job_id == row.job_id and job.chunk_id == row.chunk_id
        assert job.declaration_path == str(prepared.dest / declaration)
        candidate = dict(result.files)
        assert candidate[plan] == row.plan_bytes
        declared = json.loads(candidate[declaration])
        assert declared["paths"]["plan"] == str(prepared.dest / plan)
        assert declared["paths"]["output"] == rows[target]["output_root"]
        assert declared["config"] == prepared.case.approval_data[target]["config_path"]
        assert declared["policy"] == _POLICY
    assert [name for name, _ in result.files] == expected_files
    assert not list(prepared.dest.iterdir())
    assert len(prepared.opened) == 1 and prepared.opened[0]._closed
    assert all(options["end"] is end for _, options in prepared.packets)
    for name, raw in (*result.files, ("jobs.json", result.jobs_bytes)):
        (prepared.dest / name).write_bytes(raw)
    assert _prepare(prepared, end=end) == result
    assert set(path.name for path in prepared.dest.iterdir()) == {*expected_files, "jobs.json"}


def test_native_pin_is_carried_to_every_packet_and_batch(prepared, monkeypatch):
    manifest = prepared.manifest
    selection_path = Path(manifest["selection_path"])
    selection_wire = json.loads(selection_path.read_bytes())
    selection_wire["native_page_sha256"] = native_pin = "d" * 64
    pin = _write(selection_path, selection_wire)
    manifest["selection_sha256"] = pin
    end = monotonic() + 10.0
    selection = export.review_cli._read_selection(str(selection_path), pin, end)
    line = export.review_cli._review_selection(selection, pin, end)
    review_pin = sha256((line + "\n").encode("ascii")).hexdigest()
    for row, run in zip(manifest["jobs"], prepared.case.approval_data, strict=True):
        row["approval_sha256"] = _write(
            Path(row["approval_path"]), run | {"review_sha256": review_pin, "input_sha256": pin},
        )

    actual = export.reopen.prepare_document_batch_group

    def group(*args, native_page_sha256, **kwargs):
        assert native_page_sha256 == native_pin
        return actual(*args, native_page_sha256=None, **kwargs)

    monkeypatch.setattr(export.reopen, "prepare_document_batch_group", group)
    result = _prepare(prepared, end=end)
    assert json.loads(result.jobs_bytes)["schema"] == 2
    assert all(row.native_page_sha256 == native_pin
               for row in export.batch_file._decode(result.jobs_bytes))
    assert all(options["native_page_sha256"] == native_pin for _, options in prepared.packets)


@pytest.mark.parametrize("case_name", [
    "schema", "identity", "empty", "over-cap", "duplicate-job", "crossed-id", "pin", "expired",
    "extra", "float",
])
def test_export_admission_precedes_store_open(prepared, case_name):
    manifest = prepared.manifest
    first = manifest["jobs"][0]
    changes = {
        "schema": {"schema": True},
        "identity": {"directory_inode": 0},
        "empty": {"jobs": []},
        "over-cap": {"jobs": [first] * 129},
        "duplicate-job": {"jobs": [first, first.copy()]},
        "crossed-id": {"jobs": [first | {"job_id": manifest["jobs"][1]["job_id"]}]},
        "pin": {"selection_sha256": "f" * 64},
        "extra": {"other": 1},
        "float": {"directory_device": 1.0},
    }
    manifest.update(changes.get(case_name, {}))
    _refused(prepared, end=monotonic() - 0.1 if case_name == "expired" else None)
    assert prepared.opened == prepared.packets == []


@pytest.mark.parametrize("kind", ["oversize", "duplicate", "deep"])
def test_export_manifest_raw_bounds(prepared, kind):
    raw = json.dumps(prepared.manifest).encode()
    if kind == "oversize":
        raw += b" " * (1024**2)
    elif kind == "duplicate":
        raw = b'{"schema":1,' + raw[1:]
    else:
        raw = raw[:-1] + b',"other":' + b"[" * 40 + b"0" + b"]" * 40 + b"}"
    pin = _write(prepared.input, raw)
    with pytest.raises(export.DocumentExportRefused):
        export.prepare_document_export(str(prepared.input), pin, end=monotonic() + 10)
    assert prepared.opened == prepared.packets == []


@pytest.mark.parametrize("role", ["input", "selection", "approval", "authority", "journal",
                                  "original", "derived", "config", "output", "alias"])
def test_destination_overlap_refuses_before_store_open(prepared, role):
    manifest = prepared.manifest
    paths = prepared.case.paths
    original = paths["original"]
    candidates = {
        "input": prepared.input,
        "selection": paths["input"],
        "approval": paths["approval"],
        "authority": paths["authority"],
        "journal": paths["journal"],
        "original": original / "nested",
        "derived": Path(json.loads(paths["input"].read_bytes())["derived_root"]),
        "config": Path(prepared.case.approval_data[1]["config_path"]),
        "output": Path(manifest["jobs"][1]["output_root"]),
    }
    alias = prepared.dest / "alias"
    alias.symlink_to(original, target_is_directory=True)
    manifest["directory"] = str(alias if role == "alias" else candidates[role])
    _refused(prepared)
    assert prepared.opened == prepared.packets == []


@pytest.mark.parametrize("fault", ["fresh-member", "member-pin", "plan", "declaration",
                                  "policy", "input-pin", "interrupt", "close"])
def test_export_late_refusal_releases_existing_store(prepared, monkeypatch, fault):
    actual_packet = export.prepare_serving_document_packet
    interrupt = KeyboardInterrupt("synthetic export interruption")

    def packet(*args, **kwargs):
        if fault == "interrupt":
            raise interrupt
        packet = actual_packet(*args, **kwargs)
        if fault == "plan":
            return replace(packet, plan_bytes=b"synthetic crossed plan")
        if fault == "declaration":
            raw = json.loads(packet.declaration_bytes)
            raw["config"] = str(prepared.dest / "synthetic-crossed")
            return replace(packet, declaration_bytes=json.dumps(raw).encode())
        return packet

    observe = export.reopen._observe_complete

    def complete(*args, **kwargs):
        result = observe(*args, **kwargs)
        if prepared.packets and fault == "fresh-member":
            return (replace(result[0], accepted_member_sha256="c" * 64), *result[1:])
        if prepared.packets and fault == "policy":
            raw = json.loads(prepared.case.paths["authority"].read_bytes())
            raw["policy"] = "sha256:" + "c" * 64
            _write(prepared.case.paths["authority"], raw)
        if prepared.packets and fault == "input-pin":
            _write(prepared.input, b"{}")
        return result

    actual_close = Store.close

    def close(store):
        actual_close(store)
        if store._existing and fault in {"interrupt", "close"}:
            if fault == "interrupt":
                raise SystemExit("synthetic late close interruption")
            raise OSError("synthetic late close fault")

    if fault == "member-pin":
        prepared.manifest["jobs"][0]["member_sha256"] = "c" * 64
    monkeypatch.setattr(export, "prepare_serving_document_packet", packet)
    monkeypatch.setattr(export.reopen, "_observe_complete", complete)
    monkeypatch.setattr(Store, "close", close)
    if fault == "interrupt":
        with pytest.raises(KeyboardInterrupt) as caught:
            _prepare(prepared)
        assert caught.value is interrupt
    else:
        _refused(prepared)
    assert prepared.opened and all(store._closed for store in prepared.opened)
    assert not list(prepared.dest.iterdir())
