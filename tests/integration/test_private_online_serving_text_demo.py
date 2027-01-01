"""A visible synthetic answer and original-source walkthrough over loopback."""

import json
import signal
import socket

import pytest

import test_private_online_serving_launch as checked
from test_private_online_serving_launch import (  # noqa: F401
    checked_answer_launch,
    declaration,
    retained_proof_world,
    support_world,
)

_QUESTION = "What word appears on the second line of Data Titre?"
_ANSWER = "The second line reads vrstica."


@pytest.mark.parametrize(
    "checked_answer_launch",
    [json.dumps({"status": "answered", "answer": _ANSWER, "citations": ["E1"]})],
    indirect=True,
    ids=["synthetic"],
)
def test_text_demo(checked_answer_launch, monkeypatch):  # noqa: F811
    fixture = checked_answer_launch
    answer_fixture = checked.answer_fixture
    sources = checked.source_fixture
    journey = sources.journey
    support = checked.checked_fixture
    world = fixture.world
    original = world["rev_a"]
    block = world["data_block"]
    support._prefer_fixture_document(
        fixture.retained["collaborator"], fixture.retained["transport"], original.source.title,
    )
    request = answer_fixture._answer_doc(
        question=_QUESTION, history=[], response_language="en", product_version="1",
    )
    body = json.dumps(request).encode()
    answer_request = checked.entry_fixture._raw_head("POST", "/v1/answer", [
        (b"Host", b"synthetic-014"),
        (b"Authorization", b"Bearer " + answer_fixture.SUPPLIED),
        (b"Content-Length", str(len(body)).encode()),
    ]) + body

    turns = []
    real_turn = checked.entry_fixture.turn.serve_private_serving_turn
    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)

    def serve_demo_turn(listener, **kwargs):
        address = listener.getsockname()
        assert address[0] == "127.0.0.1"
        if not turns:
            wire = answer_request
        else:
            assert len(turns) == 1
            citation, = turns[0][2]["citations"]
            wire = journey._get(citation["source_path"], journey.SOURCE_SUPPLIED)
        with socket.create_connection(address, timeout=2) as peer:
            peer.sendall(wire)
            outcome = real_turn(listener, **kwargs)
            assert outcome.connection.kind == checked.connection.KIND_COMPLETE
            response = sources._response(peer, 200)
        turns.append((listener, peer, response))
        if len(turns) == 2:
            signal.raise_signal(signal.SIGTERM)
        return outcome

    monkeypatch.setattr(checked.entry_fixture.turn, "serve_private_serving_turn", serve_demo_turn)
    result = checked.launch.run_private_serving_launch(
        fixture.prepared, startup_gateway=fixture.gateway, startup_rerank=fixture.rerank,
        count=1, budget=10_000, count_sequence=answer_fixture._character_count,
        output_reserve=16, deadline_seconds=20.0, **fixture.holders,
    )

    (listener, answer_peer, answer), (source_listener, source_peer, source) = turns
    assert (result.kind, result.reason) == (checked.launch.process.KIND_STOPPED, None)
    assert source_listener is listener
    assert listener.fileno() == answer_peer.fileno() == source_peer.fileno() == -1
    assert tuple(signal.getsignal(number) for number in checked._SIGNALS) == dispositions
    assert fixture.slots._active == fixture.slots._answer_active == 0
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in fixture.holders.values())
    assert fixture.bundle.startup_resources.resources.resident.encoder._state == "closed"

    assert answer["status"] == "answered" and answer["answer"] == _ANSWER
    citation, = answer["citations"]
    assert citation["id"] == "E1"
    assert citation["title"] == original.source.title
    assert citation["product_version"] == original.source.version
    assert source["snapshot_id"] == answer["snapshot_id"] == fixture.prepared.inventory.snapshot_id
    assert source["document_id"] == citation["document_id"] == original.source.logical_id
    assert source["revision_id"] == citation["document_revision"] == original.revision_id
    span, = citation["source_spans"]
    assert span == {"block_id": block.block_id, "start": 0, "end": len(block.text)}
    assert source["source_span"] == {**span, "anchor": block.anchor}
    assert source["excerpt"] == block.text and source["excerpt"].encode() == world["raw_a"]
    assert source["excerpt"].splitlines()[1] == "vrstica"

    gateway_request, = fixture.gateway_server.requests
    assert gateway_request.path == answer_fixture.RESPONSES_PATH
    user_message, = (message for message in json.loads(gateway_request.body)["input"]
                     if message["role"] == "user")
    assert user_message["content"][0]["text"] == request["question"]
    assert support._rendered_evidence(fixture.gateway_server) == (
        f'Evidence:\n[{citation["id"]}] version "{citation["product_version"]}" {source["excerpt"]}'
    )

    print(
        "\nSynthetic text demo (simulated Gateway, encoder and reranker)\n"
        f'Question: {request["question"]}\n'
        f'Answer: {answer["answer"]}\n'
        f'Citation: {citation["id"]}\n'
        f'Document: {citation["title"]} (version {citation["product_version"]})\n'
        f'Literal source:\n{source["excerpt"]}\n'
        "Shutdown: confirmed"
    )
