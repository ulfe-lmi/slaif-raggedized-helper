"""Literal relevance through the real scan operation and profile ownership paths."""

from contextlib import closing, nullcontext
import json
from pathlib import Path
from time import monotonic

import pytest

from slaif_raggedized_helper import private_scan_profile as profile
from slaif_raggedized_helper.config import ServingStoreRootsConfig
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_revision_binding import (
    _prepare_revision_binding_fixed_end,
)
from slaif_raggedized_helper.private_online_serving_pages import ServingPages
from slaif_raggedized_helper.private_online_serving_slots import ServingOperationSlots
from slaif_raggedized_helper.private_online_serving_stores import PageStoreCustody
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_scan_serving import LayoutCitation, LayoutReview
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.schema import CompletionOutcome, UsageMetrics
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_layout_citations import prepare_layout  # noqa: F401
from test_private_layout_operation import admitted  # noqa: F401
from test_private_page_observation_journey import _provider_response
from test_private_scan_answer_journey import _LINE, _QUESTION, scan  # noqa: F401
from test_private_scan_policy_journey import _OPERATIONS, _install, _scope_pair
from test_private_scan_serving import _REQUEST_ID, _handoff

_REFUSED = "^private scan profile refused$"
_USAGE = UsageMetrics(input_tokens=31, output_tokens=4)


@pytest.mark.parametrize("owned", [False, True])
@pytest.mark.parametrize("case", [
    "approved", "denied", "late-slot-denial", "late-profile-denial", "invalid",
    "negative-drift", "usage-drift", "page-drift", "exception", "interrupt",
    "unsupported", "staged-drift", "final-owner-drift",
])
def test_literal_profile(scan, tmp_path, monkeypatch, owned, case):  # noqa: F811
    page = scan.pages[0]
    scope = page.revision.source
    reviewed_scope, = catalog((page.revision,))
    policy = tmp_path / "policy"
    policy.mkdir(mode=0o700)
    _install(
        policy, 1, scan.grants, _OPERATIONS,
        [(reviewed_scope.document_id, [_scope_pair(reviewed_scope)])],
    )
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

    revision = _prepare_revision_binding_fixed_end(
        root, page.revision.revision_id, read_cap=4096, end=end,
    )
    image_id = page.work.binding.image_ref.image_id
    events, reviewed = [], []
    fault = KeyboardInterrupt("synthetic relevance interruption")

    def relevance(candidate, question, citation, cutoff):
        assert candidate == page and candidate is not page
        assert question == _QUESTION and cutoff is end
        record = json.loads(citation)
        assert record["request_id"] == _REQUEST_ID and record["excerpt"] == _LINE
        assert record["image_path"] == f"/v1/images/{image_id}"
        assert record["source_span"]["anchor"] == "page:1:line:1"
        assert record["source_span"]["end"] == len(_LINE)
        if reviewed:
            assert citation is reviewed[0]
        reviewed.append(citation)
        events.append(("review", pool._active))
        if "usage" in events:
            assert custody.pair is None and not custody._reservation.locked()
            if case == "final-owner-drift":
                (Path(root) / "blobs" / scope.sha256).unlink()
        if case == "negative-drift":
            _install(policy, 2, scan.grants, _OPERATIONS, [])
            return False
        if case == "page-drift":
            object.__setattr__(candidate.work.binding, "page_number", True)
        if case == "exception":
            raise OSError("synthetic relevance error")
        if case == "interrupt":
            raise fault
        return not (
            case == "denied"
            or (case == "late-slot-denial" and pool._active == 0)
            or (case == "late-profile-denial" and "usage" in events)
        )

    def usage(request_id, status, metrics, cutoff):
        assert request_id == _REQUEST_ID and cutoff is end and pool._active == 0
        assert metrics == _USAGE
        assert status == ("unsupported" if case in {"denied", "unsupported"} else "answered")
        events.append("usage")
        if case == "usage-drift":
            object.__setattr__(scan_profile, "approve_literal", None)
        return True

    def receipt(request_id, outcome, metrics, cutoff):
        assert request_id == _REQUEST_ID and outcome is CompletionOutcome.TERMINAL
        assert metrics == _USAGE and monotonic() < cutoff <= end
        events.append("result")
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
        line = None if case == "unsupported" else _LINE
        return 200, _provider_response(
            json.dumps({"quote": line}), {"input_tokens": 31, "output_tokens": 4},
        )

    stage_response = profile._stage_response

    def substitute_staged_body(*args, **kwargs):
        staged = stage_response(*args, **kwargs)
        payload = json.loads(staged.body)
        payload["citations"][0]["source_span"]["anchor"] = "page:1:line:2"
        object.__setattr__(staged, "body", json.dumps(payload).encode())
        return staged

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    if case == "staged-drift":
        monkeypatch.setattr(profile, "_stage_response", substitute_staged_body)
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
        approve_literal=object() if case == "invalid" else relevance,
    )
    common = dict(
        scan_profile=scan_profile, reader=reader, request_id=_REQUEST_ID,
        restrictions=scan.restrictions, end=end, pool=pool,
        revision_bindings={revision.revision.revision_id: revision},
        byte_ceiling=16384, body_cap_bytes=4096,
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
            options = dict(
                originals=store, page_records={image_id: scan.inventory.lookup(image_id)},
            )
        if case in {"approved", "denied", "unsupported"}:
            body = json.loads(stage(handoff, **common, **options).body)
            if case == "approved":
                assert body["status"] == "answered" and body["answer"] == _LINE
                assert body["citations"] == [json.loads(reviewed[0])]
            else:
                assert body["status"] == "insufficient_evidence" and body["citations"] == []
        elif case == "interrupt":
            with pytest.raises(KeyboardInterrupt) as caught:
                stage(handoff, **common, **options)
            assert caught.value is fault
        else:
            with pytest.raises(ValueError, match=_REFUSED) as caught:
                stage(handoff, **common, **options)
            assert caught.value.__cause__ is caught.value.__context__ is None
        if not owned:
            assert not store._closed
    assert pool._active == 0 and custody.pair is None and not custody._reservation.locked()
    if case == "invalid":
        assert events == []
        return
    assert events[:2] == ["post", "result"]
    first, after_slot, final = ("review", 1), ("review", 0), ("review", 0)
    assert events[2:] == {
        "approved": [first, after_slot, "usage", final],
        "denied": [first, "usage"],
        "late-slot-denial": [first, after_slot],
        "late-profile-denial": [first, after_slot, "usage", final],
        "usage-drift": [first, after_slot, "usage"],
        "unsupported": ["usage"],
        "staged-drift": [first, after_slot, "usage"],
        "final-owner-drift": [first, after_slot, "usage", final],
    }.get(case, [first])


@pytest.mark.parametrize("kind", ["line", "cell"])
def test_layout_choices_do_not_use_literal_approval(admitted, kind):  # noqa: F811
    _, choices, execute, events, _, _, choose, _ = admitted
    choice = next(choice for choice in choices if choice.kind == kind)
    choose(choices.index(choice) + 1)

    def wrong_role(*args):
        pytest.fail("the layout selection reached literal approval")

    result = execute(
        approve_literal=wrong_role,
        layout_review=LayoutReview(lambda *args: True, lambda *args: True),
    )
    assert result.status == "answered" and type(result.citation) is LayoutCitation
    assert result.citation.choice == choice
    assert events.count(("post", 1)) == events.count(("result", 1)) == 1
