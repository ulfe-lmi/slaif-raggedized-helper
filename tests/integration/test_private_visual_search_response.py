"""Stage exact reviewed search JSON from freshly reopened synthetic pages."""

from dataclasses import replace
import json
from time import monotonic

import pytest

from slaif_raggedized_helper import private_visual_search_response as response
from slaif_raggedized_helper.private_online_http_response import HTTPResponseStaged
from slaif_raggedized_helper.private_page_observation_record import page_work_key
from slaif_raggedized_helper.private_page_visual_blocks import read_reviewed_page_blocks
from slaif_raggedized_helper.private_visual_lookup import ReviewedPage, VisualHit
from slaif_raggedized_helper.provenance_records import catalog
import test_private_scan_lookup_journey as lookup
from test_private_scan_lookup_journey import retained  # noqa: F401

_REQUEST = "synthetic-visual-search"
_LINE = '  Pretok črpalke "Ž" · 流量 37 L/min · 🔍  '
_REFUSED = "^private visual search response refused$"


@pytest.fixture
def reviewed(request, monkeypatch):
    monkeypatch.setattr(lookup, "_LINES", ((_LINE, "Common plate"), lookup._LINES[1]))
    root, _, records = request.getfixturevalue("retained")
    pages = tuple(ReviewedPage(*row) for row in records[:2])
    end = monotonic() + 10.0

    def reopen(page):
        return read_reviewed_page_blocks(
            root, page.manifest_id, page.work, revision=page.revision,
            authorize=lambda work, cutoff: work == page.work and cutoff == end, end=end,
        )

    hits = []
    for page in pages:
        dependency, blocks = reopen(page)
        binding = page.work.binding
        scope, = catalog((page.revision,))
        hits.append(VisualHit(
            scope.revision_id, binding.page_number, binding.image_ref.image_id,
            page.manifest_id, page_work_key(page.work), dependency.extraction_id,
            scope, blocks, 1.0,
        ))
    fresh = tuple(reopen(page)[1] for page in pages)
    return tuple(hits), pages, fresh


def _stage(evidence=((), (), ()), **changes):
    settings = dict(request_id=_REQUEST, end=monotonic() + 10.0, byte_ceiling=16384)
    return response.stage_visual_search(*evidence, **(settings | changes))


def _assert_refused(evidence=((), (), ()), **changes):
    with pytest.raises(ValueError, match=_REFUSED) as caught:
        _stage(evidence, **changes)
    assert type(caught.value) is ValueError
    assert caught.value.__cause__ is caught.value.__context__ is None


def _expected(rows):
    return {
        "request_id": _REQUEST, "status": "success", "evidence_kind": "reviewed_scan",
        "retrieval_mode": "reviewed_scan_lexical", "hits": rows,
    }


def _assert_http(staged, payload):
    assert type(staged) is HTTPResponseStaged and staged.status == 200
    assert json.loads(staged.body) == payload
    assert staged.head == (
        "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n"
        f"Content-Length: {len(staged.body)}\r\nConnection: close\r\n\r\n"
    ).encode()


def test_empty_is_success():
    _assert_http(_stage(), _expected([]))


def test_exact_ordered_multihit_projection_and_byte_bound(reviewed):
    hits, pages, fresh = reviewed
    staged = _stage(reviewed)
    rows = []
    for index, (hit, page, blocks) in enumerate(zip(hits, pages, fresh, strict=True)):
        rows.append({
            "document_id": "synthetic-scan", "document_revision": page.revision.revision_id,
            "product_version": "1", "page_number": index + 1,
            "image_path": f"/v1/images/{hit.image_id}", "lexical_score": 1.0,
            "origin": "visual_transcription",
            "uncertainty": ("reviewed visual transcription" if index == 0 else
                            "reviewed visual transcription with unreadable material"),
            "lines": [
                {"excerpt": text, "source_span": {
                    "block_id": block.block_id, "start": 0, "end": len(text),
                    "anchor": f"page:{index + 1}:line:{line_number}",
                }}
                for line_number, (text, block) in enumerate(
                    zip(lookup._LINES[index], blocks, strict=True), start=1,
                )
            ],
        })
    _assert_http(staged, _expected(rows))
    assert _LINE.encode("utf-8").replace(b'"', b'\\"') in staged.body
    assert len(_LINE.encode("utf-8")) > len(_LINE)
    assert _stage(reviewed, byte_ceiling=len(staged.body)) == staged
    _assert_refused(reviewed, byte_ceiling=len(staged.body) - 1)


@pytest.mark.parametrize(("field", "value"), [
    ("score", True), ("score", 1), ("score", float("nan")), ("score", float("inf")),
    ("score", 0.0), ("score", -1.0), ("page_number", True), ("page_number", 2),
    ("manifest_id", "0" * 64), ("work_key", "different"), ("extraction_id", "different"),
    ("image_id", "different"), ("revision_id", "different"), ("scope", object()),
    ("blocks", []),
])
def test_foreign_or_malformed_hit_is_refused(reviewed, field, value):
    hits, pages, blocks = reviewed
    _assert_refused(((replace(hits[0], **{field: value}), hits[1]), pages, blocks))


def test_crossed_foreign_and_noncanonical_evidence_is_refused(reviewed):
    hits, pages, blocks = reviewed
    _assert_refused((hits, pages[::-1], blocks))
    _assert_refused((hits, pages, blocks[::-1]))
    _assert_refused(((object(), hits[1]), pages, blocks))
    _assert_refused((hits, (object(), pages[1]), blocks))
    _assert_refused((hits, pages, ((object(),), blocks[1])))
    _assert_refused((hits, pages, (blocks[0][::-1], blocks[1])))
    for fields in ({"anchor": "page:1:line:3"}, {"uncertainty": "asserted certain"},
                   {"text": "x" * 1025}, {"origin": "native"}):
        forged = (blocks[0][0].model_copy(update=fields), blocks[0][1])
        _assert_refused(((replace(hits[0], blocks=forged), hits[1]), pages, (forged, blocks[1])))


def test_cardinality_uniqueness_and_rank_order(reviewed):
    hits, pages, blocks = reviewed
    _assert_refused((hits, pages, (blocks[0],)))
    _assert_refused((list(hits), pages, blocks))
    _assert_refused(tuple((items[0],) * 33 for items in reviewed))
    _assert_refused(tuple((items[0],) * 2 for items in reviewed))
    _assert_refused(tuple(items[::-1] for items in reviewed))
    _assert_refused(((hits[0], replace(hits[1], score=2.0)), pages, blocks))
    _assert_refused(((hits[0], replace(hits[0], score=0.5)), (pages[0],) * 2, (blocks[0],) * 2))
    staged = _stage(((replace(hits[0], score=2.0), hits[1]), pages, blocks))
    assert [row["lexical_score"] for row in json.loads(staged.body)["hits"]] == [2.0, 1.0]


def test_invalid_end_limit_and_identity():
    for changes in (
        {"end": monotonic() - 0.1}, {"end": monotonic() + 31}, {"end": float("nan")},
        {"end": 10}, {"byte_ceiling": True}, {"byte_ceiling": 1},
        {"request_id": " "}, {"request_id": "x" * 129}, {"request_id": "\ud800"},
    ):
        _assert_refused(**changes)


def test_expiry_during_projection_withholds_response(reviewed, monkeypatch):
    clock = iter((1.0, 2.0, 3.0))
    monkeypatch.setattr(response, "monotonic", lambda: next(clock))
    _assert_refused(reviewed, end=3.0)


def test_interruption_propagates(reviewed, monkeypatch):
    interruption = KeyboardInterrupt()

    def interrupt(*args):
        raise interruption

    monkeypatch.setattr(response, "_project", interrupt)
    with pytest.raises(KeyboardInterrupt) as caught:
        _stage(reviewed)
    assert caught.value is interruption
