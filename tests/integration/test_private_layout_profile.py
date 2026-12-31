"""Layout review through the private profile, with synthetic Gateway dispatch."""

from contextlib import closing, nullcontext
from dataclasses import replace
import json
from pathlib import Path
from time import monotonic

import pytest

from slaif_raggedized_helper import private_scan_profile as profile
from slaif_raggedized_helper.config import ServingStoreRootsConfig
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayGenerator,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_layout_choices import layout_choices
from slaif_raggedized_helper.private_online_revision_binding import (
    _prepare_revision_binding_fixed_end,
)
from slaif_raggedized_helper.private_online_serving_pages import ServingPages
from slaif_raggedized_helper.private_online_serving_slots import ServingOperationSlots
from slaif_raggedized_helper.private_online_serving_stores import PageStoreCustody
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_scan_plan import bind_scan_profile
from slaif_raggedized_helper.private_scan_serving import LayoutReview
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_layout_citations import prepare_layout, scan  # noqa: F401
from test_private_layout_operation import _QUESTION, _unexpected
from test_private_page_observation_journey import _provider_response
from test_private_scan_plan import startup  # noqa: F401
from test_private_scan_policy_journey import _OPERATIONS, _install, _scope_pair
from test_private_scan_serving import _REQUEST_ID, _handoff


@pytest.mark.parametrize("case", ["absent", "present", "invalid", "swap-review", "swap-callback"])
def test_plan_pins_layout_review(startup, monkeypatch, case):  # noqa: F811
    inputs, transports = startup
    review = LayoutReview(_unexpected, _unexpected)
    if case != "absent":
        inputs["approval"] = replace(
            inputs["approval"],
            layout_review=LayoutReview(None, _unexpected) if case == "invalid" else review,
        )

    transport = GatewayGenerator._transport_instance

    def change(generator):
        result = transport(generator)
        if case == "swap-review":
            object.__setattr__(inputs["approval"], "layout_review", replace(review))
        if case == "swap-callback":
            object.__setattr__(review, "approve_answer", lambda *args: True)
        return result

    monkeypatch.setattr(GatewayGenerator, "_transport_instance", change)
    if case in {"absent", "present"}:
        assert bind_scan_profile(**inputs).layout_review is inputs["approval"].layout_review
    else:
        with pytest.raises(ValueError, match="^private scan plan binding refused$"):
            bind_scan_profile(**inputs)
    assert len(transports) == (0 if case == "invalid" else 1)


@pytest.mark.parametrize("owned", [False, True])
@pytest.mark.parametrize("case", [
    "absent", "present", "invalid", "initial-denial", "initial-drift", "usage-drift",
    "dispatch-drift", "final-denial", "final-choice-drift", "final-page-drift",
])
def test_layout_profile(scan, prepare_layout, tmp_path, monkeypatch, owned, case):  # noqa: F811
    prepared, _, _ = prepare_layout()
    page, choice = prepared["page"], layout_choices(prepared["layout"])[0]
    scope, = catalog((page.revision,))
    policy = tmp_path / "policy"
    policy.mkdir(mode=0o700)
    _install(policy, 1, scan.grants, _OPERATIONS, [(scope.document_id, [_scope_pair(scope)])])
    end = monotonic() + 20
    reader = PolicyCaptureReader(str(policy))
    handoff = _handoff(reader, _QUESTION, end)
    pool = ServingOperationSlots(2, 2)
    custody = PageStoreCustody()
    root = scan.root
    if owned:
        derived, snapshots = tmp_path / "derived", tmp_path / "snapshots"
        for path in (derived, snapshots):
            path.mkdir(mode=0o700)
        (Path(root) / "derived").rename(derived / "derived")
        roots = ServingStoreRootsConfig(
            originals=root, derived=str(derived), snapshots=str(snapshots),
        )
    revision = _prepare_revision_binding_fixed_end(root, scope.revision_id, read_cap=4096, end=end)
    events = []

    def inspect_callback(candidate, question, cutoff):
        assert candidate == page and candidate is not page
        assert question == _QUESTION and monotonic() < cutoff <= end

    def initial(candidate, question, choices, cutoff):
        inspect_callback(candidate, question, cutoff)
        assert choices[0] == choice
        events.append("choices")
        if case == "initial-drift":
            object.__setattr__(review, "approve_answer", _unexpected)
        return case not in {"initial-drift", "initial-denial"}

    def relevance(candidate, question, selected, cutoff):
        inspect_callback(candidate, question, cutoff)
        assert selected == choice and selected is not choice and cutoff is end
        events.append("answer")
        if "usage" not in events:
            return True
        assert pool._active == 0
        assert custody.pair is None and not custody._reservation.locked()
        if case == "final-choice-drift":
            object.__setattr__(selected, "positions", (True, *selected.positions[1:]))
        if case == "final-page-drift":
            object.__setattr__(candidate.work.binding, "page_number", True)
        return case != "final-denial"

    def usage(request_id, status, metrics, cutoff):
        assert request_id == _REQUEST_ID and cutoff is end and pool._active == 0
        if status == "answered":
            assert metrics.input_tokens == 31
        else:
            assert status == "unsupported" and metrics is None
        events.append("usage")
        if case == "usage-drift":
            object.__setattr__(scan_profile, "layout_review", replace(review))
        return True

    def observe(request, payload, render_attempt, cutoff):
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=scan.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        events.append("post")
        if case == "dispatch-drift":
            object.__setattr__(review, "approve_choices", _unexpected)
        return 200, _provider_response(
            json.dumps({"choice": 1}), {"input_tokens": 31, "output_tokens": 2},
        )

    def receipt(*args):
        events.append("result")
        return True

    execute = profile.execute_scan_answer

    def check_options(*args, **kwargs):
        assert ("layout_review" in kwargs) == (case != "absent")
        return execute(*args, **kwargs)

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    monkeypatch.setattr(profile, "execute_scan_answer", check_options)
    review = LayoutReview(initial, relevance)
    scan_profile = profile.ScanProfile(
        root=roots.derived if owned else root, pages=(page,), inventory=scan.inventory,
        authorize=lambda *args: True, allow_image=lambda *args: True,
        approve_citation=lambda *args: True, model=scan.model,
        projector_fingerprint=scan.projector, config=scan.config,
        transport=GatewayTransport(scan.config.route.base_url, timeout_seconds=5.0),
        budget=GatewayRenderedBudgetRoute(
            256, "synthetic-count-policy", "synthetic-template",
            GatewayRenderedBudgetObserverWithEnd(observe),
        ),
        record_usage=usage, record_result=receipt,
    )
    if case != "absent":
        layout_review = object() if case == "invalid" else review
        scan_profile = replace(scan_profile, layout_review=layout_review)
    common = dict(
        scan_profile=scan_profile, reader=reader, request_id=_REQUEST_ID,
        restrictions=scan.restrictions, end=end, pool=pool,
        revision_bindings={scope.revision_id: revision}, byte_ceiling=16384, body_cap_bytes=4096,
    )
    with nullcontext() if owned else closing(OriginalStore._open_existing(root, end=end)) as store:
        if owned:
            stage = profile.stage_owned_profile_answer
            options = dict(
                store_roots=roots, store_root=roots.snapshots,
                page_records=ServingPages(scan.inventory, custody),
            )
        else:
            stage = profile.stage_profile_answer
            image_id = page.work.binding.image_ref.image_id
            records = {image_id: scan.inventory.lookup(image_id)}
            options = dict(originals=store, page_records=records)
        if case in {"present", "absent", "initial-denial"}:
            body = json.loads(stage(handoff, **common, **options).body)
            assert body["status"] == ("answered" if case == "present" else "insufficient_evidence")
        else:
            with pytest.raises(ValueError, match="^private scan profile refused$"):
                stage(handoff, **common, **options)
        if not owned:
            assert not store._closed
    assert pool._active == 0 and custody.pair is None and not custody._reservation.locked()
    if case in {"absent", "invalid", "initial-denial", "initial-drift"}:
        assert events == {
            "absent": ["usage"],
            "invalid": [],
            "initial-denial": ["choices", "usage"],
            "initial-drift": ["choices"],
        }[case]
        return

    assert events[0] == "choices"
    assert events[events.index("post") + 1] == "result"
    assert [event for event in events if event != "choices"] == {
        "dispatch-drift": ["post", "result"],
        "usage-drift": ["post", "result", "answer", "answer", "usage"],
    }.get(case, ["post", "result", "answer", "answer", "usage", "answer"])
