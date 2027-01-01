"""Checked loopback search over a selected V2 native PDF and structured text."""

from contextlib import closing, contextmanager
from dataclasses import replace
from hashlib import sha256
import json
import signal
import socket
import time
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from slaif_raggedized_helper import private_online_serving_document_packet as packets
from slaif_raggedized_helper import private_online_serving_plan_run as plan_run
from slaif_raggedized_helper.private_online_serving_encoder_warmup import ServingEncoderWarmup
from slaif_raggedized_helper.provenance_records import SourceFragment
from slaif_raggedized_helper.rerank_local_transport import RerankLocalClient
from test_mixed_corpus_selection import (  # noqa: F401 - shared publication fixtures
    mixed_corpus,
    pdf_stores,
    publication,
    restore_owned_directories,
    selection,
)
from test_private_online_search_owner import SEARCH_OPERATIONS, _search_doc
from test_private_online_serving_job_batch_file import _leaf, _v1_row, _wire
import test_private_online_serving_native_page as native
from test_private_online_serving_native_page import cpu_query_activity, declaration  # noqa: F401

QUESTION = "hello"


def _literal_spans(doc):
    blocks = {block.block_id: block for block in doc.bundle.blocks}
    spans = tuple(
        (fragment, blocks[fragment.block_id],
         blocks[fragment.block_id].text[fragment.start:fragment.end])
        for fragment in doc.target.fragments if isinstance(fragment, SourceFragment)
    )
    if doc.pin is not None:
        return spans

    # This fixture has two whole prose blocks separated by exactly one source LF.
    assert doc.bundle.adapter == "structured_text"
    first, layout, last = spans
    assert tuple(fragment for fragment, _, _ in spans) == doc.target.fragments
    assert tuple(block for _, block, _ in spans) == doc.bundle.blocks
    line = 1
    for order, (fragment, block, text) in enumerate(spans):
        assert (block.order, block.anchor, block.kind, block.origin) == (
            order, f"section:0/line:{line}", "text", "native",
        )
        assert (block.revision_id, block.extraction_id) == (
            doc.target.revision_id, doc.target.extraction_id,
        )
        assert (fragment.start, fragment.end, fragment.copied_text) == (0, len(block.text), text)
        line += text.count("\n")
    assert layout[2] == "\n"
    assert all(text.endswith("\n") and text.strip() for _, _, text in (first, last))
    assert b"".join(fragment.copied_text.encode("utf-8") for fragment, _, _ in spans) == (
        doc.target.text.encode("utf-8")
    ) == doc.raw
    return first, last


def _packet(tmp_path, doc, end, directory=None):
    if directory is None:
        directory = tmp_path / f"job-{doc.bundle.scope.corpus}"
    packet = packets.prepare_serving_document_packet(
        *doc.args, approval=doc.approval, native_page_sha256=doc.pin, end=end,
        declaration_path=str(directory / "declaration.json"),
        plan_path=str(directory / "plan.json"),
        config_path=str(tmp_path / "operator" / "config.json"),
        output_root=str(tmp_path / "output"),
    )
    native._write_private(directory, "plan.json", packet.plan_bytes)
    assert native._write_private(directory, "declaration.json", packet.declaration_bytes) == (
        packet.reference.declaration_path
    )
    return packet


@pytest.fixture(params=["pdf-first", "text-first"])
def mixed_plan(request, cpu_query_activity, mixed_corpus, pdf_stores, declaration,  # noqa: F811
               server, tmp_path, monkeypatch):
    corpus = mixed_corpus
    end = time.monotonic() + 120.0
    authority = corpus.current_authority(end)
    published = publication.publish_enriched_corpus(
        *corpus.stores, corpus.groups, query=corpus.query, active_bundle_ids=corpus.roster,
        withdrawn_revisions=(), **authority,
    )
    assert (published.state, published.row_count, published.source_count) == (
        "PUBLISHED_DATA", 2, 2,
    )
    offline = {bundle: owners[0] for bundle, _, owners in corpus.groups}
    selected = selection.compare_and_select_enriched_data(
        *corpus.stores, published.snapshot_id, None, owners=tuple(offline.values()), **authority,
    )
    assert selected.pointer.generation == 1
    assert selected.pointer.snapshot_id == selected.data.snapshot_id == published.snapshot_id

    by_kind = {doc.pin is not None: doc for doc in corpus.documents.values()}
    pdf, text = by_kind[True], by_kind[False]
    ordered = (pdf, text) if request.param == "pdf-first" else (text, pdf)
    with _mixed_checked_plan(
        corpus, selected, offline, ordered, pdf_stores, declaration, server,
        tmp_path, monkeypatch, cpu_query_activity,
    ) as plan:
        fixture, corpus, offline, references, documents, supplied, activity = plan
        by_corpus = {
            doc.bundle.scope.corpus: supplied[doc.bundle.scope.revision_id] for doc in documents
        }
        yield fixture, corpus, offline, references, documents, by_corpus, activity


@contextmanager
def _mixed_checked_plan(
    corpus, selected, offline, ordered, stores, operator_declaration, server,
    tmp_path, monkeypatch, activity,
):
    pdf, = (doc for doc in ordered if doc.pin is not None)
    texts = tuple(doc for doc in ordered if doc.pin is None)
    documents = (pdf, *texts)
    packet_end = time.monotonic() + 25.0
    corpora = [doc.bundle.scope.corpus for doc in ordered]
    prepared = []
    for index, (doc, name) in enumerate(zip(ordered, corpora, strict=True)):
        name = f"job-{name}" if corpora.count(name) == 1 else f"job-{name}-{index}"
        directory = tmp_path / name
        prepared.append(_packet(tmp_path, doc, packet_end, directory))
    references = [packet.reference for packet in prepared]
    assert [ref.native_page_sha256 for ref in references] == [doc.pin for doc in ordered]
    rows = [_v1_row(ref) | {"native_page_sha256": ref.native_page_sha256} for ref in references]
    raw = _wire(dict(schema=2, jobs=rows))
    batch = dict(path=_leaf(tmp_path, raw), sha256=sha256(raw).hexdigest())
    snapshot = dict(
        root=str(corpus.root), held=selected, bundle=pdf.bundle, native_pin=pdf.pin,
        batch=batch, approval=pdf.approval, declarations=dict(owners=tuple(offline.values())),
    )
    supplied = {}
    principals = []
    for index, doc in enumerate(documents):
        scope = doc.bundle.scope
        principal = f"{scope.corpus}-reader"
        if corpora.count(scope.corpus) > 1:
            principal = f"{principal}-{index}"
        marker = sha256(doc.raw).hexdigest().encode()
        supplied[scope.revision_id] = marker
        principals.append(
            (principal, sha256(marker).digest(), SEARCH_OPERATIONS,
             (scope.corpus,), (scope.version,), scope.labels),
        )

    # The shared plan fixture supplies the loopback peers and approved launch files.
    # These fixture adapters provide the mixed policy and aggregate original size.
    install = native.answer_fixture._install_policy
    writer = native.checked.operator_fixture._write_files
    publish_policy = native.answer_fixture._publish_selection
    approved_files = native._approved_files
    epoch = selected.pointer.generation

    def install_policy(base, name, unused_principals, documents):
        return install(base, name, principals, documents)

    def write_files(base, operator, payload):
        cap = sum(len(doc.raw) for doc in documents)
        return writer(base, dict(operator, aggregate_read_cap=cap), payload)

    # The native plan fixture defaults its reader and worker evidence to epoch one.
    def publish_current_policy(root, unused_epoch, raw):
        return publish_policy(root, epoch, raw)

    def write_current_observations(directory, gateway, rerank):
        return approved_files(directory, gateway, SimpleNamespace(
            worker=replace(rerank.worker, epoch=epoch), gate_evidence=rerank.gate_evidence,
        ))

    plan = native._native_plan(
        snapshot, stores, dict(operator_declaration), server, tmp_path, monkeypatch,
        (QUESTION, "Synthetic unused answer", "E1"),
    )
    with closing(plan):
        with (
            patch.object(native.answer_fixture, "_install_policy", install_policy),
            patch.object(native.checked.operator_fixture, "_write_files", write_files),
            patch.object(native.answer_fixture, "_publish_selection", publish_current_policy),
            patch.object(native, "_approved_files", write_current_observations),
        ):
            fixture = next(plan)
        yield fixture, corpus, offline, references, documents, supplied, activity


def test_checked_mixed_selected_search(mixed_plan, tmp_path, monkeypatch):
    fixture, corpus, offline, references, documents, supplied, activity = mixed_plan
    by_revision = {
        doc.bundle.scope.revision_id: supplied[doc.bundle.scope.corpus] for doc in documents
    }
    _assert_checked_mixed_search(
        (fixture, corpus, offline, references, documents, by_revision, activity),
        tmp_path, monkeypatch, generation=1,
    )


def _assert_checked_mixed_search(plan, tmp_path, monkeypatch, *, generation, excluded=()):
    fixture, corpus, offline, references, documents, supplied, activity = plan
    checked = native.checked
    native._producer_guards(monkeypatch)
    state = SimpleNamespace(listeners=[], streams=[], pairs=[], results=[], supplies=[], leases=[])
    bootstrap = native.launch.process.pol.bootstrap_private_listener
    turn = checked.entry_fixture.turn.serve_private_serving_turn
    connection = checked.connection.serve_online_serving_connection
    rerank = RerankLocalClient.rerank
    dispatch_ends = {}

    def observe_rerank(client, request, operation_end=None):
        dispatch_ends[request.request_id] = operation_end
        return rerank(client, request, operation_end)

    def send(listener, doc):
        body = json.dumps(
            _search_doc(question=QUESTION, product_version=doc.bundle.scope.version),
        ).encode()
        raw = checked.entry_fixture._raw_head("POST", "/v1/search", [
            (b"Host", b"synthetic-mixed"),
            (b"Authorization", b"Bearer " + supplied[doc.bundle.scope.revision_id]),
            (b"Content-Length", str(len(body)).encode()),
        ]) + body
        state.peer = fixture.cleanup.enter_context(
            socket.create_connection(listener.getsockname(), timeout=2),
        )
        state.peer.sendall(raw)

    def observe_listener(*args):
        listener = bootstrap(*args)
        fixture.cleanup.callback(listener.close)
        state.listeners.append(listener)
        send(listener, documents[0])
        return listener

    def observe_connection(stream, **kwargs):
        state.streams.append((stream, kwargs["request_id"], kwargs["end"]))
        return connection(stream, **kwargs)

    def check_turn(listener, **kwargs):
        result = turn(listener, **kwargs)
        assert result.connection.kind == checked.connection.KIND_COMPLETE
        state.results.append(checked.source_fixture._response(state.peer, 200))
        if len(state.results) < len(documents):
            send(listener, documents[len(state.results)])
        else:
            signal.raise_signal(signal.SIGTERM)
        return result

    turn_errors = []

    def observe_turn(listener, **kwargs):
        try:
            return check_turn(listener, **kwargs)
        except Exception as error:
            turn_errors.append(error)
            raise

    monkeypatch.setattr(native.launch.process.pol, "bootstrap_private_listener", observe_listener)
    monkeypatch.setattr(checked.connection, "serve_online_serving_connection", observe_connection)
    monkeypatch.setattr(RerankLocalClient, "rerank", observe_rerank)
    monkeypatch.setattr(checked.entry_fixture.turn, "serve_private_serving_turn", observe_turn)

    def observe_call(module, name, observations):
        original = getattr(module, name)

        def observed(*args, **kwargs):
            result = original(*args, **kwargs)
            observations.append(result)
            return result

        monkeypatch.setattr(module, name, observed)

    observe_call(checked.entry.startup_lease, "_lease_startup_source_bindings", state.leases)
    acquire = checked.stores.ExistingStorePair.acquire

    def observe_pair(pair, *args):
        state.pairs.append(pair)
        return acquire(pair, *args)

    monkeypatch.setattr(checked.stores.ExistingStorePair, "acquire", observe_pair)
    serve = plan_run.lifetime.run_serving_operator_supply

    def observe_supply(supply):
        state.supplies.append(supply)
        return serve(supply)

    monkeypatch.setattr(plan_run.lifetime, "run_serving_operator_supply", observe_supply)
    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)
    warmup = ServingEncoderWarmup()
    try:
        warmup.warm(fixture.encoder_path, read_end=time.monotonic() + 28.0)
        outcome = native._run_plan(
            fixture, tmp_path, fixture.snapshot["native_pin"], warmup=warmup,
        )
        if turn_errors:
            raise turn_errors[0]
        assert outcome is native.outcome.CLEAN_STOP
    finally:
        warmup.close()

    supply, = state.supplies
    startup, = state.leases
    inventory = supply.prepared.inventory
    selected = fixture.snapshot["held"]
    assert inventory.end is fixture.startup_end
    assert (inventory.snapshot_id, inventory.generation) == (
        selected.pointer.snapshot_id, generation,
    )
    assert startup.snapshot.ready
    assert (corpus.root / "current.json").read_bytes() == selected.pointer.pointer_bytes
    assert set(startup.revision_bindings) == {
        doc.bundle.revision.revision_id for doc in documents
    }
    selected_rows = {row.bundle_container_id: row for row in selected.data.row_map.rows}
    assert selected_rows.keys() == offline.keys()
    assert [owner.chunk_id for owner in inventory.owners] == [ref.chunk_id for ref in references]
    for owner, ref in zip(inventory.owners, references, strict=True):
        doc = corpus.documents[ref.bundle_id]
        old = offline[ref.bundle_id]
        row = selected_rows[ref.bundle_id]
        member = selected.data.membership.references[row.ordinal]
        assert row.chunk_id == doc.target.chunk_id == ref.chunk_id == owner.chunk_id
        assert (member.job_id, member.plan_sha256, member.member_sha256) == (
            ref.job_id, ref.plan_sha256, doc.receipt.member_sha256,
        )
        assert owner.plan_bytes == old.plan_bytes
        assert sha256(owner.plan_bytes).hexdigest() == ref.plan_sha256
        assert owner.journal_root == old.journal_root
        binding = owner.builder._native_page
        if doc.pin is None:
            assert binding is None
        else:
            assert (binding.bundle_id, binding.native_page_sha256) == (ref.bundle_id, doc.pin)
        revision = doc.bundle.revision
        assert startup.revision_bindings[revision.revision_id].revision == revision
        assert corpus.stores[0].read_original(revision.revision_id) == doc.raw

    assert len({request_id for _, request_id, _ in state.streams}) == len(documents)
    for doc, response, (_, request_id, end), work in zip(
        documents, state.results, state.streams,
        fixture.collaborator.starts, strict=True,
    ):
        assert (response["status"], response["request_id"], response["snapshot_id"]) == (
            "success", request_id, inventory.snapshot_id,
        )
        assert response["retrieval_mode"] == "contextual_hybrid_reranked"
        assert not response["degraded"]
        hit, = response["hits"]
        assert (hit["chunk_id"], hit["document_id"], hit["document_revision"]) == (
            doc.target.chunk_id, doc.bundle.scope.document_id, doc.bundle.revision.revision_id,
        )
        spans = _literal_spans(doc)
        assert hit["excerpt"] == "".join(text for _, _, text in spans)
        assert hit["source_spans"] == [
            dict(block_id=fragment.block_id, start=fragment.start, end=fragment.end,
                 anchor=block.anchor)
            for fragment, block, _ in spans
        ]
        assert work.request.request_id == work.wire.request_id == request_id
        assert dispatch_ends[request_id] is end
        pair, = work.wire.pairs
        assert pair.query == QUESTION and doc.target.text in pair.passage
        for other in (*documents, *excluded):
            if other is not doc:
                assert other.target.text not in pair.passage

    resident = fixture.resident
    manifest, _, definition, token, identity, _ = corpus.model
    assert (resident["raw"], resident["definition"], resident["inv"].inventory_id) == (
        manifest, definition, identity,
    )
    assert replace(resident["token"], artifact=token.artifact) == token
    assert len(activity.starts) == 2
    assert activity.encodes == [(QUESTION, corpus.query)] * (1 + len(documents))
    assert not fixture.gateway.requests and not fixture.transport.live_operations()
    assert fixture.run_owner.pending_supply is None and fixture.run_owner.reconcile()
    listener, = state.listeners
    assert listener.fileno() == -1
    assert all(stream.fileno() == -1 for stream, _, _ in state.streams)
    startup_pair, *request_pairs = state.pairs
    assert startup_pair.end is fixture.startup_end
    assert all(first[2] < second[2] for first, second in zip(state.streams, state.streams[1:]))
    for pair, (_, _, end) in zip(request_pairs, state.streams, strict=True):
        assert pair.end is end
    for pair in state.pairs:
        checked._assert_pair_closed(pair)
    for holder in (supply.search_store_custody, supply.answer_store_custody,
                   supply.span_store_custody):
        assert holder.pair is None and not holder._reservation.locked()
    resources = supply.prepared.resources
    assert resources.slots._active == resources.slots._answer_active == 0
    assert resources.startup_resources.resources.resident.encoder._state == "closed"
    assert tuple(signal.getsignal(number) for number in checked._SIGNALS) == dispositions
    return state.results
