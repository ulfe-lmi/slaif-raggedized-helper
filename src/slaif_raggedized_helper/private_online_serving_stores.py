"""Existing-only custody for operation-scoped private serving stores.

The private configured serving entry borrows two already-created private
stores for one bounded operation without owning their finite lifetimes.
This module adds the missing private owner: the trusted caller creates the
owner with one original finite absolute operation end, then acquires the
two approved store roots onto that exact owner.  The owner holds the end
as its single-use boundary, acquires both stores only through the current
owners' existing-only typed opens, and preserves the end across
acquisition and every later read.  The same owner can be used as a bounded
startup observation lease or as a fresh lease for an already admitted
route in later scopes, while the pinned query and source authorization
owners keep their own responsibilities. For private citation image work,
the original-only entry uses that same owner and exact end with only
the approved original root.

The trusted end is admitted within the existing shared 30-second ceiling
before either typed open, and the same end is checked after each actual
acquisition with the acquired object held before the check, so an expired
pair is never returned.  Each genuine handle is attached to the exact
caller-held owner immediately, so every ordinary acquisition failure,
including a pending cleanup, returns the fixed content-free refusal with
the known-open handle left reachable for a supported release retry.
Release and partial-acquisition rollback share one independent
reverse-order close: every held close is attempted, even across a
non-Exception interruption.  Ordinary outward errors keep the one fixed
content-free result, and the first actual interruption keeps its
identity.  The owner creates nothing and holds no hidden descriptor of
its own.

The second private owner is the one redacted caller-retained custody
slot of the private connected search leaf: the trusted caller creates
the custody before execution and supplies it with the exact typed
serving-store roots at the leaf.  One bounded nonblocking reservation
serializes the custody object across a request and its cleanup and one
quiescent caller-owned retry.  ``reserve`` is taken only when no
retained pending custody is attached and no competing call or
reentrant claim holds the reservation, with no wait and no second
attachment.  The leaf constructs one fresh empty pair under its exact
captured operation end and ``attach``es it to this custody before the
first typed open; the holder keeps that exact pair across every
exception.  ``settle`` reconciles the exact attached pair from the
actual attached-store states after the leaf's attempted cleanup,
detaches a confirmed clean pair, and releases the reservation on every
exit.  A confirmed clean pair clears the custody slot, while a pending
or uncertain attached pair remains reachable from this exact caller
object for the one explicit quiescent retry, which takes the same
reservation, invokes the attached pair's one existing independent
release, and frees only the same held pair on a confirmed clean
result.  A non-Exception interruption inside that retry keeps its
identity, and the reservation still releases.  The custody owns no
background work, creates nothing and holds no hidden descriptor of its
own.
"""

from __future__ import annotations

import math
import threading
import time
from _thread import LockType

from .derived_store import Store as _DerivedStore
from .source_admission import OriginalStore as _OriginalStore

__all__ = ["ExistingStorePair", "SearchStoreCustody", "StorePairError"]

_REFUSAL = "existing store pair unavailable"
_CEILING = 30.0


class StorePairError(ValueError):
    """Fixed content-free refusal for one bounded store-pair failure."""


def _first_fault(*faults):
    """Select the first interruption, otherwise the first ordinary fault."""
    ordinary = None
    for fault in faults:
        if fault is None:
            continue
        if not isinstance(fault, Exception):
            return fault
        if ordinary is None:
            ordinary = fault
    return ordinary


def _outward(fault) -> None:
    """Propagate one bounded fault outside its handler.

    A non-Exception interruption keeps its identity, and an ordinary
    fault becomes the fixed content-free refusal without retaining the
    caught error as causal context.
    """
    if not isinstance(fault, Exception):
        raise fault
    raise StorePairError(_REFUSAL) from None


def _admit_end(end: float):
    """Admit the trusted exact finite end within the shared 30-second ceiling."""
    now = time.monotonic()
    if type(end) is not float or not math.isfinite(end) or not now < end <= now + _CEILING:
        return StorePairError(_REFUSAL)
    return None


def _end_held(end: float) -> bool:
    """Report whether the same end is still held by the polling clock."""
    return time.monotonic() < end


class ExistingStorePair:
    """One single-use lifetime over an existing original and derived store pair.

    The trusted caller creates the owner with one original finite
    absolute operation end, which the owner holds as its single-use
    boundary.  ``acquire`` attaches each genuine handle to this exact
    owner as it is acquired and returns the exact owner only after both
    typed opens and the final end validation succeed. ``acquire_original``
    is an alternative on the same single-use owner, leaving the derived
    slot empty. ``release`` closes
    the derived store first and then the original store, each attempt
    independent.
    """

    def __init__(self, end: float):
        self.end = end
        self.original = None
        self.derived = None
        self._claimed = False

    def acquire(self, original_root: str, derived_root: str) -> "ExistingStorePair":
        """Acquire the existing original and derived stores onto this owner.

        A reentrant or repeated acquisition of an already claimed owner is
        refused before changing its state.  The original finite end is
        admitted within the existing shared 30-second ceiling before
        either typed open, and each store is acquired only through its
        current owner's existing-only typed open.  The same end is checked
        after each actual acquisition with the acquired object held before
        the check; a crossed end rolls the held handles back in reverse
        order and refuses, so an expired pair is never returned.  Every
        ordinary acquisition failure, including a pending cleanup, returns
        the fixed content-free refusal with the genuine handles left
        attached for a supported release retry, and the first actual
        interruption keeps its identity.
        """
        end = self.end
        fault = self._claim_original(original_root, end)
        if fault is None:
            fault = self._acquire_derived(derived_root, end)
        if fault is None:
            return self
        _outward(fault)

    def acquire_original(self, original_root: str) -> "ExistingStorePair":
        """Acquire only the existing original for private citation image work.

        The exact finite end and single-use claim apply to both entries.
        A late original is held before rollback. The caller retains the
        owner for release and for any pending cleanup retry.
        """
        fault = self._claim_original(original_root, self.end)
        if fault is None:
            return self
        _outward(fault)

    def release(self) -> None:
        """Close the derived store and then the original store.

        Every held close is attempted independently in reverse
        acquisition order, even when the first reports a non-Exception
        interruption.  Ordinary faults are reported as the fixed
        content-free refusal, and the first actual interruption keeps its
        identity over any ordinary fault.  A clean repeat closes nothing
        and returns quietly.
        """
        fault = self._release_fault()
        if fault is not None:
            _outward(fault)

    def _release_fault(self):
        """Attempt every held close in reverse order and return the selected fault."""
        first = None
        for store in (self.derived, self.original):
            if store is None:
                continue
            try:
                store.close()
            except BaseException as exc:
                if first is None:
                    first = exc
                elif not isinstance(exc, Exception) and isinstance(first, Exception):
                    first = exc
        return first

    def _claim_original(self, original_root, end):
        if self._claimed:
            raise StorePairError(_REFUSAL)
        self._claimed = True
        fault = _admit_end(end)
        if fault is not None:
            return fault
        try:
            self.original = _OriginalStore._open_existing(original_root, end=end)
        except BaseException as exc:
            return exc
        if not _end_held(end):
            return _first_fault(StorePairError(_REFUSAL), self._release_fault())
        return None

    def _acquire_derived(self, derived_root, end):
        try:
            self.derived = _DerivedStore._open_existing(derived_root, end=end)
        except BaseException as exc:
            return _first_fault(exc, self._release_fault())
        if not _end_held(end):
            return _first_fault(StorePairError(_REFUSAL), self._release_fault())
        return None


class _StorePairCustody:
    """One caller-retained custody slot for one operation store pair.

    ``reserve`` takes the one bounded
    nonblocking reservation that serializes the custody object across
    a request and its cleanup and one quiescent caller-owned retry:
    the nonblocking acquisition runs first, and a retained pending
    custody, an active competing call or a reentrant claim is refused
    before changing any state, with no wait and no second attachment.
    Both the retained-pair and cleared-slot refusals decide under the
    acquired reservation, an acquired refusal releasing it exactly
    once, and the successful reserve hands the held reservation to the
    existing settle path.  ``attach`` binds the one fresh empty pair the
    leaf constructed under its exact captured operation end while the
    reservation is held.  ``settle`` reconciles the exact attached
    pair from the actual attached-store states after the leaf's
    attempted cleanup, detaches a confirmed clean pair, and releases
    the reservation on every exit.  A pending or uncertain attached
    pair stays reachable from this exact caller object, and the one
    explicit quiescent ``retry_release`` invokes the attached pair's
    one existing independent release, freeing only the same held pair
    on a confirmed clean result while keeping a latched uncertain
    lower close attached.  A non-Exception interruption inside the
    retry keeps its identity, and the reservation still releases.
    The custody owns no background work, creates nothing and holds no
    hidden descriptor of its own.
    """

    def __init__(self):
        self.pair = None
        self._reservation = threading.Lock()

    def _initialized(self) -> bool:
        return (
            type(getattr(self, "_reservation", None)) is LockType
            and type(getattr(self, "pair", self)) in (type(None), ExistingStorePair)
        )

    def reserve(self) -> None:
        """Take the one bounded nonblocking reservation.

        The nonblocking acquisition runs first, and a retained pending
        custody, an active competing call or a reentrant claim is
        refused before changing any state, with no wait and no second
        attachment.  The retained pair is observed at acquisition: the
        acquired refusal releases the reservation exactly once, and the
        successful reserve hands the held reservation to the existing
        settle path.
        """
        if not self._reservation.acquire(blocking=False):
            raise StorePairError(_REFUSAL)
        if self.pair is not None:
            # A pair retained at acquisition: the fixed refusal, with
            # the reservation released exactly once.
            self._reservation.release()
            raise StorePairError(_REFUSAL)

    def attach(self, pair) -> None:
        """Bind the one fresh empty pair constructed under the leaf's
        exact captured operation end.  The caller holds the
        reservation."""
        self.pair = pair

    def _settle(self) -> bool:
        """Confirm and detach a clean pair under the held reservation.

        The return value belongs to this settlement, even if a later retry
        subsequently clears a retained pair. Pending and uncertain pairs
        stay attached when the reservation is released.
        """
        try:
            pair = self.pair
            clean = False
            if pair is not None:
                try:
                    clean = self._confirmed_clean(pair)
                except Exception:
                    # An ordinary reconciliation fault keeps the
                    # attached pair reachable; no state changes.
                    clean = False
            if clean:
                self.pair = None
            return clean
        finally:
            self._reservation.release()

    def retry_release(self) -> None:
        """Invoke the attached pair's one existing independent release
        under the same nonblocking reservation, after the operation is
        quiescent.  The nonblocking acquisition runs first, and a slot
        cleared at acquisition is refused with the same fixed
        content-free refusal and no release call.  A confirmed clean
        result frees only the same held pair; a pending or uncertain
        result stays attached and reachable, and a non-Exception
        interruption inside the release keeps its identity with the
        reservation still released exactly once.
        """
        if not self._reservation.acquire(blocking=False):
            raise StorePairError(_REFUSAL)
        try:
            pair = self.pair
            if pair is None:
                # The slot was cleared at acquisition: the same fixed
                # refusal, with no release call.
                raise StorePairError(_REFUSAL)
            pair.release()
            if self._confirmed_clean(pair):
                self.pair = None
        finally:
            self._reservation.release()

    @staticmethod
    def _confirmed_clean(pair) -> bool:
        """Report whether every attached handle closed cleanly with no
        pending or uncertain lower close."""
        for store in (pair.original, pair.derived):
            if store is None:
                continue
            if not store._closed or store._pending:
                return False
        return True


class SearchStoreCustody(_StorePairCustody):
    """Caller-retained pair custody for the connected search leaf."""

    def settle(self) -> None:
        self._settle()


class RetainedSpanStoreCustody(_StorePairCustody):
    """Caller-retained pair custody for the historical span route."""

    def settle(self) -> bool:
        return self._settle()


class AnswerStoreCustody(_StorePairCustody):
    """Caller-retained pair custody for the admitted answer route."""

    def settle(self) -> bool:
        return self._settle()


class PageStoreCustody(_StorePairCustody):
    """Retain the private citation image lease and its pending cleanup.

    The caller reserves and attaches a fresh owner before original-only
    acquisition. After release, settlement confirms cleanup or retains
    that exact owner for an explicit retry after quiescence.
    """

    def settle(self) -> bool:
        return self._settle()
