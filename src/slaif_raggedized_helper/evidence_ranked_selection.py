"""Bounded ranked evidence selection over the normal retained rerank
composition.

Consumes the typed normal caller surface of the ordinary retained
rerank composition (``raw_snapshot_query.
RetainedRerankCompositionResult``: the preserved query result with
its full fused output and the bounded stage result) and returns, for
the later excerpt owner, only the ordered bounded prefix of the
admitted stage as the selected original evidence candidates.

The selection is pure: it owns no transport, socket, worker,
projection, pair request, source read, pin, policy observation or
publication; no source reopening, model dispatch, support expansion
or publication is in this donor.  The query's full fused output
stays untouched and the private projection, wire request and
rendered pair material stay internal to the composition.

The admitted stage is the admitted fused prefix: an executed RERANKED
stage may reorder that exact prefix by descending finite rerank
score, and an explicitly authorized RRF-only stage retains its fixed
label, fixed reason and fused order.  The selection verifies that
the stage hits retain the same immutable fused-hit records in the
admitted fused prefix - the exact original hit objects of the fused
prefix, each once - and consumes them in stage order.  Every
selected candidate is the same original immutable fused-hit object,
preserving the exact original scope, revision and row identity for
the later excerpt owner, whose original source read and current
authorization checks remain in that owner.

The requested count bounds the selection from the front: a requested
count above the admitted prefix returns only that prefix and never
backfills from the untouched fusion tail.  An explicitly
authorized RRF-only selection preserves the stage's exact fixed
reason on the returned selected result, and a normal reranked
selection carries no degradation reason.  The distinct empty
interaction - the empty successful query with no stage - returns the
distinct empty evidence outcome.  Every other inconsistent stage or
prefix state refuses through the fixed typed result, and the fixed
content-safe reason vocabulary carries no source content.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import raw_hybrid_search as hybrid
from . import raw_rank_fusion as rrf
from . import raw_snapshot_query as q
from . import rerank_result_ordering as ordering

# Fixed result labels and refusal reasons: a fixed content-safe
# vocabulary, so stage or response bytes cannot supply a query or
# passage as a diagnostic.
KIND_SELECTED = "SELECTED"
KIND_EMPTY = "EMPTY"
KIND_REFUSED = "REFUSED"
REASON_QUERY = "query refused"
REASON_STAGE_MISSING = "stage missing"
REASON_STAGE = "stage refused"
REASON_PREFIX = "prefix refused"
REASON_COUNT = "count refused"
# The fixed RRF-only reason vocabulary the composition already
# exposes for an explicitly authorized degradation.
_RRF_REASONS = frozenset({"reranker unavailable", "deadline exceeded"})


@dataclass(frozen=True, slots=True)
class SelectedEvidenceResult:
    """The selected original evidence candidates: the ordered bounded
    prefix of the admitted stage, each the same original immutable
    fused-hit object, in stage order.  An explicitly authorized
    RRF-only selection carries the stage's exact fixed reason; a
    normal reranked selection carries no degradation reason."""

    kind: str
    stage_kind: str
    reason: str | None
    hits: tuple[rrf.Hit, ...]


@dataclass(frozen=True, slots=True)
class EmptyEvidenceResult:
    """The distinct empty evidence outcome: the distinct empty
    interaction - the empty successful query with no stage - carries
    no evidence candidates."""

    kind: str


@dataclass(frozen=True, slots=True)
class RefusedEvidenceResult:
    """The fixed typed refusal for an inconsistent stage or prefix
    state, carrying only the fixed content-free reason."""

    kind: str
    reason: str


def _refused(reason):
    return RefusedEvidenceResult(KIND_REFUSED, reason)


def select_ranked_evidence(result, *, count):
    """Select the ordered bounded prefix of the admitted stage.

    ``result`` is the normal caller surface
    (``raw_snapshot_query.RetainedRerankCompositionResult``) and
    ``count`` is the requested number of evidence candidates (a
    nonnegative integer).  Returns a
    :class:`SelectedEvidenceResult` over the original immutable
    fused-hit objects in stage order - at most ``count``; a requested
    count above the admitted prefix returns only that prefix, never
    backfilling from the untouched fusion tail - the distinct
    :class:`EmptyEvidenceResult` for the distinct empty interaction,
    or the fixed :class:`RefusedEvidenceResult` for every other
    inconsistent stage or prefix state.
    """
    if type(count) is not int or type(count) is bool or count < 0:
        return _refused(REASON_COUNT)
    if type(result) is not q.RetainedRerankCompositionResult:
        return _refused(REASON_QUERY)
    query = result.query
    if type(query) is not q.PinnedQueryResult:
        return _refused(REASON_QUERY)
    hybrid_result = query.hybrid
    if type(hybrid_result) is not hybrid.HybridResult:
        return _refused(REASON_QUERY)
    fusion = hybrid_result.fusion
    if type(fusion) is not rrf.FusionResult:
        return _refused(REASON_QUERY)
    fusion_hits = fusion.hits
    if type(fusion_hits) is not tuple or any(
        type(hit) is not rrf.Hit for hit in fusion_hits
    ):
        return _refused(REASON_QUERY)
    stage = result.stage
    if stage is None:
        # The distinct empty interaction carries no stage evidence; a
        # nonempty fusion without a stage is an inconsistent state.
        if fusion_hits:
            return _refused(REASON_STAGE_MISSING)
        return EmptyEvidenceResult(KIND_EMPTY)
    if type(stage) is ordering.OrderedRerankResult:
        # Exact built-in stage-kind shape before any comparison; a
        # normal reranked selection carries no degradation reason.
        if (
            type(stage.kind) is not str
            or stage.kind != ordering.KIND_RERANKED
            or type(stage.hits) is not tuple
            or any(type(row) is not ordering.OrderedHit for row in stage.hits)
        ):
            return _refused(REASON_STAGE)
        stage_kind = ordering.KIND_RERANKED
        stage_reason = None
        stage_hits = tuple(row.hit for row in stage.hits)
    elif type(stage) is ordering.RrfOnlyResult:
        # Exact built-in stage-kind and RRF-only reason shapes
        # before any comparison or set lookup.
        if (
            type(stage.kind) is not str
            or stage.kind != ordering.KIND_RRF_ONLY
            or type(stage.reason) is not str
            or stage.reason not in _RRF_REASONS
            or type(stage.hits) is not tuple
        ):
            return _refused(REASON_STAGE)
        stage_kind = ordering.KIND_RRF_ONLY
        stage_reason = stage.reason
        stage_hits = stage.hits
    else:
        return _refused(REASON_STAGE)
    admitted = len(stage_hits)
    # The admitted fused prefix is the first len(stage) fused hits:
    # the stage cannot admit more than the fusion returned, and the
    # empty interaction is the distinct absent-stage case above.
    if admitted == 0 or admitted > len(fusion_hits):
        return _refused(REASON_PREFIX)
    prefix = fusion_hits[:admitted]
    # The stage hits must retain the same immutable fused-hit records
    # in the admitted fused prefix: the exact original hit objects of
    # the prefix, each once.
    seen = set()
    for hit in stage_hits:
        if type(hit) is not rrf.Hit or id(hit) in seen:
            return _refused(REASON_PREFIX)
        seen.add(id(hit))
    if seen != {id(hit) for hit in prefix}:
        return _refused(REASON_PREFIX)
    if stage_kind == ordering.KIND_RRF_ONLY:
        # The explicitly authorized RRF-only stage retains fused
        # order: positional identity with the admitted prefix.
        for stage_hit, prefix_hit in zip(stage_hits, prefix):
            if stage_hit is not prefix_hit:
                return _refused(REASON_PREFIX)
    return SelectedEvidenceResult(
        KIND_SELECTED, stage_kind, stage_reason, tuple(stage_hits[:count])
    )
