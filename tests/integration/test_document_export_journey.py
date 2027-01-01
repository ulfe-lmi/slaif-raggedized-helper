"""Export completed synthetic document jobs through the installed command."""

from hashlib import sha256
import json
from pathlib import Path
import shutil
import stat
import subprocess
from time import monotonic

import pytest

from slaif_raggedized_helper.private_online_serving_document_packet import (
    prepare_serving_document_packet,
)
from slaif_raggedized_helper.private_online_serving_job_batch_file import (
    read_approved_serving_job_batch,
)
from slaif_raggedized_helper.private_online_serving_job_batch_wire import (
    prepare_serving_job_batch_wire,
)
from test_contextualization_command_input import _write_private
from test_document_reopen_journey import completed_pair, selection, text_bundle
from test_document_review_command import _inventory, _wire

__all__ = ["completed_pair", "selection", "text_bundle"]


def _export(path, digest):
    command = shutil.which("raggedized")
    assert command is not None, "run with the supported installed console on PATH"
    return subprocess.run(
        [command, "document", "export", "--input", path, "--input-sha256", digest],
        capture_output=True, timeout=35, check=False,
    )


def _manifest(root, completed, order):
    _, selection_path, selection_sha256, pins, _, _, receipts, _ = completed
    root.mkdir(mode=0o700)
    destination = root / "export"
    destination.mkdir(mode=0o700)
    identity = destination.stat()
    rows = []
    for index in order:
        pin, receipt = pins[index], receipts[index]
        rows.append({
            "approval_path": pin[0], "approval_sha256": pin[1],
            "job_id": receipt["job_id"], "member_sha256": receipt["member_sha256"],
            "output_root": str(root / f"later-output-{index}"),
        })
    raw = _wire({
        "schema": 1, "selection_path": selection_path, "selection_sha256": selection_sha256,
        "directory": str(destination), "directory_device": identity.st_dev,
        "directory_inode": identity.st_ino, "jobs": rows,
    })
    path = _write_private(root / "input", "export.json", raw)
    return path, sha256(raw).hexdigest(), destination, rows


def _source_state(completed):
    bundle, path, _, pins, approvals, _, _, _ = completed
    return _inventory(
        Path(bundle[0]), Path(bundle[1]), Path(path),
        *(Path(pin[0]).parent for pin in pins),
        *(Path(approval.journal_root) for approval in approvals),
    )


@pytest.mark.parametrize("selection", ["text"], indirect=True)
def test_installed_export_keeps_reverse_order_and_explicit_subset(completed_pair, tmp_path):
    bundle, _, _, _, approvals, plans, receipts, peer = completed_pair
    before = _source_state(completed_pair)
    requests = tuple(peer.requests)

    for name, order in (("reverse", (1, 0)), ("subset", (0,))):
        path, digest, destination, rows = _manifest(tmp_path / name, completed_pair, order)
        result = _export(path, digest)
        assert (result.returncode, result.stderr) == (0, b""), result.stderr
        batch = destination / "jobs.json"
        raw = batch.read_bytes()
        batch_digest = sha256(raw).hexdigest()
        assert result.stdout == _wire({
            "schema": 1, "status": "PREPARED", "rows": len(order), "batch_sha256": batch_digest,
        })

        references = []
        filenames = {"jobs.json"}
        end = monotonic() + 10.0
        for ordinal, (index, row) in enumerate(zip(order, rows, strict=True), start=1):
            plan = destination / f"plan-{ordinal:03d}.json"
            declaration = destination / f"declaration-{ordinal:03d}.json"
            filenames.update((plan.name, declaration.name))
            approved = json.loads(Path(row["approval_path"]).read_bytes())
            chunk = json.loads(plans[index])["targets"][0]["chunk_id"]
            packet = prepare_serving_document_packet(
                *bundle, chunk, approval=approvals[index], end=end,
                declaration_path=str(declaration), plan_path=str(plan),
                config_path=approved["config_path"], output_root=row["output_root"],
            )
            assert plan.read_bytes() == plans[index] == packet.plan_bytes
            assert declaration.read_bytes() == packet.declaration_bytes
            assert packet.reference.job_id == receipts[index]["job_id"]
            references.append(packet.reference)
            assert not Path(row["output_root"]).exists()
        assert {file.name for file in destination.iterdir()} == filenames
        for file in destination.iterdir():
            mode = file.lstat().st_mode
            assert stat.S_ISREG(mode) and stat.S_IMODE(mode) & 0o077 == 0
        assert prepare_serving_job_batch_wire(tuple(references)) == (raw, batch_digest)
        assert read_approved_serving_job_batch(str(batch), batch_digest, end) == tuple(references)
        assert _source_state(completed_pair) == before and tuple(peer.requests) == requests


@pytest.mark.parametrize("selection", ["text"], indirect=True)
@pytest.mark.parametrize("failure", ["changed-input", "changed-member", "collision"])
def test_installed_export_withholds_success_on_mismatch(completed_pair, tmp_path, failure):
    bundle, _, _, _, _, _, receipts, peer = completed_pair
    path, digest, destination, _ = _manifest(tmp_path / "attempt", completed_pair, (1, 0))
    if failure == "changed-input":
        input_file = Path(path)
        input_file.write_bytes(input_file.read_bytes() + b"\n")
    elif failure == "changed-member":
        member = Path(bundle[1]) / "derived" / "v1" / "objects" / receipts[0]["member_sha256"]
        member.write_bytes(member.read_bytes() + b"\nsynthetic changed member")
    else:
        _write_private(destination, "plan-001.json", b"existing private file")

    before = _source_state(completed_pair)
    requests = tuple(peer.requests)
    existing = _inventory(destination)
    result = _export(path, digest)
    assert (result.returncode, result.stdout, result.stderr) == (
        2, b'{"schema":1,"status":"export_refused"}\n', b"",
    )
    assert not (destination / "jobs.json").exists()
    after = _inventory(destination)
    assert all(after.get(file) == attributes for file, attributes in existing.items())
    assert _source_state(completed_pair) == before and tuple(peer.requests) == requests
