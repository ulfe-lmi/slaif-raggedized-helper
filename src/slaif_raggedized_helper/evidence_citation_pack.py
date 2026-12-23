"""Bounded adapter from original evidence excerpts to the request-local
citation registry.

One pure composition seam over the two reviewed 013 boundaries: the
original excerpt owner's ordered approved evidence excerpts (the
``source_evidence.OriginalExcerpt`` records released by the bounded
retained original excerpt seam) and the exact request-local citation
registry (``citation_registry``: deterministic ordered short-ID
allocation over server-owned span selectors, the exact request and
pack validation of proposed returned IDs, and the server-derived
source reference).

The adapter reuses the verified excerpt fields and the existing
registry limits: each ordered excerpt record binds one exact server
span selector - the held snapshot, the verified document and
canonical revision, the bound immutable original source scope, the
extraction owner identity, the original anchor, the actual block
character length, the native span offsets and the excerpt digest of
the exact copied span text - and the original content stays in the
ordered immutable evidence records.  The caller supplies a single
retained snapshot and catalog identity; every excerpt record must
carry that exact snapshot and catalog custody, the exact original
UTF-8 bytes and the selected order are preserved through allocation,
and a proposed returned citation passes through the registry's exact
request and pack validation, its private association identifying the
corresponding original evidence record.

The adapter owns no transport, socket, worker, source read, pin,
policy observation or publication: original support expansion,
grounded-answer evaluation, model dispatch, current-policy
acquisition and public source opening stay outside this initial
adapter, and the later composed owner retains the same deadline and
rechecks source authorization before model input and release.
Refusals are fixed, typed and content-free; selector-level and
returned-ID refusals stay the registry's own fixed typed refusals.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field

from . import citation_registry as cr
from . import source_evidence as se
from .schema import fingerprint

# Fixed composition refusal reasons: a fixed content-safe vocabulary,
# so excerpt, registry or caller bytes cannot supply a query or
# passage as a diagnostic.
PACK_REASONS = ("excerpts", "record", "snapshot", "catalog", "scope", "span", "digest", "request")
_CANONICAL_ID_RE = re.compile(r"sha256:[0-9a-f]{64}")


class EvidenceCitationPackError(ValueError):
    """Content-free refusal of the bounded evidence citation pack."""


class PackCompositionRefused(EvidenceCitationPackError):
    """A supplied value is not an exact bounded evidence excerpt pack
    input."""

    def __init__(self, reason):
        if reason not in PACK_REASONS:
            raise EvidenceCitationPackError("evidence citation pack refused")
        super().__init__("evidence citation pack refused")
        self.reason = reason


@dataclass(frozen=True, slots=True)
class VerifiedCitation:
    """One verified returned citation: the exact registry citation
    association with its corresponding original evidence record."""

    association: cr.CitationAssociation
    evidence: se.OriginalExcerpt


@dataclass(frozen=True, slots=True)
class EvidenceCitationPack:
    """The bounded adapter result: the ordered original evidence
    records (the exact original UTF-8 content kept in its ordered
    immutable records) with the exact request-local citation registry
    over them, bound to the single retained snapshot and catalog
    custody.  ``pack_id`` is the adapter pack identity: the exact
    retained catalog and snapshot bound together with the ordered
    registry selector identity, so an otherwise equal selector
    sequence from a different catalog has a distinct binding."""

    excerpts: tuple
    snapshot_id: str
    catalog_id: str
    _registry: cr.CitationRegistry
    pack_id: str = field(init=False)

    def __post_init__(self):
        body = {
            "version": 1,
            "kind": "evidence-citation-pack",
            "snapshot_id": self.snapshot_id,
            "catalog_id": self.catalog_id,
            "registry_pack_id": self._registry.pack_id,
        }
        object.__setattr__(self, "pack_id", fingerprint(body))

    def allocate(self):
        """The ordered allocation in exact pack order: short ID, exact
        selector and server-derived source reference; returned IDs
        validate only through the catalog-bound validate_returned
        entry."""
        return self._registry.allocate()

    def validate_returned(self, request_id, pack_id, citation_ids):
        """One normal returned-citation validation: the exact trusted
        request and the exact adapter pack identity, through the
        reviewed citation registry validation, returning each verified
        citation association with its corresponding original evidence
        record in proposal order."""
        if type(request_id) is not str or request_id != self._registry.request_id:
            raise cr.CitationRequestMismatch
        if type(pack_id) is not str or pack_id != self.pack_id:
            raise cr.CitationPackMismatch
        associations = self._registry.validate_returned(
            request_id, self._registry.pack_id, citation_ids
        )
        return tuple(
            VerifiedCitation(
                association, self.excerpts[self._registry.short_ids.index(association.short_id)]
            )
            for association in associations
        )


def _canonical(value):
    return type(value) is str and _CANONICAL_ID_RE.fullmatch(value) is not None


def build_evidence_citation_pack(excerpts, snapshot_id, catalog_id, request_id):
    """Bind the ordered original evidence excerpts to one exact
    request-local citation registry.

    ``excerpts`` is the caller's ordered tuple of approved
    ``source_evidence.OriginalExcerpt`` records (at least one, at most
    the registry's selector limit); ``snapshot_id`` and ``catalog_id``
    are the single retained snapshot and catalog identities every
    record must carry; ``request_id`` is the trusted request identity
    within the registry's request bound.  Returns the exact
    :class:`EvidenceCitationPack` over the same ordered records and
    the registry whose deterministic short-ID allocation preserves
    the selected order.  A fixed typed
    :class:`PackCompositionRefused` (excerpts, record, snapshot,
    catalog, scope, span, digest, request) refuses missing or
    too-many excerpts, a non-excerpt record, mixed snapshot or
    catalog custody, a noncanonical caller identity, a retained
    raw scope checksum detached from the bound Scope, an excerpt
    byte carrier beyond the admitted character span, excerpt
    bytes that are not strict UTF-8 at the exact native character
    span length, and a digest detached from the exact original
    UTF-8 bytes; the existing typed selector fields are admitted
    by the reviewed registry before the scope checksum and the
    span arithmetic, and selector-level and returned-ID refusals
    stay the registry's own fixed typed refusals.
    """
    if type(excerpts) is not tuple or not 1 <= len(excerpts) <= cr.MAX_SELECTORS:
        raise PackCompositionRefused("excerpts")
    if type(request_id) is not str or not 1 <= len(request_id) <= cr.MAX_REQUEST_ID:
        raise PackCompositionRefused("request")
    try:
        request_id.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        raise PackCompositionRefused("request") from None
    if not _canonical(snapshot_id):
        raise PackCompositionRefused("snapshot")
    if not _canonical(catalog_id):
        raise PackCompositionRefused("catalog")
    for record in excerpts:
        if type(record) is not se.OriginalExcerpt:
            raise PackCompositionRefused("record")
    selectors = []
    for record in excerpts:
        # Scalar custody shapes before any comparison.
        if type(record.snapshot_id) is not str:
            raise PackCompositionRefused("snapshot")
        if record.snapshot_id != snapshot_id:
            raise PackCompositionRefused("snapshot")
        if type(record.catalog_id) is not str:
            raise PackCompositionRefused("catalog")
        if record.catalog_id != catalog_id:
            raise PackCompositionRefused("catalog")
        if type(record.scope_sha256) is not str:
            raise PackCompositionRefused("scope")
        # The existing typed selector fields are admitted by the
        # reviewed registry before the scope checksum and the span
        # arithmetic; a nominal record with absent or wrong scope or a
        # malformed offset stays the registry's fixed typed refusal.
        selector = cr.select_span(
            record.document_id,
            record.snapshot_id,
            record.revision_id,
            record.block_id,
            record.extraction_id,
            record.anchor,
            record.start,
            record.end,
            record.block_chars,
            record.excerpt_sha256,
            record.scope,
        )
        # The retained raw scope checksum equals the same validated
        # Scope the selector will carry (the existing retained-scope
        # convention: the canonical JSON digest of the bound Scope).
        if record.scope_sha256 != se._scope_digest(record.scope):
            raise PackCompositionRefused("scope")
        # The exact original UTF-8 bytes, bounded by the admitted
        # character span (at most four UTF-8 bytes per character)
        # before decoding or hashing, at the exact native character
        # span length, with their bounded digest.
        if (
            type(record.excerpt_bytes) is not bytes
            or not 1 <= len(record.excerpt_bytes) <= 4 * (record.end - record.start)
        ):
            raise PackCompositionRefused("span")
        try:
            text = record.excerpt_bytes.decode("utf-8", errors="strict")
        except UnicodeDecodeError:
            raise PackCompositionRefused("span") from None
        if len(text) != record.end - record.start:
            raise PackCompositionRefused("span")
        if record.excerpt_sha256 != hashlib.sha256(record.excerpt_bytes).hexdigest():
            raise PackCompositionRefused("digest")
        selectors.append(selector)
    return EvidenceCitationPack(
        excerpts,
        snapshot_id,
        catalog_id,
        _registry=cr.CitationRegistry(request_id, cr.CitationPack(tuple(selectors))),
    )
