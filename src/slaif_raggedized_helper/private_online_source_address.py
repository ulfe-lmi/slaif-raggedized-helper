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

import re
import threading
from dataclasses import dataclass

from . import citation_registry as cr
from . import private_citation_source as pcs

# Fixed result kinds and refusal reasons: a fixed content-safe
# vocabulary, so selector, pack or caller bytes cannot supply a query
# or passage as a diagnostic.
KIND_REGISTERED = "REGISTERED"
KIND_REFUSED = "REFUSED"
KIND_MISS = "MISS"

REASON_JOIN = "citation join refused"
REASON_CAPACITY = "capacity refused"
REASON_CONFLICT = "address conflict refused"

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
