"""Supervised layout answers through the real synthetic loopback launch."""

from base64 import b64encode
from concurrent.futures import Future
from dataclasses import replace
import json
from queue import Empty, Queue
from threading import Event, Thread
from time import monotonic

import pytest

from slaif_raggedized_helper import private_layout_selection as selection
from slaif_raggedized_helper import private_online_listener as listener
from slaif_raggedized_helper import private_online_serving_process as process
from slaif_raggedized_helper import private_page_transcription as transcription
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_layout_choices import encode_choices, layout_choices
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
from test_private_layout_citations import prepare_layout
from test_private_online_serving_gateway import _association, _synthetic_current
from test_private_online_serving_gateway_current_file import _row, _wire, _write
from test_private_online_serving_input import _answer_head
from test_private_page_observation_journey import _provider_response
from test_private_scan_answer_journey import _PNG
from test_private_scan_loopback import _exchange, wire
from test_private_scan_owned_journey import _CAP, _assert_settled, owned_scan, scan, serving
from test_private_scan_policy_journey import _SUPPLIED
from test_private_visual_launch_journey import launch_owned

__all__ = ["launch_owned", "owned_scan", "prepare_layout", "scan", "serving"]

_QUESTION = "What is the Cilj for ORION?"
_USAGE = {"input_tokens": 31, "output_tokens": 2}


def _unexpected(*args, **kwargs):
    pytest.fail("layout launch reached an unrelated route or literal fallback")


@pytest.fixture
def layout_launch(prepare_layout, request, tmp_path):  # noqa: F811
    retained, _, _ = prepare_layout()
    # Publish before the existing owned fixture moves the derived store.
    owned = request.getfixturevalue("launch_owned")
    session = owned.serving
    fixture, end = session.scan, session.end
    page = retained["page"]
    pages = (page,)
    inventory = prepare_stored_page_inventory(
        owned.roots.originals, ((page.work.binding, _PNG),),
        max_pages=1, max_bytes=len(_PNG), end=end,
    )
    records = ServingPages(inventory, owned.pages.custody)
    directory = tmp_path / "layout-launch"
    directory.mkdir(mode=0o700)
    roster = directory / "roster.json"
    pin = _write(roster, scan_roster_bytes(pages, generation=1, end=end))
    association, declared = _association(fixture.config)
    association = replace(
        association, policy_epoch=session.reader.read_selection().generation,
        snapshot_id="sha256:" + pin,
    )
    path = directory / "gateway.json"
    evidence = _row(_synthetic_current(association, declared))
    reference = ServingPlanReference(str(path), _write(path, _wire(evidence)))
    budget = prepare_serving_gateway_budget(
        fixture.config, association.runtime_scope,
        GatewayTextCountDeclaration(
            association.route_identity, association.runtime_scope,
            "synthetic-text-count", "synthetic-text-template", 256, 4096, _unexpected,
        ),
        end=end,
    )
    options = dict(
        config=fixture.config, reference=reference, reader=session.reader,
        code_scope=association.code_scope, model_scope=association.model_scope,
        runtime_scope=association.runtime_scope, text_budget=budget, page_records=records,
        store_roots=owned.roots, output_reserve=24, deadline_seconds=4.0,
        aggregate_read_cap=page.revision.source.size, byte_ceiling=_CAP, body_cap_bytes=_CAP,
        port=0, backlog=4, accept_wait_seconds=0.1, operation_duration_seconds=4.0,
        startup_end=end, restrictions=fixture.restrictions,
    )
    return retained, options, roster, pin, association


@pytest.mark.parametrize("case", [
    "approved", "initial-denial", "unrelated", "missing", "search-only",
    "withdraw-after-usage", "reject-after-usage",
])
def test_supervised_layout_launch(layout_launch, monkeypatch, case):
    retained, options, roster, pin, association = layout_launch
    page = retained["page"]
    pages = (page,)
    choices = layout_choices(retained["layout"])
    records, end = options["page_records"], options["startup_end"]
    selected = 2 if case == "unrelated" else 1
    current = True
    events, rendered, posts, receipts, usage = [], [], [], [], []
    pools = []

    def authorize_choices(candidate, question, candidates, cutoff):
        assert candidate == page and question == _QUESTION and candidates == choices
        assert type(cutoff) is float and monotonic() < cutoff <= end
        events.append("choices")
        return case != "initial-denial"

    def authorize_answer(candidate, question, choice, cutoff):
        assert candidate == page and question == _QUESTION and choice == choices[selected - 1]
        assert type(cutoff) is float and monotonic() < cutoff <= end
        if usage:
            _assert_settled(records)
            assert pools[0]._active == 0
            events.append("release-review")
            return case != "reject-after-usage"
        events.append("relevance")
        return case != "unrelated"

    def render(request, payload, render_attempt, cutoff):
        assert request.images == [page.work.binding.image_ref]
        assert json.loads(request.items[0].text.rsplit("\n", 1)[-1]) == {
            "question": _QUESTION, "choices": json.loads(encode_choices(choices)),
        }
        rendered.append((request.request_id, payload, cutoff))
        events.append("budget")
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=page.work.backend_fingerprint,
            template_build_id="synthetic-image-template",
            tokenizer_policy="synthetic-image-count", context_capacity=256,
            render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        assert path == RESPONSES_PATH and monotonic() < deadline
        assert owner.base_url == options["config"].route.base_url.rstrip("/")
        posts.append((body, deadline))
        events.append("post")
        return 200, _provider_response(json.dumps({"choice": selected}), _USAGE)

    def record_result(request_id, outcome, observed, cutoff):
        receipts.append((request_id, outcome, observed, cutoff))
        events.append("result")
        return True

    def record_usage(request_id, status, observed, cutoff):
        nonlocal current
        usage.append((request_id, status, observed, cutoff))
        events.append("usage")
        if case == "withdraw-after-usage":
            current = False
        return True

    parse = selection.parse_layout_selection

    def parse_choice(text, *, count):
        assert count == len(choices)
        events.append("parse")
        return parse(text, count=count)

    monkeypatch.setattr(selection, "parse_layout_selection", parse_choice)
    monkeypatch.setattr(transcription, "quote_page", _unexpected)
    monkeypatch.setattr(GatewayTransport, "post_json", post)
    launch_selection = ScanSelection(
        path=str(roster), expected_sha256=pin, generation=1,
        authorize_review=lambda candidate, cutoff: (
            current and candidate == page and monotonic() < cutoff
        ),
    )
    review_options = {} if case in {"missing", "search-only"} else {
        "layout_review": LayoutReview(authorize_choices, authorize_answer),
    }
    approval = ScanPlanApproval(
        plan_sha256=pin, pages=pages, inventory=records.inventory,
        authorize=lambda eligible, question, _: eligible == pages and question == _QUESTION,
        allow_image=lambda candidate, question, _: candidate == page and question == _QUESTION,
        approve_citation=lambda candidate, question, _: candidate == page and question == _QUESTION,
        model=page.work.model, projector_fingerprint=page.work.projector_fingerprint,
        image_budget=ServingGatewayBudget(
            association.route_identity, association.runtime_scope,
            GatewayRenderedBudgetRoute(
                256, "synthetic-image-count", "synthetic-image-template",
                GatewayRenderedBudgetObserverWithEnd(render),
            ),
        ),
        record_usage=record_usage, record_result=record_result, **review_options,
    )
    search_options = {}
    if case == "search-only":
        search_options = {
            "authorize_search": lambda *_: True,
            "authorize_layout": lambda *_: True,
        }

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
                launch_selection, approval, stop_requested=stop.is_set,
                **options, **search_options,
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
        assert address[0] == "127.0.0.1"
        assert events == []
        body = json.dumps({
            "question": _QUESTION, "corpus_ids": ["scans"], "product_version": "1",
        }).encode()
        status, payload = _exchange(address, _answer_head(body, auth=b"Bearer " + _SUPPLIED) + body)
        response = json.loads(payload)
        request_id = response["request_id"]
        _assert_settled(records)
        assert pools[0]._active == 0

        dispatched = case not in {"missing", "search-only", "initial-denial"}
        observed = UsageMetrics(**_USAGE) if dispatched else None
        if dispatched:
            (model_request, wire_body, cutoff), = rendered
            assert model_request == request_id
            assert posts == [(wire_body, cutoff)]
            message, = json.loads(wire_body)["input"]
            text, image = message["content"]
            assert text["type"] == "input_text"
            assert image == {
                "type": "input_image",
                "image_url": "data:image/png;base64," + b64encode(_PNG).decode("ascii"),
            }
            assert receipts == [(request_id, CompletionOutcome.TERMINAL, observed, cutoff)]
            assert events.count("parse") == 1
            assert events.index("post") < events.index("result") < events.index("parse")
            assert events.index("parse") < events.index("relevance") < events.index("usage")
        else:
            assert rendered == posts == receipts == []
            assert events == (["choices", "usage"] if case == "initial-denial" else ["usage"])
        (accounted_id, disposition, accounted_usage, account_end), = usage
        assert accounted_id == request_id and type(account_end) is float and account_end <= end
        assert accounted_usage == observed

        if case == "approved":
            assert status == 200 and disposition == "answered"
            choice = choices[0]
            assert response["answer"] == "Pretok (L/min) · Postaja = ORION · Cilj = 42"
            assert response["evidence_kind"] == "reviewed_scan_layout"
            assert response["status"] == "answered" and events[-1] == "release-review"
            assert response["interpretation"] == {
                "kind": "cell", "origin": "visual_interpretation",
                "uncertainty": "reviewed layout interpretation",
                "positions": list(choice.positions),
            }
            citations = response["citations"]
            image_path = f"/v1/images/{page.work.binding.image_ref.image_id}"
            for citation, position in zip(citations, choice.positions, strict=True):
                block = retained["blocks"][position - 1]
                assert citation["origin"] == "visual_transcription"
                assert citation["image_path"] == image_path and citation["excerpt"] == block.text
                assert citation["source_span"]["anchor"] == f"page:1:line:{position}"
                assert citation["source_span"]["block_id"] == block.block_id
            follow = wire._raw_head("GET", image_path, [
                (b"Host", b"synthetic-layout-launch"), (b"Authorization", b"Bearer " + _SUPPLIED),
            ])
            assert _exchange(address, follow) == (200, _PNG)
        elif case in {"withdraw-after-usage", "reject-after-usage"}:
            assert disposition == "answered"
            assert (status, response["code"]) in {
                (500, "route-internal"), (503, "profile-unavailable"),
            }
            assert set(response) == {"code", "message", "request_id"}
            if case == "reject-after-usage":
                assert events[-1] == "release-review"
        else:
            assert disposition == "unsupported" and status == 200
            assert response == {
                "request_id": request_id, "status": "insufficient_evidence",
                "evidence_kind": "reviewed_scan", "answer": None, "citations": [],
            }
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
    _assert_settled(records)
