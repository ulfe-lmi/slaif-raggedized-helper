"""Private in-memory approval for cooperative serving-plan counters."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from .context_command_input import _check_end
from .evidence_pack_budget import EvidenceSequenceCounterWithEnd
from .private_online_serving_gateway_budget import (
    _MAX_IDENTITY_CHARS,
    _MAX_PAYLOAD_BYTES,
    GatewayTextCountDeclaration,
    GatewayTextCounterWithEnd,
)
from .private_online_serving_plan import _valid_pin
from .private_online_serving_plan_run import ServingPlanRunOwner, ServingSupplyLifetimeOutcome
from .private_online_serving_plan_supply import _page_inventory_kwargs
from .private_online_serving_status import _scope
from .private_policy_capture import _root_path_ok

if TYPE_CHECKING:
    from .private_online_page_inventory import PageInventory
    from .private_scan_plan import ScanPlanApproval

__all__ = (
    "EvidenceCountRole",
    "GatewayCountRole",
    "ServingPlanCountApproval",
    "run_serving_plan_with_approved_counts",
)


@dataclass(frozen=True, slots=True, repr=False, kw_only=True)
class ServingPlanCountApproval:
    """Independent approval for one pinned plan and one declared counting profile."""

    plan_sha256: str
    route_identity: str
    runtime_scope: str
    tokenizer_artifact_sha256: str
    preprocessing_identity: str
    grouped_excerpt_policy: str
    gateway_tokenizer_policy: str
    template_build_id: str
    context_capacity: int
    payload_cap_bytes: int


@dataclass(frozen=True, slots=True, repr=False, kw_only=True)
class EvidenceCountRole:
    """Declared generator tokenizer and policy for the grouped original excerpts."""

    tokenizer_artifact_sha256: str
    preprocessing_identity: str
    grouped_excerpt_policy: str
    counter: EvidenceSequenceCounterWithEnd


@dataclass(frozen=True, slots=True, repr=False, kw_only=True)
class GatewayCountRole:
    """Declared generator tokenizer for the Gateway's existing wire-count declaration."""

    tokenizer_artifact_sha256: str
    preprocessing_identity: str
    declaration: GatewayTextCountDeclaration


def _matches(approval: ServingPlanCountApproval, evidence: EvidenceCountRole,
             gateway: GatewayCountRole) -> bool:
    declaration = gateway.declaration
    if type(declaration) is not GatewayTextCountDeclaration:
        return False
    if (
        type(evidence.counter) is not EvidenceSequenceCounterWithEnd
        or type(declaration.count_bytes) is not GatewayTextCounterWithEnd
        or not callable(evidence.counter.count)
        or not callable(declaration.count_bytes.callback)
    ):
        return False

    pairs = (
        (approval.tokenizer_artifact_sha256, evidence.tokenizer_artifact_sha256),
        (approval.tokenizer_artifact_sha256, gateway.tokenizer_artifact_sha256),
        (approval.preprocessing_identity, evidence.preprocessing_identity),
        (approval.preprocessing_identity, gateway.preprocessing_identity),
        (approval.grouped_excerpt_policy, evidence.grouped_excerpt_policy),
        (approval.route_identity, declaration.route_identity),
        (approval.runtime_scope, declaration.runtime_scope),
        (approval.gateway_tokenizer_policy, declaration.tokenizer_policy),
        (approval.template_build_id, declaration.template_build_id),
        (approval.context_capacity, declaration.context_capacity),
        (approval.payload_cap_bytes, declaration.payload_cap_bytes),
    )
    return all(type(supplied) is type(expected) and supplied == expected
               for expected, supplied in pairs)


def run_serving_plan_with_approved_counts(
    owner: ServingPlanRunOwner,
    path: str,
    expected_sha256: str,
    *,
    startup_end: float,
    approval: ServingPlanCountApproval,
    evidence: EvidenceCountRole,
    gateway: GatewayCountRole,
    page_inventory: PageInventory | None = None,
    scan_approval: ScanPlanApproval | None = None,
) -> ServingSupplyLifetimeOutcome:
    """On the main thread, check the declarations and delegate to the caller's owner.

    A preflight refusal precedes the owner's one startup attempt. Checked
    preparation validates the configured route and limits under the same end.
    The separate callbacks count grouped excerpts and rendered wire bytes,
    respectively. The operator qualifies the association of each callback
    with its declared identity and establishes deployed renderer parity.
    The caller may supply a prepared page inventory approved for this setup.
    Each later page read still requires authorization and a revision check.
    The caller retains the owner for any later cleanup reconciliation.
    """
    refused = ServingSupplyLifetimeOutcome.REFUSED
    try:
        _check_end(startup_end)
        if (
            type(owner) is not ServingPlanRunOwner
            or type(approval) is not ServingPlanCountApproval
            or type(evidence) is not EvidenceCountRole
            or type(gateway) is not GatewayCountRole
            or not _root_path_ok(path)
            or not _valid_pin(expected_sha256)
            or not _valid_pin(approval.plan_sha256)
            or expected_sha256 != approval.plan_sha256
            or not _valid_pin(approval.tokenizer_artifact_sha256)
            or type(approval.context_capacity) is not int
            or approval.context_capacity <= 0
            or type(approval.payload_cap_bytes) is not int
            or not 0 < approval.payload_cap_bytes <= _MAX_PAYLOAD_BYTES
        ):
            return refused
        for identity in (
            approval.route_identity, approval.runtime_scope, approval.preprocessing_identity,
            approval.grouped_excerpt_policy, approval.gateway_tokenizer_policy,
            approval.template_build_id,
        ):
            _scope(identity, "private serving count approval refused", _MAX_IDENTITY_CHARS)
        if not _matches(approval, evidence, gateway):
            return refused
        page_input = _page_inventory_kwargs(page_inventory)
        if scan_approval is not None:
            page_input["scan_approval"] = scan_approval
        _check_end(startup_end)
    except (AttributeError, ValueError):
        return refused

    try:
        return owner.run(
            path, expected_sha256, startup_end=startup_end,
            gateway_count=gateway.declaration, count_sequence=evidence.counter, **page_input,
        )
    finally:
        scan_approval = page_input = None
