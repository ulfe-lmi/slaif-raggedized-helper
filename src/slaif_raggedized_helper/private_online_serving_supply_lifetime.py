"""Run and reconcile one already prepared private serving supply.

The caller retains exclusive ownership of the original supply through serving
and quiescent release. If cleanup is unconfirmed or the call is interrupted,
the caller retains that same supply for any further explicit reconciliation.
The existing launch owns process stop and the existing release owns resource
cleanup. The separately owned reranker worker has its own lifecycle.
"""

from enum import Enum

from . import private_online_serving_process as process
from .private_online_serving_operator_supply import (
    PreparedServingOperatorSupply,
    run_serving_operator_supply,
)
from .private_online_serving_supply_release import release_serving_operator_supply

__all__ = ["ServingSupplyLifetimeOutcome", "run_and_release_serving_supply"]


class ServingSupplyLifetimeOutcome(Enum):
    """Fixed results for the private caller."""

    CLEAN_STOP = "clean_stop"
    REFUSED = "refused"
    CLEANUP_UNCONFIRMED = "cleanup_unconfirmed"


def run_and_release_serving_supply(supply: object) -> ServingSupplyLifetimeOutcome:
    """Run the exact prepared supply once, then attempt its release once.

    A clean stop requires a valid stopped process outcome and confirmed
    release. Unconfirmed release takes precedence over an ordinary refusal.
    A serving interruption propagates after release with its original identity.
    A release interruption propagates when serving finished without one.
    """
    if type(supply) is not PreparedServingOperatorSupply:
        return ServingSupplyLifetimeOutcome.REFUSED

    outcome = None
    stopped = interrupted = released = False
    try:
        outcome = run_serving_operator_supply(supply)
        stopped = (
            type(outcome) is process.PrivateServingProcessOutcome
            and type(outcome.kind) is str
            and outcome.kind == process.KIND_STOPPED
            and outcome.reason is None
        )
    except Exception:
        pass
    except BaseException:
        interrupted = True
        raise
    finally:
        try:
            released = release_serving_operator_supply(supply) is True
        except Exception:
            pass
        except BaseException:
            if not interrupted:
                raise
        finally:
            supply = outcome = None

    if not released:
        return ServingSupplyLifetimeOutcome.CLEANUP_UNCONFIRMED
    if stopped:
        return ServingSupplyLifetimeOutcome.CLEAN_STOP
    return ServingSupplyLifetimeOutcome.REFUSED
