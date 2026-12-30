"""Bounded public search response projection over the normal retained
rerank composition and the released original groups.

One private bounded handoff between the reviewed normal retained query
surface and the later transport owner: it consumes the trusted server
request identity, the exact retained result (``raw_snapshot_query.
RetainedRerankCompositionResult``) and the released original outcome of
the reviewed ranked-original projection (``private_ranked_originals``)
and emits only the Architecture 16.2 public search response fields -
the request and snapshot identity, the status and the retrieval mode,
the bounded observed stage timings and the ordered hit list.  Each
public hit carries the chunk, document, revision and title and the
literal original excerpt with its anchored source spans, copied only
from the actually admitted original excerpt records, plus the
applicable dense/lexical/fused/reranker scores, copied from the
validated typed rows under exact identity joins.

The projection is transport-neutral and read-only: it owns no
transport, socket, worker, pin, policy observation, source read,
ranking, score re-derivation or new time instrumentation; the caller
owns the release, the original source reads and every store, authority
and model collaborator.  The separate answer and source response
projections remain for dependent slices.

The exact identity link between the returned stage hits and the
authorized original group is required: the stage hits must retain the
same immutable fused-hit records of the admitted fused prefix (object
identity, stage order, and fused order for an authorized RRF-only
stage) and the released group must carry the ordered selected prefix
of those hit objects, each with its own ordered admitted excerpt
group whose document, revision, scope, chunk and representation
identities and snapshot and catalog bindings match the hit and the
retained result before any public value is emitted.  A foreign result
or group, a mismatched source or an invalid typed row yields one fixed
content-free typed refusal; the fixed vocabulary carries no source
content.

A score from a stage that did not run stays absent, never zero: a
modality score is copied from the validated modality row under the
exact retained identity (ordinal, partition, chunk, revision,
representation and scope) only when that modality stage ran: the
fused component rank is the exact proof that
the underlying modality contributed, so a non-None component rank
with a missing row under that identity is a fixed score refusal and a
row under a None expected rank also refuses; the genuine None rank
with no row emits the explicit absence, distinguishable from a
measured zero.  The fused score is the validated fused-hit score; and
the reranker score is the observed per-hit row score for an executed
RERANKED stage only.  The authorized RRF-only stage keeps its fixed
label and its authorized fixed reason on the outward response with
the measured modality and fused values and no reranker score or
worker timings.  The distinct empty successful interaction projects
to the successful no-hit shape: the same response with the empty hit
list.

Policy scope digests, catalog identities, query and authority
digests, worker fingerprints and every model collaborator stay
internal join or diagnostic fields, outside the outward payload; the
internal row IDs (ordinal and partition) take part in the exact
score join only and never reach the outward payload.  All synthetic
and
offline; no representative measurement, deployed service, GPU,
precision or installed-service qualification is established.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass

from . import private_ranked_originals as projo
from . import raw_dense_search as dense
from . import raw_hybrid_search as hybrid
from . import raw_lexical_search as lexical
from . import raw_rank_fusion as rrf
from . import raw_snapshot_query as q
from . import rerank_result_ordering as ordering
from . import source_evidence as se

# Fixed public retrieval-mode labels: the executed stage keeps the
# normal contextual hybrid reranked mode, the explicitly authorized
# RRF-only stage keeps its fixed labeled degraded mode, and the
# distinct empty interaction keeps the hybrid mode without a rerank
# stage.  The status is fixed to the successful search outcome.
MODE_RERANKED = "contextual_hybrid_reranked"
MODE_RRF_ONLY = "contextual_hybrid_rrf_only"
MODE_EMPTY = "contextual_hybrid"
STATUS_SUCCESS = "success"

KIND_RESPONSE = "RESPONSE"
KIND_REFUSED = "REFUSED"

# Fixed result labels and refusal reasons: a fixed content-safe
# vocabulary, so hit, row, stage or group bytes cannot supply a query
# or passage as a diagnostic.
REASON_REQUEST_ID = "request identity refused"
REASON_QUERY = "query refused"
REASON_STAGE = "stage refused"
REASON_RELEASED = "released group refused"
REASON_LINK = "stage link refused"
REASON_SOURCE = "source identity refused"
REASON_SCORE = "score refused"

# The fixed RRF-only reason vocabulary the composition already exposes
# for an explicitly authorized degradation.
_RRF_REASONS = frozenset({"reranker unavailable", "deadline exceeded"})
_COMPLETE = "COMPLETE"
_NS_PER_MS = 1_000_000
_MAX_QUERY_DURATION_MS = q._MAX_QUERY_DURATION_NS // _NS_PER_MS


@dataclass(frozen=True, slots=True)
class SearchSourceSpan:
    """One public original span: the block, the inclusive/exclusive
    character offsets into the unmodified extracted block text and the
    trusted block anchor, copied from one admitted excerpt record."""

    block_id: str
    start: int
    end: int
    anchor: str


@dataclass(frozen=True, slots=True)
class SearchHit:
    """One public search hit: the admitted record's chunk, document,
    revision and title, the literal original excerpt bytes and the
    anchored source spans in original fragment order, and the
    applicable stage scores; a score from a stage that did not run is
    absent (None), never zero; the modality score is copied under the
    exact retained identity join only when the non-None fused
    component rank proves the modality contributed, so the genuine
    None rank with no row stays an explicit absence, distinguishable
    from a measured
    zero, while a missing row under a contributing component rank and
    a row under a None expected rank are fixed score refusals."""

    chunk_id: str
    document_id: str
    document_revision: str
    title: str
    excerpt: bytes
    source_spans: tuple[SearchSourceSpan, ...]
    dense_score: float | None
    lexical_score: float | None
    fused_score: float
    rerank_score: float | None


@dataclass(frozen=True, slots=True)
class SearchResponse:
    """The outward 16.2 public search response: the trusted request
    identity, the retained snapshot, the successful status, the fixed
    retrieval mode, the authorized fixed degradation reason (None for
    a normal selection), the observed rerank worker timings, and the
    bounded retained query stage durations in whole milliseconds. The
    hits stay in stage order. The empty interaction carries an empty
    hit list."""

    kind: str
    request_id: str
    snapshot_id: str
    status: str
    retrieval_mode: str
    degraded: bool
    degradation_reason: str | None
    rerank_queue_seconds: float | None
    rerank_compute_seconds: float | None
    hits: tuple[SearchHit, ...]
    retrieval_ms: int | None = None
    reranking_ms: int | None = None


@dataclass(frozen=True, slots=True)
class SearchRefused:
    """The fixed typed refusal for a foreign result or group, a
    mismatched source or an invalid typed row, carrying only the fixed
    content-free reason."""

    kind: str
    reason: str


def _refused(reason):
    return SearchRefused(KIND_REFUSED, reason)


def _bounded_request_id(value):
    if type(value) is not str or not 1 <= len(value) <= 128:
        return False
    try:
        value.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        return False
    return True


def _finite_float(value):
    return type(value) is float and math.isfinite(value)


def _fusion_hit_shape(hit):
    if type(hit) is not rrf.Hit:
        return False
    if (
        type(hit.ordinal) is not int
        or type(hit.ordinal) is bool
        or hit.ordinal < 0
        or type(hit.partition_id) is not str
        or not hit.partition_id
        or type(hit.chunk_id) is not str
        or not hit.chunk_id
        or type(hit.revision_id) is not str
        or not hit.revision_id
        or type(hit.representation_id) is not str
        or not hit.representation_id
        or type(hit.scope_bytes) is not bytes
        or type(hit.original_chunk_bytes) is not bytes
    ):
        return False
    return True


def _fusion_hit_values(hit):
    for value in (hit.dense_rank, hit.lexical_rank, hit.rank):
        if value is not None and (
            type(value) is not int or type(value) is bool or value < 1
        ):
            return False
    return _finite_float(hit.score) and hit.score > 0


def _modality_row_shape(row, row_type):
    if type(row) is not row_type:
        return False
    if (
        type(row.ordinal) is not int
        or type(row.ordinal) is bool
        or row.ordinal < 0
        or type(row.partition_id) is not str
        or not row.partition_id
        or
        type(row.chunk_id) is not str
        or not row.chunk_id
        or type(row.revision_id) is not str
        or not row.revision_id
        or type(row.representation_id) is not str
        or not row.representation_id
        or type(row.scope_bytes) is not bytes
    ):
        return False
    return True


def _admit_modality_rows(rows, row_type):
    """The validated modality rows keyed by the exact retained identity
    (ordinal, partition, chunk, revision, representation and scope
    bytes); an ambiguous identity or an invalid row shape refuses the
    whole projection content-free."""
    if type(rows) is not tuple:
        return None
    by_identity = {}
    for row in rows:
        if not _modality_row_shape(row, row_type):
            return None
        key = (row.ordinal, row.partition_id, row.chunk_id,
               row.revision_id, row.representation_id,
               row.scope_bytes)
        if key in by_identity:
            return None
        by_identity[key] = row
    return by_identity


def _excerpt_matches(excerpt, stage_hit, first, snapshot_id, catalog_id,
                     scope_sha256):
    """One admitted excerpt record binds to the stage hit and to the
    rest of its own ordered group before any public value is copied."""
    if (
        type(excerpt.block_id) is not str
        or not excerpt.block_id
        or type(excerpt.anchor) is not str
        or not excerpt.anchor
        or type(excerpt.document_id) is not str
        or not excerpt.document_id
        or type(excerpt.revision_id) is not str
        or not excerpt.revision_id
        or type(excerpt.title) is not str
        or not excerpt.title
    ):
        return False
    if (
        type(excerpt.start) is not int
        or type(excerpt.start) is bool
        or type(excerpt.end) is not int
        or type(excerpt.end) is bool
        or type(excerpt.excerpt_bytes) is not bytes
        or not excerpt.excerpt_bytes
    ):
        return False
    if not 0 <= excerpt.start < excerpt.end:
        return False
    if (
        excerpt.chunk_id,
        excerpt.revision_id,
        excerpt.representation_id,
    ) != (
        stage_hit.chunk_id,
        stage_hit.revision_id,
        stage_hit.representation_id,
    ):
        return False
    if excerpt.scope_sha256 != scope_sha256:
        return False
    if excerpt.snapshot_id != snapshot_id:
        return False
    if excerpt.catalog_id != catalog_id:
        return False
    return (
        excerpt.document_id,
        excerpt.title,
        excerpt.extraction_id,
    ) == (
        first.document_id,
        first.title,
        first.extraction_id,
    )


def _modality_score(rows, identity, expected_rank):
    """The measured modality score under the exact retained identity
    join.  A non-None fused component rank proves the underlying
    modality contributed: its validated row's finite score is emitted
    when the
    row's rank agrees, and a missing row under that identity, a
    mismatched or invalid row or a non-finite score refuses.  The
    genuine None rank with no row emits the explicit absence (None),
    distinguishable from a measured zero; a returned row under a None
    expected rank also refuses."""
    row = rows.get(identity)
    if row is None:
        if expected_rank is None:
            return None, True
        return None, False
    if (
        type(row.rank) is not int
        or type(row.rank) is bool
        or row.rank < 1
        or row.rank != expected_rank
    ):
        return None, False
    if not _finite_float(row.score):
        return None, False
    return row.score, True


def project_search_response(request_id, composition, released):
    """Project the exact retained result and the released original
    groups into the outward 16.2 public search response.

    ``request_id`` is the trusted server request identity;
    ``composition`` is the normal caller surface
    (``raw_snapshot_query.RetainedRerankCompositionResult``: the
    preserved query result with its full fused output and the labeled
    bounded stage); ``released`` is the released original outcome of
    the reviewed ranked-original projection over that exact surface -
    the released :class:`~slaif_raggedized_helper.
    private_ranked_originals.RankedOriginalGroup` or the distinct
    :class:`~slaif_raggedized_helper.private_ranked_originals.
    RankedOriginalEmpty`.  Returns the outward
    :class:`SearchResponse` - the ordered public hits in stage order,
    the successful no-hit shape for the distinct empty interaction,
    and the fixed labeled RRF-only mode with the authorized fixed
    reason and no reranker score or worker timings - or the fixed
    :class:`SearchRefused` for every foreign, mismatched or invalid
    state, with no released partial public value.
    """
    if not _bounded_request_id(request_id):
        return _refused(REASON_REQUEST_ID)
    if type(composition) is not q.RetainedRerankCompositionResult:
        return _refused(REASON_QUERY)
    query = composition.query
    if type(query) is not q.PinnedQueryResult:
        return _refused(REASON_QUERY)
    snapshot_id = query.snapshot_id
    if type(snapshot_id) is not str or not snapshot_id:
        return _refused(REASON_QUERY)
    result = query.hybrid
    if type(result) is not hybrid.HybridResult:
        return _refused(REASON_QUERY)
    fusion = result.fusion
    if type(fusion) is not rrf.FusionResult:
        return _refused(REASON_QUERY)
    if not result.snapshot_id == fusion.snapshot_id == snapshot_id:
        return _refused(REASON_QUERY)
    if result.catalog_id != fusion.catalog_id:
        return _refused(REASON_QUERY)
    if result.query_id != fusion.query_id:
        return _refused(REASON_QUERY)
    if (
        type(fusion.dense_status) is not str
        or type(fusion.lexical_status) is not str
        or fusion.dense_status != _COMPLETE
        or fusion.lexical_status != _COMPLETE
        or type(fusion.degraded) is not bool
        or fusion.degraded is not False
    ):
        # The exact supported fusion state: COMPLETE for both
        # modalities and a non-degraded fusion, admitted before any
        # rank-to-score join is validated.
        return _refused(REASON_QUERY)
    fusion_hits = fusion.hits
    if type(fusion_hits) is not tuple:
        return _refused(REASON_QUERY)
    for hit in fusion_hits:
        if not _fusion_hit_shape(hit):
            return _refused(REASON_QUERY)
        if not _fusion_hit_values(hit):
            return _refused(REASON_SCORE)
    dense_result = result.dense
    if type(dense_result) is not dense.DenseResult:
        return _refused(REASON_QUERY)
    if (dense_result.snapshot_id, dense_result.catalog_id) != (
        snapshot_id,
        fusion.catalog_id,
    ):
        return _refused(REASON_QUERY)
    dense_rows = _admit_modality_rows(dense_result.hits, dense.Hit)
    if dense_rows is None:
        return _refused(REASON_QUERY)
    lexical_result = result.lexical
    if type(lexical_result) is not lexical.LexicalResult:
        return _refused(REASON_QUERY)
    if (lexical_result.snapshot_id, lexical_result.catalog_id) != (
        snapshot_id,
        fusion.catalog_id,
    ):
        return _refused(REASON_QUERY)
    lexical_rows = _admit_modality_rows(lexical_result.hits, lexical.Hit)
    if lexical_rows is None:
        return _refused(REASON_QUERY)

    # The labeled bounded stage: the executed RERANKED rows, the
    # explicitly authorized RRF-only fused-order hits with their fixed
    # reason, or the absent stage for the distinct empty interaction.
    stage = composition.stage
    stage_kind = None
    stage_reason = None
    stage_rows = ()
    if stage is None:
        if fusion_hits:
            # A nonempty fusion without a stage is an inconsistent
            # retained state, not the distinct empty interaction.
            return _refused(REASON_STAGE)
        stage_hits = ()
    elif type(stage) is ordering.OrderedRerankResult:
        if type(stage.kind) is not str or stage.kind != ordering.KIND_RERANKED:
            return _refused(REASON_STAGE)
        if type(stage.hits) is not tuple:
            return _refused(REASON_STAGE)
        rows = []
        for row in stage.hits:
            if type(row) is not ordering.OrderedHit or type(row.hit) is not rrf.Hit:
                return _refused(REASON_STAGE)
            rows.append(row)
        stage_kind = ordering.KIND_RERANKED
        stage_rows = tuple(rows)
        stage_hits = tuple(row.hit for row in stage_rows)
    elif type(stage) is ordering.RrfOnlyResult:
        if type(stage.kind) is not str or stage.kind != ordering.KIND_RRF_ONLY:
            return _refused(REASON_STAGE)
        if type(stage.reason) is not str or stage.reason not in _RRF_REASONS:
            return _refused(REASON_STAGE)
        if type(stage.hits) is not tuple:
            return _refused(REASON_STAGE)
        for hit in stage.hits:
            if type(hit) is not rrf.Hit:
                return _refused(REASON_STAGE)
        stage_kind = ordering.KIND_RRF_ONLY
        stage_reason = stage.reason
        stage_hits = stage.hits
    else:
        return _refused(REASON_STAGE)

    # The stage hits retain the same immutable fused-hit records of
    # the admitted fused prefix: each once, in stage order (fused
    # order for the explicitly authorized RRF-only stage).  The
    # distinct empty interaction is the absent-stage case; an existing
    # stage admits at least one hit.
    count = len(stage_hits)
    if count > len(fusion_hits):
        return _refused(REASON_STAGE)
    if stage is not None and count == 0:
        return _refused(REASON_STAGE)
    seen = set()
    for hit in stage_hits:
        if id(hit) in seen:
            return _refused(REASON_STAGE)
        seen.add(id(hit))
    if seen != {id(hit) for hit in fusion_hits[:count]}:
        return _refused(REASON_STAGE)
    if stage_kind == ordering.KIND_RRF_ONLY:
        for stage_hit, prefix_hit in zip(stage_hits, fusion_hits[:count]):
            if stage_hit is not prefix_hit:
                return _refused(REASON_STAGE)

    retrieval_ms = reranking_ms = None
    timing = composition.query_timing
    reranked = stage_kind == ordering.KIND_RERANKED
    if (
        type(timing) is q.RetainedQueryTiming
        and timing.is_valid_for(request_id, snapshot_id)
        and (timing.reranking_ns is not None) == reranked
    ):
        retrieval_ms = timing.retrieval_ns // _NS_PER_MS
        if timing.reranking_ns is not None:
            reranking_ms = timing.reranking_ns // _NS_PER_MS

    # The distinct empty successful interaction: the empty hit list is
    # the no-hit shape, not an error.
    if stage is None:
        if type(released) is not projo.RankedOriginalEmpty or released.kind != projo.KIND_EMPTY:
            return _refused(REASON_RELEASED)
        return SearchResponse(
            KIND_RESPONSE,
            request_id,
            snapshot_id,
            STATUS_SUCCESS,
            MODE_EMPTY,
            False,
            None,
            None,
            None,
            (),
            retrieval_ms=retrieval_ms,
        )

    # The released original group over that exact stage: the ordered
    # selected prefix of the stage hit objects, one ordered admitted
    # excerpt group per released hit; an existing stage releases at
    # least one hit, so the empty group over an existing stage is a
    # forged group shape.
    if type(released) is not projo.RankedOriginalGroup:
        # A typed refusal or insufficiency of the upstream owner, or a
        # forged group shape, carries no released public value.
        return _refused(REASON_RELEASED)
    if released.kind != projo.KIND_GROUP:
        return _refused(REASON_RELEASED)
    if type(released.stage_kind) is not str or released.stage_kind not in (
        ordering.KIND_RERANKED,
        ordering.KIND_RRF_ONLY,
    ):
        return _refused(REASON_RELEASED)
    if released.stage_kind != stage_kind:
        return _refused(REASON_LINK)
    if stage_kind == ordering.KIND_RERANKED:
        if released.reason is not None:
            return _refused(REASON_LINK)
    elif released.reason != stage_reason:
        return _refused(REASON_LINK)
    if type(released.hits) is not tuple or not released.hits:
        return _refused(REASON_RELEASED)
    if len(released.hits) > count:
        return _refused(REASON_RELEASED)
    if (
        type(released.groups) is not tuple
        or len(released.groups) != len(released.hits)
    ):
        return _refused(REASON_RELEASED)
    for group_hit, stage_hit in zip(released.hits, stage_hits):
        if group_hit is not stage_hit:
            return _refused(REASON_LINK)
    for group in released.groups:
        if type(group) is not tuple or not group:
            return _refused(REASON_RELEASED)
        for excerpt in group:
            if type(excerpt) is not se.OriginalExcerpt:
                return _refused(REASON_RELEASED)

    rerank_rows_by_hit = {id(row.hit): row for row in stage_rows}
    dense_available = fusion.dense_status == _COMPLETE
    lexical_available = fusion.lexical_status == _COMPLETE
    public = []
    for stage_hit, group in zip(stage_hits, released.groups):
        first = group[0]
        scope_sha256 = hashlib.sha256(stage_hit.scope_bytes).hexdigest()
        for excerpt in group:
            if not _excerpt_matches(
                excerpt, stage_hit, first, snapshot_id, fusion.catalog_id,
                scope_sha256,
            ):
                return _refused(REASON_SOURCE)
        identity = (
            stage_hit.ordinal,
            stage_hit.partition_id,
            stage_hit.chunk_id,
            stage_hit.revision_id,
            stage_hit.representation_id,
            stage_hit.scope_bytes,
        )
        if dense_available:
            dense_score, ok = _modality_score(
                dense_rows, identity, stage_hit.dense_rank)
            if not ok:
                return _refused(REASON_SCORE)
        else:
            dense_score = None
        if lexical_available:
            lexical_score, ok = _modality_score(
                lexical_rows, identity, stage_hit.lexical_rank)
            if not ok:
                return _refused(REASON_SCORE)
        else:
            lexical_score = None
        if stage_kind == ordering.KIND_RERANKED:
            row = rerank_rows_by_hit[id(stage_hit)]
            if not _finite_float(row.rerank_score):
                return _refused(REASON_SCORE)
            rerank_score = row.rerank_score
        else:
            # The authorized RRF-only stage carries no reranker score
            # and no worker timings, with its fixed reason.
            rerank_score = None
        public.append(
            SearchHit(
                first.chunk_id,
                first.document_id,
                first.revision_id,
                first.title,
                b"".join(excerpt.excerpt_bytes for excerpt in group),
                tuple(
                    SearchSourceSpan(
                        excerpt.block_id, excerpt.start, excerpt.end,
                        excerpt.anchor,
                    )
                    for excerpt in group
                ),
                dense_score,
                lexical_score,
                stage_hit.score,
                rerank_score,
            )
        )

    if stage_kind == ordering.KIND_RERANKED:
        queue_seconds = stage.queue_seconds
        compute_seconds = stage.compute_seconds
        if (
            not _finite_float(queue_seconds)
            or queue_seconds < 0
            or not _finite_float(compute_seconds)
            or compute_seconds < 0
        ):
            return _refused(REASON_SCORE)
        return SearchResponse(
            KIND_RESPONSE,
            request_id,
            snapshot_id,
            STATUS_SUCCESS,
            MODE_RERANKED,
            False,
            None,
            queue_seconds,
            compute_seconds,
            tuple(public),
            retrieval_ms=retrieval_ms,
            reranking_ms=reranking_ms,
        )
    return SearchResponse(
        KIND_RESPONSE,
        request_id,
        snapshot_id,
        STATUS_SUCCESS,
        MODE_RRF_ONLY,
        True,
        stage_reason,
        None,
        None,
        tuple(public),
        retrieval_ms=retrieval_ms,
    )
