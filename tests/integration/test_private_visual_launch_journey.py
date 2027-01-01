"""Supervisor launch over real loopback with an image-only PDF fixture.

The retained PNG, review decisions, Gateway qualification, budget counts
and final provider reply are synthetic. Store, reader, evidence-file checks,
listener and dispatch use the existing owners.
"""

from concurrent.futures import Future
from dataclasses import replace
import json
from math import isfinite
from queue import Empty, Queue
from threading import Event, Thread
from time import monotonic

import pytest

from slaif_raggedized_helper import private_online_listener as listener
from slaif_raggedized_helper import private_online_serving_process as process
from slaif_raggedized_helper import private_visual_quote as quote_protocol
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
from slaif_raggedized_helper.private_page_visual_blocks import read_reviewed_page_blocks
from slaif_raggedized_helper.private_scan_plan import ScanPlanApproval
from slaif_raggedized_helper.private_scan_roster import scan_roster_bytes
from slaif_raggedized_helper.private_scan_selection import ScanSelection
from slaif_raggedized_helper.private_visual_launch import run_visual_serving
from slaif_raggedized_helper.schema import CompletionOutcome, UsageMetrics
from test_private_online_serving_gateway import _association, _synthetic_current
from test_private_online_serving_gateway_current_file import _row, _wire, _write
from test_private_online_serving_input import _answer_head
from test_private_page_observation_journey import _provider_response
from test_private_scan_answer_journey import _LINE, _PNG, _QUESTION
from test_private_scan_loopback import _exchange, wire
from test_private_scan_owned_journey import (
    _CAP,
    _assert_settled,
    owned_scan,  # noqa: F401
    scan,  # noqa: F401
    serving,  # noqa: F401
)
from test_private_scan_policy_journey import _SUPPLIED
import test_private_scan_serving_journey as scan_fixtures


@pytest.fixture
def launch_owned(request, monkeypatch):
    # The existing policy fixture still provisions the real reader.
    monkeypatch.setattr(scan_fixtures, "_OPERATIONS", ("answer", "search", "sources:read"))
    return request.getfixturevalue("owned_scan")


def _search_request(question="RAVEN", **filters):
    body = json.dumps({
        "question": question, "corpus_ids": ["scans"], "product_version": "1", **filters,
    }).encode("utf-8")
    return wire._raw_head("POST", "/v1/search", [
        (b"Host", b"synthetic-visual-launch"),
        (b"Authorization", b"Bearer " + _SUPPLIED),
        (b"Content-Length", str(len(body)).encode("ascii")),
    ]) + body


def _search_hits(reply):
    status, payload = reply
    assert status == 200
    response = json.loads(payload)
    request_id = response["request_id"]
    assert isinstance(request_id, str) and len(request_id) == 32
    int(request_id, 16)
    assert response == {
        "request_id": request_id, "status": "success", "evidence_kind": "reviewed_scan",
        "retrieval_mode": "reviewed_scan_lexical", "hits": response["hits"],
    }
    return response["hits"]


def _assert_search_hit(hit, owned, page, end):
    _, blocks = read_reviewed_page_blocks(
        owned.roots.derived, page.manifest_id, page.work, revision=page.revision,
        authorize=lambda work, cutoff: work is page.work and cutoff is end,
        end=end,
    )
    lines = [
        {"excerpt": block.text, "source_span": {
            "block_id": block.block_id, "start": 0, "end": len(block.text), "anchor": block.anchor,
        }}
        for block in blocks
    ]
    citation = owned.citation
    score = hit["lexical_score"]
    assert type(score) in (float, int) and isfinite(score) and score > 0
    assert hit == {
        "document_id": citation["document_id"], "document_revision": page.revision.revision_id,
        "product_version": citation["product_version"], "page_number": 1,
        "image_path": citation["image_path"], "lexical_score": score,
        "origin": "visual_transcription", "uncertainty": citation["uncertainty"], "lines": lines,
    }
    assert lines[0]["excerpt"] == _LINE


@pytest.mark.parametrize("case", [
    "withdrawal", "changed-gateway", "search", "receipt-answer", "receipt-null",
    "receipt-malformed", "receipt-late-review", "receipt-predispatch", "receipt-denied",
])
def test_visual_launch_journey(launch_owned, tmp_path, monkeypatch, case):
    owned = launch_owned
    change_during_render = case == "changed-gateway"
    observe_result = case.startswith("receipt-")
    review_allowed = True
    session = owned.serving
    fixture, end = session.scan, session.end
    pages = (session.chosen, session.other)
    assert pages[0].revision == pages[1].revision
    inventory = prepare_stored_page_inventory(
        owned.roots.originals, tuple((page.work.binding, _PNG) for page in pages),
        max_pages=2, max_bytes=2 * len(_PNG), end=end,
    )
    page_records = ServingPages(inventory, owned.pages.custody)
    directory = tmp_path / "approved-visual"
    directory.mkdir(mode=0o700)
    roster = directory / "roster.json"
    pin = _write(roster, scan_roster_bytes(pages, generation=1, end=end))
    selected = ScanSelection(
        path=str(roster), expected_sha256=pin, generation=1,
        authorize_review=lambda page, cutoff: (
            review_allowed and page in pages and monotonic() < cutoff
        ),
    )
    association, declared = _association(fixture.config)
    association = replace(
        association, policy_epoch=session.reader.read_selection().generation,
        snapshot_id="sha256:" + pin,
    )
    current_path = directory / "gateway.json"
    evidence = _row(_synthetic_current(association, declared))
    reference = ServingPlanReference(str(current_path), _write(current_path, _wire(evidence)))

    def count_text(*_):
        pytest.fail("visual-only launch reached the text counter")

    text_budget = prepare_serving_gateway_budget(
        fixture.config, association.runtime_scope,
        GatewayTextCountDeclaration(
            association.route_identity, association.runtime_scope,
            "synthetic-text-count", "synthetic-text-template", 256, 4096, count_text,
        ),
        end=end,
    )
    rendered, posts, usage = [], [], []
    receipts, events = [], []
    reported_usage = {
        "input_tokens": 31, "output_tokens": 0 if observe_result else 4,
    } if case != "receipt-null" else None
    metrics = UsageMetrics(**reported_usage) if reported_usage is not None else None
    quote_text = json.dumps({"quote": None if case == "receipt-null" else _LINE})
    if case == "receipt-malformed":
        quote_text = '{"quote":"one","quote":"two"}'

    def observe(request, payload, render_attempt, cutoff):
        nonlocal review_allowed
        assert request.images == [pages[0].work.binding.image_ref]
        assert monotonic() < cutoff
        rendered.append((request.request_id, payload, cutoff))
        if case == "receipt-predispatch":
            review_allowed = False
        if change_during_render:
            replacement = directory / "changed.json"
            _write(replacement, _wire(dict(evidence, ready=False)))
            replacement.replace(current_path)
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=fixture.backend, template_build_id="synthetic-image-template",
            tokenizer_policy="synthetic-image-count", context_capacity=128,
            render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        nonlocal review_allowed
        assert path == RESPONSES_PATH and monotonic() < deadline
        assert owner.base_url == fixture.config.route.base_url.rstrip("/")
        posts.append((body, deadline))
        events.append("post")
        if case == "receipt-late-review":
            review_allowed = False
        return 200, _provider_response(quote_text, reported_usage)

    def record_result(request_id, outcome, observed, cutoff):
        receipts.append((request_id, outcome, observed, cutoff))
        events.append("result")
        return case != "receipt-denied" and monotonic() < cutoff

    def account(request_id, status, observed, cutoff):
        usage.append((request_id, status, observed, cutoff))
        events.append("disposition")
        return monotonic() < cutoff

    if observe_result:
        parse_quote = quote_protocol.parse_visual_quote

        def parse(text):
            events.append("parse")
            return parse_quote(text)

        monkeypatch.setattr(quote_protocol, "parse_visual_quote", parse)

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    approval = ScanPlanApproval(
        plan_sha256=pin, pages=pages, inventory=inventory,
        authorize=lambda eligible, question, _: eligible == pages and question == _QUESTION,
        allow_image=lambda page, question, _: page == pages[0] and question == _QUESTION,
        approve_citation=lambda page, question, _: page == pages[0] and question == _QUESTION,
        model=fixture.model, projector_fingerprint=fixture.projector,
        image_budget=ServingGatewayBudget(
            association.route_identity, association.runtime_scope,
            GatewayRenderedBudgetRoute(
                128, "synthetic-image-count", "synthetic-image-template",
                GatewayRenderedBudgetObserverWithEnd(observe),
            ),
        ),
        record_usage=account,
        **({"record_result": record_result} if observe_result else {}),
    )

    reviews = []
    dispatches = []
    release = True
    change_layout = False

    def authorize_layout(page, question, cutoff):
        pytest.fail("the literal launch reached layout authorization")

    def authorize_search(eligible, question, phase, cutoff):
        reviews.append((eligible, question, phase, cutoff))
        if change_layout:
            object.__setattr__(dispatches[0], "authorize_layout", lambda *args: True)
        return release if phase == "release" else True

    search_options = (
        {"authorize_search": authorize_search, "authorize_layout": authorize_layout}
        if case == "search" else {}
    )
    bound, outcome, stop = Queue(maxsize=1), Future(), Event()
    pools = []
    bootstrap = listener.bootstrap_private_listener
    serve_process = process.serve_private_serving_process

    def capture_slots(*args, **kwargs):
        pools.append(kwargs["slots"])
        dispatches.append(kwargs["scan_profile"])
        return serve_process(*args, **kwargs)

    monkeypatch.setattr(process, "serve_private_serving_process", capture_slots)

    def capture_listener(*args):
        sock = bootstrap(*args)
        bound.put_nowait(sock)
        return sock

    monkeypatch.setattr(listener, "bootstrap_private_listener", capture_listener)

    def serve():
        try:
            outcome.set_result(run_visual_serving(
                selected, approval, config=fixture.config, reference=reference,
                reader=session.reader, code_scope=association.code_scope,
                model_scope=association.model_scope, runtime_scope=association.runtime_scope,
                text_budget=text_budget, page_records=page_records, store_roots=owned.roots,
                output_reserve=24, deadline_seconds=4.0,
                aggregate_read_cap=pages[0].revision.source.size, byte_ceiling=_CAP,
                body_cap_bytes=_CAP, port=0, backlog=4, accept_wait_seconds=0.1,
                operation_duration_seconds=4.0, stop_requested=stop.is_set,
                startup_end=end, restrictions=fixture.restrictions, **search_options,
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
        assert address[0] == "127.0.0.1" and address[1] > 0
        public = [(b"Host", b"synthetic-visual-launch")]
        protected = [*public, (b"Authorization", b"Bearer " + _SUPPLIED)]
        body = json.dumps({
            "question": _QUESTION, "corpus_ids": ["scans"], "product_version": "1",
        }).encode("utf-8")
        request = _answer_head(body, auth=b"Bearer " + _SUPPLIED) + body

        def get(target, headers=public):
            return _exchange(address, wire._raw_head("GET", target, headers))

        def refused(reply, status, code):
            actual, payload = reply
            assert actual == status and json.loads(payload)["code"] == code
            assert _PNG not in payload and _LINE.encode() not in payload

        assert get("/readyz") == (200, b"ready")
        assert get("/healthz") == (200, b"alive")
        assert rendered == posts == usage == receipts == events == []
        if case == "search":
            dispatch, = dispatches
            assert dispatch.authorize_search is authorize_search
            assert dispatch.authorize_layout is authorize_layout
            search = _search_request(retrieval_mode="reviewed_scan_lexical", limit=1)
            (hit,) = _search_hits(_exchange(address, search))
            _assert_search_hit(hit, owned, pages[0], end)
            assert get(hit["image_path"], protected) == (200, _PNG)
            assert {phase for _, _, phase, _ in reviews} == {"lookup", "release"}
            for eligible, question, phase, cutoff in reviews:
                assert type(eligible) is tuple and question == "RAVEN"
                assert eligible == (pages if phase == "lookup" else pages[:1])
                assert type(cutoff) is float
                assert cutoff is reviews[0][3]
            assert _search_hits(_exchange(address, _search_request("quartzite"))) == []
            assert _search_hits(_exchange(address, _search_request(product_version="2"))) == []

            reviews.clear()
            release = 1
            reply = _exchange(address, search)
            refused(reply, 503, "profile-unavailable")
            assert "hits" not in json.loads(reply[1])
            assert any(phase == "release" for _, _, phase, _ in reviews)
            release = True

            change_layout = True
            reviews.clear()
            try:
                refused(_exchange(address, search), 503, "profile-unavailable")
                assert {phase for _, _, phase, _ in reviews} == {"lookup"}
                _assert_settled(page_records)
                assert pools[0]._active == 0
            finally:
                change_layout = False
                object.__setattr__(dispatch, "authorize_layout", authorize_layout)

            replacement = directory / "next-roster.json"
            _write(replacement, scan_roster_bytes(pages, generation=2, end=end))
            replacement.replace(roster)
            refused(_exchange(address, search), 503, "profile-unavailable")
            session.select(2, (session.narrow_scope,))
            refused(_exchange(address, search), 503, "profile-unavailable")
            refused(get(hit["image_path"], protected), 404, "source-unavailable")
            assert rendered == posts == usage == receipts == events == []
        else:
            refused(_exchange(address, _search_request()), 503, "profile-unavailable")
            answer_reply = _exchange(address, request)
            _assert_settled(page_records)
            (pool,) = pools
            assert pool._active == 0
            if observe_result:
                status, payload = answer_reply
                response = json.loads(payload)
                model_id, rendered_body, cutoff = rendered[0]
                assert len(rendered) == 1 and type(cutoff) is float
                assert response["request_id"] == model_id
                if case == "receipt-predispatch":
                    assert posts == receipts == usage == events == []
                else:
                    assert posts == [(rendered_body, cutoff)]
                    assert receipts == [(model_id, CompletionOutcome.TERMINAL, metrics, cutoff)]
                    assert type(receipts[0][1]) is CompletionOutcome
                    assert type(receipts[0][2]) is type(metrics)
                    assert type(receipts[0][3]) is float

                if case in {"receipt-answer", "receipt-null"}:
                    answered = case == "receipt-answer"
                    citations = [dict(owned.citation, request_id=model_id)] if answered else []
                    assert status == 200 and response == {
                        "request_id": model_id, "evidence_kind": "reviewed_scan",
                        "status": "answered" if answered else "insufficient_evidence",
                        "answer": _LINE if answered else None,
                        "citations": citations,
                    }
                    assert events == ["post", "result", "parse", "disposition"]
                    (disposition_id, disposition, disposition_usage, disposition_end), = usage
                    assert (disposition_id, disposition, disposition_usage) == (
                        model_id, "answered" if answered else "unsupported", metrics,
                    )
                    assert type(disposition_end) is float and cutoff <= disposition_end
                    if answered:
                        assert receipts[0][2] is not disposition_usage
                else:
                    if case in {"receipt-malformed", "receipt-denied"}:
                        refused(answer_reply, 500, "route-internal")
                    else:
                        refused(answer_reply, 503, "profile-unavailable")
                    assert set(response) == {"code", "message", "request_id"}
                    assert usage == []
                    if case != "receipt-predispatch":
                        expected = ["post", "result"]
                        if case != "receipt-denied":
                            expected.append("parse")
                        assert events == expected
                session.select(2, (session.narrow_scope,))
            elif change_during_render:
                refused(answer_reply, 503, "profile-unavailable")
                assert len(rendered) == 1 and posts == []
            else:
                status, payload = answer_reply
                assert status == 200
                answer = json.loads(payload)
                request_id = answer["request_id"]
                citation = dict(owned.citation, request_id=request_id)
                assert answer == {
                    "request_id": request_id, "evidence_kind": "reviewed_scan",
                    "status": "answered", "answer": _LINE, "citations": [citation],
                }
                assert get(citation["image_path"], protected) == (200, _PNG)
                (model_id, rendered_body, cutoff), = rendered
                assert model_id == request_id and posts == [(rendered_body, cutoff)]
                (disposition_id, disposition, observed, disposition_end), = usage
                assert (disposition_id, disposition, observed) == (request_id, "answered", metrics)
                assert cutoff <= disposition_end
                assert receipts == [] and events == ["post", "disposition"]
                session.select(2, (session.narrow_scope,))
                refused(get(citation["image_path"], protected), 404, "source-unavailable")

        assert get("/readyz") == (503, b"unavailable")
        assert get("/healthz") == (200, b"alive")
        refused(_exchange(address, request), 503, "profile-unavailable")
        if case == "search":
            assert rendered == posts == usage == receipts == events == []
        else:
            dispatched = case not in {"changed-gateway", "receipt-predispatch"}
            assert len(rendered) == 1 and len(posts) == int(dispatched)
            assert len(receipts) == int(observe_result and dispatched)
            assert len(usage) == int(case in {"withdrawal", "receipt-answer", "receipt-null"})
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
