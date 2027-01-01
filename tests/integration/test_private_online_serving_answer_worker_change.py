"""A checked loopback answer refuses a worker change after its current recheck."""

import json
import os
import signal
import socket
import time
from unittest.mock import Mock

from slaif_raggedized_helper import private_online_serving_current_recheck as current
from slaif_raggedized_helper import raw_snapshot_query as query
from slaif_raggedized_helper import rerank_local_transport as transport

import test_private_online_serving_plan_answer as answer
from test_private_online_serving_plan_answer import (  # noqa: F401
    answer_plan,
    declaration,
    retained_proof_world,
    short_titled_product,
    support_world,
)
from test_private_online_serving_plan_continuity import _release_worker

checked = answer.checked


def test_checked_answer_refuses_worker_change_after_current_recheck(
    answer_plan, monkeypatch,  # noqa: F811
):
    fixture = answer_plan
    startup_end = time.monotonic() + 28.0
    supply = answer._prepare(fixture, monkeypatch, startup_end)
    bundle = supply.prepared.resources
    slots = bundle.slots
    startup = bundle.startup_resources.resources
    holders = (supply.search_store_custody, supply.answer_store_custody, supply.span_store_custody)
    client = supply.startup_rerank.client
    original = fixture.retained["transport"]
    original_listener = original._listener
    original_collaborator = fixture.retained["collaborator"]
    socket_path = original.socket_path
    prior_starts = tuple(original_collaborator.starts)
    model_fingerprint = original._model_fingerprint
    tokenizer_fingerprint = original._tokenizer_fingerprint
    original_lifetime = original._listener_lifetime

    collaborator = Mock(spec_set=["warm", "stop", "start", "cancel"])
    replacement = transport.RerankLocalTransport(
        socket_path.parent, os.getuid(), collaborator,
        model_fingerprint=model_fingerprint,
        tokenizer_fingerprint=tokenizer_fingerprint,
        clock=time.monotonic,
    )
    fixture.cleanup.callback(replacement.close)
    admit = Mock(wraps=replacement._owner.admit)
    worker_send = Mock(wraps=replacement._send)
    monkeypatch.setattr(replacement._owner, "admit", admit)
    monkeypatch.setattr(replacement, "_send", worker_send)

    connections, peers, listeners, stops = [], [], [], []
    rechecks, exchanges, scoring, sockets, replacement_listeners = [], [], [], [], []
    bootstrap = checked.launch.process.pol.bootstrap_private_listener
    turn = checked.entry_fixture.turn.serve_private_serving_turn
    connect = checked.connection.serve_online_serving_connection
    recheck = current.recheck_serving_current
    bind = query._bind_retained_rerank_composition
    exchange, send, rerank = client._socket_exchange, client._send_all, client.rerank
    acquire = checked.stores.ExistingStorePair.acquire
    pairs = []
    readiness = Mock(wraps=client._readiness_fixed_end)
    search = Mock(wraps=query._search_retained_enriched)
    order_scores = Mock(wraps=query.ordering.join_reranked_results)
    addresses = checked.checked_fixture.addresses
    publish = Mock(wraps=addresses.register_answer_citations_guarded_at_end)
    delivery = Mock(wraps=checked.connection.phrd.deliver_staged_http_response)

    def serve_listener(*args):
        listener = bootstrap(*args)
        fixture.cleanup.callback(listener.close)
        listeners.append(listener)
        host, port = listener.getsockname()
        assert host == "127.0.0.1" and port > 0
        peer = fixture.cleanup.enter_context(socket.create_connection((host, port), 2))
        peers.append(peer)
        peer.sendall(checked.checked_fixture._question())
        return listener

    def serve_turn(listener, **kwargs):
        outcome = turn(listener, **kwargs)
        assert outcome.connection.kind == checked.connection.KIND_COMPLETE
        stops.append(outcome)
        signal.raise_signal(signal.SIGTERM)
        return outcome

    def serve_connection(stream, **kwargs):
        registry = kwargs["address_owner"]
        connections.append((stream, kwargs, registry.remaining, dict(registry._entries)))
        return connect(stream, **kwargs)

    def observe_acquire(pair, originals, derived):
        pairs.append(pair)
        return acquire(pair, originals, derived)

    def observe_recheck(pins, **kwargs):
        assert original.status == "warmed" and original._listener is original_listener
        result = recheck(pins, **kwargs)
        rechecks.append((kwargs["end"], result))
        return result

    def bind_then_observe_replacement(runtime, request_id, end):
        _, connection, _, _ = connections[0]
        assert runtime is connection["composition"] and runtime.client is client
        assert request_id == connection["request_id"] and end is connection["end"]
        assert slots._active == slots._answer_active == 1
        bound = bind(runtime, request_id, end)
        # Binding runs after the real current recheck and answer readiness gate return.
        (checked_end, accepted), = rechecks
        assert checked_end is end and accepted is True
        assert original.status == "warmed" and len(exchanges) == 2
        _release_worker(original, original_listener)
        replacement.open()
        assert replacement.warm() is True and replacement.status == "warmed"
        assert replacement.socket_path == socket_path
        assert replacement._listener is not original_listener
        replacement_listeners.append(replacement._listener)
        assert bound.client is client and bound.request_id == request_id
        return bound

    def observe_send(stream, payload, end):
        sockets.append((stream, payload, end))
        return send(stream, payload, end)

    def observe_exchange(method, path, body, limit, end, **kwargs):
        reply = exchange(method, path, body, limit, end, **kwargs)
        exchanges.append((method, path, end, reply))
        return reply

    def observe_rerank(request, end):
        assert slots._active == slots._answer_active == 1
        assert holders[1].pair.end is end and holders[1]._reservation.locked()
        assert search.call_args.args[3].state == "ACTIVE"
        assert replacement.status == "warmed"
        scoring.append((request, end))
        return rerank(request, end)

    monkeypatch.setattr(checked.launch.process.pol, "bootstrap_private_listener", serve_listener)
    monkeypatch.setattr(checked.entry_fixture.turn, "serve_private_serving_turn", serve_turn)
    monkeypatch.setattr(checked.connection, "serve_online_serving_connection", serve_connection)
    monkeypatch.setattr(checked.connection.phrd, "deliver_staged_http_response", delivery)
    monkeypatch.setattr(checked.stores.ExistingStorePair, "acquire", observe_acquire)
    monkeypatch.setattr(current, "recheck_serving_current", observe_recheck)
    monkeypatch.setattr(query, "_bind_retained_rerank_composition", bind_then_observe_replacement)
    monkeypatch.setattr(query, "_search_retained_enriched", search)
    monkeypatch.setattr(query.ordering, "join_reranked_results", order_scores)
    monkeypatch.setattr(addresses, "register_answer_citations_guarded_at_end", publish)
    monkeypatch.setattr(client, "_readiness_fixed_end", readiness)
    monkeypatch.setattr(client, "_socket_exchange", observe_exchange)
    monkeypatch.setattr(client, "_send_all", observe_send)
    monkeypatch.setattr(client, "rerank", observe_rerank)

    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)
    assert answer.lifetime.run_and_release_serving_supply(supply) is (
        answer.lifetime.ServingSupplyLifetimeOutcome.CLEAN_STOP
    )

    (accepted, call, remaining, entries), = connections
    request_id, operation_end = call["request_id"], call["end"]
    assert operation_end is not startup_end
    initial_call, current_call = readiness.call_args_list
    assert initial_call.args[0] is startup_end and current_call.args[0] is operation_end
    startup_get, request_get, score_post = exchanges
    for sample, cutoff in ((startup_get, startup_end), (request_get, operation_end)):
        method, path, exchange_end, (status, body) = sample
        assert (method, path, status) == ("GET", "/internal/v1/checked-readiness", 200)
        assert exchange_end <= cutoff
        assert json.loads(body) == {
            "status": "warmed",
            "model_fingerprint": model_fingerprint,
            "tokenizer_fingerprint": tokenizer_fingerprint,
            "listener_lifetime": original_lifetime,
        }
    assert original_lifetime != replacement._listener_lifetime
    (request, scored_end), = scoring
    assert request.request_id == request_id and scored_end is operation_end
    assert request.pairs
    method, path, exchange_end, reply = score_post
    assert (method, path, reply) == ("POST", "/internal/v1/checked-rerank",
                                     (503, b'{"error":"identity mismatch"}'))
    assert exchange_end <= operation_end
    assert len(sockets) == 3 and all(stream.fileno() == -1 for stream, _, _ in sockets)
    _, outbound, sent_end = sockets[-1]
    head, body = outbound.split(b"\r\n\r\n", 1)
    assert sent_end is exchange_end
    assert head.split(b"\r\n")[0] == b"POST /internal/v1/checked-rerank HTTP/1.1"
    assert b"Rerank-Lifetime: " + original_lifetime.encode("ascii") in head.split(b"\r\n")
    assert transport.decode_request(body) == request
    worker_send.assert_called_once()
    assert worker_send.call_args.args[1:3] == reply
    assert replacement.results(answer.OWNER) == {}
    admit.assert_not_called()
    order_scores.assert_not_called()
    assert tuple(original_collaborator.starts) == prior_starts
    assert collaborator.start.call_count == collaborator.cancel.call_count == 0
    replacement_listener, = replacement_listeners
    listener, = listeners
    peer, = peers
    _release_worker(replacement, replacement_listener)
    collaborator.warm.assert_called_once_with()
    collaborator.stop.assert_called_once_with()

    expected = checked.search_fixture._refusal_wire(
        503, "profile-unavailable", "serving profile unavailable", request_id,
    )
    assert checked.search_fixture._read_wire(peer) == expected
    delivery.assert_called_once()
    assert delivery.call_args.args[1] is accepted
    assert delivery.call_args.kwargs["end"] is operation_end
    assert listener.fileno() == accepted.fileno() == -1 and len(stops) == 1
    assert tuple(signal.getsignal(number) for number in checked._SIGNALS) == dispositions

    search.assert_called_once()
    assert search.call_args.kwargs["end"] is operation_end
    assert search.call_args.kwargs["rerank"].request_id == request_id
    pin = search.call_args.args[3]
    assert pin.state == "CLOSED" and not pin.op.owner.fds
    first_pair, answer_pair = pairs
    assert first_pair is startup.pair and first_pair.end is startup_end
    assert answer_pair.end is operation_end
    for pair in (first_pair, answer_pair):
        checked._assert_pair_closed(pair)
    assert startup.resident.encoder._state == "closed"
    assert slots._active == slots._answer_active == 0
    assert all(holder.pair is None and not holder._reservation.locked() for holder in holders)

    publish.assert_not_called()
    registry = call["address_owner"]
    assert registry.remaining == remaining == registry.capacity == 1
    assert registry._entries == entries == {}
    assert not (fixture.gateway_server.requests or fixture.evidence_counts or fixture.rendered)
