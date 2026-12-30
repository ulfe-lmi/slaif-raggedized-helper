"""Checked private loopback search across synthetic local listener lifetimes."""

import json
import os
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_online_serving_rerank_attachment as attachment
from slaif_raggedized_helper import private_online_serving_slots as serving_slots
from slaif_raggedized_helper import rerank_local_transport as transport

import test_private_online_serving_plan_journey as plan
from test_private_online_serving_plan_journey import (  # noqa: F401
    declaration,
    journey,
    search_owner_world,
    short_titled_product,
)
from test_private_online_serving_rerank_attachment import (  # noqa: F401
    approved_attachment,
)

checked = plan.checked


def _unexpected(*args, **kwargs):
    pytest.fail("the continuity fixture reached a dormant operation")


def _release_worker(worker, listener):
    assert worker.close() is True
    assert listener.fileno() == -1
    assert worker.owned_threads == 0
    assert worker.live_operations() == ()
    assert not worker.socket_path.exists()


def test_attachment_listener_continuity_requires_an_exact_bool(
    approved_attachment, monkeypatch,  # noqa: F811
):
    monkeypatch.setattr(transport, "_validate_private_root", _unexpected)
    monkeypatch.setattr(transport.RerankLocalClient, "_socket_exchange", _unexpected)
    for supplied in (None, 0, 1, "true"):
        with pytest.raises(attachment.ServingRerankAttachmentError) as caught:
            attachment.prepare_serving_rerank_attachment(
                **approved_attachment, require_listener_continuity=supplied,
            )
        assert caught.value.args == ("private serving rerank attachment refused",)


@pytest.mark.parametrize("case", ["warmed-replacement", "healthy-scored"])
def test_checked_plan_requires_listener_continuity(journey, monkeypatch, case):  # noqa: F811
    startup_end = time.monotonic() + 28.0
    with monkeypatch.context() as preparation:
        preparation.setattr(transport.RerankLocalClient, "_socket_exchange", _unexpected)
        supply = plan._prepare(journey, preparation, startup_end, [], {})
    assert type(supply) is plan.operator.PreparedServingOperatorSupply
    client = supply.startup_rerank.client
    journey.cleanup.callback(client.close)
    prepared = supply.prepared
    assert prepared.inventory.end is prepared.resources.prepared.startup_end is startup_end
    holders = {name: getattr(supply, name) for name in (
        "search_store_custody", "answer_store_custody", "span_store_custody",
    )}
    fixture = SimpleNamespace(
        prepared=prepared, gateway=supply.startup_gateway, rerank=supply.startup_rerank,
        holders=holders, world=journey.world, fx=journey.fx, cleanup=journey.cleanup,
    )
    health, ready = checked._status_requests()
    search = plan._scoped_search()
    requests = [ready, search, ready, health] if case == "warmed-replacement" else [search]
    observed_case = "refused" if case == "warmed-replacement" else "ready"
    state = checked._observe_launch(fixture, monkeypatch, requests, observed_case)
    public_responses = []
    deliver = checked.connection.phrd.deliver_staged_http_response

    def observe_delivery(staged, stream, *, end, send_chunk_bytes):
        public_responses.append(staged.head + staged.body)
        return deliver(staged, stream, end=end, send_chunk_bytes=send_chunk_bytes)

    monkeypatch.setattr(checked.connection.phrd, "deliver_staged_http_response", observe_delivery)

    original = journey.world["transport"]
    original_listener = original._listener
    socket_path = original.socket_path
    expected_worker = journey.world["prepared"].worker
    readiness_ends, scoring_ends, readiness_replies, wire_heads = [], [], [], []
    read_fixed, rerank = client._readiness_fixed_end, client.rerank
    exchange, send_all = client._socket_exchange, client._send_all

    def observe_readiness(end):
        readiness_ends.append(end)
        return read_fixed(end)

    def observe_scoring(request, operation_end):
        scoring_ends.append(operation_end)
        return rerank(request, operation_end)

    def observe_exchange(method, path, body, limit, end, **kwargs):
        status, reply = exchange(method, path, body, limit, end, **kwargs)
        if method == "GET":
            assert status == 200
            readiness_replies.append(json.loads(reply))
        return status, reply

    def observe_send(conn, payload, end):
        head = payload.split(b"\r\n\r\n", 1)[0].split(b"\r\n")
        wire_heads.append(head)
        return send_all(conn, payload, end)

    monkeypatch.setattr(client, "_readiness_fixed_end", observe_readiness)
    monkeypatch.setattr(client, "rerank", observe_scoring)
    monkeypatch.setattr(client, "_socket_exchange", observe_exchange)
    monkeypatch.setattr(client, "_send_all", observe_send)

    replacements, replacement_calls = [], []
    if case == "warmed-replacement":
        turn = checked.entry_fixture.turn.serve_private_serving_turn

        def replace_worker():
            _release_worker(original, original_listener)
            collaborator = SimpleNamespace(
                warm=lambda: replacement_calls.append("warm"),
                stop=lambda: replacement_calls.append("stop"),
                start=_unexpected, cancel=_unexpected,
            )
            replacement = transport.RerankLocalTransport(
                socket_path.parent, os.getuid(), collaborator,
                model_fingerprint=expected_worker.model_fingerprint,
                tokenizer_fingerprint=expected_worker.tokenizer_fingerprint,
                clock=time.monotonic,
            )
            journey.cleanup.callback(replacement.close)
            replacement.open()
            assert replacement.warm() is True
            assert replacement.socket_path == socket_path
            assert replacement._listener is not original_listener
            monkeypatch.setattr(replacement._owner, "admit", _unexpected)
            replacements.append((replacement, replacement._listener))

        def turn_with_replacement(listener, **kwargs):
            outcome = turn(listener, **kwargs)
            if len(state.accepted) == 1:
                # The initial ready response has been sent. The query's own
                # current observation will see the same path under a new listener.
                replace_worker()
            return outcome

        monkeypatch.setattr(checked.entry_fixture.turn, "serve_private_serving_turn",
                            turn_with_replacement)
        monkeypatch.setattr(serving_slots, "admit_serving_operation", _unexpected)
        monkeypatch.setattr(type(prepared.resources.slots), "_enter", _unexpected)

    assert plan.lifetime.run_and_release_serving_supply(supply) is plan.Outcome.CLEAN_STOP
    checked._assert_cleanup(state, fixture)
    assert len(state.stop_checks) == len(state.leases) == 1
    resources = prepared.resources.startup_resources.resources
    assert state.pairs[0] is resources.pair and resources.pair.end is startup_end
    for pair in state.pairs:
        checked._assert_pair_closed(pair)
    assert resources.resident.encoder._state == "closed"
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in holders.values())
    slots = prepared.resources.slots
    assert slots._active == slots._answer_active == 0
    assert state.inst["process_kwargs"]["composition"].client is client

    read_request = b"GET /internal/v1/checked-readiness HTTP/1.1"
    assert readiness_ends[0] is startup_end
    first_lifetime = readiness_replies[0]["listener_lifetime"]
    for reply in readiness_replies:
        assert (reply["status"], reply["model_fingerprint"], reply["tokenizer_fingerprint"]) == (
            "warmed", expected_worker.model_fingerprint, expected_worker.tokenizer_fingerprint,
        )
    assert len(public_responses) == len(requests)
    for response in public_responses:
        assert b"listener_lifetime" not in response and b"rerank-lifetime" not in response.lower()
        assert all(reply["listener_lifetime"].encode("ascii") not in response
                   for reply in readiness_replies)

    if case == "warmed-replacement":
        (replacement, replacement_listener), = replacements
        _release_worker(replacement, replacement_listener)
        assert replacement_calls == ["warm", "stop"]
        assert journey.world["collaborator"].starts == []
        assert journey.world["collaborator"].stop_calls == 1
        replacement_lifetime = readiness_replies[-1]["listener_lifetime"]
        assert first_lifetime != replacement_lifetime
        assert [reply["listener_lifetime"] for reply in readiness_replies] == [
            first_lifetime, first_lifetime, replacement_lifetime, replacement_lifetime,
        ]
        assert [head[0] for head in wire_heads] == [read_request] * 4
        assert scoring_ends == state.inst["binds"] == []
        assert state.pairs == [resources.pair]
        assert len(state.accepted) == 4
        assert len(readiness_ends) == 4
        for observed, (_, _, accepted) in zip(readiness_ends[1:], state.accepted[:3], strict=True):
            assert observed is accepted and observed is not startup_end
        ((handoff, request_id), leaf), = state.inst["leaf_calls"]
        assert handoff.end is leaf["end"] is state.accepted[1][2]
        assert request_id == state.accepted[1][1]
        expected = checked.search_fixture._refusal_wire(
            503, "profile-unavailable", "serving profile unavailable", request_id,
        )
        for peer, response in zip(state.inst["peers"], (
            _status_wire(200, b"ready"), expected, _status_wire(503, b"unavailable"),
            _status_wire(200, b"alive"),
        ), strict=True):
            assert checked.search_fixture._read_wire(peer) == response
    else:
        (_, request_id, operation_end), = state.accepted
        assert len(readiness_ends) == 2 and readiness_ends[1] is operation_end
        assert scoring_ends == [operation_end] and scoring_ends[0] is operation_end
        assert [head[0] for head in wire_heads] == [
            read_request, read_request, b"POST /internal/v1/checked-rerank HTTP/1.1",
        ]
        assert b"Rerank-Lifetime: " + first_lifetime.encode("ascii") in wire_heads[-1]
        plan._assert_search_response(journey, state, request_id)
        work, = journey.world["collaborator"].starts
        assert work.wire.request_id == request_id
        _release_worker(original, original_listener)
        assert journey.world["collaborator"].stop_calls == 1


def _status_wire(status, body):
    return checked.entry_fixture._head_bytes(
        status, checked.search_fixture.hpr.CONTENT_STATUS, len(body),
    ), body
