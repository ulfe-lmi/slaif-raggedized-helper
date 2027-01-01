"""Private serving with a real admitted handoff, scan and selected policy.

The joint proof includes the handoff sibling. A disposable socket pair admits
the request and a synthetic final Gateway transport observes the single POST.
"""

from contextlib import closing
import json
from time import monotonic
from traceback import walk_tb

import pytest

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
    "approval-interrupt",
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
    fault = KeyboardInterrupt("synthetic scan interruption")

    def withdraw():
        _install(policy_root, 2, scan.grants, _OPERATIONS, [])

    def post(owner, path, body, *, deadline):
        posts.append((owner, path, body, deadline, pool._active))
        if case == "withdraw-after-post":
            withdraw()
        line = None if case == "unsupported" else _LINE
        return 200, _provider_response(
            json.dumps({"quote": line}), {"input_tokens": 31, "output_tokens": 4},
        )

    def observe(request, payload, render_attempt, cutoff):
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

    real_release = ServingOperationSlot.release

    def release(slot):
        releases.append(pool._active)
        real_release(slot)
        if case == "withdraw-on-release":
            withdraw()
        elif case == "release-error":
            raise OSError("synthetic slot release fault")
        elif case == "release-interrupt":
            raise fault

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    monkeypatch.setattr(ServingOperationSlot, "release", release)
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
            )

        if case in {"answered", "unsupported", "miss"}:
            result = execute()
            assert type(result) is ServedScan
            assert result.status == {"answered": "answered", "unsupported": "unsupported",
                                     "miss": "no_hit"}[case]
            if case == "answered":
                citation = json.loads(result.citation)
                assert citation["request_id"] == _REQUEST_ID and citation["excerpt"] == _LINE
                assert citation["document_revision"] == scope.revision_id
                assert citation["source_span"]["anchor"] == "page:1:line:1"
            else:
                assert result.citation is None
            if case == "miss":
                assert result.usage is None
            else:
                assert result.usage.input_tokens == 31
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
    assert releases == ([] if case == "identity" else [1])
    assert all(active == 1 for _, active in approvals)
    if case in {"answered", "unsupported", "withdraw-after-post", "withdraw-on-release",
                "release-error", "release-interrupt"}:
        (owner, path, body, cutoff, active), = posts
        assert owner is transport and path == RESPONSES_PATH and cutoff <= end and active == 1
        assert _SUPPLIED not in body
    else:
        assert posts == []
    if case in {"answered", "withdraw-on-release", "release-error", "release-interrupt"}:
        assert ("citation", 1) in approvals
    else:
        assert ("citation", 1) not in approvals
