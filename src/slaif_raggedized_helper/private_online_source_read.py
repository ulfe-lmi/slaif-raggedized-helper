"""Bounded fresh-authority source span read over the registered
address (objective 014, PAR-014-SOURCE-SPAN-READ-A).

The private bounded read composes the reviewed bounded revision/span
address lookup (``private_online_source_address.read_source_address``)
with the existing 013 fresh cited-original reopen
(``private_citation_source.open_cited_original_source``) over one
exact operator-supplied active enriched PinOwner, under one already
fixed original monotonic end.  The lookup returns the exact existing
registry record, and an unknown or invalid address performs no
current policy or source-store read at all: the refusal is raised
before the opener is entered, and the adapter passes only the
registered exact selector, chunk and representation to the opener.
Both immutable retained contexts are bound to the opener's actual
retained context before original excerpt work: the record's retained
snapshot against the selector's held snapshot inside the adapter,
and the record's retained catalog against the catalog the opener
actually loads at its load boundary.  The opener keeps its genuine
separate current sources:read policy, its canonical exact document
scope rule, its exact retained row binding and its read and release
rechecks, and an incomplete retained catalog binding refuses at this
route boundary before the opener is entered; the inherited answer
request state conveys no source authority, and no catalog is fetched
ahead of its genuine source admission as a substitute for the check.

One fixed content-free :class:`SourceSpanRefused` covers unknown,
unavailable, currently denied and context-mismatched addresses, and
late success releases no usable bytes (the same absolute end is
checked again, this time in the adapter itself, immediately before
the fully assembled result is released).  The adapter clears the raw
supplied bytes from its own frames on success and on every failure,
without changing the fixed refusal or the identity propagation of a
non-Exception interruption.  The caller still owns the fresh
independent pin lifetime and configured stores: no acquire, close,
transport, metadata-only route or image route is added here, and no
replacement from a newer release and no legacy behavior changes.
All synthetic and offline: no representative measurement, deployed
service, GPU, precision or installed-service qualification is
established.
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass

from . import private_citation_source as pcs
from . import private_online_source_address as osa

# Fixed result kinds and refusal reasons: a fixed content-safe
# vocabulary, so address, selector or caller bytes cannot supply a
# query or passage as a diagnostic.
KIND_REFUSED = "REFUSED"
REASON_REFUSED = "source span refused"


@dataclass(frozen=True, slots=True)
class SourceSpanRefused:
    """One fixed content-free refusal of the bounded source span
    read, covering unknown, unavailable, currently denied and
    context-mismatched addresses; no source bytes, partial result or
    diagnostic content are released."""

    kind: str
    reason: str


def _refused():
    return SourceSpanRefused(KIND_REFUSED, REASON_REFUSED)


def read_source_span(address_owner, revision_id, span_id, originals,
                     derived, store_root, owner, reader, supplied,
                     *, end):
    """Read one exact registered source span with fresh authority.

    ``address_owner`` is the explicitly constructed runtime owner of
    the bounded server-owned address registry, ``revision_id`` and
    ``span_id`` the bounded pair of the selected original revision
    and the existing derived span ID, ``originals`` and ``derived``
    the exact verified stores, ``store_root`` the configured root,
    ``owner`` the caller's active enriched pin over them, ``reader``
    the trusted operator-owned reader, ``supplied`` the exact
    supplied-policy wire bytes, and ``end`` the one owner-
    established absolute ``time.monotonic()`` float established
    before any work.

    The lookup returns the exact existing registry record by the
    bounded pair, and an unknown or malformed pair - and a record
    whose retained snapshot context is detached from the selector's
    held snapshot or that names an incomplete retained catalog -
    perform no current policy or source-store read at all.  The
    adapter passes only the registered exact selector, chunk and
    representation identifiers, binding the record's retained catalog
    against the opener's actual retained catalog at its actual load
    boundary, and the opener keeps its genuine separate current
    ``("sources:read",)`` policy, its canonical exact document scope
    rule, its exact retained row and its read and release rechecks
    under the same one exact end.  The same absolute end is observed
    again in the adapter immediately before the fully assembled
    result is released.  Every ordinary failure - including a late
    success after the fixed end crossed - is one fixed content-free
    :class:`SourceSpanRefused` with no source bytes released on any
    failure; the raw supplied wire bytes are cleared from this
    entry's own retained frames on success and on every failure, and
    a non-Exception interruption object propagates by identity.
    """
    try:
        try:
            return _read_source_span(
                address_owner, revision_id, span_id, originals, derived,
                store_root, owner, reader, supplied, end
            )
        except Exception:
            # One fixed content-free refusal of the whole read: no
            # caught cause or context is retained, and no source
            # bytes, partial result or diagnostic content are
            # released; a non-Exception BaseException already
            # propagated by identity through the outer span.
            return _refused()
    finally:
        # The raw supplied wire bytes are cleared from this entry's
        # own retained frame on success and on every failure, without
        # changing the fixed content-free refusal or the identity
        # propagation of a non-Exception BaseException.
        supplied = None


def _read_source_span(address_owner, revision_id, span_id, originals,
                      derived, store_root, owner, reader, supplied, end):
    try:
        # The exact complete registration by the bounded pair: an
        # unknown or malformed pair is one stable content-free miss,
        # and the refusal below raises before the opener is entered,
        # so no current policy or source-store read happens for it.
        binding = osa.read_source_address(address_owner, revision_id, span_id)
        if type(binding) is not osa.SourceAddressBinding:
            raise ValueError
        # The registry record's immutable retained context: the
        # recorded retained snapshot must be the selector's held
        # snapshot (enforced at registration, re-bound here against
        # the exact record), and the record's retained catalog must
        # be the exact canonical catalog identity it names - an
        # incomplete retained catalog binding refuses at this route
        # boundary and can never select the legacy opener option
        # that omits the catalog expectation.
        if (
            binding.snapshot_id != binding.selector.snapshot_id
            or type(binding.catalog_id) is not str
            or re.fullmatch(r"sha256:[0-9a-f]{64}", binding.catalog_id) is None
        ):
            raise ValueError
        # The record's retained catalog is bound to the opener's
        # actual retained catalog at its actual load boundary, and
        # the same absolute end is observed again immediately before
        # the fully assembled result is released: a late success
        # after the fixed end crossed releases no usable bytes.
        span = pcs.open_cited_original_source(
            originals, derived, store_root, owner, reader, supplied,
            binding.selector, end=end,
            chunk_id=binding.chunk_id,
            representation_id=binding.representation_id,
            catalog_id=binding.catalog_id,
        )
        if not time.monotonic() < end:
            raise ValueError
        return span
    finally:
        # The raw supplied wire bytes are also cleared from this
        # frame's own retained state on success and on every failure,
        # including the preserved non-Exception interruption path,
        # where this frame can survive in the traceback.
        supplied = None
