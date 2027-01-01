"""Approved retained pages are ranked only within the operator's current scope."""

from contextlib import closing
from dataclasses import replace
from pathlib import Path
from time import monotonic

import pytest

from slaif_raggedized_helper import private_visual_lookup as lookup
from slaif_raggedized_helper.private_page_observation_record import page_work_key
from slaif_raggedized_helper.provenance_records import Grants, Restrictions, catalog
from slaif_raggedized_helper.schema import fingerprint
from slaif_raggedized_helper.source_admission import OriginalStore
import test_private_page_visual_blocks as visual_fixture

page = visual_fixture.page
retained = visual_fixture.retained

_REFUSED = "^private visual lookup refused$"
_GRANTS = Grants(schema_version=1, corpora=("synthetic",), versions=("1", "2"), labels=("staff",))


@pytest.fixture
def reviewed(retained):
    publish, work, revision = retained
    return lookup.ReviewedPage(
        publish(lines=("  Café  ", "label", "label", "[unreadable]"), unreadable=True),
        work, revision,
    )


@pytest.fixture
def other_revision(page, reviewed):
    with closing(OriginalStore(page.root)) as originals:
        later = originals.admit(
            Path(page.root).parent / "approved",
            reviewed.revision.source.model_copy(update={"version": "2"}),
        )
    scope, = catalog((later,))
    work = replace(
        reviewed.work,
        binding=replace(reviewed.work.binding, source_revision=later.revision_id),
        scope_fingerprint=fingerprint({
            "kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json"),
        }),
    )
    return lookup.ReviewedPage("0" * 64, work, later)


def _search(page, pages, authorize, **options):
    args = {"grants": _GRANTS, "end": monotonic() + 10.0, **options}
    query = args.pop("query", "label")
    return lookup.search_reviewed_pages(page.root, pages, query, authorize=authorize, **args)


def _unexpected(*args, **kwargs):
    pytest.fail("excluded or invalid input reached the private operation")


@pytest.mark.parametrize("selection", ["no-label", "restrict-version", "no-grants"])
def test_excluded_pages_do_not_reach_review_or_storage(page, reviewed, monkeypatch, selection):
    monkeypatch.setattr(lookup, "read_reviewed_page_blocks", _unexpected)
    options = {
        "no-label": {"grants": _GRANTS.model_copy(update={"labels": ()})},
        "restrict-version": {"restrictions": Restrictions(schema_version=1, versions=("2",))},
        "no-grants": {"grants": None},
    }
    assert _search(page, (reviewed,), _unexpected, **options[selection]) == ()


@pytest.mark.parametrize("invalid", ["wrong-original", "duplicate", "expired"])
def test_invalid_inputs_refuse_before_review_or_storage(page, reviewed, monkeypatch, invalid):
    monkeypatch.setattr(lookup, "read_reviewed_page_blocks", _unexpected)
    pages = (reviewed,)
    options = {}
    if invalid == "wrong-original":
        binding = replace(reviewed.work.binding, original_sha256="0" * 64)
        pages = (replace(reviewed, work=replace(reviewed.work, binding=binding)),)
    elif invalid == "duplicate":
        pages += (replace(reviewed, manifest_id="0" * 64),)
    else:
        options["end"] = monotonic() - 0.1
    with pytest.raises(ValueError, match=_REFUSED):
        _search(page, pages, _unexpected, **options)


@pytest.mark.parametrize("target", ["caller-manifest", "callback-manifest", "callback-work"])
def test_callback_drift_refuses_before_storage(page, reviewed, monkeypatch, target):
    monkeypatch.setattr(lookup, "read_reviewed_page_blocks", _unexpected)
    calls = []

    def authorize(pages, cutoff):
        calls.append(pages)
        assert pages == (reviewed,) and pages[0] is not reviewed
        if target == "callback-work":
            object.__setattr__(pages[0].work, "producer_fingerprint", fingerprint("changed"))
        else:
            changed = reviewed if target == "caller-manifest" else pages[0]
            object.__setattr__(changed, "manifest_id", "0" * 64)
        return True

    with pytest.raises(ValueError, match=_REFUSED) as caught:
        _search(page, (reviewed,), authorize)
    assert len(calls) == 1
    assert caught.value.__cause__ is caught.value.__context__ is None


def test_same_original_bytes_in_distinct_revisions_remain_separate(page, reviewed, other_revision):
    seen = []

    def deny(pages, cutoff):
        seen.extend(pages)
        return False

    with pytest.raises(ValueError, match=_REFUSED):
        _search(page, (other_revision, reviewed), deny)
    assert seen == [other_revision, reviewed]
    assert seen[0].revision.blob == seen[1].revision.blob
    assert seen[0].revision.revision_id != seen[1].revision.revision_id


def test_missing_approval_and_interruption(page, reviewed, monkeypatch):
    monkeypatch.setattr(lookup, "read_reviewed_page_blocks", _unexpected)
    with pytest.raises(ValueError, match=_REFUSED):
        _search(page, (reviewed,), lambda pages, cutoff: 1)

    interrupted = KeyboardInterrupt()

    def interrupt(pages, cutoff):
        raise interrupted

    with pytest.raises(KeyboardInterrupt) as caught:
        _search(page, (reviewed,), interrupt)
    assert caught.value is interrupted


def test_eligible_missing_manifest_refuses_entire_lookup(page, reviewed, other_revision):
    seen = []

    def authorize(pages, cutoff):
        seen.append(pages)
        return True

    with pytest.raises(ValueError, match=_REFUSED):
        _search(page, (reviewed, other_revision), authorize)
    assert seen and all(pages == (reviewed, other_revision) for pages in seen)


@pytest.mark.parametrize("query,withdraw", [
    ("label", None), ("label", "deny"), ("absenttoken", "deny"), ("label", "grants"),
])
def test_real_projection_and_ranking_recheck_full_eligible_scope(
    page, reviewed, other_revision, monkeypatch, query, withdraw,
):
    from slaif_raggedized_helper import private_visual_ranking as ranking

    end = monotonic() + 10.0
    grants = _GRANTS.model_copy()
    ranked = False
    seen = []
    real_rank = ranking.rank_page_texts
    real_read = lookup.read_reviewed_page_blocks
    projected = []

    def read(root, manifest, work, **kwargs):
        assert manifest == reviewed.manifest_id and kwargs["end"] == end
        result = real_read(root, manifest, work, **kwargs)
        projected.append(result)
        return result

    def rank(candidate, texts, *, end):
        nonlocal ranked
        assert texts == ("  Café  \nlabel\nlabel\n[unreadable]",) and candidate == query
        result = real_rank(candidate, texts, end=end)
        assert bool(result) == (query == "label")
        ranked = True
        return result

    def authorize(pages, cutoff):
        assert pages == (reviewed,) and cutoff == end
        assert page_work_key(pages[0].work) == page_work_key(reviewed.work)
        visual_fixture.journey._verify_original(page, cutoff)
        seen.append(ranked)
        if ranked and withdraw == "grants":
            object.__setattr__(grants, "labels", ())
        return not (ranked and withdraw == "deny")

    monkeypatch.setattr(lookup, "read_reviewed_page_blocks", read)
    monkeypatch.setattr(ranking, "rank_page_texts", rank)
    restrictions = Restrictions(schema_version=1, versions=("1",))
    options = dict(query=query, grants=grants, restrictions=restrictions, end=end)
    if withdraw:
        with pytest.raises(ValueError, match=_REFUSED):
            _search(page, (other_revision, reviewed), authorize, **options)
    else:
        hit, = _search(page, (other_revision, reviewed), authorize, **options)
        assert type(hit) is lookup.VisualHit and hit.score > 0
        assert hit.manifest_id == reviewed.manifest_id
        assert hit.revision_id == reviewed.revision.revision_id and hit.scope.version == "1"
        assert hit.work_key == page_work_key(reviewed.work)
        dependency, blocks = projected[0]
        assert hit.blocks is blocks and hit.extraction_id == dependency.extraction_id
        assert tuple(block.anchor for block in blocks) == tuple(
            f"page:1:line:{index}" for index in range(1, 5)
        )
        assert all(block.origin == "visual_transcription" and block.uncertainty for block in blocks)
    assert ranked and seen[0] is False and seen[-1] is True and len(projected) == 1
    if withdraw == "grants":
        assert grants.labels == ()


def test_expiry_during_approval_refuses_before_storage(page, reviewed, monkeypatch):
    end = monotonic() + 10.0
    monkeypatch.setattr(lookup, "read_reviewed_page_blocks", _unexpected)

    def expire(pages, cutoff):
        assert cutoff == end
        monkeypatch.setattr(lookup, "monotonic", lambda: end)
        return True

    with pytest.raises(ValueError, match=_REFUSED):
        _search(page, (reviewed,), expire, end=end)


def test_equal_scores_use_revision_order_before_limit(page, reviewed, other_revision):
    from slaif_raggedized_helper.derived_store import Store
    from slaif_raggedized_helper.private_page_observation_store import (
        publish_observation,
        read_observation,
    )

    observed = read_observation(
        page.root, reviewed.manifest_id, reviewed.work,
        authorize=lambda work, cutoff: work == reviewed.work, end=monotonic() + 10.0,
    )
    later_observation = replace(observed, binding=other_revision.work.binding)
    with closing(Store(page.root)) as store:
        manifest = publish_observation(store, other_revision.work, later_observation)
    later_page = replace(other_revision, manifest_id=manifest)
    ordered = tuple(sorted((reviewed, later_page), key=lambda item: item.revision.revision_id))
    inputs = ordered[::-1]

    def authorize(pages, cutoff):
        assert pages == inputs
        with closing(OriginalStore._open_existing(page.root, end=cutoff)) as store:
            for candidate in pages:
                revision, original = store.read_verified(
                    candidate.revision.revision_id, max_bytes=2_000_000,
                )
                assert revision == candidate.revision and original == page.original
        return True

    first, second = _search(page, inputs, authorize, k=2)
    assert first.score == second.score > 0.0
    assert (first.manifest_id, second.manifest_id) == tuple(item.manifest_id for item in ordered)
    assert _search(page, inputs, authorize, k=1) == (first,)
