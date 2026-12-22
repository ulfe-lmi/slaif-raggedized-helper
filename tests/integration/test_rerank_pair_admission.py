"""Integration evidence for bounded reranker pair admission (PAR-012).

Fixture identity (ordered requirement 4):
- cached interpreter:
  /home/janezp/.local/share/uv/python/cpython-3.12.15-linux-x86_64-gnu
  (bin/python3.12, CPython 3.12.15);
- cached packages:
  /home/janezp/.oap-dev/native-test-backend-20261111/packages
  (tokenizers 0.21.4, engine-only);
- fixture: tests/unit/test_native_tokenizers.py make_native artifact 'a' —
  WordLevel vocabulary [UNK]/[CLS]/[SEP]/hello/café/世界, pair template
  '[CLS] $A [SEP] $B:1 [SEP]:1', deterministic bytes SHA-256
  1432b17ab7e9e4214568327a62acb0004515b6d23d920c3c8ed1150041f2ee32
  (1827 bytes), model_revision 'synthetic-revision', preprocessing
  'identity', backend 0.21.4, role reranker_pair;
- preserved wire-audit observation:
  audit/contextualization-order-preparation/
  Root-012-prospective-exact-native-pair-reference.json:
  exact_limit  ('hello', 'café 世界')       count 6 a37b26ab…;
  reversed     ('café 世界', 'hello')       count 6 e94d1b2e…;
  same_count_other_values ('café', 'hello 世界') count 6 e0a1b8a9…;
  one_over     ('hello', 'café 世界 hello') count 7 7d4eb892….

All cases are synthetic and offline: no model, GPU, network, download, or
change to installed resources. The positive control verifies the fixed
sample through the ordinary native count session; the mismatch control
uses a same-size different native observation, so the suite fails when the
code uses a different representation or a substitute counter.
"""
import hashlib
import json
import sys
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'unit'))

from test_native_tokenizers import make_native  # noqa: E402

from slaif_raggedized_helper import chunking, native_tokenizers as native  # noqa: E402
from slaif_raggedized_helper import rerank_pair_admission as rpa  # noqa: E402
from slaif_raggedized_helper.tokenizer_session import Session  # noqa: E402

ARTIFACT_SHA = '1432b17ab7e9e4214568327a62acb0004515b6d23d920c3c8ed1150041f2ee32'
ARTIFACT_BYTES = 1827
DIGEST_EXACT = 'a37b26ab382b9e9d8baccd77966e09fcc8886539f127e897d62593461dd09e52'
DIGEST_REVERSED = 'e94d1b2e32a02c3a8dfaca0cfc305184449e8005c970fb7043b1c03cd18d66a8'
DIGEST_OTHER = 'e0a1b8a93401148bfa0b49cc7c4f323f8affd5c37e4a1b3b2ae7120e82ec5f2c'
DIGEST_ONE_OVER = '7d4eb892a53b8e84108010a99df946853d56f7d0c1cdd2ecfe0174c2bc1338e4'
SERIALIZATION = 'utf8-json-v1;no-truncation;no-padding;special-tokens'

EXACT = ('hello', 'café 世界')
REVERSED = ('café 世界', 'hello')
OTHER = ('café', 'hello 世界')
ONE_OVER = ('hello', 'café 世界 hello')


class FixedSession:
    """Record-only stand-in returning one precomputed native observation."""

    def __init__(self, definitions, runtime, observation):
        self.observation = observation
        self.closed = False

    def count(self, role, text, pair=None):
        return self.observation

    def close(self):
        self.closed = True

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
        return None


def test_fixture_identity_matches_wire_audit(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    raw = paths[0].read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ARTIFACT_SHA
    assert len(raw) == ARTIFACT_BYTES
    with Session((pair,), runtime) as session:
        observed = session.count('reranker_pair', *EXACT)
    assert (observed.count, observed.artifact_sha256, observed.backend_version,
            observed.role, observed.model_revision, observed.preprocessing,
            observed.input_sha256, observed.mode, observed.serialization) == (
        6, ARTIFACT_SHA, '0.21.4', 'reranker_pair', 'synthetic-revision',
        'identity', DIGEST_EXACT, 'pair', SERIALIZATION)
    body = {'version': 1, 'artifact_sha256': pair.sha256, 'backend_version': '0.21.4',
            'role': 'reranker_pair', 'model_revision': 'synthetic-revision',
            'preprocessing': 'identity', 'mode': 'pair', 'serialization': SERIALIZATION}
    expected = hashlib.sha256(json.dumps(body, ensure_ascii=True, sort_keys=True,
                                         separators=(',', ':')).encode()).hexdigest()
    assert rpa.definition_fingerprint(pair) == expected


def test_exact_limit_admission_binds_exact_ordered_values(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    admitted = rpa.admit_pairs(pair, runtime, 6, (('p-exact', *EXACT),))
    assert len(admitted) == 1
    only = admitted[0]
    assert only.pair_id == 'p-exact'
    assert (only.query, only.passage) == EXACT
    assert only.count.count == 6
    assert only.count.input_sha256 == DIGEST_EXACT
    # Positive control: the ordinary native count session observes the same
    # full Count for the same fixed sample.
    with Session((pair,), runtime) as session:
        native_observed = session.count('reranker_pair', *EXACT)
    assert only.count == native_observed
    # The observation depends on the exact values in query-first/
    # passage-second order: reordered and same-size unrelated values keep
    # count 6 but carry distinct input identities.
    with Session((pair,), runtime) as session:
        reversed_observed = session.count('reranker_pair', *REVERSED)
        other_observed = session.count('reranker_pair', *OTHER)
    assert (reversed_observed.count, reversed_observed.input_sha256) == (6, DIGEST_REVERSED)
    assert (other_observed.count, other_observed.input_sha256) == (6, DIGEST_OTHER)
    assert len({DIGEST_EXACT, DIGEST_REVERSED, DIGEST_OTHER}) == 3
    reversed_admitted = rpa.admit_pairs(pair, runtime, 6, (('p-rev', *REVERSED),))[0]
    assert reversed_admitted.count.input_sha256 == DIGEST_REVERSED
    assert reversed_admitted.count != native_observed


def test_one_over_budget_outcome_preserves_source_identity(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    with pytest.raises(rpa.PairBudgetExceeded) as error:
        rpa.admit_pair(pair, runtime, 6, 'p-over', *ONE_OVER)
    assert (error.value.index, error.value.pair_id, error.value.input_sha256,
            error.value.observed, error.value.limit) == (0, 'p-over', DIGEST_ONE_OVER, 7, 6)
    message = str(error.value)
    assert 'hello' not in message and 'café' not in message
    # Boundary completeness: the same values are exactly complete at limit 7.
    boundary = rpa.admit_pairs(pair, runtime, 7, (('p-over', *ONE_OVER),))[0]
    assert boundary.count.count == 7
    assert boundary.count.input_sha256 == DIGEST_ONE_OVER


def test_mixed_sequence_fails_whole_before_accepted_set(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    sequence = [('p-1', *EXACT), ('p-2', *ONE_OVER), ('p-3', *EXACT)]
    with pytest.raises(rpa.PairBudgetExceeded) as error:
        rpa.admit_pairs(pair, runtime, 6, sequence)
    assert (error.value.index, error.value.pair_id) == (1, 'p-2')
    # No partial accepted set: the exception is the only outcome, and the
    # fitting prefix still admits with an identical exact observation.
    prefix = rpa.admit_pairs(pair, runtime, 6, sequence[:1])
    assert [a.pair_id for a in prefix] == ['p-1']
    assert prefix[0].count.count == 6


def test_same_size_unrelated_values_do_not_identify(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    admitted = rpa.admit_pairs(pair, runtime, 6,
                               (('p-exact', *EXACT), ('p-other', *OTHER)))
    assert [a.pair_id for a in admitted] == ['p-exact', 'p-other']
    assert [a.count.input_sha256 for a in admitted] == [DIGEST_EXACT, DIGEST_OTHER]
    assert admitted[0].count.count == admitted[1].count.count == 6


def test_snapshot_survives_caller_list_mutation_during_counting(tmp_path, monkeypatch):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    mutable = [('p-1', *EXACT), ('p-2', *EXACT)]
    state = {'mutated': False}

    class MutatingSession:
        def __init__(self, definitions, runtime):
            self._session = Session(definitions, runtime)

        def count(self, role, text, pair_value=None):
            if not state['mutated']:
                state['mutated'] = True
                # Mutate the element not yet retrieved when the first
                # count runs: a live-list iterator would read the
                # substitute next; the snapshot must not.
                mutable[1] = ('p-2', *ONE_OVER)
            return self._session.count(role, text, pair_value)

        def close(self):
            self._session.close()

        def __enter__(self):
            self._session.__enter__()
            return self

        def __exit__(self, *args):
            self.close()
            return self._session.__exit__(*args)

    monkeypatch.setattr(rpa, 'Session', MutatingSession)
    try:
        admitted = rpa.admit_pairs(pair, runtime, 6, mutable)
    finally:
        monkeypatch.undo()
    assert state['mutated']
    # The admitted inputs remain the original snapshot declarations, not the
    # mutated caller list: the one-token-over substitute at the not-yet-
    # retrieved position was never counted.
    assert [(a.pair_id, a.query, a.passage) for a in admitted] == \
        [('p-1', *EXACT), ('p-2', *EXACT)]
    assert [a.count.input_sha256 for a in admitted] == [DIGEST_EXACT, DIGEST_EXACT]
    assert admitted[0].count.count == 6


def test_declaration_refusals_are_typed_and_content_safe(tmp_path, monkeypatch):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    started = []

    class WatchingSession:
        def __init__(self, definitions, runtime):
            started.append(1)

    monkeypatch.setattr(rpa, 'Session', WatchingSession)
    bad = (
        (replace(pair, role='bge_representation'), 6, (('p', *EXACT),), 'definition'),
        (replace(pair, backend_version='other'), 6, (('p', *EXACT),), 'definition'),
        (replace(pair, sha256='0' * 63), 6, (('p', *EXACT),), 'definition'),
        (pair, 0, (('p', *EXACT),), 'limit'),
        (pair, True, (('p', *EXACT),), 'limit'),
        (pair, 200_001, (('p', *EXACT),), 'limit'),
        (pair, 6, (), 'batch'),
        (pair, 6, [['p', *EXACT]], 'pair'),
        (pair, 6, (('p', *EXACT), ('p', *OTHER)), 'pair'),
        (pair, 6, (('', *EXACT),), 'pair'),
        (pair, 6, (('p-' + 'x' * 257, *EXACT),), 'pair'),
        (pair, 6, (('p', 'hello', 42)), 'pair'),
        (replace(pair, model_revision='synthetic\ud800'), 6, (('p', *EXACT),), 'definition'),
        (pair, 6, (('p\ud800', *EXACT),), 'pair'),
        (pair, 6, (('p', 'hello', 'caf\ud800'),), 'pair'),
    )
    for definition, limit, sequence, reason in bad:
        with pytest.raises(rpa.PairValidationError) as error:
            rpa.admit_pairs(definition, runtime, limit, sequence)
        assert error.value.reason == reason
        assert 'hello' not in str(error.value) and 'café' not in str(error.value)
    assert not started


def test_field_mismatches_are_typed_validation(tmp_path, monkeypatch):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    with Session((pair,), runtime) as session:
        base = session.count('reranker_pair', *EXACT)
    cases = (
        (replace(base, mode='single'), 'mode'),
        (replace(base, serialization='other'), 'mode'),
        (replace(base, input_sha256='0' * 64), 'input'),
        (replace(base, count=200_001), 'count'),
    )
    for observation, reason in cases:
        monkeypatch.setattr(rpa, 'Session',
                            lambda d, r, observation=observation:
                                FixedSession(d, r, observation))
        with pytest.raises(rpa.PairValidationError) as error:
            rpa.admit_pair(pair, runtime, 6, 'p-1', *EXACT)
        assert (error.value.reason, error.value.index, error.value.pair_id) == \
            (reason, 0, 'p-1')
        monkeypatch.undo()


def test_real_native_mismatch_observations_are_validation(tmp_path, monkeypatch):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    other_representation = make(paths[1], role='reranker_pair')
    # Real native observations over the ordinary isolated count path: a
    # same-size different pair, and the same values under a different pinned
    # representation (a different native observation, not a substitute).
    same_size_other = native.count(pair, runtime, *OTHER)
    other_artifact = native.count(other_representation, runtime, *EXACT)
    assert (same_size_other.count, same_size_other.input_sha256) == (6, DIGEST_OTHER)
    assert same_size_other.artifact_sha256 == pair.sha256
    assert other_artifact.artifact_sha256 != pair.sha256
    assert other_artifact.count != same_size_other.count
    for observation, reason in ((same_size_other, 'input'),
                                (other_artifact, 'definition')):
        monkeypatch.setattr(rpa, 'Session',
                            lambda d, r, observation=observation:
                                FixedSession(d, r, observation))
        try:
            with pytest.raises(rpa.PairValidationError) as error:
                rpa.admit_pair(pair, runtime, 6, 'p-1', *EXACT)
        finally:
            monkeypatch.undo()
        assert (error.value.reason, error.value.index, error.value.pair_id) == \
            (reason, 0, 'p-1')
        assert 'café' not in str(error.value)


def test_invalid_observation_type_is_content_safe_validation(tmp_path, monkeypatch):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    monkeypatch.setattr(rpa, 'Session',
                        lambda d, r: FixedSession(d, r, ['not', 'a', 'count']))
    with pytest.raises(rpa.PairValidationError) as error:
        rpa.admit_pair(pair, runtime, 6, 'p-1', *EXACT)
    assert (error.value.reason, error.value.index, error.value.pair_id) == ('count', 0, 'p-1')
    message = str(error.value)
    assert 'not' not in message and 'count' not in message


def test_session_refusal_and_cancellation_lifecycle(tmp_path, monkeypatch):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    closed = []

    class OwnedSession:
        def __init__(self, definitions, runtime, failure):
            self._session = Session(definitions, runtime)
            self._failure = failure

        def count(self, role, text, pair=None):
            raise self._failure

        def close(self):
            self._session.close()
            closed.append(True)

        def __enter__(self):
            self._session.__enter__()
            return self

        def __exit__(self, *args):
            self.close()
            return self._session.__exit__(*args)

    for failure in (native.TokenizerError('tokenizer session refused'),
                    KeyboardInterrupt()):
        monkeypatch.setattr(rpa, 'Session',
                            lambda d, r, failure=failure: OwnedSession(d, r, failure))
        try:
            with pytest.raises(type(failure)):
                rpa.admit_pair(pair, runtime, 6, 'p-1', *EXACT)
        finally:
            monkeypatch.undo()
    assert closed == [True, True]


def test_index_time_reserve_is_not_an_admission_input(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    # The current index-time pair reserve for native chunk construction
    # (unchanged by this lane): pair_max 1280, query_reserve 64.
    reserve = chunking.Policy(pair_max=1280, deadline_ms=15000)
    assert (reserve.pair_max, reserve.query_reserve) == (1280, 64)
    # A pair with seven observed tokens sits far inside the index-time
    # reserve yet still receives the distinct budget outcome against the
    # trusted limit of six: no count or acceptance derives from the
    # passage's reserve alone.
    with pytest.raises(rpa.PairBudgetExceeded) as error:
        rpa.admit_pair(pair, runtime, 6, 'p-over', *ONE_OVER)
    assert (error.value.observed, error.value.limit) == (7, 6)
    # The same reserve declaration leaves the exact fitter complete.
    admitted = rpa.admit_pairs(pair, runtime, 6, (('p-1', *EXACT),))
    assert admitted[0].count.count == 6
