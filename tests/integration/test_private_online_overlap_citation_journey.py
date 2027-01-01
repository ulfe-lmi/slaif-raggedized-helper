"""Checked loopback answers and citation reads under overlapping principal scopes."""

from contextlib import closing
from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import time
from types import SimpleNamespace

import test_mixed_corpus_selection as corpus
import test_private_online_serving_native_page as native
from test_mixed_selected_answer import _literal_spans
from test_mixed_selected_search import _packet
from test_mixed_selected_search import (  # noqa: F401
    cpu_query_activity,
    declaration,
    pdf_stores,
    restore_owned_directories,
)
from test_private_online_serving_job_batch_file import _leaf, _v1_row, _wire

from slaif_raggedized_helper import evidence_original_support

QUESTION = "hello"
CORPORA = ("east", "west", "shared")
SUPPLIED = tuple(sha256(f"synthetic-overlap-{name}".encode()).hexdigest().encode()
                 for name in CORPORA[:2])
TITLES = ("East valve", "West valve", "Shared valve")
ANSWERS = ("East synthetic answer.", "West synthetic answer.", "Shared synthetic answer.")


def _prepare_documents(stores, tmp_path, server, monkeypatch):
    source, original_root, derived_root, profile = stores
    grants = corpus.GRANTS.model_copy(update=dict(corpora=CORPORA, labels=("label",)))
    restrictions = corpus.Restrictions(schema_version=1, versions=("v1",))
    authority_bytes = json.dumps(dict(
        schema=1, grants=grants.model_dump(mode="json"),
        restrictions=restrictions.model_dump(mode="json"),
        template_id=corpus.V2, policy=corpus.POLICY, runtime=None,
    )).encode()
    authority_path = corpus._write_private(tmp_path / "authority", "approval.json", authority_bytes)
    digest = sha256(authority_bytes).hexdigest()
    authority = corpus.read_approved_serving_annotation_authority(
        authority_path, digest, time.monotonic() + 25.0,
    )
    assert authority is not None
    scope = dict(grants=authority.grants, restrictions=authority.restrictions)

    def current(end):
        return dict(
            **scope, template_id=authority.template_id, policy=authority.policy,
            runtime=authority.runtime,
            policy_observation=lambda: authority.bind(min(end, time.monotonic() + 5.0))(),
        )

    setup, reservation = corpus._prepared_fixture(tmp_path, monkeypatch)
    artifact_root = Path(setup["artifact_root"])
    manifest = json.loads(setup["manifest"])
    corpus.write_config(
        artifact_root, manifest, "tokenizer", profile.bge_representation.artifact.read_bytes(),
    )
    manifest_bytes = json.dumps(manifest).encode()
    inventory = corpus.embedding_artifacts.verify_artifacts(manifest_bytes, artifact_root)
    tokenizer = replace(setup["tokenizer"], sha256=profile.bge_representation.sha256)
    model = (manifest_bytes, artifact_root, setup["definition"], tokenizer,
             inventory.inventory_id, profile.native_runtime)
    launch = corpus.gpu_embedding_producer.LaunchInputs(
        *(setup[key] for key in corpus._LAUNCH_KEYS),
    )

    groups, documents = [], []
    root = tmp_path / "publication"
    root.mkdir(mode=0o700)
    with closing(corpus.OriginalStore(original_root)) as originals, corpus.Store(
        derived_root,
    ) as derived:
        with closing(reservation):
            for name, title in zip(CORPORA, TITLES, strict=True):
                relative = f"{name}.txt"
                raw = f"{title}\n\nhello {name} valve.\n".encode()
                (source / relative).write_bytes(raw)
                entry = dict(
                    logical_id=name, relative_path=relative, display_uri=f"urn:overlap-{name}",
                    corpus=name, access_labels=["label"], processing_approved=True,
                    redistribution_rights="allowed", media_type="text/plain",
                    sha256=sha256(raw).hexdigest(), size=len(raw), title=title, version="v1",
                )
                manifest = corpus.parse_manifest(
                    json.dumps(dict(schema_version=1, sources=[entry])).encode(),
                )
                revision = originals.admit(source, manifest.sources[0])
                bundle_id = corpus.ingestion_prepare.prepare(
                    original_root, derived_root, revision.revision_id, "structured_text",
                    profile, QUESTION,
                )["bundle_id"]
                bundle = corpus.ingestion_store.load(originals, derived, bundle_id)
                target, = bundle.chunks
                args = (str(original_root), str(derived_root), bundle_id, target.chunk_id)
                case = tmp_path / name
                prepared, approval, receipt = corpus._annotate(
                    args, bundle, None, case, server, scope, authority_path, digest,
                )
                end = time.monotonic() + 75.0
                current_authority = current(end)
                inputs = prepared.inputs
                request = corpus.OwnerRequest(
                    journal_root=Path(approval.journal_root), plan_bytes=prepared.plan.plan_bytes,
                    builder=prepared.builder, original=inputs.revision, registry=inputs.registry,
                    approved_blocks=inputs.blocks, target=inputs.target, store=derived,
                    **current_authority,
                )
                job_id, member = corpus._accepted(request, derived)
                assert (job_id, sha256(member).hexdigest()) == (
                    receipt.job_id, receipt.member_sha256,
                )

                def authorize(plan_bytes, boundary):
                    assert time.monotonic() < end
                    return "a" * 64

                intercept, starts, descriptors = corpus._harness(case)
                with monkeypatch.context() as patch:
                    patch.setattr(subprocess.Popen, "__init__", intercept)
                    try:
                        produced, owners = corpus.production.produce_enriched_batch(
                            originals, derived, bundle_id, chunk_ids=(target.chunk_id,),
                            requests=(request,), **current_authority,
                            authorization_provider=authorize,
                            manifest_bytes=model[0], artifact_root=model[1],
                            embedding_definition=model[2], tokenizer_definition=model[3],
                            expected_inventory_id=model[4], native_runtime=model[5],
                            launch_inputs=launch, reservation=reservation,
                            journal_root=corpus._journal_root(case, "embedding"),
                        )
                    finally:
                        for fd in descriptors:
                            os.close(fd)
                assert starts == [1] and not produced.reused
                groups.append((bundle_id, produced, owners))
                documents.append(SimpleNamespace(
                    args=args, bundle=bundle, raw=raw, target=target, pin=None, approval=approval,
                ))
            reservation.assert_owned()

        query = corpus._observe_synthetic_cpu_query(model, tmp_path, monkeypatch)
        publication_stores = originals, derived, str(root)
        roster = tuple(sorted(bundle_id for bundle_id, _, _ in groups))
        authority_args = current(time.monotonic() + 120.0)
        published = corpus.publication.publish_enriched_corpus(
            *publication_stores, tuple(groups), query=query, active_bundle_ids=roster,
            withdrawn_revisions=(), **authority_args,
        )
        assert (published.state, published.row_count, published.source_count) == (
            "PUBLISHED_DATA", 3, 3,
        )
        owners = tuple(owner for _, _, group in groups for owner in group)
        selected = corpus.selection.compare_and_select_enriched_data(
            *publication_stores, published.snapshot_id, None, owners=owners, **authority_args,
        )
    return str(root), selected, owners, documents, query


def _exercise_listener(fixture, tmp_path, monkeypatch):
    checked = native.checked
    entry = checked.entry_fixture
    connection = checked.connection
    bootstrap = native.launch.process.pol.bootstrap_private_listener
    serve_turn = entry.turn.serve_private_serving_turn
    connect = connection.serve_online_serving_connection
    serve_supply = native.plan_run.lifetime.run_serving_operator_supply
    verify_original = evidence_original_support.verify_original_read

    def request(principal, corpora):
        document = native.answer_fixture._answer_doc(
            question=QUESTION, limit=1, history=[], response_language="en",
            product_version="v1",
        )
        if corpora is not None:
            document["corpus_ids"] = corpora
        body = json.dumps(document).encode()
        return entry._raw_head("POST", "/v1/answer", [
            (b"Host", b"synthetic-overlap"),
            (b"Authorization", b"Bearer " + SUPPLIED[principal]),
            (b"Content-Length", str(len(body)).encode()),
        ]) + body

    # The answer bodies are byte-identical across the two principals.
    raw_a = request(0, None)
    raw_b = request(1, None)
    assert raw_a.split(b"\r\n\r\n", 1)[1] == raw_b.split(b"\r\n\r\n", 1)[1]
    work = [(raw_a, 200), (raw_b, 200), (request(0, ["shared"]), 200)]
    turns, responses, listeners, supplies, reads, errors = [], [], [], [], [], []
    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)
    peer = None

    def send(listener, index):
        nonlocal peer
        peer = fixture.cleanup.enter_context(
            socket.create_connection(listener.getsockname(), timeout=2),
        )
        peer.sendall(work[index][0])

    def observe_listener(*args):
        listener = bootstrap(*args)
        fixture.cleanup.callback(listener.close)
        listeners.append(listener)
        assert listener.getsockname()[0] == "127.0.0.1"
        send(listener, 0)
        return listener

    def observe_connection(stream, **kwargs):
        turns.append((stream, kwargs["request_id"], kwargs["end"]))
        return connect(stream, **kwargs)

    def observe_read(originals, revision, *, end):
        raw = verify_original(originals, revision, end=end)
        reads.append((revision.revision_id, raw, end))
        return raw

    def observe_supply(supply):
        supplies.append(supply)
        return serve_supply(supply)

    def observe_turn(listener, **kwargs):
        try:
            index = len(responses)
            result = serve_turn(listener, **kwargs)
            assert result.connection.kind == connection.KIND_COMPLETE
            response = checked.source_fixture._response(peer, work[index][1])
            responses.append(response)
            assert response["request_id"] == turns[index][1]
            assert turns[index][0].fileno() == -1
            supply, = supplies
            assert supply.prepared.resources.slots._active == 0
            for holder in (supply.answer_store_custody, supply.span_store_custody):
                assert holder.pair is None and not holder._reservation.locked()
            if index < 3:
                assert response["status"] == "answered", response
                citation, = response["citations"]
                path = citation["source_path"]
                viewers = ((0, 1), (1, 0), (0, 1))[index]
                statuses = (200, 200 if index == 2 else 404)
                work.extend(
                    (checked.source_fixture.journey._get(path, SUPPLIED[viewer]), status)
                    for viewer, status in zip(viewers, statuses, strict=True)
                )
            if index + 1 < len(work):
                send(listener, index + 1)
            else:
                signal.raise_signal(signal.SIGTERM)
            return result
        except Exception as error:
            errors.append(error)
            signal.raise_signal(signal.SIGTERM)
            raise

    def score(work_item):
        title = TITLES[len(fixture.gateway.requests)]
        scores = {pair.pair_id: float(title in pair.passage) for pair in work_item.wire.pairs}
        result = fixture.transport.submit_result(work_item.request.operation, scores, 0.001, 0.002)
        with fixture.collaborator.lock:
            fixture.collaborator.finish_outcomes.append(result)

    native._producer_guards(monkeypatch)
    monkeypatch.setattr(fixture.collaborator, "_run_admitted_work", score)
    monkeypatch.setattr(native.launch.process.pol, "bootstrap_private_listener", observe_listener)
    monkeypatch.setattr(connection, "serve_online_serving_connection", observe_connection)
    monkeypatch.setattr(entry.turn, "serve_private_serving_turn", observe_turn)
    monkeypatch.setattr(evidence_original_support, "verify_original_read", observe_read)
    monkeypatch.setattr(native.plan_run.lifetime, "run_serving_operator_supply", observe_supply)
    with closing(native.ServingEncoderWarmup()) as warmup:
        warmup.warm(fixture.encoder_path, read_end=time.monotonic() + 28.0)
        outcome = native._run_plan(fixture, tmp_path, None, warmup=warmup)
    if errors:
        raise errors[0]
    assert outcome is native.outcome.CLEAN_STOP
    assert len(turns) == len(responses) == 9
    assert len({request_id for _, request_id, _ in turns}) == len(turns)
    ends = [end for _, _, end in turns]
    assert ends == sorted(set(ends))
    listener, = listeners
    assert listener.fileno() == -1
    assert tuple(signal.getsignal(number) for number in checked._SIGNALS) == dispositions
    assert fixture.transport.live_operations() == ()
    assert fixture.run_owner.pending_supply is None and fixture.run_owner.reconcile()
    return responses, turns, reads


def test_checked_overlap_citations_follow_current_source_scope(
    pdf_stores, declaration, server, tmp_path, monkeypatch, cpu_query_activity,  # noqa: F811
):
    root, selected, owners, documents, query = _prepare_documents(
        pdf_stores, tmp_path, server, monkeypatch,
    )
    packet_end = time.monotonic() + 25.0
    references = [_packet(tmp_path, document, packet_end).reference for document in documents]
    raw = _wire(dict(schema=1, jobs=[_v1_row(reference) for reference in references]))
    snapshot = dict(
        root=root, held=selected, bundle=documents[0].bundle, native_pin=None,
        batch=dict(path=_leaf(tmp_path, raw), sha256=sha256(raw).hexdigest()),
        approval=documents[0].approval, declarations=dict(owners=owners),
    )
    principals = [
        (f"{name}-reader", sha256(supplied).digest(), native.answer_fixture.FULL_OPERATIONS,
         tuple(sorted((name, "shared"))), ("v1",), ("label",))
        for name, supplied in zip(CORPORA[:2], SUPPLIED, strict=True)
    ]
    install = native.answer_fixture._install_policy
    writer = native.checked.operator_fixture._write_files
    gateway = native.checked.gateway_fixture

    def install_policy(base, name, unused, policy_documents):
        return install(base, name, principals, policy_documents)

    def write_files(base, operator, payload):
        return writer(base, dict(
            operator, aggregate_read_cap=sum(len(doc.raw) for doc in documents),
            address_capacity=3,
        ), payload)

    def gateway_scenario(server, *, answer_text):
        def respond(handler, request):
            if request.path != gateway.RESPONSES_PATH:
                handler._send_json(404, {"error": {"message": "no such path"}})
                return
            index = len(handler._server_state.requests) - 1
            text = json.dumps(dict(status="answered", answer=ANSWERS[index], citations=["E1"]))
            handler._send_json(200, gateway.completed_json(
                [gateway.message_item("m0", text)],
                usage={"input_tokens": 10 + index, "output_tokens": 2 + index},
            ))
        return server(respond)

    plan = native._native_plan(
        snapshot, pdf_stores, dict(declaration), server, tmp_path, monkeypatch,
        (QUESTION, ANSWERS[0], "E1"),
    )
    with closing(plan):
        with monkeypatch.context() as setup:
            setup.setattr(native.answer_fixture, "_install_policy", install_policy)
            setup.setattr(native.checked.operator_fixture, "_write_files", write_files)
            setup.setattr(gateway, "loopback_scenario", gateway_scenario)
            fixture = next(plan)
        prior_encodes = len(cpu_query_activity.encodes)
        responses, turns, reads = _exercise_listener(fixture, tmp_path, monkeypatch)

        assert cpu_query_activity.encodes[prior_encodes:] == [(QUESTION, query)] * 3
        assert len(fixture.collaborator.starts) == len(fixture.gateway.requests) == 3
        assert len(fixture.gateway_calls) == len(fixture.evidence_calls) == 3
        for index, document in enumerate(documents):
            revision = document.bundle.revision
            _, request_id, end = turns[index]
            work = fixture.collaborator.starts[index]
            assert work.request.request_id == work.wire.request_id == request_id
            expected_indices = ((0, 2), (1, 2), (2,))[index]
            assert all(pair.query == QUESTION for pair in work.wire.pairs)
            assert len(work.wire.pairs) == len(expected_indices)
            assert {
                title for title in TITLES if any(title in pair.passage for pair in work.wire.pairs)
            } == {TITLES[i] for i in expected_indices}
            assert {
                i for i, doc in enumerate(documents)
                if any(doc.target.text in pair.passage for pair in work.wire.pairs)
            } == set(expected_indices)

            spans = _literal_spans(document)
            sequence, count_end = fixture.evidence_calls[index]
            assert sequence == (tuple(text for _, _, text in spans),)
            assert count_end is end
            request = fixture.gateway.requests[index]
            payload, gateway_end = fixture.gateway_calls[index]
            assert request.path == gateway.RESPONSES_PATH and request.body == payload
            assert gateway_end <= end
            body = json.loads(payload)
            assert body["store"] is False
            assert {"previous_response_id", "prompt_cache_key"}.isdisjoint(body)
            assert body["input"][0]["content"][0]["text"] == QUESTION
            assert body["max_output_tokens"] == fixture.row["output_reserve"]
            evidence = [f'[E{i}] version "v1" {text}' for i, (_, _, text) in enumerate(spans, 1)]
            assert [
                item["text"] for message in body["input"] for item in message["content"]
                if item.get("text", "").startswith("Evidence:\n")
            ] == ["Evidence:\n" + "\n".join(evidence)]

            answer = responses[index]
            assert answer["snapshot_id"] == selected.pointer.snapshot_id
            assert answer["answer"] == ANSWERS[index]
            assert answer["retrieval_mode"] == "contextual_hybrid_reranked"
            assert answer["degraded"] is False and answer["limitations"] == []
            assert answer["usage"] == dict(
                source="gateway", input_tokens=10 + index, output_tokens=2 + index,
            )
            assert set(answer["timings_ms"]) == {"retrieval", "reranking", "generation"}
            assert all(type(value) is int and value >= 0 for value in answer["timings_ms"].values())
            fragment, block, literal = spans[0]
            span = dict(block_id=fragment.block_id, start=fragment.start, end=fragment.end)
            citation, = answer["citations"]
            assert citation == dict(
                id="E1", document_id=revision.source.logical_id,
                document_revision=revision.revision_id, title=TITLES[index],
                product_version="v1", source_spans=[span], source_path=citation["source_path"],
            )
            assert citation["source_path"].startswith(
                f"/v1/sources/{revision.revision_id}/spans/",
            )
            assert literal.encode() in document.raw
            assert literal == block.text[span["start"]:span["end"]]

            for offset in range(2):
                turn_index = 3 + index * 2 + offset
                reopened = responses[turn_index]
                if index < 2 and offset == 1:
                    assert reopened == dict(
                        request_id=turns[turn_index][1], code="source-unavailable",
                        message="resource unavailable",
                    )
                else:
                    assert reopened == dict(
                        request_id=turns[turn_index][1], snapshot_id=selected.pointer.snapshot_id,
                        document_id=revision.source.logical_id, revision_id=revision.revision_id,
                        excerpt=literal, source_span=span | {"anchor": block.anchor},
                    )
        assert reads == [
            (documents[index].bundle.revision.revision_id, documents[index].raw, turns[turn][2])
            for index, turn in ((0, 0), (1, 1), (2, 2))
        ]
