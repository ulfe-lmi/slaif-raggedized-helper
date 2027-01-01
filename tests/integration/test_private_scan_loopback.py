"""One supervised scan answer and original-page follow over ephemeral loopback.

The listener, accepted turns, policy, stores and connection are real. Only
the final Gateway POST returns a synthetic response. The test owns its listener
lifetime and keeps borrowed resources live until the process has stopped.
"""

from concurrent.futures import Future
from contextlib import closing
import json
from queue import Queue
import re
import socket
from threading import Event, Thread
from time import monotonic

from slaif_raggedized_helper import private_online_listener as listener
from slaif_raggedized_helper import private_online_serving_process as process
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_revision_binding import (
    _prepare_revision_binding_fixed_end,
)
from slaif_raggedized_helper.schema import GeneratorPurpose, UsageMetrics
from slaif_raggedized_helper.source_admission import OriginalStore
import test_private_online_serving_connection as wire
from test_private_online_serving_input import _answer_head
from test_private_page_observation_journey import _provider_response
import test_private_scan_answer_journey as journey
from test_private_scan_follow_journey import _OTHER_SUPPLIED
from test_private_scan_policy_journey import _SUPPLIED
import test_private_scan_serving_journey as serving_fixtures

scan = serving_fixtures.scan
serving = serving_fixtures.serving
_HOST = "127.0.0.1"
_IO_SECONDS = 5.0


def _borrowed_records(scan, end):
    return (
        {
            page.work.binding.image_ref.image_id: scan.inventory.lookup(
                page.work.binding.image_ref.image_id,
            )
            for page in scan.pages
        },
        {
            revision_id: _prepare_revision_binding_fixed_end(
                scan.root, revision_id, read_cap=4096, end=end,
            )
            for revision_id in {page.revision.revision_id for page in scan.pages}
        },
    )


def test_scan_loopback_fixture_preconditions(serving):  # noqa: F811 - shared fixture
    handoff = serving.handoff(corpus_ids=["scans"], product_version="1")
    assert handoff.route_admission.request.question == journey._QUESTION
    serving_fixtures._assert_free(serving.pool, handoff.route_admission)
    records, revisions = _borrowed_records(serving.scan, serving.end)
    chosen = serving.chosen
    assert records[chosen.work.binding.image_ref.image_id].png == journey._PNG
    assert revisions[chosen.revision.revision_id].scope == serving.scope


def _exchange(address, request):
    cutoff = monotonic() + _IO_SECONDS
    received = bytearray()
    with socket.create_connection(address, timeout=_IO_SECONDS) as client:
        client.sendall(request)
        while True:
            remaining = cutoff - monotonic()
            assert remaining > 0
            client.settimeout(remaining)
            part = client.recv(4096)
            if not part:
                break
            received.extend(part)
            assert len(received) <= 8192
    head, body = bytes(received).split(b"\r\n\r\n", 1)
    assert b"Connection: close" in head
    assert f"Content-Length: {len(body)}".encode("ascii") in head
    assert all(value not in received for value in (_SUPPLIED, _OTHER_SUPPLIED))
    return int(head.split(b" ", 2)[1]), body


def test_reviewed_scan_answer_and_image_follow_over_loopback(serving, monkeypatch):  # noqa: F811
    from slaif_raggedized_helper.private_scan_profile import ScanProfile

    scan = serving.scan
    chosen = serving.chosen
    binding = chosen.work.binding
    records, revisions = _borrowed_records(scan, serving.end)
    monkeypatch.setattr(wire, "EPOCH", 1)
    monkeypatch.setattr(wire, "ROUTE_ID", scan.backend)
    transport = GatewayTransport(scan.config.route.base_url, timeout_seconds=5.0)
    posts, rendered, usage_events = [], [], []

    def authorize(pages, question, cutoff):
        assert pages == (chosen, serving.other) and question == journey._QUESTION
        assert monotonic() < cutoff <= serving.end
        for page in pages:
            revision, data = originals.read_verified(page.revision.revision_id, max_bytes=4096)
            assert revision == page.revision and data == scan.original
        return True

    def approve_image_or_citation(page, question, cutoff):
        assert page == chosen and question == journey._QUESTION
        assert monotonic() < cutoff <= serving.end
        return True

    def record_usage(request_id, status, usage, cutoff):
        assert monotonic() < cutoff <= serving.end
        usage_events.append((request_id, status, usage))
        return True

    def observe(request, payload, render_attempt, cutoff):
        assert request.purpose is GeneratorPurpose.ANSWER
        assert request.model == scan.model and request.images == [binding.image_ref]
        assert monotonic() < cutoff <= serving.end
        rendered.append((request.request_id, payload))
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=scan.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        assert owner is transport and path == RESPONSES_PATH
        assert monotonic() < deadline <= serving.end
        posts.append(body)
        return 200, _provider_response(
            json.dumps({"quote": journey._LINE}), {"input_tokens": 31, "output_tokens": 0},
        )

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    budget = GatewayRenderedBudgetRoute(
        256, "synthetic-count-policy", "synthetic-template",
        GatewayRenderedBudgetObserverWithEnd(observe),
    )
    scan_profile = ScanProfile(
        root=scan.root, pages=scan.pages, inventory=scan.inventory, authorize=authorize,
        allow_image=approve_image_or_citation, approve_citation=approve_image_or_citation,
        model=scan.model, projector_fingerprint=scan.projector, config=scan.config,
        transport=transport, budget=budget, record_usage=record_usage,
    )

    bound = Queue(maxsize=1)
    finished = Future()
    stop = Event()
    real_bootstrap = listener.bootstrap_private_listener

    def capture_listener(host, port, backlog):
        sock = real_bootstrap(host, port, backlog)
        bound.put_nowait(sock)
        return sock

    monkeypatch.setattr(listener, "bootstrap_private_listener", capture_listener)
    body = json.dumps({
        "question": journey._QUESTION, "corpus_ids": ["scans"], "product_version": "1",
    }).encode("utf-8")
    request = _answer_head(body, auth=b"Bearer " + _SUPPLIED) + body

    with closing(OriginalStore._open_existing(scan.root, end=serving.end)) as originals:
        options = wire._deps(dict(
            originals=originals, page_records=records, revision_bindings=revisions,
            reader=serving.reader, restrictions=scan.restrictions, slots=serving.pool,
            scan_profile=scan_profile, expected_snapshot_id=wire.SNAPSHOT_ID,
            body_cap_bytes=4096, byte_ceiling=4096, selection=wire._selection(),
            gateway=wire._ready_gateway(), profile=wire._ready_profile(),
            snapshot=wire._snapshot_observation(),
        ))

        def run():
            try:
                result = process.serve_private_serving_process(
                    _HOST, 0, 4, accept_wait_seconds=0.1, operation_duration_seconds=4.0,
                    stop_requested=stop.is_set, **options,
                )
            except BaseException as error:
                finished.set_exception(error)
            else:
                finished.set_result(result)

        worker = Thread(target=run, daemon=True)
        worker.start()
        listening_socket = None
        try:
            listening_socket = bound.get(timeout=_IO_SECONDS)
            address = listening_socket.getsockname()
            assert address[0] == _HOST and address[1] > 0
            status, response = _exchange(address, request)
            assert status == 200
            answer = json.loads(response)
            citation, = answer["citations"]
            request_id = answer["request_id"]
            assert answer == {
                "request_id": request_id, "evidence_kind": "reviewed_scan",
                "status": "answered", "answer": journey._LINE, "citations": [citation],
            }
            assert citation["request_id"] == request_id
            assert citation["document_revision"] == chosen.revision.revision_id
            assert citation["page_number"] == 1 and citation["excerpt"] == journey._LINE
            assert citation["source_span"]["anchor"] == "page:1:line:1"
            image_path = citation["image_path"]
            assert image_path == f"/v1/images/{binding.image_ref.image_id}"

            def follow(supplied):
                image = wire._raw_head("GET", image_path, (
                    (b"Host", b"synthetic-014"), (b"Authorization", b"Bearer " + supplied),
                ))
                return _exchange(address, image)

            assert follow(_SUPPLIED) == (200, journey._PNG)
            second_status, second_body = follow(_OTHER_SUPPLIED)
            serving.select(2, (serving.narrow_scope,))
            withdrawn_status, withdrawn_body = follow(_SUPPLIED)

            ids = {request_id}
            for denied_status, denied_body in (
                (second_status, second_body), (withdrawn_status, withdrawn_body),
            ):
                assert denied_status == 404
                denial = json.loads(denied_body)
                assert denial == {
                    "request_id": denial["request_id"], "code": "source-unavailable",
                    "message": "resource unavailable",
                }
                ids.add(denial["request_id"])
            assert len(ids) == 3 and all(re.fullmatch(r"[0-9a-f]{32}", item) for item in ids)
        finally:
            stop.set()
            worker.join(timeout=_IO_SECONDS)
            if worker.is_alive() and listening_socket is not None:
                listening_socket.close()
                worker.join(timeout=_IO_SECONDS)
            assert not worker.is_alive()

        assert finished.result(timeout=0) == process.PrivateServingProcessOutcome(
            process.KIND_STOPPED, None,
        )
        assert listening_socket.fileno() == -1 and serving.pool._active == 0
        revision, data = originals.read_verified(chosen.revision.revision_id, max_bytes=4096)
        assert revision == chosen.revision and data == scan.original

    posted, = posts
    assert rendered == [(request_id, posted)]
    expected_usage = UsageMetrics(input_tokens=31, output_tokens=0)
    assert usage_events == [(request_id, "answered", expected_usage)]
    assert all(value not in posted for value in (_SUPPLIED, _OTHER_SUPPLIED))
