"""Synthetic reference agreement and bounded refusals for both count roles."""

from dataclasses import FrozenInstanceError, replace

import pytest

from slaif_raggedized_helper import context_command_input
from slaif_raggedized_helper import private_online_count_reference as reference
from slaif_raggedized_helper.evidence_pack_budget import EvidenceSequenceCounterWithEnd
from slaif_raggedized_helper.private_online_serving_gateway_budget import GatewayTextCounterWithEnd
from test_private_online_serving_plan_counts import _PIN, _inputs, _synthetic_declaration

AGREEMENT = reference.CountReferenceOutcome.AGREEMENT
REFUSED = reference.CountReferenceOutcome.REFUSED
SEQUENCE = (("ž", "e\u0301"), ("🙂\r\n",))
WIRE = b'{"input":"\xc5\xbe"}'


def evidence_case(sequence=SEQUENCE, count=7):
    return reference.EvidenceCountExample(sequence=sequence, expected_count=count)


def gateway_case(payload=WIRE, count=2048):
    return reference.GatewayCountExample(payload=payload, expected_count=count)


@pytest.fixture
def comparison(monkeypatch):
    end = 101.0
    clock = [100.0]
    monkeypatch.setattr(context_command_input, "time", type(
        "SyntheticClock", (), {"monotonic": staticmethod(lambda: clock[0])},
    ))
    inputs = _inputs(_PIN, _synthetic_declaration())
    calls = []

    def fixture_counter(role, observations):
        def count(value, callback_end):
            calls.append((role, value, callback_end))
            return next(observations)
        return count

    def run(*, evidence_observations=(7,), gateway_observations=(2048,), **overrides):
        evidence = replace(inputs["evidence"], counter=EvidenceSequenceCounterWithEnd(
            fixture_counter("evidence", iter(evidence_observations)),
        ))
        gateway = inputs["gateway"]
        gateway = replace(gateway, declaration=replace(
            gateway.declaration, count_bytes=GatewayTextCounterWithEnd(
                fixture_counter("gateway", iter(gateway_observations)),
            ),
        ))
        return reference.verify_count_reference(**(dict(
            approval=inputs["approval"], evidence=evidence, gateway=gateway,
            end=end, evidence_examples=(evidence_case(),), gateway_examples=(gateway_case(),),
        ) | overrides))

    return run, calls, clock, inputs


def test_exact_order_unicode_wire_and_original_end(comparison):
    run, calls, _, _ = comparison
    reordered = SEQUENCE[::-1]
    wire_at_cap = b"x" * 4096
    assert run(
        evidence_examples=(evidence_case(), evidence_case(reordered, 0)),
        gateway_examples=(gateway_case(), gateway_case(wire_at_cap, 2049)),
        evidence_observations=(7, 0), gateway_observations=(2048, 2049),
    ) is AGREEMENT
    assert calls == [
        ("evidence", SEQUENCE, 101.0), ("evidence", reordered, 101.0),
        ("gateway", WIRE, 101.0), ("gateway", wire_at_cap, 101.0),
    ]
    assert calls[0][1] is SEQUENCE and calls[-1][1] is wire_at_cap


@pytest.mark.parametrize("role,field,value", [
    ("approval", "plan_sha256", "invalid"),
    ("approval", "context_capacity", True),
    ("approval", "preprocessing_identity", ""),
    ("approval", "template_build_id", "x" * 257),
    ("approval", "payload_cap_bytes", 1_048_577),
    ("evidence", "tokenizer_artifact_sha256", "c" * 64),
    ("gateway", "preprocessing_identity", "other"),
    ("declaration", "runtime_scope", "other"),
    ("declaration", "count_bytes", lambda payload: 2048),
])
def test_changed_profile_or_role_leaves_both_callbacks_dormant(comparison, role, field, value):
    run, calls, _, inputs = comparison
    if role == "declaration":
        gateway = inputs["gateway"]
        assert run(gateway=replace(
            gateway, declaration=replace(gateway.declaration, **{field: value}),
        )) is REFUSED
    else:
        assert run(**{role: replace(inputs[role], **{field: value})}) is REFUSED
    assert calls == []


@pytest.mark.parametrize("overrides", [
    {"evidence_examples": ()},
    {"gateway_examples": [gateway_case()]},
    {"gateway_examples": (gateway_case(),) * 9},
    {"evidence_examples": (evidence_case(), evidence_case((("x",) * 17,)))},
    {"evidence_examples": (evidence_case(), evidence_case(((),)))},
    {"evidence_examples": (evidence_case(), evidence_case((("\ud800",),)))},
    {"evidence_examples": (evidence_case(), evidence_case((("🙂" * 65_537,),)))},
    {"evidence_examples": (evidence_case(), evidence_case(count=True))},
    {"gateway_examples": (gateway_case(), gateway_case(b"x" * 4097))},
    {"gateway_examples": (gateway_case(), gateway_case(bytearray(WIRE)))},
    {"gateway_examples": (gateway_case(), gateway_case(count=2_147_483_648))},
])
def test_malformed_later_example_leaves_both_callbacks_dormant(comparison, overrides):
    run, calls, _, _ = comparison
    assert run(**overrides) is REFUSED
    assert calls == []


def test_excerpt_aggregate_boundaries(comparison):
    run, calls, _, _ = comparison
    sequence = (("🙂" * 1024,) * 16,)
    examples = (evidence_case(sequence),) * 4
    assert run(evidence_examples=examples, evidence_observations=(7,) * 4) is AGREEMENT
    calls.clear()
    assert run(evidence_examples=examples + (evidence_case(),)) is REFUSED
    assert run(evidence_examples=(
        evidence_case(((sequence[0][0] + "x",) + sequence[0][1:],)),
    ) + examples[1:]) is REFUSED
    assert calls == []


def test_wire_aggregate_and_observation_boundaries(comparison):
    run, calls, _, inputs = comparison
    gateway = inputs["gateway"]
    observations = iter((0, 2_147_483_647))
    approval = replace(inputs["approval"], payload_cap_bytes=1_048_576)
    gateway = replace(gateway, declaration=replace(
        gateway.declaration, payload_cap_bytes=approval.payload_cap_bytes,
        count_bytes=GatewayTextCounterWithEnd(lambda payload, end: next(observations)),
    ))
    payload = b"x" * approval.payload_cap_bytes
    examples = (gateway_case(payload, 0), gateway_case(payload, 2_147_483_647))
    assert run(approval=approval, gateway=gateway, gateway_examples=examples) is AGREEMENT
    calls.clear()
    assert run(
        approval=approval, gateway=gateway, gateway_examples=examples + (gateway_case(b"x"),),
    ) is REFUSED
    assert calls == []


@pytest.mark.parametrize("end", [101, 100.0, 130.01, float("inf"), float("nan")])
def test_invalid_or_expired_end_refuses_before_either_role(comparison, end):
    run, calls, _, _ = comparison
    assert run(end=end) is REFUSED
    assert calls == []


@pytest.mark.parametrize("role", ["evidence", "gateway"])
@pytest.mark.parametrize("fault", ["late", "exception", "unavailable", "mismatch", "malformed"])
def test_failed_observation_has_fixed_refusal_and_no_later_call(comparison, capsys, role, fault):
    run, calls, clock, _ = comparison

    def observations():
        if fault == "late":
            clock[0] = 101.0
            yield 7 if role == "evidence" else 2048
        elif fault == "exception":
            raise RuntimeError("synthetic private callback marker")
        else:
            yield {"unavailable": None, "mismatch": 1, "malformed": True}[fault]

    overrides = {f"{role}_observations": observations()}
    assert run(
        evidence_examples=(evidence_case(),) if role == "gateway" else (evidence_case(),) * 2,
        gateway_examples=(gateway_case(),) * 2, **overrides,
    ) is REFUSED
    assert [call[0] for call in calls] == (
        ["evidence"] if role == "evidence" else ["evidence", "gateway"]
    )
    assert capsys.readouterr() == ("", "")
    assert REFUSED.value == "refused"


def test_examples_are_frozen_and_content_quiet():
    for example in (evidence_case((("synthetic private marker",),)), gateway_case(
        b"synthetic private marker",
    )):
        with pytest.raises(FrozenInstanceError):
            example.expected_count = 1
        assert "synthetic private marker" not in repr(example)
