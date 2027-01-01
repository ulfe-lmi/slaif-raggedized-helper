"""Checked loopback peer settlement at the admitted input boundary."""

import select
import signal
import socket
import struct

import pytest

from slaif_raggedized_helper import private_online_serving_turn as turn
import test_private_online_serving_completion as completion
from test_private_online_serving_completion import (  # noqa: F401
    answer_plan,
    completion_plan,
    declaration,
    retained_proof_world,
    short_titled_product,
    support_world,
)
from test_private_online_serving_plan_withdrawal import _observe_models


@pytest.mark.parametrize("terminal", [True, False], ids=["terminal-peer", "write-half-close"])
def test_checked_peer_settlement(completion_plan, monkeypatch, terminal):  # noqa: F811
    fixture, supply = completion_plan
    connection = turn.conn
    request = completion.checked_plan.support._question()
    real_turn = turn.serve_private_serving_turn
    real_read = connection.psin.read_online_serving_input
    real_close = socket.socket.close
    state = completion.checked._observe_checked_answer_launch(
        fixture, monkeypatch, single_request=request)
    models = _observe_models(fixture, supply, state, monkeypatch)
    connected = connection.serve_online_serving_connection
    outcomes, handoffs, closes, registries, errors = [], [], [], [], []

    def observe_connected(peer, **kwargs):
        registries.append(kwargs["address_owner"])
        return connected(peer, **kwargs)

    def settle_after_read(peer, **kwargs):
        handoff = real_read(peer, **kwargs)
        assert type(handoff) is connection.psin.ServingInputHandoff
        assert handoff.unconsumed_suffix == b""
        assert handoff.route_admission is not None
        assert handoff.end is handoff.route_admission.end is kwargs["end"]
        assert handoff.route_admission.request_id == kwargs["request_id"]
        handoffs.append(handoff)
        if terminal:
            client, = state.peers
            poller = select.poll()
            poller.register(peer, 0)
            client.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
            client.close()
            assert any(events & select.POLLERR for _, events in poller.poll(5000))
        return handoff

    def close(peer):
        if any(peer is accepted for accepted, _, _ in state.connections):
            closes.append(peer)
        return real_close(peer)

    def serve(listener, **kwargs):
        try:
            if not terminal:
                (client,) = state.peers
                client.shutdown(socket.SHUT_WR)
            outcome = real_turn(listener, **kwargs)
            outcomes.append(outcome)
            return outcome
        except Exception as error:
            errors.append(error)
            raise
        finally:
            signal.raise_signal(signal.SIGTERM)

    monkeypatch.setattr(turn, "serve_private_serving_turn", serve)
    monkeypatch.setattr(connection, "serve_online_serving_connection", observe_connected)
    monkeypatch.setattr(connection.psin, "read_online_serving_input", settle_after_read)
    monkeypatch.setattr(socket.socket, "close", close)

    lifetime = completion.checked_plan.lifetime
    stopped = lifetime.run_and_release_serving_supply(supply)
    if errors:
        raise errors[0]
    assert stopped is lifetime.ServingSupplyLifetimeOutcome.CLEAN_STOP
    (outcome,) = outcomes
    (peer, _, end), = state.connections
    (handoff,) = handoffs
    (registry,) = registries
    assert handoff.end is end
    assert outcome.kind == turn.KIND_SERVED
    assert closes == [peer] and peer.fileno() == -1
    assert fixture.slots._active == fixture.slots._answer_active == 0
    assert not (fixture.slots._live or fixture.slots._principals)
    (listener,) = state.listeners
    assert state.listener_closes == [(listener, None)] and listener.fileno() == -1
    for pair in state.pairs:
        completion.checked._assert_pair_closed(pair)
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in fixture.holders.values())
    assert fixture.retained["transport"].live_operations() == ()

    if terminal:
        assert models.events == []
        assert not (state.answers or fixture.evidence_counts or fixture.rendered
                    or fixture.gateway_server.requests or state.deliveries)
        assert len(state.pairs) == 1
        assert registry.remaining == registry.capacity
        assert outcome.connection == connection.OnlineServingConnectionOutcome(
            connection.KIND_WITHHELD, connection.phrd.REASON_STREAM)
    else:
        assert outcome.connection == connection.OnlineServingConnectionOutcome(
            connection.KIND_COMPLETE, None)
        assert len(models.encodes) == len(models.reranks) == len(models.posts) == 1
        assert len(fixture.evidence_counts) == len(fixture.rendered) == 1
        assert registry.remaining < registry.capacity
        (client,) = state.peers
        with client.makefile("rb") as response:
            wire = response.read()
        assert wire.startswith(b"HTTP/1.1 200 OK\r\n")
        assert b'"answer":"synthetic answer"' in wire


@pytest.fixture
def case():
    return "success"
