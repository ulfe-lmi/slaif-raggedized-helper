"""Reviewed scan source validation with disposable separate store roles."""

from contextlib import closing
from dataclasses import replace
from pathlib import Path

import pytest

from slaif_raggedized_helper import private_scan_roster_sources as sources
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_page_observation_store import publish_observation
from slaif_raggedized_helper.private_page_transcription import (
    PageObservation,
    build_page_transcription_request,
)
from slaif_raggedized_helper.private_page_transcription_output import PageTranscription
from slaif_raggedized_helper.private_visual_lookup import ReviewedPage
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.schema import fingerprint
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_scan_answer_journey import _scope_fingerprint
from test_private_scan_owned_journey import (
    owned_scan,  # noqa: F401 - shared fixture
    scan,  # noqa: F401 - shared fixture
    serving,  # noqa: F401 - shared fixture
)


def _options(owned, authorize):
    return dict(
        originals_root=owned.roots.originals, derived_root=owned.roots.derived,
        aggregate_read_cap=len(owned.serving.scan.original),
        authorize_review=authorize, end=owned.serving.end,
    )


def _refused(pages, options):
    with pytest.raises(ValueError, match=r"^private scan roster sources refused$") as caught:
        sources.verify_scan_sources(pages, **options)
    assert caught.value.__cause__ is caught.value.__context__ is None


def _second_document(owned, tmp_path):
    chosen = owned.serving.chosen
    original = owned.serving.scan.original
    (tmp_path / chosen.revision.source.relative_path).write_bytes(original)
    with closing(OriginalStore(owned.roots.originals)) as store:
        revision = store.admit(
            tmp_path, chosen.revision.source.model_copy(update={"logical_id": "synthetic-second"}),
        )
    scope, = catalog((revision,))
    work = replace(
        chosen.work, scope_fingerprint=_scope_fingerprint(scope),
        binding=replace(chosen.work.binding, source_revision=revision.revision_id),
    )
    request = build_page_transcription_request(
        work.binding, model=work.model, request_id="synthetic-second-review",
        max_output_tokens=32, deadline_seconds=1.0,
    )
    observation = PageObservation(
        work.binding, request.request_id, PageTranscription(("Reviewed second page.",), False),
        work.backend_fingerprint, work.model, work.projector_fingerprint,
        fingerprint(request.items[0].text), None,
    )
    with closing(Store(owned.roots.derived)) as store:
        manifest = publish_observation(store, work, observation)
    return ReviewedPage(manifest, work, revision), scope


@pytest.mark.parametrize("short", [False, True])
def test_roster_counts_exact_bytes_once_per_revision(owned_scan, tmp_path, monkeypatch, short):  # noqa: F811
    owned = owned_scan
    chosen, other, _ = owned.serving.scan.pages
    second, second_scope = _second_document(owned, tmp_path)
    pages = (chosen, other, second)
    prepared, reviews, closed_originals, closed_derived = [], [], [], []
    real_prepare = sources._prepare_revision_binding_fixed_end
    original_close, derived_close = OriginalStore.close, Store.close

    def prepare(root, revision_id, *, read_cap, end):
        assert root == owned.roots.originals and end is options["end"]
        prepared.append((revision_id, read_cap))
        return real_prepare(root, revision_id, read_cap=read_cap, end=end)

    def close_original(store):
        original_close(store)
        closed_originals.append(store)

    def close_derived(store):
        derived_close(store)
        closed_derived.append(store)

    def authorize(page, end):
        assert any(page is expected for expected in pages) and end is options["end"]
        assert len(closed_originals) == 2 and all(store._closed for store in closed_originals)
        reviews.append(page)
        return True

    options = _options(owned, authorize)
    size = options["aggregate_read_cap"]
    options["aggregate_read_cap"] = 2 * size - short
    monkeypatch.setattr(sources, "_prepare_revision_binding_fixed_end", prepare)
    monkeypatch.setattr(OriginalStore, "close", close_original)
    monkeypatch.setattr(Store, "close", close_derived)
    first_id, second_id = chosen.revision.revision_id, second.revision.revision_id
    if short:
        _refused(pages, options)
        assert prepared == [(first_id, 2 * size - 1)]
        assert len(closed_originals) == 1 and reviews == closed_derived == []
    else:
        bindings = sources.verify_scan_sources(pages, **options)
        assert list(bindings) == [first_id, second_id]
        assert bindings[first_id] == owned.revisions[first_id]
        assert bindings[second_id].revision == second.revision
        assert bindings[second_id].scope == second_scope
        assert prepared == [(first_id, 2 * size), (second_id, size)]
        assert reviews[-3:] == list(pages) and all(reviews.count(page) > 1 for page in pages)
        assert len(closed_derived) == 3 and all(store._closed for store in closed_derived)


@pytest.mark.parametrize("case", [
    "duplicate", "conflict", "same-root", "missing-original", "manifest", "work",
    "withdrawn", "final-withdrawal", "non-bool", "mutation", "binding-mutation",
    "expired", "late", "interrupt",
])
def test_roster_refusals_and_clean_reopen(owned_scan, monkeypatch, case):  # noqa: F811
    owned = owned_scan
    chosen, other, narrow = owned.serving.scan.pages
    blob = Path(owned.roots.originals) / "blobs" / chosen.revision.blob
    moved_blob = blob.with_name("synthetic-unavailable")
    mutable_page = replace(other)
    interruption = KeyboardInterrupt("synthetic scan review interruption")
    prepared, reviews = [], []
    real_prepare = sources._prepare_revision_binding_fixed_end

    def prepare(*args, **kwargs):
        result = real_prepare(*args, **kwargs)
        prepared.append(result)
        return result

    def authorize(page, cut):
        assert cut is options["end"]
        reviews.append(page)
        if case == "withdrawn" and len(reviews) > 1:
            return False
        if case == "final-withdrawal" and page is chosen and other in reviews:
            return False
        if case == "non-bool":
            return 1
        if case == "mutation":
            object.__setattr__(mutable_page, "manifest_id", "0" * 64)
        if case == "binding-mutation":
            object.__setattr__(prepared[0], "scope", owned.serving.narrow_scope)
        if case == "late":
            mutation.setattr(sources, "monotonic", lambda: cut)
        if case == "interrupt":
            raise interruption
        return True

    options = _options(owned, authorize)
    pages = (chosen, mutable_page if case == "mutation" else other)
    monkeypatch.setattr(sources, "_prepare_revision_binding_fixed_end", prepare)
    with monkeypatch.context() as mutation:
        if case == "duplicate":
            pages = (chosen, chosen)
        if case == "conflict":
            pages = (chosen, narrow)
        if case == "same-root":
            options["derived_root"] = options["originals_root"]
        if case == "manifest":
            pages = (replace(chosen, manifest_id=other.manifest_id),)
        if case == "work":
            pages = (replace(chosen, work=replace(
                chosen.work, producer_fingerprint=fingerprint("synthetic unreviewed producer"),
            )),)
        if case == "expired":
            mutation.setattr(sources, "monotonic", lambda: options["end"])
        if case == "missing-original":
            blob.rename(moved_blob)
        try:
            if case == "interrupt":
                with pytest.raises(KeyboardInterrupt) as caught:
                    sources.verify_scan_sources(pages, **options)
                assert caught.value is interruption
            else:
                _refused(pages, options)
        finally:
            if case == "missing-original":
                moved_blob.rename(blob)

    if case in ("duplicate", "conflict", "same-root", "missing-original", "expired"):
        assert prepared == reviews == []
    if case in ("mutation", "binding-mutation", "late", "interrupt"):
        assert reviews == [chosen]
    if case == "withdrawn":
        assert reviews == [chosen, chosen]
    if case == "final-withdrawal":
        assert reviews[-1] is chosen and other in reviews[:-1]

    recovered = sources.verify_scan_sources(
        (chosen, other), **_options(owned, lambda page, end: True),
    )
    revision_id = chosen.revision.revision_id
    assert recovered == {revision_id: owned.revisions[revision_id]}
