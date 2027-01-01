"""Private serving with a real admitted handoff, scan and selected policy.

The joint proof includes the handoff sibling. A disposable socket pair admits
the request and a synthetic final Gateway transport observes the single POST.
"""

from contextlib import closing
import json
from time import monotonic
from traceback import walk_tb

import pytest

from slaif_raggedized_helper import private_page_transcription as transcription
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_serving_input import read_online_serving_input
from slaif_raggedized_helper.private_online_serving_slots import (
    ServingOperationSlot,
    ServingOperationSlots,
    ServingSlotOutcome,
    admit_serving_operation,
)
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_scan_serving import ServedScan, execute_scan_answer
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.schema import CompletionOutcome, UsageMetrics
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_online_serving_input import CEILING, HEAD_BOUND, _answer_head, _pair
from test_private_page_observation_journey import _provider_response
from test_private_scan_answer_journey import _LINE, _QUESTION, scan as scan_fixture  # noqa: F401
from test_private_scan_policy_journey import _OPERATIONS, _SUPPLIED, _install, _scope_pair

_REQUEST_ID = "synthetic-serving-scan"


def _handoff(reader, question, end):
    body = json.dumps({
        "question": question, "corpus_ids": ["scans"], "product_version": "1",
    }).encode()
    receiver, sender = _pair()
    with receiver, sender:
        sender.sendall(_answer_head(body, auth=b"Bearer " + _SUPPLIED) + body)
        return read_online_serving_input(
            receiver, end=end, head_bound_bytes=HEAD_BOUND, read_bound_bytes=HEAD_BOUND,
            body_ceiling_bytes=CEILING, request_id=_REQUEST_ID, reader=reader,
            max_result_count=10, supported_retrieval_modes=frozenset({"hybrid"}),
            supported_response_languages=frozenset({"en"}),
        )


@pytest.mark.parametrize("case", [
    "answered", "unsupported", "miss", "capacity", "identity", "question-drift",
    "withdraw-after-post", "withdraw-on-release", "release-error", "release-interrupt",
    "approval-interrupt", "record-zero", "record-absent", "record-malformed",
    "record-withdrawn", "record-denied-before-post", "record-invalid",
])
def test_private_scan_operation(scan_fixture, tmp_path, monkeypatch, case):  # noqa: F811
    scan = scan_fixture
    chosen, other, narrow = scan.pages
    scope, = catalog((chosen.revision,))
    narrow_scope, = catalog((narrow.revision,))
    policy_root = tmp_path / "policy"
    policy_root.mkdir(mode=0o700)
    _install(policy_root, 1, scan.grants, _OPERATIONS, [
        (scope.document_id, sorted((_scope_pair(scope), _scope_pair(narrow_scope)))),
    ])
    reader = PolicyCaptureReader(str(policy_root))
    end = monotonic() + 20
    question = "MISSING99" if case == "miss" else _QUESTION
    handoff = _handoff(reader, question, end)
    pool = ServingOperationSlots(2, 2)
    transport = GatewayTransport(scan.config.route.base_url, timeout_seconds=5.0)
    posts, approvals, releases = [], [], []
    results, quote_calls, budgets, timeline = [], [], [], []
    fault = KeyboardInterrupt("synthetic scan interruption")

    def withdraw():
        _install(policy_root, 2, scan.grants, _OPERATIONS, [])

    def post(owner, path, body, *, deadline):
        posts.append((owner, path, body, deadline, pool._active))
        timeline.append("post")
        if case in {"withdraw-after-post", "record-withdrawn"}:
            withdraw()
        line = None if case == "unsupported" else _LINE
        usage = {"input_tokens": 31, "output_tokens": 4}
        if case == "record-zero":
            usage = {"input_tokens": 31, "output_tokens": 0}
        elif case == "record-absent":
            usage = None
        text = "synthetic malformed quote" if case == "record-malformed" else json.dumps(
            {"quote": line},
        )
        return 200, _provider_response(text, usage)

    def observe(request, payload, render_attempt, cutoff):
        budgets.append((request, payload, cutoff))
        if case == "record-denied-before-post":
            withdraw()
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=scan.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=render_attempt,
        )

    def authorize(reviewed, cutoff):
        approvals.append(("lookup", pool._active))
        if case == "question-drift":
            object.__setattr__(handoff.route_admission.request, "question", "changed question")
        return monotonic() < cutoff <= end and reviewed == (chosen, other)

    def allow_image(page, cutoff):
        approvals.append(("image", pool._active))
        if case == "approval-interrupt":
            raise fault
        return monotonic() < cutoff <= end and page == chosen

    def approve_citation(page, cutoff):
        approvals.append(("citation", pool._active))
        return monotonic() < cutoff <= end and page == chosen

    def record_result(request_id, outcome, usage, cutoff):
        results.append((request_id, outcome, usage, cutoff, monotonic(), pool._active))
        timeline.append("result")
        return True

    real_quote = transcription.quote_page

    def quote_page(binding, png, **options):
        quote_calls.append(options)
        return real_quote(binding, png, **options)

    real_release = ServingOperationSlot.release

    def release(slot):
        releases.append(pool._active)
        timeline.append("release")
        real_release(slot)
        if case == "withdraw-on-release":
            withdraw()
        elif case == "release-error":
            raise OSError("synthetic slot release fault")
        elif case == "release-interrupt":
            raise fault

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    monkeypatch.setattr(ServingOperationSlot, "release", release)
    monkeypatch.setattr(transcription, "quote_page", quote_page)
    result_options = {}
    if case.startswith("record-"):
        result_options["record_result"] = object() if case == "record-invalid" else record_result
    budget = GatewayRenderedBudgetRoute(
        256, "synthetic-count-policy", "synthetic-template",
        GatewayRenderedBudgetObserverWithEnd(observe),
    )
    held = admit_serving_operation(handoff.route_admission, pool) if case == "capacity" else None
    with closing(OriginalStore._open_existing(scan.root, end=end)) as originals:
        def execute():
            return execute_scan_answer(
                handoff, reader=reader, request_id="other" if case == "identity" else _REQUEST_ID,
                restrictions=scan.restrictions, end=end, pool=pool, root=scan.root,
                pages=scan.pages, authorize=authorize, allow_image=allow_image,
                approve_citation=approve_citation, inventory=scan.inventory, originals=originals,
                model=scan.model, projector_fingerprint=scan.projector, config=scan.config,
                transport=transport, budget=budget, byte_ceiling=4096, image_ceiling=4096,
                **result_options,
            )

        if case in {"answered", "unsupported", "miss", "record-zero", "record-absent"}:
            result = execute()
            assert type(result) is ServedScan
            assert result.status == {"answered": "answered", "unsupported": "unsupported",
                                     "miss": "no_hit", "record-zero": "answered",
                                     "record-absent": "answered"}[case]
            if result.status == "answered":
                citation = json.loads(result.citation)
                assert citation["request_id"] == _REQUEST_ID and citation["excerpt"] == _LINE
                assert citation["document_revision"] == scope.revision_id
                assert citation["source_span"]["anchor"] == "page:1:line:1"
            else:
                assert result.citation is None
            if case in {"miss", "record-absent"}:
                assert result.usage is None
            else:
                assert result.usage.input_tokens == 31
                if case == "record-zero":
                    assert result.usage.output_tokens == 0
        elif case == "capacity":
            try:
                result = execute()
                assert type(result) is ServingSlotOutcome and result.kind == "serving-slot-limit"
                assert not approvals and not posts and not releases and pool._active == 1
            finally:
                held.release()
        elif case in {"release-interrupt", "approval-interrupt"}:
            with pytest.raises(KeyboardInterrupt) as caught:
                execute()
            assert caught.value is fault
            for frame, _ in walk_tb(caught.value.__traceback__):
                if frame.f_globals.get("__name__") == execute_scan_answer.__module__:
                    assert not any(value is handoff or value is _SUPPLIED
                                   for value in frame.f_locals.values())
        else:
            with pytest.raises(ValueError, match="^private scan serving refused$") as caught:
                execute()
            assert caught.value.__cause__ is caught.value.__context__ is None

    assert pool._active == 0
    assert releases == ([] if case in {"identity", "record-invalid"} else [1])
    assert all(active == 1 for _, active in approvals)
    if case in {"answered", "unsupported", "withdraw-after-post", "withdraw-on-release",
                "release-error", "release-interrupt", "record-zero", "record-absent",
                "record-malformed", "record-withdrawn"}:
        (owner, path, body, cutoff, active), = posts
        assert owner is transport and path == RESPONSES_PATH and cutoff <= end and active == 1
        assert _SUPPLIED not in body
    else:
        assert posts == []
    if case in {"answered", "withdraw-on-release", "release-error", "release-interrupt",
                "record-zero", "record-absent"}:
        assert ("citation", 1) in approvals
    else:
        assert ("citation", 1) not in approvals

    if case in {"record-zero", "record-absent", "record-malformed", "record-withdrawn"}:
        (request_id, outcome, usage, cutoff, recorded_at, active), = results
        (quote_options,) = quote_calls
        (rendered, payload, render_cutoff), = budgets
        assert quote_options["record_result"] is record_result and quote_options["end"] is end
        assert request_id == quote_options["request_id"] == rendered.request_id == _REQUEST_ID
        assert quote_options["question"] == _QUESTION
        assert posts[0][2] == payload and posts[0][3] == render_cutoff == cutoff < end
        assert recorded_at < cutoff and active == 1
        assert outcome is CompletionOutcome.TERMINAL
        expected_output = 0 if case == "record-zero" else 4
        if case == "record-absent":
            assert usage is None
        else:
            assert type(usage) is UsageMetrics
            assert (usage.input_tokens, usage.output_tokens) == (31, expected_output)
        assert timeline == ["post", "result", "release"]
    else:
        assert results == []
        if case == "record-denied-before-post":
            (quote_options,) = quote_calls
            assert quote_options["record_result"] is record_result and quote_options["end"] is end
            assert len(budgets) == 1 and timeline == ["release"]
        elif case == "record-invalid":
            assert approvals == quote_calls == budgets == timeline == []
        else:
            assert all("record_result" not in options for options in quote_calls)
