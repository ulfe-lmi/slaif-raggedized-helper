"""Focused hermetic evidence for the bounded result join
(PAR-012-BOUND-RESULT-ORDERING-A).

Exact deterministic fused identities (SHA-256 derived labels) plus the
ordinary wire parser: the typed request and response are produced by
rerank_wire decode_request / decode_response, never hand-built
carriers. One causal score-change check, one tied-run check, refusal
and allowed fallback from the same exact prefix, and the fallback
opened only by the explicit trusted operator policy. No public route,
model/device execution, actual operator profile or network effects.
"""
import dataclasses
import hashlib
import json

import pytest

from slaif_raggedized_helper import raw_rank_fusion as rrf
from slaif_raggedized_helper import rerank_result_ordering as rro
from slaif_raggedized_helper import rerank_wire as rw
from slaif_raggedized_helper.config import DegradationPolicy, DegradationStep

MODEL_FP = 'sha256:' + hashlib.sha256(b'bounded-result-ordering-model-identity').hexdigest()
TOKENIZER_FP = 'sha256:' + hashlib.sha256(b'bounded-result-ordering-tokenizer-identity').hexdigest()
OTHER_MODEL_FP = 'sha256:' + hashlib.sha256(b'other-model-identity').hexdigest()
QUERY = 'controlled-query'
FIXTURE_TEXTS = (QUERY, 'passage-a', 'passage-b', 'passage-c',
                 b'citation-original-chunk-A', b'citation-original-chunk-B',
                 b'citation-original-chunk-C')


def _hex(label, prefix='sha256:'):
    return prefix + hashlib.sha256(label.encode('utf-8')).hexdigest()


def _hit(label, ordinal, rank, dense, lexical):
    return rrf.Hit(ordinal, _hex('partition-' + label), _hex('chunk-' + label),
                   _hex('revision-' + label), _hex('representation-' + label, ''),
                   b'scope-bytes-' + label.encode('utf-8'),
                   b'citation-original-chunk-' + label.upper().encode('ascii'),
                   dense, lexical, 1.0 / (60 + rank), rank)


HIT_A = _hit('a', 1, 1, 1, 2)
HIT_B = _hit('b', 2, 2, 2, 1)
HIT_C = _hit('c', 3, 3, 3, None)
# The admitted fused prefix in fused rank order (1, 2, 3).
PREFIX = (HIT_A, HIT_B, HIT_C)
# Source-owned pair-ID correspondence; the pair-ID sort order
# (a-1, m-1, z-1) deliberately differs from the fused rank order so the
# tie control proves fused rank, not pair ID, decides ties.
ASSOCIATION = (('z-1', HIT_A), ('a-1', HIT_B), ('m-1', HIT_C))
PAIRS = (('z-1', 'passage-a'), ('a-1', 'passage-b'), ('m-1', 'passage-c'))


def _request_raw(request_id, pairs=PAIRS, model_fp=MODEL_FP):
    return json.dumps({'request_id': request_id, 'model_fingerprint': model_fp,
                       'tokenizer_fingerprint': TOKENIZER_FP, 'deadline_seconds': 30.0,
                       'pairs': [{'pair_id': pair_id, 'query': QUERY, 'passage': passage}
                                 for pair_id, passage in pairs]},
                      ensure_ascii=True, separators=(',', ':')).encode('utf-8')


def _response_raw(request_id, scores=None, reason=None, model_fp=MODEL_FP):
    if reason is None:
        return json.dumps({'request_id': request_id, 'status': 'executed',
                           'scores': scores, 'model_fingerprint': model_fp,
                           'queue_seconds': 0.5, 'compute_seconds': 1.25},
                          ensure_ascii=True, separators=(',', ':')).encode('utf-8')
    return json.dumps({'request_id': request_id, 'status': 'refused', 'reason': reason},
                      ensure_ascii=True, separators=(',', ':')).encode('utf-8')


REQUEST = rw.decode_request(_request_raw('req-1'))
POSITIVE_SCORES = {'z-1': 0.5, 'a-1': 0.1, 'm-1': 0.9}
EXECUTED_POSITIVE = rw.decode_response(_response_raw('req-1', POSITIVE_SCORES), REQUEST)
TRUSTED_POLICY = DegradationPolicy(
    enabled=True, allow=[DegradationStep(name=rro.RRF_ONLY_STEP)])


def _assert_content_free(error):
    message = str(error.value)
    for text in FIXTURE_TEXTS:
        if type(text) is bytes:
            text = text.decode('ascii')
        assert text not in message


def test_causal_score_change_reorders_and_preserves_original_hits():
    # Different finite success scores alter the rank order: the fused
    # order (a, b, c) becomes (c, a, b) by descending rerank score.
    result = rro.join_reranked_results(PREFIX, ASSOCIATION, REQUEST, EXECUTED_POSITIVE)
    assert type(result) is rro.OrderedRerankResult
    assert result.kind == rro.KIND_RERANKED
    assert [row.hit for row in result.hits] == [HIT_C, HIT_A, HIT_B]
    # Bound through the original immutable hit objects.
    assert result.hits[0].hit is HIT_C and result.hits[1].hit is HIT_A
    assert result.hits[2].hit is HIT_B
    assert [row.rerank_score for row in result.hits] == [0.9, 0.5, 0.1]
    assert [row.hit.rank for row in result.hits] == [3, 1, 2]
    # Original RRF scores, stage ranks, scope and citation bytes preserved.
    for row, hit in zip(result.hits, (HIT_C, HIT_A, HIT_B)):
        assert row.hit.score == hit.score
        assert (row.hit.dense_rank, row.hit.lexical_rank) == (hit.dense_rank,
                                                             hit.lexical_rank)
        assert row.hit.scope_bytes == hit.scope_bytes
        assert row.hit.original_chunk_bytes == hit.original_chunk_bytes
        assert (row.hit.ordinal, row.hit.partition_id, row.hit.chunk_id,
                row.hit.revision_id, row.hit.representation_id) == \
            (hit.ordinal, hit.partition_id, hit.chunk_id, hit.revision_id,
             hit.representation_id)
    # Actual observed worker identity and timings recorded.
    assert result.model_fingerprint == MODEL_FP
    assert (result.queue_seconds, result.compute_seconds) == (0.5, 1.25)


def test_tied_scores_preserve_original_fused_order_and_citation_bytes():
    # The same exact input; tied scores keep the original fused rank
    # order (a before b) although the pair-ID order would put a-1 first
    # only by coincidence of labels, not as the ordering rule.
    tied_scores = {'z-1': 0.5, 'a-1': 0.5, 'm-1': 0.25}
    executed = rw.decode_response(_response_raw('req-1', tied_scores), REQUEST)
    result = rro.join_reranked_results(PREFIX, ASSOCIATION, REQUEST, executed)
    assert type(result) is rro.OrderedRerankResult
    assert [row.hit for row in result.hits] == [HIT_A, HIT_B, HIT_C]
    assert result.hits[0].hit is HIT_A and result.hits[1].hit is HIT_B
    assert result.hits[2].hit is HIT_C
    assert [row.hit.rank for row in result.hits] == [1, 2, 3]
    assert [row.rerank_score for row in result.hits] == [0.5, 0.5, 0.25]
    # Citation bytes from the same exact input, in original fused order.
    assert [row.hit.original_chunk_bytes for row in result.hits] == [
        HIT_A.original_chunk_bytes, HIT_B.original_chunk_bytes,
        HIT_C.original_chunk_bytes]


def test_refused_association_and_identity_mismatches_before_any_result():
    controls = [
        (('z-1', HIT_A), ('a-1', HIT_B)),
        (('z-1', HIT_A), ('z-1', HIT_B), ('m-1', HIT_C)),
        (('z-1', HIT_A), ('a-1', HIT_A), ('m-1', HIT_C)),
        (('z-1', _hex('foreign-hit')), ('a-1', HIT_B), ('m-1', HIT_C)),
        (('z-1', HIT_A), ('a-1', HIT_B), ('m-1', _hit('x', 9, 3, 3, None))),
        (('z-1', HIT_B), ('a-1', HIT_A), ('m-1', HIT_C)),
    ]
    for association in controls:
        with pytest.raises(rro.ResultOrderingError) as error:
            rro.join_reranked_results(PREFIX, association, REQUEST, EXECUTED_POSITIVE)
        assert str(error.value) == 'association refused'
        _assert_content_free(error)
    # Foreign pair IDs against the exact request pair set, and a
    # repeated hit with an extra pair ID.
    for association, word in (
            ((('z-1', HIT_A), ('a-1', HIT_B), ('x-1', HIT_C)),
             'request identity mismatch'),
            ((('z-1', HIT_A), ('a-1', HIT_B), ('m-1', HIT_C), ('y-1', HIT_A)),
             'association refused')):
        with pytest.raises(rro.ResultOrderingError) as error:
            rro.join_reranked_results(PREFIX, association, REQUEST, EXECUTED_POSITIVE)
        assert str(error.value) == word
        _assert_content_free(error)
    # The same pair-ID set in a different wire order.
    reordered_request = rw.decode_request(
        _request_raw('req-1', pairs=PAIRS[1:2] + PAIRS[:1] + PAIRS[2:]))
    with pytest.raises(rro.ResultOrderingError) as error:
        rro.join_reranked_results(PREFIX, ASSOCIATION, reordered_request,
                                  EXECUTED_POSITIVE)
    assert str(error.value) == 'request identity mismatch'
    _assert_content_free(error)
    # A success reply typed for another exact request.
    other_request = rw.decode_request(_request_raw('req-2'))
    other_executed = rw.decode_response(
        _response_raw('req-2', POSITIVE_SCORES), other_request)
    with pytest.raises(rro.ResultOrderingError) as error:
        rro.join_reranked_results(PREFIX, ASSOCIATION, REQUEST, other_executed)
    assert str(error.value) == 'request identity mismatch'
    # A success reply whose score map binds another request's pair IDs
    # under the same request identity (the ordinary parser admitted the
    # reply for its own request).
    foreign_request = rw.decode_request(
        _request_raw('req-1', pairs=(('q-1', 'passage-x'), ('q-2', 'passage-y'))))
    foreign_executed = rw.decode_response(
        _response_raw('req-1', {'q-1': 0.7, 'q-2': 0.3}), foreign_request)
    with pytest.raises(rro.ResultOrderingError) as error:
        rro.join_reranked_results(PREFIX, ASSOCIATION, REQUEST, foreign_executed)
    assert str(error.value) == 'score result mismatch'
    _assert_content_free(error)


def test_malformed_prefix_and_policy_type_refusals_are_content_free():
    # Structural prefix refusals, all before any result.
    for bad in (
            (HIT_B, HIT_A, HIT_C),
            (HIT_A, dataclasses.replace(HIT_B, rank=1)),
            (HIT_A, dataclasses.replace(HIT_B, ordinal=1)),
            (HIT_A, dataclasses.replace(HIT_B, score=float('inf'))),
            (HIT_A, dataclasses.replace(HIT_B, chunk_id='not-hex')),
            (HIT_A, dataclasses.replace(HIT_B, dense_rank=61)),
            (HIT_A, 'not-a-hit'),
    ):
        with pytest.raises(rro.ResultOrderingError) as error:
            rro.join_reranked_results(bad, ASSOCIATION, REQUEST, EXECUTED_POSITIVE)
        assert str(error.value) == 'prefix refused'
        _assert_content_free(error)
    # A non-policy value never opens the fallback.
    refusal = rw.decode_response(_response_raw('req-1', reason='reranker unavailable'),
                                 REQUEST)
    for policy in ('rrf-only', {'enabled': True}, DegradationStep(name=rro.RRF_ONLY_STEP)):
        with pytest.raises(rro.ResultOrderingError) as error:
            rro.join_reranked_results(PREFIX, ASSOCIATION, REQUEST, refusal, policy)
        assert str(error.value) == 'degradation not permitted'
        _assert_content_free(error)
    # A non-typed response value is refused before any result.
    with pytest.raises(rro.ResultOrderingError) as error:
        rro.join_reranked_results(PREFIX, ASSOCIATION, REQUEST, 'executed')
    assert str(error.value) == 'response refused'


def test_invalid_nominal_success_carrier_never_becomes_a_result():
    # The join rechecks the nominal success carrier: finite
    # nonnegative float timings and finite nonboolean score values, so
    # an invalid typed value never turns into a result.
    bad_scores = (
        {'z-1': float('inf'), 'a-1': 0.1, 'm-1': 0.9},
        {'z-1': float('nan'), 'a-1': 0.1, 'm-1': 0.9},
        {'z-1': True, 'a-1': 0.1, 'm-1': 0.9},
        {'z-1': 'high', 'a-1': 0.1, 'm-1': 0.9},
    )
    for scores in bad_scores:
        carrier = rw.RerankWireExecuted('req-1', scores, MODEL_FP, 0.5, 1.25)
        with pytest.raises(rro.ResultOrderingError) as error:
            rro.join_reranked_results(PREFIX, ASSOCIATION, REQUEST, carrier)
        assert str(error.value) == 'response refused'
        _assert_content_free(error)
    bad_timings = (
        (float('nan'), 1.25),
        (0.5, float('-inf')),
        (0.5, -1.25),
        (1, 1.25),
        ('0.5', 1.25),
    )
    for queue, compute in bad_timings:
        carrier = rw.RerankWireExecuted('req-1', POSITIVE_SCORES, MODEL_FP,
                                        queue, compute)
        with pytest.raises(rro.ResultOrderingError) as error:
            rro.join_reranked_results(PREFIX, ASSOCIATION, REQUEST, carrier)
        assert str(error.value) == 'response refused'
        _assert_content_free(error)


def test_allowed_fallback_for_typed_unavailable_outcomes_from_same_prefix():
    # A reordered prefix is never a canonical RRF-only output.
    with pytest.raises(rro.ResultOrderingError) as error:
        rro.join_reranked_results((HIT_B, HIT_A, HIT_C), ASSOCIATION, REQUEST,
                                  rw.decode_response(
                                      _response_raw('req-1',
                                                    reason='reranker unavailable'),
                                      REQUEST), TRUSTED_POLICY)
    assert str(error.value) == 'prefix refused'
    _assert_content_free(error)
    for reason in ('reranker unavailable', 'deadline exceeded'):
        refusal = rw.decode_response(_response_raw('req-1', reason=reason), REQUEST)
        result = rro.join_reranked_results(PREFIX, ASSOCIATION, REQUEST, refusal,
                                           TRUSTED_POLICY)
        assert type(result) is rro.RrfOnlyResult
        assert result.kind == rro.KIND_RRF_ONLY
        assert result.reason == reason
        # The admitted fused prefix and all original evidence preserved.
        assert result.hits is PREFIX
        assert [row.original_chunk_bytes for row in result.hits] == [
            HIT_A.original_chunk_bytes, HIT_B.original_chunk_bytes,
            HIT_C.original_chunk_bytes]
        # No manufactured rerank scores or timings exist on the result.
        assert [field.name for field in dataclasses.fields(result)] == \
            ['kind', 'hits', 'reason']


def test_fallback_opens_only_by_explicit_trusted_policy():
    refusal = rw.decode_response(_response_raw('req-1', reason='reranker unavailable'),
                                 REQUEST)
    for policy in (None,
                   DegradationPolicy(enabled=False,
                                     allow=[DegradationStep(name=rro.RRF_ONLY_STEP)]),
                   DegradationPolicy(enabled=True,
                                     allow=[DegradationStep(name='other-step')])):
        with pytest.raises(rro.ResultOrderingError) as error:
            rro.join_reranked_results(PREFIX, ASSOCIATION, REQUEST, refusal, policy)
        assert str(error.value) == 'degradation not permitted'
        _assert_content_free(error)
    # The unready worker status and the pair budget failure never open
    # the fallback, even under the explicit trusted policy.
    for reason in ('model not warmed', 'pair budget exceeded'):
        other = rw.decode_response(_response_raw('req-1', reason=reason), REQUEST)
        with pytest.raises(rro.ResultOrderingError) as error:
            rro.join_reranked_results(PREFIX, ASSOCIATION, REQUEST, other,
                                      TRUSTED_POLICY)
        assert str(error.value) == 'refusal not rrf-eligible'
        _assert_content_free(error)
    # A refusal typed for another request fails before any fallback.
    other_request = rw.decode_request(_request_raw('req-2'))
    other_refusal = rw.decode_response(
        _response_raw('req-2', reason='reranker unavailable'), other_request)
    with pytest.raises(rro.ResultOrderingError) as error:
        rro.join_reranked_results(PREFIX, ASSOCIATION, REQUEST, other_refusal,
                                  TRUSTED_POLICY)
    assert str(error.value) == 'request identity mismatch'


def test_malformed_replies_stay_outside_the_join():
    # The ordinary wire parser refuses malformed replies before the join
    # can yield any result, so no RRF-only result exists for them.
    with pytest.raises(rw.RerankWireError):
        rw.decode_response(b'{"request_id": "req-1", "status": "unknown"}', REQUEST)
    with pytest.raises(rw.RerankWireError):
        rw.decode_response(_response_raw('req-1', reason='not a terminal reason'),
                           REQUEST)
    with pytest.raises(rw.RerankWireError):
        rw.decode_response(_response_raw('req-9', POSITIVE_SCORES), REQUEST)
    # A wrong observed model is refused by the parser against the exact
    # requested model; the join additionally refuses a typed reply for
    # another request identity.
    with pytest.raises(rw.RerankWireError):
        rw.decode_response(_response_raw('req-1', POSITIVE_SCORES, model_fp=OTHER_MODEL_FP),
                           REQUEST)
