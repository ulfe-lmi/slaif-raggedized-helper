"""Structural checks around the scan answer callbacks."""

from copy import deepcopy
from dataclasses import replace
import json
from time import monotonic

import pytest

from slaif_raggedized_helper import private_scan_answer as answer
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from test_private_scan_answer_journey import (
    _LINE, _QUESTION, _REQUEST_ID, observation_fixture, scan,  # noqa: F401
)
from test_private_scan_answer import _actions, _answer, _refused, _unexpected
from test_private_scan_answer import retained, world  # noqa: F401


def test_answer_validates_ordered_identities_once_before_callbacks(scan, monkeypatch):  # noqa: F811
    original_identity = answer._page_identity
    identified, approved, image_approvals, posts = [], [], [], []
    eligible = scan.pages[:2]
    end = monotonic() + 15.0
    transport = GatewayTransport(scan.config.route.base_url, timeout_seconds=5.0)

    def identify(page):
        assert not approved
        identified.append(page)
        return original_identity(page)

    def authorize(pages, cutoff):
        assert pages == eligible and monotonic() < cutoff <= end
        approved.append(pages)
        return True

    def allow_image(page, cutoff):
        assert page == eligible[0] and monotonic() < cutoff <= end
        image_approvals.append(page)
        return True

    def observe(request, payload, render_attempt, cutoff):
        assert request.request_id == _REQUEST_ID and monotonic() < cutoff <= end
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=scan.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        assert owner is transport
        posts.append(body)
        return 200, observation_fixture._provider_response(
            json.dumps({"quote": _LINE}), {"input_tokens": 31, "output_tokens": 0},
        )

    monkeypatch.setattr(answer, "_page_identity", identify)
    monkeypatch.setattr(GatewayTransport, "post_json", post)
    budget = GatewayRenderedBudgetRoute(
        256, "synthetic-count-policy", "synthetic-template",
        GatewayRenderedBudgetObserverWithEnd(observe),
    )
    result = answer.answer_scan_line(
        scan.root, scan.pages, _QUESTION, grants=scan.grants, restrictions=scan.restrictions,
        authorize=authorize, inventory=scan.inventory, allow_image=allow_image,
        request_id=_REQUEST_ID, model=scan.model, projector_fingerprint=scan.projector,
        config=scan.config, transport=transport, budget=budget, end=end,
    )
    assert type(result) is answer.ScanLineAnswer
    assert result.observation.quote == result.block.text == _LINE
    assert result.observation.usage.input_tokens == 31
    assert len(identified) == len(scan.pages) + len(eligible)
    assert all(
        actual is original
        for actual, original in zip(identified[:len(scan.pages)], scan.pages, strict=True)
    )
    detached = identified[len(scan.pages):]
    for actual, original in zip(detached, eligible, strict=True):
        assert actual == original and actual is not original
    assert len(image_approvals) > 1 and len(approved) > len(image_approvals)
    assert all(page is detached[0] for page in image_approvals)
    for pages in approved[-len(image_approvals):]:
        assert all(actual is saved for actual, saved in zip(pages, detached, strict=True))
    assert len(posts) == 1


@pytest.mark.parametrize("target", ["original", "callback", "equal-callback"])
def test_answer_refuses_drift_after_image_approval(world, target):  # noqa: F811
    changes = []
    original = world.pages[0]

    def allow_image(page, cutoff):
        accepted = world.allow_image(page, cutoff)
        changed = original if target == "original" else page
        if target == "equal-callback":
            field = "work"
            previous = changed.work
            replacement = deepcopy(previous)
        else:
            field = "manifest_id"
            previous = changed.manifest_id
            replacement = "a" * 64
        object.__setattr__(changed, field, replacement)
        changes.append((page, changed, previous, getattr(changed, field), accepted))
        return accepted

    _refused(world, allow_image=allow_image)
    (page, changed, previous, current, accepted), = changes
    assert accepted is True and page is not original
    assert changed is (original if target == "original" else page)
    if target == "equal-callback":
        assert page.work is current and current == previous and current is not previous
    else:
        assert changed.manifest_id == current == "a" * 64 and current != previous
    actions = _actions(world)
    assert actions[-1] == "allow_image"
    assert actions.count("allow_image") == 1
    assert "image" not in actions and "quote" not in actions


def test_answer_checks_detached_identity_before_callbacks(world, monkeypatch):  # noqa: F811
    copies = []

    def copy_pages(pages):
        copied = deepcopy(pages)
        copies.append(copied)
        if len(copies) == 2:
            return (replace(copied[0], manifest_id="a" * 64), *copied[1:])
        return copied

    monkeypatch.setattr(answer, "deepcopy", copy_pages)
    _refused(world, authorize=_unexpected, allow_image=_unexpected)
    assert len(copies) == 2 and world.events == []


def test_empty_eligibility_keeps_no_hit_without_approvals(world):  # noqa: F811
    grants = world.grants.model_copy(update={"corpora": ("other",)})
    assert _answer(world, grants=grants, authorize=_unexpected, allow_image=_unexpected) is None
    assert world.events == []
