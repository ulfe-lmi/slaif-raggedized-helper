"""Reviewed lexical search over genuine policy and separate owned stores."""

from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_visual_lookup as lookup
from slaif_raggedized_helper import private_visual_search as owner
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_online_serving_slots import admit_serving_operation
from slaif_raggedized_helper.private_page_layout import PageLayout, PageTable
from slaif_raggedized_helper.private_page_observation_store import publish_observation
from slaif_raggedized_helper.private_page_transcription import PageObservation
from slaif_raggedized_helper.private_page_transcription_request import (
    build_page_transcription_request,
)
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_policy_payload import (
    PayloadInstallOutcome,
    install_policy_payload,
)
from slaif_raggedized_helper.schema import fingerprint
from slaif_raggedized_helper.source_admission import OriginalStore
import test_private_policy_fixed_end_composition as publications
from test_private_scan_answer_journey import _LINE
from test_private_scan_owned_journey import (
    _CAP,
    _assert_settled,
    owned_scan,  # noqa: F401 - shared fixture
    scan,  # noqa: F401 - shared fixture
    serving,  # noqa: F401 - shared fixture
)
from test_private_scan_serving_journey import _assert_free
from test_private_visual_search_input import (
    _REQUEST,
    _handoff,
    _scope_rule,
    _SUPPLIED,
)


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded search reached an unrelated store or worker")


@pytest.fixture
def prepared(owned_scan, tmp_path):  # noqa: F811
    session = owned_scan.serving
    pages = session.scan.pages
    doc, pair = _scope_rule(pages[0].revision)
    _, narrow = _scope_rule(pages[-1].revision)
    policy = tmp_path / "search-policy"
    policy.mkdir(mode=0o700)
    payload = publications.encode_policy([
        ("visual-reader", sha256(_SUPPLIED).digest(), ("search", "sources:read"),
         ("other", "scans"), ("1",), ("staff",)),
    ], [(doc, sorted([pair, narrow]))])
    receipt = install_policy_payload(payload, directory=str(policy), deadline_ms=10000)
    assert receipt.outcome is PayloadInstallOutcome.INSTALLED
    publications._publish_selection(policy, 1, payload)
    reader = PolicyCaptureReader(str(policy))

    def republish():
        publications._publish_selection(policy, 2, payload)

    def build(**fields):
        end = monotonic() + 20.0
        handoff = _handoff(reader, end, **fields)
        options = dict(
            reader=reader, request_id=_REQUEST, restrictions=session.scan.restrictions,
            end=end, pool=session.pool, pages=pages, page_records=owned_scan.pages,
            store_roots=owned_scan.roots, revision_bindings=owned_scan.revisions,
            byte_ceiling=_CAP, body_cap_bytes=_CAP,
            authorize_search=lambda pages, question, phase, cutoff: True,
            current=lambda cutoff: True,
        )
        return handoff, options

    return SimpleNamespace(
        owned=owned_scan, session=session, pages=pages, build=build, republish=republish,
    )


def _refused(handoff, options):
    with pytest.raises(ValueError, match=r"^private visual search refused$") as caught:
        owner.stage_owned_visual_search(handoff, **options)
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize("limit", [1, 2])
def test_reviewed_search_scores_only_exact_eligible_pages(prepared, monkeypatch, limit):
    fx = prepared
    handoff, options = fx.build(question="RAVEN IBIS", limit=limit)
    expected = fx.pages[:2]
    reads, reopened, originals, phases = [], [], [], []
    actual_blocks = lookup.read_reviewed_page_blocks
    actual_read = OriginalStore.read_verified

    def lookup_blocks(root, manifest, work, **kwargs):
        assert root == fx.owned.roots.derived and kwargs["end"] is options["end"]
        reads.append(manifest)
        return actual_blocks(root, manifest, work, **kwargs)

    def fresh_blocks(root, manifest, work, **kwargs):
        assert root == fx.owned.roots.derived and kwargs["end"] is options["end"]
        reopened.append(manifest)
        return actual_blocks(root, manifest, work, **kwargs)

    def original(store, revision_id, *, max_bytes):
        assert fx.owned.pages.custody.pair.original is store
        assert fx.session.pool._active == 1
        originals.append((store, revision_id, max_bytes))
        return actual_read(store, revision_id, max_bytes=max_bytes)

    def approve(pages, question, phase, cutoff):
        assert question == "RAVEN IBIS" and cutoff is options["end"]
        assert phase in ("lookup", "release")
        assert all(any(page is value for value in expected) for page in pages)
        if phase == "lookup":
            assert tuple(map(id, pages)) == tuple(map(id, expected))
        phases.append((phase, pages, fx.session.pool._active))
        return True

    options["authorize_search"] = approve
    monkeypatch.setattr(lookup, "read_reviewed_page_blocks", lookup_blocks)
    monkeypatch.setattr(owner, "read_reviewed_page_blocks", fresh_blocks)
    monkeypatch.setattr(OriginalStore, "read_verified", original)
    staged = owner.stage_owned_visual_search(handoff, **options)
    assert staged.status == 200
    response = json.loads(staged.body)
    assert response["request_id"] == _REQUEST
    assert response["retrieval_mode"] == "reviewed_scan_lexical"
    assert len(response["hits"]) == limit
    assert reads == [page.manifest_id for page in expected]
    indexes = {page.work.binding.page_number: page for page in expected}
    selected = tuple(indexes[hit["page_number"]] for hit in response["hits"])
    assert reopened == [page.manifest_id for page in selected]
    assert phases[-1] == ("release", selected, 0)
    assert all(phase == "lookup" or pages == selected for phase, pages, _ in phases)
    assert all(
        hit["image_path"] == f"/v1/images/{page.work.binding.image_ref.image_id}"
        for hit, page in zip(response["hits"], selected, strict=True)
    )
    first, second = originals
    assert first[0] is second[0] and first[0]._closed
    revision = expected[0].revision
    assert first[1:] == second[1:] == (revision.revision_id, revision.source.size)
    _assert_settled(fx.owned.pages)
    _assert_free(fx.session.pool, handoff.route_admission)

    # Repeating with just the eligible pages gives the same scores and order.
    other, other_options = fx.build(question="RAVEN IBIS", limit=limit)
    other_options["pages"] = expected
    options["end"] = other_options["end"]
    assert owner.stage_owned_visual_search(other, **other_options).body == staged.body
    if limit == 2:
        assert _LINE in [line["excerpt"] for hit in response["hits"] for line in hit["lines"]]


@pytest.mark.parametrize("case", ["empty", "no-hit", "exhausted", "small-cap"])
def test_empty_and_capacity_paths_do_not_release_hits(prepared, monkeypatch, case):
    fx = prepared
    fields = {"question": "unmatchablezzxqv"} if case == "no-hit" else {"corpus_ids": ["other"]}
    handoff, options = fx.build(**fields)
    phases = []

    def authorize(pages, question, phase, cutoff):
        assert phase == "lookup" and cutoff is options["end"]
        phases.append(pages)
        return True

    options["authorize_search"] = authorize
    if case != "no-hit":
        monkeypatch.setattr(owner, "_verify_owned_page", _unexpected)
        monkeypatch.setattr(owner, "search_reviewed_pages", _unexpected)
    if case == "small-cap":
        options["body_cap_bytes"] = 32
        _refused(handoff, options)
    elif case == "exhausted":
        slot = admit_serving_operation(handoff.route_admission, options["pool"])
        try:
            staged = owner.stage_owned_visual_search(handoff, **options)
            assert staged.status == 429 and json.loads(staged.body)["code"] == "capacity-exhausted"
            assert phases == []
        finally:
            slot.release()
    else:
        staged = owner.stage_owned_visual_search(handoff, **options)
        assert staged.status == 200 and json.loads(staged.body)["hits"] == []
        if case == "empty":
            assert phases == [()]
        else:
            assert phases and all(pages == fx.pages[:2] for pages in phases)
    _assert_settled(fx.owned.pages)
    _assert_free(fx.session.pool, handoff.route_admission)


@pytest.mark.parametrize("case", [
    "profile", "policy", "request", "revision-map", "roots", "lookup-denied",
    "release-denied", "late-release", "late-profile", "deadline", "expired", "interrupted",
])
def test_changed_or_withdrawn_search_settles_without_release(prepared, monkeypatch, case):
    fx = prepared
    handoff, options = fx.build()
    attempted = []
    opened = []
    interruption = KeyboardInterrupt("synthetic reviewed search interruption")
    real_open = OriginalStore._open_existing

    def open_original(root, *, end):
        store = real_open(root, end=end)
        opened.append(store)
        return store

    def authorize(pages, question, phase, cutoff):
        attempted.append(phase)
        if phase == "lookup":
            if case == "policy":
                fx.republish()
            if case == "request":
                object.__setattr__(handoff.route_admission.request, "question", "changed question")
            if case == "revision-map":
                options["revision_bindings"].clear()
            if case == "roots":
                object.__setattr__(fx.owned.roots, "snapshots", fx.owned.roots.derived)
            if case == "deadline":
                monkeypatch.setattr(owner, "monotonic", lambda: cutoff)
            if case == "interrupted":
                raise interruption
            return case != "lookup-denied"
        return case != "release-denied" and (case != "late-release" or fx.session.pool._active == 1)

    monkeypatch.setattr(OriginalStore, "_open_existing", staticmethod(open_original))
    options["authorize_search"] = authorize
    if case == "profile":
        options["current"] = lambda cutoff: False
    if case == "late-profile":
        options["current"] = lambda cutoff: fx.session.pool._active == 1 or not opened
    if case == "expired":
        monkeypatch.setattr(owner, "monotonic", lambda: options["end"])
        monkeypatch.setattr(owner, "_live_end", lambda cutoff: False)
    if case == "interrupted":
        with pytest.raises(KeyboardInterrupt) as caught:
            owner.stage_owned_visual_search(handoff, **options)
        assert caught.value is interruption
    else:
        _refused(handoff, options)
    assert len(opened) == (0 if case in ("profile", "expired") else 1)
    assert all(store._closed for store in opened)
    if case == "late-profile":
        assert "release" in attempted
    _assert_settled(fx.owned.pages)
    reusable = fx.owned.handoff if case == "policy" else handoff
    _assert_free(fx.session.pool, reusable.route_admission)


def test_failed_original_close_retains_pending_owner(prepared, monkeypatch):
    fx = prepared
    handoff, options = fx.build()
    real_close = OriginalStore.close
    failed = []

    def pending(store):
        assert fx.owned.pages.custody.pair.original is store
        failed.append(store)
        raise OSError("synthetic original lease close refusal")

    with monkeypatch.context() as fault:
        fault.setattr(OriginalStore, "close", pending)
        _refused(handoff, options)
        store, = failed
        assert not store._closed and fx.owned.pages.custody.pair.original is store
        assert not fx.owned.pages.custody._reservation.locked()
    assert OriginalStore.close is real_close
    fx.owned.pages.custody.retry_release()
    _assert_settled(fx.owned.pages)
    _assert_free(fx.session.pool, handoff.route_admission)


def test_changed_original_refuses_before_any_derived_read(prepared, monkeypatch):
    fx = prepared
    handoff, options = fx.build()
    root = Path(fx.owned.roots.originals)
    blob = root / "blobs" / fx.pages[0].revision.blob
    retained = blob.with_name("synthetic-original-unavailable")
    monkeypatch.setattr(owner, "search_reviewed_pages", _unexpected)
    blob.rename(retained)
    try:
        _refused(handoff, options)
    finally:
        retained.rename(blob)
    _assert_settled(fx.owned.pages)
    _assert_free(fx.session.pool, handoff.route_admission)



@pytest.mark.parametrize("case", ["approved", "withdrawn", "denied", "late", "default", "empty",
                                  "invalid"])
def test_layout_search_requires_current_independent_approval(prepared, monkeypatch, case):
    fx = prepared
    page = fx.pages[0]
    work = replace(page.work, observation_format="layout-v1")
    expected = PageLayout(
        lines=("RAVEN IBIS", "Flow (L/min)", "Station", "Rate", "North", "37", "South", "84",
               "PUMP", "A", "B"),
        unreadable=False,
        tables=(PageTable(title=2, headers=(3, 4), rows=((5, 6), (7, 8))),),
        arrows=((9, 10), (9, 11)),
    )
    request = build_page_transcription_request(
        work.binding, model=work.model, request_id="synthetic-review", max_output_tokens=32,
        deadline_seconds=1.0, observation_format="layout-v1",
    )
    observation = PageObservation(
        work.binding, request.request_id, expected, work.backend_fingerprint, work.model,
        work.projector_fingerprint, fingerprint(request.items[0].text), None,
    )
    with Store(fx.owned.roots.derived) as derived:
        manifest = publish_observation(derived, work, observation)
    reviewed = replace(page, work=work, manifest_id=manifest)
    question = "unmatchablezzxqv" if case == "empty" else "RAVEN IBIS"
    handoff, options = fx.build(question=question, limit=2)
    options["pages"] = (reviewed, *fx.pages[1:])
    calls = []

    def authorize(candidate, selected_question, cutoff):
        assert candidate is reviewed and candidate.manifest_id == manifest
        assert selected_question == question and cutoff is options["end"]
        active = fx.session.pool._active
        calls.append(active)
        custody = fx.owned.pages.custody
        if active:
            assert active == 1 and custody.pair.original is not None
            assert custody._reservation.locked()
        else:
            _assert_settled(fx.owned.pages)
        if case == "late":
            monkeypatch.setattr(owner, "monotonic", lambda: cutoff)
        if case == "denied":
            return 1
        return case != "withdrawn" or active == 1

    if case != "default":
        options["authorize_layout"] = object() if case == "invalid" else authorize
    if case in {"withdrawn", "denied", "late", "invalid"}:
        _refused(handoff, options)
        assert calls == {"withdrawn": [1, 0], "denied": [1], "late": [1], "invalid": []}[case]
    else:
        staged = owner.stage_owned_visual_search(handoff, **options)
        assert staged.status == 200
        hits = json.loads(staged.body)["hits"]
        if case == "empty":
            assert hits == [] and calls == []
        else:
            by_page = {hit["page_number"]: hit for hit in hits}
            assert by_page.keys() == {1, 2}
            assert [line["excerpt"] for line in by_page[1]["lines"]] == list(expected.lines)
            assert "layout" not in by_page[2]
            if case == "approved":
                assert calls == [1, 0]
                assert by_page[1]["layout"] == {
                    "origin": "visual_interpretation",
                    "uncertainty": "reviewed layout interpretation",
                    "tables": [{"title": 2, "headers": [3, 4], "rows": [[5, 6], [7, 8]]}],
                    "arrows": [[9, 10], [9, 11]],
                }
            else:
                assert "layout" not in by_page[1] and calls == []
    _assert_settled(fx.owned.pages)
    _assert_free(fx.session.pool, handoff.route_admission)
