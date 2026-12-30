"""Checked loopback tests for the structural citation boundary of conversational history."""

import json
import signal
import time

import pytest

from slaif_raggedized_helper import private_evidence_generation as evidence
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.schema import CompletionOutcome

import test_private_online_serving_plan_answer as checked_plan
from test_private_online_serving_plan_answer import (  # noqa: F401
    answer_plan,
    declaration,
    retained_proof_world,
    short_titled_product,
    support_world,
)

checked = checked_plan.checked
support = checked_plan.support
answer_fixture = checked_plan.answer_fixture
_GENUINE_ID = "E1"
_HISTORY_ID = "E2"
_HISTORY = (("user", f"[{_HISTORY_ID}] The fictional atlas has a blue moon."),)


@pytest.fixture
def history_plan(request, monkeypatch, citation_id):
    real_loopback = checked.gateway_fixture.loopback_scenario

    def loopback(server, *, answer_text):
        result = json.loads(answer_text)
        assert result["citations"] == [_GENUINE_ID]
        result["citations"] = [citation_id]
        return real_loopback(server, answer_text=json.dumps(result))

    monkeypatch.setattr(checked.gateway_fixture, "loopback_scenario", loopback)
    fixture = request.getfixturevalue("answer_plan")
    supply = checked_plan._prepare(fixture, monkeypatch, time.monotonic() + 28.0)
    fixture.prepared = supply.prepared
    fixture.bundle = supply.prepared.resources
    fixture.slots = fixture.bundle.slots
    fixture.holders = {name: getattr(supply, name) for name in (
        "search_store_custody", "answer_store_custody", "span_store_custody",
    )}
    fixture.deps = {"span_store_custody": supply.span_store_custody}
    return fixture, supply


@pytest.mark.parametrize(("citation_id", "http_status"), [
    pytest.param(_HISTORY_ID, 500, id="history-only-citation"),
    pytest.param(_GENUINE_ID, 200, id="original-evidence-citation"),
])
def test_checked_plan_history_citation_boundary(
    history_plan, monkeypatch, citation_id, http_status,
):
    """The scripted answer checks citation membership and address binding only."""
    fixture, supply = history_plan
    retained = fixture.retained
    transport = retained["transport"]
    prior_results = set(transport.results(checked_plan.OWNER))
    support._prefer_fixture_document(retained["collaborator"], transport, "Data Titre")
    observed = support._guarded_observations(monkeypatch, fixture)
    question = answer_fixture.DOC
    body = json.dumps(answer_fixture._answer_doc(
        question=question, history=_HISTORY, product_version="1",
    )).encode()
    request = checked.entry_fixture._raw_head("POST", "/v1/answer", [
        (b"Host", b"synthetic-014"),
        (b"Authorization", b"Bearer " + answer_fixture.SUPPLIED),
        (b"Content-Length", str(len(body)).encode()),
    ]) + body

    turn = checked.entry_fixture.turn
    real_turn = turn.serve_private_serving_turn
    real_search = support.query._search_retained_rerank_data_fixed_end
    real_answer = evidence.generate_evidence_answer
    real_generate = GatewayGenerator.generate_guarded
    state = checked._observe_checked_answer_launch(fixture, monkeypatch, single_request=request)
    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)
    searches, packs, generations = [], [], []

    def serve(listener, **kwargs):
        outcome = real_turn(listener, **kwargs)
        assert outcome.connection.kind == checked.connection.KIND_COMPLETE
        with state.peers[-1] as peer:
            state.responses.append(checked.source_fixture._response(peer, http_status))
        signal.raise_signal(signal.SIGTERM)
        assert state.requested()
        state.stops.append(outcome)
        return outcome

    def search(originals, derived, root, owner, encoder, text, provider, *, end, **kwargs):
        handoff, = state.answers
        admission = handoff.route_admission
        assert text is admission.request.question and text == question
        assert admission.request.history == _HISTORY
        assert end is handoff.end is admission.end
        searches.append(end)
        return real_search(originals, derived, root, owner, encoder, text, provider,
                           end=end, **kwargs)

    def answer(**kwargs):
        packs.append((kwargs["pack"], kwargs["request_id"], kwargs["operation_end"]))
        return real_answer(**kwargs)

    def generate(generator, request, *, operation_end, **kwargs):
        result = real_generate(generator, request, operation_end=operation_end, **kwargs)
        generations.append((request, operation_end, result))
        return result

    monkeypatch.setattr(turn, "serve_private_serving_turn", serve)
    monkeypatch.setattr(support.query, "_search_retained_rerank_data_fixed_end", search)
    monkeypatch.setattr(evidence, "generate_evidence_answer", answer)
    monkeypatch.setattr(GatewayGenerator, "generate_guarded", generate)
    assert checked_plan.lifetime.run_and_release_serving_supply(supply) is (
        checked_plan.lifetime.ServingSupplyLifetimeOutcome.CLEAN_STOP
    )

    (stream, request_id, end), = state.connections
    search_end, = searches
    (admission, pin, query), = observed.queries
    assert search_end is end is admission.end and admission.request_id == request_id
    hit = query.stage.hits[0].hit
    assert hit.chunk_id == fixture.world["chunk_a"].chunk_id
    assert set(transport.results(checked_plan.OWNER)) - prior_results == {request_id}
    assert transport.live_operations() == ()
    assert pin.state == "CLOSED"

    original = fixture.world["rev_a"]
    block = fixture.world["data_block"]
    (pack, pack_request_id, pack_end), = packs
    (model_request, generation_end, result), = generations
    assert pack_request_id == model_request.request_id == result.request_id == request_id
    assert pack_end is generation_end is end
    assert result.outcome is CompletionOutcome.TERMINAL and result.attempts == 1
    expected_result = json.loads(answer_fixture.ANSWERED_JSON)
    assert json.loads(result.text) == {**expected_result, "citations": [citation_id]}
    excerpt, = pack.excerpts
    allocation, = pack.allocate()
    assert allocation.short_id == _GENUINE_ID
    assert excerpt.revision_id == original.revision_id == hit.revision_id
    assert excerpt.excerpt_bytes == block.text.encode() and excerpt.anchor == block.anchor
    assert state.reads == [(original.revision_id, end)]
    assert fixture.evidence_counts == [(((block.text,),), len(block.text))]

    posted, = fixture.gateway_server.requests
    (counted_body, _), = fixture.rendered
    assert posted.path == answer_fixture.RESPONSES_PATH and posted.body == counted_body
    document = json.loads(posted.body)
    assert document["instructions"] == evidence.EVIDENCE_INSTRUCTIONS_FOLLOWUP
    assert _HISTORY_ID not in document["instructions"]
    message, = document["input"]
    assert message["role"] == "user"
    assert message["content"] == [{"type": "input_text", "text": text} for text in (
        question, f"[history:user] {_HISTORY[0][1]}",
        '[response_language] "sl"', f'Evidence:\n[E1] version "1" {block.text}',
    )]
    assert _HISTORY_ID not in message["content"][-1]["text"]

    response, = state.responses
    if citation_id == _HISTORY_ID:
        assert response == {
            "request_id": request_id,
            "code": "route-internal",
            "message": "internal route failure",
        }
        assert not observed.registrations and not state.registry._entries
        assert state.registry.remaining == state.registry.capacity == 1
        assert observed.events == ["verified", "pin-closed", "slot-released"]
    else:
        assert response["request_id"] == request_id
        assert response["snapshot_id"] == pack.snapshot_id == fixture.prepared.inventory.snapshot_id
        assert response["status"] == "answered" and response["answer"] == expected_result["answer"]
        (registered_pack, registration, registered_id), = observed.registrations
        assert registered_pack is pack and registered_id == request_id
        address, = registration.bindings
        citation, = response["citations"]
        assert citation["id"] == _GENUINE_ID
        assert citation["document_id"] == original.source.logical_id
        assert citation["document_revision"] == address.revision_id == original.revision_id
        assert citation["product_version"] == original.source.version
        assert citation["source_spans"] == [
            {"block_id": block.block_id, "start": 0, "end": len(block.text)},
        ]
        assert address.selector == allocation.selector
        assert citation["source_path"] == support.citation_registry.source_path(address.selector)
        assert support.addresses.read_source_address(
            state.registry, address.revision_id, address.span_id,
        ) is address
        assert len(state.registry._entries) == 1 and state.registry.remaining == 0
        assert observed.events == ["verified", "pin-closed", "registered", "slot-released"]

    startup = fixture.bundle.startup_resources.resources
    startup_pair, answer_pair = state.pairs
    assert startup_pair is startup.pair and startup_pair.end is fixture.prepared.inventory.end
    assert answer_pair.end is end and startup_pair.end is not end
    delivered_end, = state.deliveries
    assert delivered_end is end and len(state.stops) == len(state.leases) == 1
    for pair in state.pairs:
        checked._assert_pair_closed(pair)
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in fixture.holders.values())
    assert fixture.slots._active == fixture.slots._answer_active == 0
    assert startup.resident.encoder._state == "closed"
    listener, = state.listeners
    peer, = state.peers
    assert state.listener_closes == [(listener, None)]
    assert listener.fileno() == stream.fileno() == peer.fileno() == -1
    assert tuple(signal.getsignal(number) for number in checked._SIGNALS) == dispositions
    assert all(path.read_bytes() == data for path, data in fixture.checked_files.items())
