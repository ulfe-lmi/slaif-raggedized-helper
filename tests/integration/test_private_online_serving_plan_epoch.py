"""A checked synthetic plan keeps liveness across a publication epoch change."""

from pathlib import Path
import signal
import socket
import time

from slaif_raggedized_helper import private_online_serving_status as status
from slaif_raggedized_helper.query_embedding import ResidentQueryEncoder

import test_private_online_serving_current_readiness as readiness
import test_private_online_serving_launch as checked
from test_private_online_serving_plan_journey import (  # noqa: F401
    _prepare,
    _unexpected,
    declaration,
    journey,
    lifetime,
    operator,
    search_owner_world,
    short_titled_product,
)


def test_checked_plan_readiness_tracks_policy_epoch_on_the_same_listener(
    journey, monkeypatch,  # noqa: F811
):
    startup_end = time.monotonic() + 28.0
    stages, prepared_at = [], {}
    supply = _prepare(journey, monkeypatch, startup_end, stages, prepared_at)
    assert type(supply) is operator.PreparedServingOperatorSupply
    assert supply is prepared_at["supply"]
    journey.cleanup.callback(supply.startup_rerank.client.close)
    assert stages == [
        "plan", "annotation", "rerank", "supply", "batch", "gateway_current", "rerank_current",
        "configured", "attachment",
    ]
    assert supply.startup_gateway.current is prepared_at["gateway_current"]
    assert supply.startup_rerank.worker is prepared_at["rerank_current"].worker
    assert supply.startup_rerank.gate_evidence is prepared_at["rerank_current"].gate_evidence

    prepared = supply.prepared
    bundle = prepared.resources
    startup = bundle.startup_resources.resources
    assert startup.resident.end is startup.pair.end is prepared.inventory.end is startup_end
    assert prepared.policy_observation._approved is prepared_at["annotation"]
    assert prepared.policy_observation._end is startup_end
    reader = bundle.reader
    captured = reader.capture(deadline_ms=2_000)
    epoch = captured.selection.generation
    assert epoch == journey.world["observed"].policy_epoch == 1

    process = checked.launch.process
    turn = process.turn
    connection = turn.conn
    entry = checked.entry_fixture
    health, ready = checked._status_requests()
    exchanges = (
        (health, 200, b"alive"), (ready, 200, b"ready"),
        (ready, 503, b"unavailable"), (health, 200, b"alive"),
    )
    listeners, peers, accepted, replies, closes = [], [], [], [], []
    observations, projections, routes = [], [], []
    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)

    real_bootstrap = process.pol.bootstrap_private_listener
    real_turn = turn.serve_private_serving_turn
    real_connected = connection.serve_online_serving_connection
    real_close = process._close_listener_once

    def send(listener, index):
        peer = journey.cleanup.enter_context(socket.create_connection(listener.getsockname(), 2))
        peers.append(peer)
        peer.sendall(exchanges[index][0])

    def bootstrap(*args):
        assert listeners == []
        assert time.monotonic() < startup_end
        assert startup.resident.encoder._state == "open"
        checked._assert_pair_closed(startup.pair)
        listener = real_bootstrap(*args)
        @journey.cleanup.callback
        def close_if_open():
            if listener.fileno() != -1:
                listener.close()

        assert listener.getsockname()[0] == "127.0.0.1"
        assert listener.getsockname()[1] > 0
        listeners.append(listener)
        send(listener, 0)
        return listener

    def connected(stream, **kwargs):
        now = time.monotonic()
        index = len(accepted)
        assert kwargs["reader"] is reader
        assert kwargs["encoder"] is startup.resident.encoder
        assert kwargs["owners"] is prepared.inventory.owners
        assert kwargs["support_plan"] is prepared.inventory
        assert kwargs["policy_observation"] is prepared.policy_observation
        assert kwargs["selection"].policy_epoch == kwargs["gateway"].policy_epoch == epoch
        assert kwargs["profile"].epoch == epoch
        assert kwargs["snapshot"] == status.SnapshotObservation(
            prepared.inventory.snapshot_id, epoch, True,
        )
        end = kwargs["end"]
        assert now < end and end is not startup_end
        if index:
            assert now >= startup_end
        accepted.append((stream, kwargs["request_id"], end))
        return real_connected(stream, **kwargs)

    def serve_turn(listener, **kwargs):
        assert listeners == [listener]
        outcome = real_turn(listener, **kwargs)
        if outcome.kind == turn.KIND_REFUSED:
            # The real idle accepts let the completed startup window elapse.
            assert len(replies) == len(accepted) == len(peers) == 1
            assert outcome.reason == turn.REASON_NO_PEER
        else:
            assert outcome.kind == turn.KIND_SERVED
            assert outcome.connection.kind == connection.KIND_COMPLETE
            index = len(replies)
            _, code, body = exchanges[index]
            with peers[index].makefile("rb") as wire:
                reply = wire.read()
            peers[index].close()
            assert reply == entry._head_bytes(code, "text/plain", len(body)) + body
            replies.append(reply)

        next_index = len(replies)
        if next_index == len(exchanges):
            assert signal.getsignal(signal.SIGTERM) is not dispositions[1]
            signal.raise_signal(signal.SIGTERM)
        elif next_index != 1 or time.monotonic() >= startup_end:
            if next_index == 2:
                readiness._publish_selection(Path(reader._root), epoch + 1, captured.wire_bytes)
            send(listener, next_index)
        return outcome

    def close(listener, primary):
        closes.append((listener, primary))
        return real_close(listener, primary)

    readiness._observation_spy(monkeypatch, observations)
    readiness._projection_spy(monkeypatch, projections)
    readiness._route_spy(monkeypatch, routes)
    monkeypatch.setattr(process.pol, "bootstrap_private_listener", bootstrap)
    monkeypatch.setattr(turn, "serve_private_serving_turn", serve_turn)
    monkeypatch.setattr(connection, "serve_online_serving_connection", connected)
    monkeypatch.setattr(process, "_close_listener_once", close)
    monkeypatch.setattr(connection.pssr, "_execute_connected_serving_search_operation", _unexpected)
    monkeypatch.setattr(connection.psoa, "_execute_online_serving_answer_store_pair", _unexpected)
    monkeypatch.setattr(ResidentQueryEncoder, "encode_query", _unexpected)
    monkeypatch.setattr(ResidentQueryEncoder, "_encode_expected_identity_admitted", _unexpected)

    outcome = lifetime.run_and_release_serving_supply(supply)
    assert outcome is lifetime.ServingSupplyLifetimeOutcome.CLEAN_STOP

    assert len(accepted) == len(replies) == len(routes) == len(exchanges)
    assert len({request_id for _, request_id, _ in accepted}) == len(exchanges)
    assert len({end for _, _, end in accepted}) == len(exchanges)
    for (stream, _, end), (args, kwargs) in zip(accepted, routes, strict=True):
        assert stream.fileno() == -1
        assert args[0].end is kwargs["end"] is end
    assert len(observations) == len(projections) == 2
    for poll, (observed_reader, call, observation), (args, inputs, outcome) in zip(
        (1, 2), observations, projections, strict=True,
    ):
        assert observed_reader is reader
        assert call["end"] is accepted[poll][2]
        assert observation == status.PolicyObservation(epoch + poll - 1, True)
        assert inputs["policy"] is observation
        route_inputs = routes[poll][1]
        assert args[0] is route_inputs["selection"]
        for field in ("snapshot", "gateway", "profile"):
            assert inputs[field] is route_inputs[field] is routes[1][1][field]
        assert outcome.reasons == (() if poll == 1 else (status.REASON_POLICY_STALE,))

    listener, = listeners
    assert closes == [(listener, None)] and listener.fileno() == -1
    assert all(peer.fileno() == -1 for peer in peers)
    assert tuple(signal.getsignal(number) for number in checked._SIGNALS) == dispositions
    checked._assert_pair_closed(startup.pair)
    assert startup.resident.encoder._state == "closed"
    assert bundle.slots._active == bundle.slots._answer_active == 0
    for holder in (
        supply.search_store_custody, supply.answer_store_custody, supply.span_store_custody,
    ):
        assert holder.pair is None and not holder._reservation.locked()
    assert journey.world["collaborator"].starts == []
    assert journey.world["transport"].live_operations() == ()
