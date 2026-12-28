"""Synthetic preparation, readiness and actual guarded Gateway dispatch."""

from dataclasses import replace
from datetime import datetime, timezone
import time
from types import SimpleNamespace

import pytest
from test_gateway_rendered_budget_witness import (
    POLICY,
    SYNTHETIC_BUILD,
    count_units,
    expected_payload,
    loopback_scenario,
    make_config,
    make_observation,
    make_request,
)
from test_private_evidence_guarded_answer_fixture import (
    ANSWER_TEXT,
    ANSWERED_JSON,
    DEADLINE,
    HISTORY,
    QUESTION,
    REQUEST_ID,
    RESERVE,
    _authority_for,
    _identity_provider,
    _rendered_request,
    _setup,
    dual_world,  # noqa: F401
)
from test_qualification_composition import spec_dict

from slaif_raggedized_helper import private_evidence_generation as generation
from slaif_raggedized_helper import private_evidence_release as release
from slaif_raggedized_helper import private_online_serving_gateway as owner
from slaif_raggedized_helper import private_online_serving_status as status
from slaif_raggedized_helper.config import GeneratorConfig, RaggedizedConfig
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayGenerator,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.qualification.contracts import TrialEvidence
from slaif_raggedized_helper.qualification.runner import run_trial
from slaif_raggedized_helper.qualification.spec import TrialSpec
from slaif_raggedized_helper.schema import CompletionOutcome, QualificationRecord


SYNTHETIC_TIME = datetime(2026, 1, 1, tzinfo=timezone.utc)
SYNTHETIC_ROUTE = "http://127.0.0.1:1/v1"


def _association(config):
    declared = status.nominal_route_evidence(config.route)
    selected = status.ServingStatusSelection(
        serving_mode=status.SERVING_MODE_ONLINE, snapshot_id="sha256:" + "a" * 64,
        policy_epoch=3, route_identity=declared.route_identity,
        code_scope="fixture-code", model_scope="fixture-model", runtime_scope="fixture-runtime",
    )
    return selected, declared


def _synthetic_current(selection, declared):
    # An in-memory synthetic non-authoritative shape of accepted evidence.
    record = QualificationRecord(
        test_name=status.GATEWAY_QUALIFICATION_TEST_NAME, mode="live", status="pass",
        code_scope=selection.code_scope, model_scope=selection.model_scope,
        runtime_scope=selection.runtime_scope, recorded_at=SYNTHETIC_TIME,
    )
    observation = status.GatewayObservation(
        declared.route_identity, selection.policy_epoch, True,
        replace(declared, qualification=record),
    )
    return owner.ServingGatewayEvidence(observation, selection.runtime_scope)


def _budget(selection, observe, capacity=512):
    route = GatewayRenderedBudgetRoute(capacity, POLICY, SYNTHETIC_BUILD, observe)
    return owner.ServingGatewayBudget(selection.route_identity, selection.runtime_scope, route)


def _unobserved(*args):
    pytest.fail("synthetic setup reached an operation-owned collaborator")


def _assert_unavailable(result, selection, declared):
    assert type(result.generator) is GatewayGenerator
    assert result.observation == status.GatewayObservation(
        declared.route_identity, selection.policy_epoch, False, declared,
    )
    assert result.generator.generate_guarded(
        make_request(), operation_end=time.monotonic() + 1.0,
    ).outcome is CompletionOutcome.FAILED


def test_preparation_preserves_matching_evidence_and_guarded_dispatch(dual_world, server):  # noqa: F811
    d = dual_world
    pin_owner, held, source, first, second, pack = _setup(d)
    try:
        srv = loopback_scenario(server, answer_text=ANSWERED_JSON)
        config = make_config(srv.url, max_retries=0)
        selected, declared = _association(config)
        current = _synthetic_current(selected, declared)
        request, _ = _rendered_request(first, second)
        expected = expected_payload(request, config)
        exact_count = count_units(expected)
        capacity = exact_count + RESERVE
        reads = []
        previous = []
        mode = "fit"

        def observe(request, payload, render_attempt):
            reads.append((request.request_id, payload, render_attempt))
            if mode == "stale":
                return previous[0]
            observation = make_observation(
                payload, request_id=request.request_id,
                backend_fingerprint=declared.route_identity, capacity=capacity,
                render_attempt=render_attempt,
                prompt_tokens=exact_count + (1 if mode == "oversized" else 0),
            )
            previous.append(observation)
            return observation

        provider = _budget(selected, observe, capacity)
        end = time.monotonic() + 30.0
        prepared = owner.prepare_serving_gateway(
            config, selected, declared, end=end, budget=provider, current=current,
        )
        assert type(prepared) is owner.PreparedServingGateway
        assert type(prepared.generator) is GatewayGenerator
        assert prepared.generator._config is config
        assert prepared.generator._transport is None
        assert prepared.generator._rendered_budget is provider.route
        assert prepared.end is end
        assert prepared.observation is current.observation
        assert prepared.observation.route_evidence.qualification.recorded_at is SYNTHETIC_TIME
        assert prepared.observation.ready is True
        assert declared.qualification is None
        assert (srv.count(RESPONSES_PATH), reads) == (0, [])

        authority, authority_calls = _identity_provider(
            {"x": [_authority_for(d, "x")], "y": [_authority_for(d, "y")]},
        )
        operation_end = time.monotonic() + 30.0
        guard = release.build_release_guard(
            pin_owner=pin_owner, held_value=held, catalog_id=source.catalog_id,
            pack=pack, operation_end=operation_end, authorization_provider=authority,
        )
        answer = generation.generate_evidence_answer(
            question=QUESTION, history=HISTORY, pack=pack, request_id=REQUEST_ID,
            generator=prepared.generator, release_guard=guard, operation_end=operation_end,
            output_reserve=RESERVE, deadline_seconds=DEADLINE,
        )
        assert type(answer) is generation.EvidenceAnswer and answer.answer == ANSWER_TEXT
        assert [citation.association.short_id for citation in answer.citations] == ["E1", "E2"]
        assert [(phase, admission.document_id) for phase, admission in authority_calls] == [
            ("before_exposure", "x"), ("before_exposure", "y"),
            ("after_completion", "x"), ("after_completion", "y"),
        ]
        assert srv.count(RESPONSES_PATH) == 1
        assert srv.requests[0].body == expected

        for mode, reason in [("stale", "render-attempt binding"), ("oversized", "exceeds")]:
            result = prepared.generator.generate_guarded(request, operation_end=operation_end)
            assert result.outcome is CompletionOutcome.FAILED and reason in result.error
            assert srv.count(RESPONSES_PATH) == 1
        assert len(reads) == 3 and len({attempt for _, _, attempt in reads}) == 3
        assert all((request_id, payload) == (REQUEST_ID, expected)
                   for request_id, payload, _ in reads)
    finally:
        pin_owner.close()


@pytest.mark.parametrize("case", [
    "missing", "unready", "stale_epoch", "runtime_mismatch", "gateway_route_mismatch",
    "evidence_route_mismatch", "api_mismatch", "mock", "failed", "unrelated_test",
    "code_scope_mismatch", "model_scope_mismatch", "record_runtime_mismatch", "no_qualification",
    "partly_initialized", "missing_budget", "foreign_budget", "budget_route_mismatch",
    "budget_runtime_mismatch", "oversized_budget", "partly_initialized_budget",
])
def test_unavailable_evidence_or_budget_keeps_guarded_adapter_closed(case, monkeypatch):
    config = make_config(SYNTHETIC_ROUTE)
    selected, declared = _association(config)
    current = _synthetic_current(selected, declared)
    observation = current.observation
    evidence = observation.route_evidence
    record = evidence.qualification
    other = status.nominal_route_evidence(make_config("http://127.0.0.1:2/v1").route)
    provider = _budget(selected, _unobserved)
    observation_deltas = {
        "unready": {"ready": False}, "stale_epoch": {"policy_epoch": 2},
        "gateway_route_mismatch": {"route_identity": other.route_identity},
    }
    record_deltas = {
        "mock": {"mode": "mock"}, "failed": {"status": "fail"},
        "unrelated_test": {"test_name": "fixture-other"},
        "code_scope_mismatch": {"code_scope": "other-code"},
        "model_scope_mismatch": {"model_scope": "other-model"},
        "record_runtime_mismatch": {"runtime_scope": "other-runtime"},
    }
    if case in observation_deltas:
        current = replace(current, observation=replace(observation, **observation_deltas[case]))
    elif case in record_deltas:
        evidence = replace(evidence, qualification=record.model_copy(update=record_deltas[case]))
        current = replace(current, observation=replace(observation, route_evidence=evidence))
    elif case in ("evidence_route_mismatch", "api_mismatch", "no_qualification"):
        delta = {"evidence_route_mismatch": {"route_identity": other.route_identity},
                 "api_mismatch": {"api": "native"}, "no_qualification": {"qualification": None}}
        current = replace(current, observation=replace(observation,
                          route_evidence=replace(evidence, **delta[case])))
    elif case == "runtime_mismatch":
        current = replace(current, runtime_scope="other-runtime")
    elif case == "missing":
        current = None
    elif case == "partly_initialized":
        current = owner.ServingGatewayEvidence(object.__new__(status.GatewayObservation),
                                               selected.runtime_scope)
    elif case == "missing_budget":
        provider = None
    elif case == "foreign_budget":
        provider = provider.route
    elif case == "budget_route_mismatch":
        provider = replace(provider, route_identity=other.route_identity)
    elif case == "budget_runtime_mismatch":
        provider = replace(provider, runtime_scope="other-runtime")
    elif case == "oversized_budget":
        provider = _budget(selected, _unobserved, config.context_expected_tokens + 1)
    elif case == "partly_initialized_budget":
        provider = replace(provider, route=object.__new__(GatewayRenderedBudgetRoute))
    else:
        pytest.fail("unknown local test case")

    monkeypatch.setattr(GatewayTransport, "__init__", _unobserved)
    prepared = owner.prepare_serving_gateway(
        config, selected, declared, end=time.monotonic() + 3.0, budget=provider, current=current,
    )
    _assert_unavailable(prepared, selected, declared)


@pytest.mark.parametrize("observed", [False, True])
def test_approved_fallback_preserves_the_selected_gateway(observed, monkeypatch):
    configuration = GeneratorConfig.model_validate({
        **make_config(SYNTHETIC_ROUTE).model_dump(),
        "degradation": {"enabled": True, "allow": [{"name": "fixture-fallback"}]},
        "fallback": "fixture-fallback",
    })
    selected, declared = _association(configuration)
    current = _synthetic_current(selected, declared) if observed else None
    monkeypatch.setattr(GatewayTransport, "__init__", _unobserved)
    prepared = owner.prepare_serving_gateway(
        configuration, selected, declared, end=time.monotonic() + 3.0,
        budget=_budget(selected, _unobserved), current=current,
    )
    assert type(prepared.generator) is GatewayGenerator
    assert prepared.generator._config is configuration
    assert prepared.generator._config.fallback == "fixture-fallback"
    if observed:
        assert prepared.observation is current.observation
    else:
        _assert_unavailable(prepared, selected, declared)


def test_existing_synthetic_trial_cannot_supply_current_qualification(monkeypatch):
    config = make_config(SYNTHETIC_ROUTE)
    selected, declared = _association(config)
    code, document = run_trial(
        RaggedizedConfig(schema_version=1, generator=config),
        TrialSpec.model_validate(spec_dict(declared_model=config.route.model)), synthetic=True,
    )
    assert code == 0
    trial = TrialEvidence.model_validate(document)
    assert trial.status == "complete" and trial.qualification_status == "NOT_QUALIFIED"
    monkeypatch.setattr(GatewayTransport, "__init__", _unobserved)
    current = owner.ServingGatewayEvidence(
        status.GatewayObservation(declared.route_identity, selected.policy_epoch, True,
                                  replace(declared, qualification=trial)),
        selected.runtime_scope,
    )
    prepared = owner.prepare_serving_gateway(
        config, selected, declared, end=time.monotonic() + 3.0,
        budget=_budget(selected, _unobserved), current=current,
    )
    _assert_unavailable(prepared, selected, declared)


@pytest.mark.parametrize("case", ["foreign_config", "missing_route", "different_route",
                                 "qualified_declaration", "different_selection", "malformed_end",
                                 "spent_end", "late_end", "missing_supplied", "malformed_supplied"])
def test_setup_and_original_end_refuse_without_transport(case, monkeypatch):
    config = make_config(SYNTHETIC_ROUTE)
    selected, declared = _association(config)
    current = _synthetic_current(selected, declared)
    end = time.monotonic() + 3.0
    supplied = None
    if case == "foreign_config":
        config = SimpleNamespace(route=config.route)
    elif case == "missing_route":
        config = config.model_copy(update={"route": None})
    elif case == "different_route":
        config = make_config("http://127.0.0.1:2/v1")
    elif case == "qualified_declaration":
        declared = current.observation.route_evidence
    elif case == "different_selection":
        selected = replace(selected, route_identity="sha256:" + "f" * 64)
    elif case == "malformed_end":
        end = True
    elif case == "spent_end":
        end = time.monotonic() - 0.1
    elif case == "late_end":
        config = config.model_copy(update={"api_key_ref": "fixture-reference"})
        supplied = "synthetic non-authoritative marker"
        ticks = iter([end - 0.01, end])
        monkeypatch.setattr(owner, "monotonic", lambda: next(ticks))
    elif case == "missing_supplied":
        config = config.model_copy(update={"api_key_ref": "fixture-reference"})
    elif case == "malformed_supplied":
        supplied = "synthetic non-authoritative marker\n"

    monkeypatch.setattr(GatewayTransport, "__init__", _unobserved)
    with pytest.raises(owner.ServingGatewayPreparationError) as refused:
        owner.prepare_serving_gateway(
            config, selected, declared, end=end, budget=_budget(selected, _unobserved),
            current=current, api_key=supplied,
        )
    assert refused.value.__context__ is None and refused.value.__cause__ is None
    assert str(refused.value) == "private serving Gateway preparation refused"
    _assert_preparation_frame_clear(refused.value)


def _assert_preparation_frame_clear(error):
    matches = []
    trace = error.__traceback__
    while trace is not None:
        if trace.tb_frame.f_code is owner.prepare_serving_gateway.__code__:
            matches.append(trace.tb_frame.f_locals)
        trace = trace.tb_next
    frame, = matches
    assert all(frame[name] is None for name in ("api_key", "generator", "result"))


def test_final_clock_interruption_preserves_identity_and_clears_preparation(monkeypatch):
    class SyntheticInterruption(BaseException):
        pass

    config = GeneratorConfig.model_validate({
        **make_config(SYNTHETIC_ROUTE).model_dump(), "api_key_ref": "fixture-reference",
    })
    selected, declared = _association(config)
    end = time.monotonic() + 3.0
    interrupted = SyntheticInterruption()
    observations = []

    def final_clock():
        observations.append(True)
        if len(observations) == 1:
            return end - 1.0
        raise interrupted

    monkeypatch.setattr(owner, "monotonic", final_clock)
    monkeypatch.setattr(GatewayTransport, "__init__", _unobserved)
    with pytest.raises(SyntheticInterruption) as caught:
        owner.prepare_serving_gateway(
            config, selected, declared, end=end, api_key="synthetic non-authoritative marker",
        )
    assert caught.value is interrupted and len(observations) == 2
    _assert_preparation_frame_clear(interrupted)
