"""Private layout operation with current review and a synthetic Gateway response."""

from contextlib import closing
import json
from time import monotonic

import pytest

from slaif_raggedized_helper import private_page_transcription as transcription
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_layout_choices import layout_choices
from slaif_raggedized_helper.private_online_serving_slots import (
    ServingOperationSlot,
    ServingOperationSlots,
)
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_scan_response import stage_scan_response
from slaif_raggedized_helper.private_scan_serving import (
    LayoutCitation,
    LayoutReview,
    ServedScan,
    execute_scan_answer,
)
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.schema import CompletionOutcome, UsageMetrics
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_layout_citations import prepare_layout, scan  # noqa: F401
from test_private_page_observation_journey import _provider_response
from test_private_scan_policy_journey import _OPERATIONS, _install, _scope_pair
from test_private_scan_serving import _REQUEST_ID, _handoff

_QUESTION = "What is the Cilj for ORION?"
_REFUSED = "^private scan serving refused$"


def _unexpected(*args, **kwargs):
    pytest.fail("the test reached an unapproved operation")


@pytest.fixture
def admitted(scan, prepare_layout, tmp_path, monkeypatch):  # noqa: F811
    prepared, _, _ = prepare_layout()
    page = prepared["page"]
    choices = layout_choices(prepared["layout"])
    scope, = catalog((page.revision,))
    policy_root = tmp_path / "layout-policy"
    policy_root.mkdir(mode=0o700)
    _install(policy_root, 1, scan.grants, _OPERATIONS, [
        (scope.document_id, [_scope_pair(scope)]),
    ])
    reader = PolicyCaptureReader(str(policy_root))
    end = monotonic() + 20
    handoff = _handoff(reader, _QUESTION, end)
    pool = ServingOperationSlots(2, 2)
    transport = GatewayTransport(scan.config.route.base_url, timeout_seconds=5.0)
    events = []
    selected = 1

    def choose(value):
        nonlocal selected
        selected = value

    def withdraw():
        _install(policy_root, 2, scan.grants, _OPERATIONS, [])

    def post(owner, path, body, *, deadline):
        assert owner is transport and path == RESPONSES_PATH and deadline <= end
        assert pool._active == 1
        events.append(("post", pool._active))
        return 200, _provider_response(
            json.dumps({"choice": selected}), {"input_tokens": 31, "output_tokens": 2},
        )

    def observe(request, payload, render_attempt, cutoff):
        events.append(("budget", pool._active))
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=scan.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=render_attempt,
        )

    def authorize(reviewed, cutoff):
        assert monotonic() < cutoff <= end and reviewed == (page,)
        events.append(("lookup", pool._active))
        return True

    def allow_image(selected_page, cutoff):
        assert monotonic() < cutoff <= end and selected_page == page
        events.append(("image", pool._active))
        return True

    def approve_citation(selected_page, cutoff):
        assert monotonic() < cutoff <= end and selected_page == page
        events.append(("citation", pool._active))
        return True

    def record_result(request_id, outcome, usage, cutoff):
        assert request_id == _REQUEST_ID and outcome is CompletionOutcome.TERMINAL
        assert usage == UsageMetrics(input_tokens=31, output_tokens=2)
        assert monotonic() < cutoff <= end
        events.append(("result", pool._active))
        return True

    release = ServingOperationSlot.release

    def release_slot(slot):
        events.append(("release", pool._active))
        release(slot)

    monkeypatch.setattr(ServingOperationSlot, "release", release_slot)
    monkeypatch.setattr(GatewayTransport, "post_json", post)
    monkeypatch.setattr(transcription, "quote_page", _unexpected)
    budget = GatewayRenderedBudgetRoute(
        256, "synthetic-count-policy", "synthetic-template",
        GatewayRenderedBudgetObserverWithEnd(observe),
    )
    with closing(OriginalStore._open_existing(scan.root, end=end)) as originals:
        def execute(**options):
            return execute_scan_answer(
                handoff, reader=reader, request_id=_REQUEST_ID, restrictions=scan.restrictions,
                end=end, pool=pool, root=scan.root, pages=(page,), authorize=authorize,
                allow_image=allow_image, approve_citation=approve_citation,
                inventory=scan.inventory,
                originals=originals, model=scan.model, projector_fingerprint=scan.projector,
                config=scan.config, transport=transport, budget=budget, byte_ceiling=16384,
                image_ceiling=4096, record_result=record_result, **options,
            )

        yield page, choices, execute, events, pool, end, choose, withdraw
        assert pool._active == 0
        assert not originals._closed


def test_invalid_layout_review_refuses_before_operation(admitted):
    _, _, execute, events, _, _, _, _ = admitted
    for invalid in (object(), LayoutReview(_unexpected, None), LayoutReview(None, _unexpected)):
        with pytest.raises(ValueError, match=_REFUSED):
            execute(layout_review=invalid)
    assert events == []


@pytest.mark.parametrize("case", [
    "answered", "unrelated", "null", "initial-denial", "terminal-denial", "negative-drift",
    "choice-copy-mutation", "answer-copy-mutation", "review-drift", "interrupted",
])
def test_reviewed_layout_operation(admitted, case):
    page, choices, execute, events, pool, end, choose, withdraw = admitted
    fault = KeyboardInterrupt("synthetic relevance interruption")
    selected = 2 if case == "unrelated" else 1
    choose(None if case == "null" else selected)

    def initial(candidate, question, candidates, cutoff):
        assert candidate == page and candidate is not page
        assert question == _QUESTION and candidates == choices
        assert monotonic() < cutoff <= end and pool._active == 1
        events.append(("choices", pool._active))
        if case == "choice-copy-mutation":
            first = candidates[0]
            assert first.positions[0] == 1
            object.__setattr__(first, "positions", (True, *first.positions[1:]))
        if case == "negative-drift":
            withdraw()
            return False
        return case != "initial-denial"

    def relevance(candidate, question, answer, cutoff):
        assert candidate == page and candidate is not page
        assert question == _QUESTION and answer == choices[selected - 1]
        assert monotonic() < cutoff <= end
        events.append(("answer", pool._active))
        if case == "answer-copy-mutation":
            object.__setattr__(answer, "positions", (True, *answer.positions[1:]))
        if case == "review-drift":
            object.__setattr__(review, "approve_answer", _unexpected)
        if case == "interrupted":
            raise fault
        return case != "unrelated" and (case != "terminal-denial" or pool._active != 0)

    review = LayoutReview(initial, relevance)
    if case == "interrupted":
        with pytest.raises(KeyboardInterrupt) as caught:
            execute(layout_review=review)
        assert caught.value is fault
    elif case in {"terminal-denial", "negative-drift", "choice-copy-mutation",
                  "answer-copy-mutation", "review-drift"}:
        with pytest.raises(ValueError, match=_REFUSED) as caught:
            execute(layout_review=review)
        assert caught.value.__cause__ is caught.value.__context__ is None
    else:
        result = execute(layout_review=review)
        assert type(result) is ServedScan
        if case == "answered":
            assert result.status == "answered" and type(result.citation) is LayoutCitation
            records = [json.loads(raw) for raw in result.citation.citations]
            assert tuple(record["excerpt"] for record in records) == choices[0].lines
            assert tuple(record["source_span"]["anchor"] for record in records) == tuple(
                f"page:1:line:{pos}" for pos in choices[0].positions
            )
            assert result.citation.choice == choices[0]
        else:
            assert (result.status, result.citation) == ("unsupported", None)
        assert result.usage == (
            None if case == "initial-denial" else UsageMetrics(input_tokens=31, output_tokens=2)
        )
        staged = stage_scan_response(result, request_id=_REQUEST_ID, end=end, byte_ceiling=16384)
        assert staged.status == 200

    phases = [phase for phase, _ in events]
    assert phases.count("release") == 1
    no_dispatch = case in {"initial-denial", "negative-drift", "choice-copy-mutation"}
    assert phases.count("post") == phases.count("result") == phases.count("budget") == int(
        not no_dispatch
    )
    if case in {"answered", "terminal-denial"}:
        assert [active for phase, active in events if phase == "answer"] == [1, 0]
        assert "citation" in phases
        assert phases.index("post") < phases.index("result") < phases.index("answer")
        assert phases[-2:] == ["release", "answer"]
    else:
        assert "citation" not in phases and phases[-1] == "release"


def test_layout_without_review_has_no_literal_fallback(admitted):
    _, _, execute, events, _, _, _, _ = admitted
    result = execute()
    assert (result.status, result.citation, result.usage) == ("unsupported", None, None)
    assert ("release", 1) in events
    assert not any(phase in ("post", "budget", "citation") for phase, _ in events)


def test_initial_approval_guard_rechecks_after_negative_callback(admitted, monkeypatch):
    from slaif_raggedized_helper import private_scan_serving as serving
    from slaif_raggedized_helper.private_scan_answer import ScanLineOutcome

    page, choices, execute, events, pool, end, _, withdraw = admitted

    def observe(root, pages, question, *, approve_choices, end, **kwargs):
        assert pages == (page,)
        assert approve_choices(page, question, choices, end) is False
        return ScanLineOutcome("unsupported", None, None)

    deny = False

    def initial(candidate, question, alternatives, cutoff):
        assert candidate == page and candidate is not page
        assert question == _QUESTION and alternatives == choices
        assert cutoff is end and pool._active == 1
        if deny:
            withdraw()
        return False

    monkeypatch.setattr(serving, "observe_current_scan_line", observe)
    review = LayoutReview(initial, _unexpected)
    assert execute(layout_review=review) == ServedScan("unsupported", None, None)
    deny = True
    with pytest.raises(ValueError, match=_REFUSED):
        execute(layout_review=review)
    assert events == [("release", 1), ("release", 1)]
