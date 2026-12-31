"""Owned span dispatch with prepared pages and current synthetic policy."""

import inspect
import json
import time
from contextlib import closing
from hashlib import sha256

import pytest
import test_enriched_native_page_snapshot as snapshot_fixture
import test_private_online_owned_store_span as owned
import test_private_online_serving_native_page as native
from test_private_online_checked_page_journey import _make_page, _publish_allowed_pdf
from test_private_online_serving_native_page import pdf_stores  # noqa: F401

from slaif_raggedized_helper import citation_registry
from slaif_raggedized_helper import private_online_serving_connection as serving
from slaif_raggedized_helper import private_online_source_address as addresses
from slaif_raggedized_helper import private_online_source_route as route
from slaif_raggedized_helper.config import ServingStoreRootsConfig
from slaif_raggedized_helper.private_online_page_inventory import prepare_page_inventory
from slaif_raggedized_helper.private_online_page_links import PageLinks
from slaif_raggedized_helper.private_online_revision_binding import _binding_from_verified_revision
from slaif_raggedized_helper.private_online_serving_pages import ServingPages
from slaif_raggedized_helper.private_online_serving_stores import (
    PageStoreCustody,
    RetainedSpanStoreCustody,
)


@pytest.fixture
def published_span(pdf_stores, tmp_path, server, monkeypatch):  # noqa: F811
    monkeypatch.setattr(snapshot_fixture, "publish_pdf", _publish_allowed_pdf)
    with closing(snapshot_fixture.native_page_snapshot.__wrapped__(
        pdf_stores, tmp_path, server, monkeypatch,
    )) as snapshots:
        snapshot = next(snapshots)
        snapshot["owner"].close()
        roots = ServingStoreRootsConfig(
            originals=str(pdf_stores[1]),
            derived=str(pdf_stores[2]),
            snapshots=snapshot["root"],
        )
        yield snapshot, roots
        assert next(snapshots, None) is None


@pytest.mark.parametrize("case", (
    "linked", "absent", "denied", "changed", "plain-fit", "below-linked-fit", "linked-fit",
))
def test_owned_span_page_discovery(published_span, tmp_path, monkeypatch, case):
    snapshot, roots = published_span
    bundle = snapshot["bundle"]
    revision_id = bundle.revision.revision_id
    catalog = snapshot["catalog"]
    row, = catalog.rows
    block = next(block for block in bundle.blocks if block.page_ref == "page:2")
    selector = citation_registry.select_span(
        bundle.scope.document_id, catalog.snapshot_id, revision_id, block.block_id,
        bundle.dependency.extraction_id, block.anchor, 0, len(block.text), len(block.text),
        sha256(block.text.encode()).hexdigest(), bundle.scope,
    )
    span_id = citation_registry.span_id(selector)
    binding = addresses.SourceAddressBinding(
        revision_id, span_id, selector, bundle.target.chunk_id, row.representation_id,
        catalog.snapshot_id, catalog.catalog_id,
    )
    owner = addresses.SourceAddressOwner(1)
    key = (revision_id, span_id)
    assert addresses._commit(owner, [(key, binding)], {key: binding}).bindings == (binding,)

    policy = native.answer_fixture
    documents = policy._policy_documents(snapshot["held"].data.membership.entries)
    allowed = native.SOURCE_PRINCIPAL
    denied = (*allowed[:-1], ())
    root, initial = policy._install_policy(
        tmp_path, "span-policy", [denied if case == "denied" else allowed], documents,
    )
    policy._publish_selection(root, 1, initial)
    reader = policy._reader(root)
    end = time.monotonic() + 25.0
    record = _make_page(bundle)
    page_custody = PageStoreCustody()
    pages = ServingPages(prepare_page_inventory(
        (record,), max_pages=1, max_bytes=len(record.png), end=end,
    ), page_custody)
    bindings = {revision_id: _binding_from_verified_revision(bundle.revision, revision_id)}
    span_custody = RetainedSpanStoreCustody()
    opens = owned._spy_existing_opens(monkeypatch)
    # Exact staged sizes of this fixed excerpt and request identity.
    plain_size, linked_size = 407, 498
    body_cap = {
        "plain-fit": plain_size, "below-linked-fit": linked_size - 1, "linked-fit": linked_size,
    }.get(case, owned.BODY_CEILING)
    forwarded, selected, staged = [], [], []
    source_entry = route.read_historical_source_route_owned_pair
    select = PageLinks.image_id_for
    stage = route.ssw.stage_source_span_wire

    def observe_forwarding(*args, **kwargs):
        forwarded.append(kwargs["page_links"])
        return source_entry(*args, **kwargs)

    def observe_selection(context, span, authorization, *, end):
        assert context is forwarded[0]
        assert context.pages is pages and context.revision_bindings is bindings
        assert context.byte_ceiling == owned.CEILING
        assert context.body_cap_bytes == body_cap
        assert end is cutoff
        assert span.anchor == "page:2"
        image_id = select(context, span, authorization, end=end)
        selected.append(image_id)
        return image_id

    def observe_staging(*args, **kwargs):
        result = stage(*args, **kwargs)
        staged.append(kwargs)
        if case == "changed":
            narrowed = policy.encode_policy([denied], documents)
            receipt = native.policy_payload.install_policy_payload(
                narrowed, directory=str(root), deadline_ms=5_000,
            )
            assert receipt.outcome.value == "INSTALLED"
            policy._publish_selection(root, 2, narrowed)
        return result

    monkeypatch.setattr(route, "read_historical_source_route_owned_pair", observe_forwarding)
    monkeypatch.setattr(PageLinks, "image_id_for", observe_selection)
    monkeypatch.setattr(route.ssw, "stage_source_span_wire", observe_staging)
    handoff = owned._direct_handoff(
        revision_id, span_id, end, supplied_form=native.SOURCE_SUPPLIED,
    )
    cutoff = end
    dispatch_options = {
        parameter.name: None
        for parameter in inspect.signature(serving._dispatch).parameters.values()
        if parameter.kind is inspect.Parameter.KEYWORD_ONLY
    }
    dispatch_options.update(
        snapshot["declarations"], body_cap_bytes=body_cap,
        store_root=roots.snapshots, store_roots=roots, address_owner=owner,
        byte_ceiling=owned.CEILING, reader=reader, revision_bindings=bindings,
        span_store_custody=span_custody, page_records=None if case == "absent" else pages,
    )
    result = serving._dispatch(handoff, owned.SPAN_REQUEST_ID, end, **dispatch_options)

    image_id = record.binding.image_ref.image_id
    assert span_custody.pair is page_custody.pair is None
    if case == "denied":
        assert opens == selected == staged == []
    else:
        assert [opening[0] for opening in opens] == ["original", "derived"]
    if case == "absent":
        assert forwarded == [None] and selected == [] and staged == [{}]
    else:
        assert len(forwarded) == 1 and type(forwarded[0]) is PageLinks
    if case not in ("absent", "denied"):
        assert selected == [image_id] and staged == [{"image_id": image_id}]
    if case not in ("denied", "changed"):
        assert result.status == 200
        document = json.loads(result.body)
        assert document["excerpt"] == block.text
        if case in ("linked", "linked-fit"):
            assert len(result.body) == linked_size
            assert document["image_path"] == f"/v1/images/{image_id}"
        else:
            assert len(result.body) == plain_size and "image_path" not in document
    else:
        assert result.status == 404
        assert b"image_path" not in result.body and block.text.encode() not in result.body
