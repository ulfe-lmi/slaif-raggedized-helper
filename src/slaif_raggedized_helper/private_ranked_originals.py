"""Bounded ranked original excerpt projection over the normal retained
rerank composition.

One private bounded handoff between the reviewed ranked-selection
entry and the reviewed original excerpt owner: it consumes the
selected stage hit records of the normal caller surface
(``raw_snapshot_query.RetainedRerankCompositionResult``) through the
reviewed rank-stage selection
(``evidence_ranked_selection.select_ranked_evidence``), binds the
entire retained rerank result to the held pin and the verified
catalog before any excerpt exposure - the ranked query snapshot, the
exact pointer generation and pointer bytes, and the fusion snapshot
and catalog identities against the held pin and verified catalog, and
each selected hit's immutable chunk declaration, ordinal, exact
scope bytes, revision and representation identity plus the exact
retained row chunk and scope bytes - derives the native span
selectors from the exact retained original provenance in original
fragment order, and uses the existing original excerpt owner
(``source_evidence.expose_retained_original_excerpt``) to return, for
each complete selected hit, the ordered approved
``OriginalExcerpt`` records.

The trusted owner's authority callback receives the explicit bounded
source identity (document, revision, scope digest) on every nested
call - the baseline read, every seam observation and the release -
and is adapted to the existing two-argument excerpt-seam signature,
so no implicit call-order state supplies the checked source: every
actual excerpt observation is verified to belong to that exact
document, revision and scope and to match the governing baseline.
The final release rechecks the same source identities under the same
one absolute end.

Synthetic separators, generated context and visual transcriptions are
excluded from literal original-text exposure: only the source
fragments of native non-visual blocks of the bound revision project,
in the chunk's exact fragment order.  The group respects the existing
citation selector ceiling and the configured selected-stage bound
without silent span truncation: a selected hit that exposes no native
span, a group whose spans exceed the ceiling, or a nonempty query
with a requested evidence count of zero is a typed insufficiency
decided before any excerpt exposure, and releases no partial group.
A failure at any point yields a typed fixed refusal or typed
insufficiency.  Before releasing the group sequence, the same held
pin and the current admissibility are verified for each source under
the same one absolute end; an exact final same-pin check runs with
fresh remaining time after all final provider calls, and the same
end is checked immediately before the sequence is released.

The entry holds one actual enriched pin owner, one current authority
boundary (the trusted owner's authorization provider) and one
existing absolute end, all carried through every retained read and
excerpt exposure with no relative reset.  The stage label and the
explicit authorized RRF-only reason are preserved on the released
group, and the distinct empty successful query propagates the
distinct empty result.  The projection owns no transport, socket,
worker, fusion, rerank dispatch, support expansion or publication,
and no query authority is granted; the later evidence owner attaches
approved support and budgets whole groups.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import time
from dataclasses import dataclass
from itertools import groupby, pairwise

from . import citation_registry as cr
from . import derived_store
from . import evidence_ranked_selection as ers
from . import provenance_records as p
from . import raw_rank_fusion as rrf
from . import raw_snapshot_catalog as catalog
from . import raw_snapshot_pin as pin
from . import raw_snapshot_query as q
from . import raw_snapshot_selection as selection
from . import source_evidence as se
from .schema import fingerprint
from .source_admission import OriginalStore

# Fixed result labels and reasons: a fixed content-safe vocabulary, so
# hit, row, stage or provider bytes cannot supply a query or passage
# as a diagnostic.  The first five are the reviewed selection's own
# fixed reasons, carried through losslessly.
KIND_GROUP = "GROUP"
KIND_EMPTY = "EMPTY"
KIND_REFUSED = "REFUSED"
KIND_INSUFFICIENT = "INSUFFICIENT"
REASON_QUERY = ers.REASON_QUERY
REASON_COUNT = ers.REASON_COUNT
REASON_STAGE_MISSING = ers.REASON_STAGE_MISSING
REASON_STAGE = ers.REASON_STAGE
REASON_PREFIX = ers.REASON_PREFIX
REASON_OWNER = "owner refused"
REASON_END = "end refused"
REASON_BINDING = "binding refused"
REASON_EXPOSURE = "exposure refused"
REASON_RELEASE = "release refused"
INSUFF_SPAN = "span insufficient"
INSUFF_CEILING = "ceiling exceeded"
INSUFF_BOUND = "bound insufficient"


@dataclass(frozen=True, slots=True)
class RankedOriginalGroup:
    """The released ranked original projection: one ordered
    ``OriginalExcerpt`` group per complete selected hit, in stage
    order, each group in original fragment order.  The selected
    original immutable fused-hit objects, the stage label and the
    explicit authorized RRF-only reason (None for a normal reranked
    selection) are preserved for the later evidence owner."""

    kind: str
    stage_kind: str
    reason: str | None
    hits: tuple[rrf.Hit, ...]
    groups: tuple[tuple[se.OriginalExcerpt, ...], ...]


@dataclass(frozen=True, slots=True)
class RankedOriginalEmpty:
    """The distinct empty result: the empty successful query with no
    stage carries no original spans, and is neither a group, a
    refusal nor an insufficiency."""

    kind: str


@dataclass(frozen=True, slots=True)
class RankedOriginalRefused:
    """The fixed typed refusal for an inconsistent owner, end,
    binding, exposure or release state, carrying only the fixed
    content-free reason."""

    kind: str
    reason: str


@dataclass(frozen=True, slots=True)
class RankedOriginalInsufficient:
    """The typed insufficiency: a selected hit with no native
    original span, a group whose spans exceed the existing citation
    selector ceiling, or a nonempty query with a requested evidence
    count of zero, with no released partial group."""

    kind: str
    reason: str


class _SourceBoundAuthority:
    """Adapts the trusted owner's authority callback to the existing
    two-argument excerpt-seam signature, explicitly bound to one
    current source identity: the trusted callback receives that
    bounded identity (document, revision, scope digest) on every
    call, and every actual excerpt observation is verified to belong
    to that exact document, revision and scope, and every
    non-baseline observation to the governing baseline."""

    def __init__(self, provider, scope, scope_sha256):
        self._provider = provider
        self._scope = scope
        self._scope_sha256 = scope_sha256
        self._key = (scope.document_id, scope.revision_id, scope_sha256)
        self._governing = None

    def _check(self, value):
        observation = se._observation(value)
        if (observation[2] != self._scope.document_id
                or observation[3] != self._scope.revision_id
                or observation[4] != self._scope_sha256):
            raise ValueError
        if self._governing is not None:
            if se._authority_hash(*observation) != self._governing:
                raise ValueError
        return observation

    def __call__(self, boundary, admission):
        value = self._provider(boundary, admission, self._key)
        self._check(value)
        return value

    def baseline(self, admission):
        value = self._provider("before_read", admission, self._key)
        observation = self._check(value)
        if not p.reader_allows(self._scope, observation[0], observation[1]):
            raise ValueError
        self._governing = se._authority_hash(*observation)
        return observation

    def release(self, admission):
        value = self._provider("before_return", admission, self._key)
        observation = self._check(value)
        if not p.reader_allows(self._scope, observation[0], observation[1]):
            raise ValueError
        return observation


def _refused(reason):
    return RankedOriginalRefused(KIND_REFUSED, reason)


def _admit_owner(originals, derived, store_root, owner, provider):
    """The exact held enriched boundary, content-free, before any
    retained read or observation; the excerpt seam revalidates the
    same boundary for every exposure."""
    if (type(originals) is not OriginalStore
            or type(derived) is not derived_store.Store
            or type(store_root) is not str
            or type(owner) is not pin.PinOwner
            or owner.state != "ACTIVE"
            or owner.op.kind != selection._ENRICHED_KIND
            or owner.op.path != store_root
            or owner.originals is not originals
            or owner.derived is not derived
            or not callable(provider)):
        return False
    return True


def _admit_end(end):
    """The one existing absolute monotonic end window, exactly as the
    excerpt seam carries it with no relative reset."""
    return (type(end) is float and math.isfinite(end)
            and 0 < end - time.monotonic() <= 120.0)


def _deadline_ms(end):
    """The caller's end clipped to the nested bounded entries'
    deadline, or None once the end is spent."""
    if not time.monotonic() < end:
        return None
    deadline_ms = int((end - time.monotonic()) * 1000)
    if 1 <= deadline_ms <= 120000:
        return deadline_ms
    return None


def _canonical_scope_bytes(scope):
    return json.dumps(scope.model_dump(mode="json"), sort_keys=True,
                      ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def _bind_result(composition, captured, source):
    """Bind the entire retained rerank result to the held pin and the
    verified catalog: the ranked query snapshot, the exact pointer
    generation and pointer bytes, and the fusion snapshot and catalog
    identities.  Raises ValueError content-free otherwise."""
    query = composition.query
    hybrid = query.hybrid
    fusion = hybrid.fusion
    if (query.snapshot_id != captured.pointer.snapshot_id
            or query.generation != captured.pointer.generation
            or query.pointer_bytes != captured.pointer.pointer_bytes
            or hybrid.snapshot_id != captured.pointer.snapshot_id
            or hybrid.catalog_id != source.catalog_id
            or fusion.snapshot_id != captured.pointer.snapshot_id
            or fusion.catalog_id != source.catalog_id):
        raise ValueError


def _bind_hit(hit, source):
    """Bind one selected hit's immutable chunk declaration, ordinal,
    exact scope bytes, revision and representation identity to the
    same verified retained snapshot and catalog row, including the
    exact retained row chunk and scope bytes.  Returns the bound
    scope and scope digest; raises ValueError content-free
    otherwise."""
    chunk = p.admit_record("Chunk", hit.original_chunk_bytes)
    scope = p.admit_record("Scope", hit.scope_bytes)
    if (chunk.chunk_id != hit.chunk_id
            or chunk.revision_id != hit.revision_id
            or scope.revision_id != chunk.revision_id
            or _canonical_scope_bytes(scope) != hit.scope_bytes):
        raise ValueError
    if not 0 <= hit.ordinal < len(source.rows):
        raise ValueError
    row = source.rows[hit.ordinal]
    declaration = json.loads(row.declaration_bytes)
    if (type(declaration) is not dict
            or declaration.get("ordinal") != hit.ordinal
            or declaration.get("chunk_id") != hit.chunk_id
            or declaration.get("revision_id") != hit.revision_id
            or row.representation_id != hit.representation_id
            or row.chunk_bytes != hit.original_chunk_bytes
            or row.scope_bytes != hit.scope_bytes):
        raise ValueError
    return scope, hashlib.sha256(hit.scope_bytes).hexdigest()


def _structured_block(block):
    """Recognize the exact ID issued by the structured-text extractor."""
    if (block.uncertainty is not None or block.page_ref is not None
            or block.crop_ref is not None or block.geometry is not None):
        return False
    digest = hashlib.sha256(block.text.encode("utf-8")).hexdigest()
    return digest == block.text_sha256 and block.block_id == fingerprint({
        "kind": "structured-native-block", "version": 1,
        "revision_id": block.revision_id, "extraction_id": block.extraction_id,
        "order": block.order, "anchor": block.anchor, "block_kind": block.kind,
        "text_sha256": digest,
    })


def _standalone_layout(fragment, block):
    return (
        block.kind == "text"
        and fragment.start == 0 and fragment.end == len(block.text)
        and fragment.copied_text == block.text
        and not block.text.strip(" \t\r\n")
        and ("\r" in block.text or "\n" in block.text)
        and _structured_block(block)
    )


def _prose_boundary(fragment, block):
    # The chunker recognizes these terms for warning/procedure groups.
    # Indented lines may carry structure even in a text-kind block.
    return (
        block.kind in ("text", "heading")
        and bool(fragment.copied_text.strip())
        and fragment.start == 0 and fragment.end == len(block.text)
        and fragment.copied_text == block.text
        and not re.search(
            r"(?i)\b(warning|caution|danger|prerequisite|prerequisites)\b", block.text,
        )
        and not any(re.match(r"^(?: {0,3}\t| {4})", line) for line in block.text.splitlines())
        and _structured_block(block)
    )


def _native_spans(chunk, blocks_by_id):
    """Select exact native spans, omitting only proven standalone prose layout."""
    native = []
    for index, fragment in enumerate(chunk.fragments):
        if type(fragment) is not p.SourceFragment:
            continue
        block = blocks_by_id.get(fragment.block_id)
        if (block is None or block.block_id != fragment.block_id
                or block.revision_id != chunk.revision_id
                or block.extraction_id != chunk.extraction_id):
            raise ValueError
        if block.origin != "native" or block.kind == "visual":
            continue
        if not 0 <= fragment.start < fragment.end:
            raise ValueError
        native.append((index, fragment, block))

    spans = []
    offset = 0
    for layout, items in groupby(native, lambda entry: _standalone_layout(*entry[1:])):
        run = tuple(items)
        start = offset
        offset += len(run)
        if layout:
            if len(run) == len(native):
                break
            if start:
                previous = native[start - 1]
                following = native[offset:offset + 1]
                adjacent = (previous, *run, *following)
                # Retain layout when another original block or an excluded
                # fragment stood between any of the released neighbors.
                consecutive = all(
                    right[0] == left[0] + 1 and right[2].order == left[2].order + 1
                    for left, right in pairwise(adjacent)
                )
                if (
                    consecutive
                    and previous[1].copied_text.endswith(("\r", "\n"))
                    and _prose_boundary(*previous[1:])
                    and (_prose_boundary(*following[0][1:]) if following
                         else run[-1][0] == len(chunk.fragments) - 1)
                ):
                    continue
        spans.extend((fragment.block_id, fragment.start, fragment.end) for _, fragment, _ in run)
    return tuple(spans)


def project_ranked_originals(
    composition,
    originals,
    derived,
    store_root,
    owner,
    authorization_provider,
    *,
    count,
    end,
):
    """Project the selected stage of one normal retained rerank
    composition into ordered approved original excerpt groups.

    ``composition`` is the normal caller surface
    (``raw_snapshot_query.RetainedRerankCompositionResult``);
    ``originals``/``derived``/``store_root``/``owner`` are the exact
    held enriched boundary the query result was served under;
    ``authorization_provider`` is the trusted owner's current-
    authorization boundary (one observation per boundary and
    admission); ``count`` is the configured selected-stage bound;
    ``end`` is the one existing absolute monotonic end, carried
    through every retained read and excerpt exposure with no
    relative reset.  Returns the released
    :class:`RankedOriginalGroup` (the stage label and the explicit
    authorized RRF-only reason preserved, one ordered
    ``OriginalExcerpt`` group per complete selected hit in stage
    order, each group in original fragment order), the distinct
    :class:`RankedOriginalEmpty` for the
    distinct empty successful query, or the fixed typed refusal /
    insufficiency with no released partial group.
    """
    if type(count) is not int or type(count) is bool or count < 0:
        return _refused(REASON_COUNT)
    if type(composition) is not q.RetainedRerankCompositionResult:
        return _refused(REASON_QUERY)
    if not _admit_owner(originals, derived, store_root, owner,
                        authorization_provider):
        return _refused(REASON_OWNER)
    if not _admit_end(end):
        return _refused(REASON_END)

    # The reviewed rank-stage selection over the normal caller
    # surface: its fixed typed outcomes carry through losslessly.
    selected = ers.select_ranked_evidence(composition, count=count)
    if type(selected) is ers.RefusedEvidenceResult:
        return _refused(selected.reason)
    if type(selected) is ers.EmptyEvidenceResult:
        return RankedOriginalEmpty(KIND_EMPTY)
    if not selected.hits:
        # A nonempty query with a requested evidence count of zero
        # has no admissible group: a typed insufficiency rather than
        # an empty success.
        return RankedOriginalInsufficient(KIND_INSUFFICIENT, INSUFF_BOUND)

    # The same verified retained snapshot and catalog, under the one
    # held pin and the same end: the remaining time is recomputed
    # after the first held-pin check, before the catalog
    # materialization begins.
    deadline_ms = _deadline_ms(end)
    if deadline_ms is None:
        return _refused(REASON_END)
    try:
        captured = owner.check(deadline_ms=deadline_ms)
    except Exception:
        return _refused(REASON_BINDING)
    if type(captured) is not pin.PinData:
        return _refused(REASON_BINDING)
    deadline_ms = _deadline_ms(end)
    if deadline_ms is None:
        return _refused(REASON_END)
    try:
        source = catalog.load_retained_enriched_catalog(
            owner, originals, derived, store_root, deadline_ms=deadline_ms)
    except Exception:
        return _refused(REASON_BINDING)
    if type(source) is not catalog.EnrichedCatalog:
        return _refused(REASON_BINDING)
    # The entire retained rerank result binds to the held pin and the
    # verified catalog before any excerpt exposure.
    try:
        _bind_result(composition, captured, source)
    except Exception:
        return _refused(REASON_BINDING)
    blocks_by_id = {}
    try:
        for raw_block in source.blocks:
            block = p.admit_record("Block", raw_block)
            blocks_by_id.setdefault(block.block_id, block)
    except Exception:
        return _refused(REASON_BINDING)

    admission = se.ExcerptAdmission(
        captured.pointer.snapshot_id, captured.pointer.core_sha256)

    # The binding pass: every selected hit binds its immutable chunk
    # declaration, ordinal, exact scope bytes, revision and
    # representation identity - including the exact retained row
    # chunk and scope bytes - to the same verified retained snapshot
    # and catalog, and derives its native span selectors in original
    # fragment order, before any excerpt exposure work.
    bound = []
    for hit in selected.hits:
        if not _admit_end(end):
            return _refused(REASON_END)
        try:
            scope, scope_sha256 = _bind_hit(hit, source)
            chunk = p.admit_record("Chunk", hit.original_chunk_bytes)
            spans = _native_spans(chunk, blocks_by_id)
        except Exception:
            return _refused(REASON_BINDING)
        if not spans:
            # A selected hit with no native original span exposes no
            # literal original text: a typed insufficiency, no
            # released partial group.
            return RankedOriginalInsufficient(KIND_INSUFFICIENT, INSUFF_SPAN)
        bound.append((hit, scope, scope_sha256, spans))

    # The existing citation selector ceiling over the whole group,
    # without silent span truncation: the decision precedes any
    # excerpt exposure, so no partial group is ever released.
    total = sum(len(spans) for _, _, _, spans in bound)
    if total > cr.MAX_SELECTORS:
        return RankedOriginalInsufficient(KIND_INSUFFICIENT, INSUFF_CEILING)

    # The exposure pass: the current admissibility boundary per
    # source, in first-appearance order, explicitly bound to the
    # source identity on every nested call (the baseline observation
    # governs, and the release observation must agree with it under
    # the same end), and the ordered approved excerpts for each
    # complete selected hit.
    adapters = {}
    groups = []
    for hit, scope, scope_sha256, spans in bound:
        key = (scope.document_id, scope.revision_id, scope_sha256)
        if key not in adapters:
            if not _admit_end(end):
                return _refused(REASON_END)
            adapter = _SourceBoundAuthority(
                authorization_provider, scope, scope_sha256)
            try:
                adapter.baseline(admission)
            except Exception:
                return _refused(REASON_RELEASE)
            adapters[key] = adapter
        group = []
        for block_id, start, stop in spans:
            if not _admit_end(end):
                return _refused(REASON_END)
            original_hit = se.OriginalHit(
                hit.ordinal, hit.revision_id, scope_sha256, hit.chunk_id,
                hit.representation_id, block_id, start, stop)
            try:
                excerpt = se.expose_retained_original_excerpt(
                    originals, derived, store_root, owner, original_hit,
                    adapters[key], end=end)
            except se.SourceEvidenceError:
                # A failure at any point refuses with no released
                # partial group.
                return _refused(REASON_EXPOSURE)
            group.append(excerpt)
        groups.append(tuple(group))

    # Before releasing the group sequence: the same held pin and the
    # current admissibility for each source, rechecking the same
    # source identities, under the same end.
    for adapter in adapters.values():
        if not _admit_end(end):
            return _refused(REASON_END)
        deadline_ms = _deadline_ms(end)
        if deadline_ms is None:
            return _refused(REASON_END)
        try:
            if owner.check(deadline_ms=deadline_ms) != captured:
                return _refused(REASON_RELEASE)
            adapter.release(admission)
        except Exception:
            return _refused(REASON_RELEASE)
    # The exact final same-pin check after all final provider
    # calls, with fresh remaining time under the same one absolute
    # end.
    deadline_ms = _deadline_ms(end)
    if deadline_ms is None:
        return _refused(REASON_END)
    try:
        final = owner.check(deadline_ms=deadline_ms)
    except Exception:
        return _refused(REASON_RELEASE)
    if final != captured:
        return _refused(REASON_RELEASE)
    # The same end after the last current admission, immediately
    # before the sequence is released.
    if not _admit_end(end):
        return _refused(REASON_END)
    return RankedOriginalGroup(
        KIND_GROUP, selected.stage_kind, selected.reason,
        tuple(selected.hits), tuple(groups))
