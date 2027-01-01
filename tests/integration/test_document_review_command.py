"""Offline command witness for private review of synthetic document jobs."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import time

import pytest

from slaif_raggedized_helper.private_document_job_review import prepare_document_job_review
from slaif_raggedized_helper.private_online_serving_document_annotation import (
    ServingDocumentAnnotationApproval,
)
from slaif_raggedized_helper.private_online_serving_document_packet import (
    prepare_serving_document_packet,
)
from slaif_raggedized_helper.private_online_serving_job_batch_wire import _model_record
from test_contextualization_command_input import _write_private
from test_contextualization_native_page_inputs import (
    GRANTS,
    authored_pdf as authored_pdf,
    pdf_stores as pdf_stores,
    pinned_pdf as pinned_pdf,
)
from test_document_job_review_journey import review_inputs, text_bundle as text_bundle

_REFUSAL = b'{"schema":1,"status":"review_refused"}\n'


def _wire(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode(
        "ascii"
    ) + b"\n"


def _inventory(*roots):
    entries = {}
    for root in roots:
        for path in (root, *root.rglob("*")):
            stat = path.lstat()
            entries[path] = (
                stat.st_mode, stat.st_dev, stat.st_ino,
                path.read_bytes() if path.is_file() else None,
            )
    return entries


def _invoke(*args):
    return subprocess.run(
        [sys.executable, "-B", "-m", "slaif_raggedized_helper.cli", *args],
        capture_output=True, timeout=35, check=False,
    )


def _review(path, digest, *, reverse=False):
    first = ("--input", path)
    second = ("--input-sha256", digest)
    return _invoke("document", "review", *(second + first if reverse else first + second))


def _assert_refused(result):
    assert (result.returncode, result.stdout, result.stderr) == (2, _REFUSAL, b"")


@pytest.fixture
def selection(tmp_path, request):
    if request.param == "text":
        bundle, chunks, grants = request.getfixturevalue("text_bundle")
        chunks, pin = chunks[::-1], None
    else:
        args, stored, pin = request.getfixturevalue("pinned_pdf")
        bundle, chunks, grants = args[:3], (stored.chunks[0].chunk_id,), GRANTS
    targets, options, _ = review_inputs(tmp_path, chunks, grants)
    payload = {
        "schema": 1,
        "original_root": bundle[0],
        "derived_root": bundle[1],
        "bundle_id": bundle[2],
        "authority_path": options["authority_path"],
        "authority_sha256": options["authority_sha256"],
        "model": _model_record(options["model"]),
        "sampling": {
            name: getattr(options["sampling"], name)
            for name in ("temperature", "top_p", "max_output_tokens")
        },
        "output_reserve": options["output_reserve"],
        "native_page_sha256": pin,
        "targets": [
            dict(chunk_id=chunk, journal_root=journal, journal_device=device, journal_inode=inode)
            for chunk, journal, device, inode in targets
        ],
    }
    return bundle, targets, options, payload


@pytest.mark.parametrize("selection", ["text", "native-pdf"], indirect=True)
def test_document_review_returns_exact_ordered_plans(selection, tmp_path):
    bundle, targets, options, payload = selection
    pin = payload["native_page_sha256"]
    raw = _wire(payload)
    path = _write_private(tmp_path / "input", "selection.json", raw)
    digest = sha256(raw).hexdigest()
    before = _inventory(tmp_path, *(Path(root) for root in bundle[:2]))
    expected = prepare_document_job_review(
        *bundle, targets, **options, native_page_sha256=pin, end=time.monotonic() + 30,
    )
    result = _review(path, digest, reverse=pin is not None)
    assert (result.returncode, result.stderr) == (0, b""), result.stderr
    expected_output = {
        "schema": 1, "status": "reviewed", "input_sha256": digest, "bundle_id": bundle[2],
        "authority_sha256": options["authority_sha256"], "native_page_sha256": pin,
        "jobs": [
            dict(chunk_id=row.chunk_id, job_id=row.job_id,
                 plan_sha256=sha256(row.plan_bytes).hexdigest(),
                 plan=row.plan_bytes.decode("utf-8"), journal_device=device, journal_inode=inode)
            for row, (_, _, device, inode) in zip(expected, targets, strict=True)
        ],
    }
    assert _inventory(tmp_path, *(Path(root) for root in bundle[:2])) == before

    assert result.stdout == _wire(expected_output)
    reviewed = json.loads(result.stdout)

    # The fixture independently approves an exact returned job for offline packet preparation.
    job = reviewed["jobs"][0]
    approval = ServingDocumentAnnotationApproval(
        **options, job_id=job["job_id"], plan_sha256=job["plan_sha256"],
        journal_root=targets[0][1], journal_device=job["journal_device"],
        journal_inode=job["journal_inode"],
    )
    packet = prepare_serving_document_packet(
        *bundle, job["chunk_id"], approval=approval, native_page_sha256=pin,
        declaration_path=str(tmp_path / "packet" / "declaration.json"),
        plan_path=str(tmp_path / "packet" / "plan.json"),
        config_path=str(tmp_path / "operator" / "config.json"),
        output_root=str(tmp_path / "output"),
        end=time.monotonic() + 30,
    )
    assert packet.plan_bytes == job["plan"].encode("utf-8")
    assert packet.reference.native_page_sha256 == pin
    assert packet.reference.journal_identity == (job["journal_device"], job["journal_inode"])
    assert _inventory(tmp_path, *(Path(root) for root in bundle[:2])) == before


@pytest.mark.parametrize(("selection", "case"), [
    ("text", "scope"), ("text", "changed-selection"), ("text", "journal"),
    ("text", "target"), ("native-pdf", "missing-native"), ("native-pdf", "wrong-native"),
], indirect=["selection"])
def test_document_review_refuses_without_partial_output(selection, case, tmp_path):
    bundle, _, _, original = selection
    payload = deepcopy(original)
    if case == "scope":
        authority = json.loads(Path(payload["authority_path"]).read_bytes())
        authority["grants"]["corpora"] = ["outside-fixture"]
        raw = _wire(authority)
        payload["authority_path"] = _write_private(tmp_path / "denied", "scope.json", raw)
        payload["authority_sha256"] = sha256(raw).hexdigest()
    elif case == "changed-selection":
        payload["targets"].reverse()
    elif case == "journal":
        payload["targets"][-1]["journal_inode"] += 1
    elif case == "target":
        payload["targets"][-1]["chunk_id"] = "sha256:" + "0" * 64
    elif case == "missing-native":
        payload["native_page_sha256"] = None
    else:
        pin = payload["native_page_sha256"]
        payload["native_page_sha256"] = ("0" if pin[0] != "0" else "1") + pin[1:]
    raw = _wire(payload)
    assert raw != _wire(original)
    digest = sha256(_wire(original) if case == "changed-selection" else raw).hexdigest()
    path = _write_private(tmp_path / "input", "selection.json", raw)
    before = _inventory(tmp_path, *(Path(root) for root in bundle[:2]))
    _assert_refused(_review(path, digest))
    assert _inventory(tmp_path, *(Path(root) for root in bundle[:2])) == before


@pytest.mark.parametrize("prefix", [("document",), ("document", "review")])
@pytest.mark.parametrize("flag", ["--help", "-h"])
def test_document_review_help_is_offline(prefix, flag):
    result = _invoke(*prefix, flag)
    assert (result.returncode, result.stderr) == (0, b""), result.stderr
    assert b"review" in result.stdout.lower()


@pytest.mark.parametrize("args", [
    (), ("--input", "/synthetic-private-selection"),
    ("--input", "/synthetic-private-selection", "--input-sha256", "0" * 64, "--extra"),
    ("--input", "/synthetic-private-selection", "--input", "/synthetic-other-selection",
     "--input-sha256", "0" * 64),
])
def test_document_review_rejects_malformed_arguments(args):
    _assert_refused(_invoke("document", "review", *args))
