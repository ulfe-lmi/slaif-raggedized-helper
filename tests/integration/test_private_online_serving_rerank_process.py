"""A checked scoped search through an independently running private reranker."""

from contextlib import ExitStack
from dataclasses import asdict
import json
import os
from pathlib import Path
import select
import signal
import socket
import struct
import subprocess
import sys
import time
from types import SimpleNamespace

from slaif_raggedized_helper.private_rerank_process import (
    RerankProcessOutcome,
    serve_private_rerank_process,
)
from slaif_raggedized_helper.private_rerank_resident import RerankResident
from slaif_raggedized_helper.private_rerank_worker import PrivateRerankWorker
from slaif_raggedized_helper.rerank_local_transport import (
    RERANK_SOCKET_NAME,
    RerankReadiness,
    RerankTransportRefusal,
)
from slaif_raggedized_helper.rerank_request_ownership import RUNNING
from slaif_raggedized_helper.rerank_wire import RerankWireExecuted

import test_private_online_serving_resident_rerank as retained
from test_private_online_search_owner import (  # noqa: F401
    QUESTION,
    search_owner_world,
    short_titled_product,
)
from test_private_online_serving_launch import declaration  # noqa: F401
from test_private_rerank_forward import RecordingClassifier, RecordingTorch, Tensor
from test_rerank_normal_composition import LIMIT, MODEL_FP
from test_rerank_pair_request import expected_fingerprint, native_fixture

checked = retained.checked
journey = retained.journey
WAIT = 0.04


def _close_worker(worker, transport, listener):
    end = time.monotonic() + 3
    while not worker.close():
        assert time.monotonic() < end, "the drained worker still owns resources"
        if transport.pending_count or transport.inflight_count:
            worker.run_turn(WAIT)
        else:
            time.sleep(WAIT)
    assert listener is None or listener.fileno() == -1
    assert not transport.socket_path.exists()
    assert transport.connections == transport.owned_threads == 0
    assert transport.pending_count == transport.inflight_count == 0
    assert transport.live_operations() == ()
    assert not worker.readiness() and worker._work is None


def _worker_main(root):
    artifacts = root / "native"
    artifacts.mkdir(mode=0o700)
    runtime, definition = native_fixture(artifacts)
    tokenizer = "sha256:" + expected_fingerprint(definition)
    framework = RecordingTorch()
    model = RecordingClassifier(framework)
    completions, requests = [], []

    def confirm():
        assert not framework.inference and not framework.autocast_disabled
        completions.append(transport.socket_path.is_socket())
        return True

    resident = RerankResident(
        model=model, framework=framework, expected_model_fingerprint=MODEL_FP,
        definition=definition, runtime=runtime, pair_limit=LIMIT, batch_ceiling=retained.BATCH,
        startup_end=time.monotonic() + 20, warm_query="hello",
        warm_passage="café " * (LIMIT - 4), confirm_device_completion=confirm,
    )
    worker = PrivateRerankWorker(
        root, os.getuid(), resident=resident, model_fingerprint=MODEL_FP,
        tokenizer_fingerprint=tokenizer,
    )
    transport = worker._transport
    score = resident.score
    published = False

    def observe_score(work):
        assert transport.state(work.operation) == RUNNING
        requests.append(asdict(work.wire))
        model.logits = Tensor(
            framework, [[-7.5], [2.25]], (retained.BATCH, 1),
            framework.float16, model.weights[0].device,
        )
        return score(work)

    def stop_requested():
        nonlocal published
        # The parent's pipe has no messages. Readability means its write end closed.
        if select.select([sys.stdin], [], [], 0)[0]:
            if published and not requests:
                assert transport.pending_count == transport.inflight_count == 0
                assert transport.live_operations() == () and worker._work is None
            return True
        if not published and worker.readiness():
            sys.stdout.buffer.write(b"R")
            sys.stdout.buffer.flush()
            published = True
        return False

    resident.score = observe_score
    try:
        outcome = serve_private_rerank_process(
            worker, wait_seconds=WAIT, stop_requested=stop_requested,
        )
    finally:
        _close_worker(worker, transport, transport._listener)
        assert resident._closed and resident._pending is None
        assert resident._model is resident._framework is resident._transport is None

    assert outcome is RerankProcessOutcome.STOPPED
    forwards = [event for event in framework.events if event[0] == "model"]
    assert len(forwards) == len(completions) == int(published) + len(requests)
    if published:
        warm, *scored = forwards
        warm_row = (1, 3, 2, *(4,) * (LIMIT - 4), 2)
        assert warm == ("model", (warm_row,) * retained.BATCH, ((1,) * LIMIT,) * retained.BATCH)
        assert all(len(event[1]) == retained.BATCH for event in scored)
        assert completions == [False] + [True] * len(requests)
    print(json.dumps({"pid": os.getpid(), "requests": requests}), flush=True)


def _finish_worker(child):
    try:
        return child.communicate(timeout=6)[0]
    except subprocess.TimeoutExpired:
        child.kill()
        child.communicate(timeout=3)
        raise


def _checked_scoped_search(
    world, declaration_data, tmp_path, monkeypatch, *, stop_before_search,
):
    root = tmp_path / "r"
    root.mkdir(mode=0o700)
    runtime, definition = native_fixture(tmp_path)
    tokenizer = "sha256:" + expected_fingerprint(definition)
    inputs = SimpleNamespace(root=root, runtime=runtime, definition=definition, tokenizer=tokenizer)
    peers, listeners, connections, responses = [], [], [], []
    readiness, requests, replies, ordering_requests = [], [], [], []
    unix_connections, connect_refusals, pairs = [], [], []
    observation = None
    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)

    with subprocess.Popen(
        [sys.executable, "-B", str(Path(__file__).resolve()), str(root)],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0,
    ) as child:
        try:
            assert select.select([child.stdout], [], [], 25)[0], "worker startup timed out"
            assert child.stdout.read(1) == b"R", "worker exited before publication"
            assert child.pid != os.getpid() and child.poll() is None
            assert (root / RERANK_SOCKET_NAME).is_socket()

            result = retained._prepare(
                tmp_path, monkeypatch, world, declaration_data, inputs,
            )
            resources = result.prepared.resources
            search_custody = result.search_store_custody
            client = result.startup_rerank.client
            bootstrap = checked.launch.process.pol.bootstrap_private_listener
            serve_turn = checked.entry_fixture.turn.serve_private_serving_turn
            connect = checked.connection.serve_online_serving_connection
            read_ready = client._readiness_fixed_end
            rerank = client.rerank
            connect_unix = client._connect
            acquire_pair = checked.stores.ExistingStorePair.acquire
            search = checked.search_fixture.pss
            leaf = search._execute_connected_serving_search_operation
            ordering = search.query.ordering
            order_results = ordering.join_reranked_results

            with ExitStack() as cleanup:
                cleanup.callback(client.close)
                cleanup.callback(checked.search_fixture._closed_peers, peers)

                def send(listener, message):
                    peer = socket.create_connection(listener.getsockname(), timeout=2)
                    peers.append(peer)
                    peer.sendall(message)

                def start_listener(*args):
                    listener = bootstrap(*args)
                    listeners.append(listener)
                    try:
                        assert listener.getsockname()[0] == "127.0.0.1"
                        send(listener, checked._status_requests()[1])
                    except BaseException:
                        listener.close()
                        raise
                    return listener

                def observe_connection(stream, **kwargs):
                    connections.append((stream, kwargs["request_id"], kwargs["end"]))
                    return connect(stream, **kwargs)

                def observe_turn(listener, **kwargs):
                    nonlocal observation
                    outcome = serve_turn(listener, **kwargs)
                    assert outcome.connection.kind == checked.connection.KIND_COMPLETE
                    responses.append(checked.search_fixture._read_wire(peers[-1]))
                    if len(responses) == 1:
                        assert responses[0] == (
                            checked.entry_fixture._head_bytes(
                                200, checked.search_fixture.hpr.CONTENT_STATUS, 5,
                            ),
                            b"ready",
                        )
                        assert readiness == [RerankReadiness("warmed", MODEL_FP, tokenizer)]
                        assert not requests
                        if stop_before_search:
                            observation = _finish_worker(child)
                            assert child.returncode == 0
                            assert child.stdin.closed and child.stdout.closed
                            assert json.loads(observation) == {"pid": child.pid, "requests": []}
                            assert not (root / RERANK_SOCKET_NAME).exists()
                        send(listener, journey._scoped_search())
                    else:
                        assert len(responses) == 2 and search_custody.pair is None
                        assert peers[-1].recv(1) == b""
                        assert time.monotonic() < connections[-1][2]
                        assert signal.getsignal(signal.SIGTERM) is not dispositions[1]
                        signal.raise_signal(signal.SIGTERM)
                    return outcome

                def observe_ready(end):
                    assert end is result.prepared.inventory.end
                    readiness.append(read_ready(end))
                    return readiness[-1]

                def observe_dispatch(request, end):
                    assert end is connections[-1][2] and end is not result.prepared.inventory.end
                    assert resources.slots._active == 1 and resources.slots._answer_active == 0
                    assert search_custody.pair is pairs[-1] and search_custody._reservation.locked()
                    requests.append(request)
                    reply = rerank(request, end)
                    replies.append(reply)
                    return reply

                def observe_unix_connection(stream, end):
                    unix_connections.append(stream)
                    assert stream.family == socket.AF_UNIX
                    try:
                        connect_unix(stream, end)
                    except RerankTransportRefusal as exc:
                        connect_refusals.append((stream, str(exc)))
                        raise
                    peer = struct.Struct("3i")
                    peer_pid, peer_uid, _ = peer.unpack(
                        stream.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, peer.size),
                    )
                    assert (peer_pid, peer_uid) == (child.pid, os.getuid())

                def observe_leaf(handoff, request_id, **kwargs):
                    route = handoff.route_admission
                    assert route.request_id == request_id == connections[-1][1]
                    assert route.end is handoff.end is kwargs["end"] is connections[-1][2]
                    assert route.request.corpus_ids == ("ctx",)
                    assert route.request.product_version == "1"
                    policy = route.operation.admission
                    assert policy.principal_id == "so-search" and policy._end is route.end
                    assert (policy.grants.corpora, policy.grants.versions) == (("ctx",), ("1",))
                    return leaf(handoff, request_id, **kwargs)

                def observe_pair(pair, originals, derived):
                    pairs.append(pair)
                    return acquire_pair(pair, originals, derived)

                def observe_ordering(prefix, association, request, response, policy):
                    ordering_requests.append(request)
                    return order_results(prefix, association, request, response, policy)

                monkeypatch.setattr(checked.launch.process.pol, "bootstrap_private_listener",
                                    start_listener)
                monkeypatch.setattr(checked.entry_fixture.turn, "serve_private_serving_turn",
                                    observe_turn)
                monkeypatch.setattr(checked.connection, "serve_online_serving_connection",
                                    observe_connection)
                monkeypatch.setattr(search, "_execute_connected_serving_search_operation",
                                    observe_leaf)
                monkeypatch.setattr(client, "_readiness_fixed_end", observe_ready)
                monkeypatch.setattr(client, "rerank", observe_dispatch)
                monkeypatch.setattr(client, "_connect", observe_unix_connection)
                monkeypatch.setattr(checked.stores.ExistingStorePair, "acquire", observe_pair)
                monkeypatch.setattr(ordering, "join_reranked_results", observe_ordering)
                outcome = retained.supply.run_serving_operator_supply(result)
                assert (outcome.kind, outcome.reason) == (checked.launch.process.KIND_STOPPED, None)
                assert len(responses) == 2
                assert child.poll() == (0 if stop_before_search else None)
        finally:
            # The ready-worker case keeps the child through both completed deliveries.
            if not child.stdout.closed:
                observation = _finish_worker(child)
        assert child.returncode == 0
    assert not (root / RERANK_SOCKET_NAME).exists()
    assert child.stdin.closed and child.stdout.closed

    listener, = listeners
    assert listener.fileno() == -1 and len(peers) == 2
    assert all(peer.fileno() == -1 for peer in peers)
    (ready_stream, ready_id, ready_end), (search_stream, request_id, search_end) = connections
    assert ready_id != request_id and ready_end is not search_end
    assert ready_stream.fileno() == search_stream.fileno() == -1
    assert len(unix_connections) == 2 and all(conn.fileno() == -1 for conn in unix_connections)
    assert tuple(signal.getsignal(number) for number in checked._SIGNALS) == dispositions

    startup_pair, search_pair = pairs
    assert startup_pair is resources.startup_resources.resources.pair
    assert search_pair.end is search_end
    for pair in pairs:
        checked._assert_pair_closed(pair)
    assert resources.startup_resources.resources.resident.encoder._state == "closed"
    assert resources.slots._active == resources.slots._answer_active == 0
    assert not resources.slots._live and not resources.slots._principals
    for holder in (result.search_store_custody, result.answer_store_custody,
                   result.span_store_custody):
        assert holder.pair is None and not holder._reservation.locked()

    request, = requests
    assert request.request_id == request_id
    assert (request.model_fingerprint, request.tokenizer_fingerprint) == (MODEL_FP, tokenizer)
    rows = {
        json.loads(row.scope_bytes)["document_id"]: row for row in world["source"].rows
    }
    assert [(pair.query, pair.passage) for pair in request.pairs] == [
        (QUESTION, rows[name].rendered_bytes.decode("utf-8")) for name in ("c", "a")
    ]
    if stop_before_search:
        assert connect_refusals == [(unix_connections[1], "connect refused")]
        assert not replies and not ordering_requests
    else:
        assert not connect_refusals
        assert ordering_requests == [request]
        assert json.loads(observation) == {
            "pid": child.pid, "requests": [json.loads(json.dumps(asdict(request)))],
        }
    return request, replies, responses[1]


def test_checked_scoped_search_through_rerank_process(
    search_owner_world, declaration, tmp_path, monkeypatch,  # noqa: F811
):
    request, replies, (head, body) = _checked_scoped_search(
        search_owner_world, declaration, tmp_path, monkeypatch, stop_before_search=False,
    )
    request_id = request.request_id
    reply, = replies
    assert type(reply) is RerankWireExecuted
    assert (reply.request_id, reply.model_fingerprint) == (request_id, MODEL_FP)
    assert reply.scores == dict(zip(request.pair_ids, (-7.5, 2.25), strict=True))

    head_bytes = checked.entry_fixture._head_bytes
    response = checked.search_fixture.hpr
    assert head == head_bytes(200, response.CONTENT_JSON, len(body))
    document = json.loads(body)
    assert (document["status"], document["request_id"], document["snapshot_id"]) == (
        "success", request_id, search_owner_world["final1"],
    )
    assert document["retrieval_mode"] == checked.search_result.MODE_RERANKED
    assert document["degraded"] is False
    assert [(hit["document_id"], hit["rerank_score"]) for hit in document["hits"]] == [
        ("a", 2.25), ("c", -7.5),
    ]


def test_checked_scoped_search_refuses_after_rerank_process_stops(
    search_owner_world, declaration, tmp_path, monkeypatch,  # noqa: F811
):
    request, _, wire = _checked_scoped_search(
        search_owner_world, declaration, tmp_path, monkeypatch, stop_before_search=True,
    )
    # The retained startup observation admits search. The real client observes
    # worker loss at connect, which the route maps to profile unavailable.
    expected_body = json.dumps(
        {
            "code": "profile-unavailable",
            "message": "serving profile unavailable",
            "request_id": request.request_id,
        },
        ensure_ascii=False, separators=(",", ":"),
    ).encode("utf-8")
    assert wire == (
        checked.entry_fixture._head_bytes(
            503, checked.search_fixture.hpr.CONTENT_JSON, len(expected_body),
        ),
        expected_body,
    )


if __name__ == "__main__":
    _worker_main(Path(sys.argv[1]))
