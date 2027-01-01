"""Checked loopback evidence for overlapping peers on the serial serving path."""

from contextlib import contextmanager
from hashlib import sha256
from http.client import responses as http_phrases
import json
import logging
import re
import signal
import socket
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_evidence_generation as evidence
from slaif_raggedized_helper import private_evidence_release as release
from slaif_raggedized_helper import private_online_operation_admission as operation
from slaif_raggedized_helper import private_online_route_admission as route_admission
from slaif_raggedized_helper import private_online_serving_slots as slots
from slaif_raggedized_helper import private_online_serving_turn as turn
from slaif_raggedized_helper import private_policy_payload as policy_payload
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.query_embedding import ResidentQueryEncoder
from slaif_raggedized_helper.rerank_local_transport import RerankLocalClient
from slaif_raggedized_helper.rerank_wire import RerankWireExecuted
from slaif_raggedized_helper.schema import CompletionOutcome

import test_private_online_serving_completion as completion
from test_private_online_serving_completion import (  # noqa: F401
    answer_plan,
    completion_plan,
    declaration,
    retained_proof_world,
    short_titled_product,
    support_world,
)
from test_private_online_serving_plan_principals import _observe
import test_private_online_serving_turn as turn_fixture
from test_rerank_normal_composition import OWNER


@pytest.mark.parametrize(("case", "stop_while_waiting"), [
    pytest.param("cutoff", False, id="continue"),
    pytest.param("cutoff", True, id="stop"),
])
def test_checked_answer_overlap(
    completion_plan, monkeypatch, caplog, stop_while_waiting,  # noqa: F811
):
    """Two owned IPv4 loopback peers witness one serial checked serving process.

    The second client connects and writes health at the first answer's
    post-dispatch guard, synchronously while the first slot is held. Only
    the first response's delivery clock observes a synthetic expiry at its
    original end. The stop case observes the real cooperative latch at the
    next loop check. The test makes no kernel backlog response or timing
    guarantee and covers neither parallel answer execution nor general
    concurrency, cancellation latency, or live backend behavior.
    """
    fixture, supply = completion_plan
    checked = completion.checked
    connection = turn.conn
    launch = completion.checked_plan.launch
    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)
    caplog.set_level(logging.WARNING, logger=turn.__name__)

    real_stop_scope = launch.stop.serving_stop_scope
    real_turn = turn.serve_private_serving_turn
    real_deliver = connection.phrd.deliver_staged_http_response
    state = checked._observe_checked_answer_launch(fixture, monkeypatch)
    deliver_answer = connection.phrd.deliver_staged_http_response
    real_accept = socket.socket.accept
    real_close = socket.socket.close
    real_monotonic = turn.time.monotonic
    real_uuid4 = turn.uuid.uuid4
    real_read = connection.psin.read_online_serving_input
    real_generate = GatewayGenerator.generate_guarded
    real_build_guard = release.build_release_guard
    real_post = GatewayTransport.post_json
    real_guard = evidence._guard_call
    real_release_slot = slots.ServingOperationSlot.release
    supply_release = completion.checked_plan.supply_release
    real_release_owner = supply_release._release_owner

    accepted, addresses, issued_ids, inputs = [], [], [], []
    outcomes, deliveries, dispatches, released_owners = [], [], [], []
    dispatch_checks, posts = [], []
    waiting, held_slots, released_slots, closed = [], [], [], []
    starts, durations = [], []
    events = []

    @contextmanager
    def observe_stop_scope():
        with real_stop_scope() as requested:
            def observe_stop():
                stopped = requested()
                events.append("stop" if stopped else "continue")
                return stopped

            yield observe_stop

    def observe_accept(listener):
        peer, address = real_accept(listener)
        if state.listeners and listener is state.listeners[0]:
            accepted.append(peer)
            addresses.append(address)
            events.append("accept")
        return peer, address

    def observe_operation_start():
        now = real_monotonic()
        starts.append(now)
        events.append("operation start")
        return now

    def observe_id():
        identifier = real_uuid4()
        issued_ids.append(identifier.hex)
        events.append("id")
        return identifier

    def observe_input(peer, *, request_id, end, **kwargs):
        inputs.append((peer, request_id, end))
        events.append("input")
        return real_read(peer, request_id=request_id, end=end, **kwargs)

    def observe_dispatch(generator, request, *, operation_end, dispatch_check):
        assert callable(dispatch_check)
        result = real_generate(
            generator, request, operation_end=operation_end, dispatch_check=dispatch_check,
        )
        dispatches.append((request.request_id, operation_end, result))
        return result

    def observe_build_guard(**kwargs):
        guard = real_build_guard(**kwargs)

        def observe_guard(stage, pack, **dispatch_options):
            admitted = guard(stage, pack, **dispatch_options)
            if stage == "before_dispatch":
                dispatch_checks.append((dispatch_options["dispatch_end"], admitted))
                events.append("dispatch check")
            return admitted

        return observe_guard

    def observe_post(transport, path, body, *, deadline):
        posts.append(deadline)
        events.append("post")
        return real_post(transport, path, body, deadline=deadline)

    def overlap(release_guard, stage, pack):
        if stage == "after_completion":
            listener, = state.listeners
            health = fixture.cleanup.enter_context(
                socket.create_connection(listener.getsockname(), timeout=2))
            health.sendall(turn_fixture._health_head())
            waiting.append(health)
            answer, = state.connections
            first_slot, = fixture.slots._live
            held_slots.append(first_slot)
            assert first_slot._route is slots.rob.OnlineRoute.ANSWER
            assert fixture.slots._active == fixture.slots._answer_active == 1
            assert accepted == [answer[0]] and issued_ids == [answer[1]] and inputs == [answer]
            assert len(starts) == len(dispatches) == len(fixture.gateway_server.requests) == 1
            assert not (released_slots or closed or deliveries)
            events.append("health waiting")
            if stop_while_waiting:
                signal.raise_signal(signal.SIGTERM)
        return real_guard(release_guard, stage, pack)

    def observe_release_slot(slot):
        if slot._pool is fixture.slots:
            released_slots.append((slot, slot in fixture.slots._live))
            events.append("slot release")
        return real_release_slot(slot)

    def observe_delivery(staged, peer, *, end, send_chunk_bytes):
        deliveries.append((peer, end))
        events.append("delivery")
        if peer is accepted[0]:
            assert staged.status == 502 and end is state.connections[0][2]
            # The delivery owner's clock alone observes the original cutoff.
            with monkeypatch.context() as cutoff:
                cutoff.setattr(connection.phrd, "time", SimpleNamespace(monotonic=lambda: end))
                return deliver_answer(staged, peer, end=end, send_chunk_bytes=send_chunk_bytes)
        return real_deliver(staged, peer, end=end, send_chunk_bytes=send_chunk_bytes)

    def observe_close(stream):
        result = real_close(stream)
        if any(stream is peer for peer in accepted) or any(
            stream is listener for listener in state.listeners
        ):
            closed.append(stream)
            events.append("close")
        return result

    def observe_turn(listener, **kwargs):
        durations.append(kwargs["operation_duration_seconds"])
        result = real_turn(listener, **kwargs)
        outcomes.append(result)
        if len(outcomes) == 2:
            signal.raise_signal(signal.SIGTERM)
        return result

    def observe_release_owner(owner):
        released_owners.append(owner)
        return real_release_owner(owner)

    monkeypatch.setattr(launch.stop, "serving_stop_scope", observe_stop_scope)
    monkeypatch.setattr(turn, "serve_private_serving_turn", observe_turn)
    monkeypatch.setattr(turn, "time", SimpleNamespace(monotonic=observe_operation_start))
    monkeypatch.setattr(turn, "uuid", SimpleNamespace(uuid4=observe_id))
    monkeypatch.setattr(socket.socket, "accept", observe_accept)
    monkeypatch.setattr(socket.socket, "close", observe_close)
    monkeypatch.setattr(connection.psin, "read_online_serving_input", observe_input)
    monkeypatch.setattr(GatewayGenerator, "generate_guarded", observe_dispatch)
    monkeypatch.setattr(release, "build_release_guard", observe_build_guard)
    monkeypatch.setattr(GatewayTransport, "post_json", observe_post)
    monkeypatch.setattr(evidence, "_guard_call", overlap)
    monkeypatch.setattr(slots.ServingOperationSlot, "release", observe_release_slot)
    monkeypatch.setattr(connection.phrd, "deliver_staged_http_response", observe_delivery)
    monkeypatch.setattr(supply_release, "_release_owner", observe_release_owner)

    lifetime = completion.checked_plan.lifetime
    lifetime_result = lifetime.run_and_release_serving_supply(supply)
    assert lifetime_result is lifetime.ServingSupplyLifetimeOutcome.CLEAN_STOP

    (health,) = waiting
    (answer_client,) = state.peers
    (listener,) = state.listeners
    count = 1 if stop_while_waiting else 2
    assert len(accepted) == len(issued_ids) == len(inputs) == len(outcomes) == count
    first_peer, first_id, first_end = state.connections[0]
    assert accepted[0] is first_peer and addresses[0] == answer_client.getsockname()
    assert [peer for peer, _, _ in inputs] == accepted
    assert [request_id for _, request_id, _ in inputs] == issued_ids
    assert len(state.connections) == len(deliveries) == count
    for received, connected, delivered, start, duration in zip(
        inputs, state.connections, deliveries, starts, durations, strict=True,
    ):
        peer, request_id, end = received
        assert re.fullmatch(r"[0-9a-f]{32}", request_id)
        assert peer is connected[0] is delivered[0] and end is connected[2] is delivered[1]
        assert request_id == connected[1] and end == start + duration

    assert all(outcome.kind == turn.KIND_SERVED for outcome in outcomes)
    assert outcomes[0].connection == connection.OnlineServingConnectionOutcome(
        connection.KIND_WITHHELD, connection.phrd._DEADLINE_EXPIRED,
    )
    assert answer_client.recv(1) == b""
    expected_events = [
        "continue", "accept", "operation start", "id", "input", "dispatch check",
        "post", "health waiting", "slot release", "delivery", "close",
    ]
    if not stop_while_waiting:
        _, second_id, second_end = state.connections[1]
        assert addresses[1] == health.getsockname()
        assert second_id != first_id and second_end > first_end
        assert outcomes[1].connection.kind == connection.KIND_COMPLETE
        assert turn_fixture._read_all(health) == (
            turn_fixture._head_bytes(200, "text/plain", 5) + b"alive"
        )
        expected_events += [
            "continue", "accept", "operation start", "id", "input", "delivery", "close",
        ]
    assert events == [*expected_events, "stop", "close"]

    (dispatch_id, dispatch_end, result), = dispatches
    assert dispatch_id == result.request_id == first_id and dispatch_end is first_end
    (checked_end, admitted), = dispatch_checks
    (posted_end,) = posts
    assert admitted is True and checked_end is posted_end and checked_end <= first_end
    assert result.outcome is CompletionOutcome.UNKNOWN_COMPLETION and result.attempts == 1
    assert fixture.gateway_server.paths == [completion.checked_plan.answer_fixture.RESPONSES_PATH]
    assert len(fixture.rendered) == 1
    (warning,) = [record for record in caplog.records if record.name == turn.__name__]
    assert warning.levelno == logging.WARNING
    assert warning.msg == "guarded generation completion unknown request_id=%s"
    assert warning.args == (first_id,) and warning.exc_info is warning.stack_info is None
    assert all(request_id not in repr(outcomes) for request_id in issued_ids)

    assert closed == [*accepted, listener] and all(stream.fileno() == -1 for stream in closed)
    assert state.listener_closes == [(listener, None)]
    assert tuple(signal.getsignal(number) for number in checked._SIGNALS) == dispositions
    (held_slot,) = held_slots
    assert released_slots == [(held_slot, True)]
    assert fixture.slots._active == fixture.slots._answer_active == 0
    assert not (fixture.slots._live or fixture.slots._principals)
    startup = fixture.bundle.startup_resources.resources
    assert released_owners == [*fixture.holders.values(), startup.pair, startup.resident]
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in fixture.holders.values())
    startup_pair, answer_pair = state.pairs
    assert startup_pair is startup.pair and answer_pair.end is first_end
    for pair in state.pairs:
        checked._assert_pair_closed(pair)
    assert startup.resident.encoder._state == "closed"
    assert state.registry.remaining == state.registry.capacity
    assert fixture.retained["transport"].live_operations() == ()


@pytest.mark.parametrize("withdraw_search", [
    pytest.param(True, id="withdrawn"),
    pytest.param(False, id="unchanged"),
])
def test_checked_queued_search_observes_current_policy(
    answer_plan, monkeypatch, withdraw_search,  # noqa: F811
):
    """A search waits on the loopback listener while the first answer slot is live."""
    plan = completion.checked_plan
    checked = plan.checked
    fixture = answer_plan
    route = plan.answer_fixture
    world = fixture.world
    document = route._answer_doc()
    body = json.dumps({"question": document["question"], "product_version": "1",
                       "limit": 1}).encode("utf-8")
    search_request = checked.entry_fixture._raw_head("POST", "/v1/search", [
        (b"Host", b"synthetic-014"), (b"Authorization", b"Bearer " + route.SUPPLIED),
        (b"Content-Length", str(len(body)).encode("ascii")),
    ]) + body

    principal = route.ANSWER_PRINCIPAL
    journey = checked.source_fixture.journey
    other_principals = [
        ("journey-denied", sha256(journey.DENIED_SUPPLIED).digest(),
         journey.SOURCE_OPERATIONS, ("ctx",), ("2",), ("internal",)),
        (journey.SOURCE_PRINCIPAL, sha256(journey.SOURCE_SUPPLIED).digest(),
         journey.SOURCE_OPERATIONS, ("ctx",), ("1",), ("internal",)),
    ]
    documents = route._policy_documents(fixture.selected.data.membership.entries)
    assert route.encode_policy([principal, *other_principals], documents) == fixture.policy_payload
    assert set(principal[2]) - set(route.ANSWER_OPERATIONS) == {"search"}
    revised_principal = (*principal[:2], route.ANSWER_OPERATIONS, *principal[3:])
    revised = route.encode_policy([revised_principal, *other_principals], documents)
    receipt = policy_payload.install_policy_payload(
        revised, directory=str(fixture.policy_root), deadline_ms=30_000,
    )
    assert receipt.outcome is policy_payload.PayloadInstallOutcome.INSTALLED
    startup_end = time.monotonic() + 28.0
    supply = plan._prepare(fixture, monkeypatch, startup_end)
    resources = supply.prepared.resources
    startup = resources.startup_resources.resources
    pool, reader = resources.slots, resources.reader
    assert (pool._total, pool._per_principal, slots.ANSWER_LIMIT) == (2, 1, 1)
    holders = (supply.search_store_custody, supply.answer_store_custody, supply.span_store_custody)
    transport, collaborator = (fixture.retained[key] for key in ("transport", "collaborator"))
    plan.support._prefer_fixture_document(collaborator, transport, "Data Titre")
    prior_results, prior_starts = set(transport.results(OWNER)), len(collaborator.starts)
    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)

    listeners, peers, turns, accepted, starts, deliveries, registries = [], [], [], [], [], [], []
    admissions, captures, acquired, released, pairs = [], [], [], [], []
    encodes, rerank_requests, rerank_responses, posts = [], [], [], []
    connection = turn.conn
    bootstrap = checked.launch.process.pol.bootstrap_private_listener
    real_turn = turn.serve_private_serving_turn
    connect = connection.serve_online_serving_connection
    deliver = connection.phrd.deliver_staged_http_response
    admit = route_admission._admit_online_operation_fixed_end
    capture = reader.capture
    acquire_slot = slots.admit_serving_operation
    release_slot = slots.ServingOperationSlot.release
    acquire_pair = checked.stores.ExistingStorePair.acquire
    encode = ResidentQueryEncoder._encode_expected_identity_admitted
    embedding = json.loads(fixture.selected.data.core_bytes)["embedding"]
    selected_identity = (
        embedding["space_id"], embedding["definition_fingerprint"],
        embedding["query_policy_fingerprint"], embedding["query_execution_fingerprint"],
    )
    rerank = RerankLocalClient.rerank
    post = GatewayTransport.post_json

    def send(listener, request):
        peer = fixture.cleanup.enter_context(socket.create_connection(listener.getsockname(), 2))
        peer.sendall(request)
        peers.append(peer)

    @_observe
    def observe_listener(*args):
        listener = bootstrap(*args)
        fixture.cleanup.callback(listener.close)
        listeners.append(listener)
        host, port = listener.getsockname()
        assert host == "127.0.0.1" and port > 0
        send(listener, plan.support._question())
        return listener

    def observe_start():
        start = time.monotonic()
        starts.append(start)
        return start

    def observe_turn(listener, **kwargs):
        result = real_turn(listener, **kwargs)
        turns.append((kwargs["operation_duration_seconds"], result))
        if len(turns) == 2:
            signal.raise_signal(signal.SIGTERM)
        return result

    @_observe
    def observe_connection(peer, *, request_id, end, **kwargs):
        assert not pool._live and pool._active == pool._answer_active == 0
        assert peer.getpeername() == peers[len(accepted)].getsockname()
        accepted.append((peer, request_id, end))
        registries.append(kwargs["address_owner"])
        return connect(peer, request_id=request_id, end=end, **kwargs)

    @_observe
    def observe_admit(current_reader, supplied, *, end, operations):
        assert current_reader is reader and end is accepted[-1][2]
        result = admit(current_reader, supplied, end=end, operations=operations)
        admissions.append((accepted[-1][1], operations, result))
        return result

    def observe_capture(*, deadline_ms):
        result = capture(deadline_ms=deadline_ms)
        if accepted:
            captures.append((accepted[-1][1], result.selection.generation, result.wire_bytes))
        return result

    @_observe
    def observe_slot(admission, current_pool):
        assert current_pool is pool and not pool._live and pool._active == 0
        assert admission.request_id == accepted[-1][1] and admission.end is accepted[-1][2]
        token = acquire_slot(admission, current_pool)
        assert pool._live == {token} and pool._active == 1
        assert pool._principals == {principal[0]: 1}
        acquired.append((admission.request_id, token))
        return token

    @_observe
    def observe_release(slot):
        try:
            assert pool._live == {slot} and pool._active == 1
            assert pairs[-1].end is accepted[-1][2]
            checked._assert_pair_closed(pairs[-1])
            if not released:
                assert all(holder.pair is None for holder in holders)
                assert slot._route is slots.rob.OnlineRoute.ANSWER and pool._answer_active == 1
                assert len(accepted) == len(starts) == len(acquired) == len(admissions) == 1
                assert len(posts) == len(fixture.gateway_server.requests) == 1
                assert not (deliveries or turns)
                send(listeners[0], search_request)
                if withdraw_search:
                    route._publish_selection(fixture.policy_root, 2, revised)
            released.append((accepted[-1][1], slot))
        finally:
            release_slot(slot)

    def observe_pair(pair, originals, derived):
        pairs.append(pair)
        return acquire_pair(pair, originals, derived)

    @_observe
    def observe_encode(encoder, question, expected, admission):
        _, request_id, end = accepted[-1]
        admitted_id, _, result = admissions[-1]
        assert encoder is startup.resident.encoder
        assert request_id == admitted_id and admission is result.admission
        assert admission._end is end
        assert expected == selected_identity and question == document["question"]
        encodes.append((request_id, question))
        return encode(encoder, question, expected, admission)

    def unexpected_plain_encode(*args, **kwargs):
        pytest.fail("the retained query reached the plain encoder")

    @_observe
    def observe_rerank(client, request, operation_end=None):
        assert client is supply.startup_rerank.client
        assert request.request_id == accepted[-1][1] and operation_end is accepted[-1][2]
        rerank_requests.append(request.request_id)
        result = rerank(client, request, operation_end)
        assert type(result) is RerankWireExecuted and result.scores.keys() == set(request.pair_ids)
        rerank_responses.append(result.request_id)
        return result

    def observe_post(client, path, raw, *, deadline):
        status, response = post(client, path, raw, deadline=deadline)
        posts.append((accepted[-1][1], path, raw, status))
        return status, response

    @_observe
    def observe_delivery(staged, peer, *, end, send_chunk_bytes):
        assert peer is accepted[-1][0] and end is accepted[-1][2]
        assert not (pool._live or pool._principals or pool._active or pool._answer_active)
        assert all(holder.pair is None and not holder._reservation.locked() for holder in holders)
        deliveries.append(staged.status)
        return deliver(staged, peer, end=end, send_chunk_bytes=send_chunk_bytes)

    def read_response(peer, status):
        head, body = turn_fixture._read_all(peer).split(b"\r\n\r\n", 1)
        assert head == (
            f"HTTP/1.1 {status} {http_phrases[status]}\r\n"
            "Content-Type: application/json\r\n"
            f"Content-Length: {len(body)}\r\n"
            "Connection: close"
        ).encode("ascii")
        return json.loads(body)

    monkeypatch.setattr(checked.launch.process.pol, "bootstrap_private_listener", observe_listener)
    monkeypatch.setattr(turn, "serve_private_serving_turn", observe_turn)
    monkeypatch.setattr(turn, "time", SimpleNamespace(monotonic=observe_start))
    monkeypatch.setattr(connection, "serve_online_serving_connection", observe_connection)
    monkeypatch.setattr(route_admission, "_admit_online_operation_fixed_end", observe_admit)
    monkeypatch.setattr(reader, "capture", observe_capture)
    monkeypatch.setattr(slots, "admit_serving_operation", observe_slot)
    monkeypatch.setattr(slots.ServingOperationSlot, "release", observe_release)
    monkeypatch.setattr(checked.stores.ExistingStorePair, "acquire", observe_pair)
    monkeypatch.setattr(ResidentQueryEncoder, "encode_query", unexpected_plain_encode)
    monkeypatch.setattr(ResidentQueryEncoder, "_encode_expected_identity_admitted", observe_encode)
    monkeypatch.setattr(RerankLocalClient, "rerank", observe_rerank)
    monkeypatch.setattr(GatewayTransport, "post_json", observe_post)
    monkeypatch.setattr(connection.phrd, "deliver_staged_http_response", observe_delivery)

    assert plan.lifetime.run_and_release_serving_supply(supply) is (
        plan.lifetime.ServingSupplyLifetimeOutcome.CLEAN_STOP
    )
    (_, first_id, first_end), (_, second_id, second_end) = accepted
    assert startup_end < first_end < second_end
    assert first_id != second_id and all(re.fullmatch(r"[0-9a-f]{32}", value)
                                         for value in (first_id, second_id))
    for (duration, outcome), (_, _, end), start in zip(turns, accepted, starts, strict=True):
        assert duration == 28.0 and end == start + duration
        assert outcome.kind == turn.KIND_SERVED
        assert outcome.connection.kind == connection.KIND_COMPLETE

    statuses = [200, 403 if withdraw_search else 200]
    assert deliveries == statuses
    first, second = [read_response(peer, status)
                     for peer, status in zip(peers, statuses, strict=True)]
    assert first["request_id"] == first_id and first["status"] == "answered"
    citation, = first["citations"]
    assert citation["document_revision"] == world["rev_a"].revision_id
    assert second["request_id"] == second_id
    (first_admit, first_ops, first_result), (second_admit, second_ops, second_result) = admissions
    assert (first_admit, first_ops) == (first_id, route.ANSWER_OPERATIONS)
    assert (second_admit, second_ops) == (second_id, ("search", "sources:read"))
    assert first_result.admission.principal_id == principal[0]
    assert first_result.admission._end is first_end
    second_selection = (2, revised) if withdraw_search else (1, fixture.policy_payload)
    for request_id, generation, payload in (
        (first_id, 1, fixture.policy_payload),
        (second_id, *second_selection),
    ):
        selections = [(stamp, raw) for key, stamp, raw in captures if key == request_id]
        assert selections and set(selections) == {(generation, payload)}

    if withdraw_search:
        assert second_result == operation._OPERATION_DENIED_OUTCOME
        assert second == {"request_id": second_id, "code": "operation-denied",
                          "message": "request refused"}
    else:
        assert second_result.admission is not first_result.admission
        assert second_result.admission.principal_id == principal[0]
        assert second_result.admission._end is second_end
        assert second["status"] == "success"
        assert second["retrieval_mode"] == "contextual_hybrid_reranked"
        assert second["snapshot_id"] == first["snapshot_id"]
        hit, = second["hits"]
        assert hit["document_revision"] == world["rev_a"].revision_id
        assert hit["excerpt"] == world["data_block"].text

    executed_ids = [first_id] if withdraw_search else [first_id, second_id]
    assert [key for key, _ in acquired] == executed_ids and released == acquired
    expected_routes = [slots.rob.OnlineRoute.ANSWER]
    if not withdraw_search:
        expected_routes.append(slots.rob.OnlineRoute.SEARCH)
    assert [slot._route for _, slot in acquired] == expected_routes
    assert len({slot for _, slot in acquired}) == len(acquired)
    assert encodes == [(key, document["question"]) for key in executed_ids]
    assert rerank_requests == rerank_responses == executed_ids
    assert [start.wire.request_id for start in collaborator.starts[prior_starts:]] == executed_ids
    assert set(transport.results(OWNER)) - prior_results == set(executed_ids)
    provider_request, = fixture.gateway_server.requests
    (rendered, _), = fixture.rendered
    assert provider_request.path == route.RESPONSES_PATH and provider_request.body == rendered
    assert posts == [(first_id, route.RESPONSES_PATH, rendered, 200)]
    registry, second_registry = registries
    assert registry is second_registry
    address, = registry._entries.values()
    assert citation["source_path"] == plan.support.citation_registry.source_path(address.selector)

    assert len(listeners) == 1 and listeners[0].fileno() == -1
    assert all(stream.fileno() == -1 for stream, _, _ in accepted)
    for peer in peers:
        peer.close()
        assert peer.fileno() == -1
    assert tuple(signal.getsignal(number) for number in checked._SIGNALS) == dispositions
    assert all(holder.pair is None and not holder._reservation.locked() for holder in holders)
    assert not (pool._live or pool._principals or pool._active or pool._answer_active)
    assert pairs[0] is startup.pair
    expected_ends = [startup_end, *[end for _, key, end in accepted if key in executed_ids]]
    assert len(pairs) == len(expected_ends)
    assert all(pair.end is end for pair, end in zip(pairs, expected_ends, strict=True))
    for pair in pairs:
        checked._assert_pair_closed(pair)
    assert startup.resident.encoder._state == "closed" and transport.live_operations() == ()
    assert all(path.read_bytes() == data for path, data in fixture.checked_files.items())
