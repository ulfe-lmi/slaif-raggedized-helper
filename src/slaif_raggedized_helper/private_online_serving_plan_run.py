"""Caller-held lifecycle for one approved private text serving plan."""

from __future__ import annotations

from collections.abc import Callable
from threading import Lock
from typing import TYPE_CHECKING

from . import native_tokenizers
from . import private_online_serving_plan_supply as plan_supply
from . import private_online_serving_supply_lifetime as lifetime
from . import private_online_serving_supply_release as supply_release
from . import rerank_pair_admission
from .context_command_input import _check_end
from .evidence_pack_budget import EvidenceSequenceCounterWithEnd
from .private_online_serving_gateway_budget import GatewayTextCountDeclaration
from .private_online_serving_operator_supply import PreparedServingOperatorSupply
from .private_online_serving_supply_lifetime import ServingSupplyLifetimeOutcome

if TYPE_CHECKING:
    from .private_online_page_inventory import PageInventory
    from .private_scan_plan import ScanPlanApproval

__all__ = ("ServingPlanRunOwner", "ServingSupplyLifetimeOutcome")

_STARTUP_PAIRS = (("startup", "test query", "test passage"),)


class ServingPlanRunOwner:
    """Keep one owner from before startup through confirmed quiescent release.

    Call ``run`` on the main thread under the existing signal contract. Supply
    the approved plan and pin, the original finite monotonic startup end, and
    both approved counters. Each owner admits one start attempt. The caller
    owns counter qualification and the separately managed reranker worker.

    The optional keyword-only ``warmup`` is a separately prepared encoder owner
    held exclusively for this attempt. The caller closes it in a ``finally``
    block covering preflight and startup, and retains any pending owners for
    reconciliation. The plan owner offers it to the resident for binding.

    Keep this instance after a cleanup uncertainty or interruption. Once serving
    has unwound and the resources are quiescent, call ``reconcile`` to attempt
    release again. ``pending_supply`` identifies the exact retained bundle for
    inspection after unwind. Resource operations require exclusive custody.
    """

    __slots__ = ("_lock", "_started", "_pending_supply", "_warmup")

    def __init__(self, *, warmup=None) -> None:
        self._lock = Lock()
        self._started = False
        self._pending_supply: PreparedServingOperatorSupply | None = None
        self._warmup = warmup

    def __repr__(self) -> str:
        return "ServingPlanRunOwner(<redacted>)"

    @property
    def pending_supply(self) -> PreparedServingOperatorSupply | None:
        """Return the retained supply, including any still-pending resource owners."""
        return self._pending_supply

    def run(
        self, path: str, expected_sha256: str, *, startup_end: float,
        gateway_count: GatewayTextCountDeclaration,
        count_sequence: (
            Callable[[tuple[tuple[str, ...], ...]], int] | EvidenceSequenceCounterWithEnd
        ),
        page_inventory: PageInventory | None = None,
        scan_approval: ScanPlanApproval | None = None,
    ) -> ServingSupplyLifetimeOutcome:
        """Serve once and return the fixed disposition after the release attempt.

        Before launch, the prepared API-side tokenizer must admit one fixed
        synthetic pair under the original startup end through native session
        cleanup. The prepared resident then validates and binds any supplied
        warmup under that same end. The plan owner checks the end again before
        launch. An ordinary refusal attempts release of the prepared supply.

        Both counters are dormant during startup. The opt-in evidence
        counter receives the accepted operation's original absolute monotonic
        end with the original excerpts. A ``GatewayTextCounterWithEnd`` in the
        Gateway declaration receives the clipped absolute monotonic dispatch
        end with the exact rendered bytes. The callbacks bound their own work
        by those ends. Legacy single-argument callbacks remain supported.

        The caller supplies any prepared page inventory approved for this setup.
        Later page reads still require authorization and revision checks.

        Busy and repeated calls are refused immediately. Interruptions from
        preparation, pair admission, binding, serving, or cleanup propagate
        unchanged.
        """
        prepared = warmup = page_input = None
        if not self._lock.acquire(blocking=False):
            return ServingSupplyLifetimeOutcome.REFUSED
        try:
            if self._started:
                return ServingSupplyLifetimeOutcome.REFUSED
            self._started = True
            warmup, self._warmup = self._warmup, None
            try:
                _check_end(startup_end)
                page_input = plan_supply._page_inventory_kwargs(page_inventory)
                if scan_approval is not None:
                    page_input["scan_approval"] = scan_approval
                prepared = plan_supply.prepare_approved_serving_supply(
                    path, expected_sha256, startup_end=startup_end,
                    gateway_count=gateway_count, count_sequence=count_sequence, **page_input,
                )
            except Exception:
                return ServingSupplyLifetimeOutcome.REFUSED
            if type(prepared) is not PreparedServingOperatorSupply:
                return ServingSupplyLifetimeOutcome.REFUSED
            self._pending_supply = prepared

            try:
                _check_end(startup_end)
                rerank = prepared.startup_rerank
                admitted = rerank_pair_admission.admit_pairs(
                    rerank.definition, rerank.runtime, rerank.limit, _STARTUP_PAIRS,
                    operation_end=startup_end,
                )
                if type(admitted) is not tuple or len(admitted) != 1:
                    raise rerank_pair_admission.PairValidationError("batch")
                pair, = admitted
                if (
                    type(pair) is not rerank_pair_admission.AdmittedPair
                    or (pair.pair_id, pair.query, pair.passage) != _STARTUP_PAIRS[0]
                    or type(pair.count) is not native_tokenizers.Count
                ):
                    raise rerank_pair_admission.PairValidationError("pair")
                _check_end(startup_end)
                if warmup is not None:
                    resident = prepared.prepared.resources.startup_resources.resources.resident
                    resident.bind_warmup(warmup)
                    _check_end(startup_end)
            except Exception:
                if self._release_pending():
                    return ServingSupplyLifetimeOutcome.REFUSED
                return ServingSupplyLifetimeOutcome.CLEANUP_UNCONFIRMED

            try:
                outcome = lifetime.run_and_release_serving_supply(prepared)
            except Exception:
                return ServingSupplyLifetimeOutcome.CLEANUP_UNCONFIRMED
            if (outcome is ServingSupplyLifetimeOutcome.CLEAN_STOP
                    or outcome is ServingSupplyLifetimeOutcome.REFUSED):
                self._pending_supply = None
                return outcome
            return ServingSupplyLifetimeOutcome.CLEANUP_UNCONFIRMED
        finally:
            path = expected_sha256 = gateway_count = count_sequence = prepared = warmup = None
            page_inventory = page_input = scan_approval = None
            self._lock.release()

    def reconcile(self) -> bool:
        """Confirm release after the run has unwound and resources are quiescent.

        Return ``False`` while busy, before a start attempt, or while release is
        unconfirmed. Already confirmed release has no further resource activity.
        A cleanup interruption propagates unchanged with the supply retained.
        """
        if not self._lock.acquire(blocking=False):
            return False
        try:
            return self._started and self._release_pending()
        finally:
            self._lock.release()

    def _release_pending(self) -> bool:
        if self._pending_supply is None:
            return True
        try:
            if supply_release.release_serving_operator_supply(self._pending_supply) is True:
                self._pending_supply = None
                return True
        except Exception:
            pass
        return False
