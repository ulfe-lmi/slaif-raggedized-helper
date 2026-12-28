"""Bounded server-owned source span address registry over the released
normal answer's verified citations (objective 014).

One private bounded handoff between the released normal answer's
verified citations and the later fresh-authority source route: it
reuses the reviewed exact successful answer to citation pack join
(``private_citation_source._resolve_answer_citation_source``) and
validated selector for each released citation and stores one exact
server-owned registration per address.  The stored address key comes
only from the selected original revision and the existing derived
span ID (``citation_registry.span_id`` of the validated selector),
and the stored value is only the exact validated original selector,
the associated approved chunk and representation identifiers and the
required immutable retained context (the approved pack's retained
snapshot and catalog identities).  Before storage the registration
requires the same exact canonical retained row and pack context
identities the existing private source opener consumes: the sha256
chunk identity and the bare hex representation identity of the
approved excerpt row, the canonical retained snapshot and catalog
context of the approved pack, and the selector's held snapshot equal
to that context, so a malformed row field or a detached pack context
gives the fixed join refusal with no address and no slot effect.
The return value merely locates
that binding for the later fresh-authority source owner: no source
bytes, policy reader, live store, captured policy, caller-supplied
selector, pin attachment or HTTP work enters this slice, and the
existing private source reopening stays unchanged.

The registry belongs to an explicitly constructed runtime owner
whose caller-supplied capacity is finite and positive, without
process global state, disks or retention policy in this slice:
repeating an exact registration is idempotent and consumes no
further slots, a conflict at an existing address - including an
address proposed by an overlapping already approved row, which
cannot overwrite the established exact binding - and insufficient
capacity for a batch result in bounded refusals without partial
registration or replacement, concurrent observed transactions
produce consistent results, and an unknown or malformed pair
returns one stable content-free miss.  The fixed-end read of the
same registration reuses the same address type, the same known read
lock, the identical stored object and the same stable miss: the one
original absolute end bounds the actual registry lock wait itself,
the same strict cutoff is rechecked on lock acquisition and after
the complete immutable registration is retrieved, and an invalid
end, a spent end or lock timeout returns the fixed request-end
refusal, the invalid end refusing before any registry wait, while
the lock is released on every path.  The guarded serving entry
commits the exact complete address batch for an already validated
answer and approved pack over the same bounded registry
transaction: it checks the exact live binding of the original
exact server request identity, the admitted answer route request
and the route's own nominal admitted answer request, its exact
bounded policy operation admission and the nominal bound policy
record to the same original absolute end held by the enclosing
serving owner, and immediately before publication under
the held lock it observes the original live admission and remaining
end, performs one genuine terminal current-policy recheck through
the nominal bound policy record, and confirms the same live
references and the original end before the staged publication with
the same bounded rollback; the genuine policy selection reader has
no registry access, so the finite lock order is maintained.  All
synthetic and offline;
no representative measurement, deployed service, GPU, precision or
installed-service qualification is established.
"""
from __future__ import annotations

import math
import re
import threading
import time
from dataclasses import dataclass

from . import citation_registry as cr
from . import private_citation_source as pcs
from .private_online_operation_admission import OnlineOperationAdmission
from .private_online_request import OnlineAnswerRequest
from .private_online_request_body import OnlineRoute
from .private_online_route_admission import (
    ROUTE_OPERATIONS,
    OnlineRouteAdmission,
)
from .private_policy_request import _MAX_DEADLINE_MS, PolicyRequestAdmission

# The trusted monotonic clock: one module-level reference so the
# focused witnesses can control the implementation's monotonic
# observation in owned fixture scope, without a replacement clock in
# the calling contract.
_monotonic = time.monotonic

# Fixed result kinds and refusal reasons: a fixed content-safe
# vocabulary, so selector, pack or caller bytes cannot supply a query
# or passage as a diagnostic.
KIND_REGISTERED = "REGISTERED"
KIND_REFUSED = "REFUSED"
KIND_MISS = "MISS"

REASON_JOIN = "citation join refused"
REASON_CAPACITY = "capacity refused"
REASON_CONFLICT = "address conflict refused"
REASON_WRITE = "registry write refused"
REASON_END = "request end refused"

# The bounded pair shapes: the canonical retained revision identity
# and the existing derived span ID.
_CANONICAL_ID_RE = re.compile(r"sha256:[0-9a-f]{64}")
_DIGEST_RE = re.compile(r"[0-9a-f]{64}")


@dataclass(frozen=True, slots=True)
class SourceAddressBinding:
    """The exact complete registration at one stored address - the
    pair of the selected original revision and the existing derived
    span ID: the exact validated original selector, the associated
    approved chunk and representation identifiers and the required
    immutable retained context.  It merely locates that binding for
    the later fresh-authority source owner; it carries no source
    bytes, policy reader, live store, captured policy, pin or HTTP
    work."""

    revision_id: str
    span_id: str
    selector: cr.CitationSpanSelector
    chunk_id: str
    representation_id: str
    snapshot_id: str
    catalog_id: str


@dataclass(frozen=True, slots=True)
class SourceAddressRegistration:
    """A successful registration: one exact complete binding per
    proposed released citation, in proposal order; an idempotent
    exact retry returns the same bindings and consumes no further
    slots."""

    kind: str
    bindings: tuple


@dataclass(frozen=True, slots=True)
class SourceAddressRefused:
    """The fixed typed refusal for a mismatched answer, pack, request
    or selector join, a conflict at an existing address or
    insufficient capacity for a batch, carrying only the fixed
    content-free reason; no partial registration or replacement is
    released."""

    kind: str
    reason: str


@dataclass(frozen=True, slots=True)
class SourceAddressMiss:
    """One stable content-free miss for an unknown or malformed
    bounded pair."""

    kind: str


def _refused(reason):
    return SourceAddressRefused(KIND_REFUSED, reason)


def _miss():
    return SourceAddressMiss(KIND_MISS)


class SourceAddressOwner:
    """The explicitly constructed runtime owner of the bounded
    server-owned address registry: the caller-supplied capacity is
    finite and positive, and the registry carries no process global
    state, no disk and no retention policy in this slice; every
    observed transaction, concurrent or not, runs under the owner's
    own lock and produces consistent results."""

    __slots__ = ("_capacity", "_entries", "_lock")

    def __init__(self, capacity):
        if type(capacity) is not int or type(capacity) is bool or capacity < 1:
            raise ValueError
        self._capacity = capacity
        self._entries = {}
        self._lock = threading.Lock()

    @property
    def capacity(self):
        return self._capacity

    @property
    def remaining(self):
        with self._lock:
            return self._capacity - len(self._entries)


def _build(owner, answer, pack, request_id, citation_ids):
    """The complete usable result built before any storage: the
    reviewed exact successful answer to citation pack join and
    validated selector, the exact canonical retained row and pack
    context identities the existing private source opener consumes,
    and the exact stored address key and value.  No lock is taken and
    no address is published here; it returns one fixed content-free
    refusal on any mismatched join or same-address conflict, or the
    ordered per-proposal entries and the deduplicated stored map."""
    if type(owner) is not SourceAddressOwner:
        return _refused(REASON_JOIN)
    if (
        type(citation_ids) is not tuple
        or not 1 <= len(citation_ids) <= cr.MAX_PROPOSAL
    ):
        return _refused(REASON_JOIN)
    # The reviewed exact successful answer to citation pack join and
    # validated selector, one resolved association per proposed ID;
    # a mismatched answer, pack or request, a different stored
    # selector object or evidence object, an ID the released answer
    # does not carry, or a released citation list that is not the
    # exact bounded tuple refuses before any registration.
    resolved = []
    for citation_id in citation_ids:
        try:
            resolved.append(
                pcs._resolve_answer_citation_source(
                    answer, pack, request_id, citation_id
                )
            )
        except ValueError:
            return _refused(REASON_JOIN)
    # The exact canonical retained row and pack context identities
    # the existing private source opener consumes before any source
    # entry: the sha256 chunk identity and the bare hex
    # representation identity of the approved excerpt row, the
    # canonical retained snapshot and catalog context of the approved
    # pack, and the selector's held snapshot equal to that context; a
    # malformed row field or a detached pack context refuses before
    # any storage, with no address and no slot effect.
    if (
        type(pack.snapshot_id) is not str
        or _CANONICAL_ID_RE.fullmatch(pack.snapshot_id) is None
        or type(pack.catalog_id) is not str
        or _CANONICAL_ID_RE.fullmatch(pack.catalog_id) is None
    ):
        return _refused(REASON_JOIN)
    for selector, chunk_id, representation_id in resolved:
        if (
            type(chunk_id) is not str
            or _CANONICAL_ID_RE.fullmatch(chunk_id) is None
            or type(representation_id) is not str
            or _DIGEST_RE.fullmatch(representation_id) is None
            or selector.snapshot_id != pack.snapshot_id
        ):
            return _refused(REASON_JOIN)
    # The exact stored address key and value: the selected original
    # revision and the existing derived span ID only, with the exact
    # validated original selector, the associated approved chunk and
    # representation identifiers and the required immutable retained
    # context of the approved pack.
    entries = []
    for selector, chunk_id, representation_id in resolved:
        span = cr.span_id(selector)
        entries.append((
            (selector.revision_id, span),
            SourceAddressBinding(
                selector.revision_id,
                span,
                selector,
                chunk_id,
                representation_id,
                pack.snapshot_id,
                pack.catalog_id,
            ),
        ))
    unique = {}
    for key, binding in entries:
        # Two proposed citations over the same address with
        # different approved row identifiers are a conflict, with no
        # partial registration.
        if key in unique and unique[key] != binding:
            return _refused(REASON_CONFLICT)
        unique.setdefault(key, binding)
    return entries, unique


def _commit(owner, entries, unique):
    """The atomic bounded commit under the owner lock: the exact
    same-binding idempotent retry, the no-overwrite conflict at an
    existing address and the finite capacity bound, with no partial
    registration or replacement."""
    with owner._lock:
        new = []
        for key, binding in unique.items():
            existing = owner._entries.get(key)
            if existing is not None:
                if existing != binding:
                    # A conflict at an existing address: an
                    # overlapping already approved row proposing the
                    # same address cannot overwrite the established
                    # exact binding.
                    return _refused(REASON_CONFLICT)
                continue
            new.append((key, binding))
        if len(new) > owner._capacity - len(owner._entries):
            return _refused(REASON_CAPACITY)
        for key, binding in new:
            owner._entries[key] = binding
    return SourceAddressRegistration(
        KIND_REGISTERED, tuple(binding for _, binding in entries))


def _roll_back_new(owner, new):
    """The single bounded rollback path under the held owner lock:
    every precomputed new key that is present is removed before the
    lock is released, including the key whose assignment completed
    just before an unsuccessful staging, so the entire new batch
    stays absent and prior or unrelated bindings stay identical."""
    for key, _ in reversed(new):
        if key in owner._entries:
            del owner._entries[key]


def _commit_at_end(owner, entries, unique, end):
    """The fixed-end atomic bounded commit under the owner lock: the
    one original absolute end bounds the lock wait itself, and the
    same strict cutoff is rechecked in the locked state before the
    batch work, after the complete result is assembled, and again
    as the final observation after every prospective change while
    the lock still prevents readers from observing it, so a
    completion past the end publishes no entry and consumes no
    slots.  The complete immutable registration is assembled
    before any publish, and it is committed only after the
    successful final observation; the complete bounded staged
    insert loop and that final observation stay under one rollback
    boundary, so an unsuccessful staging, a late final cutoff, an
    ordinary write fault and a non-Exception interruption all roll
    back the preclassified new keys while the registry lock is
    held, leaving the entire new batch absent and prior or
    unrelated bindings identical: an ordinary write fault yields
    the one fixed generic registry refusal without the underlying
    exception, a genuine expiry is attributed to the request-end
    refusal, and a non-Exception interruption propagates by
    identity after the cleanup."""

    # The ungated fixed-end caller shares the bounded transaction
    # without the private nominal binding: no terminal policy
    # observation and no guarded live-binding recheck.
    return _commit_transaction(owner, entries, unique, end, None)



def _bound_live_references(
    route, operation, policy, request, request_id, end
):
    """The exact live binding of the carried original references:
    the admitted answer route request of the trusted ANSWER route
    and its own nominal admitted answer request - the captured
    exact original object, whose identity the live route must still
    hold - the exact bounded policy operation admission bound to
    that route admission with the trusted route's exact required
    operations, the nominal bound policy record bound to that exact
    operation, the route's own original exact server request
    identity admitted by its exact primitive shape before the
    comparison with the captured identity, and the same original
    absolute end held by the enclosing serving owner - which the
    policy record's own stored end must equal.  A detached,
    swapped, drifted or mismatched reference - including a
    malformed or substituted route request, or a record whose
    stored end is no longer the original end -
    refuses the whole guarded registration at the join, with no
    registry wait and no reader call, and without latching the
    record."""
    return (
        type(route) is OnlineRouteAdmission
        and route.route is OnlineRoute.ANSWER
        and type(route.request) is OnlineAnswerRequest
        and route.request is request
        and type(operation) is OnlineOperationAdmission
        and operation is route.operation
        and type(policy) is PolicyRequestAdmission
        and policy is operation.admission
        and operation.required_operations
        == ROUTE_OPERATIONS[OnlineRoute.ANSWER]
        and type(request_id) is str
        and 1 <= len(request_id) <= cr.MAX_REQUEST_ID
        and type(route.request_id) is str
        and 1 <= len(route.request_id) <= cr.MAX_REQUEST_ID
        and request_id == route.request_id
        and type(route.end) is float
        and route.end == end
        and type(policy._end) is float
        and policy._end == end
    )



@dataclass(frozen=True, slots=True)
class _NominalBinding:
    """The private nominal binding that selects the guarded branch's
    one genuine terminal current-policy observation inside the shared
    bounded transaction: the exact carried original references - the
    admitted answer route request, the route's own nominal admitted
    answer request (the exact original object captured at entry),
    its exact bounded policy operation admission, the nominal bound
    policy record and the original exact server request identity -
    bound to the same original absolute end, with the observation
    selected internally and no caller-defined callback."""

    route: OnlineRouteAdmission
    operation: OnlineOperationAdmission
    policy: PolicyRequestAdmission
    request: OnlineAnswerRequest
    request_id: str


def _commit_transaction(owner, entries, unique, end, nominal):
    """The shared bounded commit under the owner lock for the
    fixed-end callers: the one original absolute end bounds the lock
    wait itself, and the same strict cutoff is rechecked in the
    locked state before the batch work, after the complete result is
    assembled, and again as the final observation after every
    prospective change while the lock still prevents readers from
    observing it, so a completion past the end publishes no entry
    and consumes no slots.  The complete immutable registration is
    assembled before any publish, and it is committed only after the
    successful final observation; the complete bounded staged insert
    loop and that final observation stay under one rollback boundary,
    so an unsuccessful staging, a late final cutoff, an ordinary
    write fault and a non-Exception interruption all roll back the
    preclassified new keys while the registry lock is held, leaving
    the entire new batch absent and prior or unrelated bindings
    identical: an ordinary write fault yields the one fixed generic
    registry refusal without the underlying exception, a genuine
    expiry is attributed to the request-end refusal, and a
    non-Exception interruption propagates by identity after the
    cleanup.

    When the private nominal binding is present, the guarded branch
    selects its one genuine terminal observation through it, inside
    this same transaction and under the same held lock: the exact
    live binding of the carried original references - including the
    nominal bound policy record's own stored end - is reconfirmed in
    the locked state immediately before the observation, with no
    reader call, so a drift there leaves zero new entries and makes
    no terminal observation; the observation then runs through the
    nominal bound policy record; and the same live binding is
    confirmed again after the observation, before publication, so a
    drift after the genuine observation leaves zero new entries and
    preserves all prior addresses.  The genuine policy selection
    reader has no registry access, so the registry lock is the first
    lock of the finite lock order when the recheck reads the
    selection, and the registry lock is never taken from it.  A
    changed terminal selection preserves the genuine policy
    record's existing latch on the observed policy change and
    refuses at the join with nothing published, while a structural
    binding refusal - a detached, swapped or drifted reference, a
    stored-end drift, or a substituted route request - refuses at
    the join without attributing any latch to the record."""
    remaining = end - _monotonic()
    if remaining <= 0.0:
        return _refused(REASON_END)
    if not owner._lock.acquire(timeout=remaining):
        # The registry lock was held beyond the remaining original
        # end: stop waiting at the end, with no entry and no slot.
        return _refused(REASON_END)
    try:
        # The same original cutoff, in the locked state, before the
        # batch work.
        if not _monotonic() < end:
            return _refused(REASON_END)
        new = []
        for key, binding in unique.items():
            existing = owner._entries.get(key)
            if existing is not None:
                if existing != binding:
                    # A conflict at an existing address: an
                    # overlapping already approved row proposing the
                    # same address cannot overwrite the established
                    # exact binding.
                    return _refused(REASON_CONFLICT)
                continue
            new.append((key, binding))
        if len(new) > owner._capacity - len(owner._entries):
            return _refused(REASON_CAPACITY)
        # The complete immutable registration, assembled before any
        # publish.
        result = SourceAddressRegistration(
            KIND_REGISTERED, tuple(binding for _, binding in entries))
        # The same original cutoff after the result assembly, before
        # the bounded publication and, for the guarded branch, before
        # the terminal policy observation.
        if not _monotonic() < end:
            return _refused(REASON_END)
        if nominal is not None:
            # The guarded branch's private nominal binding: the exact
            # live binding of the carried original references is
            # reconfirmed in the locked state immediately before the
            # genuine observation, with no reader call.
            if not _bound_live_references(
                nominal.route, nominal.operation, nominal.policy,
                nominal.request, nominal.request_id, end
            ):
                return _refused(REASON_JOIN)
            # Observe the original live admission and the remaining
            # end: the remaining original end must still cover the
            # recheck's 1 ms floor, with strict time < end.
            remaining_ms = (end - _monotonic()) * 1000.0
            if remaining_ms < 1.0:
                # The remaining original end cannot cover the
                # recheck's 1 ms floor: a genuine expiry, attributed
                # to the request-end refusal, with no reader call.
                return _refused(REASON_END)
            # One genuine terminal current-policy recheck through the
            # nominal bound policy record, bounded by the remaining
            # original end; the guarded branch selects the existing
            # nominal policy recheck internally, with no
            # caller-defined callback.
            if not nominal.policy.recheck(
                deadline_ms=min(int(remaining_ms), _MAX_DEADLINE_MS)
            ):
                # The terminal current-policy observation no longer
                # holds the exact captured selected publication: the
                # live binding to the original references is broken,
                # with nothing published and no slot.
                return _refused(REASON_JOIN)
            # Confirm the same live binding after the genuine
            # terminal observation, before publication: a drift
            # observed now refuses at the join, with nothing
            # published.
            if not _bound_live_references(
                nominal.route, nominal.operation, nominal.policy,
                nominal.request, nominal.request_id, end
            ):
                return _refused(REASON_JOIN)
            if not _monotonic() < end:
                # A late cutoff at the commit boundary after the
                # terminal observation: nothing is published, with no
                # entry and no slot.
                return _refused(REASON_END)
        # The staged bounded publication: the new inserts stay
        # unobservable to readers, which take the same lock, and the
        # final original-end observation stays under the same
        # rollback boundary.
        try:
            for key, binding in new:
                owner._entries[key] = binding
            # The last original-end check, after every prospective
            # change, while the lock still prevents readers from
            # observing the new entries.
            if not _monotonic() < end:
                # A late cutoff at the final boundary: the entire
                # new batch is rolled back by the single path,
                # with no entry and no slot.
                _roll_back_new(owner, new)
                return _refused(REASON_END)
        except BaseException as interruption:
            # An unsuccessful staging or a late final cutoff: the
            # single rollback path removes every precomputed new
            # key that is present, including the key whose
            # assignment completed just before the fault or the
            # interruption.
            _roll_back_new(owner, new)
            if isinstance(interruption, Exception):
                # An ordinary write fault within the original
                # time: the one fixed generic registry refusal,
                # with the entire new batch absent and no exposure
                # of the underlying exception, not reported as an
                # expiry.
                return _refused(REASON_WRITE)
            # A non-Exception interruption: the cleanup is
            # complete, and the interruption propagates by
            # identity.
            raise
        return result
    finally:
        owner._lock.release()



def register_answer_citations(owner, answer, pack, request_id, citation_ids):
    """Register the released normal answer's verified citations as
    exact server-owned source addresses.

    ``owner`` is the explicitly constructed runtime owner,
    ``answer`` the released ``EvidenceAnswer``, ``pack`` the exact
    trusted approved ``EvidenceCitationPack``, ``request_id`` the
    established trusted request identity the answer was released
    under, and ``citation_ids`` the exact ordered proposed citation
    tuple.  Each released citation resolves through the reviewed
    exact successful answer to citation pack join and validated
    selector; the stored address key comes only from the selected
    original revision and the existing derived span ID.  Repeating an
    exact registration is idempotent and consumes no further slots;
    a conflict at an existing address - including an address proposed
    by an overlapping already approved row - and insufficient
    capacity for a batch refuse without partial registration or
    replacement, and concurrent observed transactions produce
    consistent results.
    """
    built = _build(owner, answer, pack, request_id, citation_ids)
    if isinstance(built, SourceAddressRefused):
        return built
    entries, unique = built
    return _commit(owner, entries, unique)


def _released_citation_ids(answer):
    """The exact ordered short citation ID tuple of the released
    answer, or None when the answer does not carry the exact bounded
    verified citation tuple (the shared join then owns the
    refusal)."""
    citations = getattr(answer, "citations", None)
    if type(citations) is not tuple:
        return None
    try:
        return tuple(entry.association.short_id for entry in citations)
    except AttributeError:
        return None


def register_answer_citations_at_end(
    owner, answer, pack, request_id, citation_ids, end
):
    """Register the released normal answer's verified citations as
    exact server-owned source addresses, bounded by the original
    already established absolute monotonic request end.

    ``end`` is the original already established absolute monotonic
    request end received from its serving owner, under the trusted
    monotonic clock: one finite float within the established
    whole-request bound, with strict ``time < end``.  Every other
    argument has the same meaning as ``register_answer_citations``.
    The complete usable result is assembled before any address is
    published, reusing the current atomic bounded registration and
    its idempotency rules; the same original cutoff applies before
    work, again when the registry lock is acquired (the fixed-end
    path stops waiting for the lock at the remaining original end and
    rechecks in the locked state), again after the result assembly,
    and finally after every prospective change while the lock still
    prevents readers from observing it, so a completion past the end
    publishes no entry and consumes no slots, and a late cutoff or an
    ordinary write fault during the staged publication rolls back
    only the bounded keys this transaction published: an ordinary
    write fault yields the one fixed generic registry refusal
    without the underlying exception, a genuine expiry is
    attributed to the request-end refusal, and a non-Exception
    interruption propagates by identity after the same cleanup.
    This serving
    entry registers the released
    answer's exact complete citation set: a strict incomplete
    proposed tuple releases no new address, while the legacy caller
    retains its supported subsets.  Prior identical committed
    entries and unrelated concurrent registrations are kept, and the
    existing finite bound and content-free refusal contract are
    retained.  Membership, opening a source address and policy
    re-observation remain the responsibility of the reviewed source
    and serving owners.
    """
    # The one original absolute end under the trusted monotonic
    # clock: a finite float within the established whole-request
    # bound, so a spent or over-long end refuses before any work,
    # with strict time < end.
    if type(end) is not float or not math.isfinite(end):
        return _refused(REASON_END)
    if not 0.0 < end - _monotonic() <= _MAX_DEADLINE_MS / 1000.0:
        return _refused(REASON_END)
    built = _build(owner, answer, pack, request_id, citation_ids)
    if isinstance(built, SourceAddressRefused):
        return built
    entries, unique = built
    # The new serving entry registers the released answer's exact
    # complete citation set: a strict incomplete proposed tuple
    # (omitting a released citation) releases no new address, while
    # the legacy caller retains its supported subsets.
    released = _released_citation_ids(answer)
    if released is not None and set(citation_ids) != set(released):
        return _refused(REASON_JOIN)
    return _commit_at_end(owner, entries, unique, end)


def read_source_address(owner, revision_id, span_id):
    """Read the exact complete registration by the bounded pair of
    the selected original revision and the existing derived span ID.

    The return value merely locates that binding for the later
    fresh-authority source owner; an unknown or malformed pair
    returns one stable content-free miss.
    """
    if (
        type(owner) is not SourceAddressOwner
        or type(revision_id) is not str
        or type(span_id) is not str
        or _CANONICAL_ID_RE.fullmatch(revision_id) is None
        or _DIGEST_RE.fullmatch(span_id) is None
    ):
        return _miss()
    with owner._lock:
        binding = owner._entries.get((revision_id, span_id))
    if binding is None:
        return _miss()
    return binding


def read_source_address_at_end(owner, revision_id, span_id, end):
    """Read the exact complete registration by the bounded pair,
    bounded by the original already established absolute monotonic
    request end.

    ``end`` is the original already established absolute monotonic
    request end received from its serving owner, under the trusted
    monotonic clock: one finite float within the established
    whole-request bound, with strict ``time < end``, as in
    ``register_answer_citations_at_end``.  The same address type,
    the same known read lock, the identical stored object and the
    same stable content-free miss for an unknown or malformed pair
    are preserved; the difference is that the wait for the registry
    lock itself is bounded by the remaining original end, the same
    strict cutoff is rechecked in the locked state on lock
    acquisition and again after the complete immutable registration
    is retrieved, and an invalid end, a spent end or a lock timeout
    returns the fixed request-end refusal, the invalid end refusing
    before any registry wait, while the lock is released on every
    path.
    """
    # The one original absolute end under the trusted monotonic
    # clock: a finite float within the established whole-request
    # bound, so a spent or over-long end refuses before any work,
    # with strict time < end.
    if type(end) is not float or not math.isfinite(end):
        return _refused(REASON_END)
    if not 0.0 < end - _monotonic() <= _MAX_DEADLINE_MS / 1000.0:
        return _refused(REASON_END)
    # The same bounded pair shape as the legacy read: one stable
    # content-free miss, with no lock and no end work for it.
    if (
        type(owner) is not SourceAddressOwner
        or type(revision_id) is not str
        or type(span_id) is not str
        or _CANONICAL_ID_RE.fullmatch(revision_id) is None
        or _DIGEST_RE.fullmatch(span_id) is None
    ):
        return _miss()
    remaining = end - _monotonic()
    if remaining <= 0.0:
        return _refused(REASON_END)
    if not owner._lock.acquire(timeout=remaining):
        # The registry lock was held beyond the remaining original
        # end: stop waiting at the end, with no registration read.
        return _refused(REASON_END)
    try:
        # The same original cutoff, in the locked state, on lock
        # acquisition.
        if not _monotonic() < end:
            return _refused(REASON_END)
        binding = owner._entries.get((revision_id, span_id))
        # The same original cutoff after the complete immutable
        # registration is retrieved.
        if not _monotonic() < end:
            return _refused(REASON_END)
    finally:
        owner._lock.release()
    if binding is None:
        return _miss()
    return binding


def register_answer_citations_guarded_at_end(
    owner, answer, pack, request_id, route, operation, policy,
    citation_ids, end
):
    """Register the released normal answer's verified citations as
    exact server-owned source addresses, guarded by the original
    live answer route admission under the original already
    established absolute monotonic request end.

    ``route`` is the admitted answer route request (the exact
    ``OnlineRouteAdmission`` of the trusted ANSWER route),
    ``operation`` its exact bounded policy operation admission,
    ``policy`` the nominal bound policy record (the exact legacy
    ``PolicyRequestAdmission``), ``request_id`` the original exact
    server request identity, and ``end`` the same original absolute
    end already held by the enclosing serving owner.  The exact
    live binding to those original references is checked before any
    work: the ANSWER route, the route's own nominal admitted answer
    request - admitted at entry and captured as the exact original
    object - the operation bound to that exact route admission with
    the trusted route's exact required operations, the policy
    record bound to that exact operation with its own stored
    original end, the route's own request identity and end, and the
    trusted request identity's bounded shape, so a detached,
    swapped, drifted or mismatched reference - including a malformed
    or substituted route request, or a record whose stored end is
    no longer the original end - refuses at the join before any
    registry wait, with no reader call and without latching the
    record.  Every other argument has the same
    meaning as ``register_answer_citations_at_end``: the released
    answer, the exact trusted approved pack, the exact complete
    released citation proposal and its order, the valid repeated
    associations and the existing address conflict and capacity
    rules are preserved unchanged.

    Under the existing registry lock the prospective new entries
    stay hidden from readers, which take the same lock, so a
    bounded competing reader sees the full committed batch or the
    established miss.  The entry shares the bounded transaction of
    the ungated fixed-end caller, and the guarded branch selects its
    one genuine terminal current-policy recheck through the private
    nominal binding - selected internally, with no caller-defined
    callback: the exact live binding - including the route's own
    nominal admitted answer request and the record's own stored end
    - is reconfirmed in the locked state immediately before the
    observation, the observation runs through the nominal bound
    policy record, and the same live binding is confirmed again
    after the observation, before publication; a drift at entry or
    before the observation leaves zero new entries and makes no
    terminal observation, and a drift after the genuine observation
    leaves zero new entries and preserves all prior addresses.  The
    genuine policy selection reader has no registry access, so the
    finite lock order is maintained.  A refusal,
    an ordinary fault, an expired end, or
    a non-Exception interruption leaves preceding registrations
    intact and all prospective new entries absent: a broken live
    binding (a changed terminal selection, or an identity drift
    observed after the genuine terminal observation) refuses at the
    join, a genuine expiry is attributed to the request-end
    refusal, an ordinary write fault yields the one fixed generic
    registry refusal without the underlying exception, and a
    non-Exception interruption propagates by identity after
    cleanup.  This boundary commits the exact complete address
    batch for an already validated answer and approved pack; the
    enclosing route still stages and checks the full outgoing bytes
    and matches them to this exact proposal before admission to the
    transaction.  No route listening, external delivery, generated
    answer alteration or model selection.  The existing ungated
    fixed-end caller and the ordinary registration stay available
    under their established contracts.
    """
    # The one original absolute end under the trusted monotonic
    # clock: a finite float within the established whole-request
    # bound, so a spent or over-long end refuses before any work,
    # with strict time < end.
    if type(end) is not float or not math.isfinite(end):
        return _refused(REASON_END)
    if not 0.0 < end - _monotonic() <= _MAX_DEADLINE_MS / 1000.0:
        return _refused(REASON_END)
    # The nominal admitted answer request: the route's own admitted
    # request member, admitted at entry and captured as the exact
    # original object for the private nominal binding; a detached
    # or wrong-typed route admits nothing and captures None.
    request = route.request if type(route) is OnlineRouteAdmission else None
    # The exact live binding of the carried original references,
    # checked before any registry wait, with no reader call.
    if not _bound_live_references(
        route, operation, policy, request, request_id, end
    ):
        return _refused(REASON_JOIN)
    built = _build(owner, answer, pack, request_id, citation_ids)
    if isinstance(built, SourceAddressRefused):
        return built
    entries, unique = built
    # The guarded serving entry registers the released answer's
    # exact complete citation set: a strict incomplete proposed
    # tuple (omitting a released citation) releases no new address,
    # while the legacy caller retains its supported subsets.
    released = _released_citation_ids(answer)
    if released is not None and set(citation_ids) != set(released):
        return _refused(REASON_JOIN)
    # The private nominal binding selects the guarded branch's one
    # genuine terminal observation inside the shared bounded
    # transaction.
    binding = _NominalBinding(
        route, operation, policy, request, request_id
    )
    return _commit_transaction(owner, entries, unique, end, binding)
