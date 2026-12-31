"""Private page discovery with admitted synthetic originals and source policy."""

from dataclasses import FrozenInstanceError, replace

import pytest
from test_private_online_page_inventory import _prepare
from test_private_online_page_inventory import prepare as prepare_inventory
from test_private_online_page_link_index import _span

from slaif_raggedized_helper import private_online_page_links as links
from slaif_raggedized_helper.private_online_page_inventory import PageInventory
from slaif_raggedized_helper.private_online_revision_binding import (
    RevisionBinding,
    _binding_from_verified_revision,
)
from slaif_raggedized_helper.private_online_serving_pages import ServingPages
from slaif_raggedized_helper.private_online_serving_stores import PageStoreCustody
from slaif_raggedized_helper.private_source_read import (
    SourceReadAuthorization,
    _authorize_source_read_fixed_end,
)
from slaif_raggedized_helper.source_admission import OriginalStore

prepare = prepare_inventory


@pytest.fixture
def prepared(prepare, monkeypatch):
    reopen, first, second, events, *_ = prepare()
    request = reopen.keywords
    end = request["end"]
    authorization = _authorize_source_read_fixed_end(
        request["reader"], request["supplied_bytes"],
        end=end, document=first.document_id, revision=first.revision.revision_id,
        scope_bytes=first.scope_bytes,
    )
    bindings = {
        record.revision.revision_id: _binding_from_verified_revision(
            record.revision, record.revision.revision_id
        )
        for record in (first, second)
    }
    context = links.PageLinks(
        ServingPages(_prepare((first, second)), PageStoreCustody()),
        bindings,
        first.revision.source.size,
        len(first.png),
    )
    assert events and "original" not in events

    def unexpected_work(*args, **kwargs):
        pytest.fail("The join should perform no store I/O or policy observation")

    monkeypatch.setattr(request["reader"], "read_selection", unexpected_work)
    monkeypatch.setattr(OriginalStore, "_open_existing", unexpected_work)
    monkeypatch.setattr(OriginalStore, "read_verified", unexpected_work)
    return context, first, second, authorization, end


def _authorized_span(record, authorization):
    return _span(
        record, scope_digest=authorization.scope_digest,
        authorization_status=authorization.authorization_status,
    )


def test_exact_link_and_cross_source_refusal(prepared):
    context, first, second, authorization, end = prepared
    assert first.binding.original_sha256 == second.binding.original_sha256
    span = _authorized_span(first, authorization)
    image_id = context.image_id_for(span, authorization, end=end)
    assert type(image_id) is str
    assert image_id == first.binding.image_ref.image_id
    assert image_id not in repr(context)
    with pytest.raises(FrozenInstanceError):
        context.byte_ceiling = 1

    second_span = _authorized_span(second, authorization)
    assert context.image_id_for(second_span, authorization, end=end) is None
    for changes in (
        {"scope_digest": "0" * 64},
        {"authorization_status": "denied"},
        {"scope_sha256": _span(second).scope_sha256},
        {"source_sha256": "0" * 64},
    ):
        assert context.image_id_for(replace(span, **changes), authorization, end=end) is None


def test_ambiguous_renderings_withhold_link(prepared):
    context, first, _, authorization, end = prepared
    alternative = replace(
        first, binding=replace(first.binding, renderer_fingerprint="synthetic-alternate")
    )
    pages = ServingPages(_prepare((first, alternative)), PageStoreCustody())
    context = replace(context, pages=pages)
    span = _authorized_span(first, authorization)
    assert context.image_id_for(span, authorization, end=end) is None


def test_refuses_absent_or_malformed_setup_and_caps(prepared):
    context, first, second, authorization, end = prepared
    span = _authorized_span(first, authorization)
    wrong_descriptor = context.revision_bindings[second.revision.revision_id]
    wrong_scope = _binding_from_verified_revision(first.revision, first.revision.revision_id)
    object.__setattr__(wrong_scope, "scope", wrong_descriptor.scope)
    for changes in (
        {"pages": None},
        {"pages": object.__new__(ServingPages)},
        {"pages": ServingPages(context.pages.inventory, object.__new__(PageStoreCustody))},
        {"revision_bindings": {}},
        {"revision_bindings": None},
        {"revision_bindings": {span.revision_id: wrong_descriptor}},
        {"revision_bindings": {span.revision_id: wrong_scope}},
        {"revision_bindings": {span.revision_id: object.__new__(RevisionBinding)}},
        {"byte_ceiling": context.byte_ceiling - 1},
        {"byte_ceiling": True},
        {"body_cap_bytes": context.body_cap_bytes - 1},
        {"body_cap_bytes": 0},
    ):
        assert replace(context, **changes).image_id_for(span, authorization, end=end) is None

    assert context.image_id_for(span, object.__new__(SourceReadAuthorization), end=end) is None
    object.__delattr__(span, "authorization_status")
    assert context.image_id_for(span, authorization, end=end) is None


def test_exact_end_and_final_cutoff(prepared, monkeypatch):
    context, first, _, authorization, end = prepared
    span = _authorized_span(first, authorization)
    for changed in (end - 1.0, end + 1.0, float("nan"), float("inf"), True):
        assert context.image_id_for(span, authorization, end=changed) is None

    monkeypatch.setattr(links, "monotonic", lambda: end)
    assert context.image_id_for(span, authorization, end=end) is None

    times = iter((end - 1.0, end))
    monkeypatch.setattr(links, "monotonic", lambda: next(times))
    assert context.image_id_for(span, authorization, end=end) is None
    assert list(times) == []


def test_lookup_fault_and_interruption(prepared, monkeypatch):
    context, first, _, authorization, end = prepared
    span = _authorized_span(first, authorization)

    def ordinary_fault(*args):
        raise OSError("synthetic")

    monkeypatch.setattr(PageInventory, "page_for_span", ordinary_fault)
    assert context.image_id_for(span, authorization, end=end) is None

    interruption = KeyboardInterrupt()

    def interrupted(*args):
        raise interruption

    monkeypatch.setattr(PageInventory, "page_for_span", interrupted)
    with pytest.raises(KeyboardInterrupt) as caught:
        context.image_id_for(span, authorization, end=end)
    assert caught.value is interruption
