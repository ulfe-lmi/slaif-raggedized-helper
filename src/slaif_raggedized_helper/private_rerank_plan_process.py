"""Private, one-shot lifecycle for an approved reranker plan."""

from collections.abc import Callable
from enum import StrEnum
from threading import Lock, current_thread

from .embedding_artifacts import _digest
from .gpu_device_lease import DeviceLease
from .private_evaluate_input_file import _admit
from .private_rerank_operation import _interruption
from .private_rerank_owned_worker import RerankOwnedWorker
from .private_rerank_plan import _check_end, _path_ok, assemble_private_rerank_plan
from .private_rerank_process import (
    _MAX_WAIT_SECONDS,
    _MIN_WAIT_SECONDS,
    _observe_stop,
    serve_private_rerank_process,
)


class RerankPlanProcessOutcome(StrEnum):
    """Fixed process outcomes, including whether settlement is confirmed."""

    STOPPED = "stopped"
    STARTUP_UNAVAILABLE = "startup unavailable"
    RUNTIME_UNAVAILABLE = "runtime unavailable"
    SETTLEMENT_UNCONFIRMED = "settlement unconfirmed"


class RerankPlanProcess:
    """Caller-held lifecycle for one run and any subsequent reconciliation."""

    def __init__(self) -> None:
        self._owner = RerankOwnedWorker()
        self._action = Lock()
        self._thread = None
        self._drain_wait: int | float | None = None

    def run(
        self,
        path: str,
        *,
        plan_sha256: str,
        lease: DeviceLease,
        end: float,
        wait_seconds: int | float,
        stop_requested: Callable[[], bool],
    ) -> RerankPlanProcessOutcome:
        """Consume this lifecycle on the calling thread, even on setup refusal."""
        outcome = RerankPlanProcessOutcome
        if not self._action.acquire(blocking=False):
            return outcome.SETTLEMENT_UNCONFIRMED
        try:
            if self._thread is not None:
                if self._drain_wait is not None:
                    return outcome.SETTLEMENT_UNCONFIRMED
                return outcome.STARTUP_UNAVAILABLE
            self._thread = current_thread()
            return self._run(path, plan_sha256, lease, end, wait_seconds, stop_requested)
        finally:
            self._action.release()

    def _run(self, path, plan_sha256, lease, end, wait_seconds, stop_requested):
        outcome = RerankPlanProcessOutcome.STARTUP_UNAVAILABLE
        interrupted = False
        try:
            if (
                type(wait_seconds) not in (int, float)
                or not _MIN_WAIT_SECONDS <= wait_seconds <= _MAX_WAIT_SECONDS
                or not callable(stop_requested)
                or type(lease) is not DeviceLease
                or not _path_ok(path)
                or type(plan_sha256) is not str
                or not _digest(plan_sha256, 64)
            ):
                return outcome
            _admit(path, end)
            lease.assert_owned()
            if _observe_stop(stop_requested):
                return RerankPlanProcessOutcome.STOPPED
            _check_end(end)

            # Assembly can retain resources even when it never returns a worker.
            self._drain_wait = wait_seconds
            worker = assemble_private_rerank_plan(
                path, plan_sha256=plan_sha256, owner=self._owner, lease=lease, end=end,
            )
            _check_end(end)
            outcome = RerankPlanProcessOutcome.RUNTIME_UNAVAILABLE
            served = serve_private_rerank_process(
                worker, wait_seconds=wait_seconds, stop_requested=stop_requested,
            )
            outcome = RerankPlanProcessOutcome(served.value)
        except BaseException as error:
            interrupted = _interruption(error)
            if interrupted:
                raise
        finally:
            settled = self._settle(preserve_interruption=interrupted)
        if not settled:
            return RerankPlanProcessOutcome.SETTLEMENT_UNCONFIRMED
        return outcome

    def reconcile(self) -> bool:
        """Request one settlement step on the original thread.

        A false result leaves custody with the caller. A settled lifecycle
        returns true without another drain. An interruption propagates.
        """
        if not self._action.acquire(blocking=False):
            return False
        try:
            if self._thread is not current_thread():
                return False
            return self._settle()
        finally:
            self._action.release()

    def _settle(self, *, preserve_interruption: bool = False) -> bool:
        if self._drain_wait is None:
            return True
        try:
            if self._owner.drain_and_cleanup(self._drain_wait) is not True:
                return False
        except BaseException as error:
            if not preserve_interruption and _interruption(error):
                raise
            return False
        self._drain_wait = None
        return True
