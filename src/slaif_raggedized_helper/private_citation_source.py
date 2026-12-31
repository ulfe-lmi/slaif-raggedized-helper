"""Bounded exact cited original reopen over the held retained original
evidence (objective 013).

Composes the reviewed 013-a components for one server-owned citation
association: the exact validated citation registry selector, the fresh
private source-read authorization boundary and the retained original
excerpt owner.  The caller holds the active enriched pin over the
exact retained stores and configured root, supplies the trusted
operator-owned reader, the exact supplied-policy wire bytes and the
validated selector, under one owner-established absolute monotonic
end.

The selector's validated Scope is canonically re-serialized and
re-admitted through the existing provenance validation with its
retained checksum before any phase runs; authority is one fresh
``("sources:read",)`` request for the exact document/revision under
the same one exact end, requiring the current per-document admission
of the exact revision/policy-scope-digest pair.  The selector then
binds to the actual held snapshot (the pin's captured pointer), and
the server-owned approved retained row identifiers of the approved
original excerpt associated with the validated selector (the exact
chunk and representation identity), together with the selector's
revision and retained scope checksum, select the one exact retained
row of the held snapshot's retained catalog: no first-row choice on
revision and scope alone - the architecture deliberately admits
overlapping source chunks, so an already allocated citation may be
contained in more than one retained row of the same original, and
the approved identifiers are what select the exact row the internal
verified association uses, with the published span identity staying
independent of retrieval overlap while the approved seam enforces
the exact row identity and native span evidence; a selector of a
different held snapshot, of a wrong approved row identity, or of a
row the held snapshot does not carry, refuses even when the
reconstructed bytes would match.  The
approved original excerpt owner reopens the exact immutable revision
from the verified original store through the actual held enriched
snapshot and row boundary: the validated native fragment of the
bound chunk, the explicit verified original read and the held pin
revalidation, with the authorization mapped to the existing excerpt
authority at the seam's fixed boundary sequence.  The fresh selection
recheck under the same one exact end and the reader allowance are
required at release, and the same absolute end is checked again
immediately before the fully assembled result is released.  A spent
or sub-millisecond remainder of the fixed end refuses before any
protected held pin or catalog operation starts: the per-call budget
only tightens the one absolute end and never floors it.

A matching substring of an original blob is never provenance here:
the released bytes are the literal native block text slice at the
retained row's validated native fragment offsets.  The permitted
newer revision sharing the same verified blob is served by its own
retained record, and the exact older selector refuses at the held
pin revalidation boundary when its revision record is unavailable;
the existing ordinary retrieval operation and the original source
store's trust boundary are preserved unchanged; HTTP transport and
public source error mapping stay outside this proof.

The same shared original opener also serves the borrowed held-pin
entry of ``private_online_source_read.read_source_span_held``: it
takes the one supplied source-read authorization - this entry's own
just established fresh request, or the admission's own actual fresh
source-only authorization under its own one original absolute end -
and, on the held route (the caller passes the exact established
admission), the shared opener itself rechecks that same
authorization under the same one exact end immediately before the
held directory revalidation, before the retained catalog
materialization and before the original excerpt work, revalidating
the exact held snapshot, the retained catalog, the retained row and
the original excerpt under the same one exact end through the
unchanged fixed boundary sequence; the fresh direct entry passes no
held admission and keeps its legacy fixed profile.

The raw supplied wire bytes are used only for the bounded initial
match and are cleared from this entry's own retained frame on
success and on every failure; they are not retained in the record,
errors or diagnostics (not a zeroization claim).  Every ordinary
failure is one fixed content-free :class:`CitationSourceError`; a
non-Exception interruption object propagates by identity.
"""

from dataclasses import dataclass
import hashlib
import json
import math
import re
import time

from . import derived_store
from . import raw_snapshot_catalog as catalog
from . import raw_snapshot_pin as pin
from . import raw_snapshot_selection as selection
from . import source_evidence as source_excerpt
from .citation_registry import (
    CitationAssociation,
    CitationSpanSelector,
    MAX_PROPOSAL,
)
from .evidence_citation_pack import EvidenceCitationPack, VerifiedCitation
from .private_evidence_generation import EvidenceAnswer
from .private_policy_capture import PolicyCaptureReader
from .private_policy_request import _MAX_DEADLINE_MS
from .private_source_read import _authorize_source_read_fixed_end
from .provenance_records import (
    MAX_ADMISSION_BYTES,
    admit_record,
)
from .source_admission import OriginalStore


class CitationSourceError(ValueError):
    """Content-free refusal of the cited original reopen."""


@dataclass(frozen=True, slots=True)
class CitedOriginalSpan:
    """The released cited original span, bound to the held retained
    snapshot and the exact verified original revision."""

    span_bytes: bytes
    character_count: int
    document_id: str
    snapshot_id: str
    revision_id: str
    block_id: str
    start: int
    end: int
    block_chars: int
    anchor: str
    extraction_id: str
    text_sha256: str
    scope_sha256: str
    scope_digest: str
    source_sha256: str
    authorization_status: str
    qualification: str = "NOT_QUALIFIED"


def open_cited_original_source(originals, derived, store_root, owner, reader,
                               supplied, selector, *, end, chunk_id,
                               representation_id, catalog_id=None):
    """Reopen one exact cited original span for one server-owned
    citation association over the actual held enriched snapshot.

    ``originals`` and ``derived`` are the exact verified stores,
    ``store_root`` the configured root, ``owner`` the caller's active
    enriched pin over them, ``reader`` the trusted operator-owned
    reader, ``supplied`` the exact supplied-policy wire bytes,
    ``selector`` the exact validated citation registry selector,
    ``end`` the one owner-established absolute
    ``time.monotonic()`` float established before any work, and
    ``chunk_id``/``representation_id`` the server-owned approved
    retained row identifiers taken from the approved original excerpt
    associated with the validated selector (validated at entry in the
    retained catalog's canonical row identity form; no public client
    input field is added), and ``catalog_id`` the optional
    server-owned retained catalog identity bound by the caller to the
    same retained context: when supplied it must be the held
    snapshot's actual retained catalog in the canonical retained
    form, checked only after the genuine separate current
    sources:read admission and its retained catalog load, never ahead
    of them as a substitute for the check, and the existing callers
    omit it unchanged.  The selector's validated Scope is
    re-admitted through the existing provenance validation with its
    retained checksum, and one fresh ``("sources:read",)`` request
    under the same one exact end requires the current per-document
    admission of the exact revision/policy-scope-digest pair; the
    selector then binds to the actual held snapshot, and its revision
    and retained scope checksum together with the approved
    identifiers select the one exact retained row - no first-row
    choice on revision and scope alone, and overlapping source chunks
    are deliberately admitted, so exactly one matching row is never
    required - with the exact row identity and native span evidence
    enforced at the approved seam's boundary.  The retained original
    excerpt owner reopens
    the exact immutable revision from the verified original store
    through the validated native fragment, the explicit verified read
    and the held pin revalidation, with the fresh source-read
    authorization mapped to the existing excerpt authority, the fresh
    selection recheck and the reader allowance required at release,
    and the same absolute end checked again immediately before
    release; a spent or sub-millisecond remainder of the fixed end
    refuses before any protected held pin or catalog operation
    starts.  Every ordinary failure is one fixed content-free
    :class:`CitationSourceError`; a non-Exception interruption object
    propagates by identity.
    """
    try:
        error = None
        result = None
        try:
            result = _open_cited_original_source(
                originals, derived, store_root, owner, reader, supplied,
                selector, end, chunk_id, representation_id, catalog_id
            )
        except Exception:
            error = CitationSourceError("cited original source refused")
        # Raised after the handler exits: no caught cause or context is
        # retained; a non-Exception BaseException already propagated by
        # identity through the outer span.
        if error is not None:
            raise error
        return result
    finally:
        # The raw supplied wire bytes are cleared from this entry's own
        # retained frame on success and on every failure, without
        # changing the fixed content-free error or the identity
        # propagation of a non-Exception BaseException.
        supplied = None


def open_answer_citation_source(answer, pack, request_id, citation_id,
                                originals, derived, store_root, owner, reader,
                                supplied, *, end):
    """Reopen the one exact cited original span actually released in
    the server-owned answer, through the exact trusted approved pack.

    ``answer`` is the released ``EvidenceAnswer`` (the bounded answer
    text with its registry-owned verified citations), ``pack`` the
    exact trusted approved ``EvidenceCitationPack``, ``request_id``
    the established trusted request identity the answer was released
    under, and ``citation_id`` the one requested short ID; the
    remaining positional arguments and the one owner-established
    absolute ``time.monotonic()`` float ``end`` are the exact private
    opener's.  The entry resolves the requested short ID first,
    before any source or current-policy entry, without the stores,
    the supplied bytes or the end: the released answer's exact
    bounded citation tuple is admitted under the existing registry
    proposal bound, the pack is validated against the established
    request identity through its existing request and pack identity
    validation, and the resolved association and its original
    evidence record must belong to the server-owned answer result -
    the answer's own released verified citation must carry the
    actual typed registry association equal to the resolved one, the
    same stored selector object, and the same original evidence
    object - so a pack bound to a different request, a citation built
    from a different pack, an association detached from its evidence
    record, an ID the released answer does not carry, or a released
    citation list that is not the exact bounded tuple refuses here.
    The answer and the pack supply no read authority: the existing
    private opener then owns the source input checks, the distinct
    fresh ``("sources:read",)`` authorization, the retained row
    binding, the held pin revalidation and the same caller-supplied
    absolute end, for the validated selector and that exact approved
    excerpt's retained chunk and representation identifiers.  There
    is no source path parsing, public route or client-supplied
    selector, policy or row identity, and no new transport or
    archive reader.  Every ordinary failure is one fixed
    content-free :class:`CitationSourceError`; a non-Exception
    interruption object propagates by identity.
    """
    try:
        error = None
        result = None
        try:
            selector, chunk_id, representation_id = (
                _resolve_answer_citation_source(
                    answer, pack, request_id, citation_id
                )
            )
            result = open_cited_original_source(
                originals, derived, store_root, owner, reader, supplied,
                selector, end=end,
                chunk_id=chunk_id,
                representation_id=representation_id,
            )
        except Exception:
            error = CitationSourceError("answer citation source refused")
        # Raised after the handler exits: no caught cause or context is
        # retained; a non-Exception BaseException already propagated by
        # identity through the outer span.
        if error is not None:
            raise error
        return result
    finally:
        # The raw supplied wire bytes are cleared from this entry's own
        # retained frame on success and on every failure, without
        # changing the fixed content-free error or the identity
        # propagation of a non-Exception BaseException.
        supplied = None


def _resolve_answer_citation_source(answer, pack, request_id, citation_id):
    # The answer citation source entry resolves the one requested
    # short citation ID and nothing else: the admitted typed result
    # objects, the established trusted request identity, the existing
    # request and pack identity validation and the server-owned
    # answer membership.  It carries no stores, no supplied bytes and
    # no end: the existing opener owns the source input checks, the
    # fresh source-read authorization and the one absolute end, and
    # this frame can never retain raw supplied bytes on
    # interruption.
    if type(answer) is not EvidenceAnswer:
        raise ValueError
    if type(pack) is not EvidenceCitationPack:
        raise ValueError
    if type(request_id) is not str:
        raise ValueError
    if type(citation_id) is not str:
        raise ValueError
    # The exact bounded citation tuple of the released answer, under
    # the existing registry proposal bound, admitted before any
    # inspection of its entries.
    if type(answer.citations) is not tuple:
        raise ValueError
    if len(answer.citations) > MAX_PROPOSAL:
        raise ValueError
    # The established trusted request identity validates the exact
    # trusted approved pack's binding and resolves the one requested
    # short citation ID through the existing request and pack
    # identity validation: a pack bound to a different request, or an
    # unknown or unallocated ID, refuses before any source or
    # current-policy entry.
    verified = pack.validate_returned(
        request_id, pack.pack_id, (citation_id,)
    )[0]
    # The exact association and its original evidence record must
    # belong to the server-owned answer result: the answer's own
    # released verified citation must carry the actual typed
    # registry association equal to the resolved one - the same
    # stored selector object, which the registry preserves through
    # each fresh association - and bind the same original evidence
    # object; a citation from a different pack, or a detached
    # association, carries a different selector object, evidence
    # object or association and refuses here.
    if not any(
        type(entry) is VerifiedCitation
        and type(entry.association) is CitationAssociation
        and entry.association == verified.association
        and entry.association.selector is verified.association.selector
        and entry.evidence is verified.evidence
        for entry in answer.citations
    ):
        raise ValueError
    # The validated selector and that exact approved excerpt's
    # retained chunk and representation identifiers, for the existing
    # opener's own source input checks and fresh authorization.
    return (
        verified.association.selector,
        verified.evidence.chunk_id,
        verified.evidence.representation_id,
    )


def _open_cited_original_source(originals, derived, store_root, owner, reader,
                                supplied, selector, end, chunk_id,
                                representation_id, catalog_id):
    # The one owner-established absolute end, carried with no relative
    # reset and within the existing whole-request ceiling.
    if type(end) is not float or not math.isfinite(end):
        raise ValueError
    if not 0.0 < end - time.monotonic() <= _MAX_DEADLINE_MS / 1000.0:
        raise ValueError
    if type(originals) is not OriginalStore:
        raise ValueError
    if type(derived) is not derived_store.Store:
        raise ValueError
    if type(store_root) is not str:
        raise ValueError
    if (
        type(owner) is not pin.PinOwner
        or owner.state != "ACTIVE"
        or owner.op.kind != selection._ENRICHED_KIND
        or owner.op.path != store_root
        or owner.originals is not originals
        or owner.derived is not derived
    ):
        raise ValueError
    if type(reader) is not PolicyCaptureReader:
        raise ValueError
    if type(supplied) is not bytes or not 1 <= len(supplied) <= MAX_ADMISSION_BYTES:
        raise ValueError
    if type(selector) is not CitationSpanSelector:
        raise ValueError
    # The server-owned approved retained row identifiers of the
    # approved original excerpt associated with the validated
    # selector, validated at entry in the retained catalog's
    # canonical row identity form: the sha256 chunk identity and the
    # bare hex representation identity.
    if (
        type(chunk_id) is not str
        or re.fullmatch(r"sha256:[0-9a-f]{64}", chunk_id) is None
        or type(representation_id) is not str
        or re.fullmatch(r"[0-9a-f]{64}", representation_id) is None
    ):
        raise ValueError
    # The exact original scope bytes of the selector's validated Scope
    # and their retained checksum, re-admitted through the existing
    # provenance validation (the strict byte parsing, duplicate-key
    # and constant refusal and bounds are the only decode).
    scope_bytes = _scope_bytes(selector.scope)
    scope_sha256 = hashlib.sha256(scope_bytes).hexdigest()
    scope = admit_record("Scope", scope_bytes)
    if (
        scope.document_id != selector.scope.document_id
        or scope.revision_id != selector.scope.revision_id
        or scope.corpus != selector.scope.corpus
        or scope.version != selector.scope.version
        or scope.labels != selector.scope.labels
        or scope.processing_approved is not selector.scope.processing_approved
        or scope.redistribution_rights != selector.scope.redistribution_rights
    ):
        raise ValueError
    # One fresh source-read request for the exact
    # ("sources:read",) operation set under the same one exact end:
    # the current per-document admission of the exact
    # revision/policy-scope-digest pair, established with the existing
    # distinct policy scope fingerprint over the validated Scope.
    authorization = _authorize_source_read_fixed_end(
        reader,
        supplied,
        end=end,
        document=selector.document_id,
        revision=selector.revision_id,
        scope_bytes=scope_bytes,
    )
    if (
        authorization.document_id != selector.document_id
        or authorization.revision_id != selector.revision_id
        or authorization.scope_bytes != scope_bytes
    ):
        raise ValueError
    # The shared original opener: this entry's own just established
    # fresh request is the one supplied source-read authorization,
    # with no held admission, keeping the legacy fixed profile.
    return _open_held_cited_original_source(
        originals, derived, store_root, owner, authorization, end,
        selector, scope_bytes, scope_sha256, chunk_id, representation_id,
        catalog_id
    )


def _open_held_cited_original_source(originals, derived, store_root, owner,
                                     authorization, end, selector,
                                     scope_bytes, scope_sha256, chunk_id,
                                     representation_id, catalog_id,
                                     held_admission=None):
    # The shared original opener over the one supplied source-read
    # authorization under the same one exact end: the fresh direct
    # entry supplies the request it just established with no held
    # admission and keeps the legacy fixed profile, and the
    # borrowed held entry supplies the admission's own actual fresh
    # source-only authorization with the exact established
    # admission, whose one supplied source-read authorization the
    # shared opener itself rechecks under the same end immediately
    # before the held directory revalidation, before the retained
    # catalog materialization and before the original excerpt work;
    # the usable release reobservation is the fixed boundary
    # sequence's own selection recheck at release.
    # The actual held snapshot: the selector's held snapshot identity
    # must be the pin's captured snapshot, and the retained catalog
    # must be the retained catalog of that same held snapshot.
    if held_admission is not None:
        # The held route's first bounded observation: the shared
        # opener's own fixed recheck of the one supplied source-
        # read authorization under the same one exact end,
        # immediately before the held directory revalidation.
        if not authorization.recheck(deadline_ms=_remaining_ms(end)):
            raise ValueError
    captured = owner.check(deadline_ms=_remaining_ms(end))
    if captured.pointer.snapshot_id != selector.snapshot_id:
        raise ValueError
    if held_admission is not None:
        # The same fixed recheck immediately before the retained
        # catalog materialization.
        if not authorization.recheck(deadline_ms=_remaining_ms(end)):
            raise ValueError
    source = catalog.load_retained_enriched_catalog(
        owner, originals, derived, store_root, deadline_ms=_remaining_ms(end)
    )
    if source.snapshot_id != captured.pointer.snapshot_id:
        raise ValueError
    # The caller-bound retained catalog identity: when supplied, it
    # must be the held snapshot's actual retained catalog in the
    # canonical retained form; the check runs only after the genuine
    # source admission and its retained catalog load, never ahead of
    # them as a substitute for the check.
    if catalog_id is not None and (
        type(catalog_id) is not str
        or re.fullmatch(r"sha256:[0-9a-f]{64}", catalog_id) is None
        or source.catalog_id != catalog_id
    ):
        raise ValueError
    # The server-owned row binding of the validated selector in the
    # held snapshot's retained catalog: the approved retained row
    # identifiers of the approved original excerpt select the exact
    # retained row, and the approved excerpt seam enforces its exact
    # row identity and native span evidence at its own boundary.
    ordinal, row, chunk = _bind_retained_row(
        source, selector, scope_sha256, chunk_id, representation_id
    )
    hit = source_excerpt.OriginalHit(
        ordinal,
        selector.revision_id,
        scope_sha256,
        chunk.chunk_id,
        row.representation_id,
        selector.block_id,
        selector.start,
        selector.end,
    )

    def provider(boundary, admission):
        # The one verified source-read authorization maps to the
        # existing excerpt authority at every seam boundary; the
        # selection recheck of that authorization under the same one
        # exact end is required at release (the reader allowance is
        # proven by the seam under each observed authority).
        if boundary == "before_return":
            if not authorization.recheck(deadline_ms=_remaining_ms(end)):
                raise ValueError
        return source_excerpt.ExcerptAuthority(
            authorization.grants,
            authorization.restrictions,
            authorization.document_id,
            authorization.revision_id,
            scope_sha256,
        )

    if held_admission is not None:
        # The same fixed recheck immediately before the original
        # excerpt work.
        if not authorization.recheck(deadline_ms=_remaining_ms(end)):
            raise ValueError
    excerpt = source_excerpt.expose_retained_original_excerpt(
        originals, derived, store_root, owner, hit, provider, end=end
    )
    # The released excerpt binds field-for-field to the same validated
    # selector over the actual held snapshot.
    if (
        excerpt.snapshot_id != selector.snapshot_id
        or excerpt.document_id != selector.document_id
        or excerpt.revision_id != selector.revision_id
        or excerpt.block_id != selector.block_id
        or excerpt.start != selector.start
        or excerpt.end != selector.end
        or excerpt.block_chars != selector.block_length
        or excerpt.anchor != selector.anchor
        or excerpt.extraction_id != selector.extraction_id
        or excerpt.scope_sha256 != scope_sha256
        or hashlib.sha256(excerpt.excerpt_bytes).hexdigest() != selector.text_sha256
    ):
        raise ValueError
    # The same absolute end, immediately before the fully assembled
    # result is released.
    if not time.monotonic() < end:
        raise ValueError
    return CitedOriginalSpan(
        excerpt.excerpt_bytes,
        selector.end - selector.start,
        excerpt.document_id,
        excerpt.snapshot_id,
        excerpt.revision_id,
        excerpt.block_id,
        excerpt.start,
        excerpt.end,
        excerpt.block_chars,
        excerpt.anchor,
        excerpt.extraction_id,
        selector.text_sha256,
        scope_sha256,
        authorization.scope_digest,
        excerpt.source_sha256,
        authorization.authorization_status,
    )


def _remaining_ms(end):
    # The per-call budget only tightens the one absolute end; it can
    # never reset it, and a spent or sub-millisecond remainder refuses
    # before the protected operation starts (the same bound the
    # approved seam enforces at its own boundary), so a held pin or
    # catalog revalidation can never start after the fixed end.
    remaining_ms = (end - time.monotonic()) * 1000.0
    if remaining_ms < 1:
        raise ValueError
    return min(int(remaining_ms), _MAX_DEADLINE_MS)


def _scope_bytes(scope):
    return json.dumps(
        scope.model_dump(mode="json"),
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def _bind_retained_row(source, selector, scope_sha256, chunk_id, representation_id):
    # The server-owned row binding of the validated selector in the
    # held snapshot's retained catalog: the approved retained row
    # identifiers (the approved original excerpt's exact chunk and
    # representation identity) together with the selector's revision
    # and retained scope bytes checksum select the one exact retained
    # row - no first-row choice on revision and scope alone.  The
    # architecture deliberately admits overlapping source chunks, so
    # an already allocated citation may be contained in more than one
    # retained row of the same original: the approved identifiers are
    # what select the exact row the internal verified association
    # uses, and the published span identity stays independent of
    # retrieval overlap.  The approved excerpt seam enforces the exact
    # row identity (ordinal, chunk/representation, revision, scope)
    # and the native span evidence of the bound chunk at its own
    # boundary.
    for ordinal, row in enumerate(source.rows):
        try:
            declaration = json.loads(row.declaration_bytes)
        except Exception:
            continue
        if (
            type(declaration) is not dict
            or declaration.get("ordinal") != ordinal
            or declaration.get("revision_id") != selector.revision_id
            or hashlib.sha256(row.scope_bytes).hexdigest() != scope_sha256
            or row.representation_id != representation_id
        ):
            continue
        try:
            chunk = admit_record("Chunk", row.chunk_bytes)
        except Exception:
            continue
        if (
            chunk.chunk_id != chunk_id
            or chunk.chunk_id != declaration.get("chunk_id")
        ):
            continue
        return ordinal, row, chunk
    raise ValueError
