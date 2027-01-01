"""Checked HTTP search and the answer boundary for an authored native PDF.

The approved schema-2 job row binds the original comparison pin, stored PDF
bundle, complete annotation journal and exact command plan. The scoped HTTP
search returns both authored pages with their literal text, page anchors and
half-open block offsets.

The checked answer verifies the existing COMPLETE owner under current request
grants and restrictions and preserves the exact approved native-page binding.
The first- and second-page questions each check the original page labels and
excerpts in the counted Gateway dispatch. Each registered citation reopens
its literal page through the same HTTP listener under a source-read principal,
with the original revision, page anchor and half-open block offsets.
The published-row case follows one approved PDF through durable production,
packet selection and verified readback. The real dense scorer observes that
row in both HTTP requests before the page-two citation reopens.
The fault-injection tests cover absent and mismatched request builder bindings.
Both observe a scope refusal before evidence counting, dispatch or registration.
The current-rights test narrows policy during original support verification and
checks the refusal before release. The wrong-pin test refuses before serving.

The encoder, reranker and counters are synthetic. The loopback Gateway returns
a scripted answer and citation for each case. Serving guards cover PDF
extraction, publication and annotation route preparation.
The fixture rechecks the offline annotation journal after serving. Live
inference, representative quality and hardware performance are NOT RUN.
Baseline NOT_RUN. DHA NONE.
"""

from contextlib import ExitStack, contextmanager
from dataclasses import replace
from hashlib import sha256
import json
import signal
import socket
import time
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from slaif_raggedized_helper import (
    citation_registry,
    context_bundle_inputs,
    context_command_builder,
    context_model_route,
    context_worker,
    cpu_embedding_worker,
    derived_store,
    evidence_original_support,
    private_enriched_batch_production,
    private_online_serving_plan_run as plan_run,
    private_online_source_address as addresses,
    private_policy_payload as policy_payload,
    query_embedding,
    raw_dense_search,
    raw_snapshot_publication,
    rerank_pair_admission,
    source_evidence,
)
from slaif_raggedized_helper.config import RaggedizedConfig
from slaif_raggedized_helper.evidence_pack_budget import EvidenceSequenceCounterWithEnd
from slaif_raggedized_helper.private_online_serving_encoder_warmup import ServingEncoderWarmup
from slaif_raggedized_helper.private_online_serving_gateway_budget import (
    GatewayTextCounterWithEnd,
    GatewayTextCountDeclaration,
)
from slaif_raggedized_helper.private_online_serving_plan_counts import (
    EvidenceCountRole,
    GatewayCountRole,
    ServingPlanCountApproval,
    run_serving_plan_with_approved_counts,
)

import test_private_online_serving_annotation_authority as authority
import test_private_online_serving_launch as checked
from test_contextualization_command_builder import RESERVE
from test_contextualization_command_input import (
    _declaration_bytes,
    _declaration_doc,
    _write_private,
)
from test_contextualization_native_page_inputs import (
    GRANTS, TITLE, no_pdf_work, open_input, pdf_stores,  # noqa: F401
)
from test_enriched_native_page_snapshot import AUTHORED_PAGES, native_page_snapshot  # noqa: F401
from test_private_native_batch_production import (
    _assert_selected_native_readback,
    app_data,  # noqa: F401 - shared checked packet fixtures
    authored_pdf,  # noqa: F401
    completed_native,  # noqa: F401
    encoder,  # noqa: F401
    native_document,  # noqa: F401
    native_peer,  # noqa: F401
    pinned_pdf,  # noqa: F401
    published_native,  # noqa: F401
    restore_owned_directories,  # noqa: F401
)
from test_private_native_annotation_journey import _guard_transport
from test_private_native_page_comparison import native_pdf
from test_private_online_serving_launch import declaration  # noqa: F401
from test_private_online_serving_plan import _wire, _write
from test_private_online_serving_plan_answer import _BUDGET, _DEADLINE_MS, _OUTPUT_RESERVE
from test_private_online_serving_rerank_declaration import _wire_declaration
from test_private_online_search_owner import _search_doc
from test_private_online_serving_supply_journey import _approved_files
from test_rerank_normal_composition import OWNER, _transport_setup

answer_fixture = checked.answer_fixture
launch = checked.launch
outcome = plan_run.ServingSupplyLifetimeOutcome
ANSWER_TEXT = "The first page reads AAAA."
SECOND_PAGE_ANSWER = "The second page reads BBBBB."
SOURCE_SUPPLIED = checked.source_fixture.journey.SOURCE_SUPPLIED
SOURCE_PRINCIPAL = (
    "pdf-source-reader", sha256(SOURCE_SUPPLIED).digest(), ("sources:read",),
    GRANTS.corpora, GRANTS.versions, GRANTS.labels,
)


def _job_batch(tmp_path, snapshot, native_pin):
    bundle = snapshot["bundle"]
    owner, = snapshot["declarations"]["owners"]
    journal = owner.journal_root
    membership, = snapshot["held"].data.membership.references
    folder = tmp_path / "pdf-job"
    plan_path = _write_private(folder, "plan.json", owner.plan_bytes)
    legacy = tmp_path / "job-paths"
    job_declaration = _declaration_doc(
        config=str(legacy / "config.json"),
        paths=dict(original=str(legacy / "original"), bundle=str(legacy / "bundle"),
                   output=str(legacy / "output"), journal=str(journal), plan=plan_path),
        bundle=snapshot["bundle_id"],
        parent_view=json.loads(owner.plan_bytes)["parent_view_fingerprint"],
        target=bundle.target.chunk_id, policy=snapshot["declarations"]["policy"],
        grants=GRANTS.model_dump(mode="json"),
    )
    path = _write_private(folder, "declaration.json", _declaration_bytes(job_declaration))
    stat = journal.stat()
    row = dict(
        declaration_path=path, job_id=membership.job_id, chunk_id=bundle.target.chunk_id,
        bundle_id=snapshot["bundle_id"], plan_sha256=sha256(owner.plan_bytes).hexdigest(),
        model=owner.builder._model.model_dump(mode="json"), output_reserve=RESERVE,
        journal_root=str(journal), journal_identity=[stat.st_dev, stat.st_ino],
        native_page_sha256=native_pin,
    )
    raw = checked.batch_fixture._wire(dict(schema=2, jobs=[row]))
    return dict(path=checked.batch_fixture._leaf(tmp_path, raw), sha256=sha256(raw).hexdigest())


@pytest.fixture
def native_answer():
    return "What does the first page say?", ANSWER_TEXT, "E1"


@pytest.fixture
def native_plan(
    native_page_snapshot, pdf_stores, declaration,  # noqa: F811
    server, tmp_path, monkeypatch, native_answer,
):
    snapshot = native_page_snapshot
    assert snapshot["catalog"].snapshot_id == snapshot["held"].data.snapshot_id
    snapshot["owner"].close()
    yield from _native_plan(
        snapshot, pdf_stores, declaration, server, tmp_path, monkeypatch, native_answer,
    )


def _native_plan(
    snapshot, stores, operator_declaration, server, tmp_path, monkeypatch, native_answer,
):
    bundle = snapshot["bundle"]
    selected = snapshot["held"]
    profile = stores[3]
    operations = answer_fixture.FULL_OPERATIONS
    documents = answer_fixture._policy_documents(selected.data.membership.entries)
    policy_root, policy_bytes = answer_fixture._install_policy(
        tmp_path, "pdf-serving-policy",
        [("pdf-reader", answer_fixture.VERIFIER, operations,
          GRANTS.corpora, GRANTS.versions, GRANTS.labels), SOURCE_PRINCIPAL],
        documents,
    )
    answer_fixture._publish_selection(policy_root, 1, policy_bytes)

    question, answer_text, citation_id = native_answer
    gateway = checked.gateway_fixture.loopback_scenario(
        server, answer_text=json.dumps(
            dict(status="answered", answer=answer_text, citations=[citation_id]),
        ),
    )
    rerank_root = tmp_path / "r"
    rerank_root.mkdir(mode=0o700)
    troot, collaborator, transport, client, composition = _transport_setup(
        rerank_root, profile.reranker_pair, profile.native_runtime,
    )
    with ExitStack() as cleanup:
        cleanup.callback(transport.close)
        cleanup.callback(client.close)
        resident_root = tmp_path / "resident"
        resident_root.mkdir(mode=0o700)
        resident = checked.encoder_fixture._serving_world(
            resident_root, monkeypatch, tokenizer_path=profile.bge_representation.artifact,
            native_runtime=profile.native_runtime,
        )
        profiles, manifest, worker, scope, gates = checked._profile_inputs(
            composition.worker.tokenizer_fingerprint,
        )
        worker = replace(worker, epoch=1)
        selection = composition.profile.selection
        approved = tmp_path / "plan"
        approved.mkdir(mode=0o700)
        configured_input = approved / "configured-input"
        _write(configured_input, b"synthetic-pdf-serving-input\n")
        payload = checked.entry_fixture._startup_fixture_payload()
        payload["generator"]["route"]["base_url"] = gateway.url
        payload["generator"].update(api_key_ref="selected", max_retries=0)
        payload["secrets"] = {"selected": {"kind": "file", "name": str(configured_input)}}
        payload["profiles"] = [p.model_dump(mode="json") for p in profiles.profiles]
        payload["serving_store_roots"] = dict(
            originals=str(stores[1]), derived=str(stores[2]), snapshots=snapshot["root"],
        )
        payload["serving_process"].update(accept_wait_seconds=2.0, operation_duration_seconds=28.0)
        operator_declaration.update(
            policy_root=str(policy_root), encoder_declaration=str(resident["enc_path"]),
            expected_snapshot_id=selected.pointer.snapshot_id,
            expected_generation=selected.pointer.generation,
            query_profile=selection.query.name, rerank_profile=selection.rerank.name,
            supported_retrieval_modes=sorted(answer_fixture.MODES),
            supported_response_languages=sorted(answer_fixture.LANGUAGES),
            aggregate_read_cap=bundle.revision.source.size,
            total_slots=2, per_principal_slots=1, address_capacity=2,
        )
        files = checked.operator_fixture._write_files(
            tmp_path / "approved", operator_declaration, payload,
        )
        configured = checked.entry.pss.SnapshotObservation(
            selected.pointer.snapshot_id, selected.pointer.generation, True,
        )
        chosen, route = checked.entry.pss.configured_online_selection(
            RaggedizedConfig.model_validate(payload), configured, selection.rerank.name,
            selection.query.name, code_scope=operator_declaration["code_scope"],
            model_scope=operator_declaration["model_scope"],
            runtime_scope=operator_declaration["runtime_scope"],
        )
        current = checked.entry_fixture._synthetic_current(chosen, route)
        current_files = _approved_files(
            approved, current, SimpleNamespace(worker=worker, gate_evidence=gates),
        )
        annotation = snapshot["declarations"]
        if "approval" in snapshot:
            approval = snapshot["approval"]
            annotation_path, annotation_pin = approval.authority_path, approval.authority_sha256
        else:
            annotation_path, annotation_pin = authority._approved_file(
                tmp_path, authority._wire(authority._document(
                    grants=GRANTS.model_dump(mode="json"), restrictions=annotation["restrictions"],
                    template_id=annotation["template_id"], policy=annotation["policy"],
                )),
            )
        rerank_path = approved / "rerank.json"
        rerank_pin = _write(rerank_path, _wire(_wire_declaration(dict(
            private_root=str(troot), client_exchange_cap=15.0,
            manifest=manifest, serving_scope=scope, definition=composition.definition,
            runtime=composition.runtime, limit=composition.limit,
        ))))
        row = dict(
            schema=1, declaration_path=files[0], config_path=files[1],
            annotation=dict(path=annotation_path, sha256=annotation_pin),
            rerank=dict(path=str(rerank_path), sha256=rerank_pin),
            count=1, budget=_BUDGET, output_reserve=_OUTPUT_RESERVE, deadline_ms=_DEADLINE_MS,
        )
        for name in ("gateway_current", "rerank_current"):
            row[name] = dict(path=current_files[f"{name}_path"],
                             sha256=current_files[f"expected_{name}_sha256"])
        yield SimpleNamespace(
            snapshot=snapshot, gateway=gateway, question=question, row=row, approved=approved,
            transport=transport,
            cleanup=cleanup, route=route, chosen=chosen, encoder_path=str(resident["enc_path"]),
            resident=resident,
            collaborator=collaborator, policy_root=policy_root, policy_documents=documents,
        )


def _run_plan(fixture, tmp_path, native_pin, *, warmup=None):
    batch = fixture.snapshot.get("batch")
    if batch is None:
        batch = _job_batch(tmp_path, fixture.snapshot, native_pin)
    else:
        assert native_pin == fixture.snapshot["native_pin"]
    row = dict(fixture.row, batch=batch)
    path = fixture.approved / "launch.json"
    pin = _write(path, _wire(row))
    evidence_calls, gateway_calls = [], []

    def count_evidence(sequence, end):
        evidence_calls.append((sequence, end))
        return answer_fixture._character_count(sequence)

    def count_gateway(payload, end):
        gateway_calls.append((payload, end))
        return checked.gateway_fixture.count_units(payload)

    counter = GatewayTextCountDeclaration(
        fixture.route.route_identity, fixture.chosen.runtime_scope,
        checked.gateway_fixture.POLICY, checked.gateway_fixture.SYNTHETIC_BUILD,
        answer_fixture.RENDER_CAPACITY, 16_384, GatewayTextCounterWithEnd(count_gateway),
    )
    artifact = sha256(b"synthetic-pdf-count-artifact").hexdigest()
    preprocessing = "synthetic-pdf-count-preprocessing"
    grouping = "synthetic-pdf-grouped-count"
    approval = ServingPlanCountApproval(
        plan_sha256=pin, route_identity=counter.route_identity, runtime_scope=counter.runtime_scope,
        tokenizer_artifact_sha256=artifact, preprocessing_identity=preprocessing,
        grouped_excerpt_policy=grouping, gateway_tokenizer_policy=counter.tokenizer_policy,
        template_build_id=counter.template_build_id, context_capacity=counter.context_capacity,
        payload_cap_bytes=counter.payload_cap_bytes,
    )
    evidence = EvidenceCountRole(
        tokenizer_artifact_sha256=artifact, preprocessing_identity=preprocessing,
        grouped_excerpt_policy=grouping, counter=EvidenceSequenceCounterWithEnd(count_evidence),
    )
    gateway = GatewayCountRole(
        tokenizer_artifact_sha256=artifact, preprocessing_identity=preprocessing,
        declaration=counter,
    )
    owner = plan_run.ServingPlanRunOwner(warmup=warmup)
    fixture.startup_end = time.monotonic() + 28.0
    fixture.evidence_calls = evidence_calls
    fixture.gateway_calls = gateway_calls
    fixture.run_owner = owner
    return run_serving_plan_with_approved_counts(
        owner, str(path), pin, startup_end=fixture.startup_end, approval=approval,
        evidence=evidence, gateway=gateway,
    )


def _producer_guards(monkeypatch):
    no_pdf_work(monkeypatch)
    monkeypatch.setattr(derived_store.Store, "publish", checked._unexpected)
    monkeypatch.setattr(context_model_route, "prepare_annotation_route", checked._unexpected)


def _request(path, document):
    body = json.dumps(document).encode()
    return checked.entry_fixture._raw_head("POST", path, [
        (b"Host", b"synthetic-pdf"),
        (b"Authorization", b"Bearer " + answer_fixture.SUPPLIED),
        (b"Content-Length", str(len(body)).encode()),
    ]) + body


def _observe_http(fixture, monkeypatch, answer_status):
    """The hooks observe release while the original listener handles both requests."""
    question = fixture.question
    requests = [
        (_request("/v1/search", _search_doc(
            question=question, limit=1, corpus_ids=["private"], product_version="v1",
        )), 200),
        (_request("/v1/answer", answer_fixture._answer_doc(
            question=question, limit=1, history=[], response_language="en",
            corpus_ids=["private"], product_version="v1",
        )), answer_status),
    ]
    state = SimpleNamespace(listeners=[], responses=[], connections=[], pairs=[], leases=[],
                            turn_error=None)
    bootstrap = launch.process.pol.bootstrap_private_listener
    turn = checked.entry_fixture.turn.serve_private_serving_turn
    acquire = checked.stores.ExistingStorePair.acquire
    lease = checked.entry.startup_lease._lease_startup_source_bindings
    connected = checked.connection.serve_online_serving_connection

    def send(listener, request_bytes):
        state.peer = fixture.cleanup.enter_context(
            socket.create_connection(listener.getsockname(), timeout=2),
        )
        state.peer.sendall(request_bytes)

    def observe_listener(*args):
        listener = bootstrap(*args)
        fixture.cleanup.callback(listener.close)
        state.listeners.append(listener)
        send(listener, requests[0][0])
        return listener

    def observe_connection(stream, **kwargs):
        state.connections.append((stream, kwargs["request_id"], kwargs["end"]))
        return connected(stream, **kwargs)

    def checked_turn(listener, **kwargs):
        result = turn(listener, **kwargs)
        assert result.connection.kind == checked.connection.KIND_COMPLETE
        index = len(state.responses)
        response = checked.source_fixture._response(state.peer, requests[index][1])
        state.responses.append(response)
        if index == 1 and answer_status == 200:
            assert response["status"] == "answered", response
            citation, = response["citations"]
            request = checked.source_fixture.journey._get(
                citation["source_path"], SOURCE_SUPPLIED,
            )
            requests.append((request, 200))
        assert all(stream.fileno() == -1 for stream, _, _ in state.connections)
        assert all(pair.original._closed and pair.derived._closed for pair in state.pairs)
        if index + 1 < len(requests):
            send(listener, requests[index + 1][0])
        else:
            signal.raise_signal(signal.SIGTERM)
        return result

    def observe_turn(listener, **kwargs):
        try:
            return checked_turn(listener, **kwargs)
        except Exception as error:
            state.turn_error = error
            raise

    def observe_pair(pair, *args):
        state.pairs.append(pair)
        return acquire(pair, *args)

    def observe_lease(*args, **kwargs):
        result = lease(*args, **kwargs)
        state.leases.append(result)
        return result

    monkeypatch.setattr(launch.process.pol, "bootstrap_private_listener", observe_listener)
    monkeypatch.setattr(checked.connection, "serve_online_serving_connection", observe_connection)
    monkeypatch.setattr(checked.entry_fixture.turn, "serve_private_serving_turn", observe_turn)
    monkeypatch.setattr(checked.stores.ExistingStorePair, "acquire", observe_pair)
    monkeypatch.setattr(
        checked.entry.startup_lease, "_lease_startup_source_bindings", observe_lease,
    )
    return state


def _exercise_native_plan(fixture, tmp_path, monkeypatch, *, answer_status, binding_fault=None):
    """Observe the checked serving path and its resource release on every outcome."""
    snapshot = fixture.snapshot
    bundle = snapshot["bundle"]
    _producer_guards(monkeypatch)
    state = _observe_http(fixture, monkeypatch, answer_status)
    supplies, rebuilt, rebound, handoffs, verified, refused = [], [], [], [], [], []
    serve = plan_run.lifetime.run_serving_operator_supply
    rebuild = context_command_builder.rebuild_command
    request_builder = evidence_original_support._request_owned_builder
    complete = context_worker._owned_source_handoff_complete
    register = Mock(wraps=addresses.register_answer_citations_guarded_at_end)

    def observe_supply(supply):
        assert supply is fixture.run_owner.pending_supply
        supplies.append(supply)
        return serve(supply)

    def observe_rebuild(inputs, plan, **kwargs):
        builder = rebuild(inputs, plan, **kwargs)
        rebuilt.append((inputs, plan, builder, kwargs["end"]))
        return builder

    def observe_request_builder(prototype, grants, restrictions):
        builder = request_builder(prototype, grants, restrictions)
        assert builder._native_page is prototype._native_page
        if binding_fault == "missing":
            builder._native_page = None
        elif binding_fault == "mismatched":
            builder._native_page = replace(
                builder._native_page,
                native_page_sha256=sha256(b"unrelated PDF binding").hexdigest(),
            )
        rebound.append((prototype, builder, grants, restrictions))
        return builder

    @contextmanager
    def observe_handoff(journal, plan, builder, **kwargs):
        if not rebound or builder is not rebound[-1][1]:
            with complete(journal, plan, builder, **kwargs) as result:
                yield result
            return
        handoffs.append((journal, plan, builder, kwargs))
        try:
            with complete(journal, plan, builder, **kwargs) as result:
                verified.append(result)
                yield result
        except context_worker.ContextWorkerError as error:
            refused.append(error.code)
            raise

    monkeypatch.setattr(plan_run.lifetime, "run_serving_operator_supply", observe_supply)
    monkeypatch.setattr(context_command_builder, "rebuild_command", observe_rebuild)
    monkeypatch.setattr(
        evidence_original_support, "_request_owned_builder", observe_request_builder,
    )
    monkeypatch.setattr(context_worker, "_owned_source_handoff_complete", observe_handoff)
    monkeypatch.setattr(addresses, "register_answer_citations_guarded_at_end", register)
    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)
    warmup = ServingEncoderWarmup()
    try:
        warmup.warm(fixture.encoder_path, read_end=time.monotonic() + 28.0)
        result = _run_plan(fixture, tmp_path, snapshot["native_pin"], warmup=warmup)
        if state.turn_error is not None:
            raise state.turn_error
        assert result is outcome.CLEAN_STOP
    finally:
        warmup.close()

    supply, = supplies
    inventory = supply.prepared.inventory
    assert (supply.count, supply.budget, supply.output_reserve, supply.deadline_seconds) == (
        1, _BUDGET, _OUTPUT_RESERVE, _DEADLINE_MS / 1000,
    )
    assert inventory.end is fixture.startup_end
    assert (inventory.snapshot_id, inventory.generation) == (snapshot["held"].data.snapshot_id, 1)
    (rebuilt_bundle, plan, builder, rebuild_end), = rebuilt
    assert rebuild_end is fixture.startup_end
    assert rebuilt_bundle.native_page.native_page_sha256 == snapshot["native_pin"]
    assert (rebuilt_bundle.revision, rebuilt_bundle.dependency, rebuilt_bundle.blocks,
            rebuilt_bundle.target, rebuilt_bundle.grants) == (
        bundle.revision, bundle.dependency, bundle.blocks, bundle.target, GRANTS,
    )
    assert rebuilt_bundle.restrictions == bundle.restrictions
    offline_owner, = snapshot["declarations"]["owners"]
    selected_owner, = inventory.owners
    assert selected_owner.builder is builder
    assert plan is selected_owner.plan_bytes and plan == offline_owner.plan_bytes
    assert selected_owner.journal_root == offline_owner.journal_root
    assert builder._native_page is rebuilt_bundle.native_page
    (startup,) = state.leases
    assert startup.snapshot.ready
    assert list(startup.revision_bindings) == [bundle.revision.revision_id]
    assert startup.revision_bindings[bundle.revision.revision_id].revision == bundle.revision
    assert snapshot["originals"].read_original(bundle.revision.revision_id) == native_pdf()

    search = state.responses[0]
    (_, search_id, _), (_, answer_id, _) = state.connections[:2]
    ends = [end for _, _, end in state.connections]
    assert all(earlier < later for earlier, later in zip(ends, ends[1:]))
    assert len({request_id for _, request_id, _ in state.connections}) == len(ends)
    assert (search["status"], search["request_id"], search["snapshot_id"]) == (
        "success", search_id, inventory.snapshot_id,
    )
    assert search["retrieval_mode"] == "contextual_hybrid_reranked" and not search["degraded"]
    hit, = search["hits"]
    assert (hit["chunk_id"], hit["document_id"], hit["document_revision"], hit["title"]) == (
        bundle.target.chunk_id, bundle.scope.document_id, bundle.revision.revision_id, TITLE,
    )
    blocks = sorted(bundle.blocks, key=lambda block: block.order)
    assert hit["excerpt"] == "".join(text for _, text in AUTHORED_PAGES)
    assert hit["source_spans"] == [
        dict(block_id=block.block_id, start=0, end=len(text), anchor=page)
        for block, (page, text) in zip(blocks, AUTHORED_PAGES, strict=True)
    ]
    assert [(block.page_ref, block.text) for block in blocks] == list(AUTHORED_PAGES)

    (prototype, request_owner, request_grants, restrictions), = rebound
    (journal, handoff_plan, handoff_builder, handoff), = handoffs
    assert prototype is builder and handoff_builder is request_owner
    assert request_owner is not prototype and request_owner._registry is builder._registry
    assert request_owner._grants is request_grants and request_grants == GRANTS
    assert request_owner._restrictions is restrictions
    assert restrictions.versions == ("v1",)
    if binding_fault is None:
        assert request_owner._native_page is builder._native_page
    elif binding_fault == "missing":
        assert request_owner._native_page is None
    else:
        assert (
            request_owner._native_page.native_page_sha256
            != builder._native_page.native_page_sha256
        )
    assert handoff["grants"] is request_grants and handoff["restrictions"] is restrictions
    assert handoff["original"] == bundle.revision and handoff["approved_blocks"] == bundle.blocks
    assert handoff["target"] == bundle.target
    assert journal is selected_owner.journal_root and handoff_plan is plan

    assert [work.request.request_id for work in fixture.collaborator.starts] == [
        search_id, answer_id,
    ]
    assert set(fixture.transport.results(OWNER)) == {search_id, answer_id}
    assert fixture.transport.live_operations() == ()

    assert fixture.run_owner.pending_supply is None and fixture.run_owner.reconcile()
    listener, = state.listeners
    assert listener.fileno() == -1
    assert all(stream.fileno() == -1 for stream, _, _ in state.connections)
    startup_pair, *request_pairs = state.pairs
    assert startup_pair.end is fixture.startup_end
    for pair, end in zip(request_pairs, ends, strict=True):
        assert pair.end is end
    for pair in state.pairs:
        checked._assert_pair_closed(pair)
    for name in ("search_store_custody", "answer_store_custody", "span_store_custody"):
        holder = getattr(supply, name)
        assert holder.pair is None and not holder._reservation.locked()
    resources = supply.prepared.resources
    assert resources.slots._active == resources.slots._answer_active == 0
    assert resources.startup_resources.resources.resident.encoder._state == "closed"
    assert tuple(signal.getsignal(number) for number in checked._SIGNALS) == dispositions

    return state, register, verified, refused


def _assert_checked_native_pdf_answer(
    native_plan, tmp_path, monkeypatch, *, expected_answer, citation_id, page_index, page, text,
):
    original_reads = []
    read_original = source_evidence.verify_original_read

    def observe_original(originals, revision, *, end):
        data = read_original(originals, revision, end=end)
        original_reads.append((revision, data, end))
        return data

    monkeypatch.setattr(source_evidence, "verify_original_read", observe_original)
    state, register, verified, refused = _exercise_native_plan(
        native_plan, tmp_path, monkeypatch, answer_status=200,
    )
    bundle = native_plan.snapshot["bundle"]
    reference, = native_plan.snapshot["held"].data.membership.references
    complete, = verified
    assert complete.job_id == reference.job_id and complete.target == bundle.target
    accepted_bytes = evidence_original_support.ca.encode_accepted(complete.accepted)
    assert sha256(accepted_bytes).hexdigest() == reference.member_sha256
    assert not refused

    _, answer, reopened = state.responses
    (_, answer_id, answer_end), (_, reopen_id, reopen_end) = state.connections[1:]
    (revision, data, _), = [read for read in original_reads if read[2] is reopen_end]
    assert revision == bundle.revision and data == native_pdf()
    register.assert_called_once()
    registry, _, pack, request_id, *_, end = register.call_args.args
    assert request_id == answer_id and end is answer_end
    assert [(record.anchor, record.excerpt_bytes, record.start, record.end)
            for record in pack.excerpts] == [
        (page, text.encode(), 0, len(text)) for page, text in AUTHORED_PAGES
    ]

    block = sorted(bundle.blocks, key=lambda block: block.order)[page_index]
    assert (block.page_ref, block.text) == (page, text)
    assert answer["status"] == "answered" and answer["answer"] == expected_answer
    assert answer["request_id"] == answer_id and reopened["request_id"] == reopen_id
    snapshot_id = native_plan.snapshot["held"].data.snapshot_id
    assert answer["snapshot_id"] == reopened["snapshot_id"] == snapshot_id
    citation, = answer["citations"]
    assert citation["id"] == citation_id and citation["product_version"] == "v1"
    assert citation["document_id"] == reopened["document_id"] == bundle.scope.document_id
    assert citation["document_revision"] == reopened["revision_id"] == bundle.revision.revision_id
    expected_span = dict(block_id=block.block_id, start=0, end=len(text))
    assert citation["source_spans"] == [expected_span]
    assert reopened["source_span"] == dict(expected_span, anchor=page)
    assert reopened["excerpt"] == text
    span_id = citation["source_path"].rsplit("/", 1)[-1]
    address = addresses.read_source_address(registry, bundle.revision.revision_id, span_id)
    assert type(address) is addresses.SourceAddressBinding
    assert citation["source_path"] == citation_registry.source_path(address.selector)

    gateway_request, = native_plan.gateway.requests
    (counted_payload, count_end), = native_plan.gateway_calls
    assert count_end <= answer_end
    assert counted_payload == gateway_request.body
    assert gateway_request.path == answer_fixture.RESPONSES_PATH
    payload = json.loads(gateway_request.body)
    assert payload["max_output_tokens"] == _OUTPUT_RESERVE
    assert payload["input"][0]["content"][0]["text"] == native_plan.question
    (sequence, evidence_end), = native_plan.evidence_calls
    assert sequence == (tuple(page_text for _, page_text in AUTHORED_PAGES),)
    assert evidence_end is answer_end
    rendered = checked.checked_fixture._rendered_evidence(native_plan.gateway)
    assert rendered == (
        'Evidence:\n'
        '[E1] version "v1" page 1 AAAA\n\n'
        '[E2] version "v1" page 2 BBBBB\n'
    )

    span = reopened["source_span"]
    print(
        "\nSynthetic native PDF demo (scripted model reply, local HTTP and original-page checks)\n"
        f"Question: {native_plan.question}\n"
        f'Answer: {answer["answer"]}\n'
        f'Citation: {citation["id"]}\n'
        f'Page anchor: {span["anchor"]}\n'
        f'Offsets: [{span["start"]}, {span["end"]})\n'
        f'Literal source:\n{reopened["excerpt"]}',
        end="",
    )
    return state


def test_checked_native_pdf_search_answer_and_reopen(native_plan, tmp_path, monkeypatch):
    _assert_checked_native_pdf_answer(
        native_plan, tmp_path, monkeypatch, expected_answer=ANSWER_TEXT,
        citation_id="E1", page_index=0, page="page:1", text="AAAA\n",
    )


@pytest.mark.parametrize(
    "native_answer", [("What does the second page say?", SECOND_PAGE_ANSWER, "E2")], ids=["E2"],
)
def test_checked_native_pdf_second_page_answer_and_reopen(native_plan, tmp_path, monkeypatch):
    _assert_checked_native_pdf_answer(
        native_plan, tmp_path, monkeypatch, expected_answer=SECOND_PAGE_ANSWER,
        citation_id="E2", page_index=1, page="page:2", text="BBBBB\n",
    )


@pytest.fixture
def cpu_query_activity(monkeypatch):
    activity = SimpleNamespace(starts=[], encodes=[])
    start = cpu_embedding_worker.CPUEmbeddingWorker._start_body
    encode = query_embedding.ResidentQueryEncoder._encode_guarded

    def observe_start(worker, *args, **kwargs):
        result = start(worker, *args, **kwargs)
        activity.starts.append(worker)
        return result

    def observe_encode(query_encoder, text, *args, **kwargs):
        result = encode(query_encoder, text, *args, **kwargs)
        activity.encodes.append((text, result))
        return result

    monkeypatch.setattr(cpu_embedding_worker.CPUEmbeddingWorker, "_start_body", observe_start)
    monkeypatch.setattr(query_embedding.ResidentQueryEncoder, "_encode_guarded", observe_encode)
    return activity


@pytest.fixture
def published_native_plan(
    cpu_query_activity, published_native, native_document, app_data, declaration,  # noqa: F811
    pdf_stores, server, tmp_path, monkeypatch,  # noqa: F811
):
    publication = published_native
    document, verified, pin = native_document
    args, target, _, approval = document
    approved = publication.authority
    assert approved.grants == GRANTS and approved.restrictions.versions == ("v1",)
    assert approved.runtime is None
    assert verified.revision.source.processing_approved
    assert verified.revision.source.redistribution_rights == "prohibited"
    with monkeypatch.context() as guards:
        _guard_transport(guards)
        selected, batch = _assert_selected_native_readback(
            document, pin, publication, app_data, dict(declaration), tmp_path,
        )
        with open_input(
            args, grants=approved.grants, restrictions=approved.restrictions,
            native_page_sha256=pin,
        ) as bundle:
            assert bundle.target == target == verified.chunks[0]
            assert bundle.native_page.native_page_sha256 == pin
            assert bundle.revision == verified.revision and bundle.blocks == verified.blocks
            assert bundle.scope == verified.scope

    row, = selected.data.row_map.rows
    member, = selected.data.membership.references
    assert (row.batch_container_id, row.batch_metadata_sha256, row.batch_row) == (
        publication.output.ref.removeprefix("sha256:"),
        sha256(publication.metadata).hexdigest(), 0,
    )
    assert row.revision_id == target.revision_id and row.chunk_id == target.chunk_id
    assert row.ordinal == member.ordinal == 0
    assert row.representation_id == json.loads(publication.metadata)["rows"][0]["representation_id"]
    assert selected.pointer.core_sha256 == sha256(selected.data.core_bytes).hexdigest()
    query = publication.query
    core = json.loads(selected.data.core_bytes)["embedding"]
    assert (core["space_id"], core["definition_fingerprint"], core["query_policy_fingerprint"]) == (
        query.space_id, query.definition_fingerprint, query.query_policy_id,
    )
    assert len(cpu_query_activity.starts) == 1
    assert cpu_query_activity.encodes == [("hello", query)]

    snapshot = dict(
        originals=publication.stores[0], root=publication.stores[2],
        held=selected, bundle=bundle, native_pin=pin, batch=batch, approval=approval,
        declarations=dict(owners=publication.owners),
    )
    yield from _native_plan(
        snapshot, pdf_stores, declaration, server, tmp_path, monkeypatch,
        ("What does the second page say?", SECOND_PAGE_ANSWER, "E2"),
    )


def test_checked_published_native_pdf_search_answer_and_reopen(
    published_native_plan, published_native, cpu_query_activity, pdf_stores,  # noqa: F811
    tmp_path, monkeypatch,
):
    fixture = published_native_plan
    publication = published_native
    manifest, _, definition, token, inventory, _ = publication.model_args
    resident = fixture.resident
    assert resident["raw"] == manifest and resident["inv"].inventory_id == inventory
    assert resident["definition"] == definition
    assert replace(resident["token"], artifact=token.artifact) == token

    scores, turns, startup_pairs = [], [], []
    activity = cpu_query_activity
    score = raw_dense_search._score
    connection = checked.connection.serve_online_serving_connection
    admit_pairs = rerank_pair_admission.admit_pairs

    def observe_score(matrix, query):
        assert matrix.shape == (1, 1024) and matrix.dtype.str == "<f4"
        assert query.shape == (1024,) and query.dtype.str == "<f4"
        assert matrix.tobytes() == publication.vector
        scores.append(query.tobytes())
        return score(matrix, query)

    def observe_connection(stream, **kwargs):
        before = (len(activity.encodes), len(scores), len(fixture.collaborator.starts))
        assert len(activity.starts) == 2
        result = connection(stream, **kwargs)
        after = (len(activity.encodes), len(scores), len(fixture.collaborator.starts))
        turns.append((kwargs["request_id"], before, after))
        return result

    def observe_pairs(definition, runtime, limit, pairs, operation_end=None):
        result = admit_pairs(definition, runtime, limit, pairs, operation_end=operation_end)
        if operation_end is fixture.startup_end:
            assert definition == pdf_stores[3].reranker_pair
            assert runtime == pdf_stores[3].native_runtime
            assert len(result) == 1 and not fixture.collaborator.starts
            startup_pairs.extend(result)
        return result

    monkeypatch.setattr(raw_dense_search, "_score", observe_score)
    monkeypatch.setattr(checked.connection, "serve_online_serving_connection", observe_connection)
    monkeypatch.setattr(rerank_pair_admission, "admit_pairs", observe_pairs)
    monkeypatch.setattr(
        private_enriched_batch_production, "produce_enriched_batch", checked._unexpected,
    )
    monkeypatch.setattr(raw_snapshot_publication, "publish_enriched_directory", checked._unexpected)
    state = _assert_checked_native_pdf_answer(
        fixture, tmp_path, monkeypatch, expected_answer=SECOND_PAGE_ANSWER,
        citation_id="E2", page_index=1, page="page:2", text="BBBBB\n",
    )

    assert len(startup_pairs) == 1
    assert turns == [
        (request_id, before, after)
        for (_, request_id, _), (before, after) in zip(
            state.connections,
            (((1, 0, 0), (2, 1, 1)), ((2, 1, 1), (3, 2, 2)), ((3, 2, 2), (3, 2, 2))),
            strict=True,
        )
    ]
    assert len(state.pairs) == 4 and len(activity.starts) == 2
    assert [worker.policy for worker in activity.starts] == [resident["worker_policy"]] * 2
    _, *request_encodes = activity.encodes
    assert [text for text, _ in request_encodes] == [fixture.question, fixture.question]
    assert scores == [result.payload for _, result in request_encodes]
    assert all(
        result.execution_record == publication.query.execution_record
        and result.execution_fingerprint == publication.query.execution_fingerprint
        and result.query_policy_id == publication.query.query_policy_id
        for _, result in request_encodes
    )


def _assert_refused_answer(fixture, state, register):
    _, answer = state.responses
    _, answer_id, _ = state.connections[-1]
    assert answer == dict(
        request_id=answer_id, code="route-internal", message="internal route failure",
    )
    register.assert_not_called()
    assert not (fixture.gateway.requests or fixture.gateway_calls or fixture.evidence_calls)


@pytest.mark.parametrize("binding_fault", ("missing", "mismatched"))
def test_checked_native_pdf_request_binding_refusal(
    native_plan, tmp_path, monkeypatch, binding_fault,
):
    state, register, verified, refused = _exercise_native_plan(
        native_plan, tmp_path, monkeypatch, answer_status=500, binding_fault=binding_fault,
    )
    assert not verified and refused == ["scope"]
    _assert_refused_answer(native_plan, state, register)


def test_checked_native_pdf_current_rights_narrowing(native_plan, tmp_path, monkeypatch):
    policy_root = native_plan.policy_root
    assert GRANTS.labels
    policy_bytes = answer_fixture.encode_policy(
        [("pdf-reader", answer_fixture.VERIFIER, answer_fixture.FULL_OPERATIONS,
          GRANTS.corpora, GRANTS.versions, ()), SOURCE_PRINCIPAL],
        native_plan.policy_documents,
    )
    receipt = policy_payload.install_policy_payload(
        policy_bytes, directory=str(policy_root), deadline_ms=30_000,
    )
    assert receipt.outcome is policy_payload.PayloadInstallOutcome.INSTALLED
    read_original = evidence_original_support.verify_original_read
    observations = []

    def observe_original(originals, revision, *, end):
        data = read_original(originals, revision, end=end)
        observations.append((revision, data, end))
        answer_fixture._publish_selection(policy_root, 2, policy_bytes)
        return data

    monkeypatch.setattr(evidence_original_support, "verify_original_read", observe_original)
    state, register, verified, refused = _exercise_native_plan(
        native_plan, tmp_path, monkeypatch, answer_status=500,
    )
    assert len(verified) == 1 and not refused
    (revision, data, end), = observations
    assert revision == native_plan.snapshot["bundle"].revision and data == native_pdf()
    assert end is state.connections[-1][2]
    _assert_refused_answer(native_plan, state, register)


def test_wrong_native_pdf_approval_refuses_before_model_dispatch(
    native_plan, tmp_path, monkeypatch,
):
    fixture = native_plan
    _producer_guards(monkeypatch)
    snapshot = fixture.snapshot
    refused = []
    real_open = context_bundle_inputs.verified_bundle_inputs
    wrong_pin = sha256(b"another synthetic PDF approval").hexdigest()
    assert wrong_pin != snapshot["native_pin"]

    @contextmanager
    def observe_bundle(*args, **kwargs):
        assert args[2:] == (snapshot["bundle_id"], snapshot["bundle"].target.chunk_id)
        assert kwargs["native_page_sha256"] == wrong_pin and kwargs["grants"] == GRANTS
        assert kwargs["end"] is fixture.startup_end
        with pytest.raises(context_bundle_inputs.BundleInputError) as error:
            with real_open(*args, **kwargs):
                pytest.fail("the wrong per-PDF approval yielded records")
        refused.append(error.value)
        raise error.value

    monkeypatch.setattr(context_bundle_inputs, "verified_bundle_inputs", observe_bundle)
    monkeypatch.setattr(context_command_builder, "rebuild_command", checked._unexpected)
    monkeypatch.setattr(launch.process.pol, "bootstrap_private_listener", checked._unexpected)
    monkeypatch.setattr(plan_run.lifetime, "run_serving_operator_supply", checked._unexpected)
    monkeypatch.setattr(checked.entry.pse.ServingResidentEncoder, "acquire", checked._unexpected)
    assert _run_plan(fixture, tmp_path, wrong_pin) is outcome.REFUSED
    (error,) = refused
    assert error.code == "media" and error.releases == ("clean", "clean")
    assert not (fixture.gateway.requests or fixture.gateway_calls or fixture.evidence_calls)
    assert fixture.collaborator.starts == []
    assert not fixture.transport.results(OWNER) and fixture.transport.live_operations() == ()
    assert fixture.run_owner.pending_supply is None
