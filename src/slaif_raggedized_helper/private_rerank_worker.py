"""Drive one resident reranker through its private acknowledged transport."""

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from threading import Lock, current_thread
from time import monotonic

from .private_rerank_handoff import _MAX_WAIT_SECONDS, AcknowledgedRerankHandoff, RerankHandoffError
from .private_rerank_operation import _interruption, _settle_stopped
from .private_rerank_resident import RerankResident, _completion_uncertain, _still_held
from .rerank_local_transport import AdmittedWork, RerankLocalTransport
from .rerank_request_ownership import Refused


class RerankWorkerError(ValueError):
    """Content-free refusal at the worker lifecycle boundary."""


class PrivateRerankWorker:
    """Own one listener and one fresh resident for a single serving lifetime.

    The caller supplies the approved identities, private socket directory,
    loaded resident and bounded completion observations. The worker takes
    exclusive lifecycle ownership of the resident. The caller retains the
    physical lease and any external resources until this worker releases its
    resources and the caller verifies the applicable lease release conditions.

    Construct before calling start so recovery and close remain available if
    warmup fails or is interrupted. Drive run_turn from one caller thread for
    the lifetime, with one finite handoff wait per turn. The transport handles
    request deadlines and reply delivery. A turn's outcome is owner accounting.
    The caller coordinates receipt of outstanding replies before final close.

    begin_drain is permanent and can run during warmup or scoring. An earlier
    turn already selected for scoring can finish. Subsequent turns settle
    acknowledged untouched work without scoring, preserving cancellation and
    expiry. After uncertain completion, call recover with a fresh bounded
    physical observation, then let the same consumer keep taking turns to
    settle earlier admissions. An empty turn can precede acknowledgement of
    earlier work. After outstanding deliveries, try close and continue bounded
    turns or retry cleanup while it returns False. An unready worker can still
    hold work, a live socket or a resident awaiting physical recovery.
    """

    def __init__(
        self,
        private_root: Path,
        authorized_uid: int,
        *,
        resident: RerankResident,
        model_fingerprint: str,
        tokenizer_fingerprint: str,
    ) -> None:
        if type(resident) is not RerankResident:
            raise RerankWorkerError("reranker worker resident refused")
        handoff = AcknowledgedRerankHandoff(observe_warm=resident.warm)
        transport = RerankLocalTransport(
            private_root, authorized_uid, handoff,
            model_fingerprint=model_fingerprint, tokenizer_fingerprint=tokenizer_fingerprint,
            clock=monotonic, max_inflight=1,
        )
        handoff.bind(transport)
        resident.bind(transport)
        self._handoff = handoff
        self._transport = transport
        self._resident = resident
        self._action = Lock()
        self._publication = Lock()
        self._startup_attempted = False
        self._opened = False
        self._draining = False
        self._work: AdmittedWork | None = None

    @contextmanager
    def _exclusive(self) -> Iterator[None]:
        if not self._action.acquire(blocking=False):
            raise RerankWorkerError("reranker worker busy")
        try:
            yield
        finally:
            self._action.release()

    def start(self) -> bool:
        """Attempt one warmup, then open only with current successful readiness."""
        with self._exclusive():
            with self._publication:
                if self._startup_attempted or self._draining:
                    raise RerankWorkerError("reranker worker startup refused")
                self._startup_attempted = True
            try:
                if self._transport.warm():
                    # Serialize listener publication with withdrawal. This lock
                    # is free throughout the resident's warm and score calls.
                    with self._publication:
                        if self._transport.readiness():
                            self._transport.open()
                            self._opened = True
                            return True
            except BaseException:
                self.begin_drain()
                raise
            self.begin_drain()
            return False

    def readiness(self) -> bool:
        """Observe current listener publication and transport warmth."""
        with self._publication:
            return self._opened and self._transport.readiness()

    def begin_drain(self) -> None:
        """Withdraw new admission idempotently and retain earlier work."""
        with self._publication:
            if not self._draining:
                self._transport.begin_drain()
                self._draining = True

    def run_turn(self, timeout: float) -> str | Refused | None:
        """Handle at most one acknowledged admission or return None on empty."""
        with self._exclusive():
            if not self._opened:
                raise RerankWorkerError("reranker worker listener unavailable")
            work = self._work
            if work is None:
                try:
                    self._work = work = self._handoff.take(self._transport, timeout)
                except RerankHandoffError:
                    # Invalid wait or competing consumer leaves the owner intact.
                    raise
                except BaseException:
                    self.begin_drain()
                    raise
            else:
                # This handle already crossed take, which assigned the sole
                # consumer. A retained handle has the same turn contract.
                if type(timeout) not in (int, float) or not 0 <= timeout <= _MAX_WAIT_SECONDS:
                    raise RerankHandoffError("reranker handoff wait refused")
                if current_thread() is not self._handoff._consumer:
                    raise RerankHandoffError("reranker handoff consumer refused")
            if work is None:
                return None
            try:
                with self._publication:
                    draining = self._draining
                if draining:
                    outcome = _settle_stopped(self._transport, work.request)
                else:
                    outcome = self._resident.score(work)
                if _still_held(self._transport, work.request):
                    raise RerankWorkerError("reranker worker settlement incomplete")
            except BaseException as error:
                self.begin_drain()
                # Uncertain completion belongs to the resident. Keep only a
                # handle for work that still needs this consumer's settlement.
                if _completion_uncertain(error) or not _still_held(self._transport, work.request):
                    self._work = None
                raise
            self._work = None
            return outcome

    def recover(self, confirm_device_completion: Callable[[], bool]) -> bool:
        """Let the resident confirm and settle its own held physical work."""
        with self._exclusive():
            try:
                return self._resident.recover(confirm_device_completion)
            except BaseException as error:
                if _interruption(error):
                    self.begin_drain()
                raise

    def close(self) -> bool:
        """Withdraw first and report true only after both owners release."""
        self.begin_drain()
        if not self._action.acquire(blocking=False):
            return False
        try:
            if not self._transport.close() or not self._resident.close():
                return False
            self._work = None
            return True
        finally:
            self._action.release()
