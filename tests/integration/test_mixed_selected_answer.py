"""Checked answer and citation reopen over the selected mixed corpus."""

import json
import signal
import socket
import time

import pytest

from slaif_raggedized_helper import private_online_serving_plan_run as plan_run
from slaif_raggedized_helper.private_online_serving_encoder_warmup import ServingEncoderWarmup
from slaif_raggedized_helper.provenance_records import SourceFragment
from slaif_raggedized_helper.rerank_local_transport import RerankLocalClient
from test_mixed_selected_search import QUESTION
from test_mixed_selected_search import (  # noqa: F401 - shared plan and its dependencies
    cpu_query_activity,
    declaration,
    mixed_corpus,
    mixed_plan,
    pdf_stores,
    restore_owned_directories,
)
import test_private_online_serving_native_page as native

ANSWER = "Synthetic mixed-corpus answer."


@pytest.fixture(autouse=True)
def mixed_answer_setup(monkeypatch):
    install = native.answer_fixture._install_policy
    build_plan = native._native_plan

    def install_policy(base, name, principals, documents):
        answer_readers = [
            (principal, verifier, native.answer_fixture.FULL_OPERATIONS, corpora, versions, labels)
            for principal, verifier, _, corpora, versions, labels in principals
        ]
        return install(base, name, answer_readers, documents)

    def answer_plan(snapshot, stores, operator, server, tmp_path, patcher, scripted_answer):
        question, _, citation_id = scripted_answer
        return build_plan(
            snapshot, stores, operator, server, tmp_path, patcher, (question, ANSWER, citation_id),
        )

    monkeypatch.setattr(native.answer_fixture, "_install_policy", install_policy)
    monkeypatch.setattr(native, "_native_plan", answer_plan)


def _literal_spans(doc):
    blocks = {block.block_id: block for block in doc.bundle.blocks}
    spans = []
    for fragment in doc.target.fragments:
        if isinstance(fragment, SourceFragment):
            block = blocks[fragment.block_id]
            spans.append((fragment, block, block.text[fragment.start:fragment.end]))
    return spans


def test_checked_mixed_selected_answer(mixed_plan, tmp_path, monkeypatch):  # noqa: F811
    fixture, corpus, _, references, documents, supplied, activity = mixed_plan
    doc, other = (corpus.documents[reference.bundle_id] for reference in references)
    assert doc in documents and other in documents
    scope, other_scope = doc.bundle.scope, other.bundle.scope
    assert scope.corpus != other_scope.corpus
    revision = doc.bundle.revision
    selected = fixture.snapshot["held"]
    checked = native.checked
    native._producer_guards(monkeypatch)
    bootstrap = native.launch.process.pol.bootstrap_private_listener
    turn = checked.entry_fixture.turn.serve_private_serving_turn
    connection = checked.connection.serve_online_serving_connection
    acquire = checked.stores.ExistingStorePair.acquire
    historical = checked.connection.pssp.psor.hiso
    admit_span = historical._admit_owned_historical_source
    open_span = historical._open_owned_historical_source_span
    source_pin = historical.pin.SourceOnlyPinOwner
    acquire_source_pin = source_pin._acquire_admitted_historical_source
    read_original = native.source_evidence.verify_original_read
    serve = plan_run.lifetime.run_serving_operator_supply
    rerank = RerankLocalClient.rerank
    listeners, streams, pairs, reads, supplies, dispatch_ends, responses, errors = (
        [], [], [], [], [], [], [], [],
    )

    admitted_spans, opened_spans, pin_failures, reopen_statuses = [], [], [], []

    body = json.dumps(native.answer_fixture._answer_doc(
        question=QUESTION, product_version=scope.version, history=[], response_language="en",
    )).encode()
    answer_request = checked.entry_fixture._raw_head("POST", "/v1/answer", [
        (b"Host", b"synthetic-mixed"),
        (b"Authorization", b"Bearer " + supplied[scope.corpus]),
        (b"Content-Length", str(len(body)).encode()),
    ]) + body
    peer = None

    def send(listener, request):
        nonlocal peer
        peer = fixture.cleanup.enter_context(
            socket.create_connection(listener.getsockname(), timeout=2),
        )
        peer.sendall(request)

    def observe_listener(*args):
        listener = bootstrap(*args)
        fixture.cleanup.callback(listener.close)
        listeners.append(listener)
        send(listener, answer_request)
        return listener

    def observe_connection(stream, **kwargs):
        streams.append((stream, kwargs["request_id"], kwargs["end"]))
        return connection(stream, **kwargs)

    def observe_pair(pair, *args):
        pairs.append(pair)
        return acquire(pair, *args)

    def observe_admit_span(*args, **kwargs):
        result = admit_span(*args, **kwargs)
        admitted_spans.append(kwargs["end"])
        return result

    def observe_open_span(*args, **kwargs):
        result = open_span(*args, **kwargs)
        opened_spans.append(result)
        return result

    def observe_source_pin(owner, admission, *args, **kwargs):
        try:
            return acquire_source_pin(owner, admission, *args, **kwargs)
        except Exception as error:
            pin_failures.append((type(error).__name__, admission.authorization.operations))
            raise

    def observe_read(originals, source_revision, *, end):
        raw = read_original(originals, source_revision, end=end)
        reads.append((source_revision, raw, end))
        return raw

    def observe_supply(supply):
        supplies.append(supply)
        return serve(supply)

    def observe_rerank(client, request, operation_end=None):
        dispatch_ends.append(operation_end)
        return rerank(client, request, operation_end)

    def model_activity():
        return (
            len(activity.encodes), len(fixture.collaborator.starts),
            len(fixture.evidence_calls), len(fixture.gateway_calls), len(fixture.gateway.requests),
        )

    after_answer = None

    def observe_turn(listener, **kwargs):
        nonlocal after_answer
        try:
            result = turn(listener, **kwargs)
            assert result.connection.kind == checked.connection.KIND_COMPLETE
            index = len(responses)
            if index == 1:
                # The positive status is checked after the cross-scope turn and retirement.
                head, body = checked.entry_fixture._read_all(peer).split(b"\r\n\r\n", 1)
                status = int(head.split(b" ", 2)[1])
                expected_head = checked.entry_fixture._head_bytes(
                    status, checked.entry_fixture.hpr.CONTENT_JSON, len(body),
                )
                assert head + b"\r\n\r\n" == expected_head
                reopen_statuses.append(status)
                response = json.loads(body)
            else:
                response = checked.source_fixture._response(peer, 200 if index == 0 else 404)
            responses.append(response)
            if index == 0:
                assert response["status"] == "answered", response
                after_answer = model_activity()
                citation, = response["citations"]
                send(listener, checked.source_fixture.journey._get(
                    citation["source_path"], supplied[scope.corpus],
                ))
            elif index == 1:
                assert model_activity() == after_answer
                citation, = responses[0]["citations"]
                send(listener, checked.source_fixture.journey._get(
                    citation["source_path"], supplied[other_scope.corpus],
                ))
            else:
                assert model_activity() == after_answer
                signal.raise_signal(signal.SIGTERM)
            return result
        except Exception as error:
            errors.append(error)
            raise

    monkeypatch.setattr(native.launch.process.pol, "bootstrap_private_listener", observe_listener)
    monkeypatch.setattr(checked.connection, "serve_online_serving_connection", observe_connection)
    monkeypatch.setattr(checked.entry_fixture.turn, "serve_private_serving_turn", observe_turn)
    monkeypatch.setattr(checked.stores.ExistingStorePair, "acquire", observe_pair)
    monkeypatch.setattr(historical, "_admit_owned_historical_source", observe_admit_span)
    monkeypatch.setattr(historical, "_open_owned_historical_source_span", observe_open_span)
    monkeypatch.setattr(source_pin, "_acquire_admitted_historical_source", observe_source_pin)
    monkeypatch.setattr(native.source_evidence, "verify_original_read", observe_read)
    monkeypatch.setattr(plan_run.lifetime, "run_serving_operator_supply", observe_supply)
    monkeypatch.setattr(RerankLocalClient, "rerank", observe_rerank)

    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)
    warmup = ServingEncoderWarmup()
    try:
        warmup.warm(fixture.encoder_path, read_end=time.monotonic() + 28.0)
        outcome = native._run_plan(
            fixture, tmp_path, fixture.snapshot["native_pin"], warmup=warmup,
        )
        if errors:
            raise errors[0]
        assert outcome is native.outcome.CLEAN_STOP
    finally:
        warmup.close()

    answer, reopened, denied = responses
    (_, answer_id, answer_end), (_, reopen_id, reopen_end), (_, denied_id, denied_end) = streams
    assert len({answer_id, reopen_id, denied_id}) == 3
    assert answer_end < reopen_end < denied_end
    assert answer["answer"] == ANSWER
    assert answer["request_id"] == answer_id and reopened["request_id"] == reopen_id
    assert answer["snapshot_id"] == selected.pointer.snapshot_id
    citation, = answer["citations"]
    assert citation["id"] == "E1" and citation["product_version"] == revision.source.version == "v1"
    assert citation["document_id"] == scope.document_id
    assert citation["document_revision"] == revision.revision_id
    assert citation["source_path"].startswith(f"/v1/sources/{revision.revision_id}/spans/")
    spans = _literal_spans(doc)
    fragment, block, literal = spans[0]
    span = dict(block_id=fragment.block_id, start=fragment.start, end=fragment.end)
    assert citation["source_spans"] == [span]
    if doc.pin is not None:
        assert block.anchor == block.page_ref == "page:1"
    else:
        assert literal.encode() in doc.raw
    assert denied == {
        "request_id": denied_id, "code": "source-unavailable", "message": "resource unavailable",
    }

    work, = fixture.collaborator.starts
    pair, = work.wire.pairs
    assert work.request.request_id == work.wire.request_id == answer_id
    dispatch_end, = dispatch_ends
    assert dispatch_end is answer_end
    assert pair.query == QUESTION and doc.target.text in pair.passage
    assert other.target.text not in pair.passage
    gateway_request, = fixture.gateway.requests
    (payload, count_end), = fixture.gateway_calls
    assert count_end <= answer_end and gateway_request.body == payload
    assert gateway_request.path == native.answer_fixture.RESPONSES_PATH
    gateway_body = json.loads(payload)
    assert gateway_body["max_output_tokens"] == fixture.row["output_reserve"]
    assert gateway_body["input"][0]["content"][0]["text"] == QUESTION
    (sequence, evidence_end), = fixture.evidence_calls
    assert sequence == (tuple(text for _, _, text in spans),)
    assert evidence_end is answer_end
    rendered = checked.checked_fixture._rendered_evidence(fixture.gateway)
    lines = []
    for index, (_, source_block, text) in enumerate(spans, 1):
        page = ""
        if doc.pin is not None:
            page = f" page {source_block.page_ref.removeprefix('page:')}"
        lines.append(f'[E{index}] version "{scope.version}"{page} {text}')
    assert rendered == "Evidence:\n" + "\n".join(lines)
    assert after_answer == (2, 1, 1, 1, 1)
    assert activity.encodes == [(QUESTION, corpus.query)] * 2

    supply, = supplies
    assert [owner.chunk_id for owner in supply.prepared.inventory.owners] == [
        reference.chunk_id for reference in references
    ]
    assert supply.prepared.inventory.end is fixture.startup_end
    assert not fixture.transport.live_operations()
    assert fixture.run_owner.pending_supply is None and fixture.run_owner.reconcile()
    listener, = listeners
    assert listener.fileno() == -1
    assert all(stream.fileno() == -1 for stream, _, _ in streams)
    startup_pair, *request_pairs = pairs
    assert startup_pair.end is fixture.startup_end
    answer_pair, reopen_pair = request_pairs
    assert answer_pair.end is answer_end and reopen_pair.end is reopen_end
    for store_pair in pairs:
        checked._assert_pair_closed(store_pair)
    for holder in (supply.search_store_custody, supply.answer_store_custody,
                   supply.span_store_custody):
        assert holder.pair is None and not holder._reservation.locked()
    resources = supply.prepared.resources
    assert resources.slots._active == resources.slots._answer_active == 0
    assert resources.startup_resources.resources.resident.encoder._state == "closed"
    assert tuple(signal.getsignal(number) for number in checked._SIGNALS) == dispositions

    assert reopen_statuses == [200], (
        f"Authorized reopen returned {reopen_statuses}. "
        f"Historical admissions: {len(admitted_spans)}. "
        f"Completed historical opens: {len(opened_spans)}. Pin errors: {pin_failures}."
    )
    admitted_end, = admitted_spans
    assert admitted_end is reopen_end
    assert len(opened_spans) == 1
    assert reopened["snapshot_id"] == selected.pointer.snapshot_id
    assert reopened["document_id"] == scope.document_id
    assert reopened["revision_id"] == revision.revision_id
    assert reopened["source_span"] == dict(span, anchor=block.anchor)
    assert reopened["excerpt"] == literal and literal
    assert [(source, raw) for source, raw, end in reads if end is reopen_end] == [
        (revision, doc.raw),
    ]
