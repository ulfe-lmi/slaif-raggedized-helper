"""Checked plan, authorized loopback answer, literal source, and quiescent release."""

from contextlib import ExitStack
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import signal
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper.config import RaggedizedConfig
from slaif_raggedized_helper import private_online_serving_plan_supply as plan_supply
from slaif_raggedized_helper import private_online_serving_supply_lifetime as lifetime
from slaif_raggedized_helper import private_online_serving_supply_release as supply_release

import test_private_online_serving_annotation_authority as authority
import test_private_online_serving_launch as checked
from test_private_online_serving_launch import (  # noqa: F401
    declaration, retained_proof_world, short_titled_product, support_world,
)
from test_private_online_serving_plan import _wire, _write
from test_private_online_serving_plan_supply import _STAGES, _SUPPLY_STAGES, _track
from test_private_online_serving_rerank_declaration import _wire_declaration
from test_private_online_serving_supply_journey import _approved_files
from test_rerank_normal_composition import OWNER

answer_fixture = checked.answer_fixture
support = checked.checked_fixture
launch = checked.launch
operator = plan_supply.supply
_OUTPUT_RESERVE = 16
_BUDGET = answer_fixture.RENDER_CAPACITY - _OUTPUT_RESERVE
_DEADLINE_MS = 20_000
_SUPPLIED_INPUT = "synthetic-plan-answer-input"


@pytest.fixture
def answer_plan(request, server, declaration, tmp_path, monkeypatch):  # noqa: F811
    published = {}
    real_publish = support.ingestion_store.publish

    def publish(originals, derived, metadata, members):
        bundle = real_publish(originals, derived, metadata, members)
        published[json.loads(metadata)["revision_id"]] = bundle
        return bundle

    with monkeypatch.context() as producer:
        producer.setattr(support.ingestion_store, "publish", publish)
        retained = request.getfixturevalue("retained_proof_world")
    retained["owner"].close()
    retained["encoder"].close()
    world, selected = retained["world"], retained["held"]
    assert set(published) == {world["rev_a"].revision_id, world["rev_b"].revision_id}
    references = support._approved_job_inputs(tmp_path / "jobs", world, published)
    batch = checked.batch_fixture
    raw_batch = batch._wire(batch._document(references))
    policy_root, policy_payload, _ = checked.source_fixture._policy(
        tmp_path, selected.data.membership.entries,
    )

    composition = retained["composition"]
    resident_root = tmp_path / "resident"
    resident_root.mkdir(mode=0o700)
    resident = checked.encoder_fixture._serving_world(
        resident_root, monkeypatch, tokenizer_path=composition.definition.artifact,
        native_runtime=composition.runtime,
    )
    gateway = checked.gateway_fixture.loopback_scenario(
        server, answer_text=answer_fixture.ANSWERED_JSON,
    )
    profiles, manifest, worker, scope, gates = checked._profile_inputs(
        composition.worker.tokenizer_fingerprint,
    )
    worker = replace(worker, epoch=1)
    selection = composition.profile.selection

    approved = tmp_path / "plan"
    approved.mkdir(mode=0o700)
    configured_input = approved / "configured-input"
    _write(configured_input, (_SUPPLIED_INPUT + "\n").encode())
    payload = checked.entry_fixture._startup_fixture_payload()
    payload["generator"]["route"]["base_url"] = gateway.url
    payload["generator"].update(api_key_ref="selected", max_retries=0)
    payload["secrets"] = {"selected": {"kind": "file", "name": str(configured_input)}}
    payload["profiles"] = [p.model_dump(mode="json") for p in profiles.profiles]
    payload["serving_store_roots"] = {
        "originals": str(world["store_root"]), "derived": str(world["derived_root"]),
        "snapshots": str(retained["root"]),
    }
    payload["serving_process"].update(accept_wait_seconds=2.0, operation_duration_seconds=28.0)
    declaration.update(
        policy_root=str(policy_root), encoder_declaration=str(resident["enc_path"]),
        expected_snapshot_id=selected.pointer.snapshot_id,
        expected_generation=selected.pointer.generation,
        query_profile=selection.query.name, rerank_profile=selection.rerank.name,
        supported_retrieval_modes=sorted(answer_fixture.MODES),
        supported_response_languages=sorted(answer_fixture.LANGUAGES),
        aggregate_read_cap=sum(world[name].source.size for name in ("rev_a", "rev_b")),
        total_slots=2, per_principal_slots=1, address_capacity=1,
    )
    files = checked.operator_fixture._write_files(tmp_path / "approved", declaration, payload)
    snapshot = checked.entry.pss.SnapshotObservation(
        selected.pointer.snapshot_id, worker.epoch, True,
    )
    chosen, route = checked.entry.pss.configured_online_selection(
        RaggedizedConfig.model_validate(payload), snapshot, selection.rerank.name,
        selection.query.name, code_scope=declaration["code_scope"],
        model_scope=declaration["model_scope"], runtime_scope=declaration["runtime_scope"],
    )
    current = checked.entry_fixture._synthetic_current(chosen, route)
    current_files = _approved_files(
        approved, current, SimpleNamespace(worker=worker, gate_evidence=gates),
    )
    annotation_path, annotation_pin = authority._approved_file(
        tmp_path, authority._wire(authority._document(
            grants=support.GRANTS_OK.model_dump(mode="json"), restrictions=None,
            template_id=support.TEMPLATE_ID, policy=answer_fixture.v2.POLICY,
        )),
    )
    rerank_path = approved / "rerank.json"
    rerank_pin = _write(rerank_path, _wire(_wire_declaration(dict(
        private_root=str(retained["troot"]), client_exchange_cap=15.0,
        manifest=manifest, serving_scope=scope, definition=composition.definition,
        runtime=composition.runtime, limit=composition.limit,
    ))))
    row = dict(
        schema=1, declaration_path=files[0], config_path=files[1],
        batch={"path": batch._leaf(tmp_path, raw_batch), "sha256": batch._expected(raw_batch)},
        annotation={"path": annotation_path, "sha256": annotation_pin},
        rerank={"path": str(rerank_path), "sha256": rerank_pin},
        count=1, budget=_BUDGET, output_reserve=_OUTPUT_RESERVE, deadline_ms=_DEADLINE_MS,
    )
    for name in ("gateway_current", "rerank_current"):
        row[name] = {
            "path": current_files[f"{name}_path"],
            "sha256": current_files[f"expected_{name}_sha256"],
        }
    path = approved / "launch.json"
    pin = _write(path, _wire(row))
    checked_paths = {path, configured_input, *(Path(p) for p in files)}
    checked_paths.update(Path(ref["path"]) for ref in row.values() if isinstance(ref, dict))
    for ref in references:
        job = Path(ref.declaration_path)
        checked_paths.update((job, job.with_name("plan.json")))

    rendered, evidence_counts = [], []

    def count_bytes(body):
        assert type(body) is bytes and not gateway.requests
        units = checked.gateway_fixture.count_units(body)
        rendered.append((body, units))
        return units

    def count_evidence(sequence):
        assert not rendered and not gateway.requests
        units = answer_fixture._character_count(sequence)
        evidence_counts.append((sequence, units))
        return units

    counter = checked.gateway_budget.GatewayTextCountDeclaration(
        route.route_identity, chosen.runtime_scope, checked.gateway_fixture.POLICY,
        checked.gateway_fixture.SYNTHETIC_BUILD, answer_fixture.RENDER_CAPACITY,
        16_384, count_bytes,
    )
    with ExitStack() as cleanup:
        yield SimpleNamespace(
            path=str(path), pin=pin, row=row, references=references,
            checked_files={p: p.read_bytes() for p in checked_paths},
            world=world, selected=selected, retained=retained, cleanup=cleanup,
            policy_root=policy_root, policy_payload=policy_payload, gateway_server=gateway,
            gateway_count=counter, count_evidence=count_evidence, evidence_counts=evidence_counts,
            rendered=rendered,
        )


def _prepare(fixture, monkeypatch, end):
    calls, returned = [], {}
    checked_inputs = (
        ("declaration", checked.operator_fixture.checked_file, "read_serving_declaration"),
        ("config", checked.entry_fixture.cfg, "load_config"),
        ("inventory", launch.job_inputs, "prepare_serving_job_inventory"),
    )

    def before(label, args, kwargs):
        row = fixture.row
        if label == "plan":
            assert args == (fixture.path, fixture.pin, end) and args[-1] is end
        elif label in ("annotation", "rerank", "batch", "gateway_current", "rerank_current"):
            assert args == (row[label]["path"], row[label]["sha256"], end) and args[-1] is end
        elif label == "supply":
            assert args == (row["declaration_path"], row["config_path"],
                            row["batch"]["path"], row["batch"]["sha256"])
            approved = returned["annotation"]
            binding = kwargs["policy_observation"]
            assert binding._approved is approved and binding._end is kwargs["startup_end"] is end
            for field in ("grants", "restrictions", "template_id", "policy", "runtime"):
                assert kwargs[field] is getattr(approved, field)
        elif label == "declaration":
            assert args == (row["declaration_path"], end) and args[-1] is end
        elif label == "config":
            assert args == (row["config_path"],)
        elif label == "inventory":
            application, references = args
            assert application.config is returned["config"] and application.startup_end is end
            assert references is returned["batch"] and references == fixture.references
        elif label == "attachment":
            current = returned["rerank_current"]
            assert kwargs["end"] is end and kwargs["worker"] is current.worker
            assert kwargs["gate_evidence"] is current.gate_evidence

    def after(label, result):
        assert label not in returned
        returned[label] = result

    with monkeypatch.context() as preparation:
        preparation.setattr(launch.process.pol, "bootstrap_private_listener", checked._unexpected)
        preparation.setattr(launch.stores.ExistingStorePair, "acquire", checked._unexpected)
        preparation.setattr(
            checked.entry.pse.ServingResidentEncoder, "acquire", checked._unexpected,
        )
        _track(preparation, (*_STAGES, *_SUPPLY_STAGES, *checked_inputs), calls,
               before=before, after=after)
        supply = plan_supply.prepare_approved_serving_supply(
            fixture.path, fixture.pin, startup_end=end, gateway_count=fixture.gateway_count,
            count_sequence=fixture.count_evidence,
        )
    assert calls == [
        "plan", "annotation", "rerank", "supply", "declaration", "config", "batch",
        "inventory", "gateway_current", "rerank_current", "configured", "attachment",
    ]
    assert type(supply) is operator.PreparedServingOperatorSupply and supply is returned["supply"]
    assert supply.prepared.inventory is returned["inventory"]
    assert supply.prepared.policy_observation._approved is returned["annotation"]
    assert supply.prepared.policy_observation._end is end
    assert supply.startup_gateway.current is returned["gateway_current"]
    assert supply.startup_gateway.api_key == returned["configured"].value == _SUPPLIED_INPUT
    assert supply.startup_rerank is returned["attachment"]
    assert not (fixture.rendered or fixture.evidence_counts or fixture.gateway_server.requests)
    fixture.cleanup.callback(supply.startup_rerank.client.close)
    return supply


def test_checked_plan_delivers_answer_and_reopens_literal_span(answer_plan, monkeypatch):
    fixture = answer_plan
    end = time.monotonic() + 28.0
    supply = _prepare(fixture, monkeypatch, end)
    assert (supply.count, supply.budget, supply.output_reserve, supply.deadline_seconds) == (
        1, _BUDGET, _OUTPUT_RESERVE, _DEADLINE_MS / 1000,
    )
    assert supply.count_sequence is fixture.count_evidence
    fixture.prepared = supply.prepared
    fixture.bundle = supply.prepared.resources
    fixture.slots = fixture.bundle.slots
    fixture.holders = {name: getattr(supply, name) for name in (
        "search_store_custody", "answer_store_custody", "span_store_custody",
    )}
    fixture.deps = {"span_store_custody": supply.span_store_custody}
    inventory = supply.prepared.inventory
    startup = fixture.bundle.startup_resources.resources
    assert inventory.end is fixture.bundle.prepared.startup_end is end
    assert (inventory.snapshot_id, inventory.generation) == (fixture.retained["final"], 2)
    assert tuple(owner.chunk_id for owner in inventory.owners) == tuple(
        ref.chunk_id for ref in fixture.references
    )
    assert startup.resident.encoder is startup.pair.original is startup.pair.derived is None

    prototypes = support._annotation_inventory({"owners": inventory.owners})
    journal_before = support._durable_annotation_files(prototypes)
    assert len(journal_before) == 3
    transport = fixture.retained["transport"]
    prior_results = set(transport.results(OWNER))
    support._prefer_fixture_document(fixture.retained["collaborator"], transport, "Data Titre")
    guarded = support._guarded_observations(monkeypatch, fixture)
    state = checked._observe_checked_answer_launch(fixture, monkeypatch)
    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)
    calls, released_owners = [], []
    addresses, span_attempts, span_admissions, span_terminals = [], [], [], []

    run = lifetime.run_serving_operator_supply
    release = lifetime.release_serving_operator_supply
    release_owner = supply_release._release_owner
    execute_answer = checked.connection.psoa._execute_online_serving_answer_store_pair
    bootstrap = launch.process.pol.bootstrap_private_listener
    historical = checked.connection.pssp.psor.hiso
    admit_span = historical._admit_owned_historical_source
    terminal_span = historical._terminal_historical_source_release

    def observe_listener(*args):
        listener = bootstrap(*args)
        addresses.append(listener.getsockname())
        return listener

    def observe_answer(handoff, **kwargs):
        binding = kwargs["policy_observation"]
        assert binding._approved is supply.prepared.policy_observation._approved
        assert binding._end is handoff.end
        assert (kwargs["count"], kwargs["budget"], kwargs["output_reserve"]) == (
            1, _BUDGET, _OUTPUT_RESERVE,
        )
        assert kwargs["deadline_seconds"] == _DEADLINE_MS / 1000
        assert kwargs["count_sequence"] is fixture.count_evidence
        return execute_answer(handoff, **kwargs)

    def observe_span_admission(*args, **kwargs):
        _, request_id, operation_end = state.connections[-1]
        assert kwargs["end"] is operation_end
        assert supply.span_store_custody.pair is None
        span_attempts.append(request_id)
        admission, authorization = admit_span(*args, **kwargs)
        assert authorization is admission.authorization and authorization._end is operation_end
        assert authorization.selection.generation == 2
        assert admission.selector.snapshot_id == inventory.snapshot_id
        span_admissions.append((request_id, authorization))
        return admission, authorization

    def observe_span_terminal(admission, authorization, cutoff):
        _, request_id, operation_end = state.connections[-1]
        assert cutoff is operation_end
        admitted_id, admitted_authorization = span_admissions[-1]
        assert request_id == admitted_id and authorization is admitted_authorization
        assert supply.span_store_custody.pair.end is operation_end
        terminal_span(admission, authorization, cutoff)
        span_terminals.append(request_id)

    def run_once(original):
        assert original is supply
        calls.append("run")
        result = run(original)
        assert (result.kind, result.reason) == (launch.process.KIND_STOPPED, None)
        calls.append("stopped")
        return result

    def release_original(original):
        assert original is supply and calls == ["run", "stopped"]
        listener, = state.listeners
        assert state.listener_closes == [(listener, None)] and listener.fileno() == -1
        assert len(state.stops) == 1
        assert tuple(signal.getsignal(n) for n in checked._SIGNALS) == dispositions
        assert all(stream.fileno() == -1 for stream, _, _ in state.connections)
        assert fixture.slots._active == fixture.slots._answer_active == 0
        calls.append("release")
        return release(original)

    def observe_release_owner(owner):
        released_owners.append(owner)
        return release_owner(owner)

    monkeypatch.setattr(checked.connection.psoa, "_execute_online_serving_answer_store_pair",
                        observe_answer)
    monkeypatch.setattr(launch.process.pol, "bootstrap_private_listener", observe_listener)
    monkeypatch.setattr(historical, "_admit_owned_historical_source", observe_span_admission)
    monkeypatch.setattr(historical, "_terminal_historical_source_release", observe_span_terminal)
    monkeypatch.setattr(lifetime, "run_serving_operator_supply", run_once)
    monkeypatch.setattr(lifetime, "release_serving_operator_supply", release_original)
    monkeypatch.setattr(supply_release, "_release_owner", observe_release_owner)
    monkeypatch.setattr(plan_supply, "prepare_approved_serving_supply", checked._unexpected)
    result = lifetime.run_and_release_serving_supply(supply)
    assert result is lifetime.ServingSupplyLifetimeOutcome.CLEAN_STOP
    assert calls == ["run", "stopped", "release"]
    (host, port), = addresses
    assert host == "127.0.0.1" and port > 0
    assert released_owners == [*fixture.holders.values(), startup.pair, startup.resident]
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in fixture.holders.values())
    assert startup.resident.encoder._state == "closed"
    assert all(path.read_bytes() == data for path, data in fixture.checked_files.items())
    assert support._durable_annotation_files(prototypes) == journal_before

    startup_pair, answer_pair, span_pair = state.pairs
    assert startup_pair is startup.pair and startup_pair.end is end
    assert len(set(state.pairs)) == 3
    for pair in state.pairs:
        checked._assert_pair_closed(pair)
    _, request_ids, ends = zip(*state.connections, strict=True)
    answer_id, span_id, denied_id, unknown_id = request_ids
    answer_end, span_end, denied_end, unknown_end = ends
    assert len(set(request_ids)) == 4 and answer_end < span_end < denied_end < unknown_end
    assert all(cutoff is not end for cutoff in ends)
    assert answer_pair.end is answer_end and span_pair.end is span_end
    for delivered, cutoff in zip(state.deliveries, ends, strict=True):
        assert delivered is cutoff
    assert span_attempts == [span_id, denied_id, unknown_id]
    (admitted_span_id, _), = span_admissions
    assert admitted_span_id == span_id and span_terminals == [span_id]

    (admission, pin, query), = guarded.queries
    hit = query.stage.hits[0].hit
    assert admission.end is answer_end and pin.state == "CLOSED"
    nomination, = state.nominations
    reference = fixture.references[1]
    assert hit.chunk_id == fixture.world["chunk_a"].chunk_id == reference.chunk_id
    (journal, plan, job, chunk, member), = guarded.complete
    assert journal is nomination.annotation_owner.journal_root
    assert plan is nomination.annotation_owner.plan_bytes
    member_ref = fixture.selected.data.membership.references[nomination.ordinal]
    assert (job, chunk, sha256(plan).hexdigest(), member) == (
        reference.job_id, reference.chunk_id, reference.plan_sha256, member_ref.member_sha256,
    )
    (revision_id, read_end), = state.reads
    assert revision_id == hit.revision_id and read_end is answer_end
    assert guarded.events == ["verified", "pin-closed", "registered", "slot-released"]
    assert set(transport.results(OWNER)) - prior_results == {answer_id}
    assert transport.live_operations() == ()

    block = fixture.world["data_block"]
    assert fixture.evidence_counts == [(((block.text,),), len(block.text))]
    provider_request, = fixture.gateway_server.requests
    (wire_body, wire_count), = fixture.rendered
    assert provider_request.path == answer_fixture.RESPONSES_PATH
    assert wire_body == provider_request.body
    assert wire_count == (len(provider_request.body) + 3) // 4
    assert fixture.gateway_count.context_capacity == _BUDGET + _OUTPUT_RESERVE
    assert wire_count + _OUTPUT_RESERVE <= fixture.gateway_count.context_capacity
    assert json.loads(wire_body)["max_output_tokens"] == _OUTPUT_RESERVE
    rendered = support._rendered_evidence(fixture.gateway_server)
    assert rendered == f'Evidence:\n[E1] version "1" {block.text}'
    assert fixture.world["ctx_a"] != block.text

    answer, excerpt, denied, unknown = state.responses
    (pack, registration, registered_id), = guarded.registrations
    evidence, = pack.excerpts
    address, = registration.bindings
    citation, = answer["citations"]
    expected_span, = citation["source_spans"]
    original = fixture.world["rev_a"]
    assert answer["status"] == "answered" and citation["id"] == "E1"
    assert answer["request_id"] == registered_id == answer_id and excerpt["request_id"] == span_id
    assert answer["snapshot_id"] == excerpt["snapshot_id"] == inventory.snapshot_id
    assert citation["source_path"] == support.citation_registry.source_path(address.selector)
    registered_address = support.addresses.read_source_address(
        state.registry, address.revision_id, address.span_id,
    )
    assert registered_address is address
    assert citation["document_id"] == excerpt["document_id"] == "a"
    assert citation["document_revision"] == excerpt["revision_id"] == original.revision_id
    assert hit.revision_id == original.revision_id
    assert citation["product_version"] == original.source.version == "1"
    assert excerpt["excerpt"].encode() == evidence.excerpt_bytes == block.text.encode()
    assert evidence.excerpt_bytes in fixture.world["raw_a"] and evidence.anchor == block.anchor
    assert expected_span == {"block_id": block.block_id, "start": 0, "end": len(block.text)}
    assert excerpt["source_span"] == {**expected_span, "anchor": block.anchor}
    for response, request_id in ((denied, denied_id), (unknown, unknown_id)):
        assert response == {
            "request_id": request_id,
            "code": "source-unavailable",
            "message": "resource unavailable",
        }
