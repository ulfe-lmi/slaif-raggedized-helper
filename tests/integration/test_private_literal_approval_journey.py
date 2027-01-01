"""Independent literal relevance review through an owned loopback listener."""

from concurrent.futures import Future
from dataclasses import replace
import json
from queue import Empty, Queue
from threading import Event, Thread
from time import monotonic

import pytest

from slaif_raggedized_helper import private_online_listener as listener
from slaif_raggedized_helper import private_online_serving_process as process
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_page_inventory import prepare_stored_page_inventory
from slaif_raggedized_helper.private_online_serving_gateway import ServingGatewayBudget
from slaif_raggedized_helper.private_online_serving_gateway_budget import (
    GatewayTextCountDeclaration,
    prepare_serving_gateway_budget,
)
from slaif_raggedized_helper.private_online_serving_pages import ServingPages
from slaif_raggedized_helper.private_online_serving_plan import ServingPlanReference
from slaif_raggedized_helper.private_scan_plan import ScanPlanApproval
from slaif_raggedized_helper.private_scan_roster import scan_roster_bytes
from slaif_raggedized_helper.private_scan_selection import ScanSelection
from slaif_raggedized_helper.private_scan_serving import LayoutReview
from slaif_raggedized_helper.private_visual_launch import run_visual_serving
from slaif_raggedized_helper.schema import CompletionOutcome, UsageMetrics
from slaif_raggedized_helper.source_evidence import _json
from test_private_online_serving_gateway import _association, _synthetic_current
from test_private_online_serving_gateway_current_file import _row, _wire, _write
from test_private_online_serving_input import _answer_head
from test_private_page_observation_journey import _provider_response
from test_private_scan_answer_journey import _LINE, _PNG, _QUESTION
from test_private_scan_follow_journey import _OTHER_SUPPLIED
from test_private_scan_loopback import _exchange, wire
from test_private_scan_owned_journey import _CAP, _assert_settled, owned_scan, scan, serving
from test_private_scan_policy_journey import _SUPPLIED
from test_private_visual_launch_journey import launch_owned

__all__ = ["launch_owned", "owned_scan", "scan", "serving"]

_UNRELATED = "Where are the PUMP outlets on the RAVEN page?"
_USAGE = {"input_tokens": 31, "output_tokens": 4}


def _unexpected(*args, **kwargs):
    pytest.fail("literal answer reached the text counter or layout review")


@pytest.mark.parametrize("case", ["legacy", "approved", "unrelated", "late-withdrawal"])
def test_literal_relevance_at_owned_listener(launch_owned, tmp_path, monkeypatch, case):
    owned = launch_owned
    session = owned.serving
    fixture, startup_end = session.scan, session.end
    page = session.chosen
    pages = (page,)
    inventory = prepare_stored_page_inventory(
        owned.roots.originals, ((page.work.binding, _PNG),),
        max_pages=1, max_bytes=len(_PNG), end=startup_end,
    )
    page_records = ServingPages(inventory, owned.pages.custody)
    question = _UNRELATED if case in {"legacy", "unrelated"} else _QUESTION
    roster = tmp_path / "literal-roster.json"
    pin = _write(roster, scan_roster_bytes(pages, generation=1, end=startup_end))
    selected = ScanSelection(
        path=str(roster), expected_sha256=pin, generation=1,
        authorize_review=lambda candidate, cutoff: candidate == page and monotonic() < cutoff,
    )
    association, declared = _association(fixture.config)
    association = replace(
        association, policy_epoch=session.reader.read_selection().generation,
        snapshot_id="sha256:" + pin,
    )
    path = tmp_path / "literal-gateway.json"
    reference = ServingPlanReference(
        str(path), _write(path, _wire(_row(_synthetic_current(association, declared)))),
    )
    text_budget = prepare_serving_gateway_budget(
        fixture.config, association.runtime_scope,
        GatewayTextCountDeclaration(
            association.route_identity, association.runtime_scope,
            "synthetic-text-count", "synthetic-text-template", 256, 4096, _unexpected,
        ),
        end=startup_end,
    )
    rendered, posts, receipts, usage, reviews, events = [], [], [], [], [], []
    pools = []

    def render(request, payload, render_attempt, cutoff):
        assert request.images == [page.work.binding.image_ref]
        prompt = request.items[0].text
        assert json.dumps(question) in prompt and _LINE not in prompt
        rendered.append((request.request_id, payload, cutoff))
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=fixture.backend, template_build_id="synthetic-image-template",
            tokenizer_policy="synthetic-image-count", context_capacity=128,
            render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        assert path == RESPONSES_PATH and monotonic() < deadline
        assert owner.base_url == fixture.config.route.base_url.rstrip("/")
        posts.append((body, deadline))
        events.append("post")
        return 200, _provider_response(json.dumps({"quote": _LINE}), _USAGE)

    def record_result(request_id, outcome, observed, cutoff):
        receipts.append((request_id, outcome, observed, cutoff))
        events.append("result")
        return True

    def record_usage(request_id, status, observed, end):
        usage.append((request_id, status, observed, end))
        events.append("usage")
        return True

    def approve_literal(candidate, admitted_question, citation, end):
        assert candidate == page and candidate is not page and admitted_question == question
        assert type(citation) is bytes and type(end) is float and monotonic() < end <= startup_end
        assert len(receipts) == 1
        expected = dict(owned.citation, request_id=receipts[0][0])
        assert citation == _json(expected)
        reviews.append((citation, end))
        if usage:
            _assert_settled(page_records)
            assert pools[0]._active == 0
            events.append("release-review")
            return case != "late-withdrawal"
        events.append("review")
        return admitted_question == _QUESTION

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    review = {} if case == "legacy" else {"approve_literal": approve_literal}
    approval = ScanPlanApproval(
        plan_sha256=pin, pages=pages, inventory=inventory,
        authorize=lambda eligible, admitted, _: eligible == pages and admitted == question,
        allow_image=lambda candidate, admitted, _: candidate == page and admitted == question,
        approve_citation=lambda candidate, admitted, _: candidate == page and admitted == question,
        model=fixture.model, projector_fingerprint=fixture.projector,
        image_budget=ServingGatewayBudget(
            association.route_identity, association.runtime_scope,
            GatewayRenderedBudgetRoute(
                128, "synthetic-image-count", "synthetic-image-template",
                GatewayRenderedBudgetObserverWithEnd(render),
            ),
        ),
        record_usage=record_usage, record_result=record_result,
        layout_review=LayoutReview(_unexpected, _unexpected), **review,
    )
    bound, outcome, stop = Queue(maxsize=1), Future(), Event()
    bootstrap = listener.bootstrap_private_listener
    serve_process = process.serve_private_serving_process

    def capture_listener(*args):
        sock = bootstrap(*args)
        bound.put_nowait(sock)
        return sock

    def capture_slots(*args, **kwargs):
        pools.append(kwargs["slots"])
        return serve_process(*args, **kwargs)

    monkeypatch.setattr(listener, "bootstrap_private_listener", capture_listener)
    monkeypatch.setattr(process, "serve_private_serving_process", capture_slots)

    def serve():
        try:
            outcome.set_result(run_visual_serving(
                selected, approval, config=fixture.config, reference=reference,
                reader=session.reader, code_scope=association.code_scope,
                model_scope=association.model_scope, runtime_scope=association.runtime_scope,
                text_budget=text_budget, page_records=page_records, store_roots=owned.roots,
                output_reserve=24, deadline_seconds=4.0,
                aggregate_read_cap=page.revision.source.size, byte_ceiling=_CAP,
                body_cap_bytes=_CAP, port=0, backlog=4, accept_wait_seconds=0.1,
                operation_duration_seconds=4.0, stop_requested=stop.is_set,
                startup_end=startup_end, restrictions=fixture.restrictions,
            ))
        except BaseException as error:
            outcome.set_exception(error)

    worker = Thread(target=serve, daemon=True)
    worker.start()
    sock = None
    try:
        try:
            sock = bound.get(timeout=5.0)
        except Empty:
            if outcome.done():
                outcome.result()
            raise
        address = sock.getsockname()
        assert address[0] == "127.0.0.1" and events == []
        body = _json({"question": question, "corpus_ids": ["scans"], "product_version": "1"})
        status, payload = _exchange(address, _answer_head(body, auth=b"Bearer " + _SUPPLIED) + body)
        response = json.loads(payload)
        request_id = response["request_id"]
        _assert_settled(page_records)
        assert pools[0]._active == 0

        (model_request, wire_body, cutoff), = rendered
        observed = UsageMetrics(**_USAGE)
        assert model_request == request_id and posts == [(wire_body, cutoff)]
        assert receipts == [(request_id, CompletionOutcome.TERMINAL, observed, cutoff)]
        (accounted_id, disposition, accounted_usage, end), = usage
        assert accounted_id == request_id and accounted_usage == observed
        assert cutoff <= end <= startup_end
        assert events[:2] == ["post", "result"]
        assert all(review_end == end for _, review_end in reviews)

        if case in {"legacy", "approved"}:
            assert status == 200 and disposition == "answered"
            citation = dict(owned.citation, request_id=request_id)
            assert payload == _json({
                "request_id": request_id, "status": "answered", "evidence_kind": "reviewed_scan",
                "answer": _LINE, "citations": [citation],
            })
            if case == "legacy":
                assert events == ["post", "result", "usage"] and reviews == []
            else:
                assert events.index("review") < events.index("usage")
                assert events[-1] == "release-review"
            for token in (_SUPPLIED, _OTHER_SUPPLIED):
                follow = wire._raw_head("GET", citation["image_path"], [
                    (b"Host", b"synthetic-literal-approval"),
                    (b"Authorization", b"Bearer " + token),
                ])
                follow_status, follow_body = _exchange(address, follow)
                if token == _SUPPLIED:
                    assert (follow_status, follow_body) == (200, _PNG)
                else:
                    assert follow_status == 404 and json.loads(follow_body)["code"] == (
                        "source-unavailable"
                    )
        elif case == "unrelated":
            assert status == 200 and disposition == "unsupported"
            assert events == ["post", "result", "review", "usage"]
            assert response == {
                "request_id": request_id, "status": "insufficient_evidence",
                "evidence_kind": "reviewed_scan", "answer": None, "citations": [],
            }
        else:
            assert disposition == "answered"
            assert events.index("review") < events.index("usage")
            assert events[-1] == "release-review"
            assert (status, response["code"]) in {
                (500, "route-internal"), (503, "profile-unavailable"),
            }
            assert set(response) == {"code", "message", "request_id"}
            assert _LINE.encode() not in payload
    finally:
        stop.set()
        worker.join(timeout=5.0)
        if worker.is_alive() and sock is not None:
            sock.close()
            worker.join(timeout=5.0)
        assert not worker.is_alive()

    assert outcome.result(timeout=0) == process.PrivateServingProcessOutcome(
        process.KIND_STOPPED, None,
    )
    assert sock.fileno() == -1
    _assert_settled(page_records)
