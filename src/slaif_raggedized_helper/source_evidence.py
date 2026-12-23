"""Bounded original excerpt admission for the future evidence owner.

One private bounded seam over the exact retained enriched pin and its
exact retained catalog: the caller supplies the already selected
admitted hit (one retained catalog row and one native block span in
character offsets, carrying the expected immutable revision, scope
digest and retained chunk/representation identity), the trusted
owner's current-authorization observation and one caller-established
fixed monotonic end.  The exact retained catalog and the original
provenance binding are the only source inputs; the returned excerpt
bytes are the literal native block text slice, so model-rendered text
supplies no original bytes.  The observation carries the current
reader allowance plus the bounded per-document current admission for
the selected document - the exact revision and source-scope digest -
and both the reader allowance and the per-document pair admission are
proven before the explicit verified original read and again at
release; the trusted original store revalidates the exact concrete
revision and its blob, and the held pin and the same current
authorization revalidate after the read, immediately before the bytes
are released.  The retained pin preserves the established lifetime
ownership and the ordinary query entry stays untouched.  Ranked source
selection, support and neighbor expansion remain outside this initial
donor; no query authority is granted and no catalog, publication or
store mutation is made.
"""

from dataclasses import dataclass
import hashlib
import json
import math
import re
import time

from . import derived_store, provenance_records as records
from . import raw_lexical_search as lexical
from . import raw_snapshot_catalog as catalog
from . import raw_snapshot_files as files
from . import raw_snapshot_pin as pin
from . import raw_snapshot_publication as publication
from . import raw_snapshot_selection as selection
from .source_admission import OriginalStore, Revision


class SourceEvidenceError(ValueError):
    """Content-free refusal of original excerpt admission."""


@dataclass(frozen=True, slots=True)
class OriginalHit:
    """The caller's already selected admitted hit: one exact retained
    catalog row (``ordinal``), its expected immutable revision, scope
    digest and retained chunk/representation identity, and one native
    block span expressed in character offsets into the block text."""

    ordinal: int
    revision_id: str
    scope_sha256: str
    chunk_id: str
    representation_id: str
    block_id: str
    start: int
    end: int


@dataclass(frozen=True, slots=True)
class ExcerptAdmission:
    snapshot_id: str
    core_sha256: str
    operation: str = "original_excerpt"


@dataclass(frozen=True, slots=True)
class ExcerptAuthority:
    """One trusted owner observation of the current reader allowance
    plus the bounded per-document current admission for the selected
    document: the exact revision and the source-scope digest."""

    grants: records.Grants
    restrictions: records.Restrictions | None
    document_id: str
    revision_id: str
    scope_sha256: str


@dataclass(frozen=True, slots=True)
class OriginalExcerpt:
    """The detached released evidence: the literal original excerpt
    bytes plus the exact document, revision, block, span, version,
    title and anchor required by downstream assembly, the original
    extraction identity, the actual block character length and the
    bound immutable provenance Scope already verified, each bound to
    the held snapshot, retained catalog and observed authority."""

    excerpt_bytes: bytes
    document_id: str
    revision_id: str
    block_id: str
    start: int
    end: int
    version: str
    title: str
    anchor: str
    extraction_id: str
    block_chars: int
    scope: records.Scope
    snapshot_id: str
    catalog_id: str
    chunk_id: str
    representation_id: str
    scope_sha256: str
    block_text_sha256: str
    source_sha256: str
    excerpt_sha256: str
    authority_sha256: str
    authorization_status: str = "SUPPLIED_SCOPE_CHECKS_ONLY"
    qualification: str = "NOT_QUALIFIED"


def _check(value):
    if not value:
        raise ValueError


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _json(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def _scope_digest(scope):
    return _digest(_json(scope.model_dump(mode="json")))


def _observation(value):
    """Bound one trusted observation before any copy or hashing."""
    grants, restrictions = lexical._authority(value.grants, value.restrictions)
    _check(grants is not None)
    _check(type(value.document_id) is str and 1 <= len(value.document_id) <= 256)
    _check(type(value.revision_id) is str
           and re.fullmatch(r"sha256:[0-9a-f]{64}", value.revision_id) is not None)
    _check(type(value.scope_sha256) is str
           and re.fullmatch(r"[0-9a-f]{64}", value.scope_sha256) is not None)
    return grants, restrictions, value.document_id, value.revision_id, value.scope_sha256


def _authority_hash(grants, restrictions, document_id, revision_id, scope_sha256):
    return _digest(_json([
        grants.model_dump(mode="json") if grants is not None else None,
        restrictions.model_dump(mode="json") if restrictions is not None else None,
        document_id,
        revision_id,
        scope_sha256,
    ]))


def _per_document(scope, document_id, revision_id, scope_sha256):
    """The exact per-document admission pair: the bound immutable
    provenance Scope is the observed currently admitted one."""
    _check(
        scope.document_id == document_id
        and scope.revision_id == revision_id
        and _scope_digest(scope) == scope_sha256
    )


def verify_original_read(originals, revision, *, end):
    """One bounded explicit verified read of the exact concrete
    revision and its blob under the trusted original store, capped at
    the exact declared source size; returns the verified bytes."""
    _check(type(originals) is OriginalStore and type(revision) is Revision)
    _check(type(end) is float and math.isfinite(end))
    _check(0 < end - time.monotonic() <= 120.0)
    read_revision, blob = originals.read_verified(
        revision.revision_id, max_bytes=revision.source.size
    )
    _check(
        read_revision.revision_id == revision.revision_id
        and read_revision.source == revision.source
        and len(blob) == revision.source.size
        and _digest(blob) == revision.source.sha256
    )
    return blob


def expose_retained_original_excerpt(
    originals, derived, store_root, owner, hit, authorization_provider, *, end
):
    """Expose one original excerpt through one active held enriched pin.

    Borrows the exact active operator-owned enriched pin (the caller
    retains exclusive lifetime ownership) and its exact retained
    catalog: the stores and snapshot come only from the actual owner,
    the supplied ``hit`` must be the already selected admitted hit -
    one retained catalog row ordinal carrying the expected immutable
    revision, scope digest and retained chunk/representation identity,
    plus one native block span in character offsets - and the trusted
    owner's ``authorization_provider`` callback is the only current
    authorization observation, called at ``before_read`` before the
    protected read, again at ``before_read`` after the retained
    materialization, and once at ``before_return`` at release.  Each
    observation carries the current reader allowance and the bounded
    per-document current admission for the selected document (the
    exact revision and source-scope digest); the first observation
    governs, the later observations must agree on the exact authority,
    and both the reader allowance and the per-document pair admission
    are proven under the observation before the explicit verified
    original read and again under the fresh release observation, so a
    changed current allowance or a current different admitted revision
    or scope digest refuses.  The row's chunk rebinds through the
    retained catalog's provenance registry, the span must lie inside
    one native source fragment of the bound chunk on a native
    non-visual block of the bound revision, and the trusted original
    store performs the explicit verified read of the exact concrete
    revision and its blob.  After that read, the held pin and the same
    current authorization revalidate immediately before the bytes are
    released.  The one caller-established fixed monotonic ``end`` is
    carried through the seam with no relative reset.  The returned
    bytes are the literal native block text slice at the character
    offsets - model-rendered text supplies no original bytes - with
    the exact document, revision, block, span, version, title and
    anchor for downstream assembly, the original extraction identity,
    the actual block character length and the bound immutable
    provenance Scope already verified.  No query authority is granted
    and no catalog, publication or store mutation is made; policy
    acquisition, ranked source selection, support and neighbor
    expansion remain outside this initial donor.  Every ordinary
    failure is one fixed content-free :class:`SourceEvidenceError`; a
    non-Exception interruption object propagates by identity.
    """
    try:
        return _expose(
            originals, derived, store_root, owner, hit, authorization_provider, end
        )
    except Exception:
        raise SourceEvidenceError("original excerpt refused") from None


def _expose(originals, derived, root, owner, hit, provider, end):
    # The one caller-established fixed monotonic end, carried with no
    # relative reset; the nested bounded entries clip to it.
    _check(type(end) is float and math.isfinite(end))
    _check(0 < end - time.monotonic() <= 120.0)

    def check():
        _check(time.monotonic() < end)

    def remaining():
        check()
        value = int((end - time.monotonic()) * 1000)
        _check(1 <= value <= 120000)
        return value

    # The fixed retained boundary: the distinct enriched pin family
    # over the exact stores and configured root, the already selected
    # admitted hit and the trusted owner's current-authorization
    # observation; no value supplies a parser, catalog or owner.
    check()
    _check(type(originals) is OriginalStore and type(derived) is derived_store.Store)
    publication._path_check(root)
    _check(len(root[1:].split("/")) <= 64)
    _check(
        type(owner) is pin.PinOwner
        and owner.state == "ACTIVE"
        and owner.op.kind == selection._ENRICHED_KIND
        and owner.op.path == root
        and owner.originals is originals
        and owner.derived is derived
    )
    _check(type(hit) is OriginalHit)
    _check(type(hit.ordinal) is int and hit.ordinal >= 0)
    _check(type(hit.revision_id) is str
           and re.fullmatch(r"sha256:[0-9a-f]{64}", hit.revision_id) is not None)
    _check(type(hit.scope_sha256) is str
           and re.fullmatch(r"[0-9a-f]{64}", hit.scope_sha256) is not None)
    _check(type(hit.chunk_id) is str
           and re.fullmatch(r"sha256:[0-9a-f]{64}", hit.chunk_id) is not None)
    _check(type(hit.representation_id) is str and 1 <= len(hit.representation_id) <= 64
           and re.fullmatch(r"[0-9a-f]{64}", hit.representation_id) is not None)
    _check(type(hit.block_id) is str and 1 <= len(hit.block_id) <= 256)
    _check(type(hit.start) is int and type(hit.end) is int and 0 <= hit.start < hit.end)
    _check(callable(provider))
    check()
    captured = owner.check(deadline_ms=remaining())
    check()
    _check(type(captured) is pin.PinData)
    pointer, data = captured.pointer, captured.data
    _check(type(pointer) is selection.Pointer and type(data) is files.BoundEnrichedSnapshotData)
    _check(hashlib.sha256(data.core_bytes).hexdigest() == pointer.core_sha256)
    admission = ExcerptAdmission(pointer.snapshot_id, pointer.core_sha256)

    def authority(boundary):
        check()
        value = provider(boundary, admission)
        check()
        _check(type(value) is ExcerptAuthority)
        observation = _observation(value)
        check()
        return observation + (_authority_hash(*observation),)

    def check_pin():
        check()
        _check(owner.check(deadline_ms=remaining()) == captured)
        check()

    # The trusted owner's current-authorization observation before the
    # protected read, then the full held pin revalidation.
    first = authority("before_read")
    check_pin()
    source = catalog.load_retained_enriched_catalog(
        owner, originals, derived, root, deadline_ms=remaining()
    )
    check()
    _check(type(source) is catalog.EnrichedCatalog and source.snapshot_id == pointer.snapshot_id)
    # The retained materialization can run long: the held pin
    # revalidates, and the same current allowance revalidates after it,
    # before any excerpt bytes are derived.
    check_pin()
    recheck = authority("before_read")
    _check(recheck[5] == first[5])
    check()

    # The exact retained row: the supplied ordinal is the only row
    # selection this seam admits, and the expected immutable
    # revision, scope digest and retained chunk/representation
    # identity bind the ordinal to its admitted row.
    _check(0 <= hit.ordinal < len(source.rows))
    row = source.rows[hit.ordinal]
    declaration = json.loads(row.declaration_bytes)
    check()
    _check(
        type(declaration) is dict
        and declaration.get("ordinal") == hit.ordinal
        and type(declaration.get("chunk_id")) is str
        and declaration["chunk_id"] == hit.chunk_id
        and type(declaration.get("revision_id")) is str
        and declaration["revision_id"] == hit.revision_id
        and type(declaration.get("extraction_id")) is str
        and re.fullmatch(r"sha256:[0-9a-f]{64}", declaration["extraction_id"]) is not None
        and row.representation_id == hit.representation_id
        and _digest(row.scope_bytes) == hit.scope_sha256
    )
    # The original provenance binding over the exact retained catalog
    # revisions, dependencies and blocks.
    revisions = tuple(Revision.model_validate_json(x) for x in source.revisions)
    dependencies = tuple(records.admit_record("Dependency", x) for x in source.dependencies)
    blocks = tuple(records.admit_record("Block", x) for x in source.blocks)
    check()
    registry = records.Registry(revisions, dependencies, blocks)
    chunk = records.admit_record("Chunk", row.chunk_bytes)
    check()
    _check(
        chunk.chunk_id == declaration["chunk_id"]
        and chunk.revision_id == declaration["revision_id"]
        and chunk.extraction_id == declaration["extraction_id"]
    )
    scope = registry.bind_chunk(chunk)
    check()
    _check(
        _json(scope.model_dump(mode="json")) == row.scope_bytes
        and scope.revision_id == chunk.revision_id
    )
    # The reader allowance and the exact per-document admission under
    # the current observation, before the explicit original read.
    _check(records.reader_allows(scope, first[0], first[1]))
    _per_document(scope, first[2], first[3], first[4])
    # The exact concrete revision, its admitted source record and the
    # row's retained source bytes agree.
    declared = next((r for r in revisions if r.revision_id == chunk.revision_id), None)
    check()
    _check(
        declared is not None
        and declared.source.title is not None
        and _json(declared.source.model_dump(mode="json")) == row.source_bytes
        and scope.document_id == declared.source.logical_id
        and scope.corpus == declared.source.corpus
        and scope.version == declared.source.version
        and scope.labels == declared.source.access_labels
    )
    # The native block of the bound revision, and one native source
    # fragment of the bound chunk containing the exact span.
    block = next((b for b in blocks if b.block_id == hit.block_id), None)
    check()
    _check(
        block is not None
        and block.revision_id == chunk.revision_id
        and block.extraction_id == chunk.extraction_id
        and block.kind != "visual"
        and block.origin == "native"
    )
    fragment = next(
        (
            f
            for f in chunk.fragments
            if type(f) is records.SourceFragment
            and f.block_id == block.block_id
            and f.start <= hit.start < hit.end <= f.end
        ),
        None,
    )
    check()
    _check(
        fragment is not None
        and block.text[fragment.start : fragment.end] == fragment.copied_text
        and _digest(block.text.encode("utf-8")) == block.text_sha256
    )
    # The literal original excerpt bytes: one character-offset slice
    # of the native block text, UTF-8 encoded.
    excerpt_bytes = block.text[hit.start : hit.end].encode("utf-8")
    check()
    _check(excerpt_bytes)

    # The explicit verified original read of the exact concrete
    # revision and its blob under the trusted original store.
    check_pin()
    verify_original_read(originals, declared, end=end)
    check()
    # Release: after the explicit read, the held pin and the same
    # current authorization revalidate immediately before the bytes
    # are released; the fresh observation revalidates the reader
    # allowance and the exact per-document admission.
    check_pin()
    release = authority("before_return")
    _check(release[5] == first[5])
    check()
    _check(records.reader_allows(scope, release[0], release[1]))
    _per_document(scope, release[2], release[3], release[4])
    check()
    return OriginalExcerpt(
        excerpt_bytes,
        scope.document_id,
        declared.revision_id,
        block.block_id,
        hit.start,
        hit.end,
        scope.version,
        declared.source.title,
        block.anchor,
        chunk.extraction_id,
        len(block.text),
        scope,
        pointer.snapshot_id,
        source.catalog_id,
        chunk.chunk_id,
        row.representation_id,
        _digest(row.scope_bytes),
        block.text_sha256,
        declared.source.sha256,
        _digest(excerpt_bytes),
        first[5],
    )
