"""Offline agreement checks for a trusted pair of serving-plan counters."""

from dataclasses import dataclass
from enum import Enum

from .citation_registry import MAX_BLOCK_CHARS, MAX_SELECTORS
from .context_command_input import _check_end
from .private_online_serving_gateway_budget import (
    _MAX_IDENTITY_CHARS,
    _MAX_PAYLOAD_BYTES,
    _MAX_PROMPT_TOKENS,
)
from .private_online_serving_plan import _valid_pin
from .private_online_serving_plan_counts import (
    EvidenceCountRole,
    GatewayCountRole,
    ServingPlanCountApproval,
    _matches,
)
from .private_online_serving_status import _scope

_MAX_CASES_PER_ROLE = 8
_MAX_TOTAL_EXCERPTS = 64
_MAX_TOTAL_EXCERPT_BYTES = 256 * 1024
_MAX_TOTAL_WIRE_BYTES = 2 * _MAX_PAYLOAD_BYTES


@dataclass(frozen=True, slots=True, repr=False, kw_only=True)
class EvidenceCountExample:
    sequence: tuple[tuple[str, ...], ...]
    expected_count: int


@dataclass(frozen=True, slots=True, repr=False, kw_only=True)
class GatewayCountExample:
    payload: bytes
    expected_count: int


class CountReferenceOutcome(Enum):
    AGREEMENT = "agreement"
    REFUSED = "refused"


def _approved(approval, evidence, gateway):
    if (
        type(approval) is not ServingPlanCountApproval
        or type(evidence) is not EvidenceCountRole
        or type(gateway) is not GatewayCountRole
        or not _valid_pin(approval.plan_sha256)
        or not _valid_pin(approval.tokenizer_artifact_sha256)
        or type(approval.context_capacity) is not int
        or approval.context_capacity <= 0
        or type(approval.payload_cap_bytes) is not int
        or not 0 < approval.payload_cap_bytes <= _MAX_PAYLOAD_BYTES
    ):
        return False

    for identity in (
        approval.route_identity, approval.runtime_scope, approval.preprocessing_identity,
        approval.grouped_excerpt_policy, approval.gateway_tokenizer_policy,
        approval.template_build_id,
    ):
        _scope(identity, "private serving count approval refused", _MAX_IDENTITY_CHARS)
    return _matches(approval, evidence, gateway)


def _valid_evidence_examples(examples):
    remaining_excerpts = _MAX_TOTAL_EXCERPTS
    remaining_bytes = _MAX_TOTAL_EXCERPT_BYTES
    for example in examples:
        if (
            type(example) is not EvidenceCountExample
            or type(example.expected_count) is not int
            or example.expected_count < 0
            or type(example.sequence) is not tuple
            or not 0 < len(example.sequence) <= MAX_SELECTORS
        ):
            return False
        remaining_in_case = MAX_SELECTORS
        for group in example.sequence:
            if type(group) is not tuple or not 0 < len(group) <= min(
                remaining_in_case, remaining_excerpts,
            ):
                return False
            remaining_in_case -= len(group)
            remaining_excerpts -= len(group)
            for excerpt in group:
                if type(excerpt) is not str or not 0 < len(excerpt) <= min(
                    MAX_BLOCK_CHARS, remaining_bytes,
                ):
                    return False
                remaining_bytes -= len(excerpt.encode("utf-8"))
                if remaining_bytes < 0:
                    return False
    return True


def _valid_gateway_examples(examples, payload_cap):
    remaining_bytes = _MAX_TOTAL_WIRE_BYTES
    for example in examples:
        if (
            type(example) is not GatewayCountExample
            or type(example.expected_count) is not int
            or not 0 <= example.expected_count <= _MAX_PROMPT_TOKENS
            or type(example.payload) is not bytes
            or not 0 < len(example.payload) <= min(payload_cap, remaining_bytes)
        ):
            return False
        remaining_bytes -= len(example.payload)
    return True


def verify_count_reference(
    *,
    approval: ServingPlanCountApproval,
    evidence: EvidenceCountRole,
    gateway: GatewayCountRole,
    end: float,
    evidence_examples: tuple[EvidenceCountExample, ...],
    gateway_examples: tuple[GatewayCountExample, ...],
) -> CountReferenceOutcome:
    """Compare approved counters with supplied independent examples only.

    The caller supplies the original absolute monotonic end. Evidence cases
    run first, followed by Gateway cases, in each tuple's order. Both roles
    must bound their own callback work under that same cooperative end.
    """
    refused = CountReferenceOutcome.REFUSED
    try:
        _check_end(end)
        if (
            not _approved(approval, evidence, gateway)
            or type(evidence_examples) is not tuple
            or not 0 < len(evidence_examples) <= _MAX_CASES_PER_ROLE
            or type(gateway_examples) is not tuple
            or not 0 < len(gateway_examples) <= _MAX_CASES_PER_ROLE
            or not _valid_evidence_examples(evidence_examples)
            or not _valid_gateway_examples(gateway_examples, approval.payload_cap_bytes)
        ):
            return refused

        for example in evidence_examples:
            _check_end(end)
            observed = evidence.counter(example.sequence, end)
            _check_end(end)
            if type(observed) is not int or observed != example.expected_count:
                return refused

        for example in gateway_examples:
            _check_end(end)
            observed = gateway.declaration.count_bytes(example.payload, end)
            _check_end(end)
            if type(observed) is not int or observed != example.expected_count:
                return refused
    except Exception:
        return refused
    return CountReferenceOutcome.AGREEMENT
