"""One checked loopback answer through the typed counts entry."""

from dataclasses import replace
import time
from unittest.mock import Mock

from slaif_raggedized_helper import private_online_serving_plan_run as plan_run
from slaif_raggedized_helper.config import RouteConfig
from slaif_raggedized_helper.evidence_pack_budget import EvidenceSequenceCounterWithEnd
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH, GatewayGenerator,
    gateway_backend_fingerprint,
)
from slaif_raggedized_helper.private_online_serving_gateway_budget import GatewayTextCounterWithEnd
from slaif_raggedized_helper.private_online_serving_plan_counts import (
    EvidenceCountRole,
    GatewayCountRole,
    ServingPlanCountApproval,
    run_serving_plan_with_approved_counts,
)

import test_private_online_serving_launch as checked
from test_private_online_serving_launch import (  # noqa: F401
    declaration,
    retained_proof_world,
    support_world,
)
from test_private_online_serving_plan_answer import answer_plan  # noqa: F401
from test_private_online_serving_plan_run import _holders


def test_approved_counts_refuse_mismatch_then_serve_on_same_owner(
    answer_plan, monkeypatch,  # noqa: F811
):
    fixture = answer_plan
    support = checked.checked_fixture
    server = fixture.gateway_server
    support._prefer_fixture_document(
        fixture.retained["collaborator"], fixture.retained["transport"], "Data Titre",
    )
    owner = plan_run.ServingPlanRunOwner()
    outcome = plan_run.ServingSupplyLifetimeOutcome
    evidence_calls, gateway_calls, owner_calls = [], [], []
    generation_starts = []

    def count_evidence(sequence, end):
        evidence_calls.append((sequence, end, time.monotonic()))
        return checked.answer_fixture._character_count(sequence)

    def count_gateway(payload, end):
        gateway_calls.append((payload, end, time.monotonic()))
        return checked.gateway_fixture.count_units(payload)

    route = RouteConfig(
        base_url=server.url, model=checked.entry_fixture.ROUTE_MODEL,
        timeout_seconds=checked.entry_fixture.ROUTE_TIMEOUT,
    )
    artifact = "b" * 64
    preprocessing = "synthetic-count-preprocessing"
    excerpt_policy = "synthetic-grouped-excerpt-count"
    approval = ServingPlanCountApproval(
        plan_sha256=fixture.pin, route_identity=gateway_backend_fingerprint(route),
        runtime_scope="fixture-runtime-scope",
        tokenizer_artifact_sha256=artifact, preprocessing_identity=preprocessing,
        grouped_excerpt_policy=excerpt_policy,
        gateway_tokenizer_policy=checked.gateway_fixture.POLICY,
        template_build_id=checked.gateway_fixture.SYNTHETIC_BUILD,
        context_capacity=checked.answer_fixture.RENDER_CAPACITY, payload_cap_bytes=16_384,
    )
    evidence = EvidenceCountRole(
        tokenizer_artifact_sha256=artifact, preprocessing_identity=preprocessing,
        grouped_excerpt_policy=excerpt_policy,
        counter=EvidenceSequenceCounterWithEnd(count_evidence),
    )
    gateway = GatewayCountRole(
        tokenizer_artifact_sha256=artifact, preprocessing_identity=preprocessing,
        declaration=replace(
            fixture.gateway_count, count_bytes=GatewayTextCounterWithEnd(count_gateway),
        ),
    )

    read_plan = Mock(wraps=plan_run.plan_supply.plan_file.read_approved_serving_plan)
    release = Mock(wraps=plan_run.lifetime.release_serving_operator_supply)
    real_owner_run = plan_run.ServingPlanRunOwner.run
    real_serve = plan_run.lifetime.run_serving_operator_supply
    real_generate = GatewayGenerator.generate_guarded

    def observe_generation(generator, request, *, operation_end, **options):
        clock = generator._clock
        samples = []

        def observed_clock():
            now = clock()
            samples.append(now)
            return now

        with monkeypatch.context() as observation:
            observation.setattr(generator, "_clock", observed_clock)
            result = real_generate(generator, request, operation_end=operation_end, **options)
        generation_starts.append(
            (
                operation_end, samples[0], request.deadline_seconds,
                generator._config.deadline_seconds,
            ),
        )
        return result

    def observe_owner(caller, path, pin, **kwargs):
        owner_calls.append(caller)
        assert kwargs["startup_end"] is startup_end
        return real_owner_run(caller, path, pin, **kwargs)

    def observe_serving(supply):
        assert supply is owner.pending_supply and supply.count_sequence is evidence.counter
        assert evidence_calls == gateway_calls == server.requests == []
        fixture.prepared = supply.prepared
        fixture.bundle = supply.prepared.resources
        fixture.slots = fixture.bundle.slots
        fixture.holders = _holders(supply)
        fixture.deps = {"span_store_custody": supply.span_store_custody}
        fixture.guarded = support._guarded_observations(monkeypatch, fixture)
        fixture.state = checked._observe_checked_answer_launch(
            fixture, monkeypatch, single_request=support._question(),
        )
        return real_serve(supply)

    monkeypatch.setattr(GatewayGenerator, "generate_guarded", observe_generation)
    monkeypatch.setattr(plan_run.ServingPlanRunOwner, "run", observe_owner)
    monkeypatch.setattr(plan_run.plan_supply.plan_file, "read_approved_serving_plan", read_plan)
    monkeypatch.setattr(plan_run.lifetime, "run_serving_operator_supply", observe_serving)
    monkeypatch.setattr(plan_run.lifetime, "release_serving_operator_supply", release)

    startup_end = time.monotonic() + 28.0
    inputs = dict(startup_end=startup_end, approval=approval, gateway=gateway)
    mismatched = replace(evidence, grouped_excerpt_policy="other-synthetic-grouping")
    run = run_serving_plan_with_approved_counts
    assert run(owner, fixture.path, fixture.pin, evidence=mismatched, **inputs) is outcome.REFUSED
    read_plan.assert_not_called()
    release.assert_not_called()
    assert owner_calls == evidence_calls == gateway_calls == server.requests == []
    assert owner.pending_supply is None and owner.reconcile() is False

    result = run(owner, fixture.path, fixture.pin, evidence=evidence, **inputs)
    assert owner_calls == [owner]
    assert result is outcome.CLEAN_STOP
    read_plan.assert_called_once_with(fixture.path, fixture.pin, startup_end)
    assert read_plan.call_args.args[2] is startup_end
    assert owner.pending_supply is None and owner.reconcile() is True
    assert release.call_count == 1
    assert fixture.evidence_counts == fixture.rendered == []

    state = fixture.state
    (stream, request_id, operation_end), = state.connections
    assert operation_end is not startup_end and state.deliveries[0] is operation_end
    listener, = state.listeners
    assert listener.fileno() == stream.fileno() == -1
    for pair in state.pairs:
        checked._assert_pair_closed(pair)
    assert fixture.bundle.startup_resources.resources.resident.encoder._state == "closed"

    block = fixture.world["data_block"]
    (sequence, evidence_end, evidence_at), = evidence_calls
    (payload, dispatch_end, gateway_at), = gateway_calls
    assert sequence == ((block.text,),) and evidence_end is operation_end
    (generation_end, started_at, request_duration, configured_duration), = generation_starts
    assert generation_end is operation_end
    assert request_duration == fixture.row["deadline_ms"] / 1_000
    assert request_duration < configured_duration
    expected_end = min(
        operation_end, started_at + min(request_duration, configured_duration),
    )
    assert evidence_at <= started_at <= gateway_at < dispatch_end == expected_end
    request, = server.requests
    assert type(payload) is bytes and (request.path, request.body) == (RESPONSES_PATH, payload)
    assert support._rendered_evidence(server) == f'Evidence:\n[E1] version "1" {block.text}'

    answer, = state.responses
    citation, = answer["citations"]
    (pack, registration, registered_id), = fixture.guarded.registrations
    excerpt, = pack.excerpts
    address, = registration.bindings
    assert answer["status"] == "answered" and answer["request_id"] == registered_id == request_id
    assert citation["id"] == "E1" and excerpt.excerpt_bytes == block.text.encode()
    assert citation["source_path"] == support.citation_registry.source_path(address.selector)
    assert citation["source_spans"] == [
        {"block_id": block.block_id, "start": 0, "end": len(block.text)},
    ]
