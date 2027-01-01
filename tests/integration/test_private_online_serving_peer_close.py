"""Checked loopback observations for one nonstream answer peer per case.

Write-side EOF still permits a full reply. During a held synthetic Gateway
POST, full client close, Gateway reply loss, and the first serving send
fault are distinct observations. The test controls the short-send count and
the fault on the real accepted socket. This covers local delivery and
unknown-completion accounting. Upstream cancellation, charging, event
streams, and maintenance drain are outside the test. The retry pair
compares a known local peer error with the same pre-send transport failure
on a peer that remains available.
"""

from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from contextvars import copy_context
import json
import logging
import re
import select
import signal
import socket
import struct
from threading import Event
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_dispatch_peer as dispatch_peer
from slaif_raggedized_helper import private_online_serving_slots as slots
from slaif_raggedized_helper import private_online_serving_turn as turn
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.model_clients.transport import GatewayTransport, TransportConnectError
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
import test_private_online_serving_turn as turn_fixture


_WAIT = 5
_PREFIX_BYTES = 7


@pytest.fixture
def reply_gate():
    return SimpleNamespace(admitted=Event(), release=Event(), requests=[], gateway_port=None)


@pytest.fixture(name="server")
def gated_server(server, reply_gate):
    def start(scenario):
        def hold_reply(handler, record):
            if handler.server.server_port == reply_gate.gateway_port:
                reply_gate.requests.append(record)
                reply_gate.admitted.set()
                reply_gate.released_in_time = reply_gate.release.wait(_WAIT)
                reply_gate.reply_loss_at = time.monotonic()
            return scenario(handler, record)

        return server(hold_reply)

    return start


@pytest.mark.parametrize(("case", "retry_mode"), [
    pytest.param("success", None, id="write-half-close"),
    pytest.param("lost", None, id="close-during-gateway-post"),
    pytest.param("success", "available", id="pre-send-fault-peer-available"),
    pytest.param("success", "peer-error", id="pre-send-fault-peer-error"),
])
def test_checked_nonstream_answer_peer_close(
    completion_plan, reply_gate, monkeypatch, caplog, case, retry_mode,  # noqa: F811
):
    fixture, supply = completion_plan
    checked = completion.checked
    connection = turn.conn
    delivery = connection.phrd
    lost = case == "lost"
    peer_error = retry_mode == "peer-error"
    retry_case = retry_mode is not None
    if lost:
        reply_gate.gateway_port = fixture.gateway_server.port
    caplog.set_level(logging.WARNING, logger=turn.__name__)
    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)
    request = completion.checked_plan.support._question().replace(
        b"\r\n\r\n", b"\r\nX-Request-Id: " + completion._CLIENT_ID.encode() + b"\r\n\r\n", 1,
    )

    real_turn = turn.serve_private_serving_turn
    real_uuid4 = turn.uuid.uuid4
    real_accept = socket.socket.accept
    real_close = socket.socket.close
    real_send = socket.socket.send
    real_read = connection.psin.read_online_serving_input
    real_generate = GatewayGenerator.generate_guarded
    real_post = GatewayTransport.post_json
    real_release = slots.ServingOperationSlot.release
    real_warning = turn._LOGGER.warning
    state = checked._observe_checked_answer_launch(fixture, monkeypatch, single_request=request)
    checked_deliver = delivery.deliver_staged_http_response
    checked_connected = connection.serve_online_serving_connection

    accepted, ids, starts, inputs, turns = [], [], [], [], []
    results, releases, deliveries, sends, closes = [], [], [], [], []
    times = {}
    turn_errors = []
    attempt_ends = []

    def observe_accept(listener):
        peer, address = real_accept(listener)
        if state.listeners and listener is state.listeners[0]:
            accepted.append((peer, address))
        return peer, address

    def observe_start():
        starts.append(time.monotonic())
        return starts[-1]

    def observe_id():
        identifier = real_uuid4()
        ids.append(identifier.hex)
        return identifier

    def observe_input(peer, **kwargs):
        handoff = real_read(peer, **kwargs)
        inputs.append((peer, kwargs["request_id"], kwargs["end"], handoff))
        times["input complete"] = time.monotonic()
        return handoff

    def observe_generation(generator, request, **kwargs):
        assert generator._config.max_retries == 1
        slot, = fixture.slots._live
        assert slot._route is slots.rob.OnlineRoute.ANSWER
        result = real_generate(generator, request, **kwargs)
        results.append((request, kwargs["operation_end"], result, slot))
        times["gateway accounted"] = time.monotonic()
        return result

    def observe_post(transport, path, body, *, deadline):
        attempt_ends.append(deadline)
        if retry_case and len(attempt_ends) == 1:
            if peer_error:
                (client,) = state.peers
                (peer, _), = accepted
                # The loopback fault fixture reports an observed socket
                # error before the synthetic pre-send failure returns.
                poller = select.poll()
                poller.register(peer, 0)
                client.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
                client.close()
                assert any(events & select.POLLERR for _, events in poller.poll(_WAIT * 1000))
            raise TransportConnectError("synthetic pre-send failure")
        return real_post(transport, path, body, deadline=deadline)

    def observe_release(slot):
        if slot._pool is fixture.slots:
            releases.append((slot, slot in fixture.slots._live))
            times["slot release"] = time.monotonic()
        return real_release(slot)

    def observe_send(peer, data, *args, **kwargs):
        if lost and accepted and peer is accepted[0][0]:
            sends.append(bytes(data))
            if len(sends) == 1:
                return _PREFIX_BYTES
            times.setdefault("send fault", time.monotonic())
            raise BrokenPipeError("synthetic accepted-peer send fault")
        return real_send(peer, data, *args, **kwargs)

    def observe_delivery(staged, peer, **kwargs):
        outcome = checked_deliver(staged, peer, **kwargs)
        deliveries.append((staged, peer, kwargs["end"], kwargs["send_chunk_bytes"], outcome))
        return outcome

    def observe_close(stream):
        result = real_close(stream)
        if accepted and stream is accepted[0][0]:
            closes.append(stream)
            times["accepted close"] = time.monotonic()
        return result

    def observe_connected(peer, **kwargs):
        outcome = checked_connected(peer, **kwargs)
        times["connection returned"] = time.monotonic()
        return outcome

    def observe_warning(*args, **kwargs):
        times["warning"] = time.monotonic()
        return real_warning(*args, **kwargs)

    def close_client_while_held(client, operation_duration):
        try:
            assert reply_gate.admitted.wait(operation_duration), "Gateway POST was not recorded"
            post, = reply_gate.requests
            assert fixture.gateway_server.requests == [post]
            assert fixture.slots._active == fixture.slots._answer_active == 1
            slot, = fixture.slots._live
            assert slot._route is slots.rob.OnlineRoute.ANSWER
            assert not (results or releases or deliveries or sends or closes)
            client.close()
            assert client.fileno() == -1
            times["client close"] = time.monotonic()
            return slot
        finally:
            reply_gate.release.set()

    def run_turn(listener, **kwargs):
        client, = state.peers
        client_address = client.getsockname()
        if lost:
            with ThreadPoolExecutor(max_workers=1) as clients:
                closed_client = clients.submit(
                    close_client_while_held, client, kwargs["operation_duration_seconds"],
                )
                outcome = real_turn(listener, **kwargs)
                client_observed_slot = closed_client.result(timeout=_WAIT)
        else:
            if not retry_case:
                client.shutdown(socket.SHUT_WR)
                times["write half-close"] = time.monotonic()
            outcome = real_turn(listener, **kwargs)
            client_observed_slot = None
        turns.append((outcome, kwargs["operation_duration_seconds"], client_address,
                      client_observed_slot))
        signal.raise_signal(signal.SIGTERM)
        return outcome

    def serve(listener, **kwargs):
        try:
            return run_turn(listener, **kwargs)
        except Exception as error:
            turn_errors.append(error)
            raise

    monkeypatch.setattr(turn, "serve_private_serving_turn", serve)
    monkeypatch.setattr(turn, "uuid", SimpleNamespace(uuid4=observe_id))
    monkeypatch.setattr(turn, "time", SimpleNamespace(monotonic=observe_start))
    monkeypatch.setattr(socket.socket, "accept", observe_accept)
    monkeypatch.setattr(socket.socket, "close", observe_close)
    monkeypatch.setattr(socket.socket, "send", observe_send)
    monkeypatch.setattr(connection.psin, "read_online_serving_input", observe_input)
    monkeypatch.setattr(GatewayGenerator, "generate_guarded", observe_generation)
    monkeypatch.setattr(GatewayTransport, "post_json", observe_post)
    monkeypatch.setattr(slots.ServingOperationSlot, "release", observe_release)
    monkeypatch.setattr(delivery, "deliver_staged_http_response", observe_delivery)
    monkeypatch.setattr(connection, "serve_online_serving_connection", observe_connected)
    monkeypatch.setattr(turn._LOGGER, "warning", observe_warning)

    lifetime = completion.checked_plan.lifetime
    lifetime_outcome = lifetime.run_and_release_serving_supply(supply)
    if turn_errors:
        raise turn_errors[0]
    assert lifetime_outcome is lifetime.ServingSupplyLifetimeOutcome.CLEAN_STOP

    (peer, request_id, end), = state.connections
    (outcome, duration, client_address, client_observed_slot), = turns
    (start,) = starts
    assert accepted == [(peer, client_address)]
    assert ids == [request_id] and re.fullmatch(r"[0-9a-f]{32}", request_id)
    assert request_id != completion._CLIENT_ID and end == start + duration
    (read_peer, read_id, read_end, handoff), = inputs
    (answer_handoff,) = state.answers
    assert read_peer is peer and read_id == request_id and read_end is end
    assert answer_handoff is handoff and handoff.end is end
    assert handoff.route_admission.request_id == request_id
    assert handoff.route_admission.end is end
    (generation, generation_end, result, held_slot), = results
    assert generation.request_id == result.request_id == request_id and generation_end is end
    # Gateway counts admission to its retry loop. Transport calls show
    # how many attempts actually crossed the per-attempt dispatch check.
    assert result.attempts == (2 if retry_case else 1)
    assert len(attempt_ends) == (2 if retry_mode == "available" else 1)
    assert all(deadline == attempt_ends[0] <= end for deadline in attempt_ends)
    if peer_error:
        assert fixture.gateway_server.requests == []
    else:
        post, = fixture.gateway_server.requests
        assert post.path == completion.checked_plan.answer_fixture.RESPONSES_PATH
        assert all(post.body == rendered for rendered, _ in fixture.rendered)
        assert len(fixture.rendered) == result.attempts

    (staged, delivery_peer, delivery_end, chunk_bytes, delivered), = deliveries
    assert delivery_peer is peer and delivery_end is end
    assert len(state.deliveries) == 1 and state.deliveries[0] is end
    assert outcome.kind == turn.KIND_SERVED and request_id not in repr(outcome)
    assert releases == [(held_slot, True)]
    assert closes == [peer] and peer.fileno() == -1
    assert fixture.slots._active == fixture.slots._answer_active == 0
    assert not (fixture.slots._live or fixture.slots._principals)
    assert times["gateway accounted"] < times["slot release"] < times["accepted close"]
    assert times["accepted close"] <= times["connection returned"] < end

    wire = staged.head + staged.body
    records = [record for record in caplog.records if record.name == turn.__name__]
    if lost:
        assert client_observed_slot is held_slot
        assert reply_gate.requests == [post] and reply_gate.released_in_time
        assert times["input complete"] < post.received_at < times["client close"]
        assert times["client close"] < reply_gate.reply_loss_at < times["gateway accounted"]
        assert times["slot release"] < times["send fault"] < times["accepted close"]
        assert times["connection returned"] <= times["warning"]
        assert result.outcome is CompletionOutcome.UNKNOWN_COMPLETION
        assert wire == completion._provider_refusal(request_id)
        width = min(chunk_bytes, delivery._SEND_CHUNK)
        assert _PREFIX_BYTES < min(width, len(wire))
        assert sends == [wire[:width], wire[_PREFIX_BYTES:_PREFIX_BYTES + width]]
        assert delivered == delivery.HTTPResponseDeliveryIncomplete(
            delivery.KIND_INCOMPLETE, delivery.REASON_SEND_FAULTED, True,
        )
        expected = connection.OnlineServingConnectionOutcome(
            connection.KIND_INCOMPLETE, delivery.REASON_SEND_FAULTED,
        )
        (warning,) = records
        assert warning.levelno == logging.WARNING
        assert warning.msg == completion._WARNING and warning.args == (request_id,)
        assert warning.exc_info is warning.stack_info is None
        assert state.registry.remaining == state.registry.capacity
    elif peer_error:
        assert result.outcome is CompletionOutcome.FAILED
        assert result.error == "dispatch check refused"
        assert staged.head.startswith(b"HTTP/1.1 500 ")
        assert json.loads(staged.body) == {
            "code": "route-internal", "message": "internal route failure", "request_id": request_id,
        }
        assert state.registry.remaining == state.registry.capacity
        assert records == []
        assert not sends
        assert delivered == delivery.HTTPResponseDeliveryRefused(
            delivery.KIND_REFUSED, delivery.REASON_STREAM,
        )
        expected = connection.OnlineServingConnectionOutcome(
            connection.KIND_WITHHELD, delivery.REASON_STREAM,
        )
    else:
        if not retry_case:
            assert times["write half-close"] < times["input complete"]
        assert times["input complete"] < post.received_at
        assert result.outcome is CompletionOutcome.TERMINAL
        assert records == [] and "warning" not in times
        assert delivered == delivery.HTTPResponseDeliveryComplete(delivery.KIND_COMPLETE)
        expected = connection.OnlineServingConnectionOutcome(connection.KIND_COMPLETE, None)
        (client,) = state.peers
        with client.makefile("rb") as reader:
            # One extra byte establishes EOF after exactly one staged response.
            assert reader.read(len(wire) + 1) == wire
        assert staged.head == turn_fixture._head_bytes(200, "application/json", len(staged.body))
        answer = json.loads(staged.body)
        assert answer["request_id"] == request_id and answer["status"] == "answered"
        assert answer["answer"] == "synthetic answer"
        assert answer["snapshot_id"] == fixture.prepared.inventory.snapshot_id
        citation, = answer["citations"]
        block = fixture.world["data_block"]
        assert citation["id"] == "E1" and citation["document_id"] == "a"
        assert citation["document_revision"] == fixture.world["rev_a"].revision_id
        assert citation["source_spans"] == [
            {"block_id": block.block_id, "start": 0, "end": len(block.text)},
        ]
        assert state.registry.remaining == 0
    assert outcome.connection == expected

    (listener,) = state.listeners
    assert state.listener_closes == [(listener, None)] and listener.fileno() == -1
    assert tuple(signal.getsignal(number) for number in checked._SIGNALS) == dispositions
    startup_pair, answer_pair = state.pairs
    startup = fixture.bundle.startup_resources.resources
    assert startup_pair is startup.pair and answer_pair.end is end
    for pair in state.pairs:
        checked._assert_pair_closed(pair)
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in fixture.holders.values())
    assert startup.resident.encoder._state == "closed"
    assert fixture.retained["transport"].live_operations() == ()


@pytest.mark.parametrize("interrupt", [False, True], ids=["normal", "interrupted"])
def test_dispatch_peer_scope_clears_copied_observation(interrupt):
    class Interruption(BaseException):
        pass

    peer = socket.socket()
    peer.close()
    with socket.socket() as outer_peer:
        with dispatch_peer._observe_peer("outer", outer_peer):
            with (pytest.raises(Interruption) if interrupt else nullcontext()):
                with dispatch_peer._observe_peer("answer", peer):
                    copied = copy_context()
                    observation = dispatch_peer._current.get()
                    assert not dispatch_peer._peer_allows_dispatch("answer")
                    assert dispatch_peer._peer_allows_dispatch("other")
                    if interrupt:
                        raise Interruption
            assert dispatch_peer._current.get().peer is outer_peer
            assert observation.peer is observation.request_id is None
            assert copied.run(dispatch_peer._peer_allows_dispatch, "answer")
    assert dispatch_peer._current.get() is None
    assert dispatch_peer._peer_allows_dispatch("answer")
