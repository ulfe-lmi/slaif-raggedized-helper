"""Transfer acknowledged private reranker work to one synchronous consumer."""

from __future__ import annotations

from collections.abc import Callable
from concurrent.futures import CancelledError
from threading import Condition, current_thread
from time import monotonic

from .rerank_local_transport import AdmittedWork, RerankLocalTransport
from .rerank_request_ownership import CANCELLED, CLOSED, EXPIRED, RUNNING, STARTING, Request
from .rerank_wire import RerankWireRequest

_ACK_CHECK_SECONDS = 0.01
_MAX_WAIT_SECONDS = 60.0


class RerankHandoffError(ValueError):
    """Content-free refusal at the handoff boundary."""


class AcknowledgedRerankHandoff:
    """The collaborator for a single, explicitly bound local transport.

    Pass this instance to exactly one transport and call `bind(transport)`
    before opening or warming it. The transport alone calls the four
    lifecycle methods. Keep the optional warm observer bounded, synchronous
    and safe for the transport's warm caller. Only a literal True from that
    observer reports success. The transport owner receives observer interruptions
    with their original cause. The external worker owns any model lifecycle.

    One external consumer calls `take(transport, timeout)` and passes the
    returned object unchanged to `private_rerank_operation.run_scored_operation`
    on that same transport. Run and settle it before taking another item.
    Use a bounded transport clock in the scorer's monotonic clock domain.
    The work's original absolute deadline travels with it. An acknowledged
    terminal item still goes to the settlement owner for quiescence, even if
    discovery has pruned its wire entry. A start callback whose wire was
    already absent fails before acknowledgement.

    The consumer owns a transferred handle through interruption and must
    resolve any refused or indeterminate settlement. When device activity
    is uncertain, the external device owner keeps custody until quiescence
    is established. The scorer's synchronous batch callable must be quiescent
    on return or exception. Request transport close and retry a busy close
    after work settles. On an empty return, the consumer can check the bound
    transport's closed status before waiting again. The external caller joins
    its consumer and releases its resources following shutdown.
    """

    def __init__(self, *, observe_warm: Callable[[], bool] | None = None) -> None:
        if observe_warm is not None and not callable(observe_warm):
            raise RerankHandoffError("reranker warm observer refused")
        self._observe_warm = observe_warm
        self._condition = Condition()
        self._transport: RerankLocalTransport | None = None
        self._consumer = None
        self._staged: dict[str, AdmittedWork] = {}
        self._stopped = False

    def bind(self, transport: RerankLocalTransport) -> None:
        """Bind once to the transport that installed this collaborator."""
        with self._condition:
            if (
                self._transport is not None
                or self._stopped
                or type(transport) is not RerankLocalTransport
                or transport._owner._col._col is not self
            ):
                raise RerankHandoffError("reranker handoff transport refused")
            self._transport = transport

    def start(self, work: AdmittedWork) -> None:
        """Stage the exact callback object within the owner's in-flight bound."""
        if (
            type(work) is not AdmittedWork
            or type(work.request) is not Request
            or type(work.wire) is not RerankWireRequest
        ):
            raise RerankHandoffError("reranker handoff work refused")
        with self._condition:
            transport = self._transport
            if transport is None or self._stopped:
                raise RerankHandoffError("reranker handoff unavailable")
            owner = transport._owner
            operation = work.operation
            # Match the transport's operations-lock / owner-lock order.
            with transport._ops_lock, owner._lock:
                slot = owner._slots.get(operation)
                entry = transport._ops.get(operation)
                if (
                    slot is None
                    or slot["request"] is not work.request
                    or operation not in owner._inflight
                    or slot["started"]
                    or slot["state"] not in (STARTING, CANCELLED, EXPIRED)
                    or operation in self._staged
                    or (entry is None and slot["state"] not in (CANCELLED, EXPIRED))
                    or (entry is not None and entry.wire_request is not work.wire)
                ):
                    raise RerankHandoffError("reranker handoff work refused")
                if len(self._staged) >= owner._max_inflight:
                    self._observe_staged(transport)
                    if len(self._staged) >= owner._max_inflight:
                        raise RerankHandoffError("reranker handoff capacity refused")
                # Notify while holding the lock, so the consumer observes the
                # insertion even if it wakes before the owner acknowledges.
                self._condition.notify()
                self._staged[operation] = work

    def cancel(self, work: AdmittedWork) -> None:
        """Wake a waiting consumer for the exact staged request, if any."""
        with self._condition:
            staged = self._staged.get(work.operation)
            # The cancel wrapper can carry no wire after discovery prunes it.
            if staged is not None and staged.request is work.request:
                self._condition.notify()

    def warm(self) -> None:
        """Report warm only after the external observer confirms it."""
        with self._condition:
            if self._transport is None or self._stopped:
                raise RerankHandoffError("reranker handoff unavailable")
        observer = self._observe_warm
        try:
            if observer is not None and observer() is True:
                return
        except (InterruptedError, CancelledError):
            raise
        except Exception:
            pass
        raise RerankHandoffError("reranker warm observation failed")

    def stop(self) -> None:
        """Release the idle wait after the transport has checked quiescence."""
        with self._condition:
            if self._transport is not None and self._transport.status != CLOSED:
                return
            self._stopped = True
            self._staged.clear()
            self._condition.notify()

    def _observe_staged(self, transport: RerankLocalTransport) -> str | None:
        """Find the first acknowledged item and discard failed starts under the locks."""
        owner = transport._owner
        ready = None
        for operation, work in tuple(self._staged.items()):
            slot = owner._slots.get(operation)
            if (
                slot is None
                or slot["request"] is not work.request
                or operation not in owner._inflight
            ):
                del self._staged[operation]
            elif (
                ready is None
                and slot["started"]
                and slot["state"] in (RUNNING, CANCELLED, EXPIRED)
            ):
                ready = operation
        return ready

    def take(self, transport: RerankLocalTransport, timeout: float) -> AdmittedWork | None:
        """Transfer one exact handle, or return None on timeout or stop.

        The first valid call binds the calling thread as sole consumer.
        Timeout is a relative wall-clock budget from zero to 60 seconds,
        independent of the operation deadline. An empty handoff sleeps
        until notified or timed out. While a start awaits acknowledgement,
        recheck at bounded intervals because normal acknowledgement has no
        transport notification. An interrupted wait leaves the item staged.
        """
        if type(timeout) not in (int, float) or not 0 <= timeout <= _MAX_WAIT_SECONDS:
            raise RerankHandoffError("reranker handoff wait refused")
        end = monotonic() + timeout
        with self._condition:
            if self._transport is None or transport is not self._transport:
                raise RerankHandoffError("reranker handoff transport refused")
            consumer = current_thread()
            if self._consumer is None:
                self._consumer = consumer
            if self._consumer is not consumer:
                raise RerankHandoffError("reranker handoff consumer refused")
            while not self._stopped:
                with transport._owner._lock:
                    operation = self._observe_staged(transport)
                    if operation is not None:
                        return self._staged.pop(operation)
                remaining = end - monotonic()
                if remaining <= 0:
                    break
                if self._staged:
                    remaining = min(remaining, _ACK_CHECK_SECONDS)
                self._condition.wait(remaining)
            return None
