"""Reconcile the caller's retained owners after private serving has quiesced.

The caller keeps the exact prepared supply after ``run_serving_operator_supply``
returns or unwinds and has exclusive custody during release. Search, answer and
retained-span custody release precedes optional page custody, then the startup
store pair and resident CPU encoder. Each pending owner gets one attempt
through its existing release API.
Only confirmed clean owners yield ``True``. A refusal, ordinary cleanup error or
uncertain close yields ``False``. Malformed outer ownership inputs refuse before
any release. The original handles stay with their owners for any subsequent
explicit call. An empty route slot counts as clean only when its reservation
is free. A clean repeat has no resource activity.

The first cleanup interruption is raised by identity after the other attempts.
Preserving any earlier primary interruption from serving is the caller's
responsibility. The retained reranker client owns its socket per exchange and
its ``close`` is a no-op. The Gateway transport also scopes its client to the
exchange. The separate reranker worker has its own lifecycle.
"""

from . import private_online_serving_entry as entry
from . import private_online_serving_stores as stores
from .private_online_serving_encoder import ServingResidentEncoder
from .private_online_serving_launch import PreparedPrivateServingLaunch
from .private_online_serving_operator_resources import PreparedServingOperatorResources
from .private_online_serving_operator_supply import (
    PreparedServingOperatorSupply,
    _valid_page_supply,
)

__all__ = ["release_serving_operator_supply"]


def _cleanup_owners(supply):
    """Admit the exact outer ownership chain before dispatching any cleanup."""
    if type(supply) is not PreparedServingOperatorSupply:
        return None
    prepared = supply.prepared
    if type(prepared) is not PreparedPrivateServingLaunch:
        return None
    resources = prepared.resources
    if type(resources) is not PreparedServingOperatorResources:
        return None
    views = resources.startup_resources
    if type(views) is not entry.PrivateServingStartupSourceViews:
        return None
    startup = views.resources
    if (
        type(startup) is not entry.PrivateServingStartupResources
        or type(startup.pair) is not stores.ExistingStorePair
        or type(startup.resident) is not ServingResidentEncoder
    ):
        return None

    holders = (supply.search_store_custody, supply.answer_store_custody, supply.span_store_custody)
    for holder, expected in zip(holders, (
        stores.SearchStoreCustody, stores.AnswerStoreCustody, stores.RetainedSpanStoreCustody,
    ), strict=True):
        if type(holder) is not expected or not holder._initialized():
            return None
    if not _valid_page_supply(supply.page_inventory, supply.page_store_custody):
        return None
    if supply.page_store_custody is not None:
        holders = (*holders, supply.page_store_custody)
    return (*holders, startup.pair, startup.resident)


def _release_owner(owner) -> bool:
    if type(owner) is stores.ExistingStorePair:
        if stores._StorePairCustody._confirmed_clean(owner):
            return True
        owner.release()
        return stores._StorePairCustody._confirmed_clean(owner)
    if type(owner) is ServingResidentEncoder:
        # The resident reaches "closed" only after its session close succeeds.
        if owner.encoder is not None and owner.encoder._state != "closed":
            owner.release()
        return owner.encoder is None or owner.encoder._state == "closed"
    if owner.pair is not None:
        owner.retry_release()
    return owner.pair is None and not owner._reservation.locked()


def release_serving_operator_supply(supply: object) -> bool:
    """Return whether the exact quiescent supply has confirmed clean owners."""
    owners = owner = interruption = None
    try:
        try:
            owners = _cleanup_owners(supply)
        except AttributeError:
            return False
        if owners is None:
            return False

        clean = True
        for owner in owners:
            try:
                if not _release_owner(owner):
                    clean = False
            except Exception:
                clean = False
            except BaseException as exc:
                if interruption is None:
                    interruption = exc
        if interruption is not None:
            raise interruption
        return clean
    finally:
        supply = owners = owner = interruption = None
