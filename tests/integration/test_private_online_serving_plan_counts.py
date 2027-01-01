"""Checked startup and bounded refusals for an approved cooperative count pair."""

from dataclasses import FrozenInstanceError, replace
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import context_command_input
from slaif_raggedized_helper import private_online_serving_plan_counts as counts
from slaif_raggedized_helper import private_online_serving_plan_run as plan_run
from slaif_raggedized_helper.evidence_pack_budget import EvidenceSequenceCounterWithEnd
from slaif_raggedized_helper.private_online_serving_gateway_budget import (
    GatewayTextCountDeclaration,
    GatewayTextCounterWithEnd,
)

from test_private_online_serving_launch import (  # noqa: F401
    declaration, retained_proof_world, support_world,
)
from test_private_online_serving_plan_answer import answer_plan  # noqa: F401

Outcome = plan_run.ServingSupplyLifetimeOutcome
_PIN = "a" * 64
_ARTIFACT = "b" * 64
_PATH = "/synthetic/count-plan.json"


class _String(str):
    pass


class _Float(float):
    pass


class _ForeignOwner(plan_run.ServingPlanRunOwner):
    pass


def _dormant(*args, **kwargs):
    pytest.fail("the bounded test reached an operation expected to stay dormant")


def _synthetic_declaration():
    return GatewayTextCountDeclaration(
        "sha256:" + "c" * 64, "synthetic-runtime", "synthetic-wire-policy",
        "synthetic-build", 2048, 4096, GatewayTextCounterWithEnd(_dormant),
    )


def _inputs(pin, gateway_declaration):
    approval = counts.ServingPlanCountApproval(
        plan_sha256=pin,
        route_identity=gateway_declaration.route_identity,
        runtime_scope=gateway_declaration.runtime_scope,
        tokenizer_artifact_sha256=_ARTIFACT,
        preprocessing_identity="synthetic-preprocessing",
        grouped_excerpt_policy="synthetic-grouped-excerpt-policy",
        gateway_tokenizer_policy=gateway_declaration.tokenizer_policy,
        template_build_id=gateway_declaration.template_build_id,
        context_capacity=gateway_declaration.context_capacity,
        payload_cap_bytes=gateway_declaration.payload_cap_bytes,
    )
    evidence = counts.EvidenceCountRole(
        tokenizer_artifact_sha256=_ARTIFACT,
        preprocessing_identity="synthetic-preprocessing",
        grouped_excerpt_policy="synthetic-grouped-excerpt-policy",
        counter=EvidenceSequenceCounterWithEnd(_dormant),
    )
    gateway = counts.GatewayCountRole(
        tokenizer_artifact_sha256=_ARTIFACT,
        preprocessing_identity="synthetic-preprocessing",
        declaration=gateway_declaration,
    )
    return dict(approval=approval, evidence=evidence, gateway=gateway)


@pytest.fixture
def preflight(monkeypatch):
    owner = plan_run.ServingPlanRunOwner()
    end = time.monotonic() + 28.0
    inputs = _inputs(_PIN, _synthetic_declaration())
    monkeypatch.setattr(plan_run.ServingPlanRunOwner, "run", _dormant)
    monkeypatch.setattr(plan_run.plan_supply.plan_file, "read_approved_serving_plan", _dormant)

    def run(*, supplied_owner=owner, path=_PATH, pin=_PIN, startup_end=end, **overrides):
        result = counts.run_serving_plan_with_approved_counts(
            supplied_owner, path, pin, startup_end=startup_end, **(inputs | overrides),
        )
        assert result is Outcome.REFUSED
        assert owner.pending_supply is None and owner.reconcile() is False

    return inputs, run


@pytest.mark.parametrize("role,field,value", [
    pytest.param("approval", "plan_sha256", "d" * 64, id="approved-plan-pin"),
    pytest.param("evidence", "tokenizer_artifact_sha256", "d" * 64, id="evidence-artifact"),
    pytest.param("gateway", "tokenizer_artifact_sha256", "d" * 64, id="gateway-artifact"),
    pytest.param("evidence", "preprocessing_identity", "other", id="evidence-preprocessing"),
    pytest.param("gateway", "preprocessing_identity", "other", id="gateway-preprocessing"),
    pytest.param("evidence", "grouped_excerpt_policy", "other", id="grouped-excerpt-policy"),
    pytest.param("declaration", "route_identity", "sha256:" + "d" * 64, id="route"),
    pytest.param("declaration", "runtime_scope", "other", id="runtime"),
    pytest.param("declaration", "tokenizer_policy", "other", id="gateway-policy"),
    pytest.param("declaration", "template_build_id", "other", id="template-build"),
    pytest.param("declaration", "context_capacity", 2049, id="context-capacity"),
    pytest.param("declaration", "payload_cap_bytes", 4097, id="payload-cap"),
])
def test_one_field_mismatch_refuses_before_owner_use(preflight, role, field, value):
    inputs, run = preflight
    if role == "declaration":
        gateway = inputs["gateway"]
        run(gateway=replace(gateway, declaration=replace(gateway.declaration, **{field: value})))
    else:
        run(**{role: replace(inputs[role], **{field: value})})


@pytest.mark.parametrize("field,value", [
    pytest.param("tokenizer_artifact_sha256", "B" * 64, id="uppercase-artifact"),
    pytest.param("tokenizer_artifact_sha256", "b" * 64 + "\n", id="artifact-trailing-byte"),
    pytest.param("preprocessing_identity", "", id="empty-preprocessing"),
    pytest.param("preprocessing_identity", "p" * 257, id="oversized-preprocessing"),
    pytest.param("grouped_excerpt_policy", _String("policy"), id="non-exact-policy-type"),
])
def test_matching_malformed_identity_refuses(preflight, field, value):
    inputs, run = preflight
    change = {field: value}
    approval = replace(inputs["approval"], **change)
    evidence = replace(inputs["evidence"], **change)
    gateway = inputs["gateway"]
    if field != "grouped_excerpt_policy":
        gateway = replace(gateway, **change)
    run(approval=approval, evidence=evidence, gateway=gateway)


@pytest.mark.parametrize("field,approval_value,supplied_value", [
    pytest.param("runtime_scope", "scope", _String("scope"), id="non-exact-scope-type"),
    pytest.param("context_capacity", 1, True, id="bool-counter-capacity"),
    pytest.param("context_capacity", 0, 0, id="zero-capacity"),
    pytest.param("payload_cap_bytes", 1_048_577, 1_048_577, id="oversized-payload-cap"),
])
def test_malformed_gateway_declaration_refuses(preflight, field, approval_value, supplied_value):
    inputs, run = preflight
    gateway = inputs["gateway"]
    gateway_declaration = replace(gateway.declaration, **{field: supplied_value})
    run(
        approval=replace(inputs["approval"], **{field: approval_value}),
        gateway=replace(gateway, declaration=gateway_declaration),
    )


@pytest.mark.parametrize("case", [
    "foreign-approval", "incomplete-approval", "incomplete-evidence", "incomplete-gateway",
    "incomplete-declaration", "unwrapped-declaration", "role-swap", "counter-swap",
    "legacy-pair", "legacy-evidence", "legacy-gateway", "incomplete-wrapper", "foreign-owner",
])
def test_malformed_role_records_refuse(preflight, case):
    inputs, run = preflight
    approval, evidence, gateway = (inputs[name] for name in ("approval", "evidence", "gateway"))
    gateway_declaration = gateway.declaration
    match case:
        case "foreign-approval":
            run(approval=SimpleNamespace(plan_sha256=approval.plan_sha256))
        case "incomplete-approval":
            run(approval=object.__new__(type(approval)))
        case "incomplete-evidence":
            run(evidence=object.__new__(type(evidence)))
        case "incomplete-gateway":
            run(gateway=object.__new__(type(gateway)))
        case "incomplete-declaration":
            run(gateway=replace(gateway, declaration=object.__new__(type(gateway_declaration))))
        case "unwrapped-declaration":
            run(gateway=gateway_declaration)
        case "role-swap":
            run(evidence=gateway, gateway=evidence)
        case "counter-swap":
            run(
                evidence=replace(evidence, counter=gateway_declaration.count_bytes),
                gateway=replace(
                    gateway, declaration=replace(gateway_declaration, count_bytes=evidence.counter),
                ),
            )
        case "legacy-pair":
            run(
                evidence=replace(evidence, counter=_dormant),
                gateway=replace(
                    gateway, declaration=replace(gateway_declaration, count_bytes=_dormant),
                ),
            )
        case "legacy-evidence":
            run(evidence=replace(evidence, counter=_dormant))
        case "legacy-gateway":
            run(gateway=replace(
                gateway, declaration=replace(gateway_declaration, count_bytes=_dormant),
            ))
        case "incomplete-wrapper":
            run(evidence=replace(evidence, counter=object.__new__(EvidenceSequenceCounterWithEnd)))
        case "foreign-owner":
            run(supplied_owner=_ForeignOwner())


@pytest.mark.parametrize("pin", [
    pytest.param("A" * 64, id="uppercase"),
    pytest.param(_PIN + "\n", id="trailing-byte"),
    pytest.param(_PIN[:-1], id="short"),
    pytest.param(_PIN.encode(), id="bytes"),
    pytest.param(_String(_PIN), id="str-subclass"),
    pytest.param("d" * 64, id="different"),
])
def test_invalid_plan_pin_refuses(preflight, pin):
    _, run = preflight
    run(pin=pin)


@pytest.mark.parametrize("end", [
    pytest.param(float("nan"), id="nan"),
    pytest.param(float("inf"), id="infinite"),
    pytest.param(-1.0, id="expired"),
    pytest.param(10, id="int"),
    pytest.param(True, id="bool"),
    pytest.param(_Float(10.0), id="float-subclass"),
    pytest.param("too-far", id="beyond-startup-window"),
])
def test_invalid_startup_end_refuses_before_local_checks(preflight, monkeypatch, end):
    _, run = preflight
    monkeypatch.setattr(counts, "_root_path_ok", _dormant)
    run(startup_end=time.monotonic() + 60.0 if end == "too-far" else end)


def test_invalid_plan_path_refuses(preflight):
    _, run = preflight
    run(path="relative/synthetic-plan.json")


def test_startup_end_spent_during_preflight_refuses(preflight, monkeypatch):
    _, run = preflight
    samples = iter((100.0, 105.0))
    monkeypatch.setattr(context_command_input, "time", SimpleNamespace(
        monotonic=lambda: next(samples),
    ))
    run(startup_end=105.0)
    assert list(samples) == []


def test_binding_records_are_frozen_slotted_and_redacted():
    records = _inputs(_PIN, _synthetic_declaration())
    for record in records.values():
        assert not hasattr(record, "__dict__")
        assert "synthetic" not in repr(record) and _PIN not in repr(record)
        assert _ARTIFACT not in repr(record) and "_dormant" not in repr(record)
    with pytest.raises(FrozenInstanceError):
        records["approval"].plan_sha256 = "d" * 64
    with pytest.raises(FrozenInstanceError):
        records["evidence"].grouped_excerpt_policy = "other"
    with pytest.raises(FrozenInstanceError):
        records["gateway"].preprocessing_identity = "other"


@pytest.mark.parametrize("case", ["clean", "pending", "interrupted"])
def test_checked_preparation_forwards_pair_and_preserves_owner_result(
    answer_plan, monkeypatch, case,  # noqa: F811
):
    fixture = answer_plan
    owner = plan_run.ServingPlanRunOwner()
    end = time.monotonic() + 28.0
    gateway_declaration = replace(
        fixture.gateway_count, count_bytes=GatewayTextCounterWithEnd(_dormant),
    )
    inputs = _inputs(fixture.pin, gateway_declaration)
    prepare = plan_run.plan_supply.prepare_approved_serving_supply
    release = plan_run.lifetime.release_serving_operator_supply
    events = []
    fault = KeyboardInterrupt("synthetic non-authoritative interruption")
    assert owner.reconcile() is False

    def observe_prepare(path, pin, **kwargs):
        assert events == []
        assert path is fixture.path and pin is fixture.pin and kwargs["startup_end"] is end
        assert kwargs["gateway_count"] is gateway_declaration
        assert kwargs["gateway_count"].count_bytes is gateway_declaration.count_bytes
        assert kwargs["count_sequence"] is inputs["evidence"].counter
        supply = prepare(path, pin, **kwargs)
        assert type(supply) is plan_run.PreparedServingOperatorSupply
        fixture.cleanup.callback(supply.startup_rerank.client.close)
        assert owner.pending_supply is None
        events.append(("prepared", supply))
        return supply

    def observe_run(supply):
        assert supply is owner.pending_supply is events[0][1]
        assert supply.count_sequence is inputs["evidence"].counter
        assert fixture.gateway_server.requests == fixture.evidence_counts == fixture.rendered == []
        events.append(("run", supply))
        if case == "interrupted":
            raise fault
        process = plan_run.lifetime.process
        return process.PrivateServingProcessOutcome(process.KIND_STOPPED, None)

    def observe_release(supply):
        assert supply is owner.pending_supply is events[0][1]
        events.append(("release", supply))
        return release(supply) if case == "clean" else False

    monkeypatch.setattr(plan_run.plan_supply, "prepare_approved_serving_supply", observe_prepare)
    monkeypatch.setattr(plan_run.lifetime, "run_serving_operator_supply", observe_run)
    monkeypatch.setattr(plan_run.lifetime, "release_serving_operator_supply", observe_release)
    run = counts.run_serving_plan_with_approved_counts
    assert run(owner, fixture.path, "d" * 64, startup_end=end, **inputs) is Outcome.REFUSED
    assert events == [] and owner.reconcile() is False

    if case == "interrupted":
        with pytest.raises(KeyboardInterrupt) as caught:
            run(owner, fixture.path, fixture.pin, startup_end=end, **inputs)
        assert caught.value is fault
    else:
        expected = Outcome.CLEAN_STOP if case == "clean" else Outcome.CLEANUP_UNCONFIRMED
        assert run(owner, fixture.path, fixture.pin, startup_end=end, **inputs) is expected

    supply = events[0][1]
    assert events == [("prepared", supply), ("run", supply), ("release", supply)]
    assert run(owner, fixture.path, fixture.pin, startup_end=end, **inputs) is Outcome.REFUSED
    assert len(events) == 3
    if case == "clean":
        assert owner.pending_supply is None
    else:
        assert owner.pending_supply is supply
    assert owner.reconcile() is True and owner.pending_supply is None
    assert all(path.read_bytes() == initial for path, initial in fixture.checked_files.items())
