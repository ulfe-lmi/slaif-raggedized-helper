"""Private span-to-page discovery evidence using admitted synthetic page records."""

import hashlib
from dataclasses import FrozenInstanceError, asdict, replace

import pytest
import test_private_online_page_inventory as inventory_fixture

from slaif_raggedized_helper import private_online_page_inventory as inventory
from slaif_raggedized_helper.private_citation_source import CitedOriginalSpan

prepare = inventory_fixture.prepare


def _span(record, **changes):
    """Supply nominal span metadata for the lookup-only proof."""
    return replace(
        CitedOriginalSpan(
            span_bytes=b"x",
            character_count=1,
            document_id=record.document_id,
            snapshot_id="synthetic",
            revision_id=record.revision.revision_id,
            block_id="synthetic",
            start=0,
            end=1,
            block_chars=1,
            anchor=f"page:{record.binding.page_number}",
            extraction_id="synthetic",
            text_sha256=hashlib.sha256(b"x").hexdigest(),
            scope_sha256=hashlib.sha256(record.scope_bytes).hexdigest(),
            scope_digest="synthetic",
            source_sha256=record.binding.original_sha256,
            authorization_status="authorized",
        ),
        **changes,
    )


def test_distinct_pages_return_owned_records(prepare, monkeypatch):
    _, first, *_ = prepare()
    second = replace(first, binding=replace(first.binding, page_number=2**31 - 1))
    pages = inventory_fixture._prepare((first, second))
    spans = tuple(_span(record) for record in (first, second))
    owned = tuple(pages.lookup(record.binding.image_ref.image_id) for record in (first, second))

    def unexpected_work(*_args):
        pytest.fail("Lookup should use the prepared index")

    monkeypatch.setattr(inventory, "_matches_page_png", unexpected_work)
    monkeypatch.setattr(inventory.hashlib, "sha256", unexpected_work)
    for record, span, expected in zip((first, second), spans, owned, strict=True):
        page = pages.page_for_span(span)
        assert page is expected
        assert page is not record
        assert page.binding.page_number == record.binding.page_number


@pytest.mark.parametrize(
    "anchor",
    (
        "page:2", "page:0", "page:01", "page:+1", "page:-1", "page:１",
        "page:1\n", " page:1", "page:1.0", "Page:1", "page:2147483648",
        "page:" + "9" * 5000, b"page:1", None,
    ),
)
def test_absent_or_noncanonical_anchor_returns_none(prepare, anchor):
    _, record, *_ = prepare()
    pages = inventory_fixture._prepare((record,))
    assert pages.page_for_span(_span(record, anchor=anchor)) is None


@pytest.mark.parametrize("order", ((0, 1), (1, 0), (0, 1, 2), (2, 0, 1), (1, 2, 0)))
def test_multiple_renderings_stay_ambiguous(prepare, order):
    _, record, *_ = prepare()
    renderings = (record,) + tuple(
        replace(record, binding=replace(record.binding, renderer_fingerprint=name))
        for name in ("synthetic-alt", "synthetic-third")
    )
    neighbor = replace(record, binding=replace(record.binding, page_number=2))
    records = tuple(renderings[index] for index in order) + (neighbor,)
    pages = inventory_fixture._prepare(records)
    assert pages.page_for_span(_span(record)) is None
    assert pages.page_for_span(_span(neighbor)) is pages.lookup(neighbor.binding.image_ref.image_id)
    for rendering in records:
        assert pages.lookup(rendering.binding.image_ref.image_id) is not None


def test_same_page_across_revisions_and_exact_metadata(prepare):
    _, record, other, *_ = prepare()
    pages = inventory_fixture._prepare((record, other))
    assert record.binding.original_sha256 == other.binding.original_sha256
    for original in (record, other):
        assert pages.page_for_span(_span(original)) is pages.lookup(
            original.binding.image_ref.image_id
        )

    class Text(str):
        pass

    for changes in (
        {"revision_id": other.revision.revision_id},
        {"document_id": other.document_id},
        {"source_sha256": "0" * 64},
        {"scope_sha256": _span(other).scope_sha256},
        {"anchor": Text("page:1")},
        {"document_id": Text(record.document_id)},
        {"revision_id": Text(record.revision.revision_id)},
        {"source_sha256": Text(record.binding.original_sha256)},
        {"scope_sha256": Text(_span(record).scope_sha256)},
    ):
        assert pages.page_for_span(_span(record, **changes)) is None


def test_index_is_immutable_and_requires_exact_span(prepare):
    _, record, *_ = prepare()
    pages = inventory_fixture._prepare((record,))
    span = _span(record)

    class SpanSubclass(CitedOriginalSpan):
        pass

    subclass = SpanSubclass(**asdict(span))
    assert pages.page_for_span(subclass) is None
    assert pages.page_for_span(None) is None
    assert inventory_fixture._prepare(()).page_for_span(span) is None
    with pytest.raises(FrozenInstanceError):
        pages._span_pages = {}
    with pytest.raises(TypeError):
        pages._span_pages[(span.revision_id, 1)] = None
    assert pages.page_for_span(span) is pages.lookup(record.binding.image_ref.image_id)


@pytest.mark.parametrize(
    "field", ("anchor", "document_id", "revision_id", "source_sha256", "scope_sha256")
)
def test_partial_exact_span_returns_none(prepare, field):
    _, record, *_ = prepare()
    pages = inventory_fixture._prepare((record,))
    span = _span(record)
    object.__delattr__(span, field)
    assert pages.page_for_span(span) is None


def test_unprepared_reverse_index_returns_none(prepare):
    _, record, *_ = prepare()
    pages = object.__new__(inventory.PageInventory)
    assert pages.page_for_span(_span(record)) is None
