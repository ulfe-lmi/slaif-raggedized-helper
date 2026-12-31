"""Bounded process-local serving operation slots under the reviewed
private route admission (objective 014, PAR-014-SERVING-OPERATION-SLOTS-A).

Admits one bounded search or answer operation from the reviewed private
route admission (ARCH 5.2/13.4/16.4/19.5/20 boundary, provenance A/I),
using only what the reviewed envelope already carries: the server
request ID, the exact bound policy admission record with its verified
principal, the owner-chosen route operation binding and the original
absolute monotonic end.  The enclosing route still owns fresh
observation and terminal delivery; this owner only decides, at one
admission cut, whether the operation may hold one owned process-local
slot.

The admission cut re-admits the nominal envelope field for field
before any comparison or lookup: the exact trusted route with its
owner-chosen fixed operation binding, the exact request shape for that
route, the bounded server request identity, the exact finite float end
and the original recorded end -- the bound record's recorded end
equals the envelope end.  The current validity of the bound admission
record is one genuine recheck under the fresh remaining original
budget, the established policy boundary's exact latch/budget/
observation-end semantics, and the bounded remaining duration is
compared against the existing whole-request ceiling before any
numeric conversion, so a finite stored end far over the ceiling stays
The established ambiguous observation refusal.  The cut retains the
exact original route, the admitted request reference, the bound
operation, the policy record, the request ID and the original end
that the genuine observation covered, and confirms those live
bindings under the pool lock before allocation and before
delivering a usable slot or a full-limit result, so a route whose
captured operation changed at the lock boundary releases no slot.
The original end bounds the actual slot lock acquisition and the
final admission cut: a spent end returns the bounded private outcome
before downstream work, and the final admission cut after the
bounded lock wait reconfirms the strict end, the invalid latch and
the live bindings without adding policy observation inside the pool
lock, applies the strict end to the full-limit outcome as well as a
usable slot, and releases no usable slot -- rolling the allocation
back -- when the original end has crossed, the record has latched
invalid or a live binding no longer holds.  No extra policy read or
retry is made: the single recheck is this cut's one
current-validity observation, and the enclosing route performs its
own terminal observation.

The operator-configured pool keeps the distinct finite limits of
ARCH 19.5 as typed configuration (ARCH 20): a finite total and a
finite per-principal limit, alongside the profile-constrained answer
limit of one (ARCH 5.2: one admitted answer pipeline, Qwen
parallelism 1), which is a module constant, never operator-configured.
One owned process-local slot is held per admitted operation up to its
eligible limit; at this boundary a full pool immediately returns the
fixed content-free private limit outcome for the enclosing 429
projection (ARCH 16.4: admission/queue limit reached).  The slot
covers the actual owned operation lifetime including cleanup: a
cancellation or slow cleanup cannot make capacity available until the
owner relinquishes it, the capacity is released exactly once after
actual cleanup -- including cancellation or ordinary failure -- and
the principal's empty accounting entries are cleared.  The release is
bound to the pool's actual live allocated handle identity: a copied,
unregistered or stale handle leaves the real capacity and the
per-principal counters intact, so an older owner cannot close a later
slot and the same owner's second closure is a no-op.  Principal
identity and the internal capacity state stay private: no principal,
route, request content, count or token leaves the pool in any
outcome, error or representation.

A separately owned private pending queue carries the same request
identity and the original end for queued operations (ARCH 19.5: every
queued item carries a deadline and owner request ID) and accounts for
its own finite limit, distinct from the slot pool's limits: a spent
end or a malformed identity or end refuses before any queue work, the
finite remaining duration is admitted against the existing
whole-request ceiling before the actual lock timeout, the actual
enqueue lock is bounded by the item's original end and the end is
applied again before publishing the item, so a late queue item
leaves occupancy unchanged.  The source-only path keeps its own
operation authority and its existing non-disclosing outcomes: the
standalone source-read binding is not a search or answer route
binding, fails the exact route check at this cut and never holds a
slot here.

Boundaries: retrieval, model dispatch, response staging, transport,
the 429 wire projection, configuration surfaces and production remain
outside this scope; the enclosing route consumes the owned slot and
the fixed outcomes.  This entry adds no public callable beyond the
one admission entry and the typed operator-configured owners, no
caller callback, view bytes, match DTO, HTTP status or dispatch.
Synthetic tests only: no write, no authentication material
provisioning, no current authority invocation beyond the bound
record's own recheck, no dispatch.  Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import math
import threading
import time
from collections import deque
from dataclasses import dataclass

from . import private_online_operation_admission as pooa
from . import private_online_request as por
from . import private_online_request_body as rob
from . import private_online_route_admission as pra
from . import private_policy_request as ppr
from .citation_registry import MAX_REQUEST_ID
from .private_policy_request import _MAX_DEADLINE_MS

__all__ = [
    "ANSWER_LIMIT",
    "SLOT_OUTCOME_REASONS",
    "admit_serving_operation",
    "ServingOperationQueue",
    "ServingOperationSlot",
    "ServingOperationSlots",
    "ServingPendingItem",
    "ServingSlotOutcome",
]

# The profile-constrained answer limit (ARCH 5.2): one admitted
# answer pipeline under the qualification profile, never
# operator-configured.
ANSWER_LIMIT = 1


@dataclass(frozen=True, slots=True)
class ServingSlotOutcome:
    """Fixed content-free bounded outcome of the serving slot cut.

    The fixed kind vocabulary is ``SLOT_OUTCOME_REASONS``: the full
    pool limit (total, per-principal or answer) for the enclosing 429
    projection, the definite expiry against the one original end, and
    the one generic refused cause.  Carries no principal, route,
    request content, count or token.
    """

    kind: str


# The fixed content-free cause vocabulary of this cut: the full-pool
# limit for the enclosing 429 projection, the definite expiry against
# the one original end, and one generic refusal for a changed,
# inconsistent, invalid or malformed bound input.
_SLOT_LIMIT = "serving-slot-limit"
_SLOT_DEADLINE_EXPIRED = "serving-slot-deadline-expired"
_SLOT_REFUSED = "serving-slot-refused"
SLOT_OUTCOME_REASONS = (_SLOT_LIMIT, _SLOT_DEADLINE_EXPIRED, _SLOT_REFUSED)

_LIMIT_OUTCOME = ServingSlotOutcome(_SLOT_LIMIT)
_DEADLINE_OUTCOME = ServingSlotOutcome(_SLOT_DEADLINE_EXPIRED)
_REFUSED_OUTCOME = ServingSlotOutcome(_SLOT_REFUSED)


def _limit_accepted(limit) -> bool:
    # Operator-configured finite limit: an exact positive int (never a
    # bool, zero or negative), per the typed configuration boundary.
    return type(limit) is int and limit >= 1


def _request_id_accepted(request_id) -> bool:
    # The same bounded server request identity the trusted owners
    # bound it: exact str within the retained 1..128 bound, strictly
    # UTF-8 encodable.
    if type(request_id) is not str or not 1 <= len(request_id) <= MAX_REQUEST_ID:
        return False
    try:
        request_id.encode("utf-8", "strict")
    except UnicodeEncodeError:
        return False
    return True


class ServingOperationSlots:
    """The operator-configured process-local serving operation pool.

    Keeps the distinct finite limits of ARCH 19.5 as typed
    configuration (ARCH 20): the finite total and the finite
    per-principal limit, alongside the module's profile-constrained
    answer limit of one.  One owned process-local slot is held per
    admitted operation; the internal capacity state and every
    principal identity stay private.
    """

    def __init__(self, total, per_principal):
        if not _limit_accepted(total) or not _limit_accepted(per_principal):
            raise ValueError("serving slots configuration refused")
        self._total = total
        self._per_principal = per_principal
        self._lock = threading.Lock()
        self._active = 0
        self._answer_active = 0
        self._principals = {}
        self._live = set()

    def __repr__(self) -> str:
        return "ServingOperationSlots(<redacted>)"

    def _enter(self, principal_id, route):
        # The pool lock is held: the O(1) limit checks and the
        # allocation, with no I/O and no extra observation.
        if self._active >= self._total:
            return None
        used = self._principals.get(principal_id, 0)
        if used >= self._per_principal:
            return None
        if (route is rob.OnlineRoute.ANSWER
                and self._answer_active >= ANSWER_LIMIT):
            return None
        token = ServingOperationSlot(self, principal_id, route)
        self._live.add(token)
        self._active += 1
        if route is rob.OnlineRoute.ANSWER:
            self._answer_active += 1
        self._principals[principal_id] = used + 1
        return token

    def _rollback(self, token):
        # The pool lock is held: a late allocation after the final
        # admission cut never holds capacity.
        token._release_locked()


class ServingOperationSlot:
    """One owned process-local slot covering the actual owned
    operation lifetime, including cleanup.

    The representation is redacted: no principal, route, pool or
    token material is ever rendered.  The capacity is released only by
    the owner's ``release`` after actual cleanup; a cancellation or
    slow cleanup cannot make capacity available earlier, and the slot
    is never released by garbage collection.  The release is bound to
    the pool's actual live allocated handle identity: a copied,
    unregistered or stale handle leaves the real capacity and the
    per-principal counters intact.
    """

    __slots__ = ("_pool", "_principal", "_route")

    def __init__(self, pool, principal_id, route):
        self._pool = pool
        self._principal = principal_id
        self._route = route

    def __repr__(self) -> str:
        return "ServingOperationSlot(<redacted>)"

    def release(self):
        """Release the capacity exactly once after actual cleanup,
        including cancellation or ordinary failure.

        Idempotent: a second or later closure by the same owner is a
        no-op.  Ownership is bound to the pool's actual live
        allocated handle identity, so a copied, unregistered or stale
        handle -- and an older owner closing a later slot -- leaves
        the real capacity and the per-principal counters intact.
        """
        with self._pool._lock:
            self._release_locked()

    def _release_locked(self):
        # The pool lock is held: the release is bound to the pool's
        # actual live allocated handle identity, so a copied,
        # unregistered or stale handle leaves real capacity and the
        # per-principal counters intact, and the actual handle
        # releases exactly once.
        if self not in self._pool._live:
            return
        self._pool._live.discard(self)
        self._pool._active -= 1
        if self._route is rob.OnlineRoute.ANSWER:
            self._pool._answer_active -= 1
        count = self._pool._principals[self._principal] - 1
        if count:
            self._pool._principals[self._principal] = count
        else:
            # Clear the principal's empty accounting entry.
            del self._pool._principals[self._principal]


@dataclass(frozen=True, slots=True, repr=False)
class ServingPendingItem:
    """One private pending queue item: the same server request
    identity and the original absolute monotonic end (ARCH 19.5: every
    queued item carries a deadline and owner request ID).  The
    representation is redacted."""

    request_id: str
    end: float

    def __repr__(self) -> str:
        return "ServingPendingItem(<redacted>)"


class ServingOperationQueue:
    """A separately owned private pending queue for operations that
    wait for a slot, with its own finite limit distinct from the slot
    pool's limits.  Every item carries the same request identity and
    the original end; the internal queue state stays private.
    """

    def __init__(self, limit):
        if not _limit_accepted(limit):
            raise ValueError("serving queue configuration refused")
        self._limit = limit
        self._lock = threading.Lock()
        self._items = deque()

    def __repr__(self) -> str:
        return "ServingOperationQueue(<redacted>)"

    def __len__(self):
        with self._lock:
            return len(self._items)

    def enqueue(self, request_id, end):
        """Carry one same-identity item under the original end.

        Returns the owned item, or the fixed content-free private
        outcome: the queue's own finite limit reached, the definite
        expiry of the supplied end before any queue work, or the one
        generic refused cause for a malformed identity or end or a
        finite remaining duration over the existing whole-request
        ceiling.  The actual enqueue lock is bounded by the item's
        original end and the end is applied again before publishing
        the item, so a late queue item leaves occupancy unchanged.
        """
        if not _request_id_accepted(request_id):
            return _REFUSED_OUTCOME
        if type(end) is not float or not math.isfinite(end):
            return _REFUSED_OUTCOME
        if not time.monotonic() < end:
            # A spent end: the bounded private outcome before any
            # downstream work.
            return _DEADLINE_OUTCOME
        remaining = end - time.monotonic()
        if remaining <= 0.0:
            return _DEADLINE_OUTCOME
        if remaining > _MAX_DEADLINE_MS / 1000.0:
            # A finite remaining duration over the existing
            # whole-request ceiling, admitted before the actual lock
            # timeout conversion: the bounded generic refusal,
            # occupancy unchanged.
            return _REFUSED_OUTCOME
        if not self._lock.acquire(timeout=remaining):
            # The item's original end bounds the actual enqueue lock
            # acquisition: a definite observed expiry during the
            # acquisition leaves occupancy unchanged.
            return _DEADLINE_OUTCOME
        try:
            # The end is applied again before publishing the item: a
            # late queue item leaves occupancy unchanged.
            if not time.monotonic() < end:
                return _DEADLINE_OUTCOME
            if len(self._items) >= self._limit:
                return _LIMIT_OUTCOME
            item = ServingPendingItem(request_id, end)
            self._items.append(item)
            return item
        finally:
            self._lock.release()

    def pop(self):
        """The oldest queued item, or None when the queue is empty."""
        with self._lock:
            return self._items.popleft() if self._items else None


def _envelope_admitted(admission) -> bool:
    # The nominal reviewed envelope is re-admitted field for field
    # before any comparison or lookup, so a changed, inconsistent or
    # malformed typed value releases no private value and no ordinary
    # exception: the exact trusted route with its owner-chosen fixed
    # operation binding, the exact request shape for that route, the
    # bounded server request identity, the exact finite float end and
    # the original recorded end -- the bound record's recorded end
    # equals the envelope end.  The standalone source-read binding is
    # not a search or answer route binding and fails the exact route
    # check, so the source-only path keeps its own operation
    # authority and its existing non-disclosing outcomes.
    if type(admission) is not pra.OnlineRouteAdmission:
        return False
    if not _request_id_accepted(admission.request_id):
        return False
    if (type(admission.route) is not rob.OnlineRoute
            or admission.route not in pra.ROUTE_OPERATIONS):
        return False
    if (admission.route is rob.OnlineRoute.SEARCH
            and type(admission.request) is not por.OnlineSearchRequest):
        return False
    if (admission.route is rob.OnlineRoute.ANSWER
            and type(admission.request) is not por.OnlineAnswerRequest):
        return False
    operation = admission.operation
    if type(operation) is not pooa.OnlineOperationAdmission:
        return False
    if operation.required_operations != pra.ROUTE_OPERATIONS[admission.route]:
        return False
    record = operation.admission
    if type(record) is not ppr.PolicyRequestAdmission:
        return False
    return (
        type(admission.end) is float
        and math.isfinite(admission.end)
        and type(record._end) is float
        and record._end == admission.end
    )


def _live_binding_held(admission, route, request, operation, record,
                       request_id, end):
    # The live admission bindings the one genuine observation
    # covered: the exact original route, the admitted request
    # reference, the bound operation with its bound record, the
    # bounded server request identity and the one original end.  The
    # original recorded end still equals the envelope end and the
    # invalid latch has not fired.  Read-only under the pool lock;
    # no policy observation.
    return (
        admission.route is route
        and admission.request is request
        and admission.operation is operation
        and operation.admission is record
        and admission.request_id == request_id
        and admission.end == end
        and record._end == end
        and record._invalid is False
    )


def admit_serving_operation(admission, pool):
    """Admit one bounded search or answer operation at one slot cut.

    The reviewed private route admission supplies the trusted server
    request ID, the exact bound policy admission with its verified
    principal and the original absolute monotonic end; the operator
    supplies the finite total and per-principal limits.  The cut
    checks the exact route, the original recorded end and the current
    validity of the bound admission record, reconfirms the retained
    live bindings under the pool lock before allocation and before
    any usable slot or full-limit result, and bounds the actual slot
    lock acquisition and the final admission cut by the original end,
    returning the one owned process-local slot, or the fixed
    content-free :class:`ServingSlotOutcome`: the full-pool limit for
    the enclosing 429 projection, the definite expiry against the one
    original end, or the one generic refused cause.
    """
    # The reviewed envelope and the operator-configured pool are
    # re-admitted before any downstream work.
    if type(pool) is not ServingOperationSlots or not _envelope_admitted(admission):
        return _REFUSED_OUTCOME
    record = admission.operation.admission
    end = admission.end
    # The exact original bindings that the genuine observation
    # covers: retained now and reconfirmed under the pool lock.
    route = admission.route
    request = admission.request
    operation = admission.operation
    request_id = admission.request_id
    # The admission cut against the one original end: a spent end
    # returns the bounded private outcome before any downstream work.
    now = time.monotonic()
    if not now < end:
        return _DEADLINE_OUTCOME
    remaining_s = end - now
    if remaining_s > _MAX_DEADLINE_MS / 1000.0:
        # A positive duration over the existing whole-request
        # ceiling, compared before any numeric conversion: the
        # established ambiguous observation refusal, never a definite
        # expiry, since the original end itself has not crossed.
        return _REFUSED_OUTCOME
    remaining_ms = int(remaining_s * 1000)
    if remaining_ms < 1:
        # A positive duration below the reader's one millisecond
        # floor: the established ambiguous observation refusal,
        # never a definite expiry, since the original end itself has
        # not crossed.
        return _REFUSED_OUTCOME
    # The current validity of the bound admission record: the one
    # genuine recheck under the fresh remaining original budget.
    try:
        rechecked = record.recheck(deadline_ms=remaining_ms) is True
    except ppr.PolicyRequestError:
        rechecked = False
    if not rechecked:
        return _REFUSED_OUTCOME
    # The strict clock check after the real recheck.
    if not time.monotonic() < end:
        return _DEADLINE_OUTCOME
    if record._invalid is not False:
        return _REFUSED_OUTCOME
    # The actual slot lock acquisition, bounded by the original end.
    remaining = end - time.monotonic()
    if remaining <= 0.0:
        return _DEADLINE_OUTCOME
    if not pool._lock.acquire(timeout=remaining):
        # The original end bounds the actual slot lock acquisition: a
        # definite observed expiry during the acquisition releases no
        # slot and holds no capacity.
        return _DEADLINE_OUTCOME
    try:
        # The live admission bindings are confirmed under the pool
        # lock before allocation: the exact original route, admitted
        # request reference, operation, policy record, request ID and
        # original end that the genuine observation covered must
        # still be what the envelope holds.
        if not _live_binding_held(admission, route, request, operation,
                                  record, request_id, end):
            return _REFUSED_OUTCOME
        if not time.monotonic() < end:
            return _DEADLINE_OUTCOME
        token = pool._enter(record.principal_id, route)
        # The final admission cut after the bounded lock wait,
        # before the owned slot or the full-limit outcome can
        # escape: the strict end applies to the full-limit outcome
        # as well as a usable slot, and the strict end, the invalid
        # latch and the live bindings are reconfirmed without adding
        # policy observation inside the pool lock, rolling the
        # prospective allocation back on any crossed end, latched or
        # broken binding.
        if not time.monotonic() < end:
            if token is not None:
                pool._rollback(token)
            return _DEADLINE_OUTCOME
        if record._invalid is not False:
            if token is not None:
                pool._rollback(token)
            return _REFUSED_OUTCOME
        if not _live_binding_held(admission, route, request, operation,
                                  record, request_id, end):
            if token is not None:
                pool._rollback(token)
            return _REFUSED_OUTCOME
        if token is None:
            # A full pool at this boundary: the fixed content-free
            # private limit outcome for the enclosing 429 projection.
            return _LIMIT_OUTCOME
        return token
    finally:
        pool._lock.release()
