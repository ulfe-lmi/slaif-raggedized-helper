"""Checked loopback search across a warmed worker change after current recheck."""

import json
import os
import time
from types import SimpleNamespace

from slaif_raggedized_helper import private_online_serving_current_recheck as current
from slaif_raggedized_helper import raw_snapshot_pin as pin
from slaif_raggedized_helper import rerank_local_transport as transport

import test_private_online_serving_plan_journey as plan
from test_private_online_serving_plan_continuity import _release_worker
from test_private_online_serving_plan_journey import (  # noqa: F401
    declaration,
    journey,
    search_owner_world,
    short_titled_product,
)
from test_rerank_local_transport import ControlledCollaborator

checked = plan.checked


def _checked_search(scenario, patches, worker, *, replace_worker=None):
    startup_end = time.monotonic() + 28.0
    supply = plan._prepare(scenario, patches, startup_end, [], {})
    assert type(supply) is plan.operator.PreparedServingOperatorSupply
    prepared = supply.prepared
    client = supply.startup_rerank.client
    scenario.cleanup.callback(client.close)
    holders = {name: getattr(supply, name) for name in (
        "search_store_custody", "answer_store_custody", "span_store_custody",
    )}
    fixture = SimpleNamespace(
        prepared=prepared, gateway=supply.startup_gateway, rerank=supply.startup_rerank,
        holders=holders, world=scenario.world, fx=scenario.fx, cleanup=scenario.cleanup,
    )
    state = checked._observe_launch(
        fixture, patches, [plan._scoped_search()],
        "ready" if replace_worker is None else "refused",
    )
    slots = prepared.resources.slots
    search_hold = supply.search_store_custody
    warmed = worker._listener_lifetime
    rechecks, exchanges, scoring, wire_heads = [], [], [], []
    search_pins = []
    recheck = current.recheck_serving_current
    acquire_pin = pin.PinOwner._acquire_admitted_online_route
    exchange, rerank, send_all = client._socket_exchange, client.rerank, client._send_all
    deliver = checked.connection.phrd.deliver_staged_http_response

    def observe_recheck(pins, **kwargs):
        (_, _, end), = state.accepted
        assert kwargs["end"] is end
        assert kwargs["composition"].client is client
        result = recheck(pins, **kwargs)
        rechecks.append(result)
        return result

    def observe_exchange(method, path, body, limit, end, **kwargs):
        status, reply = exchange(method, path, body, limit, end, **kwargs)
        exchanges.append((method, path, end, status, reply))
        return status, reply

    def observe_send(conn, payload, end):
        wire_heads.append(payload.split(b"\r\n\r\n", 1)[0].split(b"\r\n"))
        return send_all(conn, payload, end)

    def observe_pin(owner, *args, **kwargs):
        value = acquire_pin(owner, *args, **kwargs)
        search_pins.append((owner, owner.op.end))
        return value

    def observe_scoring(request, operation_end):
        (_, request_id, accepted_end), = state.accepted
        current_sample, = rechecks
        assert current_sample is True and len(exchanges) == 2
        assert not scoring and request.request_id == request_id
        assert operation_end is accepted_end and operation_end is not startup_end
        assert slots._active == 1 and search_hold.pair.end is operation_end
        assert search_hold._reservation.locked()
        (search_pin, pin_start_end), = search_pins
        assert search_pin.state == "ACTIVE" and search_pin.op.owner.fds
        assert pin_start_end is operation_end
        assert client._listener_lifetime == warmed
        scoring.append(request)
        # The real recheck has returned to the connection before bound scoring begins.
        if replace_worker is not None:
            replace_worker()
        assert time.monotonic() < operation_end
        return rerank(request, operation_end)

    def observe_delivery(staged, stream, **kwargs):
        assert slots._active == slots._answer_active == 0
        assert search_hold.pair is None and not search_hold._reservation.locked()
        checked._assert_pair_closed(state.pairs[-1])
        (search_pin, _), = search_pins
        assert search_pin.state == "CLOSED" and not search_pin.op.owner.fds
        return deliver(staged, stream, **kwargs)

    patches.setattr(current, "recheck_serving_current", observe_recheck)
    patches.setattr(pin.PinOwner, "_acquire_admitted_online_route", observe_pin)
    patches.setattr(client, "_socket_exchange", observe_exchange)
    patches.setattr(client, "_send_all", observe_send)
    patches.setattr(client, "rerank", observe_scoring)
    patches.setattr(checked.connection.phrd, "deliver_staged_http_response", observe_delivery)

    assert plan.lifetime.run_and_release_serving_supply(supply) is plan.Outcome.CLEAN_STOP
    checked._assert_cleanup(state, fixture)
    assert len(state.stop_checks) == len(state.leases) == 1
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in holders.values())
    resources = prepared.resources.startup_resources.resources
    startup_pair, search_pair = state.pairs
    (_, request_id, operation_end), = state.accepted
    assert startup_pair is resources.pair and startup_pair.end is startup_end
    assert resources.resident.encoder._state == "closed"
    for pair in state.pairs:
        checked._assert_pair_closed(pair)
    ((handoff, admitted_id), leaf), = state.inst["leaf_calls"]
    bound_end, = state.inst["binds"]
    assert handoff.end is leaf["end"] is search_pair.end is bound_end is operation_end
    assert admitted_id == request_id and leaf["fallback"] is None
    assert leaf["composition"].policy is None
    request, = scoring
    startup, sample, score = exchanges
    assert request.model_fingerprint == worker._model_fingerprint
    assert request.tokenizer_fingerprint == worker._tokenizer_fingerprint
    for observation, end in ((startup, startup_end), (sample, operation_end)):
        method, path, exchange_end, status, reply = observation
        assert (method, path, status) == ("GET", "/internal/v1/checked-readiness", 200)
        assert exchange_end <= end
        assert json.loads(reply) == {
            "status": "warmed", "listener_lifetime": warmed,
            "model_fingerprint": request.model_fingerprint,
            "tokenizer_fingerprint": request.tokenizer_fingerprint,
        }
    method, path, exchange_end, status, reply = score
    assert (method, path) == ("POST", "/internal/v1/checked-rerank")
    assert exchange_end <= operation_end
    readiness_line = b"GET /internal/v1/checked-readiness HTTP/1.1"
    assert [head[0] for head in wire_heads] == [
        readiness_line, readiness_line, b"POST /internal/v1/checked-rerank HTTP/1.1",
    ]
    assert b"Rerank-Lifetime: " + warmed.encode("ascii") in wire_heads[-1]
    peer, = state.inst["peers"]
    with peer:
        assert peer.getpeername()[0] == "127.0.0.1"
        if replace_worker is None:
            assert status == 200 and state.inst["events"].count("wire-stage") == 1
            plan._assert_search_response(scenario, state, request_id)
        else:
            assert (status, reply) == (503, b'{"error":"identity mismatch"}')
            assert "wire-stage" not in state.inst["events"]
            assert checked.search_fixture._read_wire(peer) == checked.search_fixture._refusal_wire(
                503, "profile-unavailable", "serving profile unavailable", request_id,
            )
    return client, request_id


def test_checked_search_refuses_worker_change_after_recheck(journey, monkeypatch):  # noqa: F811
    original = journey.world["transport"]
    original_scorer = journey.world["collaborator"]
    original_listener = original._listener
    original_lifetime = original._listener_lifetime
    socket_path = original.socket_path
    holder = {}
    replacement_scorer = ControlledCollaborator(holder)
    replacement = transport.RerankLocalTransport(
        socket_path.parent, os.getuid(), replacement_scorer,
        model_fingerprint=original._model_fingerprint,
        tokenizer_fingerprint=original._tokenizer_fingerprint, clock=time.monotonic,
    )
    holder["transport"] = replacement
    journey.cleanup.callback(replacement.close)
    admissions, replies = [], []
    admit, send = replacement._owner.admit, replacement._send

    def observe_admit(owner, request_id, budget):
        admissions.append(request_id)
        return admit(owner, request_id, budget)

    def observe_reply(conn, status, body, end):
        replies.append((status, body))
        return send(conn, status, body, end)

    def replace_worker():
        _release_worker(original, original_listener)
        replacement.open()
        assert replacement.warm() is True
        assert replacement.socket_path == socket_path
        assert replacement._listener is not original_listener
        assert replacement._listener_lifetime != original_lifetime

    monkeypatch.setattr(replacement._owner, "admit", observe_admit)
    monkeypatch.setattr(replacement, "_send", observe_reply)
    with monkeypatch.context() as refused:
        stale_client, refused_id = _checked_search(
            journey, refused, original, replace_worker=replace_worker,
        )
    assert replies == [(503, b'{"error":"identity mismatch"}')]
    assert admissions == original_scorer.starts == replacement_scorer.starts == []
    assert original_scorer.stop_calls == replacement_scorer.warm_calls == 1
    assert original.results(checked.OWNER) == replacement.results(checked.OWNER) == {}
    assert replacement.live_operations() == ()

    replacement_listener = replacement._listener
    with monkeypatch.context() as fresh:
        fresh_client, successful_id = _checked_search(journey, fresh, replacement)
    assert fresh_client is not stale_client
    assert stale_client._listener_lifetime == original_lifetime
    assert fresh_client._listener_lifetime == replacement._listener_lifetime
    assert successful_id != refused_id
    assert admissions == [successful_id]
    work, = replacement_scorer.starts
    assert work.wire.request_id == successful_id
    assert set(replacement.results(checked.OWNER)) == {successful_id}
    _release_worker(replacement, replacement_listener)
    assert replacement_scorer.stop_calls == 1
