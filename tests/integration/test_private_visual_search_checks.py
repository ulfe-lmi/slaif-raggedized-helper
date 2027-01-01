"""Structural reuse and fresh decisions over a genuine reviewed search."""

import json

import pytest

from slaif_raggedized_helper import private_visual_search as owner
from test_private_scan_owned_journey import (
    _assert_settled,
    owned_scan,  # noqa: F401 - shared fixture
    scan,  # noqa: F401 - shared fixture
    serving,  # noqa: F401 - shared fixture
)
from test_private_scan_serving_journey import _assert_free
from test_private_visual_search import _refused, prepared  # noqa: F401 - shared fixture


def _count_identities(monkeypatch):
    calls = []
    real_identity = owner._page_identity

    def observed(page):
        calls.append(page)
        return real_identity(page)

    monkeypatch.setattr(owner, "_page_identity", observed)
    return calls


def test_repeated_search_reviews_use_bounded_owner_identity_construction(prepared, monkeypatch):  # noqa: F811
    fx = prepared
    handoff, options = fx.build(question="RAVEN IBIS", limit=2)
    calls = _count_identities(monkeypatch)
    phases = []

    def authorize(pages, question, phase, end):
        assert question == "RAVEN IBIS" and end is options["end"]
        phases.append((phase, fx.session.pool._active))
        return True

    options["authorize_search"] = authorize
    staged = owner.stage_owned_visual_search(handoff, **options)
    assert staged.status == 200 and len(json.loads(staged.body)["hits"]) == 2
    assert tuple(map(id, calls[:3])) == tuple(map(id, fx.pages))
    assert len(calls) == len(fx.pages) + 2
    assert phases.count(("lookup", 1)) > len(fx.pages)
    assert phases[-1] == ("release", 0)
    _assert_settled(fx.owned.pages)
    _assert_free(fx.session.pool, handoff.route_admission)


def test_late_release_is_a_fresh_approval(prepared, monkeypatch):  # noqa: F811
    fx = prepared
    handoff, options = fx.build()
    calls = _count_identities(monkeypatch)
    releases = []

    def authorize(pages, question, phase, end):
        assert end is options["end"]
        if phase == "release":
            releases.append((pages, fx.session.pool._active))
            return fx.session.pool._active == 1
        return True

    options["authorize_search"] = authorize
    _refused(handoff, options)
    assert releases[-1][1] == 0 and all(active == 1 for _, active in releases[:-1])
    assert len(releases) > 1 and all(pages == releases[0][0] for pages, _ in releases)
    assert len(calls) == len(fx.pages) + 2
    _assert_settled(fx.owned.pages)
    _assert_free(fx.session.pool, handoff.route_admission)


@pytest.mark.parametrize("change", ["excluded-page", "same-candidates", "different-candidates"])
def test_roster_and_candidate_rechecks_refuse_drift(prepared, monkeypatch, change):  # noqa: F811
    fx = prepared
    handoff, options = fx.build(question="RAVEN IBIS", limit=2)
    calls = _count_identities(monkeypatch)
    decisions = []
    real_lookup = owner.search_reviewed_pages

    def authorize(pages, question, phase, end):
        assert phase == "lookup"
        decisions.append(pages)
        if change == "excluded-page":
            object.__setattr__(fx.pages[-1].work, "producer_fingerprint", "sha256:" + "f" * 64)
        return True

    def lookup(root, pages, question, *, authorize, **kwargs):
        observed = []

        def observe(candidates, cutoff):
            observed.append(candidates)
            if len(observed) == 2:
                assert candidates is observed[0]
                if change == "same-candidates":
                    object.__setattr__(candidates[0].revision.source, "size", True)
                elif change == "different-candidates":
                    candidates = candidates[::-1]
            return authorize(candidates, cutoff)

        return real_lookup(root, pages, question, authorize=observe, **kwargs)

    options["authorize_search"] = authorize
    monkeypatch.setattr(owner, "search_reviewed_pages", lookup)
    _refused(handoff, options)
    assert len(decisions) == 1
    assert len(calls) == len(fx.pages) + (4 if change == "different-candidates" else 2)
    _assert_settled(fx.owned.pages)
    _assert_free(fx.session.pool, handoff.route_admission)
