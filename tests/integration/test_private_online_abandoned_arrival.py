"""A truncated queued loopback request leaves the checked serving plan usable."""

import signal
import socket
import time

from slaif_raggedized_helper import private_online_route_admission as route_admission
from slaif_raggedized_helper import private_online_serving_turn as turn
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.query_embedding import ResidentQueryEncoder

import test_private_online_serving_plan_answer as plan
from test_private_online_serving_plan_answer import (  # noqa: F401
    answer_plan,
    declaration,
    retained_proof_world,
    short_titled_product,
    support_world,
)
from test_private_online_serving_plan_principals import _observe
from test_rerank_normal_composition import OWNER


def test_checked_abandoned_arrival_allows_later_citation_read(
    answer_plan, monkeypatch,  # noqa: F811
):
    fixture = answer_plan
    checked = plan.checked
    startup_end = time.monotonic() + 28.0
    supply = plan._prepare(fixture, monkeypatch, startup_end)
    fixture.prepared = supply.prepared
    fixture.bundle = supply.prepared.resources
    fixture.slots = fixture.bundle.slots
    fixture.holders = {name: getattr(supply, name) for name in (
        "search_store_custody", "answer_store_custody", "span_store_custody",
    )}
    fixture.deps = {"span_store_custody": supply.span_store_custody}
    startup = fixture.bundle.startup_resources.resources
    transport = fixture.retained["transport"]
    collaborator = fixture.retained["collaborator"]
    plan.support._prefer_fixture_document(collaborator, transport, "Data Titre")
    prior_results, prior_starts = set(transport.results(OWNER)), len(collaborator.starts)
    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)

    full_request = plan.support._question()
    head, separator, body = full_request.partition(b"\r\n\r\n")
    assert separator and len(body) > 1
    truncated = head + separator + body[:-1]

    real_turn = turn.serve_private_serving_turn
    guarded = plan.support._guarded_observations(monkeypatch, fixture)
    state = checked._observe_checked_answer_launch(
        fixture, monkeypatch, single_request=full_request)
    historical = turn.conn.pssp.psor.hiso
    read_response = checked.source_fixture._response
    real_admit = route_admission._admit_online_operation_fixed_end
    real_encode = ResidentQueryEncoder._encode_expected_identity_admitted
    real_post = GatewayTransport.post_json
    real_source = historical._admit_owned_historical_source
    checked_connection = turn.conn.serve_online_serving_connection

    query_admissions, encodes, source_admissions = [], [], []
    turns, arrivals, posts = [], [], []
    citation = None
    original_registry = None

    def send(listener, request, *, end_input=False):
        peer = fixture.cleanup.enter_context(socket.create_connection(listener.getsockname(), 2))
        peer.sendall(request)
        if end_input:
            peer.shutdown(socket.SHUT_WR)
        state.peers.append(peer)

    @_observe
    def observe_connection(peer, **kwargs):
        assert len(state.peers) == len(state.connections) + 1
        assert peer.getpeername() == state.peers[-1].getsockname()
        assert not fixture.slots._live
        return checked_connection(peer, **kwargs)

    def observe_admit(*args, **kwargs):
        query_admissions.append(state.connections[-1][1])
        return real_admit(*args, **kwargs)

    def observe_encode(encoder, text, expected, admission):
        encodes.append(admission)
        return real_encode(encoder, text, expected, admission)

    @_observe
    def observe_post(transport, path, body, *, deadline):
        assert not posts
        first_id = state.connections[0][1]
        assert len(state.connections) == len(state.peers) == 1
        assert fixture.slots._active == fixture.slots._answer_active == 1
        send(state.listeners[0], truncated, end_input=True)
        arrivals.append(first_id)
        posts.append((first_id, path, body))
        return real_post(transport, path, body, deadline=deadline)

    @_observe
    def observe_source(*args, **kwargs):
        admission, authorization = real_source(*args, **kwargs)
        _, request_id, end = state.connections[-1]
        assert kwargs["end"] is authorization._end is end
        assert authorization.selection.generation == 2
        source_admissions.append(request_id)
        return admission, authorization

    @_observe
    def observe_turn(listener, **kwargs):
        nonlocal citation, original_registry
        index = len(turns)
        assert index < 3 and not state.requested()
        outcome = real_turn(listener, **kwargs)
        stream, request_id, cutoff = state.connections[index]
        assert stream.fileno() == -1 and time.monotonic() < cutoff
        assert outcome.kind == turn.KIND_SERVED
        assert outcome.connection.kind == turn.conn.KIND_COMPLETE
        assert not fixture.slots._live
        response = read_response(state.peers[index], (200, 400, 200)[index])
        assert response["request_id"] == request_id
        turns.append(request_id)
        if index == 0:
            assert response["status"] == "answered"
            citation, = response["citations"]
            original_registry = dict(state.registry._entries)
            assert len(state.peers) == 2 and arrivals == [request_id]
        elif index == 1:
            assert response == {
                "request_id": request_id, "code": "body-incomplete",
                "message": "request body invalid",
            }
            assert query_admissions == [turns[0]] and len(encodes) == 1
            assert len(state.pairs) == 2 and source_admissions == []
            assert len(guarded.registrations) == 1 and state.registry._entries == original_registry
            plan.answer_fixture._publish_selection(fixture.policy_root, 2, fixture.policy_payload)
            journey = checked.source_fixture.journey
            send(listener, journey._get(citation["source_path"], journey.SOURCE_SUPPLIED))
        else:
            assert response["revision_id"] == citation["document_revision"]
            span, = citation["source_spans"]
            block = fixture.world["data_block"]
            assert response["source_span"] == {**span, "anchor": block.anchor}
            assert response["excerpt"] == block.text
            signal.raise_signal(signal.SIGTERM)
            assert state.requested()
        return outcome

    monkeypatch.setattr(turn, "serve_private_serving_turn", observe_turn)
    monkeypatch.setattr(turn.conn, "serve_online_serving_connection", observe_connection)
    monkeypatch.setattr(route_admission, "_admit_online_operation_fixed_end", observe_admit)
    monkeypatch.setattr(ResidentQueryEncoder, "_encode_expected_identity_admitted", observe_encode)
    monkeypatch.setattr(GatewayTransport, "post_json", observe_post)
    monkeypatch.setattr(historical, "_admit_owned_historical_source", observe_source)

    assert plan.lifetime.run_and_release_serving_supply(supply) is (
        plan.lifetime.ServingSupplyLifetimeOutcome.CLEAN_STOP
    )
    first, abandoned, later = turns
    assert len({first, abandoned, later}) == 3
    assert query_admissions == [first] and source_admissions == [later]
    assert [request_id for _, request_id, _ in state.connections] == turns
    first_end, abandoned_end, later_end = [end for _, _, end in state.connections]
    assert startup_end < first_end < abandoned_end < later_end
    assert state.deliveries == [first_end, abandoned_end, later_end]
    (admission, pin, _), = guarded.queries
    assert admission.end is first_end and encodes == [admission.operation.admission]
    assert pin.state == "CLOSED"
    assert guarded.events == ["verified", "pin-closed", "registered", "slot-released"]
    assert state.registry._entries == original_registry
    assert [start.wire.request_id for start in collaborator.starts[prior_starts:]] == [first]
    assert set(transport.results(OWNER)) - prior_results == {first}
    assert transport.live_operations() == ()
    provider_request, = fixture.gateway_server.requests
    assert posts == [(first, provider_request.path, provider_request.body)]
    assert len(fixture.rendered) == len(fixture.evidence_counts) == 1
    assert [pair.end for pair in state.pairs] == [startup_end, first_end, later_end]
    for pair in state.pairs:
        checked._assert_pair_closed(pair)
    listener, = state.listeners
    assert state.listener_closes == [(listener, None)] and listener.fileno() == -1
    assert not (fixture.slots._live or fixture.slots._principals or fixture.slots._answer_active)
    assert fixture.slots._active == 0
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in fixture.holders.values())
    assert startup.resident.encoder._state == "closed"
    assert tuple(signal.getsignal(number) for number in checked._SIGNALS) == dispositions
