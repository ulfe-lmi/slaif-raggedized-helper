"""One checked loopback search through the actual resident reranker."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from dataclasses import replace
import json
import os
import signal
import socket
from threading import current_thread
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import rerank_pair_admission as admission
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.private_rerank_resident import RerankResident
from slaif_raggedized_helper.private_rerank_worker import PrivateRerankWorker
from slaif_raggedized_helper.query_embedding import ResidentQueryEncoder
from slaif_raggedized_helper.rerank_local_transport import RerankReadiness
from slaif_raggedized_helper.rerank_request_ownership import RUNNING, SUCCESS
from slaif_raggedized_helper.rerank_wire import RerankWireExecuted
from slaif_raggedized_helper.tokenizer_session import Session

import test_private_online_serving_launch as checked
import test_private_online_serving_supply_journey as journey
from test_private_online_search_owner import (  # noqa: F401
    QUESTION,
    search_owner_world,
    short_titled_product,
)
from test_private_online_serving_launch import declaration  # noqa: F401
from test_private_rerank_forward import RecordingClassifier, RecordingTorch, Tensor
from test_private_rerank_operation import _watch
from test_rerank_normal_composition import LIMIT, MODEL_FP
from test_rerank_pair_request import expected_fingerprint, native_fixture

launch = checked.launch
entry = launch.entry
serving = checked.search_fixture.serving
supply = journey.supply
BATCH = 2


@pytest.fixture
def resident_worker(tmp_path):
    runtime, definition = native_fixture(tmp_path)
    tokenizer = "sha256:" + expected_fingerprint(definition)
    root = tmp_path / "r"
    root.mkdir(mode=0o700)
    framework = RecordingTorch()
    model = RecordingClassifier(framework)
    completions = []

    def confirm():
        assert not framework.inference and not framework.autocast_disabled
        completions.append(worker._transport.socket_path.exists())
        return True

    resident = RerankResident(
        model=model, framework=framework, expected_model_fingerprint=MODEL_FP,
        definition=definition, runtime=runtime, pair_limit=LIMIT, batch_ceiling=BATCH,
        startup_end=time.monotonic() + 20, warm_query="hello",
        warm_passage="café " * (LIMIT - 4), confirm_device_completion=confirm,
    )
    worker = PrivateRerankWorker(
        root, os.getuid(), resident=resident, model_fingerprint=MODEL_FP,
        tokenizer_fingerprint=tokenizer,
    )
    transport = worker._transport
    consumers = []

    def turn(wait):
        consumers.append(current_thread())
        return worker.run_turn(wait)

    try:
        with ThreadPoolExecutor(max_workers=1) as pool:
            try:
                yield SimpleNamespace(
                    worker=worker, transport=transport, resident=resident,
                    framework=framework, model=model, completions=completions,
                    definition=definition, runtime=runtime, tokenizer=tokenizer,
                    root=root, submit=lambda wait: pool.submit(turn, wait),
                )
            finally:
                worker.begin_drain()
                if transport.pending_count or transport.inflight_count:
                    pool.submit(turn, 1).result(timeout=3)
    finally:
        assert worker.close()
        assert resident._closed and not worker.readiness()
        assert not transport.socket_path.exists()
        assert transport.connections == transport.owned_threads == 0
        assert len(set(consumers)) <= 1
        assert all(not thread.is_alive() for thread in consumers)


def _prepare(tmp_path, monkeypatch, fx, declaration_data, lane):
    _, _, reader, _ = serving._policy(tmp_path, monkeypatch, fx, "resident-journey")
    encoder_dir = tmp_path / "encoder"
    encoder_dir.mkdir(mode=0o700)
    encoder = checked.encoder_fixture._serving_world(
        encoder_dir, monkeypatch, tokenizer_path=fx["d"]["defs"][1].artifact,
        native_runtime=fx["d"]["runtime"],
    )
    profiles, manifest, observation, scope, gates = checked._profile_inputs(lane.tokenizer)
    observation = replace(observation, epoch=1)
    app = checked.entry_fixture._startup_fixture_payload()
    app["profiles"] = [profile.model_dump(mode="json") for profile in profiles.profiles]
    app["generator"]["route"]["base_url"] = "http://gateway.invalid/v1"
    app["serving_store_roots"] = dict(
        originals=str(fx["d"]["store_root"]), derived=str(fx["d"]["derived_root"]),
        snapshots=str(fx["root"]),
    )
    app["serving_process"].update(accept_wait_seconds=2.0, operation_duration_seconds=28.0)
    declaration_data.update(
        policy_root=reader._root, encoder_declaration=str(encoder["enc_path"]),
        expected_snapshot_id=fx["final1"], expected_generation=1,
        query_profile=serving._selected_profiles().query.name, rerank_profile=scope.profile,
        supported_retrieval_modes=[checked.search_result.MODE_RERANKED],
    )
    paths = checked.operator_fixture._write_files(tmp_path / "approved", declaration_data, app)
    batch = checked.batch_fixture
    refs = tuple(batch._reference(fx["d"], tmp_path, name)[0] for name in ("c", "a"))
    raw_batch = batch._wire(batch._document(refs))
    _, snapshot, _, _, _ = serving._ready_connected_facts(fx["final1"], observation.epoch)
    selected, route = entry.pss.configured_online_selection(
        cfg.RaggedizedConfig.model_validate(app), snapshot,
        declaration_data["rerank_profile"], declaration_data["query_profile"],
        code_scope=declaration_data["code_scope"], model_scope=declaration_data["model_scope"],
        runtime_scope=declaration_data["runtime_scope"],
    )
    expected = supply.RerankAttachmentInputs(
        str(lane.root), 45.0, manifest, observation, scope, gates,
        lane.definition, lane.runtime, LIMIT,
    )
    current = checked.entry_fixture._synthetic_current(selected, route)
    files = journey._approved_files(tmp_path, current, expected)
    end = time.monotonic() + 28.0
    monkeypatch.setattr(GatewayGenerator, "_transport_instance", checked._unexpected)
    result = supply.prepare_serving_operator_supply(
        *paths, batch._leaf(tmp_path, raw_batch), batch._expected(raw_batch),
        startup_end=end, **checked._AUTHORITY, **files,
        gateway_count=checked.gateway_budget.GatewayTextCountDeclaration(
            route.route_identity, selected.runtime_scope, "synthetic-tokenizer",
            "synthetic-template", 512, 16_384, checked._unexpected,
        ),
        rerank=replace(expected, worker=None, gate_evidence={}),
        count=2, budget=10_000, count_sequence=checked._unexpected, output_reserve=16,
        deadline_seconds=20.0,
    )
    assert type(result) is supply.PreparedServingOperatorSupply
    assert result.startup_rerank.serving_scope is scope
    assert result.startup_rerank.worker.epoch == observation.epoch
    assert "sha256:" + manifest.lock.artifact_sha256 == MODEL_FP
    assert scope.tokenizer_definition_fingerprint == lane.tokenizer
    return result


def test_checked_search_releases_scores_from_the_resident_worker(
    resident_worker, search_owner_world, declaration, tmp_path, monkeypatch,  # noqa: F811
):
    lane = resident_worker
    fx = search_owner_world
    result = _prepare(tmp_path, monkeypatch, fx, declaration, lane)
    client = result.startup_rerank.client
    transport = lane.transport
    peers, listeners, connections, responses = [], [], [], []
    work_seen, replies, turns, ready, exchanges = [], [], [], [], []
    encodes, pair_checks, encodings, releases = [], [], [], []
    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)
    bootstrap = launch.process.pol.bootstrap_private_listener
    serve_turn = checked.entry_fixture.turn.serve_private_serving_turn
    connect = checked.connection.serve_online_serving_connection
    search = checked.search_fixture.pss
    leaf = search._execute_connected_serving_search_operation
    read_ready = client._readiness_fixed_end
    rerank = client.rerank
    socket_exchange = client._socket_exchange
    score = lane.resident.score
    encode_query = ResidentQueryEncoder._encode_expected_identity_admitted
    admit_pairs = admission.admit_pairs
    encode_pair = Session._encode_reranker_pair

    def send(listener, message):
        peer = socket.create_connection(listener.getsockname(), timeout=2)
        peers.append(peer)
        peer.sendall(message)

    def start_listener(*args):
        listener = bootstrap(*args)
        listeners.append(listener)
        try:
            host, port = listener.getsockname()
            assert host == "127.0.0.1" and port > 0
            send(listener, checked._status_requests()[1])
        except BaseException:
            listener.close()
            raise
        return listener

    def observe_connection(stream, **kwargs):
        connections.append((stream, kwargs["request_id"], kwargs["end"]))
        return connect(stream, **kwargs)

    def observe_turn(listener, **kwargs):
        outcome = serve_turn(listener, **kwargs)
        assert outcome.connection.kind == checked.connection.KIND_COMPLETE
        responses.append(checked.search_fixture._read_wire(peers[-1]))
        if len(responses) == 1:
            assert responses[0] == (checked.entry_fixture._head_bytes(
                200, checked.search_fixture.hpr.CONTENT_STATUS, 5), b"ready")
            assert ready == [RerankReadiness("warmed", MODEL_FP, lane.tokenizer)]
            assert lane.completions == [False]
            assert not (encodes or work_seen or replies)
            send(listener, journey._scoped_search())
        else:
            assert len(responses) == 2
            releases.append(time.monotonic())
            assert result.search_store_custody.pair is None
            assert signal.getsignal(signal.SIGTERM) is not dispositions[1]
            signal.raise_signal(signal.SIGTERM)
        return outcome

    def observe_leaf(handoff, request_id, **kwargs):
        route = handoff.route_admission
        assert route.request_id == request_id == connections[-1][1]
        assert route.end is handoff.end is kwargs["end"] is connections[-1][2]
        assert (route.request.corpus_ids, route.request.product_version) == (("ctx",), "1")
        policy = route.operation.admission
        assert policy.principal_id == "so-search" and policy._end is route.end
        assert (policy.grants.corpora, policy.grants.versions) == (("ctx",), ("1",))
        return leaf(handoff, request_id, **kwargs)

    def observe_ready(end):
        assert end is result.prepared.inventory.end
        ready.append(read_ready(end))
        return ready[-1]

    def observe_dispatch(request, end):
        assert end is connections[-1][2] and end is not result.prepared.inventory.end
        dispatched_at = time.monotonic()
        turns.append(lane.submit(8))
        reply = rerank(request, end)
        replies.append((request, reply, dispatched_at, time.monotonic()))
        return reply

    def observe_exchange(method, path, body, limit, end, *, listener_lifetime=None):
        exchanges.append((method, path, end, listener_lifetime))
        return socket_exchange(method, path, body, limit, end, listener_lifetime=listener_lifetime)

    def observe_score(work):
        assert transport.state(work.operation) == RUNNING
        work_seen.append(work)
        return score(work)

    def observe_query(encoder, text, expected, admission):
        encodes.append(text)
        return encode_query(encoder, text, expected, admission)

    def observe_pairs(definition, runtime, limit, pairs, *, operation_end):
        assert definition is lane.definition and runtime is lane.runtime and limit == LIMIT
        tokens = admit_pairs(definition, runtime, limit, pairs, operation_end=operation_end)
        pair_checks.append((operation_end, time.monotonic(), tokens))
        return tokens

    def observe_tokens(session, text, pair, *, limit):
        encoded = encode_pair(session, text, pair, limit=limit)
        encodings.append((text, pair, encoded))
        return encoded

    monkeypatch.setattr(launch.process.pol, "bootstrap_private_listener", start_listener)
    monkeypatch.setattr(checked.connection, "serve_online_serving_connection", observe_connection)
    monkeypatch.setattr(checked.entry_fixture.turn, "serve_private_serving_turn", observe_turn)
    monkeypatch.setattr(search, "_execute_connected_serving_search_operation", observe_leaf)
    monkeypatch.setattr(client, "_readiness_fixed_end", observe_ready)
    monkeypatch.setattr(client, "rerank", observe_dispatch)
    monkeypatch.setattr(client, "_socket_exchange", observe_exchange)
    monkeypatch.setattr(lane.resident, "score", observe_score)
    def unexpected_plain_encode(_encoder, _text):
        pytest.fail("admitted query reached the plain encoder")

    monkeypatch.setattr(ResidentQueryEncoder, "encode_query", unexpected_plain_encode)
    monkeypatch.setattr(ResidentQueryEncoder, "_encode_expected_identity_admitted", observe_query)
    monkeypatch.setattr(admission, "admit_pairs", observe_pairs)
    monkeypatch.setattr(Session, "_encode_reranker_pair", observe_tokens)
    starts = _watch(monkeypatch, lane.worker._handoff, "start")
    submissions = _watch(monkeypatch, transport, "submit_result")

    with ExitStack() as cleanup:
        cleanup.callback(client.close)
        cleanup.callback(checked.search_fixture._closed_peers, peers)
        assert lane.worker.start()
        warm_row = (1, 3, 2, *(4,) * (LIMIT - 4), 2)
        assert [event for event in lane.framework.events if event[0] == "model"] == [
            ("model", (warm_row,) * BATCH, ((1,) * LIMIT,) * BATCH),
        ]
        lane.model.logits = Tensor(
            lane.framework, [[-7.5], [2.25]], (BATCH, 1),
            lane.framework.float16, lane.model.weights[0].device,
        )
        outcome = journey._run(result)
        assert (outcome.kind, outcome.reason) == (launch.process.KIND_STOPPED, None)
        first_turn, = turns
        assert first_turn.result(timeout=3) == SUCCESS
        assert lane.submit(0.05).result(timeout=3) is None
        assert transport.pending_count == transport.inflight_count == 0

    listener, = listeners
    assert listener.fileno() == -1 and all(peer.fileno() == -1 for peer in peers)
    (_, ready_id, ready_end), (_, request_id, end) = connections
    assert ready_id != request_id and ready_end != end
    assert all(stream.fileno() == -1 for stream, _, _ in connections)
    assert tuple(signal.getsignal(number) for number in checked._SIGNALS) == dispositions
    assert encodes == [QUESTION] and lane.completions == [False, True]
    resources = result.prepared.resources
    assert resources.startup_resources.resources.resident.encoder._state == "closed"
    assert resources.slots._active == resources.slots._answer_active == 0
    assert result.search_store_custody.pair is None

    exchange_ready, exchange_search = exchanges
    assert exchange_ready[:2] == ("GET", "/internal/v1/checked-readiness")
    assert exchange_search[:2] == ("POST", "/internal/v1/checked-rerank")
    assert exchange_search[2] is end
    assert exchange_ready[3] is None
    assert exchange_search[3] == transport._listener_lifetime
    (request, reply, dispatched_at, returned_at), = replies
    released_at, = releases
    work, = work_seen
    (started_work,), = starts
    assert work is started_work
    assert work.wire == request and work.request_id == request_id == request.request_id
    assert (request.model_fingerprint, request.tokenizer_fingerprint) == (MODEL_FP, lane.tokenizer)
    (preflight_end, counted_at, preflight), (worker_end, _, worker_pairs) = pair_checks
    assert preflight_end is end
    assert 0 < end - dispatched_at <= request.deadline_seconds <= end - counted_at
    assert worker_end is work.request.deadline
    assert dispatched_at <= returned_at <= released_at < end
    assert returned_at < worker_end

    rows = {json.loads(row.scope_bytes)["document_id"]: row for row in fx["source"].rows}
    expected_pairs = [(QUESTION, rows[name].rendered_bytes.decode("utf-8")) for name in ("c", "a")]
    assert [(pair.query, pair.passage) for pair in work.wire.pairs] == expected_pairs
    pair_ids = tuple(pair.pair_id for pair in work.wire.pairs)
    assert tuple(pair.pair_id for pair in preflight) == pair_ids
    assert preflight == worker_pairs
    _, *scored_encodings = encodings
    assert [(query, passage) for query, passage, _ in scored_encodings] == expected_pairs
    native_rows = tuple(encoded.ids for _, _, encoded in scored_encodings)
    assert tuple(len(row) for row in native_rows) == tuple(pair.count.count for pair in preflight)
    width = max(map(len, native_rows))
    assert [event for event in lane.framework.events if event[0] == "model"][1:] == [
        ("model", tuple(row + (1,) * (width - len(row)) for row in native_rows),
         tuple((1,) * len(row) + (0,) * (width - len(row)) for row in native_rows)),
    ]

    assert type(reply) is RerankWireExecuted
    assert (reply.request_id, reply.model_fingerprint) == (request_id, MODEL_FP)
    assert reply.scores == dict(zip(pair_ids, (-7.5, 2.25), strict=True))
    assert submissions == [(work.operation, reply.scores, reply.queue_seconds,
                            reply.compute_seconds)]
    head, body = responses[1]
    assert head == checked.entry_fixture._head_bytes(
        200, checked.search_fixture.hpr.CONTENT_JSON, len(body),
    )
    document = json.loads(body)
    assert (document["status"], document["request_id"], document["snapshot_id"]) == (
        "success", request_id, fx["final1"],
    )
    assert document["retrieval_mode"] == checked.search_result.MODE_RERANKED
    assert document["degraded"] is False
    assert [(hit["document_id"], hit["rerank_score"]) for hit in document["hits"]] == [
        ("a", 2.25), ("c", -7.5),
    ]
