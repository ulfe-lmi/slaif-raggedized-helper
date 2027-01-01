"""Checked loopback evidence for overlapping peers on the serial serving path."""

from contextlib import contextmanager
import logging
import re
import signal
import socket
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_evidence_generation as evidence
from slaif_raggedized_helper import private_evidence_release as release
from slaif_raggedized_helper import private_online_serving_slots as slots
from slaif_raggedized_helper import private_online_serving_turn as turn
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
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
