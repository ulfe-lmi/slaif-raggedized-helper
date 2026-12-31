"""Supervisor launch over real loopback with an image-only PDF fixture.

The retained PNG, review decisions, Gateway qualification, budget counts
and final provider reply are synthetic. Store, reader, evidence-file checks,
listener and dispatch use the existing owners.
"""

from concurrent.futures import Future
from dataclasses import replace
import json
from queue import Queue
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
from slaif_raggedized_helper.private_visual_launch import run_visual_serving
from slaif_raggedized_helper.schema import UsageMetrics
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


@pytest.mark.parametrize(
    "change_during_render", [False, True], ids=["withdrawal", "changed-gateway"],
)
def test_visual_launch_journey(owned_scan, tmp_path, monkeypatch, change_during_render):  # noqa: F811
    session = owned_scan.serving
    fixture, end = session.scan, session.end
    pages = (session.chosen, session.other)
    assert pages[0].revision == pages[1].revision
    inventory = prepare_stored_page_inventory(
        owned_scan.roots.originals, tuple((page.work.binding, _PNG) for page in pages),
        max_pages=2, max_bytes=2 * len(_PNG), end=end,
    )
    page_records = ServingPages(inventory, owned_scan.pages.custody)
    directory = tmp_path / "approved-visual"
    directory.mkdir(mode=0o700)
    roster = directory / "roster.json"
    pin = _write(roster, scan_roster_bytes(pages, generation=1, end=end))
    selected = ScanSelection(
        path=str(roster), expected_sha256=pin, generation=1,
        authorize_review=lambda page, cutoff: page in pages and monotonic() < cutoff,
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

    def observe(request, payload, render_attempt, cutoff):
        assert request.images == [pages[0].work.binding.image_ref]
        assert monotonic() < cutoff
        rendered.append(payload)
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
        assert path == RESPONSES_PATH and monotonic() < deadline
        assert owner.base_url == fixture.config.route.base_url.rstrip("/")
        posts.append(body)
        return 200, _provider_response(
            json.dumps({"quote": _LINE}), {"input_tokens": 31, "output_tokens": 4},
        )

    def account(request_id, status, metrics, cutoff):
        usage.append((request_id, status, metrics))
        return monotonic() < cutoff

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
    )

    bound, outcome, stop = Queue(maxsize=1), Future(), Event()
    bootstrap = listener.bootstrap_private_listener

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
                text_budget=text_budget, page_records=page_records, store_roots=owned_scan.roots,
                output_reserve=24, deadline_seconds=4.0,
                aggregate_read_cap=pages[0].revision.source.size, byte_ceiling=_CAP,
                body_cap_bytes=_CAP, port=0, backlog=4, accept_wait_seconds=0.1,
                operation_duration_seconds=4.0, stop_requested=stop.is_set,
                startup_end=end, restrictions=fixture.restrictions,
            ))
        except BaseException as error:
            outcome.set_exception(error)

    worker = Thread(target=serve, daemon=True)
    worker.start()
    sock = None
    try:
        sock = bound.get(timeout=5.0)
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
        assert rendered == posts == usage == []
        answer_reply = _exchange(address, request)
        if change_during_render:
            refused(answer_reply, 503, "profile-unavailable")
            assert len(rendered) == 1 and posts == []
        else:
            status, payload = answer_reply
            assert status == 200
            answer = json.loads(payload)
            request_id = answer["request_id"]
            citation = dict(owned_scan.citation, request_id=request_id)
            assert answer == {
                "request_id": request_id, "evidence_kind": "reviewed_scan",
                "status": "answered", "answer": _LINE, "citations": [citation],
            }
            assert get(citation["image_path"], protected) == (200, _PNG)
            assert len(posts) == 1 and rendered == posts
            metrics = UsageMetrics(input_tokens=31, output_tokens=4)
            assert usage == [(request_id, "answered", metrics)]
            session.select(2, (session.narrow_scope,))
            refused(get(citation["image_path"], protected), 404, "source-unavailable")

        assert get("/readyz") == (503, b"unavailable")
        assert get("/healthz") == (200, b"alive")
        refused(_exchange(address, request), 503, "profile-unavailable")
        assert len(rendered) == 1 and len(posts) == (0 if change_during_render else 1)
        if not change_during_render:
            assert len(usage) == 1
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
