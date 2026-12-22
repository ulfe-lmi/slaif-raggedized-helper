"""Bounded private rerank candidate projection over one retained fused query.

The projection is a content-bearing, value-verified view of the existing
fused candidates of one retained enriched pinned query: it keeps each
candidate's existing ordinal, full fused identity, stage ranks, fused rank
and finite fused score, the exact rendered passage, and the canonical
original chunk, source and scope bytes, under one versioned projection
identity.  It grants no query authority, no model execution, no transport
and no scoring effect; it only bounds the candidate copy and the retained
bytes a later dispatcher may consume.
"""

from dataclasses import dataclass
import hashlib
import json
import math
import re

PROJECTION_VERSION = 1
PROJECTION_KIND = "retained-rerank-candidate-projection-v1"
MAX_PAIR_CAP = 60
DEFAULT_PAIR_CAP = 40
MAX_QUESTION_CHARS = 8192
MAX_QUESTION_BYTES = 32768
MAX_CANDIDATE_BYTES = 256 * 1024
MAX_RETAINED_BYTES = 4 * 1024 * 1024


class ProjectionError(ValueError):
    """Content-free projection refusal."""


@dataclass(frozen=True, slots=True)
class RerankCandidate:
    ordinal: int
    partition_id: str
    chunk_id: str
    revision_id: str
    representation_id: str
    dense_rank: int | None
    lexical_rank: int | None
    fused_rank: int
    fused_score: float
    rendered_bytes: bytes
    chunk_bytes: bytes
    source_bytes: bytes
    scope_bytes: bytes

    def retained_bytes(self):
        return (
            len(self.rendered_bytes)
            + len(self.chunk_bytes)
            + len(self.source_bytes)
            + len(self.scope_bytes)
        )


@dataclass(frozen=True, slots=True)
class RerankCandidateProjection:
    question: str
    question_sha256: str
    snapshot_id: str
    generation: int
    catalog_id: str
    query_id: str
    policy_epoch: str
    authority_sha256: str
    pair_cap: int
    candidates: tuple[RerankCandidate, ...]
    projection_id: str

    def retained_bytes(self):
        return sum(candidate.retained_bytes() for candidate in self.candidates)


def _check(condition):
    if not condition:
        raise ProjectionError


def _hex(value, prefix=""):
    return (
        type(value) is str and re.fullmatch(re.escape(prefix) + r"[0-9a-f]{64}", value) is not None
    )


def _rank(value):
    return value is None or (type(value) is int and value >= 1)


def order_key(candidate):
    """The existing fused total order; the projection never rewrites it."""
    return (
        -candidate.fused_score,
        candidate.chunk_id,
        candidate.revision_id,
        candidate.representation_id,
    )


def _canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def assemble(question, question_sha256, snapshot_id, generation, catalog_id, query_id,
             policy_epoch, authority_sha256, candidates, pair_cap):
    """Assemble one bounded versioned projection; content-free refusal otherwise."""
    try:
        return _assemble(question, question_sha256, snapshot_id, generation, catalog_id,
                         query_id, policy_epoch, authority_sha256, candidates, pair_cap)
    except ProjectionError:
        raise
    except Exception:
        raise ProjectionError("projection refused") from None


def _assemble(question, question_sha256, snapshot_id, generation, catalog_id,
              query_id, policy_epoch, authority_sha256, candidates, pair_cap):
    _check(type(question) is str and 1 <= len(question) <= MAX_QUESTION_CHARS)
    encoded = question.encode("utf-8")
    _check(1 <= len(encoded) <= MAX_QUESTION_BYTES)
    _check(_hex(question_sha256) and hashlib.sha256(encoded).hexdigest() == question_sha256)
    _check(_hex(snapshot_id, "sha256:"))
    _check(type(generation) is int and generation >= 1)
    _check(_hex(catalog_id, "sha256:") and _hex(query_id))
    _check(_hex(policy_epoch) and _hex(authority_sha256))
    _check(type(pair_cap) is int and 1 <= pair_cap <= MAX_PAIR_CAP)
    _check(type(candidates) is tuple and len(candidates) <= pair_cap)
    ordinals = set()
    total = 0
    for candidate in candidates:
        _check(type(candidate) is RerankCandidate)
        _check(type(candidate.ordinal) is int and candidate.ordinal >= 0)
        _check(candidate.ordinal not in ordinals)
        ordinals.add(candidate.ordinal)
        _check(_hex(candidate.partition_id, "sha256:") and _hex(candidate.chunk_id, "sha256:")
               and _hex(candidate.revision_id, "sha256:") and _hex(candidate.representation_id))
        _check(_rank(candidate.dense_rank) and _rank(candidate.lexical_rank))
        _check(type(candidate.fused_rank) is int and candidate.fused_rank >= 1)
        _check(type(candidate.fused_score) is float and math.isfinite(candidate.fused_score)
               and candidate.fused_score > 0)
        for data in (candidate.rendered_bytes, candidate.chunk_bytes,
                     candidate.source_bytes, candidate.scope_bytes):
            _check(type(data) is bytes and len(data) <= MAX_CANDIDATE_BYTES)
        total += candidate.retained_bytes()
    _check(total <= MAX_RETAINED_BYTES)
    # The candidates arrive in the existing fused order; the canonical
    # total order is verified, never rewritten.
    _check(all(order_key(a) < order_key(b) for a, b in zip(candidates, candidates[1:])))
    for position, candidate in enumerate(candidates, 1):
        _check(candidate.fused_rank == position)
    identity = {
        "kind": PROJECTION_KIND,
        "version": PROJECTION_VERSION,
        "question_sha256": question_sha256,
        "snapshot_id": snapshot_id,
        "generation": generation,
        "catalog_id": catalog_id,
        "query_id": query_id,
        "policy_epoch": policy_epoch,
        "authority_sha256": authority_sha256,
        "pair_cap": pair_cap,
        "candidates": [
            {
                "ordinal": candidate.ordinal,
                "partition_id": candidate.partition_id,
                "chunk_id": candidate.chunk_id,
                "revision_id": candidate.revision_id,
                "representation_id": candidate.representation_id,
                "dense_rank": candidate.dense_rank,
                "lexical_rank": candidate.lexical_rank,
                "fused_rank": candidate.fused_rank,
                "fused_score": candidate.fused_score,
                "rendered_sha256": "sha256:" + hashlib.sha256(candidate.rendered_bytes).hexdigest(),
                "chunk_sha256": "sha256:" + hashlib.sha256(candidate.chunk_bytes).hexdigest(),
                "source_sha256": "sha256:" + hashlib.sha256(candidate.source_bytes).hexdigest(),
                "scope_sha256": "sha256:" + hashlib.sha256(candidate.scope_bytes).hexdigest(),
            }
            for candidate in candidates
        ],
    }
    projection_id = "sha256:" + hashlib.sha256(_canonical(identity)).hexdigest()
    return RerankCandidateProjection(
        question, question_sha256, snapshot_id, generation, catalog_id, query_id,
        policy_epoch, authority_sha256, pair_cap, tuple(candidates), projection_id,
    )
