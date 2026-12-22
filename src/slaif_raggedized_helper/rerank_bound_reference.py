"""Bounded local reference over admitted native pairs; no model execution.

Composes the reviewed native pair admission (rerank_pair_admission) and the
qualified wire success decoder (rerank_wire decode_response over the
id-only value-digest view and the existing schema bind_rerank_scores) on
exact counted values: the score correspondence round-trips the admitted
wire request, so the wire request, model and score correspondence is
exercised in the composed witness. The owned scorer is a
fixed deterministic local function that receives the exact admitted query
and passage values in order and maps each pair to exactly one finite
score from a documented projection of the exact query text and the
observed count identity; the projection is intentionally not
passage-dependent, so equal-count pairs under one query tie by documented
structure, while the scorer call still receives both exact values. There
is no production fallback and no CPU model loader; architecture 23.7
places this at the synthetic-data layer, so no model-execution or
metric-qualification claim is made.

The reference preserves model, definition, execution and input identity:
the declared fixture model identity, the pinned tokenizer definition
fingerprint, the declared execution, and per pair the exact query/passage
value digests with the full observed Count. The deterministic fixture
scoring origin is marked on the result; independently supplied comparison
vectors keep their actual evidence origin in the test evidence and enter
the fixed analyzer as SUPPLIED_UNVERIFIED declarations.

The parity witness is the existing fixed analyzer
(qualification.rerank_parity.analyze_rerank_parity) over declared supplied
scores; this module only assembles the strict input and never performs
metric arithmetic itself.
"""
from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass

from . import native_tokenizers as native
from .rerank_pair_admission import admit_pairs, definition_fingerprint
from .rerank_wire import (
    RerankWirePair,
    RerankWireRequest,
    decode_response,
)

# Declared fixture model identity (declarations, not verified artifacts).
MODEL = 'controlled fixture'
CHECKPOINT = 'synthetic'
TOKENIZER_LABEL = 'fixture'
# Declared execution for the parity witness; SUPPLIED_UNVERIFIED is the only
# provenance the fixed analyzer admits.
DEVICE = 'cpu'
PRECISION = 'fp32'
PROVENANCE = 'SUPPLIED_UNVERIFIED'
# Actual evidence origins.
SCORING_ORIGIN = 'DETERMINISTIC_FIXTURE_SCORING'
SUPPLIED_VECTOR_ORIGIN = 'INDEPENDENTLY_SUPPLIED_COMPARISON_VECTORS'
SCORING_KIND = 'bounded-reference-synthetic-score-v1'


class BoundReferenceError(ValueError):
    """Content-safe refusal; never includes source content or private paths."""


def synthetic_score(query, passage, count) -> float:
    """Fixed deterministic fixture score over a documented projection.

    The scorer receives the exact admitted query and passage values in
    order. The projection is the exact query text, the observed count, and
    the count's artifact, mode and serialization identity. It is
    intentionally not passage-dependent: two admitted pairs under one
    query with equal observed counts score identically (a documented tie
    structure), while the full pair input identity is preserved by the
    caller's result. The result is always finite and in [0, 1).
    """
    if (type(query) is not str or type(passage) is not str
            or type(count) is not native.Count):
        raise BoundReferenceError('synthetic scorer refused')
    body = '\n'.join((SCORING_KIND, query, str(count.count), count.artifact_sha256,
                      count.mode, count.serialization))
    try:
        body.encode('utf-8')
        passage.encode('utf-8')
    except UnicodeEncodeError:
        raise BoundReferenceError('synthetic scorer refused') from None
    digest = hashlib.sha256(body.encode('utf-8')).hexdigest()
    return int(digest[:16], 16) / 2 ** 64


@dataclass(frozen=True)
class BoundPairScore:
    """One scored admitted pair: IDs, value digests, counted inputs, score."""

    pair_id: str
    query_id: str
    passage_id: str
    query: str
    passage: str
    count: native.Count
    score: float


@dataclass(frozen=True)
class BoundReference:
    """One bounded reference: admitted pairs in order, exactly one finite
    score each, with model, definition, execution and input identity."""

    definition_fingerprint: str
    model: str
    checkpoint: str
    tokenizer: str
    device: str
    precision: str
    provenance: str
    scoring_origin: str
    limit: int
    pairs: tuple[BoundPairScore, ...]


def _model_fingerprint() -> str:
    body = {'version': 1, 'kind': 'bounded-reference-model-identity',
            'model': MODEL, 'checkpoint': CHECKPOINT, 'tokenizer': TOKENIZER_LABEL}
    raw = json.dumps(body, ensure_ascii=True, sort_keys=True,
                     separators=(',', ':')).encode('utf-8')
    return 'sha256:' + hashlib.sha256(raw).hexdigest()


def score_admitted_pairs(definition, runtime, limit, pairs):
    """Admit an ordered pair sequence at the real native boundary and score it.

    Returns a BoundReference with exactly one finite score per admitted pair
    in pair order, bound through the wire result binding. The donor's typed
    PairBudgetExceeded / PairValidationError propagate before any score
    result; the owned native session is closed on every exit path.
    """
    admitted = admit_pairs(definition, runtime, limit, pairs)
    wire_pairs = []
    scores = {}
    for entry in admitted:
        scores[entry.pair_id] = synthetic_score(entry.query, entry.passage,
                                                entry.count)
        wire_pairs.append(RerankWirePair(entry.pair_id, entry.query, entry.passage))
    request = RerankWireRequest('bounded-reference', _model_fingerprint(),
                                'sha256:' + definition_fingerprint(definition), 1.0,
                                tuple(wire_pairs))
    response = json.dumps({'request_id': request.request_id, 'status': 'executed',
                           'scores': {pair.pair_id: scores[pair.pair_id]
                                      for pair in wire_pairs},
                           'model_fingerprint': request.model_fingerprint,
                           'queue_seconds': 0.0, 'compute_seconds': 0.0},
                          ensure_ascii=True, separators=(',', ':')).encode('utf-8')
    executed = decode_response(response, request)
    if set(executed.scores) != set(scores):
        raise BoundReferenceError('reference scores do not bind exactly')
    entries = []
    for entry in admitted:
        entries.append(BoundPairScore(entry.pair_id,
                                      hashlib.sha256(entry.query.encode('utf-8')).hexdigest(),
                                      hashlib.sha256(entry.passage.encode('utf-8')).hexdigest(),
                                      entry.query, entry.passage, entry.count,
                                      executed.scores[entry.pair_id]))
    return BoundReference(definition_fingerprint(definition), MODEL, CHECKPOINT,
                          TOKENIZER_LABEL, DEVICE, PRECISION, PROVENANCE,
                          SCORING_ORIGIN, limit, tuple(entries))


def reference_parity_input(reference, candidate_scores, criteria):
    """Strict parity input: reference scores against supplied candidate scores.

    ``candidate_scores`` must map exactly the reference pair IDs to finite
    non-boolean numbers; otherwise a content-safe refusal is raised and the
    recorded comparison declarations remain untouched. The mapping is for
    the existing fixed analyzer, which owns all metric arithmetic.
    """
    try:
        if type(reference) is not BoundReference:
            raise ValueError
        expected = {entry.pair_id for entry in reference.pairs}
        if (type(candidate_scores) is not dict or set(candidate_scores) != expected
                or any(type(value) is bool or type(value) not in (int, float)
                       or not math.isfinite(value)
                       for value in candidate_scores.values())):
            raise ValueError
        if type(criteria) is not dict:
            raise ValueError
        # The real native definition fingerprint binds into the existing
        # parity Definition declaration as its tokenizer identity.
        definition = {'model': reference.model, 'checkpoint': reference.checkpoint,
                      'tokenizer': reference.definition_fingerprint,
                      'pair_budget': reference.limit}
        execution = {'device': reference.device, 'precision': reference.precision,
                     'provenance': reference.provenance}
        reference_pairs = [{'pair_id': entry.pair_id, 'query_id': entry.query_id,
                            'passage_id': entry.passage_id, 'query_digest': entry.query_id,
                            'passage_digest': entry.passage_id, 'score': entry.score}
                           for entry in reference.pairs]
        by_id = {entry.pair_id: entry for entry in reference.pairs}
        candidate_pairs = [{'pair_id': pair_id, 'query_id': by_id[pair_id].query_id,
                            'passage_id': by_id[pair_id].passage_id,
                            'query_digest': by_id[pair_id].query_id,
                            'passage_digest': by_id[pair_id].passage_id,
                            'score': candidate_scores[pair_id]}
                           for pair_id in sorted(by_id)]
        return {'version': 1,
                'reference': {'definition': definition, 'execution': execution,
                              'pairs': reference_pairs},
                'candidate': {'definition': definition, 'execution': execution,
                              'pairs': candidate_pairs},
                'criteria': criteria}
    except BoundReferenceError:
        raise
    except Exception:
        raise BoundReferenceError('reference parity declaration refused') from None
