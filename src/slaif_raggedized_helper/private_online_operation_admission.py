"""Private typed online operation admission under one fixed end (objective 014).

Composes the accepted private components for the one trusted operator-owned
reader (ARCH 13.3-13.4/16.1-16.4 boundary, provenance A/I) under one
absolute caller-owned monotonic end pre-established before any supplied_bytes
or metadata work: the exact admitted ``PolicyCaptureReader`` observation
(``capture``), the pure supplied-policy wire decoder (``admit_policy_bytes``)
and the genuine fullscan supplied-supplied_bytes matcher's observed owner-phase
variant (``_match_supplied_observed``) for the exact required operations the
trusted route supplied.  The legacy ordinary private policy entries and the
independent source-read operation are unchanged: a standalone
``("sources:read",)`` tuple belongs to that separate source gate and is
refused by this entry before any reader call, and no pin is selected or
attached in this slice.

The entry is a typed internal outcome boundary: it proves what the trusted
observation can distinguish.  Success yields a small frozen envelope that
exposes the exact legacy ``PolicyRequestAdmission`` record from the
established ``_build_admission`` -- unchanged, so the nominal consumers
(``raw_hybrid_search._search_pinned`` and the ``raw_snapshot_pin`` guarded
expected route) consume it by exact type at the original end, bound to the
exact captured and reread-equal selected policy (``policy_id``, ``policy``)
-- alongside the immutable owner-binding to the trusted route's exact
required operations at the same end.  The record's operations field is the
full granted tuple, so the binding is what lets the returned value itself
distinguish two different supported route requirements for one principal
with broader grants; the trusted route's exact required operations are
admitted at the entry and are the operations the genuine match was required
to cover.  The one owned positive observation
supported by the matcher -- exactly one verified match followed by
insufficient required operations -- yields the specific bounded
``OnlineOperationOutcome`` only after the current selected-policy equality
(the fresh exact reread of the selected publication) also holds; a verified
match whose selection changed in the meantime stays a generic refusal.  The
definite invalid supplied shape (missing bytes, wrong type, outside the
admitted length bound or alphabet) and the unambiguous absence of a
verified match over the complete scan are the matcher's one private
authentication observation: they yield the one fixed private
authentication outcome, attributed like the specific denial only after
the current selected-policy equality (the fresh exact reread of the
selected publication) also holds, and an observed changed selection keeps
them a generic refusal.  The definite expiry at any fixed-end checkpoint
(the caller-owned end already passed, the remaining budget below the
reader's 1 ms floor before a reader call, or a late completion against
the fixed end) yields the bounded typed deadline outcome; a late usable
success, denial or authentication outcome is never delivered.  Every
other ordinary phase failure -- absent or malformed selection, decode
failure, ambiguous capture or observation failure, an observed changed
selection, the invalid policy or a multiple verified match -- is one
fixed input-free ``PolicyRequestError``: no principal, grants, raw
supplied bytes, policy or matched material enters any error, and no
ambiguous observation becomes a permission, authentication or
source-existence signal.

Boundaries: no public callable or constructor attaches an arbitrary view to
this path.  The entry accepts only the exactly admitted
``PolicyCaptureReader``, exact supplied_bytes bytes, the pre-established end and
the trusted route's exact required operations; no root path, arbitrary
selector, caller callback, view bytes, match DTO, pin, corpus filter, HTTP
status or dispatch is accepted.  The raw supplied_bytes is used only for the
bounded initial match and is cleared from this entry's and body's own
retained frames on success and failure; it is not retained in the admission
record, outcomes or diagnostics (not a zeroization claim).  A non-Exception
BaseException propagates by identity, preserving the owned reader's system
interruption and cleanup semantics.  Synthetic tests only: no write, no
supplied_bytes provisioning, no current authority invocation, no dispatch.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import time

from .private_policy_capture import PolicyCaptureReader
from .private_policy_request import (
    _MAX_DEADLINE_MS,
    _Refused,
    _build_admission,
    _call_deadline_ms,
    _still_within,
    PolicyRequestAdmission,
    PolicyRequestError,
)
from .supplied_policy import (
    _MAX_OPERATIONS,
    _OPERATION_VOCABULARY,
    _NoSuppliedMatch,
    _OperationDenied,
    _match_supplied_observed,
)
from .supplied_policy_wire import admit_policy_bytes

__all__ = ["OnlineOperationAdmission", "OnlineOperationOutcome"]

_OPERATION_DENIED = "online-operation-denied"
_UNAUTHENTICATED = "online-operation-unauthenticated"
_DEADLINE_EXPIRED = "online-operation-deadline-expired"


@dataclass(frozen=True, slots=True)
class OnlineOperationOutcome:
    """Fixed content-free bounded outcome the trusted observation can
    distinguish without any matched material: the one specific denial
    (exactly one verified match, current selected-policy equality, the
    required operations insufficient), the one fixed private
    authentication result (a definite invalid supplied shape or an
    unambiguous absence of a verified match, current selected-policy
    equality) and the definite expiry against the one absolute
    caller-owned end.  Carries no principal, grants, raw supplied
    bytes, policy or matched material.
    """

    kind: str


_OPERATION_DENIED_OUTCOME = OnlineOperationOutcome(_OPERATION_DENIED)
_UNAUTHENTICATED_OUTCOME = OnlineOperationOutcome(_UNAUTHENTICATED)
_DEADLINE_EXPIRED_OUTCOME = OnlineOperationOutcome(_DEADLINE_EXPIRED)


@dataclass(frozen=True, slots=True, repr=False)
class OnlineOperationAdmission:
    """Bounded success return: the exact legacy ``PolicyRequestAdmission``
    record, unchanged, alongside the immutable owner-binding to the trusted
    route's exact required operations at the same end.  The record's
    operations field is the full granted tuple, so the binding is what lets
    the returned value itself distinguish two different supported route
    requirements for one principal with broader grants.  Carries no
    principal, grants, raw supplied bytes, policy or matched material
    beyond the record itself.
    """

    admission: PolicyRequestAdmission
    required_operations: tuple[str, ...]

    def __repr__(self) -> str:
        return "OnlineOperationAdmission(<redacted>)"


class _SelectionMismatch(Exception):
    """Internal marker: an observed changed selection after the match.
    The denial attribution is ambiguous; a generic refusal, never a
    specific outcome."""

    def __init__(self) -> None:
        super().__init__()


def _operations_admitted(operations) -> bool:
    # One trusted route's exact required operations: a nonempty bounded,
    # strictly ascending tuple of the accepted operation vocabulary that
    # requires a search or answer operation, admitted before any reader
    # call.  A standalone source-read tuple belongs to the separate
    # source-read gate and is refused here.
    if type(operations) is not tuple or not 1 <= len(operations) <= _MAX_OPERATIONS:
        return False
    for index, operation in enumerate(operations):
        if type(operation) is not str or operation not in _OPERATION_VOCABULARY:
            return False
        if index and operations[index - 1] >= operation:
            return False
    return "search" in operations or "answer" in operations


def _admit_online_operation(reader, supplied_bytes, end, operations):
    """One actual phase body for the online operation owner under one
    exact absolute caller-owned end: the real capture, the pure decode,
    the observed genuine match for the exact required operations the
    trusted route supplied, the actual fresh selected reread, the exact
    captured bytes equality, the outcome or record assembly and the final
    time check.  Every observed phase reuses the same original cutoff, the
    relative reader calls keep their capped floors, and the reader still
    computes its own cooperative relative inner cutoff, so this body makes
    no new hard I/O interruption claim.

    Success assembles the bounded return through the established
    ``_build_admission``: the exact legacy record, so the nominal consumers
    consume it by exact type at the original end, alongside the immutable
    owner-binding to the trusted route's exact required operations at the
    same end; the record's operations field is the full granted tuple, so
    the returned value itself distinguishes the route requirement from the
    full grants, and the trusted route's exact required operations are the
    operations the genuine match was required to cover.  The trusted
    observation's
    distinguishable phases return bounded typed outcomes: the one owned
    positive verified-match observation with insufficient required
    operations, the definite invalid supplied shape and the unambiguous
    absence of a verified match over the complete scan -- each
    attributed only after the current selected-policy equality -- and
    the definite expiry at one of the fixed-end checkpoints.  Every
    other ordinary phase failure (absent or malformed selection, decode
    failure, ambiguous capture or observation failure, an observed
    changed selection, the invalid policy or a multiple verified match)
    is one fixed input-free ``PolicyRequestError`` carrying no caught
    cause or context; a non-Exception BaseException propagates by
    identity through the outer span.
    """
    outcome = None
    result = None
    error = None
    try:
        try:
            captured = reader.capture(deadline_ms=_call_deadline_ms(end))
            _still_within(end)
            policy = admit_policy_bytes(captured.wire_bytes)
            _still_within(end)
            verified_operation_denied = False
            verified_unauthenticated = False
            try:
                match = _match_supplied_observed(policy, supplied_bytes, operations)
            except _OperationDenied:
                # The one owned positive observation: exactly one
                # verified match, the required operations insufficient.
                # It is attributed to the current selected policy only
                # after the exact reread equality below; until then it
                # stays a generic refusal.
                verified_operation_denied = True
            except _NoSuppliedMatch:
                # The one private authentication observation: a
                # definite invalid supplied shape, or an unambiguous
                # absence of a verified match over the complete scan.
                # It is attributed to the current selected policy only
                # after the exact reread equality below; until then it
                # stays a generic refusal.
                verified_unauthenticated = True
            _still_within(end)
            fresh = reader.read_selection(deadline_ms=_call_deadline_ms(end))
            _still_within(end)
            if fresh.selection_bytes != captured.selection.selection_bytes:
                # An observed changed selection leaves the denial and
                # authentication attribution ambiguous: generic
                # refusal, no outcome and no record.
                raise _SelectionMismatch()
            if verified_operation_denied:
                # Current selected-policy equality held for the verified
                # match: the specific bounded outcome, no matched
                # material, no record.
                outcome = _OPERATION_DENIED_OUTCOME
            elif verified_unauthenticated:
                # Current selected-policy equality held for the
                # authentication observation: the one fixed private
                # authentication outcome, no matched material, no
                # record.
                outcome = _UNAUTHENTICATED_OUTCOME
            else:
                # The exact legacy record, unchanged, alongside the
                # immutable owner-binding to the trusted route's exact
                # required operations at the same end: the nominal
                # consumers consume the record by exact type, and the
                # returned value itself distinguishes the route
                # requirement from the record's full granted operations.
                record = _build_admission(reader, captured, policy, match, end)
                result = OnlineOperationAdmission(record, operations)
            _still_within(end)
        except _Refused:
            # A definite expiry at one of the fixed-end checkpoints: the
            # remaining budget below the reader's 1 ms floor before a
            # reader call, or a late completion against the fixed end.
            # The bounded typed outcome; a late usable success or denial
            # is never delivered.
            outcome = _DEADLINE_EXPIRED_OUTCOME
        except Exception:
            error = PolicyRequestError()
        # Raised after the handler exits: no caught cause or context is
        # retained; a non-Exception BaseException already propagated by
        # identity through the outer span.
        if error is not None:
            raise error
        if outcome is not None:
            return outcome
        return result
    finally:
        # The raw supplied_bytes is cleared from this owner phase body's own
        # retained frame on success and on every failure, without
        # changing the fixed content-free error or the identity
        # propagation of a non-Exception BaseException.
        supplied_bytes = None


def _admit_online_operation_fixed_end(reader, supplied_bytes, *, end, operations):
    """Fixed private end entry for the one trusted operator-owned
    reader: the caller pre-establishes the exact absolute monotonic end
    before any supplied_bytes or metadata work, and the exact nominal
    reader, the exact finite float end, the remaining budget within the
    existing whole-request ceiling and the trusted route's exact required
    operations are all admitted before any reader call; a standalone
    source-read tuple is refused here, and the separate source-read gate
    is left to its own entry.  A caller-owned end already at or past the
    current monotonic time is a definite expiry and returns the bounded
    typed deadline outcome without any reader call.  The same exact end is
    stored on the returned admission, with no relative reset; a remaining
    budget too short for the existing 1 ms floor refuses without I/O at
    the first reader call bound.  The yielded admission is the exact
    bounded success envelope exposing the exact legacy
    ``PolicyRequestAdmission`` bound to the exact selected policy
    alongside the immutable owner-binding to the trusted route's exact
    required operations at the same end; the record's recheck reuses the
    established policy boundary's exact latch/budget/observation-end
    semantics.  The raw supplied_bytes is used
    only for the bounded initial match and is cleared from the entry's own
    retained frame on success and on every failure, without changing the
    fixed content-free error or the identity propagation of a non-Exception
    BaseException.  This entry adds no public callable, no pin selection or
    attachment, no supplied_bytes reference reader, no environment, mode,
    callback or provider; the legacy private entries keep their exact
    types, deadlines and content-free errors.
    """
    try:
        if type(reader) is not PolicyCaptureReader:
            raise PolicyRequestError() from None
        if type(end) is not float or not math.isfinite(end):
            raise PolicyRequestError() from None
        if end - time.monotonic() > _MAX_DEADLINE_MS / 1000.0:
            raise PolicyRequestError() from None
        if not _operations_admitted(operations):
            raise PolicyRequestError() from None
        if end - time.monotonic() <= 0.0:
            # A definite expiry at the entry against the caller-owned
            # fixed end: bounded typed outcome, no reader call.
            return _DEADLINE_EXPIRED_OUTCOME
        return _admit_online_operation(reader, supplied_bytes, end, operations)
    finally:
        # The raw supplied_bytes is cleared from this entry's own retained
        # frame on success and on every failure, without changing the
        # fixed content-free error or the identity propagation of a
        # non-Exception BaseException.
        supplied_bytes = None
