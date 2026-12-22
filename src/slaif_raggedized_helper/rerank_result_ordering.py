"""Pure private rerank result join over the admitted fused prefix.

Joins an already-admitted fused prefix (raw_rank_fusion hit objects),
the exact admitted wire request (rerank_wire) and a typed wire response
into one ordered per-request result. The join is pure: it owns no
transport, request or response bytes, projection materialization or
live runtime; the normal route supplies the source-owned pair-ID
correspondence, the current operator degradation policy and the
reviewed private worker exchange. The existing fusion and ID-only
schema interfaces are preserved: fused hits stay the original
immutable objects and success scores bind through the existing exact
1:1 ID-only binding.

Success records one finite rerank score per fused hit, preserves the
original row identity, RRF score, stage ranks, scope and citation
bytes through the original hit objects, sorts by descending finite
rerank score with ties in original fused rank order, and records the
actual observed worker identity and timings.

The prefix must already be the admitted fused prefix in exact fused
rank order: each hit carries the one-based prefix position as its
fused rank, so a reordered prefix is refused. The source-owned
pair-ID correspondence is positionally aligned: each association entry
binds its pair ID to the hit at the same position through the original
immutable hit object, so an association swapping two exact original
hit objects is refused, and the request's pair ID sequence must equal
that association sequence exactly. The nominal success carrier is
rechecked before any result: finite nonnegative float timings and
finite nonboolean score values, so the join never turns an invalid
typed value into a result.

Terminal unavailable outcomes (reranker unavailable, deadline
exceeded) fail by default; the existing explicit operator
degradation policy may name the fixed RRF-only step, which yields a
distinct labeled result preserving the admitted fused prefix and all
original evidence, carrying no manufactured rerank scores or
timings. A malformed reply, model/ID mismatch, pair budget failure or
policy or source refusal yields no RRF-only result, and the unready
worker status stays separate from this per-request result. The final
normal composition additionally verifies the current reader policy at
dispatch and release; that verification is outside this join.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass

from . import raw_rank_fusion as rrf
from . import rerank_wire as rw
from .config import DegradationPolicy
from .schema import RerankBindingError, RerankResult, bind_rerank_scores

# Fixed degradation step name the existing explicit operator policy
# must name to open the RRF-only fallback.
RRF_ONLY_STEP = 'rrf-only'
KIND_RERANKED = 'RERANKED'
KIND_RRF_ONLY = 'RRF_ONLY'
# Terminal refusal reasons eligible for the labeled RRF-only result.
_RRF_ELIGIBLE_REASONS = frozenset({'reranker unavailable', 'deadline exceeded'})
# Same pair ceiling as the wire request contract.
_MAX_PREFIX = 512
# The fusion's per-modality entry ceiling.
_MAX_STAGE_RANK = 60
_HEX64 = re.compile(r'[0-9a-f]{64}\Z')


class ResultOrderingError(ValueError):
    """Fixed-word content-free refusal; carries no source content."""


@dataclass(frozen=True)
class OrderedHit:
    """One joined result row: the original immutable fused hit plus its
    one finite rerank score."""

    hit: rrf.Hit
    rerank_score: float


@dataclass(frozen=True)
class OrderedRerankResult:
    """Labeled RERANKED per-request result: one finite rerank score per
    admitted fused hit, sorted by descending finite rerank score with
    ties in original fused rank order, recording the actual observed
    worker identity and timings."""

    kind: str
    hits: tuple[OrderedHit, ...]
    model_fingerprint: str
    queue_seconds: float
    compute_seconds: float


@dataclass(frozen=True)
class RrfOnlyResult:
    """Labeled RRF_ONLY per-request result for a typed unavailable
    outcome under the explicit operator policy: the admitted fused
    prefix and all original evidence preserved, with no manufactured
    rerank scores or timings."""

    kind: str
    hits: tuple[rrf.Hit, ...]
    reason: str


def _sha_id(value, with_prefix):
    if type(value) is not str:
        return False
    if with_prefix:
        return value.startswith('sha256:') and _HEX64.fullmatch(value[7:]) is not None
    return _HEX64.fullmatch(value) is not None


def _nonnegative_int(value):
    return type(value) is int and type(value) is not bool and value >= 0


def _validate_prefix(prefix):
    if type(prefix) is not tuple or not 1 <= len(prefix) <= _MAX_PREFIX:
        raise ResultOrderingError('prefix refused')
    ordinals = set()
    for position, hit in enumerate(prefix, 1):
        if type(hit) is not rrf.Hit:
            raise ResultOrderingError('prefix refused')
        if (not _nonnegative_int(hit.ordinal) or hit.ordinal in ordinals
                or hit.ordinal > 4095):
            raise ResultOrderingError('prefix refused')
        # Exact one-based prefix position: a reordered prefix is refused.
        if not _nonnegative_int(hit.rank) or hit.rank != position:
            raise ResultOrderingError('prefix refused')
        for stage in (hit.dense_rank, hit.lexical_rank):
            if (stage is not None and (not _nonnegative_int(stage)
                                       or not 1 <= stage <= _MAX_STAGE_RANK)):
                raise ResultOrderingError('prefix refused')
        if (type(hit.score) is bool or type(hit.score) not in (int, float)
                or not math.isfinite(hit.score) or hit.score <= 0):
            raise ResultOrderingError('prefix refused')
        if (not _sha_id(hit.partition_id, True) or not _sha_id(hit.chunk_id, True)
                or not _sha_id(hit.revision_id, True)
                or not _sha_id(hit.representation_id, False)):
            raise ResultOrderingError('prefix refused')
        if type(hit.scope_bytes) is not bytes or type(hit.original_chunk_bytes) is not bytes:
            raise ResultOrderingError('prefix refused')
        ordinals.add(hit.ordinal)


def _validate_association(prefix, association):
    """Require the unique pair-ID association for each selected exact
    fused hit, positionally aligned: each entry binds its pair ID to
    the hit at the same position through the original immutable hit
    object. Returns the association pair-ID sequence."""
    if type(association) is not tuple or len(association) != len(prefix):
        raise ResultOrderingError('association refused')
    pair_ids = set()
    sequence = []
    for position, item in enumerate(association):
        if type(item) is not tuple or len(item) != 2:
            raise ResultOrderingError('association refused')
        pair_id, hit = item
        if type(pair_id) is not str or not 1 <= len(pair_id) <= 128:
            raise ResultOrderingError('association refused')
        if pair_id in pair_ids:
            raise ResultOrderingError('association refused')
        if hit is not prefix[position]:
            raise ResultOrderingError('association refused')
        pair_ids.add(pair_id)
        sequence.append(pair_id)
    return tuple(sequence)


def _rrf_only_allowed(policy):
    return (type(policy) is DegradationPolicy and policy.enabled is True
            and RRF_ONLY_STEP in [step.name for step in policy.allow])


def join_reranked_results(prefix, association, request, response, policy=None):
    """Join the admitted fused prefix with the exact wire request and a
    typed response into one ordered per-request result.

    ``prefix`` is the admitted fused prefix (original immutable fused
    hit objects, each carrying its one-based prefix position as fused
    rank); ``association`` is the source-owned unique pair-ID
    correspondence for each selected hit, positionally aligned to the
    prefix; ``request`` is the exact admitted wire request whose pair
    ID sequence equals the association sequence; ``response`` is the
    typed wire success or terminal refusal produced by the ordinary
    wire parser; ``policy`` is the existing operator degradation
    policy and opens the RRF-only fallback only when it explicitly
    names :data:`RRF_ONLY_STEP`.

    Returns :class:`OrderedRerankResult` for a success response whose
    finite scores bind exactly the association through the existing
    ID-only binding, or :class:`RrfOnlyResult` for a typed
    unavailable refusal under the explicit policy. Raises the
    fixed-word :class:`ResultOrderingError` (prefix refused,
    association refused, request identity mismatch, score result
    mismatch, degradation not permitted, refusal not rrf-eligible,
    response refused) before any result is produced; the message
    never carries source content.
    """
    _validate_prefix(prefix)
    pair_ids = _validate_association(prefix, association)
    if (type(request) is not rw.RerankWireRequest
            or tuple(request.pair_ids) != pair_ids):
        raise ResultOrderingError('request identity mismatch')
    if type(response) is rw.RerankWireExecuted:
        if (response.request_id != request.request_id
                or response.model_fingerprint != request.model_fingerprint):
            raise ResultOrderingError('request identity mismatch')
        # The nominal success carrier is rechecked before any result:
        # finite nonnegative float timings and finite nonboolean scores.
        for timing in (response.queue_seconds, response.compute_seconds):
            if (type(timing) is not float or not math.isfinite(timing)
                    or timing < 0):
                raise ResultOrderingError('response refused')
        for score in response.scores.values():
            if (type(score) is bool or type(score) not in (int, float)
                    or not math.isfinite(score)):
                raise ResultOrderingError('response refused')
        try:
            bind_rerank_scores(request.id_only(),
                               RerankResult(scores=dict(response.scores)))
        except (RerankBindingError, ValueError):
            raise ResultOrderingError('score result mismatch') from None
        scores = dict(response.scores)
        rows = [OrderedHit(hit, scores[pair_id]) for pair_id, hit in association]
        rows.sort(key=lambda row: (-row.rerank_score, row.hit.rank))
        return OrderedRerankResult(KIND_RERANKED, tuple(rows),
                                   response.model_fingerprint, response.queue_seconds,
                                   response.compute_seconds)
    if type(response) is rw.RerankWireRefusal:
        if response.request_id != request.request_id:
            raise ResultOrderingError('request identity mismatch')
        if response.reason in _RRF_ELIGIBLE_REASONS:
            if _rrf_only_allowed(policy):
                return RrfOnlyResult(KIND_RRF_ONLY, prefix, response.reason)
            raise ResultOrderingError('degradation not permitted')
        raise ResultOrderingError('refusal not rrf-eligible')
    raise ResultOrderingError('response refused')
