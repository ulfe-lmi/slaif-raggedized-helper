"""Integration evidence for the optional pair operation deadline (PAR-012).

An optional trusted monotonic operation end extends the existing owned
tokenizer session and the existing all-or-nothing rerank pair admission
entry without changing default callers:

- an elapsed or malformed end refuses with the fixed typed outcome
  (PairOperationDeadline at the admission entry, the fixed session
  refusal at the session layer) before any worker process or native
  effect, proven with a spawn sentinel and a sentinel session;
- a valid end clips the existing startup, write, read and count
  deadlines to that same end, so a count after expiry cannot authorize
  a returned result, proven with the real clock on the approved isolated
  native reranker-pair fixture;
- the session re-verifies the end immediately before the worker starts
  and again before the warmed session is published: a controlled
  elapsed-during-preparation case proves the process effect is unreached,
  and a controlled late-readiness case proves the started worker is
  cleaned up without publication;
- the exact deadline is verified before exposing each pair and the final
  release check runs after the bounded cleanup, proven with a
  deterministic scripted clock over the module clock seam and bounded
  controlled native entries, so the later pair's native effect is
  unreached, no partial set is released, and a cleanup that crosses the
  end still refuses the release;
- a native session refusal observed once the supplied end has actually
  elapsed normalizes to the fixed typed deadline outcome, while an
  unrelated native failure keeps the session refusal and cancellation is
  propagated, as a focused control distinguishes those cases;
- positive parity: the same approved fixture with the finite later end
  and the default call produce the same exact admitted IDs, paired
  counts and input digests.

Fixture identity (ordered requirement 3):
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
  ('hello', 'café 世界') count 6 a37b26ab…; the remaining pinned pairs
  are observed through the ordinary native count session in the same
  fixture and pinned here.

All cases are synthetic and offline: no model, GPU, network, download, or
change to installed resources.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'unit'))

from test_native_tokenizers import make_native  # noqa: E402

from slaif_raggedized_helper import native_tokenizers as native  # noqa: E402
from slaif_raggedized_helper import rerank_pair_admission as rpa  # noqa: E402
from slaif_raggedized_helper.tokenizer_session import Session  # noqa: E402

ARTIFACT_SHA = '1432b17ab7e9e4214568327a62acb0004515b6d23d920c3c8ed1150041f2ee32'
SERIALIZATION = 'utf8-json-v1;no-truncation;no-padding;special-tokens'
DEADLINE_MESSAGE = 'reranker pair operation deadline exceeded'
REFUSAL_MESSAGE = 'tokenizer session refused'

PAIRS = (('p1', 'hello', 'café 世界'),
         ('p2', 'hello', 'hello 世界'),
         ('p3', 'café', '世界'),
         ('p4', 'café', 'hello'))
PINNED_COUNTS = (6, 6, 5, 5)
DIGESTS = ('a37b26ab382b9e9d8baccd77966e09fcc8886539f127e897d62593461dd09e52',
           'd3389e1b5eb04b16d8dbc49fcb62bf78185a1a2574c835a7444f1b5b5aa71886',
           '1befb338b5ffbc4a5e4c6b037de9018b2d956ba723764f7b082ae90b006824fc',
           'f1c28f537acfa0e1c8f562e2e4e2d9f06075c37b4fc71b68bc7c2494c94f3ecb')


def scripted_clock(values):
    """Deterministic clock: the values in order, the last one repeating."""
    state = {'index': 0}

    def clock():
        state['index'] += 1
        return values[min(state['index'] - 1, len(values) - 1)]

    return clock


def test_finite_later_end_keeps_default_admission_exact(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    default = rpa.admit_pairs(pair, runtime, 6, PAIRS)
    later = time.monotonic() + 30
    bounded = rpa.admit_pairs(pair, runtime, 6, PAIRS, operation_end=later)
    assert [(a.pair_id, a.query, a.passage) for a in bounded] == \
        [(a.pair_id, a.query, a.passage) for a in default]
    assert [a.count for a in bounded] == [a.count for a in default]
    assert [a.count.count for a in bounded] == list(PINNED_COUNTS)
    assert [a.count.input_sha256 for a in bounded] == list(DIGESTS)
    for admitted in bounded:
        assert (admitted.count.artifact_sha256, admitted.count.backend_version,
                admitted.count.role, admitted.count.model_revision,
                admitted.count.preprocessing, admitted.count.mode,
                admitted.count.serialization) == (
            ARTIFACT_SHA, '0.21.4', 'reranker_pair', 'synthetic-revision',
            'identity', 'pair', SERIALIZATION)
    # Default callers are unchanged: the no-end entry admits the same set.
    assert [a.count.count for a in default] == list(PINNED_COUNTS)
    assert [a.count.input_sha256 for a in default] == list(DIGESTS)


def test_elapsed_or_malformed_end_refuses_before_any_session_effect(tmp_path, monkeypatch):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    constructed = []

    class SentinelSession:
        def __init__(self, *args):
            constructed.append(args)
            raise rpa.PairAdmissionError('sentinel session must not be constructed')

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

    ends = (time.monotonic() - 1, '30', float('inf'), float('nan'), True, False,
            -1, 0, 10**400, complex(1, 2), [30])
    with monkeypatch.context() as m:
        m.setattr(rpa, 'Session', SentinelSession)
        for operation_end in ends:
            with pytest.raises(rpa.PairOperationDeadline) as error:
                rpa.admit_pairs(pair, runtime, 6, PAIRS, operation_end=operation_end)
            # Fixed content-safe words: no query, passage, pair ID or value.
            assert str(error.value) == DEADLINE_MESSAGE
    assert constructed == []


def test_session_elapsed_or_malformed_end_refuses_before_spawn(tmp_path, monkeypatch):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    spawns = []

    class NoSpawn:
        def __call__(self, *args, **kwargs):
            spawns.append(args)
            raise AssertionError('worker process must not be spawned')

    ends = (time.monotonic() - 1, '30', float('inf'), float('nan'), True, False,
            -1, 0, 10**400, complex(1, 2))
    for operation_end in ends:
        with monkeypatch.context() as m:
            m.setattr(subprocess, 'Popen', NoSpawn())
            with pytest.raises(native.TokenizerError) as error:
                Session((pair,), runtime, operation_end=operation_end)
            assert str(error.value) == REFUSAL_MESSAGE
    assert spawns == []


def test_session_end_elapsed_during_preparation_refuses_before_spawn(tmp_path, monkeypatch):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    spawns = []
    original_read = native._read_artifact

    class NoSpawn:
        def __call__(self, *args, **kwargs):
            spawns.append(args)
            raise AssertionError('worker process must not be spawned')

    def delayed_read(path, limit):
        time.sleep(0.4)
        return original_read(path, limit)

    # The end is valid at entry, but preparation (artifact read/copy)
    # crosses it: the pre-Popen re-verification must refuse and the
    # worker process must never start.
    with monkeypatch.context() as m:
        m.setattr(subprocess, 'Popen', NoSpawn())
        m.setattr(native, '_read_artifact', delayed_read)
        end = time.monotonic() + 0.15
        with pytest.raises(native.TokenizerError) as error:
            Session((pair,), runtime, operation_end=end)
        assert str(error.value) == REFUSAL_MESSAGE
    assert spawns == []


def test_session_late_readiness_refuses_and_cleans_started_worker(tmp_path, monkeypatch):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')

    class FakeFd:
        def __init__(self, fd):
            self._fd = fd

        def fileno(self):
            return self._fd

        def close(self):
            os.close(self._fd)
            self._fd = -1

    class FakeChild:
        """Bounded controlled native entry: the readiness line only."""

        def __init__(self):
            self._stdin_r, self._stdin_w = os.pipe()
            self._stdout_r, self._stdout_w = os.pipe()
            self.terminated = False
            self.waits = []
            self.stdin = FakeFd(self._stdin_w)
            self.stdout = FakeFd(self._stdout_r)

        def deliver(self):
            os.write(self._stdout_w, b'{"ready":"0.21.4"}\n')

        def poll(self):
            return None if not self.terminated else 0

        def terminate(self):
            self.terminated = True

        def wait(self, timeout=None):
            self.waits.append(timeout)
            os.close(self._stdin_r)
            os.close(self._stdout_w)

        def kill(self):
            self.terminated = True

    child = FakeChild()
    t0 = time.monotonic()
    end = t0 + 0.3
    # Clock script for the scripted world: started, pre-Popen check,
    # _read deadline check and the select argument all see t0 (before the
    # end); the post-readiness publication check sees t0 + 0.4 (past the
    # end), so the warmed session must be refused and the started worker
    # cleaned up.
    with monkeypatch.context() as m:
        def fake_popen(*args, **kwargs):
            child.deliver()
            return child

        m.setattr(subprocess, 'Popen', fake_popen)
        m.setattr(time, 'monotonic', scripted_clock([t0, t0, t0, t0,
                                                     t0 + 0.4]))
        with pytest.raises(native.TokenizerError) as error:
            Session((pair,), runtime, operation_end=end)
        assert str(error.value) == REFUSAL_MESSAGE
    assert child.terminated
    assert child.waits == [0.4]


def test_between_pair_expiry_proves_unreached_effect_and_cleanup(tmp_path, monkeypatch):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    # Ground the controlled entry: observe the two pinned pairs through the
    # ordinary isolated native session before the control takes over.
    with Session((pair,), runtime) as real:
        real_counts = [real.count('reranker_pair', p[1], p[2]) for p in PAIRS[:2]]
    assert [c.count for c in real_counts] == list(PINNED_COUNTS[:2])
    assert [c.input_sha256 for c in real_counts] == list(DIGESTS[:2])

    class ControlledSession:
        """Bounded controlled native entry over the pinned real observations."""

        def __init__(self):
            self.count_calls = 0
            self.closed = False

        def count(self, role, text, pair_value=None):
            self.count_calls += 1
            return real_counts[self.count_calls - 1]

        def close(self):
            self.closed = True

        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.close()
            return None

    controlled = ControlledSession()
    received = []
    t0 = time.monotonic()
    end = t0 + 5

    def make_session(definitions, runtime_value, operation_end):
        received.append(operation_end)
        return controlled

    # Clock script: entry check t0 (before end), pair 1 pre-exposure check
    # t0 (before end), pair 2 pre-exposure check t0 + 6 (at the end).
    with monkeypatch.context() as m:
        m.setattr(rpa, 'Session', make_session)
        m.setattr(rpa, '_monotonic', scripted_clock([t0, t0, t0 + 6]))
        with pytest.raises(rpa.PairOperationDeadline) as error:
            rpa.admit_pairs(pair, runtime, 6, PAIRS[:2], operation_end=end)
        assert str(error.value) == DEADLINE_MESSAGE
    # The valid end reached the session (its own clip would apply), the
    # later pair's native effect was unreached, no partial set was
    # released, and the refusal path closed the session.
    assert received == [end]
    assert controlled.count_calls == 1
    assert controlled.closed


def test_release_check_runs_after_bounded_cleanup(tmp_path, monkeypatch):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    with Session((pair,), runtime) as real:
        real_counts = [real.count('reranker_pair', p[1], p[2]) for p in PAIRS[:2]]
    assert [c.count for c in real_counts] == list(PINNED_COUNTS[:2])

    class CleaningSession:
        """Controlled entry: both counts before the end, cleanup crossing it."""

        def __init__(self, definitions, runtime, operation_end):
            self.operation_end = operation_end
            self.count_calls = 0
            self.closed = []

        def count(self, role, text, pair_value=None):
            self.count_calls += 1
            return real_counts[self.count_calls - 1]

        def close(self):
            # Bounded cleanup that spends the remaining clock across the end.
            rpa._monotonic()
            rpa._monotonic()
            self.closed.append(True)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.close()
            return None

    instances = []
    received = []
    t0 = time.monotonic()
    end = t0 + 5

    def make_session(definitions, runtime_value, operation_end):
        received.append(operation_end)
        instance = CleaningSession(definitions, runtime_value, operation_end)
        instances.append(instance)
        return instance

    # Clock script: entry check and both pre-exposure checks see t0
    # (before the end); the bounded cleanup and the final release check
    # see t0 + 6 (past it), so the set must not be released.
    with monkeypatch.context() as m:
        m.setattr(rpa, 'Session', make_session)
        m.setattr(rpa, '_monotonic',
                  scripted_clock([t0, t0, t0, t0 + 6, t0 + 6, t0 + 6]))
        with pytest.raises(rpa.PairOperationDeadline) as error:
            rpa.admit_pairs(pair, runtime, 6, PAIRS[:2], operation_end=end)
        assert str(error.value) == DEADLINE_MESSAGE
    session = instances[0]
    # Admitting the pairs before the end did not grant a fresh budget:
    # both counts ran before the end, cleanup ran to completion first, and
    # only then was the release refused.
    assert received == [end]
    assert session.operation_end == end
    assert session.count_calls == 2
    assert session.closed == [True]


def test_session_failure_normalization_distinguishes_elapsed_end(tmp_path, monkeypatch):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    with Session((pair,), runtime) as real:
        observation = real.count('reranker_pair', *PAIRS[0][1:])
    assert (observation.count, observation.input_sha256) == (
        PINNED_COUNTS[0], DIGESTS[0])

    class FailingSession:
        def __init__(self, definitions, runtime, operation_end, failure, closed):
            self.failure = failure
            self.closed = closed
            if failure == 'startup':
                closed.append('startup')
                raise native.TokenizerError('tokenizer session refused')

        def count(self, role, text, pair_value=None):
            if self.failure == 'count':
                raise native.TokenizerError('tokenizer session refused')
            if self.failure == 'cancel':
                raise KeyboardInterrupt()
            return observation

        def close(self):
            self.closed.append(True)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.close()
            return None

    t0 = time.monotonic()
    # (failure, end, clock script, expected outcome):
    # startup and count failures once the end actually elapsed normalize
    # to the fixed typed deadline; the same count failure under a far
    # later end keeps the unrelated native refusal; cancellation
    # propagates even past the end.
    cases = (
        ('startup', t0 + 5, [t0, t0 + 6], rpa.PairOperationDeadline),
        ('count', t0 + 5, [t0, t0, t0 + 6], rpa.PairOperationDeadline),
        ('count', t0 + 30, [t0, t0, t0], native.TokenizerError),
        ('cancel', t0 + 5, [t0, t0], KeyboardInterrupt),
    )
    for failure, end, script, expected in cases:
        closed = []

        def make_session(definitions, runtime_value, operation_end,
                         failure=failure, closed=closed):
            return FailingSession(definitions, runtime_value, operation_end,
                                  failure, closed)

        with monkeypatch.context() as m:
            m.setattr(rpa, 'Session', make_session)
            m.setattr(rpa, '_monotonic', scripted_clock(script))
            with pytest.raises(expected) as error:
                rpa.admit_pairs(pair, runtime, 6, (PAIRS[0],), operation_end=end)
            if expected is native.TokenizerError:
                assert str(error.value) == REFUSAL_MESSAGE
        # Cleanup occurred on every refusal path (the startup refusal
        # models the session's own constructor cleanup).
        assert closed


def test_session_operation_end_clips_count_deadline_real_clock(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    pair = make(paths[0], role='reranker_pair')
    session = Session((pair,), runtime, operation_end=time.monotonic() + 1.0)
    try:
        time.sleep(1.1)
        with pytest.raises(native.TokenizerError) as error:
            session.count('reranker_pair', 'hello', 'café 世界')
        assert str(error.value) == REFUSAL_MESSAGE
        # The failed count closed the session; a further count still
        # refuses and never returns an expired result.
        with pytest.raises(native.TokenizerError):
            session.count('reranker_pair', 'hello', 'café 世界')
    finally:
        session.close()
    # A finite later end on the same fixture still authorizes the exact
    # pinned observation.
    with Session((pair,), runtime, operation_end=time.monotonic() + 30) as bounded:
        observed = bounded.count('reranker_pair', 'hello', 'café 世界')
    assert (observed.count, observed.input_sha256) == (6, DIGESTS[0])
    assert observed.artifact_sha256 == ARTIFACT_SHA
