"""Private citation staging against real, reread synthetic scan observations."""

from contextlib import closing
from dataclasses import replace
import json
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_page_observation_record import page_work_key
from slaif_raggedized_helper.private_page_observation_store import (
    publish_observation,
    read_observation,
)
from slaif_raggedized_helper.private_page_transcription import PageQuote
from slaif_raggedized_helper.private_page_visual_blocks import read_reviewed_page_blocks
from slaif_raggedized_helper.private_scan_answer import ScanLineAnswer
from slaif_raggedized_helper.private_scan_citation import stage_scan_citation
from slaif_raggedized_helper.private_visual_lookup import VisualHit
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.schema import UsageMetrics, fingerprint
import test_private_scan_answer_journey as journey

scan = journey.scan
_REQUEST = "synthetic-citation-request"
_LINE = '  Pretok črpalke "Ž" · 流量 37 L/min · 🔍  '
_REFUSED = "^private scan citation refused$"


@pytest.fixture
def prepared(scan):  # noqa: F811 - shared pytest fixture
    approved = scan.pages[0]
    end = monotonic() + 10.0

    def authorize(work, cutoff):
        return work == approved.work and cutoff == end

    observation = read_observation(
        scan.root, approved.manifest_id, approved.work, authorize=authorize, end=end,
    )

    def fresh(lines):
        transcription = replace(observation.transcription, lines=lines)
        updated = replace(observation, transcription=transcription)
        with closing(Store(scan.root)) as store:
            manifest = publish_observation(store, approved.work, updated)
        page = replace(approved, manifest_id=manifest)
        dependency, blocks = read_reviewed_page_blocks(
            scan.root, manifest, page.work, revision=page.revision, authorize=authorize, end=end,
        )
        scope, = catalog((page.revision,))
        binding = page.work.binding
        hit = VisualHit(
            page.revision.revision_id, binding.page_number, binding.image_ref.image_id,
            manifest, page_work_key(page.work), dependency.extraction_id, scope, blocks, 1.0,
        )
        quote = PageQuote(
            binding, _REQUEST, _LINE, scan.backend, scan.model, scan.projector,
            fingerprint("synthetic-answer-prompt"), UsageMetrics(input_tokens=31, output_tokens=0),
        )
        return ScanLineAnswer(hit, blocks[0], quote), page, blocks

    answer, page, blocks = fresh((_LINE, "Mark: [unreadable]"))
    return SimpleNamespace(
        answer=answer, page=page, blocks=blocks, fresh=fresh, narrower=scan.pages[2],
    )


def _stage(prepared, **changes):
    arguments = dict(
        answer=prepared.answer, page=prepared.page, request_id=_REQUEST,
        blocks=prepared.blocks, byte_ceiling=4096,
    )
    return stage_scan_citation(**(arguments | changes))


def _assert_refused(prepared, **changes):
    with pytest.raises(ValueError, match=_REFUSED) as caught:
        _stage(prepared, **changes)
    assert type(caught.value) is ValueError
    assert caught.value.__cause__ is caught.value.__context__ is None


def test_exact_projection_and_literal_codepoint_span(prepared):
    answer, page = prepared.answer, prepared.page
    payload = _stage(prepared)
    assert type(payload) is bytes and _LINE.strip().split()[0].encode("utf-8") in payload
    assert json.loads(payload) == {
        "request_id": _REQUEST,
        "document_id": page.revision.source.logical_id,
        "document_revision": page.revision.revision_id,
        "product_version": page.revision.source.version,
        "page_number": page.work.binding.page_number,
        "image_path": f"/v1/images/{page.work.binding.image_ref.image_id}",
        "excerpt": _LINE, "origin": "visual_transcription",
        "uncertainty": "reviewed visual transcription with unreadable material",
        "source_span": {"block_id": answer.block.block_id, "start": 0, "end": len(_LINE),
                        "anchor": "page:1:line:1"},
    }
    assert len(_LINE) < len(_LINE.encode("utf-8"))
    assert payload == _stage(prepared, byte_ceiling=len(payload))
    _assert_refused(prepared, byte_ceiling=len(payload) - 1)


@pytest.mark.parametrize("cap", [True, 0, -1, 2000.0, "2000"])
def test_ceiling_requires_exact_positive_integer(prepared, cap):
    _assert_refused(prepared, byte_ceiling=cap)


@pytest.mark.parametrize(("field", "value"), [
    ("page_number", True), ("page_number", 2), ("score", True), ("score", float("nan")),
    ("image_id", "0" * 64), ("manifest_id", "0" * 64),
    ("revision_id", fingerprint("different revision")),
    ("extraction_id", fingerprint("different extraction")),
    ("work_key", fingerprint("different work")),
])
def test_hit_keys_must_match_prepared_page(prepared, field, value):
    hit = replace(prepared.answer.hit, **{field: value})
    _assert_refused(prepared, answer=replace(prepared.answer, hit=hit))


def test_same_original_bytes_do_not_merge_reader_scopes(prepared):
    assert prepared.narrower.revision.blob == prepared.page.revision.blob
    assert prepared.narrower.revision.revision_id != prepared.page.revision.revision_id
    _assert_refused(prepared, page=prepared.narrower)
    restricted, = catalog((prepared.narrower.revision,))
    hit = replace(prepared.answer.hit, scope=restricted)
    _assert_refused(prepared, answer=replace(prepared.answer, hit=hit))


@pytest.mark.parametrize("quoted", [None, "no matching line", _LINE.strip(), "partial"])
def test_quote_must_be_one_exact_full_literal_line(prepared, quoted):
    observation = replace(prepared.answer.observation, quote=quoted)
    _assert_refused(prepared, answer=replace(prepared.answer, observation=observation))


def test_duplicate_literal_in_actual_reviewed_projection_is_refused(prepared):
    answer, page, blocks = prepared.fresh((_LINE, _LINE, "Mark: [unreadable]"))
    assert blocks[0].block_id != blocks[1].block_id
    _assert_refused(prepared, answer=answer, page=page, blocks=blocks)


def test_quote_binding_and_request_identity_must_agree(prepared):
    answer = prepared.answer
    binding = replace(answer.observation.binding, page_number=2)
    _assert_refused(prepared, answer=replace(
        answer, observation=replace(answer.observation, binding=binding),
    ))
    _assert_refused(prepared, request_id="other-request")
    _assert_refused(prepared, answer=replace(
        answer, observation=replace(answer.observation, request_id="other-request"),
    ))


@pytest.mark.parametrize("changes", [
    {"origin": "native"}, {"uncertainty": None}, {"order": False},
    {"text_sha256": "0" * 64}, {"anchor": "page:1:line:2"}, {"geometry": (0.0, 0.0, 1.0, 1.0)},
])
def test_canonical_reviewed_block_and_anchor_are_required(prepared, changes):
    answer = prepared.answer
    changed = answer.block.model_copy(update=changes)
    _assert_refused(prepared, blocks=(changed, *prepared.blocks[1:]))
    _assert_refused(prepared, answer=replace(answer, block=changed))


def test_reread_blocks_must_match_answered_projection_in_full(prepared):
    answer, page, fresh = prepared.fresh((_LINE, "Another marker"))
    _assert_refused(prepared, answer=answer, page=page, blocks=prepared.blocks)
    _assert_refused(prepared, blocks=prepared.blocks[:1])
    _assert_refused(prepared, blocks=list(prepared.blocks))
    assert _stage(prepared, answer=answer, page=page, blocks=fresh)


def test_unreadable_material_must_agree_with_projection_uncertainty(prepared):
    assert "[unreadable]" in prepared.blocks[1].text
    inconsistent = tuple(
        block.model_copy(update={"uncertainty": "reviewed visual transcription"})
        for block in prepared.blocks
    )
    hit = replace(prepared.answer.hit, blocks=inconsistent)
    answer = replace(prepared.answer, hit=hit, block=inconsistent[0])
    _assert_refused(prepared, answer=answer, blocks=inconsistent)
