"""Owned scan answers retain fresh checks without rebuilding page identities."""

from dataclasses import replace
import json
from time import monotonic

import pytest

from slaif_raggedized_helper import private_scan_profile as profile
from slaif_raggedized_helper import private_scan_serving as serving_owner
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.schema import UsageMetrics
from test_private_page_observation_journey import _provider_response
from test_private_scan_answer_journey import _LINE, _QUESTION
from test_private_scan_owned_journey import (
    _CAP,
    _REQUEST,
    _assert_settled,
    owned_scan,  # noqa: F401
    scan,  # noqa: F401
    serving,  # noqa: F401
)
from test_private_scan_serving_journey import _assert_free


@pytest.mark.parametrize("drift", [None, "after-post", "accounting"])
def test_scoped_answer_pins_original_page_inputs(owned_scan, monkeypatch, drift):  # noqa: F811
    session = owned_scan.serving
    fixture, chosen, end = session.scan, session.chosen, session.end
    transport = GatewayTransport(fixture.config.route.base_url, timeout_seconds=5.0)
    originals, phases, replacements = [], [], []
    identity_calls = {"profile": [], "serving": []}

    def count_identities(module, layer):
        original = module._page_identity

        def identity(page):
            identity_calls[layer].append(page)
            return original(page)

        monkeypatch.setattr(module, "_page_identity", identity)

    count_identities(profile, "profile")
    count_identities(serving_owner, "serving")

    def change_equal_input():
        page = fixture.pages[-1]
        previous = page.work
        replacement = replace(previous)
        object.__setattr__(page, "work", replacement)
        replacements.append((page, previous, replacement))

    def authorize(pages, question, cutoff):
        phases.append("review")
        return pages == (chosen, session.other) and question == _QUESTION and cutoff <= end

    def allow_image(page, question, cutoff):
        phases.append("image")
        return page == chosen and question == _QUESTION and cutoff <= end

    def approve_citation(page, question, cutoff):
        phases.append("citation")
        return page == chosen and question == _QUESTION and cutoff <= end

    def observe(request, payload, attempt, cutoff):
        assert request.request_id == _REQUEST and monotonic() < cutoff <= end
        phases.append("budget")
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=_REQUEST,
            backend_fingerprint=fixture.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=attempt,
        )

    def post(owner, path, body, *, deadline):
        assert owner is transport and path == RESPONSES_PATH and monotonic() < deadline <= end
        originals.append(owned_scan.pages.custody.pair.original)
        assert session.pool._active == 1
        phases.append("post")
        if drift == "after-post":
            change_equal_input()
        return 200, _provider_response(
            json.dumps({"quote": _LINE}), {"input_tokens": 31, "output_tokens": 4},
        )

    def account(request_id, status, usage, cutoff):
        assert (request_id, status, cutoff) == (_REQUEST, "answered", end)
        assert usage == UsageMetrics(input_tokens=31, output_tokens=4)
        assert session.pool._active == 0
        phases.append("account")
        if drift == "accounting":
            change_equal_input()
        return True

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    declaration = profile.ScanProfile(
        root=owned_scan.roots.derived, pages=fixture.pages, inventory=owned_scan.pages.inventory,
        authorize=authorize, allow_image=allow_image, approve_citation=approve_citation,
        model=fixture.model, projector_fingerprint=fixture.projector, config=fixture.config,
        transport=transport, budget=GatewayRenderedBudgetRoute(
            256, "synthetic-count-policy", "synthetic-template",
            GatewayRenderedBudgetObserverWithEnd(observe),
        ),
        record_usage=account,
    )

    def stage():
        return profile.stage_owned_profile_answer(
            owned_scan.handoff, scan_profile=declaration, reader=session.reader,
            request_id=_REQUEST, restrictions=fixture.restrictions, end=end, pool=session.pool,
            store_roots=owned_scan.roots, store_root=owned_scan.roots.snapshots,
            page_records=owned_scan.pages, revision_bindings=owned_scan.revisions,
            byte_ceiling=_CAP, body_cap_bytes=_CAP,
        )

    if drift is None:
        staged = stage()
        assert staged.status == 200 and json.loads(staged.body) == dict(
            request_id=_REQUEST, evidence_kind="reviewed_scan", status="answered", answer=_LINE,
            citations=[owned_scan.citation],
        )
    else:
        with pytest.raises(ValueError, match="^private scan profile refused$"):
            stage()
        (page, previous, replacement), = replacements
        assert page is fixture.pages[-1] and page.work is replacement
        assert replacement == previous and replacement is not previous

    assert identity_calls == {layer: list(fixture.pages) for layer in identity_calls}
    assert phases.count("budget") == phases.count("post") == 1
    assert "review" in phases and "image" in phases
    assert ("citation" in phases) is (drift != "after-post")
    assert phases.count("account") == int(drift != "after-post")
    if drift != "after-post":
        assert phases.index("post") < phases.index("citation") < phases.index("account")
    original, = originals
    assert original._closed
    _assert_settled(owned_scan.pages)
    _assert_free(session.pool, owned_scan.handoff.route_admission)
