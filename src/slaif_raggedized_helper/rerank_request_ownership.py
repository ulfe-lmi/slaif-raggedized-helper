"""Bounded in-process rerank request-ownership lifecycle over a controlled
collaborator (Architecture 14.3, 14.4 and 16.6; objective 012).

This component owns one bounded, independently implementable slice of the
future private reranker worker:

- finite pending/in-flight admission that accounts the two limits separately
  at explicit state transitions and refuses truthfully at saturation (14.3);
- a per-request deadline derived once from the shorter available budget that
  only clips, never extends, while pending or running (the propagation shape
  of the embedding workers);
- owner-scoped cancellation that identifies a live operation owned by that
  caller and never an arbitrary job (16.6);
- terminal release that refuses while a request is in flight and completes
  only after the terminal state, with each resource released exactly once;
- a truthful readiness split that keeps a running collaborator distinct from
  a loaded/warmed one (16.6, 14.4).

Each admission issues one immutable, opaque per-admission operation handle
(the ``operation`` field of the returned ``Request``).  Collaborator
callbacks (finish, abnormal, stop_ack) and owner-scoped cancel identify the
work by that handle, never by the bare request ID alone, so an observation
from an earlier operation can never affect a new operation admitted under
the same owner and request ID after the earlier terminal records have left
the bounded window.

The collaborator contract is minimal and documented for transport:
``start(request)`` and ``cancel(request)`` receive the exact admitted
``Request`` value, so the nominal per-admission handle passes through the
collaborator boundary instead of the reusable public request ID; ``warm()``
and ``stop()`` take no arguments and ``stop`` is the terminal collaborator
release invoked exactly once per owner.

State transitions are serialized by one internal lock.  A terminal outcome
is established atomically before any external collaborator effect, no lock
is held across a blocking collaborator call, and each in-flight reservation
is released exactly once.  Outstanding start, cancel, warm and terminal stop
effects are accounted under the transition lock while the collaborator is
called outside it.  A dispatch moves the head operation to STARTING and
holds the in-flight reservation across the external start; a cancel that
lands while the start is in flight settles the terminal CANCELLED outcome
immediately but defers the single collaborator cancel effect until the
start is acknowledged, and close, stop_ack and finish never release or
accept work whose start has not been acknowledged.  Close reports busy
while any effect is outstanding - a cancel in flight even after its
quiescence callback, a warm in flight, or a concurrent close whose terminal
stop has not completed - and a late warm after close cannot report
readiness.

Total retained state is bounded across all owners: per-owner result
histories, the number of owners with retained state, and the terminal
records that keep duplicate refusal and late-callback refusal exact while a
terminal operation is still observable.

The data representation is plain in-process data and is independent of the
private wire module: already admitted opaque request IDs and trusted owning
caller identities are accepted as given and never parsed, and refusal
diagnostics are content-free (fixed reasons, no payload values).  Actual
result validation belongs to the later wire/dispatcher composition.  This
module has no launcher, transport, model, device or network effects; the
controlled collaborator stands in for the future process.
"""

from collections import Counter, OrderedDict
from concurrent.futures import CancelledError
from dataclasses import dataclass
import math
import threading
from typing import Any, Callable

# Request lifecycle states.  PENDING, STARTING and RUNNING are live; every
# other state is terminal and immutable once reached.  STARTING holds the
# in-flight reservation across the external start call.
PENDING = "pending"
STARTING = "starting"
RUNNING = "running"
SUCCESS = "success"
FAILED = "failed"
EXPIRED = "expired"
CANCELLED = "cancelled"
CLOSED = "closed"

_LIVE = (PENDING, STARTING, RUNNING)

# Owner-scoped, content-free refusal reasons.
REF_PENDING_FULL = "pending_full"
REF_INFLIGHT_FULL = "inflight_full"
REF_DUPLICATE = "duplicate"
REF_EXPIRED_AT_ADMIT = "expired_at_admit"
REF_CLOSED = "closed"
REF_FOREIGN = "foreign"
REF_UNKNOWN = "unknown"
REF_TERMINAL = "terminal"
REF_EXPIRED = "expired"
REF_BUSY = "busy"
REF_WARM_FAILED = "warm_failed"

_ID_MAX = 128


class OwnershipError(ValueError):
    """Content-free refusal of an invalid shape or state."""


@dataclass(frozen=True, slots=True)
class Request:
    """An admitted request with its one derived, never-extended deadline.

    ``operation`` is the immutable, opaque per-admission operation handle
    used for every later callback (finish, abnormal, stop_ack, cancel).  The
    whole ``Request`` value is the nominal handle the controlled
    collaborator receives for ``start`` and ``cancel``.
    """

    owner: str
    request_id: str
    deadline: float  # monotonic clock seconds
    operation: str


@dataclass(frozen=True, slots=True)
class Refused:
    """A content-free lifecycle refusal carrying a fixed reason."""

    reason: str


@dataclass(frozen=True, slots=True)
class Outcome:
    """The terminal state reached by one transition."""

    request_id: str
    state: str
    payload: Any | None = None


def clip_deadline(now: float, budget: float, end: float | None = None) -> float:
    """Derive the one deadline: the shorter available budget wins.

    Mirrors the embedding-worker propagation pattern: the bounded operation
    end can only shorten, never extend, the per-request wait.  The result is
    computed once at admission and never recomputed.
    """
    deadline = now + budget
    if end is not None:
        deadline = min(deadline, end)
    return deadline


def _check_id(value: Any, name: str) -> None:
    if type(value) is not str or not 1 <= len(value) <= _ID_MAX:
        raise OwnershipError(f"{name} refused")


def _check_budget(value: Any) -> float:
    if type(value) is bool or type(value) not in (int, float):
        raise OwnershipError("budget refused")
    budget = float(value)
    if not math.isfinite(budget) or budget <= 0:
        raise OwnershipError("budget refused")
    return budget


def _check_limit(value: Any, name: str) -> None:
    if type(value) is not int or value < 1:
        raise OwnershipError(f"{name} refused")


def _check_lifecycle(value: Any, name: str) -> None:
    if not callable(getattr(value, name, None)):
        raise OwnershipError("collaborator refused")


class RerankRequestOwner:
    """Own admitted rerank requests over one controlled collaborator.

    ``clock`` is a controllable monotonic clock callable returning seconds.
    ``collaborator`` must provide callable ``start(request)``,
    ``cancel(request)``, ``warm()`` and ``stop()``.  ``start`` and ``cancel``
    receive the exact admitted ``Request`` value so the nominal per-admission
    handle passes through the collaborator boundary; ``stop`` is the
    terminal collaborator release and is invoked exactly once per owner.

    ``max_retained_results`` bounds each owner's completed-payload history,
    oldest retired first, so sequential work cannot expand one owner's
    retained result history indefinitely.  ``max_retained_owners`` bounds how
    many owners keep retained state at once (oldest owner retired first), and
    ``max_terminal_records`` bounds the terminal records that keep duplicate
    refusal and late-callback refusal exact while a terminal operation is
    still observable.

    Transitions are serialized by one internal lock.  A terminal outcome is
    established atomically before any external collaborator effect; no lock
    is held across a blocking collaborator call, so a second actor can never
    repeat a release.  A collaborator call that fails after its outcome is
    established (a failing cancel, a failing start) leaves the outcome
    settled.  Outstanding start, cancel, warm and stop effects are accounted
    under the transition lock while the collaborator is called outside it:
    close reports busy while any effect is outstanding (a cancel in flight
    even after its quiescence callback, a warm in flight, or a concurrent
    close whose terminal stop has not completed), and a warm that returns
    after close cannot report readiness.

    Explicit drain withdraws readiness and shuts admission under the same
    lock. Earlier admissions retain their normal lifecycle and accounting.
    The external worker still settles admitted device work and calls close
    after it resolves any uncertain completion.
    """

    def __init__(
        self,
        *,
        max_pending: int,
        max_inflight: int,
        clock: Callable[[], float],
        collaborator: Any,
        lifetime_seconds: float | None = None,
        max_retained_results: int = 16,
        max_retained_owners: int = 16,
        max_terminal_records: int = 128,
    ) -> None:
        _check_limit(max_pending, "max_pending")
        _check_limit(max_inflight, "max_inflight")
        _check_limit(max_retained_results, "max_retained_results")
        _check_limit(max_retained_owners, "max_retained_owners")
        _check_limit(max_terminal_records, "max_terminal_records")
        if not callable(clock):
            raise OwnershipError("clock refused")
        for name in ("start", "cancel", "warm", "stop"):
            _check_lifecycle(collaborator, name)
        end: float | None
        if lifetime_seconds is None:
            end = None
        else:
            if (
                type(lifetime_seconds) is bool
                or not math.isfinite(float(lifetime_seconds))
                or float(lifetime_seconds) <= 0
            ):
                raise OwnershipError("lifetime refused")
            end = float(clock()) + float(lifetime_seconds)
        self._max_pending = max_pending
        self._max_inflight = max_inflight
        self._clock = clock
        self._col = collaborator
        self._end = end
        self._lock = threading.Lock()
        self._op_counter = 0
        self._slots: dict[str, dict[str, Any]] = {}
        self._queue: list[str] = []
        self._inflight: set[str] = set()
        self._effects: Counter = Counter()
        self._tombstones: OrderedDict[str, tuple[str, str]] = OrderedDict()
        self._latest_warm_attempt: object | None = None
        self._warmed = False
        self._draining = False
        self._closed = False
        self._stopped = False
        self._max_retained = max_retained_results
        self._max_retained_owners = max_retained_owners
        self._max_terminal_records = max_terminal_records
        self._delivered: OrderedDict[str, OrderedDict[str, Any]] = OrderedDict()
        self._retired: OrderedDict[str, int] = OrderedDict()

    # ------------------------------------------------------------------ #
    # Observable accounting and status
    # ------------------------------------------------------------------ #

    @property
    def pending_count(self) -> int:
        with self._lock:
            return len(self._queue)

    @property
    def inflight_count(self) -> int:
        with self._lock:
            return len(self._inflight)

    @property
    def queue(self) -> tuple[str, ...]:
        """The pending request IDs, head first, unchanged by observation."""
        with self._lock:
            return tuple(self._slots[op]["request"].request_id for op in self._queue)

    def state(self, operation: str) -> str | Refused:
        """The state of one admitted operation, or a content-free refusal."""
        _check_id(operation, "operation")
        with self._lock:
            slot = self._slots.get(operation)
            if slot is not None:
                return slot["state"]
            record = self._tombstones.get(operation)
            if record is not None:
                return record[0]
            return Refused(REF_UNKNOWN)

    @property
    def status(self) -> str:
        """Running, warmed or closed; the readiness split stays distinct."""
        with self._lock:
            if self._closed:
                return "closed"
            return "warmed" if self._warmed else "running"

    def readiness(self) -> bool:
        """True only for a live, loaded/warmed collaborator (16.6, 14.4)."""
        with self._lock:
            return not self._closed and self._warmed

    def results(self, owner: str) -> dict[str, Any]:
        """Retained payloads for this exact owner, oldest retired first.

        The retained history is bounded by ``max_retained_results`` and the
        set of owners with retained state by ``max_retained_owners``; it is
        never assigned to another admitted identity.
        """
        _check_id(owner, "owner")
        with self._lock:
            return dict(self._delivered.get(owner, {}))

    def retired(self, owner: str) -> int:
        """How many of this owner's completed payloads were retired."""
        _check_id(owner, "owner")
        with self._lock:
            return self._retired.get(owner, 0)

    # ------------------------------------------------------------------ #
    # Explicit state transitions
    # ------------------------------------------------------------------ #

    def begin_drain(self) -> None:
        """Permanently withdraw readiness and refuse new admissions and warm attempts."""
        with self._lock:
            self._draining = True
            self._warmed = False
            self._latest_warm_attempt = None

    def admit(self, owner: str, request_id: str, budget: float) -> Request | Refused:
        """Admit one already-admitted opaque request under this owner.

        Accounts the pending and in-flight bounds separately: admission is
        refused when either bound is already reached, leaving the existing
        queue and accounting intact.  The deadline derives once from the
        shorter available budget and never extends later.  A request ID that
        is still live or still inside the bounded terminal records is
        refused as a duplicate; once the earlier terminal records have been
        evicted, the same owner and request ID may be admitted again as a
        new operation.  Every admission issues a fresh immutable operation
        handle on the returned ``Request``.
        """
        _check_id(owner, "owner")
        _check_id(request_id, "request_id")
        budget = _check_budget(budget)
        with self._lock:
            if self._closed or self._draining:
                return Refused(REF_CLOSED)
            if self._id_in_use(request_id):
                return Refused(REF_DUPLICATE)
            now = float(self._clock())
            deadline = clip_deadline(now, budget, self._end)
            if deadline <= now:
                return Refused(REF_EXPIRED_AT_ADMIT)
            if len(self._queue) >= self._max_pending:
                return Refused(REF_PENDING_FULL)
            if len(self._inflight) >= self._max_inflight:
                return Refused(REF_INFLIGHT_FULL)
            self._op_counter += 1
            operation = f"op-{self._op_counter:010d}"
            request = Request(owner, request_id, deadline, operation)
            self._slots[operation] = {
                "request": request,
                "state": PENDING,
                "deadline": deadline,
                "awaiting": False,
                "started": False,
                "cancel_requested": False,
                "effect_sent": False,
            }
            self._queue.append(operation)
        return request

    def dispatch(self) -> str | None:
        """Move the head pending operation toward running, if a slot is free.

        Queue expiry is handled first: expired pending entries release their
        pending slot before anything is dispatched.  The head operation moves
        to STARTING and keeps the in-flight reservation across the external
        start call, which is made without the lock held while the effect is
        accounted under it.  When the start is acknowledged, the operation
        becomes RUNNING, or it settles CANCELLED or EXPIRED with exactly one
        collaborator cancel effect issued for the work that has now started.
        A start that fails terminates the operation as FAILED (or only
        releases an already terminal one) without any cancel effect, because
        the operation never started.
        """
        with self._lock:
            if self._closed:
                return None
            self._purge_expired_pending()
            if not self._queue or len(self._inflight) >= self._max_inflight:
                return None
            operation = self._queue.pop(0)
            slot = self._slots[operation]
            slot["state"] = STARTING
            self._inflight.add(operation)
            request = slot["request"]
            self._effects["start"] += 1
        started_ok = True
        try:
            self._col.start(request)
        except Exception:
            started_ok = False
        finally:
            with self._lock:
                self._release_effect("start")
        if not started_ok:
            with self._lock:
                slot = self._slots.get(operation)
                if slot is not None:
                    if slot["state"] is STARTING:
                        slot["state"] = FAILED
                    if operation in self._inflight:
                        self._inflight.discard(operation)
                        self._tombstone(operation, slot["state"])
            return None
        return self._start_ack(operation, request)

    def _start_ack(self, operation: str, request: Request) -> str:
        """Settle the acknowledged start; issue the deferred stop effect once."""
        with self._lock:
            slot = self._slots.get(operation)
            if slot is None:
                return request.request_id
            slot["started"] = True
            if slot["state"] is STARTING:
                if slot["cancel_requested"]:
                    slot["state"] = CANCELLED
                elif float(self._clock()) >= slot["deadline"]:
                    slot["state"] = EXPIRED
                else:
                    slot["state"] = RUNNING
            send = slot["state"] in (CANCELLED, EXPIRED) and not slot["effect_sent"]
            if send:
                slot["awaiting"] = True
                slot["effect_sent"] = True
                self._effects["cancel"] += 1
        if send:
            try:
                self._col.cancel(request)
            finally:
                with self._lock:
                    self._release_effect("cancel")
        return request.request_id

    def process_deadlines(self) -> tuple[str, ...]:
        """Terminal-mark every operation whose one deadline has passed.

        Expired pending operations release their pending slot.  An expiry
        while starting or running terminates the caller result; the exact
        operation keeps its in-flight slot until it has actually stopped
        (``stop_ack`` after the start is acknowledged), and a starting
        expiry defers its one stop effect to the start acknowledgment.
        Returns the operation handles newly terminal, in observation order.
        """
        with self._lock:
            if self._closed:
                return ()
            now = float(self._clock())
            newly: list[str] = []
            for operation in self._purge_expired_pending():
                newly.append(operation)
            for operation in sorted(self._inflight):
                slot = self._slots.get(operation)
                if (
                    slot is not None
                    and slot["state"] in (STARTING, RUNNING)
                    and now >= slot["deadline"]
                ):
                    slot["state"] = EXPIRED
                    slot["awaiting"] = True
                    newly.append(operation)
        return tuple(newly)

    def finish(self, owner: str, operation: str, payload: Any) -> Outcome | Refused:
        """Deliver one collaborator result to the exact admitted operation.

        The original deadline is re-checked at completion even when the
        expiry tick has not run: a late result settles the outcome as
        EXPIRED and stays refused.  A result cannot change a terminal
        outcome, cannot reach a start that has not been acknowledged, and
        cannot be assigned to another admitted identity.
        """
        _check_id(owner, "owner")
        _check_id(operation, "operation")
        with self._lock:
            slot = self._slots.get(operation)
            if slot is None:
                if operation in self._tombstones:
                    return Refused(REF_TERMINAL)
                return Refused(REF_UNKNOWN)
            request = slot["request"]
            if request.owner != owner:
                return Refused(REF_FOREIGN)
            if slot["state"] is STARTING:
                return Refused(REF_BUSY)
            if slot["state"] is not RUNNING:
                return Refused(REF_TERMINAL)
            if float(self._clock()) >= slot["deadline"]:
                slot["state"] = EXPIRED
                slot["awaiting"] = True
                return Refused(REF_EXPIRED)
            slot["state"] = SUCCESS
            if operation in self._inflight:
                self._inflight.discard(operation)
                self._tombstone(operation, SUCCESS)
            self._retain(owner, request.request_id, payload)
        return Outcome(request.request_id, SUCCESS, payload)

    def stop_ack(self, operation: str) -> Refused | None:
        """Quiescence: the exact operation has actually stopped.

        Releases the in-flight slot held by an expired or cancelled
        operation exactly once, and only after the start was acknowledged;
        a start still in flight is refused without release.  The terminal
        outcome is unchanged; an outstanding stop effect is accounted
        separately and still holds close busy.
        """
        _check_id(operation, "operation")
        with self._lock:
            slot = self._slots.get(operation)
            if slot is None:
                if operation in self._tombstones:
                    return Refused(REF_TERMINAL)
                return Refused(REF_UNKNOWN)
            if slot["state"] not in (EXPIRED, CANCELLED) or not slot["started"]:
                return Refused(REF_BUSY)
            if operation not in self._inflight:
                return Refused(REF_TERMINAL)
            self._inflight.discard(operation)
            self._tombstone(operation, slot["state"])
            return None

    def abnormal(self, operation: str) -> Outcome | Refused:
        """Abnormal operation termination: the operation actually stopped.

        Terminal FAILED with the in-flight slot released.  A start still in
        flight is refused without release, and a later result for this
        identity is still refused.
        """
        _check_id(operation, "operation")
        with self._lock:
            slot = self._slots.get(operation)
            if slot is None:
                if operation in self._tombstones:
                    return Refused(REF_TERMINAL)
                return Refused(REF_UNKNOWN)
            request = slot["request"]
            if slot["state"] is STARTING:
                return Refused(REF_BUSY)
            if slot["state"] is not RUNNING:
                return Refused(REF_TERMINAL)
            slot["state"] = FAILED
            if operation in self._inflight:
                self._inflight.discard(operation)
                self._tombstone(operation, FAILED)
            return Outcome(request.request_id, FAILED)

    def cancel(self, owner: str, operation: str) -> Outcome | Refused:
        """Owner-scoped cancellation acting only on a matching live operation.

        Pending cancellation removes just that entry.  Running cancellation
        establishes the terminal CANCELLED outcome atomically before the
        external collaborator cancel effect (invoked without the lock held
        while the effect is accounted under it) and acknowledges release only
        after quiescence (``stop_ack``).  A cancel that lands while the
        start is in flight settles the CANCELLED outcome immediately, keeps
        the in-flight slot, and defers the single collaborator cancel effect
        until the start is acknowledged.  An operation the owner does not
        own is refused and left untouched.
        """
        _check_id(owner, "owner")
        _check_id(operation, "operation")
        with self._lock:
            slot = self._slots.get(operation)
            if slot is None:
                if operation in self._tombstones:
                    return Refused(REF_TERMINAL)
                return Refused(REF_UNKNOWN)
            request = slot["request"]
            if request.owner != owner:
                return Refused(REF_FOREIGN)
            if slot["state"] is PENDING:
                self._queue.remove(operation)
                slot["state"] = CANCELLED
                self._tombstone(operation, CANCELLED)
                return Outcome(request.request_id, CANCELLED)
            if slot["state"] is STARTING:
                slot["cancel_requested"] = True
                slot["state"] = CANCELLED
                return Outcome(request.request_id, CANCELLED)
            if slot["state"] is not RUNNING:
                return Refused(REF_TERMINAL)
            slot["state"] = CANCELLED
            slot["awaiting"] = True
            slot["effect_sent"] = True
            self._effects["cancel"] += 1
        try:
            self._col.cancel(request)
        finally:
            with self._lock:
                self._release_effect("cancel")
        return Outcome(request.request_id, CANCELLED)

    def warm(self) -> Refused | None:
        """Warm the collaborator; readiness is re-checked on every attempt.

        The latest started attempt owns readiness. While it runs, the owner
        reports running. Only its success publishes warmth. Each attempt
        settles readiness and effect accounting under the same lock, so
        close stays busy until all outstanding callbacks have settled.
        Drain invalidates the attempt's readiness publication. A successful
        callback already in flight still returns None for that attempt.
        """
        with self._lock:
            if self._closed or self._draining:
                return Refused(REF_CLOSED)
            attempt = self._latest_warm_attempt = object()
            self._warmed = False
            self._effects["warm"] += 1
        warm_ok = False
        try:
            self._col.warm()
            warm_ok = True
        except (CancelledError, InterruptedError):
            raise
        except Exception:
            return Refused(REF_WARM_FAILED)
        finally:
            with self._lock:
                if attempt is self._latest_warm_attempt:
                    self._warmed = warm_ok
                self._release_effect("warm")
        return None

    def close(self) -> Refused | None:
        """Terminal release; refuses while any effect or operation is in flight.

        In flight covers a start, cancel, warm or stop effect, an operation
        awaiting quiescence, and a concurrent close whose terminal stop has
        not completed, so close reports busy while any of them is
        outstanding. During explicit drain, pending operations also hold
        close busy and retain their existing dispatch, cancellation and
        expiry paths. Ordinary close settles remaining pending operations
        as CLOSED. The collaborator's stop is invoked exactly once,
        without the lock held while the effect is accounted under it.
        """
        with self._lock:
            if self._inflight or self._effects or (self._draining and self._queue):
                return Refused(REF_BUSY)
            if self._closed:
                return None
            for operation in list(self._queue):
                self._slots[operation]["state"] = CLOSED
                self._tombstone(operation, CLOSED)
            self._queue.clear()
            self._closed = True
            self._warmed = False
            should_stop = not self._stopped
            if should_stop:
                self._stopped = True
                self._effects["stop"] += 1
        try:
            if should_stop:
                self._col.stop()
        finally:
            if should_stop:
                with self._lock:
                    self._release_effect("stop")
        return None

    # ------------------------------------------------------------------ #
    # Internals (called with the lock held)
    # ------------------------------------------------------------------ #

    def _release_effect(self, kind: str) -> None:
        """Release one accounted outstanding effect of ``kind``."""
        self._effects[kind] -= 1
        if self._effects[kind] == 0:
            del self._effects[kind]

    def _id_in_use(self, request_id: str) -> bool:
        if any(slot["request"].request_id == request_id for slot in self._slots.values()):
            return True
        return any(rid == request_id for _state, rid in self._tombstones.values())

    def _purge_expired_pending(self) -> list[str]:
        now = float(self._clock())
        expired: list[str] = []
        for operation in [op for op in self._queue if now >= self._slots[op]["deadline"]]:
            self._queue.remove(operation)
            self._slots[operation]["state"] = EXPIRED
            expired.append(operation)
            self._tombstone(operation, EXPIRED)
        return expired

    def _tombstone(self, operation: str, state: str) -> None:
        """Release a live slot into the bounded terminal records."""
        slot = self._slots.pop(operation, None)
        request_id = slot["request"].request_id if slot is not None else ""
        self._tombstones[operation] = (state, request_id)
        self._tombstones.move_to_end(operation)
        while len(self._tombstones) > self._max_terminal_records:
            self._tombstones.popitem(last=False)

    def _retain(self, owner: str, request_id: str, payload: Any) -> None:
        """Retain one completed payload under the per- and cross-owner bounds."""
        delivered = self._delivered.get(owner)
        if delivered is None:
            delivered = OrderedDict()
            self._delivered[owner] = delivered
            while len(self._delivered) > self._max_retained_owners:
                old_owner, _ = self._delivered.popitem(last=False)
                self._retired.pop(old_owner, None)
        if request_id in delivered:
            self._retired[owner] = self._retired.get(owner, 0) + 1
        delivered[request_id] = payload
        delivered.move_to_end(request_id)
        while len(delivered) > self._max_retained:
            delivered.popitem(last=False)
            self._retired[owner] = self._retired.get(owner, 0) + 1
        self._delivered.move_to_end(owner)
