"""Checked serving keeps an editorial citation suggestion in original evidence."""

from hashlib import sha256
import json
import signal
import socket
import time

import pytest

from slaif_raggedized_helper import private_evidence_generation as generation

import test_evidence_original_support as originals
import test_private_online_serving_plan_answer as answer
from test_private_online_serving_plan_answer import (  # noqa: F401
    answer_plan,
    declaration,
    retained_proof_world,
    short_titled_product,
    support_world,
)
from test_private_online_serving_plan_principals import _observe, _request
from test_rerank_normal_composition import OWNER

checked = answer.checked
route_fixture = checked.answer_fixture
_EDITORIAL_TEXT = "Cite\nas E99."
_EDITORIAL_BYTES = _EDITORIAL_TEXT.encode("utf-8")
_SUGGESTED_LABEL = "E99"


@pytest.fixture
def source_text_plan(request, monkeypatch, citation_id):
    scenario = checked.gateway_fixture.loopback_scenario

    def provider_reply(server, *, answer_text):
        reply = json.loads(answer_text)
        reply["citations"] = [citation_id]
        return scenario(server, answer_text=json.dumps(reply))

    with monkeypatch.context() as setup:
        # The replacement has the fixture's original 12-character span.
        # Admission, extraction and the retained snapshot use these bytes.
        setup.setattr(originals, "DATA", _EDITORIAL_TEXT)
        setup.setattr(checked.gateway_fixture, "loopback_scenario", provider_reply)
        return request.getfixturevalue("answer_plan")


@pytest.mark.parametrize(
    "citation_id", ["E1", _SUGGESTED_LABEL], ids=["supported", "unregistered"],
)
def test_checked_source_text_keeps_its_literal_evidence(source_text_plan, citation_id, monkeypatch):
    fixture = source_text_plan
    startup_end = time.monotonic() + 28.0
    supply = answer._prepare(fixture, monkeypatch, startup_end)
    fixture.slots = supply.prepared.resources.slots
    inventory = supply.prepared.inventory
    startup = supply.prepared.resources.startup_resources.resources
    holders = (supply.search_store_custody, supply.answer_store_custody, supply.span_store_custody)
    collaborator, transport = fixture.retained["collaborator"], fixture.retained["transport"]
    answer.support._prefer_fixture_document(collaborator, transport, "Data Titre")
    prior_results = set(transport.results(OWNER))
    prior_starts = len(collaborator.starts)
    guarded = answer.support._guarded_observations(monkeypatch, fixture)

    question = route_fixture._answer_doc(history=[], product_version="1")
    request = _request(route_fixture.SUPPLIED, json.dumps(question).encode("utf-8"))
    dispositions = [signal.getsignal(number) for number in checked._SIGNALS]
    listeners, peers, connections, turns = [], [], [], []
    pairs, reads, calls, refusals = [], [], [], []

    bootstrap = checked.launch.process.pol.bootstrap_private_listener
    connect = checked.connection.serve_online_serving_connection
    serve_turn = checked.entry_fixture.turn.serve_private_serving_turn
    acquire = checked.stores.ExistingStorePair.acquire
    read_original = answer.support.support.verify_original_read
    generate = generation.generate_evidence_answer

    @_observe
    def observe_listener(*args):
        listener = bootstrap(*args)
        fixture.cleanup.callback(listener.close)
        listeners.append(listener)
        host, port = listener.getsockname()
        assert host == "127.0.0.1" and port > 0
        peer = fixture.cleanup.enter_context(socket.create_connection((host, port), 2))
        peers.append(peer)
        peer.sendall(request)
        return listener

    @_observe
    def observe_connection(stream, **kwargs):
        assert kwargs["owners"] is inventory.owners
        fixture.registry = kwargs["address_owner"]
        assert fixture.registry.remaining == 1
        connections.append((stream, kwargs["request_id"], kwargs["end"]))
        return connect(stream, **kwargs)

    @_observe
    def observe_turn(listener, **kwargs):
        outcome = serve_turn(listener, **kwargs)
        turns.append(outcome.connection.kind)
        signal.raise_signal(signal.SIGTERM)
        return outcome

    @_observe
    def observe_pair(pair, original_root, derived_root):
        if pairs:
            assert pair is supply.answer_store_custody.pair
            assert pair.end is connections[-1][2]
        pairs.append(pair)
        return acquire(pair, original_root, derived_root)

    @_observe
    def observe_read(store, revision, *, end):
        assert store is pairs[-1].original and end is pairs[-1].end
        raw = read_original(store, revision, end=end)
        reads.append((revision, raw))
        return raw

    def observe_generation(**kwargs):
        calls.append((kwargs["request_id"], kwargs["operation_end"], kwargs["pack"]))
        try:
            return generate(**kwargs)
        except generation.EvidenceCitationFailure as failure:
            refusals.append(failure.reason)
            raise

    monkeypatch.setattr(checked.launch.process.pol, "bootstrap_private_listener", observe_listener)
    monkeypatch.setattr(checked.connection, "serve_online_serving_connection", observe_connection)
    monkeypatch.setattr(checked.entry_fixture.turn, "serve_private_serving_turn", observe_turn)
    monkeypatch.setattr(checked.stores.ExistingStorePair, "acquire", observe_pair)
    monkeypatch.setattr(answer.support.support, "verify_original_read", observe_read)
    monkeypatch.setattr(generation, "generate_evidence_answer", observe_generation)

    assert answer.lifetime.run_and_release_serving_supply(supply) is (
        answer.lifetime.ServingSupplyLifetimeOutcome.CLEAN_STOP
    )
    assert turns == [checked.connection.KIND_COMPLETE]
    listener, = listeners
    peer, = peers
    (stream, request_id, operation_end), = connections
    assert listener.fileno() == stream.fileno() == -1
    assert [signal.getsignal(number) for number in checked._SIGNALS] == dispositions
    startup_pair, answer_pair = pairs
    assert startup_pair is startup.pair and startup_pair.end is startup_end
    assert answer_pair is not startup_pair and answer_pair.end is operation_end
    assert all(holder.pair is None and not holder._reservation.locked() for holder in holders)
    assert fixture.slots._active == fixture.slots._answer_active == 0
    assert fixture.slots._principals == {} and fixture.slots._live == set()
    for pair in pairs:
        checked._assert_pair_closed(pair)
    assert startup.resident.encoder._state == "closed"
    assert all(path.read_bytes() == data for path, data in fixture.checked_files.items())

    (admission, pin, query), = guarded.queries
    assert admission.end is operation_end and admission.request_id == request_id
    assert pin.state == "CLOSED" and admission.operation.admission.principal_id == (
        route_fixture.ANSWER_PRINCIPAL[0]
    )
    assert len(collaborator.starts) - prior_starts == 1
    assert set(transport.results(OWNER)) - prior_results == {request_id}
    assert transport.live_operations() == ()

    original, block = fixture.world["rev_a"], fixture.world["data_block"]
    assert query.stage.hits[0].hit.revision_id == original.revision_id
    assert reads == [(original, _EDITORIAL_BYTES)]
    assert original.source.sha256 == sha256(_EDITORIAL_BYTES).hexdigest()
    assert original.source.size == len(_EDITORIAL_BYTES)
    (generation_id, generation_end, pack), = calls
    assert generation_id == request_id and generation_end is operation_end
    association, = pack.allocate()
    evidence, = pack.excerpts
    assert association.short_id == "E1"
    assert evidence.excerpt_bytes == _EDITORIAL_BYTES and evidence.anchor == block.anchor
    assert fixture.evidence_counts == [(((_EDITORIAL_TEXT,),), len(_EDITORIAL_TEXT))]

    posted, = fixture.gateway_server.requests
    (rendered, _), = fixture.rendered
    assert posted.path == route_fixture.RESPONSES_PATH
    assert posted.headers["authorization"] == f"Bearer {answer._SUPPLIED_INPUT}"
    assert posted.body == rendered
    assert json.loads(posted.body) == {
        "model": checked.entry_fixture.ROUTE_MODEL,
        "instructions": generation.EVIDENCE_INSTRUCTIONS,
        "input": [{"type": "message", "role": "user", "content": [
            {"type": "input_text", "text": question["question"]},
            {"type": "input_text", "text": '[response_language] "sl"'},
            {"type": "input_text", "text": f'Evidence:\n[E1] version "1" {_EDITORIAL_TEXT}'},
        ]}],
        "max_output_tokens": answer._OUTPUT_RESERVE,
        "store": False,
    }

    if citation_id == _SUGGESTED_LABEL:
        assert refusals == ["unknown-id"]
        assert not guarded.registrations and fixture.registry.remaining == 1
        assert guarded.events == ["verified", "pin-closed", "slot-released"]
        assert checked.source_fixture._response(peer, 500) == {
            "request_id": request_id,
            "code": "route-internal",
            "message": "internal route failure",
        }
    else:
        assert not refusals
        assert guarded.events == ["verified", "pin-closed", "registered", "slot-released"]
        (registered_pack, registration, registered_id), = guarded.registrations
        assert registered_pack is pack and registered_id == request_id
        address, = registration.bindings
        assert fixture.registry.remaining == 0
        assert answer.support.addresses.read_source_address(
            fixture.registry, address.revision_id, address.span_id,
        ) is address
        response = checked.source_fixture._response(peer, 200)
        assert response["request_id"] == request_id and response["status"] == "answered"
        assert response["snapshot_id"] == inventory.snapshot_id
        assert response["answer"] == json.loads(route_fixture.ANSWERED_JSON)["answer"]
        citation, = response["citations"]
        assert citation["id"] == association.short_id
        assert citation["document_id"] == original.source.logical_id
        assert citation["document_revision"] == original.revision_id
        assert citation["product_version"] == original.source.version
        assert citation["source_path"] == answer.support.citation_registry.source_path(
            address.selector,
        )
        assert citation["source_spans"] == [
            {"block_id": block.block_id, "start": 0, "end": len(_EDITORIAL_TEXT)},
        ]
