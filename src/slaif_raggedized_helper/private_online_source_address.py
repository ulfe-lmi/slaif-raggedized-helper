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
returns one stable content-free miss.  All synthetic and offline;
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
from .private_policy_request import _MAX_DEADLINE_MS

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
        # the bounded publication.
        if not _monotonic() < end:
            return _refused(REASON_END)
        # The staged bounded publication: the new inserts stay
        # unobservable to readers, which take the same lock, and
        # the final original-end observation stays under the same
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
