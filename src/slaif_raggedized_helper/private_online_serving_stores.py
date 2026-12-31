"""Existing-only custody for one operation-scoped original and derived store pair.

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
owners keep their own responsibilities.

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
"""

from __future__ import annotations

import math
import time

from .derived_store import Store as _DerivedStore
from .source_admission import OriginalStore as _OriginalStore

__all__ = ["ExistingStorePair", "StorePairError"]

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
    typed opens and the final end validation succeed.  ``release`` closes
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
        if self._claimed:
            raise StorePairError(_REFUSAL)
        self._claimed = True
        fault = _admit_end(self.end)
        if fault is None:
            fault = self._acquire_stores(original_root, derived_root, self.end)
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

    def _acquire_stores(self, original_root, derived_root, end):
        try:
            self.original = _OriginalStore._open_existing(original_root, end=end)
        except BaseException as exc:
            return exc
        if not _end_held(end):
            return _first_fault(StorePairError(_REFUSAL), self._release_fault())
        try:
            self.derived = _DerivedStore._open_existing(derived_root, end=end)
        except BaseException as exc:
            return _first_fault(exc, self._release_fault())
        if not _end_held(end):
            return _first_fault(StorePairError(_REFUSAL), self._release_fault())
        return None
