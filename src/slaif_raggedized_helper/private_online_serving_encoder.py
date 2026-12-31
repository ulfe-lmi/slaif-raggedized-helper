"""One private serving owner over the exact resident CPU encoder.

The private configured serving entry borrows one already-open nominal
resident encoder for the already-reviewed startup snapshot observer,
while the normal serving path acquires the actual encoder under the
trusted original startup end.  This module adds the missing private
owner: the trusted caller creates the owner with the already-approved
encoder declaration reference (one exact str path) and one original
exact finite float monotonic end, then acquires the real resident
encoder onto that exact owner.  The owner shares the existing bounded
declaration and manifest load body and pure parser with the current
named input adapter through the owned no-write load, uses the
existing fixed initialize, enter and close methods only, and retains
its owner before any live child acquisition.  The same open nominal
encoder can then be borrowed by the already-reviewed startup
snapshot observer, while the optional temporary startup store pair
and the policy capture retain their own caller-supplied scope; no
process or request wiring changes here.

The trusted end is admitted within the existing shared 30-second
ceiling before any file work, the same end is observed at the actual
load boundary before construction and after the actual resident
entry, and the constructed owner is attached to this exact
caller-held owner before the actual entry, so an expired or refused
acquisition is never returned and a crossed end rolls the attached
owner back through its exact fixed close.  Every ordinary
acquisition failure returns the fixed content-free refusal with the
known-open handle left reachable for a supported release retry, and
the release uses the exact fixed close method once with the first
actual interruption identity preserved.  The owner creates nothing
beyond the one resident encoder it acquires and holds no hidden
descriptor of its own.

Safety structure:

1. the owner is single-use: a reentrant or repeated acquisition is
   refused before changing its state, and the trusted end must be the
   one exact finite float within the existing shared 30-second
   ceiling before any file work;
2. the shared bounded load body runs exactly once for the approved
   declaration reference under the identical original end, the same
   end is observed at the actual load boundary before construction
   (a late lower result leaves zero construction), and the exact
   parsed nominal owner values and the held raw manifest bytes
   construct the actual resident owner through its private fixed
   initialization, which is attached to this exact owner before any
   live child acquisition;
3. the actual entry uses the existing fixed enter method over the
   same original end, and the same end is observed immediately after
   the actual entry returns with the constructed owner held; a late
   or refused entry rolls the attached owner back through its exact
   fixed close method and refuses, so an expired or refused
   acquisition is never returned and the known-live handle stays
   reachable for a supported cleanup retry;
4. every ordinary refusal - including a malformed or spent end, an
   invalid declared input, a late load result, a refused entry and a
   late entry return - normalizes to the one fixed content-free
   refusal with explicit cause and context suppression while the
   replaced ordinary exception is not retained in the outer failure
   frame and this layer's own retained values are released from
   every retained layer frame;
5. the release uses the exact fixed close method once: an ordinary
   close fault returns the one fixed refusal with the known-live
   handle left reachable for a supported retry, the first actual
   interruption keeps its identity, and a clean repeat closes
   nothing and returns quietly.
"""

from __future__ import annotations

import math
import time

from . import private_evaluate_encoder_input as encoder_input
from . import query_embedding as resident

__all__ = ["ServingResidentEncoder", "ServingResidentEncoderError"]

_REFUSAL = "private serving resident encoder unavailable"
_CEILING = 30.0


class ServingResidentEncoderError(ValueError):
    """Fixed content-free refusal for one bounded serving encoder failure."""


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


def _admit_end(end: float):
    """Admit the trusted exact finite end within the shared 30-second ceiling."""
    now = time.monotonic()
    if type(end) is not float or not math.isfinite(end) or not now < end <= now + _CEILING:
        return ServingResidentEncoderError(_REFUSAL)
    return None


class ServingResidentEncoder:
    """One single-use lifetime over the exact resident CPU encoder.

    The trusted caller creates the owner with the already-approved
    encoder declaration reference and one original finite absolute
    startup end, which the owner holds as its single-use boundary.
    ``acquire`` runs the shared bounded declaration and manifest load
    body once for that reference, constructs the actual resident
    owner through its private fixed initialization, attaches it to
    this exact owner before any live child acquisition, and enters it
    through the existing fixed entry under the same original end.
    ``release`` uses the exact fixed close method once.
    """

    def __init__(self, encoder_declaration: str, end: float):
        self.encoder_declaration = encoder_declaration
        self.end = end
        self.encoder = None
        self._claimed = False

    def acquire(self) -> "ServingResidentEncoder":
        """Acquire the exact resident encoder onto this owner.

        A reentrant or repeated acquisition of an already claimed
        owner is refused before changing its state.  The trusted
        original finite end is admitted within the existing shared
        30-second ceiling before any file work, the shared bounded
        load body runs exactly once for the approved declaration
        reference under the identical original end, the same end is
        observed at the actual load boundary before construction, and
        the actual entry uses the existing fixed enter method under
        the same original end.  The same end is observed immediately
        after the actual entry returns with the constructed owner
        held; a crossed end rolls the attached owner back through its
        exact fixed close method and refuses, so an expired or
        refused acquisition is never returned.  Every ordinary
        acquisition failure, including a pending cleanup, returns the
        fixed content-free refusal with the known-open handle left
        reachable for a supported release retry, and the first
        actual interruption keeps its identity.
        """
        if self._claimed:
            raise ServingResidentEncoderError(_REFUSAL)
        self._claimed = True
        fault = _admit_end(self.end)
        if fault is None:
            fault = self._acquire_encoder(self.encoder_declaration, self.end)
        if fault is None:
            return self
        if not isinstance(fault, Exception):
            first = fault
            fault = None
            raise first
        fault = None
        raise ServingResidentEncoderError(_REFUSAL) from None

    def release(self) -> None:
        """Close the attached resident encoder through its fixed close.

        An ordinary close fault returns the fixed content-free
        refusal with the known-live handle left reachable for a
        supported retry, the first actual interruption keeps its
        identity, and a clean repeat closes nothing and returns
        quietly.
        """
        fault = self._release_fault()
        if fault is None:
            return
        if not isinstance(fault, Exception):
            first = fault
            fault = None
            raise first
        fault = None
        raise ServingResidentEncoderError(_REFUSAL) from None

    def _release_fault(self):
        """Attempt the one held close and return the selected fault."""
        if self.encoder is None:
            return None
        try:
            self.encoder.close()
        except BaseException as exc:
            return exc
        return None

    def _acquire_encoder(self, reference, end):
        encoder_record = None
        declaration = None
        try:
            # Phase 1: the shared bounded declaration and manifest
            # load body runs exactly once for the approved reference
            # under the identical original end; the same end is
            # observed at the actual load boundary before
            # construction (a late lower result leaves no
            # construction).
            try:
                encoder_record = encoder_input.load_approved(reference, end)
            except BaseException as exc:
                return _first_fault(exc, self._release_fault())
            if time.monotonic() >= end:
                return _first_fault(
                    ServingResidentEncoderError(_REFUSAL), self._release_fault()
                )
            # Phase 2: the actual resident owner through its private
            # fixed initialization with the exact parsed nominal
            # owner values and the held raw manifest bytes; the
            # constructed owner is attached to this exact owner
            # before any live child acquisition.
            declaration = encoder_record.declaration
            try:
                self.encoder = resident.ResidentQueryEncoder._init_fixed_end(
                    end,
                    encoder_record.manifest,
                    declaration.artifact_root,
                    declaration.definition,
                    declaration.tokenizer_definition,
                    declaration.inventory_id,
                    declaration.tokenizer_runtime,
                    declaration.cpu_runtime,
                    worker_policy=declaration.worker_policy,
                )
            except BaseException as exc:
                return _first_fault(exc, self._release_fault())
            # Phase 3: the actual fixed entry over the same original
            # end; the same end is observed immediately after the
            # actual entry returns, and a late or refused entry rolls
            # the attached owner back through its exact fixed close.
            try:
                self.encoder.__enter__()
            except BaseException as exc:
                return _first_fault(exc, self._release_fault())
            if time.monotonic() >= end:
                return _first_fault(
                    ServingResidentEncoderError(_REFUSAL), self._release_fault()
                )
            return None
        finally:
            encoder_record = None
            declaration = None
