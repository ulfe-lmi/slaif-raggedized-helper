"""Run the private acknowledged reranker on its caller's thread."""

from collections.abc import Callable
from enum import StrEnum

from .private_rerank_operation import _interruption
from .private_rerank_worker import PrivateRerankWorker

_MIN_WAIT_SECONDS = 0.01
_MAX_WAIT_SECONDS = 0.25


class RerankProcessOutcome(StrEnum):
    """Fixed, content-free result of running the loop."""

    STOPPED = "stopped"
    STARTUP_UNAVAILABLE = "startup unavailable"
    RUNTIME_UNAVAILABLE = "runtime unavailable"


def _observe_stop(stop_requested: Callable[[], bool]) -> bool:
    stopped = stop_requested()
    if type(stopped) is not bool:
        raise ValueError("reranker stop observation refused")
    return stopped


def serve_private_rerank_process(
    worker: PrivateRerankWorker,
    *,
    wait_seconds: float,
    stop_requested: Callable[[], bool],
) -> RerankProcessOutcome:
    """Start one fresh, exclusively supplied worker and drive serial turns.

    The wait must be a built-in number from 0.01 to 0.25 seconds inclusive.
    The trusted, prompt stop observer returns a literal bool before startup
    and between turns. The wait bounds idle polling. Admitted operations
    retain their own deadlines. A stop during a turn is observed after it
    returns. Terminal request outcomes leave the loop running while ready.

    A bad setup or a stop before startup leaves the worker untouched. Once
    startup is attempted, every exit calls begin_drain. Interruptions retain
    their identity. A runtime-unavailable outcome can also mean readiness was
    withdrawn. Each outcome describes the loop alone.

    The caller keeps the worker on this thread. Coordinate earlier admitted
    replies with their clients while the listener remains available. On
    completion uncertainty, use recover with a fresh bounded physical
    observation and keep ownership if it returns False. When startup opened
    the listener, use bounded run_turn calls on this same thread as needed to
    settle earlier acknowledged work during drain. An empty turn can precede
    acknowledgement. Once outstanding deliveries are accounted for, call
    close. A False result requires further bounded settlement, recovery or a
    cleanup retry as appropriate. Physical lease release remains a separate
    caller decision after verified shutdown and applicable device checks.
    """
    if (
        type(worker) is not PrivateRerankWorker
        or type(wait_seconds) not in (int, float)
        or not _MIN_WAIT_SECONDS <= wait_seconds <= _MAX_WAIT_SECONDS
        or not callable(stop_requested)
    ):
        return RerankProcessOutcome.STARTUP_UNAVAILABLE

    outcome = RerankProcessOutcome.STARTUP_UNAVAILABLE
    owns_startup = interrupted = False
    try:
        if _observe_stop(stop_requested):
            return RerankProcessOutcome.STOPPED
        owns_startup = True
        if worker.start():
            outcome = RerankProcessOutcome.RUNTIME_UNAVAILABLE
            while True:
                if _observe_stop(stop_requested):
                    outcome = RerankProcessOutcome.STOPPED
                    break
                if not worker.readiness():
                    break
                worker.run_turn(wait_seconds)
    except BaseException as error:
        interrupted = _interruption(error)
        if interrupted:
            raise
    finally:
        if owns_startup:
            try:
                worker.begin_drain()
            except BaseException as error:
                if not interrupted and _interruption(error):
                    raise
                if outcome is RerankProcessOutcome.STOPPED:
                    outcome = RerankProcessOutcome.RUNTIME_UNAVAILABLE
    return outcome
