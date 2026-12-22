"""Integration evidence for the bounded reference (PAR-012-BOUND-REFERENCE-A).

Fixture identity (independent pinned native fixture):
- tests/unit/test_native_tokenizers.py make_native artifact 'a' — WordLevel
  vocabulary [UNK]/[CLS]/[SEP]/hello/café/世界, pair template
  '[CLS] $A [SEP] $B:1 [SEP]:1', deterministic bytes SHA-256
  1432b17ab7e9e4214568327a62acb0004515b6d23d920c3c8ed1150041f2ee32
  (1827 bytes), model_revision 'synthetic-revision', preprocessing
  'identity', backend 0.21.4, role reranker_pair.
- Approved native test bindings from /dev/shm/oap-011-focus-runtime.sh,
  verified against the indexed exact fixture evidence (runtime fields of
  audit/contextualization-order-preparation/
  Root-012-prospective-exact-native-pair-reference.json):
  SLAIF_NATIVE_TEST_ROOT
  /home/janezp/.local/share/uv/python/cpython-3.12.15-linux-x86_64-gnu
  (bin/python3.12, CPython 3.12.15), SLAIF_NATIVE_TEST_PYTHON=python3.12,
  SLAIF_NATIVE_TEST_PACKAGES
  /home/janezp/.oap-dev/native-test-backend-20261111/packages
  (tokenizers 0.21.4, engine-only).

Supplied comparison vectors (INDEPENDENTLY_SUPPLIED_COMPARISON_VECTORS),
embedded unchanged with this actual evidence origin:
  audit/contextualization-order-preparation/
  Root-012-prospective-exact-supplied-parity-oracle.json
  (bytes 13584, sha256
  a5cdae48312c93ff01ecff4f0bfc04fc995a858ee43b32e876fb3ab4337154eb):
  observations tight_control, score_delta, overlap_control, top_swap.

All synthetic and offline: no model, GPU, network, download, CPU model
loader or installed-resource change. The controlled scoring witness is
explicitly synthetic; the real native counts and the independently
supplied expectation tables are preserved.
"""
import hashlib
import inspect
import json
import math
import sys
from pathlib import Path

from dataclasses import asdict

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'unit'))

from test_native_tokenizers import make_native  # noqa: E402

from slaif_raggedized_helper import native_tokenizers as native  # noqa: E402
from slaif_raggedized_helper import rerank_bound_reference as rbr  # noqa: E402
from slaif_raggedized_helper import rerank_pair_admission as rpa  # noqa: E402
from slaif_raggedized_helper import rerank_wire as rw  # noqa: E402
from slaif_raggedized_helper.qualification.rerank_parity import (  # noqa: E402
    ParityError,
    analyze_rerank_parity,
)
from slaif_raggedized_helper.schema import fingerprint  # noqa: E402

ARTIFACT_SHA = '1432b17ab7e9e4214568327a62acb0004515b6d23d920c3c8ed1150041f2ee32'
SERIALIZATION = 'utf8-json-v1;no-truncation;no-padding;special-tokens'
DIGEST_ONE_OVER = '7d4eb892a53b8e84108010a99df946853d56f7d0c1cdd2ecfe0174c2bc1338e4'
DIGEST_OTHER = 'e0a1b8a93401148bfa0b49cc7c4f323f8affd5c37e4a1b3b2ae7120e82ec5f2c'

PAIRS = (('p1', 'hello', 'café 世界'),
         ('p2', 'hello', 'hello 世界'),
         ('p3', 'café', '世界'),
         ('p4', 'café', 'hello'))
EXPECTED_COUNTS = (6, 6, 5, 5)


def input_digest(query, passage):
    return hashlib.sha256(json.dumps([query, passage], ensure_ascii=True,
                                     separators=(',', ':')).encode('utf-8')).hexdigest()


def expected_score(query, count_value):
    # Independent implementation of the documented fixed scorer projection.
    body = '\n'.join(('bounded-reference-synthetic-score-v1', query, str(count_value),
                      ARTIFACT_SHA, 'pair', SERIALIZATION))
    return int(hashlib.sha256(body.encode('utf-8')).hexdigest()[:16], 16) / 2 ** 64


def expected_fingerprint(definition):
    # Independent recomputation of the version-1 definition identity.
    body = {'version': 1, 'artifact_sha256': definition.sha256,
            'backend_version': '0.21.4', 'role': 'reranker_pair',
            'model_revision': 'synthetic-revision', 'preprocessing': 'identity',
            'mode': 'pair', 'serialization': SERIALIZATION}
    return hashlib.sha256(json.dumps(body, ensure_ascii=True, sort_keys=True,
                                     separators=(',', ':')).encode('utf-8')).hexdigest()


def make_count(count_value, digest):
    return native.Count(count_value, ARTIFACT_SHA, '0.21.4', 'reranker_pair',
                        'synthetic-revision', 'identity', digest, 'pair', SERIALIZATION)


def fixture(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    return runtime, make(paths[0], role='reranker_pair')


def make_reference():
    entries = []
    for pair_id, query, passage, count_value in (
            ('p1', 'hello', 'café 世界', 6), ('p2', 'hello', 'hello 世界', 6),
            ('p3', 'café', '世界', 5), ('p4', 'café', 'hello', 5)):
        entries.append(rbr.BoundPairScore(
            pair_id, hashlib.sha256(query.encode('utf-8')).hexdigest(),
            hashlib.sha256(passage.encode('utf-8')).hexdigest(), query, passage,
            make_count(count_value, input_digest(query, passage)),
            expected_score(query, count_value)))
    definition = native.Definition(Path('a.json'), ARTIFACT_SHA, '0.21.4',
                                   'reranker_pair', 'synthetic-revision', 'identity')
    return rbr.BoundReference(expected_fingerprint(definition), rbr.MODEL,
                              rbr.CHECKPOINT, rbr.TOKENIZER_LABEL, rbr.DEVICE,
                              rbr.PRECISION, rbr.PROVENANCE, rbr.SCORING_ORIGIN, 6,
                              tuple(entries))


def supplied_input(observation):
    # Reconstruct the strict parity input from a supplied observation.
    definition = observation['definition']

    def side(score_key, execution_key):
        execution = observation[execution_key]
        return {'definition': definition,
                'execution': {'device': execution['device'],
                              'precision': execution['precision'],
                              'provenance': execution['provenance']},
                'pairs': [{'pair_id': row['pair_id'], 'query_id': row['query_id'],
                           'passage_id': row['passage_id'],
                           'query_digest': row['query_digest'],
                           'passage_digest': row['passage_digest'],
                           'score': row[score_key]} for row in observation['pairs']]}
    return {'version': 1, 'reference': side('reference_score', 'reference_execution'),
            'candidate': side('candidate_score', 'candidate_execution'),
            'criteria': observation['criteria']}


def with_update(mapping, **fields):
    updated = dict(mapping)
    updated.update(fields)
    return updated


TIGHT_CONTROL = {
    'version': 1, 'provenance': 'SUPPLIED_UNVERIFIED', 'criteria_passed': True,
    'pair_count': 4, 'query_count': 2,
    'pairs': [
        {'pair_id': 'p1', 'query_id': 'q1', 'passage_id': 'p1',
         'query_digest': 'c75de8c1b7c3ae5252091267a736a9bf57001d80e82668b3cb3cd09e2f6a43cb',
         'passage_digest': '686e02f2c89e0fbef2a568990256c51a846871072ae4551987f9b6733d22130a',
         'reference_score': 0.75, 'candidate_score': 0.75, 'signed_delta': 0.0,
         'absolute_delta': 0.0, 'reference_rank': 1, 'candidate_rank': 1},
        {'pair_id': 'p2', 'query_id': 'q1', 'passage_id': 'p2',
         'query_digest': 'c75de8c1b7c3ae5252091267a736a9bf57001d80e82668b3cb3cd09e2f6a43cb',
         'passage_digest': '05ad79891989ec677f49ece40223279b419f1cfa210bcde0e23caedd4f98e26c',
         'reference_score': 0.25, 'candidate_score': 0.25, 'signed_delta': 0.0,
         'absolute_delta': 0.0, 'reference_rank': 2, 'candidate_rank': 2},
        {'pair_id': 'p3', 'query_id': 'q2', 'passage_id': 'p3',
         'query_digest': 'bee98bf120e8906382754c6be52860ac5dbc65a1ca4dbee7576267d8fd3367e1',
         'passage_digest': 'abedc6c5dd05410fa4382ed752b2f8ce12876ea01e05343998642aaadb281e2d',
         'reference_score': 0.5, 'candidate_score': 0.5, 'signed_delta': 0.0,
         'absolute_delta': 0.0, 'reference_rank': 1, 'candidate_rank': 1},
        {'pair_id': 'p4', 'query_id': 'q2', 'passage_id': 'p4',
         'query_digest': 'bee98bf120e8906382754c6be52860ac5dbc65a1ca4dbee7576267d8fd3367e1',
         'passage_digest': 'ce58ba2cdd7c2d1d880bce59249cde6b9ed029d931470ea9288e361df508ddf4',
         'reference_score': 0.5, 'candidate_score': 0.5, 'signed_delta': 0.0,
         'absolute_delta': 0.0, 'reference_rank': 2, 'candidate_rank': 2}],
    'queries': [
        {'query_id': 'q1', 'sample_count': 2, 'top_k': 1, 'requested_top_k': 1,
         'effective_top_k': 1, 'top_k_overlap': 1.0, 'rank_agreement': True},
        {'query_id': 'q2', 'sample_count': 2, 'top_k': 1, 'requested_top_k': 1,
         'effective_top_k': 1, 'top_k_overlap': 1.0, 'rank_agreement': True}],
    'gold_recall': None,
    'definition': {'model': 'controlled fixture', 'checkpoint': 'synthetic',
                   'tokenizer': 'fixture', 'pair_budget': 16},
    'criteria': {'top_k': 1, 'max_absolute_delta': 0.25, 'min_top_k_overlap': 1.0},
    'input_binding': 'sha256:fafb28b6597b68ddd9e8c7030d04e51a95b07acc9a9a92af80d2cb6bbc6baedb',
    'reference_execution': {'device': 'cpu', 'precision': 'fp32',
                            'provenance': 'SUPPLIED_UNVERIFIED'},
    'candidate_execution': {'device': 'cpu', 'precision': 'fp32',
                            'provenance': 'SUPPLIED_UNVERIFIED'}}

SCORE_DELTA_BINDING = ('sha256:a5c4f13ad0e62f8c8424bbd01e00514fa4536dbc01'
                       'fee3fb87baf5d3d6b0ecdd')
OVERLAP_BINDING = ('sha256:d81defdde532a95fca29152674d222775d0105e8a5c61'
                   '724e52346a485690fc9')
TOP_SWAP_BINDING = ('sha256:b7ee3cc5849b880d199daf7edb14364c3f011577aba76'
                    '12b6b0b7a7741e4519c')


def with_pair_score(observation, pair_id, candidate_score):
    pairs = [dict(row) for row in observation['pairs']]
    for row in pairs:
        if row['pair_id'] == pair_id:
            row['candidate_score'] = candidate_score
    return with_update(observation, pairs=pairs)


def with_pair_row(observation, pair_id, candidate_score, signed, absolute,
                  reference_rank, candidate_rank):
    row = next(row for row in observation['pairs'] if row['pair_id'] == pair_id)
    updated = dict(row)
    updated.update({'candidate_score': candidate_score, 'signed_delta': signed,
                    'absolute_delta': absolute, 'reference_rank': reference_rank,
                    'candidate_rank': candidate_rank})
    pairs = [updated if row['pair_id'] == pair_id else dict(row)
             for row in observation['pairs']]
    return with_update(observation, pairs=pairs)


SCORE_DELTA = with_pair_row(with_pair_score(TIGHT_CONTROL, 'p1', 1.25), 'p1', 1.25,
                            0.5, 0.5, 1, 1)
SCORE_DELTA = with_update(SCORE_DELTA, criteria_passed=False,
                          input_binding=SCORE_DELTA_BINDING)

OVERLAP_CONTROL = with_update(
    TIGHT_CONTROL,
    criteria={'top_k': 1, 'max_absolute_delta': 0.5, 'min_top_k_overlap': 1.0},
    input_binding=OVERLAP_BINDING)

TOP_SWAP = with_pair_row(TIGHT_CONTROL, 'p1', 0.25, -0.5, 0.5, 1, 2)
TOP_SWAP = with_pair_row(TOP_SWAP, 'p2', 0.75, 0.5, 0.5, 2, 1)
TOP_SWAP = with_update(
    TOP_SWAP,
    criteria={'top_k': 1, 'max_absolute_delta': 0.5, 'min_top_k_overlap': 1.0},
    criteria_passed=False,
    input_binding=TOP_SWAP_BINDING,
    queries=[
        {'query_id': 'q1', 'sample_count': 2, 'top_k': 1, 'requested_top_k': 1,
         'effective_top_k': 1, 'top_k_overlap': 0.0, 'rank_agreement': False},
        {'query_id': 'q2', 'sample_count': 2, 'top_k': 1, 'requested_top_k': 1,
         'effective_top_k': 1, 'top_k_overlap': 1.0, 'rank_agreement': True}])

ORACLE = {'tight_control': TIGHT_CONTROL, 'score_delta': SCORE_DELTA,
          'overlap_control': OVERLAP_CONTROL, 'top_swap': TOP_SWAP}


def test_controlled_run_observes_scorer_inputs_and_independent_table(tmp_path, monkeypatch):
    runtime, definition = fixture(tmp_path)
    limit = 6
    calls = []
    original = rbr.synthetic_score

    def observing(query, passage, count):
        calls.append((query, passage, count.count, count.input_sha256))
        return original(query, passage, count)

    monkeypatch.setattr(rbr, 'synthetic_score', observing)
    try:
        reference = rbr.score_admitted_pairs(definition, runtime, limit, PAIRS)
    finally:
        monkeypatch.undo()
    # Firsthand observation: the scorer received the exact admitted query and
    # passage values in order, with the real observed counts at the boundary.
    expected_calls = [(query, passage, count, input_digest(query, passage))
                      for (_, query, passage), count in zip(PAIRS, EXPECTED_COUNTS)]
    assert calls == expected_calls
    entries = reference.pairs
    assert [entry.pair_id for entry in entries] == ['p1', 'p2', 'p3', 'p4']
    for entry, (_, query, passage), count_value in zip(entries, PAIRS, EXPECTED_COUNTS):
        assert (entry.query, entry.passage) == (query, passage)
        assert entry.count.count == count_value
        assert entry.count.input_sha256 == input_digest(query, passage)
        assert entry.count.artifact_sha256 == ARTIFACT_SHA
        assert entry.count.role == 'reranker_pair'
        assert entry.count.mode == 'pair'
        assert entry.count.serialization == SERIALIZATION
        assert entry.score == expected_score(query, count_value)
        assert math.isfinite(entry.score)
        assert entry.query_id == hashlib.sha256(query.encode('utf-8')).hexdigest()
        assert entry.passage_id == hashlib.sha256(passage.encode('utf-8')).hexdigest()
    # The two boundary pairs sit exactly at the trusted limit and their
    # scores are complete, finite results; the documented projection ties
    # equal-count pairs under one query.
    assert entries[0].count.count == entries[1].count.count == limit
    assert entries[0].score == entries[1].score
    assert entries[2].score == entries[3].score
    assert entries[0].score != entries[2].score
    assert reference.definition_fingerprint == expected_fingerprint(definition)
    assert reference.limit == limit
    # Independently expected parity witness: tight candidate, independent
    # rank table (score descending, pair_id ascending for ties) and an
    # independently recomputed input binding.
    criteria = {'top_k': 1, 'max_absolute_delta': 0.25, 'min_top_k_overlap': 1.0}
    candidate = {entry.pair_id: entry.score for entry in entries}
    witness = analyze_rerank_parity(rbr.reference_parity_input(reference, candidate, criteria))
    assert witness['criteria_passed'] is True
    assert [(row['pair_id'], row['signed_delta'], row['absolute_delta'],
             row['reference_rank'], row['candidate_rank']) for row in witness['pairs']] == \
        [('p1', 0.0, 0.0, 1, 1), ('p2', 0.0, 0.0, 2, 2),
         ('p3', 0.0, 0.0, 1, 1), ('p4', 0.0, 0.0, 2, 2)]
    assert [(row['query_id'], row['top_k_overlap'], row['rank_agreement'],
             row['requested_top_k'], row['effective_top_k']) for row in witness['queries']] == \
        [(entries[0].query_id, 1.0, True, 1, 1), (entries[2].query_id, 1.0, True, 1, 1)]
    # The real native definition fingerprint binds into the parity
    # Definition declaration as its tokenizer identity.
    assert witness['definition'] == {'model': rbr.MODEL, 'checkpoint': rbr.CHECKPOINT,
                                     'tokenizer': expected_fingerprint(definition),
                                     'pair_budget': limit}
    execution = {'device': rbr.DEVICE, 'precision': rbr.PRECISION,
                 'provenance': rbr.PROVENANCE}
    payload = {'version': 1, 'kind': 'rerank-parity-supplied-input',
               'definition': witness['definition'], 'criteria': criteria,
               'reference_execution': execution, 'candidate_execution': execution,
               'pairs': [{'pair_id': entry.pair_id, 'query_id': entry.query_id,
                          'passage_id': entry.passage_id, 'query_digest': entry.query_id,
                          'passage_digest': entry.passage_id,
                          'reference_score': entry.score, 'candidate_score': entry.score}
                         for entry in sorted(entries, key=lambda e: e.pair_id)]}
    assert witness['input_binding'] == fingerprint(payload)


def test_score_only_perturbation_and_swap(tmp_path):
    runtime, definition = fixture(tmp_path)
    reference = rbr.score_admitted_pairs(definition, runtime, 6, PAIRS)
    entries = {entry.pair_id: entry for entry in reference.pairs}
    base = {'top_k': 1, 'max_absolute_delta': 0.25, 'min_top_k_overlap': 1.0}
    relaxed = {'top_k': 1, 'max_absolute_delta': 0.5, 'min_top_k_overlap': 1.0}
    tight = {entry.pair_id: entry.score for entry in reference.pairs}
    perturbed = dict(tight)
    perturbed['p1'] = entries['p1'].score + 0.5
    witness_tight = analyze_rerank_parity(rbr.reference_parity_input(reference, tight, base))
    witness_pert = analyze_rerank_parity(rbr.reference_parity_input(reference, perturbed, base))
    witness_relaxed = analyze_rerank_parity(
        rbr.reference_parity_input(reference, perturbed, relaxed))
    # Score-only perturbation: pair IDs and source digests stay fixed, the
    # parity input identity changes, and the configured absolute-delta
    # result changes with the configured threshold.
    assert [(row['pair_id'], row['query_digest'], row['passage_digest'])
            for row in witness_tight['pairs']] == \
           [(row['pair_id'], row['query_digest'], row['passage_digest'])
            for row in witness_pert['pairs']]
    assert witness_tight['input_binding'] != witness_pert['input_binding']
    first = witness_pert['pairs'][0]
    assert (first['pair_id'], first['signed_delta'], first['absolute_delta']) == \
        ('p1', 0.5, 0.5)
    assert witness_pert['criteria_passed'] is False
    assert witness_relaxed['criteria_passed'] is True
    assert witness_relaxed['pairs'][0]['absolute_delta'] == 0.5
    # Composed swap through the real reference: the same reference and its
    # pair digests enter reference_parity_input with an independent finite
    # candidate vector that stays within the relaxed absolute-delta
    # threshold while placing p2 ahead of p1.
    s6, s5 = entries['p1'].score, entries['p3'].score
    swap_candidate = {'p1': s6 - 0.25, 'p2': s6 + 0.25, 'p3': s5, 'p4': s5}
    witness_swap = analyze_rerank_parity(
        rbr.reference_parity_input(reference, swap_candidate, relaxed))
    assert [(row['pair_id'], row['query_digest'], row['passage_digest'])
            for row in witness_swap['pairs']] == \
           [(row['pair_id'], row['query_digest'], row['passage_digest'])
            for row in witness_tight['pairs']]
    swap_queries = {row['query_id']: row for row in witness_swap['queries']}
    assert (swap_queries[reference.pairs[0].query_id]['rank_agreement'],
            swap_queries[reference.pairs[0].query_id]['top_k_overlap']) == (False, 0.0)
    assert (swap_queries[reference.pairs[2].query_id]['rank_agreement'],
            swap_queries[reference.pairs[2].query_id]['top_k_overlap']) == (True, 1.0)
    assert witness_swap['criteria_passed'] is False
    assert witness_swap['input_binding'] != witness_tight['input_binding']


def test_boundary_and_typed_outcomes_before_score(tmp_path, monkeypatch):
    runtime, definition = fixture(tmp_path)
    # A native pair at the exact limit is scored in full.
    reference = rbr.score_admitted_pairs(definition, runtime, 6,
                                         (('p-b', 'hello', 'café 世界'),))
    assert len(reference.pairs) == 1
    entry = reference.pairs[0]
    assert entry.count.count == 6
    assert entry.score == expected_score('hello', 6)
    # An over-limit pair fails before any score result.
    with pytest.raises(rpa.PairBudgetExceeded) as error:
        rbr.score_admitted_pairs(definition, runtime, 6,
                                 (('p-over', 'hello', 'café 世界 hello'),))
    assert (error.value.input_sha256, error.value.observed, error.value.limit) == \
        (DIGEST_ONE_OVER, 7, 6)
    # A same-size different observation (real native count of another pair)
    # fails before any score result.
    other = native.count(definition, runtime, 'café', 'hello 世界')
    assert (other.count, other.input_sha256) == (6, DIGEST_OTHER)

    class FixedSession:
        def __init__(self, definitions, runtime_value):
            self.closed = False

        def count(self, role, text, pair=None):
            return other

        def close(self):
            self.closed = True

        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.close()
            return None

    monkeypatch.setattr(rpa, 'Session',
                        lambda definitions, runtime_value:
                            FixedSession(definitions, runtime_value))
    try:
        with pytest.raises(rpa.PairValidationError) as error:
            rbr.score_admitted_pairs(definition, runtime, 6,
                                     (('p-1', 'hello', 'café 世界'),))
    finally:
        monkeypatch.undo()
    assert error.value.reason == 'input'


def test_supplied_vectors_exercise_fixed_analyzer():
    # The independently supplied comparison vectors reproduce exactly under
    # the existing fixed parity analyzer.
    for name, observation in ORACLE.items():
        result = analyze_rerank_parity(supplied_input(observation))
        assert result == observation, name


def test_wire_success_decoder_exercises_request_score_correspondence(tmp_path):
    # The composed witness round-trips the admitted wire request through the
    # qualified success decoder: the executed reply is bound to the
    # independently reconstructed request, so the wire request, model and
    # score correspondence is exercised, not only id-only binding.
    runtime, definition = fixture(tmp_path)
    reference = rbr.score_admitted_pairs(definition, runtime, 6, PAIRS)
    model_body = {'version': 1, 'kind': 'bounded-reference-model-identity',
                  'model': rbr.MODEL, 'checkpoint': rbr.CHECKPOINT,
                  'tokenizer': rbr.TOKENIZER_LABEL}
    model_fp = 'sha256:' + hashlib.sha256(
        json.dumps(model_body, ensure_ascii=True, sort_keys=True,
                   separators=(',', ':')).encode('utf-8')).hexdigest()
    request = rw.RerankWireRequest(
        'bounded-reference', model_fp,
        'sha256:' + reference.definition_fingerprint, 1.0,
        tuple(rw.RerankWirePair(entry.pair_id, entry.query, entry.passage)
              for entry in reference.pairs))
    scores = {entry.pair_id: entry.score for entry in reference.pairs}
    response = json.dumps({'request_id': request.request_id, 'status': 'executed',
                           'scores': scores, 'model_fingerprint': model_fp,
                           'queue_seconds': 0.0, 'compute_seconds': 0.0},
                          ensure_ascii=True, separators=(',', ':')).encode('utf-8')
    executed = rw.decode_response(response, request)
    assert type(executed) is rw.RerankWireExecuted
    assert executed.request_id == 'bounded-reference'
    assert dict(executed.scores) == scores
    assert executed.model_fingerprint == model_fp
    # The observed model identity must match the requested fingerprint and
    # the reply must be for the exact admitted request.
    tampered_model = json.loads(response)
    tampered_model['model_fingerprint'] = 'sha256:' + '0' * 64
    with pytest.raises(rw.RerankWireError):
        rw.decode_response(json.dumps(tampered_model, ensure_ascii=True,
                                      separators=(',', ':')).encode('utf-8'),
                           request)
    other_request = json.loads(response)
    other_request['request_id'] = 'another-request'
    with pytest.raises(rw.RerankWireError):
        rw.decode_response(json.dumps(other_request, ensure_ascii=True,
                                      separators=(',', ':')).encode('utf-8'),
                           request)


def test_score_binding_refusals_are_content_free():
    reference = make_reference()
    scores = {entry.pair_id: entry.score for entry in reference.pairs}
    criteria = {'top_k': 1, 'max_absolute_delta': 0.25, 'min_top_k_overlap': 1.0}
    bad = (
        {pid: score for pid, score in scores.items() if pid != 'p4'},
        {**scores, 'p9': scores['p1']},
        {**scores, 'p3': float('inf')},
        {**scores, 'p3': True},
    )
    # Declaration bytes captured before the refusal controls; compared
    # afterward so the preservation check is not vacuous.
    reference_declaration = json.dumps(asdict(reference), sort_keys=True,
                                       separators=(',', ':'))
    base = supplied_input(ORACLE['tight_control'])
    base_declaration = json.dumps(base, sort_keys=True, separators=(',', ':'))
    for candidate in bad:
        with pytest.raises(rbr.BoundReferenceError) as error:
            rbr.reference_parity_input(reference, candidate, criteria)
        message = str(error.value)
        assert message == 'reference parity declaration refused'
        assert 'hello' not in message and 'café' not in message
        # The recorded comparison declarations remain untouched.
        assert [entry.pair_id for entry in reference.pairs] == ['p1', 'p2', 'p3', 'p4']
        assert reference.pairs[0].score == scores['p1']
    # The fixed analyzer refuses missing, duplicate and unrelated candidate
    # identities with fixed content-free words and leaves the supplied
    # declarations untouched.
    missing = with_update(base, candidate=with_update(
        base['candidate'], pairs=base['candidate']['pairs'][:3]))
    with pytest.raises(ParityError) as error:
        analyze_rerank_parity(missing)
    assert str(error.value) == 'pair identity mismatch'
    pairs = base['candidate']['pairs']
    duplicate = with_update(base, candidate=with_update(
        base['candidate'], pairs=pairs[:1] * 2 + pairs[1:]))
    with pytest.raises(ParityError) as error:
        analyze_rerank_parity(duplicate)
    assert str(error.value) == 'duplicate pair identity'
    foreign = [{'pair_id': 'p9', 'query_id': 'q1', 'passage_id': 'p1',
                'query_digest': pairs[0]['query_digest'],
                'passage_digest': pairs[0]['passage_digest'], 'score': 0.75}]
    unrelated = with_update(base, candidate=with_update(
        base['candidate'], pairs=foreign + pairs[1:]))
    with pytest.raises(ParityError) as error:
        analyze_rerank_parity(unrelated)
    assert str(error.value) == 'pair identity mismatch'
    assert json.dumps(asdict(reference), sort_keys=True,
                      separators=(',', ':')) == reference_declaration
    assert json.dumps(base, sort_keys=True, separators=(',', ':')) == base_declaration


def test_scoring_origin_and_no_model_execution():
    reference = make_reference()
    assert reference.scoring_origin == rbr.SCORING_ORIGIN
    assert reference.provenance == rbr.PROVENANCE
    assert (reference.device, reference.precision) == (rbr.DEVICE, rbr.PRECISION)
    assert (reference.model, reference.checkpoint, reference.tokenizer) == \
        (rbr.MODEL, rbr.CHECKPOINT, rbr.TOKENIZER_LABEL)
    count = make_count(6, input_digest('hello', 'café 世界'))
    # Deterministic and documented tie projection: the passage is received
    # in order but not projected; query and count identity are.
    assert rbr.synthetic_score('hello', 'café 世界', count) == \
        rbr.synthetic_score('hello', 'hello 世界', count)
    assert rbr.synthetic_score('hello', 'café 世界', count) == expected_score('hello', 6)
    other = make_count(5, input_digest('café', '世界'))
    assert rbr.synthetic_score('café', '世界', other) != \
        rbr.synthetic_score('hello', 'café 世界', count)
    with pytest.raises(rbr.BoundReferenceError):
        rbr.synthetic_score('hello', None, count)
    with pytest.raises(rbr.BoundReferenceError):
        rbr.synthetic_score(None, '世界', count)
    with pytest.raises(rbr.BoundReferenceError):
        rbr.synthetic_score('hello', '世界', 'not a count')
    # No production fallback or CPU model loader anywhere in the module.
    source = inspect.getsource(rbr).lower()
    for token in ('transformers', 'sentence_transformers', 'torch', 'gguf',
                  'cuda', 'model_loader'):
        assert token not in source
