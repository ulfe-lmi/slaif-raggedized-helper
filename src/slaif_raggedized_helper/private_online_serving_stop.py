"""Cooperative main-thread stop ownership for configured private serving."""

from contextlib import contextmanager
import signal
import threading

__all__ = ("ServingStopError", "serving_stop_scope")

_SIGNALS = (signal.SIGINT, signal.SIGTERM)
_REFUSAL = "serving stop scope refused"


class ServingStopError(ValueError):
    """The stop scope's fixed setup or cleanup refusal."""

    def __init__(self):
        super().__init__(_REFUSAL)


def _first_failure(first, later):
    """Preserve the first failure of the highest applicable precedence."""
    if later is not None and (
        first is None or (isinstance(first, Exception) and not isinstance(later, Exception))
    ):
        return later
    return first


def _restore(attempted, installed, handler):
    failure = None
    try:
        for index in range(len(attempted) - 1, -1, -1):
            signum, previous = attempted[index]
            # An interrupted registration can already have installed our
            # handler. An unchanged provisional disposition needs no restoration.
            if index >= installed:
                try:
                    if signal.getsignal(signum) is not handler:
                        continue
                except BaseException as error:
                    failure = _first_failure(failure, error)
            try:
                signal.signal(signum, previous)
            except BaseException as error:
                failure = _first_failure(failure, error)
        return failure
    finally:
        attempted = handler = previous = None


class _ServingStopLatch:
    """One scope's callable stop state, shared with the provisional turn."""

    __slots__ = ("_stopped",)

    def __init__(self):
        self._stopped = False

    def latch(self, _signum, _frame):
        self._stopped = True

    def __call__(self):
        return self._stopped


@contextmanager
def serving_stop_scope():
    """Yield the existing serving loop's zero-argument stop callback.

    The main thread owns the SIGINT and SIGTERM dispositions for the
    duration of the scope. The handler sets just the local latch. The
    configured process observes it before waiting and the turn observes
    it before admitting a provisional peer. Every scope starts clear.
    """
    if threading.current_thread() is not threading.main_thread():
        raise ServingStopError()

    stop_requested = _ServingStopLatch()
    latch = stop_requested.latch

    attempted = []
    installed = 0
    entered = False
    failure = None
    try:
        # Capture both restorable dispositions before the first change.
        previous = tuple(signal.getsignal(signum) for signum in _SIGNALS)
        if any(
            handler is not signal.SIG_DFL and handler is not signal.SIG_IGN
            and not callable(handler)
            for handler in previous
        ):
            raise ServingStopError()
        for signum, handler in zip(_SIGNALS, previous):
            attempted.append((signum, handler))
            signal.signal(signum, latch)
            installed += 1
        entered = True
        yield stop_requested
    except BaseException as error:
        failure = error
    finally:
        cleanup = _restore(attempted, installed, latch)
        attempted.clear()
        previous = handler = latch = stop_requested = None

    primary = _first_failure(failure, cleanup)
    if primary is not None:
        if not isinstance(primary, Exception) or (entered and primary is failure):
            raise primary
        raise ServingStopError()
