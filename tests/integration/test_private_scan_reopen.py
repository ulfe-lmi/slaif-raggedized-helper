"""Fresh supervised citation reopens over synthetic retained and original stores."""

from contextlib import closing
from dataclasses import replace
from hashlib import sha256
import json
from time import monotonic

import pytest

from slaif_raggedized_helper import private_scan_reopen as reopen
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_online_page_inventory import PageInventory
from slaif_raggedized_helper.private_page_observation_record import page_work_key
from slaif_raggedized_helper.private_page_transcription import PageQuote
from slaif_raggedized_helper.private_page_visual_blocks import read_reviewed_page_blocks
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_policy_payload import (
    PayloadInstallOutcome,
    install_policy_payload,
)
from slaif_raggedized_helper.private_scan_answer import ScanLineAnswer
from slaif_raggedized_helper.private_visual_lookup import VisualHit
from slaif_raggedized_helper.private_visual_quote import build_visual_quote_request
from slaif_raggedized_helper.provenance_records import Restrictions, catalog
from slaif_raggedized_helper.schema import fingerprint
from slaif_raggedized_helper.source_admission import OriginalStore
import test_private_policy_fixed_end_composition as publications
import test_private_scan_answer_journey as journey

scan = journey.scan
_TOKEN = publications.SUPPLIED
_REFUSAL = "^private scan citation reopen refused$"


@pytest.fixture
def held(scan):
    page = scan.pages[0]
    end = monotonic() + 15.0
    dependency, blocks = read_reviewed_page_blocks(
        scan.root, page.manifest_id, page.work, revision=page.revision,
        authorize=lambda work, cutoff: work == page.work and cutoff == end, end=end,
    )
    binding = page.work.binding
    scope, = catalog((page.revision,))
    request = build_visual_quote_request(
        binding, question=journey._QUESTION, model=scan.model, request_id=journey._REQUEST_ID,
        max_output_tokens=64, deadline_seconds=5.0,
    )
    observation = PageQuote(
        binding, request.request_id, blocks[0].text, scan.backend,
        scan.model, scan.projector, fingerprint(request.items[0].text), None,
    )
    hit = VisualHit(
        page.revision.revision_id, binding.page_number, binding.image_ref.image_id,
        page.manifest_id, page_work_key(page.work), dependency.extraction_id,
        scope, blocks, 1.0,
    )
    with closing(OriginalStore._open_existing(scan.root, end=end)) as originals:
        yield ScanLineAnswer(hit, blocks[0], observation), page, originals, end


@pytest.fixture
def publish(tmp_path, held):
    answer, _, _, _ = held
    root = tmp_path / "policy"
    root.mkdir(mode=0o700)

    def install(*, operations=("sources:read",), digest=None):
        scope = answer.hit.scope
        expected = journey._scope_fingerprint(scope)[7:] if digest is None else digest
        raw = publications.encode_policy([
            ("citation-reader", sha256(_TOKEN).digest(), operations,
             ("scans",), ("1",), ("staff",)),
        ], [(scope.document_id, [(scope.revision_id, expected)])])
        receipt = install_policy_payload(raw, directory=str(root), deadline_ms=10000)
        assert receipt.outcome is PayloadInstallOutcome.INSTALLED
        publications._publish_selection(root, 1, raw)
        return PolicyCaptureReader(str(root)), lambda: publications._publish_selection(root, 2, raw)

    return install


def _unexpected(*args, **kwargs):
    pytest.fail("operation reached a protected stage after refusal")


def _run(scan, held, reader, **overrides):
    answer, page, originals, end = held
    options = dict(
        reader=reader, supplied_bytes=_TOKEN, restrictions=scan.restrictions,
        authorize=lambda candidate, cutoff: candidate == page and cutoff == end,
        inventory=scan.inventory, originals=originals, request_id=journey._REQUEST_ID,
        byte_ceiling=4096, image_ceiling=len(journey._PNG), end=end,
    )
    return reopen.reopen_scan_citation(scan.root, answer, page, **(options | overrides))


def _refused(scan, held, reader, **overrides):
    with pytest.raises(ValueError, match=_REFUSAL) as caught:
        _run(scan, held, reader, **overrides)
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize("reason", ["wrong-token", "digest", "restriction", "expired", "request"])
def test_admission_refusal_precedes_review_and_material(scan, held, publish, monkeypatch, reason):
    reader, _ = publish(digest="0" * 64 if reason == "digest" else None)
    monkeypatch.setattr(PageInventory, "lookup", _unexpected)
    monkeypatch.setattr(Store, "load", _unexpected)
    monkeypatch.setattr(OriginalStore, "read_verified", _unexpected)
    options = {
        "wrong-token": {"supplied_bytes": publications.SUPPLIED_OTHER},
        "restriction": {"restrictions": Restrictions(schema_version=1, versions=("2",))},
        "expired": {"end": monotonic() - 0.1},
        "request": {"request_id": "unrelated-answer"},
    }
    _refused(scan, held, reader, authorize=_unexpected, **options.get(reason, {}))


@pytest.mark.parametrize("change", ["review", "policy", "page", "answer", "deadline"])
def test_first_review_refuses_without_accessing_material(scan, held, publish, monkeypatch, change):
    answer, page, _, end = held
    reader, change_selection = publish()
    monkeypatch.setattr(PageInventory, "lookup", _unexpected)
    monkeypatch.setattr(Store, "load", _unexpected)
    calls = []

    def authorize(candidate, cutoff):
        calls.append(candidate)
        assert candidate == page and candidate is not page and cutoff == end
        if change == "policy":
            change_selection()
        elif change == "page":
            object.__setattr__(candidate, "manifest_id", "0" * 64)
        elif change == "answer":
            object.__setattr__(answer.block, "text", "changed text")
        elif change == "deadline":
            monkeypatch.setattr(reopen, "monotonic", lambda: end)
        return change != "review"

    _refused(scan, held, reader, authorize=authorize)
    assert len(calls) == 1


@pytest.mark.parametrize("conflict", ["wrong-page", "png-drift", "image-cap", "missing-original"])
def test_inventory_and_original_disagreement_precede_manifest_read(
    scan, held, publish, monkeypatch, tmp_path, conflict,
):
    _, page, _, end = held
    reader, _ = publish()
    monkeypatch.setattr(Store, "load", _unexpected)
    if conflict == "missing-original":
        root = str(tmp_path / "empty-originals")
        with closing(OriginalStore(root)):
            pass
        with closing(OriginalStore._open_existing(root, end=end)) as originals:
            _refused(scan, held, reader, originals=originals)
    elif conflict == "image-cap":
        _refused(scan, held, reader, image_ceiling=len(journey._PNG) - 1)
    else:
        selected = page.work.binding.image_ref.image_id
        if conflict == "wrong-page":
            other = scan.pages[1].work.binding.image_ref.image_id
            record = scan.inventory.lookup(other)
        else:
            record = scan.inventory.lookup(selected)
            record = replace(record, png=record.png[:-1] + bytes([record.png[-1] ^ 1]))
        monkeypatch.setattr(PageInventory, "lookup", lambda inventory, image_id: record)
        _refused(scan, held, reader)


def test_manifest_read_withdrawal_prevents_staging(scan, held, publish, monkeypatch):
    _, page, _, end = held
    reader, _ = publish()
    load = Store.load
    current = True
    approvals = []

    def withdraw(store, locator):
        nonlocal current
        assert locator == page.manifest_id
        snapshot = load(store, locator)
        current = False
        return snapshot

    def authorize(candidate, cutoff):
        assert candidate == page and cutoff == end
        approvals.append(current)
        return current

    monkeypatch.setattr(Store, "load", withdraw)
    _refused(scan, held, reader, authorize=authorize)
    assert approvals == [True, True, False]


def test_interruption_preserves_identity_and_clears_bytes(scan, held, publish, monkeypatch):
    reader, _ = publish()
    interrupted = KeyboardInterrupt()

    def interrupt(*args, **kwargs):
        raise interrupted

    monkeypatch.setattr(PolicyCaptureReader, "capture", interrupt)
    with pytest.raises(KeyboardInterrupt) as caught:
        _run(scan, held, reader)
    assert caught.value is interrupted
    frame, = [entry.frame for entry in caught.traceback if entry.name == "reopen_scan_citation"]
    assert frame.f_locals["supplied_bytes"] is None


@pytest.mark.parametrize("after_stage", ["return", "review", "policy", "deadline"])
def test_real_citation_stage_final_guard(scan, held, publish, monkeypatch, after_stage):
    from slaif_raggedized_helper import private_scan_citation as citation

    answer, page, originals, end = held
    reader, change_selection = publish()
    stage = citation.stage_scan_citation
    current = True
    stages = []
    original_reads = []
    original_read = OriginalStore.read_verified

    def read(owner, revision, *, max_bytes):
        if owner is originals:
            assert revision == page.revision.revision_id
            original_reads.append(revision)
        return original_read(owner, revision, max_bytes=max_bytes)

    def stage_and_change(candidate, approved_page, **kwargs):
        nonlocal current
        assert candidate == answer and approved_page == page
        assert kwargs["blocks"] == answer.hit.blocks and kwargs["blocks"] is not answer.hit.blocks
        staged = stage(candidate, approved_page, **kwargs)
        stages.append(staged)
        if after_stage == "review":
            current = False
        elif after_stage == "policy":
            change_selection()
        elif after_stage == "deadline":
            monkeypatch.setattr(reopen, "monotonic", lambda: end)
        return staged

    def authorize(candidate, cutoff):
        assert candidate == page and cutoff == end
        return current

    monkeypatch.setattr(OriginalStore, "read_verified", read)
    monkeypatch.setattr(citation, "stage_scan_citation", stage_and_change)
    if after_stage == "return":
        result = _run(scan, held, reader, authorize=authorize)
        assert stages == [result]
        body = json.loads(result)
        assert body["request_id"] == journey._REQUEST_ID
        assert body["document_revision"] == page.revision.revision_id
        assert body["image_path"] == "/v1/images/" + page.work.binding.image_ref.image_id
        assert body["excerpt"] == answer.block.text and body["origin"] == "visual_transcription"
        assert body["uncertainty"] == answer.block.uncertainty
        assert body["source_span"] == {
            "block_id": answer.block.block_id, "start": 0,
            "end": len(answer.block.text), "anchor": answer.block.anchor,
        }
    else:
        _refused(scan, held, reader, authorize=authorize)
    assert len(stages) == 1 and original_reads == [page.revision.revision_id]
    assert not originals._closed
