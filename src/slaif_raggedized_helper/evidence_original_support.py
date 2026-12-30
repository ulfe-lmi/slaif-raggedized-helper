"""Bounded original support expansion over the exact retained enriched pin.

One private bounded seam over the exact retained enriched pin and its
exact retained catalog, extending the reviewed original excerpt
boundary (``source_evidence``): the caller supplies the already
selected admitted target hit (one retained catalog row ordinal
carrying the expected immutable revision, scope digest and retained
chunk/representation identity, plus one native block span in
character offsets), one bounded support plan - the accepted support
reference (the derived context annotation record), the explicit
neighbor chunks and links, and a bounded explicit expansion reason -
the target's verified COMPLETE contextualization owner declaration,
the caller's trusted annotation configuration (template, pinned
policy identity, current policy observation and optional typed
runtime), and optionally one warning unit over the same admitted
original.  The trusted owner's current-authorization observation and
one caller-established fixed monotonic end are carried through with
no relative reset.

The exact retained catalog, the fixed existing-COMPLETE contextualization
owner route and the retained original bundle records are the only
authority inputs.  The target's support authority is bound to the
existing verified COMPLETE contextualization owner and the exact
accepted member of that retained row: the fixed existing-COMPLETE
verification path re-opens the durable journal without initializing
or modifying it, re-validates the durable accepted evidence inside
its live ownership, and the bounded verified owner observation (the
verified job ID and the bare SHA-256 of the exact admitted plan bytes
and of the verified accepted member) must equal the retained
membership reference for the selected row ordinal; the exact
accepted output bytes are the canonical re-encoding of the live
accepted record, decoded with the shared accepted-artifact decoder
and bound to the supplied support reference - a caller-supplied
derived record or an arbitrary verified original in the store alone
provides no accepted retained artifact binding, and an otherwise
structurally valid but detached support record or relation yields no
evidence.  The neighbor chunks must be the exact verified chunks of
the selected target's retained original bundle and exact retained
contributor rows of the held catalog, and the supplied links must be
the actual retained original-bundle neighbor records, one of them
anchored at the selected target; the exact retained contributor rows
and the accepted support relation admit a referent even when it is
not an immediate neighbor.

    The unit starts with the literal selected interval of the hit block
    only; the authorized additions are the verified native source
    fragments of the bound neighbor chunks - none of them the selected
    target itself - whose blocks the accepted support reference
    admits, and - when a warning is supplied and released - the
    warning's own verified span, recorded as the deliberate coherent
    addition with its matching qualifier.  Every
retained span is a verbatim character slice of a native block whose
fragment agreement (the validated native provenance) is re-proven
against the held catalog blocks - a successful store read alone, or a
substring search over the reopened original, is not the proof of the
block.  Repeated and partially overlapping ranges are merged per
block so repeated original text appears exactly once without losing
the original byte and offset correspondence; the generated
annotation text supplies no source evidence.  The trusted owner's
callback is the only current authorization observation: at
``before_read`` before the protected read, again at ``before_read``
after the retained materialization, and once at ``before_return`` at
release, each carrying the current reader allowance plus the bounded
per-document current admission for the selected document; the same
authority hash must hold at every observation and every actual
contributor - the target scope, each bound neighbor scope and the
accepted support scope - passes fresh reader allowance and exact
per-document original admission under the first observation and
again under the fresh release observation.  The explicit verified
original read of the exact concrete revision and its blob under the
trusted original store happens between the second before_read
observation and the release, the held pin revalidating around it;
after the bounded materialization, the final held-pin revalidation
and the fresh release admission checks sit immediately before the
finished original spans are returned under the original end.  The
released unit keeps the held snapshot and retained catalog
identities, the exact revision and the complete ordered original span
identities with the bounded explicit expansion reason, and carries
approved OriginalExcerpt citation records for the finished coherent
unit: the exact ordered text as one or more disjoint citation-safe
pieces per merged interval by the deterministic advancing cursor
partition, every piece bound to the actual authorized retained row
of a bound chunk whose verified native source fragment for that row
covers the cursor, with the exact chunk and representation identity, revision
and admitted scope, original block length, extraction, anchor,
character range and span digest, each original byte represented
exactly once and the required warning and its qualifier in the same
coherent unit, derived within the same held pin, verified original,
fixed end and current release allowance with no second source read
and no authority from a detached result.  No query authority is
granted and no catalog, publication or store mutation is made.
Every ordinary failure is one fixed content-free
:class:`EvidenceOriginalSupportError`; a non-Exception interruption
object propagates by identity.
"""

from dataclasses import dataclass
import hashlib
import json
import math
import re
import time

from . import context_artifacts as ca
from . import context_validation as cv
from . import context_worker as cw
from . import derived_store
from . import enriched_snapshot_partitions as esp
from . import ingestion_store
from . import provenance_records as records
from . import raw_snapshot_catalog as catalog
from . import raw_snapshot_files as files
from . import raw_snapshot_membership as membership
from . import raw_snapshot_pin as pin
from . import raw_snapshot_publication as publication
from . import raw_snapshot_selection as selection
from .context_generation import ParentRequestBuilder
from .source_admission import OriginalStore, Revision
from .source_evidence import (
    ExcerptAdmission,
    ExcerptAuthority,
    OriginalExcerpt,
    OriginalHit,
    _authority_hash,
    _check,
    _digest,
    _json,
    _observation,
    _per_document,
    verify_original_read,
)


class EvidenceOriginalSupportError(ValueError):
    """Content-free refusal of original support expansion."""


class _RequiredSupportIncomplete(ValueError):
    """A verified native support block lacks complete retained coverage."""


@dataclass(frozen=True, slots=True)
class OriginalSpan:
    """One retained original span: the exact native block identity,
    the character offsets into the block text, the verbatim original
    bytes at those offsets and the bound block-text and span digests."""

    block_id: str
    anchor: str
    start: int
    end: int
    excerpt_bytes: bytes
    block_text_sha256: str
    span_sha256: str


@dataclass(frozen=True, slots=True)
class SupportPlan:
    """The bounded support plan for the already selected target: the
    accepted support reference (the derived context annotation record
    of the target row's accepted member), the explicit neighbor chunks
    and links, and the bounded explicit expansion reason.  The
    reference binds only through the verified COMPLETE contextualization
    owner and the retained membership reference; the neighbor chunks
    and links bind only through the retained original bundle records
    and the held catalog rows."""

    support: records.Derived
    neighbors: tuple[records.Chunk, ...]
    links: tuple[records.Neighbors, ...]
    expansion_reason: str


@dataclass(frozen=True, slots=True)
class WarningUnit:
    """One complete coherent warning unit over the same admitted
    original: character offsets of the full unit span and its exact
    qualifier span within one native block of the target revision.
    The unit is released complete or the seam refuses; there is no
    partial warning and no synthetic capacity arithmetic here."""

    block_id: str
    start: int
    end: int
    qualifier_start: int
    qualifier_end: int


@dataclass(frozen=True, slots=True, repr=False)
class PinnedSupportDeclaration:
    """Trusted nominations for one manually pinned enriched representation."""

    ordinal: int
    revision_id: str
    chunk_id: str
    representation_id: str
    scope_sha256: str
    annotation_owner: esp.OwnerDeclaration
    contributor_ordinals: tuple[int, ...] = ()
    warning: WarningUnit | None = None


@dataclass(frozen=True, slots=True)
class OriginalSupportUnit:
    """The detached released support unit: the merged deduplicated
    retained original bytes plus the complete ordered original span
    identities, the bounded explicit expansion reason, the bound
    neighbor identities and the warning outcome - the deliberate
    warning span, its reason and the matching qualifier bytes - plus
    the approved OriginalExcerpt citation records: the exact ordered
    text as one or more disjoint citation-safe pieces per merged
    interval, each covered by an actual authorized retained row and a
    verified native source fragment for that row - each bound to the
    held snapshot, the retained catalog, the exact revision and the
    observed authority."""

    original_bytes: bytes
    revision_id: str
    document_id: str
    version: str
    title: str
    extraction_id: str
    scope: records.Scope
    spans: tuple[OriginalSpan, ...]
    expansion_reason: str
    neighbor_chunk_ids: tuple[str, ...]
    warning_bytes: bytes | None
    qualifier_bytes: bytes | None
    warning_status: str
    warning_reason: str | None
    snapshot_id: str
    catalog_id: str
    chunk_id: str
    representation_id: str
    scope_sha256: str
    source_sha256: str
    original_bytes_sha256: str
    authority_sha256: str
    excerpts: tuple[OriginalExcerpt, ...]
    authorization_status: str = "SUPPLIED_SCOPE_CHECKS_ONLY"
    qualification: str = "NOT_QUALIFIED"


WARNING_REASON = (
    "complete coherent warning unit on the same retained ownership boundary"
)


def _partition_citation_pieces(
    merged,
    bound_chunks,
    row_by_chunk,
    scope_by_chunk,
    block_by_id,
    declared,
    snapshot_id,
    catalog_id,
    authority_sha256,
    check,
):
    """The deterministic advancing cursor partition of the finished
    unit's merged intervals into disjoint citation-safe pieces.

    At each cursor the actual admitted covering row of a bound chunk
    whose verified native source fragment for that row covers the
    cursor selects the piece through its fragment end or the merged
    end; only the uncovered part is emitted and the cursor advances
    until the merged end, so the pieces preserve the exact ordered
    text with each original byte represented exactly once, a legal
    merged interval with overlapping or contained covering fragments
    emits no duplicate and no contained fragment re-emits bytes the
    cursor already covered, and a gap stays a fixed refusal.  The
    already verified contributors, the exact retained rows and the
    observed authority are the only inputs; the partition starts no
    source read and grants no authority, under the original deadline
    check surrounding the bounded partition.
    """
    excerpts = []
    check()
    for block_id in sorted(
        merged, key=lambda key: (block_by_id[key].order, key)
    ):
        block = block_by_id[block_id]
        for range_start, range_end in merged[block_id]:
            cursor = range_start
            while cursor < range_end:
                covering = None
                covering_fragment = None
                for bound in bound_chunks:
                    for fragment in bound.fragments:
                        if (
                            type(fragment) is records.SourceFragment
                            and fragment.block_id == block_id
                            and fragment.start <= cursor
                            < fragment.end
                        ):
                            covering = bound
                            covering_fragment = fragment
                            break
                    if covering is not None:
                        break
                _check(
                    covering is not None
                    and covering_fragment is not None
                    and covering.chunk_id in row_by_chunk
                    and covering.chunk_id in scope_by_chunk
                )
                piece_end = min(range_end, covering_fragment.end)
                covering_row = row_by_chunk[covering.chunk_id]
                covering_scope = scope_by_chunk[covering.chunk_id]
                piece_bytes = block.text[cursor:piece_end].encode("utf-8")
                _check(piece_bytes and piece_end > cursor)
                excerpts.append(
                    OriginalExcerpt(
                        piece_bytes,
                        covering_scope.document_id,
                        declared.revision_id,
                        block.block_id,
                        cursor,
                        piece_end,
                        covering_scope.version,
                        declared.source.title,
                        block.anchor,
                        covering.extraction_id,
                        len(block.text),
                        covering_scope,
                        snapshot_id,
                        catalog_id,
                        covering.chunk_id,
                        covering_row.representation_id,
                        _digest(covering_row.scope_bytes),
                        block.text_sha256,
                        declared.source.sha256,
                        _digest(piece_bytes),
                        authority_sha256,
                    )
                )
                cursor = piece_end
        check()
    return tuple(excerpts)


def expand_retained_original_support(
    originals,
    derived,
    store_root,
    owner,
    hit,
    plan,
    authorization_provider,
    *,
    end,
    annotation_owner,
    template_id,
    policy,
    policy_observation,
    warning=None,
    runtime=None,
):
    """Expand one already selected admitted target with bounded
    original support over one active held enriched pin and its exact
    retained catalog.

    Borrows the exact active operator-owned enriched pin (the caller
    retains exclusive lifetime ownership) and its exact retained
    catalog: the stores and snapshot come only from the actual
    owner, the supplied ``hit`` is the already selected admitted
    target row span and the supplied ``plan`` carries the accepted
    support reference, the explicit neighbor chunks and links and the
    bounded explicit expansion reason.  The supplied
    ``annotation_owner`` is the target row's existing verified
    COMPLETE contextualization owner declaration and
    ``template_id``/``policy``/``policy_observation``/``runtime`` the
    caller's trusted annotation configuration; the fixed
    existing-COMPLETE verification path re-opens that owner without
    initializing or modifying the journal, and the bounded verified
    owner observation must equal the retained membership reference for
    the selected row ordinal, so the exact accepted member of that
    retained row - not a detached caller record - is the support
    authority.  The trusted owner's ``authorization_provider``
    callback is the only current authorization observation, called at
    ``before_read`` before the protected read, again at
    ``before_read`` after the retained materialization, and once at
    ``before_return`` at release, each carrying the current reader
    allowance plus the bounded per-document current admission for the
    selected document; the first observation governs, the later
    observations must agree on the exact authority, and every actual
    contributor - the target scope, each bound neighbor scope and the
    accepted support scope - passes fresh reader allowance and exact
    per-document original admission under the first observation and
    again under the fresh release observation, which sits together
    with the final held-pin revalidation immediately before the
    finished original spans are returned under the original end.
    The unit starts with the literal selected interval of the hit
    block; the authorized additions are the verified native source
    fragments of the bound neighbor chunks whose blocks the accepted
    support reference admits, and - when released - the warning's own
    verified span recorded as the deliberate coherent addition with
    its matching qualifier.  Every retained span re-proves the
    validated native provenance against the held catalog blocks; a
    substring search over the reopened original is not the proof.
    Repeated and partially overlapping ranges merge per block so
    repeated original text appears exactly once, keeping the original
    byte and offset correspondence.  The finished unit carries
    approved OriginalExcerpt citation records for its exact ordered
    text: one or more disjoint citation-safe pieces per merged
    interval, each piece covered by an actual authorized retained row
    and a verified native source fragment for that row, derived
    within the same held pin, verified original, fixed end and
    current release allowance with no second source read and no
    authority from a detached result.  No query authority is granted
    and no catalog, publication or store mutation is made.  Every
    ordinary failure is one fixed content-free
    :class:`EvidenceOriginalSupportError`; a non-Exception
    interruption object propagates by identity.
    """
    try:
        return _expand(
            originals,
            derived,
            store_root,
            owner,
            hit,
            plan,
            authorization_provider,
            end,
            annotation_owner,
            template_id,
            policy,
            policy_observation,
            warning,
            runtime,
        )
    except Exception:
        raise EvidenceOriginalSupportError("original support refused") from None


def _expand_request_bound_support(
    originals, derived, root, owner, hit, declaration, provider, *,
    end, template_id, policy, policy_observation, runtime,
):
    """Resolve the nominated contributor rows inside the existing support owner."""
    try:
        return _expand(
            originals, derived, root, owner, hit, None, provider, end,
            declaration.annotation_owner, template_id, policy, policy_observation,
            declaration.warning, runtime, request_declaration=declaration,
        )
    except _RequiredSupportIncomplete:
        raise
    except Exception:
        raise EvidenceOriginalSupportError("original support refused") from None


def _request_owned_builder(prototype, grants, restrictions):
    _check(type(prototype) is ParentRequestBuilder)
    builder = ParentRequestBuilder(
        prototype._registry,
        grants=grants,
        restrictions=restrictions,
        model=prototype._model,
        template_id=prototype._template_id,
        instruction=prototype._instruction,
        sampling=prototype._sampling,
        deadline_seconds=prototype._deadline_seconds,
        max_parent_bytes=prototype._max_parent_bytes,
        max_section_bytes=prototype._max_section_bytes,
    )
    builder._native_page = prototype._native_page
    return builder


def _nominated_neighbors(source, declaration, target_row, bundle_chunks, check):
    neighbors = []
    for ordinal in declaration.contributor_ordinals:
        check()
        _check(0 <= ordinal < len(source.rows) and ordinal != declaration.ordinal)
        row = source.rows[ordinal]
        wire = json.loads(row.declaration_bytes)
        _check(
            wire["ordinal"] == ordinal
            and wire["revision_id"] == declaration.revision_id
            and wire["extraction_id"] == target_row["extraction_id"]
            and wire["bundle_container_id"] == target_row["bundle_container_id"]
        )
        chunk = bundle_chunks[wire["chunk_id"]]
        _check(chunk.chunk_id != declaration.chunk_id)
        _check(records.admit_record("Chunk", row.chunk_bytes) == chunk)
        neighbors.append(chunk)
    return tuple(neighbors)


def _expand(
    originals,
    derived,
    root,
    owner,
    hit,
    plan,
    provider,
    end,
    annotation_owner,
    template_id,
    policy,
    policy_observation,
    warning,
    runtime,
    *,
    request_declaration=None,
):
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
    # admitted target, the bounded support plan, the target's verified
    # COMPLETE contextualization owner declaration and the caller's
    # trusted annotation configuration; no value supplies a parser,
    # catalog, registry or owner.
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
    if request_declaration is None:
        _check(type(plan) is SupportPlan)
        _check(type(plan.support) is records.Derived)
        _check(type(plan.support.origin) is str and plan.support.origin == "context")
        _check(type(plan.support.target_revision) is str
               and re.fullmatch(r"sha256:[0-9a-f]{64}", plan.support.target_revision)
               is not None)
        _check(1 <= len(plan.support.support_blocks) <= 4096)
        _check(
            type(plan.neighbors) is tuple
            and len(plan.neighbors) <= 128
            and all(type(c) is records.Chunk for c in plan.neighbors)
        )
        _check(
            type(plan.links) is tuple
            and len(plan.links) <= 128
            and all(type(n) is records.Neighbors for n in plan.links)
        )
        _check(type(plan.expansion_reason) is str
               and 1 <= len(plan.expansion_reason) <= 256)
    else:
        _check(type(request_declaration) is PinnedSupportDeclaration)
        _check(
            request_declaration.ordinal == hit.ordinal
            and request_declaration.revision_id == hit.revision_id
            and request_declaration.chunk_id == hit.chunk_id
            and request_declaration.representation_id == hit.representation_id
            and request_declaration.scope_sha256 == hit.scope_sha256
        )
    _check(
        type(annotation_owner) is esp.OwnerDeclaration
        and type(annotation_owner.chunk_id) is str
        and re.fullmatch(r"sha256:[0-9a-f]{64}", annotation_owner.chunk_id) is not None
        and annotation_owner.chunk_id == hit.chunk_id
    )
    _check(type(template_id) is str and 1 <= len(template_id) <= 128)
    _check(
        type(policy) is str
        and len(policy) == 71
        and policy.startswith("sha256:")
        and re.fullmatch(r"[0-9a-f]{64}", policy[7:]) is not None
    )
    _check(callable(policy_observation))
    _check(
        runtime is None
        or (
            type(runtime) is str
            and len(runtime) == 71
            and runtime.startswith("sha256:")
            and re.fullmatch(r"[0-9a-f]{64}", runtime[7:]) is not None
        )
    )
    _check(
        warning is None
        or (
            type(warning) is WarningUnit
            and type(warning.block_id) is str and 1 <= len(warning.block_id) <= 256
            and type(warning.start) is int and type(warning.end) is int
            and type(warning.qualifier_start) is int
            and type(warning.qualifier_end) is int
            and 0 <= warning.start <= warning.qualifier_start
            < warning.qualifier_end <= warning.end
        )
    )
    _check(callable(provider))
    check()
    captured = owner.check(deadline_ms=remaining())
    check()
    _check(type(captured) is pin.PinData)
    pointer, data = captured.pointer, captured.data
    _check(type(pointer) is selection.Pointer
           and type(data) is files.BoundEnrichedSnapshotData)
    _check(hashlib.sha256(data.core_bytes).hexdigest() == pointer.core_sha256)
    admission = ExcerptAdmission(pointer.snapshot_id, pointer.core_sha256)

    def authority(boundary):
        check()
        value = provider(boundary, admission)
        check()
        _check(type(value) is ExcerptAuthority)
        observation = _observation(value)
        check()
        return observation + (
            _authority_hash(*observation),
            value.grants,
            value.restrictions,
        )

    def check_pin():
        check()
        _check(owner.check(deadline_ms=remaining()) == captured)
        check()

    # The trusted owner's current-authorization observation before
    # the protected read, then the full held pin revalidation.
    first = authority("before_read")
    check_pin()
    source = catalog.load_retained_enriched_catalog(
        owner, originals, derived, root, deadline_ms=remaining()
    )
    check()
    _check(source.snapshot_id == pointer.snapshot_id)
    # The retained materialization can run long: the held pin
    # revalidates, and the same current allowance revalidates after
    # it, before any original bytes are derived.
    check_pin()
    recheck = authority("before_read")
    _check(recheck[5] == first[5])
    check()

    # The exact retained row: the supplied ordinal is the only row
    # selection this seam admits, and the expected immutable
    # revision, scope digest and retained chunk/representation
    # identity bind the ordinal to its admitted row in the held
    # catalog.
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
    # fragment of the bound chunk containing the exact selected span.
    target_block = next((b for b in blocks if b.block_id == hit.block_id), None)
    check()
    _check(
        target_block is not None
        and target_block.revision_id == chunk.revision_id
        and target_block.extraction_id == chunk.extraction_id
        and target_block.kind != "visual"
        and target_block.origin == "native"
    )
    target_fragment = next(
        (
            f
            for f in chunk.fragments
            if type(f) is records.SourceFragment
            and f.block_id == target_block.block_id
            and f.start <= hit.start < hit.end <= f.end
        ),
        None,
    )
    check()
    _check(
        target_fragment is not None
        and target_block.text[target_fragment.start : target_fragment.end]
        == target_fragment.copied_text
        and _digest(target_block.text.encode("utf-8")) == target_block.text_sha256
    )

    # The target's support authority: the existing verified COMPLETE
    # contextualization owner, bound to the exact accepted member of
    # this retained row through the retained membership reference.
    # The fixed existing-COMPLETE verification path re-opens the
    # durable journal without initializing or modifying it,
    # re-validates the durable accepted evidence inside its live
    # ownership under the current reader allowance the trusted owner
    # itself carries - the exact configuration its builder holds -
    # and the bounded verified owner observation must equal the
    # retained reference; the exact accepted output bytes are the
    # canonical re-encoding of the live accepted record.
    retained = membership._parse_enriched(source.membership_bytes)
    reference = next(
        (r for r in retained.references if r.ordinal == hit.ordinal), None
    )
    _check(reference is not None)
    check()
    bundle = ingestion_store.load(originals, derived, declaration["bundle_container_id"])
    check()
    _check(
        bundle.revision.revision_id == hit.revision_id
        and bundle.dependency.extraction_id == declaration["extraction_id"]
    )
    check()
    builder = annotation_owner.builder
    if request_declaration is not None:
        builder = _request_owned_builder(builder, first[6], first[7])
        check()
    handoff = cw._owned_source_handoff_complete(
        annotation_owner.journal_root,
        annotation_owner.plan_bytes,
        builder,
        original=bundle.revision,
        registry=builder._registry,
        approved_blocks=bundle.blocks,
        target=chunk,
        grants=first[6],
        restrictions=first[7],
        template_id=template_id,
        policy=policy,
        runtime=runtime,
        policy_observation=policy_observation,
        store=derived,
    )
    _check(
        type(builder._registry) is records.Registry
        and builder._registry.bind_chunk(chunk) == bundle.scope
    )
    with handoff as owned:
        _check(type(owned.accepted) is cv.AcceptedContext)
        _check(records.reader_allows(owned.accepted.enriched_scope, first[0], first[1]))
        member_bytes = ca.encode_accepted(owned.accepted)
        owner_job_id = owned.job_id
        _check(owned.target.chunk_id == chunk.chunk_id)
    check()
    _check(
        owner_job_id == reference.job_id
        and _digest(annotation_owner.plan_bytes) == reference.plan_sha256
        and _digest(member_bytes) == reference.member_sha256
    )
    accepted = ca.decode_accepted(member_bytes)
    _check(ca.encode_accepted(accepted) == member_bytes)
    check()
    # The supplied support reference is the exact accepted artifact
    # of that verified owner for that retained row; a caller-supplied
    # derived record or an arbitrary verified original alone provides
    # no accepted retained artifact binding.
    _check(accepted.target_chunk_id == chunk.chunk_id)
    support_blocks = set(accepted.support_block_ids)
    bundle_chunks = {candidate.chunk_id: candidate for candidate in bundle.chunks}
    bundle_links = {link.chunk_id: link for link in bundle.neighbors}
    if request_declaration is None:
        _check(plan.support.target_revision == hit.revision_id)
        _check(tuple(accepted.support_block_ids) == tuple(plan.support.support_blocks))
        _check(plan.support.text == accepted.context)
        support_scope = registry.bind_derived(plan.support)
        _check(hit.block_id in support_blocks)
        neighbors = plan.neighbors
        links = plan.links
        expansion_reason = plan.expansion_reason
    else:
        support_scope = accepted.enriched_scope
        _check(support_scope.revision_id == hit.revision_id)
        neighbors = _nominated_neighbors(source, request_declaration, declaration, bundle_chunks,
                                         check)
        links = (bundle_links[chunk.chunk_id],)
        expansion_reason = "verified required original support"
    check()
    # The exact neighbor binding: every neighbor chunk is the exact
    # verified chunk of the selected target's retained original
    # bundle and an exact retained contributor row of the held
    # catalog, and every supplied link is the actual retained
    # original-bundle neighbor record for its anchor - one of them
    # anchored at the selected target.  The exact retained
    # contributor rows and the accepted support relation admit a
    # referent even when it is not an immediate neighbor.
    retained_rows = {
        json.loads(r.declaration_bytes)["chunk_id"] for r in source.rows
    }
    for neighbor in neighbors:
        _check(
            neighbor.chunk_id in bundle_chunks
            and neighbor.chunk_id in retained_rows
            and neighbor.chunk_id != chunk.chunk_id
            and records.admit_record(
                "Chunk", neighbor.model_dump_json().encode()
            )
            == records.admit_record(
                "Chunk", bundle_chunks[neighbor.chunk_id].model_dump_json().encode()
            )
        )
    check()
    _check(len(links) >= 1)
    for link in links:
        _check(
            link.chunk_id in bundle_links
            and records.admit_record(
                "Neighbors", link.model_dump_json().encode()
            )
            == records.admit_record(
                "Neighbors", bundle_links[link.chunk_id].model_dump_json().encode()
            )
        )
    _check(any(link.chunk_id == chunk.chunk_id for link in links))
    neighbor_scopes = tuple(registry.bind_chunk(neighbor) for neighbor in neighbors)
    contributor_scopes = (scope, *neighbor_scopes, support_scope)
    check()

    # The reader allowance and the exact per-document admission of
    # every actual contributor under the current observation, before
    # the explicit original read.
    for contributor in contributor_scopes:
        _check(records.reader_allows(contributor, first[0], first[1]))
        _per_document(contributor, first[2], first[3], first[4])
    check()

    # The explicit verified original read of the exact concrete
    # revision and its blob under the trusted original store: one
    # read covers every contributor, all of which are the same
    # admitted revision.
    check_pin()
    verify_original_read(originals, declared, end=end)
    check()

    # The complete ordered original span identities: the literal
    # selected interval of the hit block only - the bound target
    # chunk's verified native source fragment carries it - plus the
    # authorized additions, the verified native source fragments of
    # the bound neighbor chunks whose blocks the accepted support
    # reference admits, and, when released, the warning's own
    # verified span.  Every fragment re-proves the validated native
    # provenance against the held catalog blocks; a substring search
    # over the reopened original is not the proof.
    ranges = {target_block.block_id: [(hit.start, hit.end)]}
    supporting_chunks = neighbors if request_declaration is None else (chunk, *neighbors)
    for bound_chunk in supporting_chunks:
        for fragment in bound_chunk.fragments:
            if type(fragment) is not records.SourceFragment:
                continue
            block = next(
                (b for b in blocks if b.block_id == fragment.block_id), None
            )
            _check(
                block is not None
                and block.revision_id == chunk.revision_id
                and block.extraction_id == chunk.extraction_id
                and block.kind != "visual"
                and block.origin == "native"
                and _digest(block.text.encode("utf-8")) == block.text_sha256
                and block.text[fragment.start : fragment.end] == fragment.copied_text
            )
            if fragment.block_id in support_blocks:
                ranges.setdefault(fragment.block_id, []).append(
                    (fragment.start, fragment.end)
                )
    check()

    # The warning, when supplied: one complete coherent unit of
    # original warning and qualifier bytes on the same retained
    # ownership boundary - a span of one native block of the same
    # admitted original, proven by the validated native provenance
    # and covered by a verified native fragment of a bound chunk -
    # released complete or the seam refuses; its verified span joins
    # the retained spans as the deliberate coherent addition.
    warning_bytes = None
    qualifier_bytes = None
    warning_status = "NONE"
    warning_reason = None
    if warning is not None:
        warning_block = next(
            (b for b in blocks if b.block_id == warning.block_id), None
        )
        _check(
            warning_block is not None
            and warning_block.revision_id == chunk.revision_id
            and warning_block.extraction_id == chunk.extraction_id
            and warning_block.kind != "visual"
            and warning_block.origin == "native"
            and _digest(warning_block.text.encode("utf-8"))
            == warning_block.text_sha256
            and warning.end <= len(warning_block.text)
        )
        covered = any(
            type(fragment) is records.SourceFragment
            and fragment.block_id == warning.block_id
            and fragment.start <= warning.start
            and warning.end <= fragment.end
            and warning_block.text[fragment.start : fragment.end]
            == fragment.copied_text
            for bound_chunk in (chunk, *neighbors)
            for fragment in bound_chunk.fragments
        )
        _check(covered)
        warning_bytes = warning_block.text[warning.start : warning.end].encode("utf-8")
        qualifier_bytes = (
            warning_block.text[warning.qualifier_start : warning.qualifier_end]
        ).encode("utf-8")
        _check(warning_bytes and qualifier_bytes)
        ranges.setdefault(warning.block_id, []).append((warning.start, warning.end))
        warning_status = "RELEASED"
        warning_reason = WARNING_REASON
    check()
    _check(ranges)
    # Repeated and partially overlapping ranges merge per block so
    # repeated original text appears exactly once, keeping the
    # original byte and offset correspondence.
    merged = {}
    for block_id, entries in ranges.items():
        ordered = sorted(entries)
        merged_ranges = []
        for range_start, range_end in ordered:
            if merged_ranges and range_start <= merged_ranges[-1][1]:
                merged_ranges[-1] = (
                    merged_ranges[-1][0], max(merged_ranges[-1][1], range_end)
                )
            else:
                merged_ranges.append((range_start, range_end))
        merged[block_id] = merged_ranges
    block_by_id = {block.block_id: block for block in blocks}
    if request_declaration is not None:
        check()
        for block_id in accepted.support_block_ids:
            check()
            block = block_by_id[block_id]
            _check(block.revision_id == chunk.revision_id
                   and block.extraction_id == chunk.extraction_id)
            if (block.kind == "visual" or block.origin != "native"
                    or merged.get(block_id) != [(0, len(block.text))]):
                raise _RequiredSupportIncomplete()
    spans = []
    original_bytes = bytearray()
    for block_id in sorted(
        merged, key=lambda key: (block_by_id[key].order, key)
    ):
        block = block_by_id[block_id]
        for range_start, range_end in merged[block_id]:
            excerpt_bytes = block.text[range_start:range_end].encode("utf-8")
            _check(excerpt_bytes)
            spans.append(
                OriginalSpan(
                    block.block_id,
                    block.anchor,
                    range_start,
                    range_end,
                    excerpt_bytes,
                    block.text_sha256,
                    _digest(excerpt_bytes),
                )
            )
            original_bytes.extend(excerpt_bytes)
    _check(original_bytes)
    check()

    # The approved citation projection: the finished coherent unit's
    # exact ordered text carried as one or more disjoint
    # citation-safe pieces per merged interval.  A merged interval
    # can run across multiple contributing chunk fragments and have
    # no single retained row that covers it, so the deterministic
    # advancing cursor partition binds every piece to the actual
    # authorized retained row of a bound chunk whose verified native
    # source fragment for that row covers the cursor; the pieces keep
    # the exact chunk and representation identity, revision and
    # admitted scope, original block length, extraction, anchor,
    # character range and span digest, and preserve the unit's source
    # bytes with each original byte represented exactly once, the
    # required warning and its qualifier staying together in the same
    # coherent unit.  The projection is derived within the same held
    # pin, verified original, fixed end and current release
    # allowance: it starts no second source read and grants no
    # authority from a detached result, and token accounting and
    # short-ID allocation remain for the later composed owner.
    row_by_chunk = {}
    for retained_row in source.rows:
        retained_declaration = json.loads(retained_row.declaration_bytes)
        row_by_chunk[retained_declaration["chunk_id"]] = retained_row
    bound_chunks = (chunk, *neighbors)
    scope_by_chunk = {chunk.chunk_id: scope}
    for bound, bound_scope in zip(neighbors, neighbor_scopes):
        scope_by_chunk[bound.chunk_id] = bound_scope
    excerpts = _partition_citation_pieces(
        merged,
        bound_chunks,
        row_by_chunk,
        scope_by_chunk,
        block_by_id,
        declared,
        pointer.snapshot_id,
        source.catalog_id,
        first[5],
        check,
    )
    # The projected pieces reproduce the unit's source bytes exactly,
    # in order, with each original byte represented exactly once.
    _check(b"".join(x.excerpt_bytes for x in excerpts) == bytes(original_bytes))
    check()

    # Release: after the bounded materialization, the final held-pin
    # revalidation and the fresh current-authorization admission
    # checks sit immediately before the finished original spans are
    # returned, under the original end; the fresh observation
    # revalidates the reader allowance and the exact per-document
    # admission of every actual contributor.
    check_pin()
    release = authority("before_return")
    _check(release[5] == first[5])
    for contributor in contributor_scopes:
        _check(records.reader_allows(contributor, release[0], release[1]))
        _per_document(contributor, release[2], release[3], release[4])
    check()

    return OriginalSupportUnit(
        bytes(original_bytes),
        declared.revision_id,
        scope.document_id,
        scope.version,
        declared.source.title,
        chunk.extraction_id,
        scope,
        tuple(spans),
        expansion_reason,
        tuple(neighbor.chunk_id for neighbor in neighbors),
        warning_bytes,
        qualifier_bytes,
        warning_status,
        warning_reason,
        pointer.snapshot_id,
        source.catalog_id,
        chunk.chunk_id,
        row.representation_id,
        _digest(row.scope_bytes),
        declared.source.sha256,
        _digest(bytes(original_bytes)),
        first[5],
        tuple(excerpts),
    )

__all__ = (
    "EvidenceOriginalSupportError",
    "OriginalSpan",
    "OriginalSupportUnit",
    "SupportPlan",
    "WarningUnit",
    "expand_retained_original_support",
)
