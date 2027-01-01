"""Prepare the private text serving supply from one approved plan."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from . import private_online_serving_annotation_authority as annotation_authority
from . import private_online_serving_entry as entry
from . import private_online_serving_launch as launch
from . import private_online_serving_operator_supply as supply
from . import private_online_serving_plan as plan_file
from . import private_online_serving_rerank_declaration as rerank_declaration
from .context_command_input import _check_end
from .evidence_pack_budget import EvidenceSequenceCounterWithEnd
from .private_online_serving_gateway_budget import GatewayTextCountDeclaration
from .private_online_serving_pages import _valid_scan_input

if TYPE_CHECKING:
    from .private_online_page_inventory import PageInventory
    from .private_scan_plan import ScanPlanApproval

__all__ = ("prepare_approved_serving_supply",)


def _page_inventory_kwargs(page_inventory: PageInventory | None) -> dict[str, PageInventory]:
    if page_inventory is None:
        return {}
    # The inventory implementation arrives separately from the plan entry points.
    try:
        from .private_online_page_inventory import PageInventory
    except ImportError:
        raise ValueError("private page inventory unavailable") from None
    if type(page_inventory) is not PageInventory or not hasattr(page_inventory, "_pages"):
        raise ValueError("private page inventory unavailable")
    return {"page_inventory": page_inventory}


def prepare_approved_serving_supply(
    path: str,
    expected_sha256: str,
    *,
    startup_end: float,
    gateway_count: GatewayTextCountDeclaration,
    count_sequence: Callable[[tuple[tuple[str, ...], ...]], int] | EvidenceSequenceCounterWithEnd,
    page_inventory: PageInventory | None = None,
    scan_approval: ScanPlanApproval | None = None,
) -> supply.PreparedServingOperatorSupply | entry.PrivateServingEntryOutcome:
    """Prepare once under the original monotonic end, keeping owners unopened.

    The checked owners admit the plan and its pinned references. The existing
    supply selects the configured Gateway input. Both independently supplied
    counters remain dormant during preparation. The cooperative
    ``EvidenceSequenceCounterWithEnd`` receives the original absolute monotonic
    end of the accepted answer operation with its ordered original excerpts.
    The cooperative ``GatewayTextCounterWithEnd`` receives exact rendered bytes
    and the clipped absolute monotonic dispatch end, bounded by the operation
    end and the shorter of the plan and configured generation durations. The
    Gateway checks the exact rendered budget at dispatch. The caller owns
    both callbacks' active work bounds and tokenizer and template qualification.

    The caller supplies any prepared page inventory approved for this setup.
    Preparation forwards it by identity. Every later page read still requires
    authorization and revision checks.

    The later caller retains the complete bundle through
    `run_serving_operator_supply` and passes it to
    `release_serving_operator_supply` after quiescence to confirm clean owners.
    Ordinary failures return the fixed configuration refusal. Interruptions
    propagate unchanged.
    """
    plan = authority = rerank = result = scan_input = None
    try:
        _check_end(startup_end)
        if (
            type(gateway_count) is not GatewayTextCountDeclaration
            or not callable(gateway_count.count_bytes)
            or not callable(count_sequence)
            or type(gateway_count.context_capacity) is not int
            or gateway_count.context_capacity < 1
        ):
            return launch._configuration_refused()

        page_input = _page_inventory_kwargs(page_inventory)
        if scan_approval is not None:
            scan_input = (expected_sha256, scan_approval)
            if not _valid_scan_input(scan_input, page_inventory):
                return launch._configuration_refused()
            page_input["scan_input"] = scan_input
        plan = plan_file.read_approved_serving_plan(path, expected_sha256, startup_end)
        _check_end(startup_end)
        if plan is None or plan.budget + plan.output_reserve > gateway_count.context_capacity:
            return launch._configuration_refused()

        authority = annotation_authority.read_approved_serving_annotation_authority(
            plan.annotation.path, plan.annotation.sha256, startup_end,
        )
        _check_end(startup_end)
        if authority is None:
            return launch._configuration_refused()

        rerank = rerank_declaration.read_approved_serving_rerank_declaration(
            plan.rerank.path, plan.rerank.sha256, startup_end,
        )
        _check_end(startup_end)
        if rerank is None:
            return launch._configuration_refused()

        result = supply.prepare_serving_operator_supply(
            plan.declaration_path, plan.config_path, plan.batch.path, plan.batch.sha256,
            startup_end=startup_end, grants=authority.grants, restrictions=authority.restrictions,
            template_id=authority.template_id, policy=authority.policy, runtime=authority.runtime,
            policy_observation=annotation_authority._BoundAnnotationPolicyObservation(
                authority, startup_end,
                _current_references=(plan.gateway_current, plan.rerank_current),
            ),
            gateway_count=gateway_count, rerank=rerank,
            count=plan.count, budget=plan.budget, count_sequence=count_sequence,
            output_reserve=plan.output_reserve, deadline_seconds=plan.deadline_ms / 1000,
            gateway_current_path=plan.gateway_current.path,
            expected_gateway_current_sha256=plan.gateway_current.sha256,
            use_configured_gateway_input=True,
            rerank_current_path=plan.rerank_current.path,
            expected_rerank_current_sha256=plan.rerank_current.sha256,
            **page_input,
        )
        if type(result) is supply.PreparedServingOperatorSupply:
            allowance = result.prepared.resources.prepared.config.generator.output_reserve_tokens
            if plan.output_reserve > allowance:
                return launch._configuration_refused()
        elif not (
            type(result) is entry.PrivateServingEntryOutcome
            and result.kind == entry.KIND_REFUSED
            and result.reason == entry.REASON_CONFIG
        ):
            return launch._configuration_refused()
        _check_end(startup_end)
        return result
    except Exception:
        pass
    finally:
        path = expected_sha256 = gateway_count = count_sequence = None
        plan = authority = rerank = result = page_inventory = page_input = None
        scan_input = scan_approval = None
    return launch._configuration_refused()
