"""Query policy and lifecycle checks; explicitly fake the isolated session boundary."""
import os
from dataclasses import FrozenInstanceError
import time
from pathlib import Path

import pytest

from slaif_raggedized_helper import query_embedding as q
from test_isolated_cpu_embedding import (FIXED_CLOCK_START, FixedClock, TOKENIZER_PROBE,
                                         WORKER_PROBE, adopted_children, fixed_args,
                                         worker_probe_values)


@pytest.fixture
def fake(monkeypatch):
    class Session:
        def __init__(self, *args, **kwargs):
            self.calls = []
            self.closed = 0
        def _validate_state(self):
            pass
        def __enter__(self):
            return self
        def _enter_fixed_end(self, end):
            return self
        def close(self):
            self.closed += 1
        def encode(self, texts):
            self.calls.append(texts)
            raise ValueError('private input')
    monkeypatch.setattr(q.isolated_cpu_embedding, 'IsolatedCPUEmbeddingSession', Session)
    return q.ResidentQueryEncoder(*([None] * 7))


@pytest.mark.parametrize('text', [None, True, b'hello', '', ' \n\t', '\ud800', 'x' * 8193],
                         ids=("none", "bool", "bytes", "empty", "whitespace", "lone-surrogate",
                              "oversize"))
def test_raw_refusal_before_dispatch(fake, text):
    with fake:
        with pytest.raises(q.QueryRefused, match='refused'):
            fake.encode_query(text)
        assert fake.cleanup_owner.calls == []
        assert fake._state == 'open'


def test_sticky_failure_and_lifecycle(fake):
    with pytest.raises(q.QueryRefused):
        fake.encode_query('valid')
    with fake:
        with pytest.raises(q.QueryRefused):
            fake.__enter__()
        with pytest.raises(q.QueryRefused) as caught:
            fake.encode_query(' private ')
        assert 'private' not in str(caught.value)
        assert fake.cleanup_owner.calls == [[' private ']]
        with pytest.raises(q.QueryRefused):
            fake.encode_query('second')
    with pytest.raises(q.QueryRefused):
        fake.encode_query('later')


def test_busy_and_fork_refusal(fake, monkeypatch):
    fake._lock.acquire()
    try:
        with pytest.raises(q.QueryRefused):
            fake.close()
    finally:
        fake._lock.release()
    monkeypatch.setattr(q.os, 'getpid', lambda: os.getppid())
    with pytest.raises(q.QueryRefused):
        fake.close()


def test_result_frozen():
    result = q.QueryEmbedding(b'', '', '', '', '', b'', '', '')
    with pytest.raises(FrozenInstanceError):
        result.payload = b'other'


def test_interrupt_identity_and_owner(fake):
    class Uncooperative(BaseException):
        def __setattr__(self, name, value):
            raise RuntimeError('cannot annotate')
    original = Uncooperative()
    def fail(_):
        raise original
    fake.cleanup_owner.encode = fail
    with fake:
        with pytest.raises(Uncooperative) as caught:
            fake.encode_query('hello')
        assert caught.value is original
        assert fake.cleanup_owner.closed == 1


def test_result_validation_with_fake_session(fake, monkeypatch):
    import hashlib
    import struct
    from dataclasses import replace
    from types import SimpleNamespace
    from slaif_raggedized_helper import embedding_vectors as vectors, isolated_cpu_embedding as iso

    s = fake.cleanup_owner
    row = (1.0,) + (0.0,) * 1023
    payload = struct.pack('<1024f', *row)
    v = vectors.NormalizedVectors((row,), payload, hashlib.sha256(payload).hexdigest(),
                                  vectors.POLICY_ID)
    definition = SimpleNamespace(fingerprint=lambda: 'definition')
    s.definition = definition
    s.space = SimpleNamespace(space_id='space', definition_fingerprint='definition')
    s.execution_record = b'record'
    s.execution_fingerprint = 'actual'
    s.intended_execution_fingerprint = 'intended'
    s._worker_identity = lambda: 'worker'
    s._receipt = lambda receipt, text: None
    monkeypatch.setattr(q, 'EmbeddingExecution', lambda **kw: SimpleNamespace(
        fingerprint=lambda: 'intended'))
    monkeypatch.setattr(q.cpu_execution_contract, '_validate', lambda _: {
        'space': 'space', 'definition': 'definition', 'worker': 'worker'})
    monkeypatch.setattr(q, 'fingerprint', lambda _: 'actual')
    good = iso.EncodedBatch(v, ('receipt',), 'space', 'definition', 'intended', b'record', 'actual')
    variants = [
        replace(good, space_id='other'), replace(good, definition_fingerprint='other'),
        replace(good, execution_fingerprint='other'), replace(good, execution_record=b'other'),
        replace(good, intended_execution_fingerprint='other'),
        replace(good, vectors=replace(v, sha256='0' * 64)),
        replace(good, vectors=replace(v, policy_id='other')),
        replace(good, vectors=replace(v, rows=((True,) + row[1:],))),
        replace(good, vectors=replace(v, rows=((float('nan'),) + row[1:],))),
        replace(good, vectors=replace(v, rows=((0.5,) + row[1:],))),
        replace(good, vectors=replace(v, payload=b'\0' * 4096)),
        replace(good, receipts=()),
    ]
    fake.__enter__()
    s.encode = lambda _: good
    assert fake.encode_query(' first ').payload == payload
    for variant in variants:
        fake._state = 'open'  # each independent case uses the explicit fake boundary
        s.encode = lambda _, item=variant: item
        with pytest.raises(q.QueryRefused):
            fake.encode_query('secret')
        assert fake._state == 'refused'
    fake.close()


def test_policy_and_source_mutation_refused_before_dispatch(fake, monkeypatch):
    fake.__enter__()
    monkeypatch.setattr(q, 'POLICY_ID', 'changed')
    with pytest.raises(q.QueryRefused):
        fake.encode_query('hello')
    assert fake.cleanup_owner.calls == []
    monkeypatch.undo()
    fake._state = 'open'
    monkeypatch.setattr(q, '_source_hash', lambda: 'changed')
    with pytest.raises(q.QueryRefused):
        fake.encode_query('hello')
    assert fake.cleanup_owner.calls == []


def test_actual_pending_owner_and_uncooperative_cleanup_interrupt(tmp_path):
    from pathlib import Path
    from slaif_raggedized_helper import native_tokenizers
    from test_cpu_embedding_backend import make_tree

    _, raw, inv, definition, token = make_tree(tmp_path / 'tree')
    runtime = native_tokenizers.Runtime(Path('/runtime'), Path('/packages'), 'python3.12')
    encoder = q.ResidentQueryEncoder(raw, tmp_path / 'tree', definition, token,
                                     inv.inventory_id, runtime, runtime)

    class Uncooperative(BaseException):
        def __setattr__(self, name, value):
            raise RuntimeError('attributes rejected')

    interrupt = Uncooperative()
    class Stage:
        def __exit__(self, *args):
            raise interrupt

    actual = encoder.cleanup_owner
    stage = Stage()
    actual._stage = stage
    with pytest.raises(Uncooperative) as caught:
        encoder.close()
    assert caught.value is interrupt
    assert encoder.cleanup_owner is actual and actual._stage is stage and actual._stage_failed


def test_context_cleanup_interrupt_priority(fake):
    interrupt = KeyboardInterrupt('cleanup')
    def fail():
        raise interrupt
    fake.cleanup_owner.close = fail
    with pytest.raises(KeyboardInterrupt) as caught:
        with fake:
            raise ValueError('body')
    assert caught.value is interrupt


def test_actual_session_failure_preserves_original_uncooperative_interrupt(tmp_path, monkeypatch):
    from pathlib import Path
    from slaif_raggedized_helper import native_tokenizers
    from test_cpu_embedding_backend import make_tree

    _, raw, inv, definition, token = make_tree(tmp_path / 'tree')
    runtime = native_tokenizers.Runtime(Path('/runtime'), Path('/packages'), 'python3.12')
    encoder = q.ResidentQueryEncoder(raw, tmp_path / 'tree', definition, token,
                                     inv.inventory_id, runtime, runtime)
    actual = encoder.cleanup_owner

    class Uncooperative(BaseException):
        def __setattr__(self, name, value):
            raise RuntimeError('attributes rejected')

    original = Uncooperative()
    class Stage:
        def __exit__(self, *args):
            raise ValueError('cleanup')
    actual._stage = Stage()
    encoder._state = 'open'
    def fail(_):
        try:
            raise original
        except BaseException as error:
            actual._fail(error)
    monkeypatch.setattr(actual, 'encode', fail)
    with pytest.raises(Uncooperative) as caught:
        encoder.encode_query('hello')
    assert caught.value is original
    assert encoder.cleanup_owner is actual and actual._stage is not None


def test_earlier_handled_interrupt_not_resurrected(fake):
    with fake:
        old = KeyboardInterrupt('earlier')
        try:
            raise old
        except KeyboardInterrupt:
            with pytest.raises(q.QueryRefused):
                fake.encode_query('hello')


def _admitted_encoder(tmp_path, monkeypatch):
    import hashlib
    import json
    import time
    from pathlib import Path
    from slaif_raggedized_helper import (
        cpu_embedding_worker as cpu, embedding_tokenizer as tokenizer, native_tokenizers)
    from test_cpu_embedding_backend import make_tree

    _, raw, inv, definition, token = make_tree(tmp_path / 'tree')
    runtime = native_tokenizers.Runtime(Path('/runtime'), Path('/packages'), 'python3.12')
    calls = []

    class Native:
        # Controlled delegation boundary: the native tokenizer session child.
        def __init__(self, token_definition, native_runtime):
            self._policy = tokenizer.Policy()
            self._definition = token_definition
            self._child = None
            self._deadline = time.monotonic() + 600
            self._calls = 0
            self._input = 0
            self._output = 0

        def encode(self, text):
            calls.append('native')
            d = self._definition
            digest = hashlib.sha256(
                json.dumps([text, None], ensure_ascii=True, separators=(',', ':')).encode()
            ).hexdigest()
            return tokenizer.TokenIDReceipt(
                (1, 2), 2, d.sha256, d.backend_version, d.role, d.model_revision,
                d.preprocessing, digest, 'a' * 32)

        def close(self):
            calls.append('native-close')

    class Worker:
        # Controlled delegation boundary: the CPU embedding worker child.
        vocab_size = 20
        _child = None

        def __init__(self, manifest_bytes, path, definition, token_definition,
                     inventory, cpu_runtime, policy):
            from slaif_raggedized_helper import embedding_space

            self.space = embedding_space.admit(
                manifest_bytes, path, definition, token_definition, inventory)
            self.policy = policy
            self.profile = 'a' * 64
            self.code_fingerprint = 'b' * 64
            self.policy_fingerprint = cpu._policy_identity(policy)

        def forward_cls(self, rows):
            calls.append('forward')
            return ((1.0,) + (0.0,) * 1023,)

        def close(self):
            calls.append('worker-close')

    monkeypatch.setattr(tokenizer, 'TokenIDSession', Native)
    monkeypatch.setattr(cpu, 'CPUEmbeddingWorker', Worker)
    encoder = q.ResidentQueryEncoder(raw, tmp_path / 'tree', definition, token,
                                     inv.inventory_id, runtime, runtime)
    encoder.__enter__()
    s = encoder.cleanup_owner
    assert s._state == 'open' and encoder._state == 'open'
    assert s.execution_record == s._record_snapshot
    assert s.execution_fingerprint == s._fingerprint_snapshot
    assert s._identity == s._worker_identity()
    return encoder, s, calls


def _expected_tuple(s):
    return (s.space.space_id, s.definition.fingerprint(), q._POLICY_DIGEST,
            s.execution_fingerprint[7:])


def test_admitted_identity_reaches_session_encode_once(tmp_path, monkeypatch):
    import hashlib
    import json
    import struct

    encoder, s, calls = _admitted_encoder(tmp_path, monkeypatch)
    expected = _expected_tuple(s)
    real_encode = s.encode

    def traced(texts):
        calls.append('session-encode')
        return real_encode(texts)

    real_identity = s._worker_identity

    def gate():
        calls.append('gate')
        return real_identity()

    s.encode, s._worker_identity = traced, gate
    try:
        result = encoder._encode_expected_identity('hello', expected)
    finally:
        s.encode, s._worker_identity = real_encode, real_identity
    assert calls == ['gate', 'session-encode', 'native', 'forward', 'gate', 'gate']
    assert type(result) is q.QueryEmbedding
    assert (result.space_id, result.definition_fingerprint, result.query_policy_id,
            result.execution_fingerprint) == (
                expected[0], expected[1], expected[2], 'sha256:' + expected[3])
    assert result.execution_record == s.execution_record
    assert result.intended_execution_fingerprint == s.intended_execution_fingerprint
    assert len(result.payload) == 4096
    assert hashlib.sha256(result.payload).hexdigest() == result.payload_sha256
    assert struct.unpack('<1024f', result.payload)[0] == 1.0
    record = json.loads(s.execution_record)
    assert record['bridge'] == q.cpu_execution_contract._bridge()
    assert record['worker'] == real_identity()
    assert encoder.cleanup_owner is s and s._state == 'open' and encoder._state == 'open'


@pytest.mark.parametrize('field', [0, 1, 2, 3],
                         ids=('space', 'definition', 'policy', 'execution'))
def test_wrong_same_shape_identity_refused_before_session_encode(tmp_path, monkeypatch, field):
    encoder, s, calls = _admitted_encoder(tmp_path, monkeypatch)
    expected = list(_expected_tuple(s))
    if field == 0:
        expected[0] = ('c' if expected[0][0] != 'c' else 'd') + expected[0][1:]
    elif field == 1:
        expected[1] = 'sha256:' + 'f' * 64
    elif field == 2:
        expected[2] = 'f' * 64
    else:
        expected[3] = expected[3][:-1] + ('0' if expected[3][-1] != '0' else '1')
    wrong = tuple(expected)
    assert wrong != _expected_tuple(s)
    real_encode = s.encode

    def counted(texts):
        calls.append('session-encode')
        return real_encode(texts)

    s.encode = counted
    try:
        with pytest.raises(q.QueryRefused, match='refused'):
            encoder._encode_expected_identity('hello', wrong)
        assert calls == ['native-close', 'worker-close']
        assert encoder._state == 'refused' and encoder.cleanup_owner is s
        with pytest.raises(q.QueryRefused):
            encoder._encode_expected_identity('hello', _expected_tuple(s))
        assert calls == ['native-close', 'worker-close']
    finally:
        s.encode = real_encode


@pytest.mark.parametrize('field', ['space', 'profile', 'code', 'policy'],
                         ids=('worker-space', 'worker-profile', 'worker-code', 'worker-policy'))
def test_changed_live_worker_identity_refused_before_session_encode(
        tmp_path, monkeypatch, field):
    from slaif_raggedized_helper import embedding_space

    encoder, s, calls = _admitted_encoder(tmp_path, monkeypatch)
    expected = _expected_tuple(s)
    if field == 'space':
        s._worker.space = embedding_space.AdmittedSpace(
            'e' * 64, s.definition.fingerprint(), 'd' * 64, 'identity', 1024, 'cls', True,
            'f' * 64)
    elif field == 'profile':
        s._worker.profile = 'e' * 64
    elif field == 'code':
        s._worker.code_fingerprint = 'e' * 64
    else:
        s._worker.policy_fingerprint = 'e' * 64
    real_encode = s.encode

    def counted(texts):
        calls.append('session-encode')
        return real_encode(texts)

    s.encode = counted
    try:
        with pytest.raises(q.QueryRefused, match='refused'):
            encoder._encode_expected_identity('hello', expected)
        assert calls == ['native-close', 'worker-close']
        assert encoder._state == 'refused' and encoder.cleanup_owner is s
    finally:
        s.encode = real_encode


def test_coherent_record_fingerprint_drift_refused_before_session_encode(tmp_path, monkeypatch):
    encoder, s, calls = _admitted_encoder(tmp_path, monkeypatch)
    s._worker.code_fingerprint = 'e' * 64
    drifted_identity = s._worker_identity()
    s.execution_record, s.execution_fingerprint = q.cpu_execution_contract._record(
        s.space, s.definition, s._token_definition, drifted_identity, s._tokenizer._policy)
    expected = _expected_tuple(s)
    assert expected[3] == s.execution_fingerprint[7:]
    real_encode = s.encode

    def counted(texts):
        calls.append('session-encode')
        return real_encode(texts)

    s.encode = counted
    try:
        with pytest.raises(q.QueryRefused, match='refused'):
            encoder._encode_expected_identity('hello', expected)
        assert calls == ['native-close', 'worker-close']
        assert 'session-encode' not in calls and 'native' not in calls and 'forward' not in calls
        assert encoder._state == 'refused' and encoder.cleanup_owner is s
    finally:
        s.encode = real_encode


def test_changed_live_worker_policy_refused_before_session_encode(tmp_path, monkeypatch):
    import dataclasses
    from slaif_raggedized_helper import cpu_embedding_worker as cpu

    encoder, s, calls = _admitted_encoder(tmp_path, monkeypatch)
    expected = _expected_tuple(s)
    s._worker.policy = dataclasses.replace(
        s._worker.policy, max_rows=s._worker.policy.max_rows + 1)
    assert s._worker.policy_fingerprint == s._identity['policy']
    assert cpu._policy_identity(s._worker.policy) != s._identity['policy']
    real_encode = s.encode

    def counted(texts):
        calls.append('session-encode')
        return real_encode(texts)

    s.encode = counted
    try:
        with pytest.raises(q.QueryRefused, match='refused'):
            encoder._encode_expected_identity('hello', expected)
        assert calls == ['native-close', 'worker-close']
        assert 'session-encode' not in calls and 'native' not in calls and 'forward' not in calls
        assert encoder._state == 'refused' and encoder.cleanup_owner is s
    finally:
        s.encode = real_encode


def test_none_expected_refused_and_owner_stays_usable(tmp_path, monkeypatch):
    encoder, s, calls = _admitted_encoder(tmp_path, monkeypatch)
    expected = _expected_tuple(s)
    real_encode = s.encode

    def counted(texts):
        calls.append('session-encode')
        return real_encode(texts)

    s.encode = counted
    try:
        with pytest.raises(q.QueryRefused, match='refused'):
            encoder._encode_expected_identity('synthetic', None)
        assert calls == []
        result = encoder._encode_expected_identity('hello', expected)
        assert type(result) is q.QueryEmbedding
        assert calls == ['session-encode', 'native', 'forward']
        calls.clear()
        legacy = encoder.encode_query('again')
        assert type(legacy) is q.QueryEmbedding
        assert calls == ['session-encode', 'native', 'forward']
    finally:
        s.encode = real_encode


def test_permitted_encode_then_tampered_result_refused(tmp_path, monkeypatch):
    from dataclasses import replace

    encoder, s, calls = _admitted_encoder(tmp_path, monkeypatch)
    expected = _expected_tuple(s)
    real_encode = s.encode

    def first(texts):
        calls.append('session-encode')
        return real_encode(texts)

    s.encode = first
    try:
        assert encoder._encode_expected_identity('hello', expected) is not None
        calls.clear()

        def tampered(texts):
            calls.append('session-encode')
            last = '0' if s.execution_fingerprint[-1] != '0' else '1'
            return replace(real_encode(texts),
                           execution_fingerprint='sha256:' + last * 64)

        s.encode = tampered
        with pytest.raises(q.QueryRefused, match='refused'):
            encoder._encode_expected_identity('hello', expected)
    finally:
        s.encode = real_encode
    assert calls == ['session-encode', 'native', 'forward', 'native-close', 'worker-close']
    assert encoder._state == 'refused' and encoder.cleanup_owner is s


def test_permitted_encode_receipt_fault_refused(tmp_path, monkeypatch):
    from dataclasses import replace

    encoder, s, calls = _admitted_encoder(tmp_path, monkeypatch)
    expected = _expected_tuple(s)
    real_encode = s.encode
    real_native = s._tokenizer.encode

    def traced(texts):
        calls.append('session-encode')
        return real_encode(texts)

    def faulty(text):
        receipt = real_native(text)
        if text == 'fault':
            return replace(receipt, input_sha256='0' * 64)
        return receipt

    s.encode, s._tokenizer.encode = traced, faulty
    try:
        with pytest.raises(q.QueryRefused, match='refused'):
            encoder._encode_expected_identity('fault', expected)
    finally:
        s.encode = real_encode
        if s._tokenizer is not None:
            s._tokenizer.encode = real_native
    assert calls == ['session-encode', 'native', 'native-close', 'worker-close']
    assert encoder._state == 'refused' and encoder.cleanup_owner is s


@pytest.mark.parametrize('expected', [
    ('a' * 64, 'sha256:' + 'b' * 64, 'c' * 64, 'd' * 64, 'e' * 64),
    ('a' * 64, 'sha256:' + 'b' * 64, 'c' * 64),
    ('A' * 64, 'sha256:' + 'b' * 64, 'c' * 64, 'd' * 64),
    ('a' * 63, 'sha256:' + 'b' * 64, 'c' * 64, 'd' * 64),
    ('a' * 64, 'b' * 64, 'c' * 64, 'd' * 64),
    ('a' * 64, 'SHA256:' + 'b' * 64, 'c' * 64, 'd' * 64),
    ('a' * 64, 'sha256:' + 'b' * 64, 'c' * 64, 123),
    ('a' * 64, 'sha256:' + 'b' * 64, 'c' * 64, b'd' * 64),
    ['a' * 64, 'sha256:' + 'b' * 64, 'c' * 64, 'd' * 64],
    None,
], ids=('five-fields', 'three-fields', 'upper-space', 'short-space', 'bare-definition',
        'upper-prefix', 'int-execution', 'bytes-execution', 'list-not-tuple', 'none'))
def test_malformed_expected_identity_refused_without_dispatch(fake, expected):
    fake.__enter__()
    try:
        with pytest.raises(q.QueryRefused, match='refused'):
            fake._encode_expected_identity('hello', expected)
        assert fake.cleanup_owner.calls == []
        assert fake.cleanup_owner.closed == 0
        assert fake._state == 'open'
        with pytest.raises(q.QueryRefused):
            fake._encode_expected_identity('hello', expected)
        assert fake.cleanup_owner.calls == [] and fake.cleanup_owner.closed == 0
    finally:
        fake.close()


@pytest.mark.parametrize('text', [None, True, b'hello', '', ' \n\t', '\ud800', 'x' * 8193],
                         ids=("none", "bool", "bytes", "empty", "whitespace", "lone-surrogate",
                              "oversize"))
def test_expected_entry_raw_refusal_before_dispatch(fake, text):
    fake.__enter__()
    try:
        with pytest.raises(q.QueryRefused, match='refused') as caught:
            fake._encode_expected_identity(text, ('a' * 64, 'sha256:' + 'b' * 64, 'c' * 64,
                                                  'd' * 64))
        assert 'hello' not in str(caught.value)
        assert fake.cleanup_owner.calls == []
        assert fake._state == 'open'
    finally:
        fake.close()


def test_expected_entry_text_refusal_keeps_path_open(tmp_path, monkeypatch):
    encoder, s, calls = _admitted_encoder(tmp_path, monkeypatch)
    expected = _expected_tuple(s)
    with pytest.raises(q.QueryRefused, match='refused'):
        encoder._encode_expected_identity('', expected)
    assert calls == [] and s._state == 'open' and encoder._state == 'open'
    result = encoder._encode_expected_identity('hello', expected)
    assert type(result) is q.QueryEmbedding and calls == ['native', 'forward']


def test_expected_entry_busy_and_fork_refusal(fake, monkeypatch):
    fake.__enter__()
    try:
        identity = ('a' * 64, 'sha256:' + 'b' * 64, 'c' * 64, 'd' * 64)
        fake._lock.acquire()
        try:
            with pytest.raises(q.QueryRefused):
                fake._encode_expected_identity('hello', identity)
        finally:
            fake._lock.release()
        monkeypatch.setattr(q.os, 'getpid', lambda: os.getppid())
        with pytest.raises(q.QueryRefused):
            fake._encode_expected_identity('hello', identity)
        monkeypatch.undo()
        assert fake.cleanup_owner.calls == [] and fake._state == 'open'
    finally:
        fake.close()


def test_expected_entry_gate_interrupt_preserved_and_lock_released(tmp_path, monkeypatch):
    encoder, s, calls = _admitted_encoder(tmp_path, monkeypatch)
    expected = _expected_tuple(s)
    interrupt = KeyboardInterrupt('gate')

    def hostile():
        raise interrupt

    s._worker_identity = hostile
    with pytest.raises(KeyboardInterrupt) as caught:
        encoder._encode_expected_identity('hello', expected)
    assert caught.value is interrupt
    assert encoder._state == 'refused'
    encoder.close()
    assert s._state == 'closed' and calls == ['native-close', 'worker-close']


# ---------------------------------------------------------------------------
# Private fixed resident entry: the original end carried through the actual
# resident owner setup with real source-file hash reads and real fixed
# children; the legacy constructor and entries keep their current behavior.
# ---------------------------------------------------------------------------


@pytest.fixture
def args(tmp_path):
    from slaif_raggedized_helper import native_tokenizers
    from test_cpu_embedding_backend import make_tree

    _, raw, inv, definition, token = make_tree(tmp_path / 'tree')
    runtime = native_tokenizers.Runtime(Path('/runtime'), Path('/packages'), 'python3.12')
    return [raw, tmp_path / 'tree', definition, token, inv.inventory_id, runtime, runtime]


def source_reads(monkeypatch):
    """Count the real resident source-file hash reads without replacing them."""
    reads = []
    real = q.native_tokenizers._read_artifact
    source_path = Path(q.__file__)

    def counted(path, limit):
        if Path(path) == source_path:
            reads.append(path)
        return real(path, limit)

    monkeypatch.setattr(q.native_tokenizers, '_read_artifact', counted)
    return reads


@pytest.mark.parametrize('end', [None, '30.0', 30, True, float('nan'), float('inf'),
                                 'past', 'far'],
                         ids=('none', 'string', 'int', 'bool', 'nan', 'inf', 'past', 'far'))
def test_fixed_end_invalid_end_refused_before_source_read(monkeypatch, end):
    # The clock-relative ends are sampled at test time, never at collection.
    if end == 'past':
        end = time.monotonic() - 0.001
    elif end == 'far':
        end = time.monotonic() + 30.5
    reads = source_reads(monkeypatch)
    constructions = []
    real = q.isolated_cpu_embedding.IsolatedCPUEmbeddingSession

    def counted(*a, **k):
        constructions.append(1)
        return real(*a, **k)

    monkeypatch.setattr(q.isolated_cpu_embedding, 'IsolatedCPUEmbeddingSession', counted)
    with pytest.raises(q.QueryRefused):
        q.ResidentQueryEncoder._init_fixed_end(end, *([None] * 7))
    # The invalid end is refused before the first real source hash read and
    # before any actual isolated session construction.
    assert reads == [] and constructions == []


def test_fixed_end_late_after_source_hash_refuses_before_session(args, tmp_path, monkeypatch):
    session_args, parent, _ = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(q.time, 'monotonic', clock)
    reads = source_reads(monkeypatch)
    constructions = []
    real = q.isolated_cpu_embedding.IsolatedCPUEmbeddingSession

    def counted(*a, **k):
        constructions.append(1)
        return real(*a, **k)

    monkeypatch.setattr(q.isolated_cpu_embedding, 'IsolatedCPUEmbeddingSession', counted)
    real_source_hash = q._source_hash

    def late_source_hash():
        value = real_source_hash()
        clock.advance(5.0)
        return value

    monkeypatch.setattr(q, '_source_hash', late_source_hash)
    with pytest.raises(q.QueryRefused):
        q.ResidentQueryEncoder._init_fixed_end(FIXED_CLOCK_START + 2.0, *session_args,
                                               parent=parent)
    # The real source hash read ran once; the late observation refused before
    # the actual isolated session construction, so no child could start.
    assert len(reads) == 1 and constructions == []
    assert list(parent.iterdir()) == []


def test_fixed_end_late_after_session_preflight_tears_down_bare_session(args, tmp_path,
                                                                        monkeypatch):
    session_args, parent, _ = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(q.time, 'monotonic', clock)
    children = []
    built = []
    real = q.isolated_cpu_embedding.IsolatedCPUEmbeddingSession

    def late_preflight(*a, **k):
        session = real(*a, **k)
        built.append(session)
        clock.advance(5.0)
        return session

    with adopted_children(tmp_path, children, [], 0.15):
        monkeypatch.setattr(q.isolated_cpu_embedding, 'IsolatedCPUEmbeddingSession',
                            late_preflight)
        with pytest.raises(q.QueryRefused):
            q.ResidentQueryEncoder._init_fixed_end(FIXED_CLOCK_START + 2.0, *session_args,
                                                   parent=parent)
    # The constructed bare session was torn down by the owned attempt; the
    # session never entered, so zero child started.
    assert len(built) == 1 and built[0]._state == 'closed'
    assert built[0]._stage is None and built[0]._tokenizer is None and built[0]._worker is None
    assert children == []
    assert list(parent.iterdir()) == []


def test_fixed_end_entry_gates_refused_without_dispatch(fake, monkeypatch):
    # A standalone owner carries no fixed end: the fixed entry admits only
    # the exact owner admitted by the fixed initializer.
    with pytest.raises(q.QueryRefused):
        fake._enter_fixed_end()
    assert fake.cleanup_owner.calls == [] and fake.cleanup_owner.closed == 0
    assert fake._state == 'new'
    # The actual existing creator PID and nonblocking lock gates refuse a
    # fixed end before any dispatch or state change.
    fake._fixed_end = time.monotonic() + 10.0
    fake._lock.acquire()
    try:
        with pytest.raises(q.QueryRefused):
            fake._enter_fixed_end()
    finally:
        fake._lock.release()
    monkeypatch.setattr(q.os, 'getpid', lambda: os.getppid())
    with pytest.raises(q.QueryRefused):
        fake._enter_fixed_end()
    monkeypatch.undo()
    assert fake.cleanup_owner.calls == [] and fake.cleanup_owner.closed == 0
    assert fake._state == 'new'
    # The fixed owner's ordinary context entry runs the fixed contract; the
    # single new-state gate admits no later fixed entry.
    fake.__enter__()
    try:
        with pytest.raises(q.QueryRefused):
            fake._enter_fixed_end()
        assert fake.cleanup_owner.calls == [] and fake._state == 'open'
    finally:
        fake.close()


def test_fixed_end_entry_real_children_source_reads_and_end_continuity(args, tmp_path,
                                                                       monkeypatch):
    session_args, parent, packages = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(q.time, 'monotonic', clock)
    reads = source_reads(monkeypatch)
    op_end = FIXED_CLOCK_START + 20.0
    received = []
    children = []
    with adopted_children(
            tmp_path, children,
            [(TOKENIZER_PROBE, {}), (WORKER_PROBE, worker_probe_values(args, packages))], 0.15):
        encoder = q.ResidentQueryEncoder._init_fixed_end(op_end, *session_args, parent=parent)
        assert encoder._state == 'new' and encoder._fixed_end is op_end
        session = encoder.cleanup_owner
        assert session is not None and session._state == 'new'
        # The fixed initialization performed exactly one real source hash read.
        assert len(reads) == 1
        real_fixed = session._enter_fixed_end

        def traced(end):
            received.append(end)
            return real_fixed(end)

        monkeypatch.setattr(session, '_enter_fixed_end', traced)
        assert encoder._enter_fixed_end() is encoder
        # The same original end reached the exact isolated fixed entry
        # unchanged, and the pre-start and final genuine verifications each
        # read the real source.
        assert len(received) == 1 and received[0] is op_end
        assert len(reads) == 3
        # Exact fixed-child ownership on the real session retained by the
        # resident owner.
        assert encoder._state == 'open' and session._state == 'open'
        assert session._tokenizer._child.pid == children[0].pid
        assert session._worker._child.pid == children[1].pid
        assert any(p.name.startswith('embedding-stage-') for p in parent.iterdir())
        encoder.close()
    assert children[0].poll() is not None and children[1].poll() is not None
    assert encoder._state == 'closed' and session._state == 'closed'
    assert list(parent.iterdir()) == []
    with pytest.raises(q.QueryRefused):
        encoder.encode_query('late')


def test_fixed_entry_late_after_fixed_session_return_leaves_no_usable_owner(args, tmp_path,
                                                                            monkeypatch):
    session_args, parent, packages = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(q.time, 'monotonic', clock)
    values = worker_probe_values(args, packages)
    children = []
    with adopted_children(
            tmp_path, children,
            [(TOKENIZER_PROBE, {}), (WORKER_PROBE, values)], 0.15):
        encoder = q.ResidentQueryEncoder._init_fixed_end(FIXED_CLOCK_START + 2.0,
                                                         *session_args, parent=parent)
        session = encoder.cleanup_owner
        real_fixed = session._enter_fixed_end

        def late_return(end):
            result = real_fixed(end)
            clock.advance(5.0)
            return result

        monkeypatch.setattr(session, '_enter_fixed_end', late_return)
        with pytest.raises(q.QueryRefused):
            encoder._enter_fixed_end()
        # The genuine final end observation became late after the fixed
        # session returned with started children: no usable owner remains and
        # the real children are reaped through the owned teardown.
        assert children[0].poll() is not None and children[1].poll() is not None
        assert encoder._state == 'refused' and session._state == 'closed'
        assert session._stage is None and session._tokenizer is None and session._worker is None
        assert list(parent.iterdir()) == []
        with pytest.raises(q.QueryRefused):
            encoder._enter_fixed_end()
        with pytest.raises(q.QueryRefused):
            encoder.encode_query('late')


def test_fixed_init_absent_source_refused_before_session(args, tmp_path, monkeypatch):
    session_args, parent, _ = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(q.time, 'monotonic', clock)
    reads = source_reads(monkeypatch)
    constructions = []
    real_session = q.isolated_cpu_embedding.IsolatedCPUEmbeddingSession

    def counted(*a, **k):
        constructions.append(1)
        return real_session(*a, **k)

    monkeypatch.setattr(q.isolated_cpu_embedding, 'IsolatedCPUEmbeddingSession',
                        counted)
    monkeypatch.setattr(q, '__file__', str(tmp_path / 'absent-source.py'))
    with pytest.raises(q.QueryRefused) as caught:
        q.ResidentQueryEncoder._init_fixed_end(FIXED_CLOCK_START + 2.0, *session_args,
                                               parent=parent)
    # The real absent source path during fixed initialization surfaces the
    # fixed content-free refusal with zero session construction and zero
    # owned stage entry.
    assert caught.value.args == ('query encoder refused',)
    assert reads == [] and constructions == []
    assert list(parent.iterdir()) == []


def test_fixed_owner_late_ordinary_context_entry_zero_staging(args, tmp_path, monkeypatch):
    from slaif_raggedized_helper import embedding_staging

    session_args, parent, _ = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(q.time, 'monotonic', clock)
    encoder = q.ResidentQueryEncoder._init_fixed_end(FIXED_CLOCK_START + 2.0,
                                                     *session_args, parent=parent)
    session = encoder.cleanup_owner
    legacy_starts = []
    real_stage = embedding_staging.stage

    def observed_stage(*a, **k):
        legacy_starts.append(1)
        return real_stage(*a, **k)

    monkeypatch.setattr(embedding_staging, 'stage', observed_stage)
    clock.advance(5.0)
    with pytest.raises(q.QueryRefused):
        with encoder:
            raise AssertionError('an expired fixed owner became usable')
    # The fixed owner's ordinary context entry ran the fixed contract
    # against the original end: the late end refused before any actual
    # legacy staging, leaving no stage, no child and no usable owner.
    assert legacy_starts == []
    assert list(parent.iterdir()) == []
    assert session._state == 'closed'
    assert session._stage is None and session._tokenizer is None and session._worker is None
    assert encoder._state == 'refused'
    encoder.close()
    with pytest.raises(q.QueryRefused):
        encoder.encode_query('late')


def test_fixed_entry_late_after_final_validation_leaves_no_usable_owner(args, tmp_path,
                                                                        monkeypatch):
    session_args, parent, packages = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(q.time, 'monotonic', clock)
    values = worker_probe_values(args, packages)
    children = []
    with adopted_children(
            tmp_path, children,
            [(TOKENIZER_PROBE, {}), (WORKER_PROBE, values)], 0.15):
        encoder = q.ResidentQueryEncoder._init_fixed_end(FIXED_CLOCK_START + 2.0,
                                                         *session_args, parent=parent)
        session = encoder.cleanup_owner
        checks = []
        real_check = encoder._check

        def late_final():
            result = real_check()
            checks.append(1)
            if len(checks) == 2:
                clock.advance(5.0)
            return result

        monkeypatch.setattr(encoder, '_check', late_final)
        with pytest.raises(q.QueryRefused):
            encoder._enter_fixed_end()
        # The end became late only after the genuine final verification
        # returned: the same real teardown runs and no usable owner remains.
        assert len(checks) == 2
        assert children[0].poll() is not None and children[1].poll() is not None
        assert encoder._state == 'refused' and session._state == 'closed'
        assert session._stage is None and session._tokenizer is None and session._worker is None
        assert list(parent.iterdir()) == []
        with pytest.raises(q.QueryRefused):
            encoder._enter_fixed_end()
        with pytest.raises(q.QueryRefused):
            encoder.encode_query('late')


def test_fixed_entry_interrupt_preserved_and_real_cleanup(args, tmp_path, monkeypatch):
    session_args, parent, packages = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(q.time, 'monotonic', clock)
    values = worker_probe_values(args, packages)
    children = []
    interrupted = KeyboardInterrupt('fixed entry interrupt')
    with adopted_children(
            tmp_path, children,
            [(TOKENIZER_PROBE, {}), (WORKER_PROBE, values)], 0.15):
        encoder = q.ResidentQueryEncoder._init_fixed_end(FIXED_CLOCK_START + 20.0,
                                                         *session_args, parent=parent)
        session = encoder.cleanup_owner
        real_fixed = session._enter_fixed_end

        def interrupt_after_return(end):
            real_fixed(end)
            raise interrupted

        monkeypatch.setattr(session, '_enter_fixed_end', interrupt_after_return)
        with pytest.raises(KeyboardInterrupt) as caught:
            encoder._enter_fixed_end()
        # The first actual non-Exception identity outranks later cleanup, and
        # the started real children are reaped through the genuine teardown.
        assert caught.value is interrupted
        assert not hasattr(interrupted, 'cleanup_owner')
        assert children[0].poll() is not None and children[1].poll() is not None
        assert encoder._state == 'refused' and session._state == 'closed'
        assert session._stage is None and session._tokenizer is None and session._worker is None
        assert encoder.cleanup_owner is session
        assert list(parent.iterdir()) == []
        with pytest.raises(q.QueryRefused):
            encoder.encode_query('late')


def test_fixed_entry_interrupt_retains_pending_stage_on_owner(args, tmp_path, monkeypatch):
    from slaif_raggedized_helper import embedding_staging

    session_args, parent, packages = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(q.time, 'monotonic', clock)
    values = worker_probe_values(args, packages)
    children = []
    interrupted = KeyboardInterrupt('fixed entry interrupt')
    real_stage_fixed = embedding_staging._stage_fixed_end

    def hostile_stage(*a, **k):
        context = real_stage_fixed(*a, **k)

        class RetainingStage:
            def __enter__(self):
                return context.__enter__()

            def __exit__(self, *exc):
                raise KeyboardInterrupt('stage release interrupt')

        return RetainingStage()

    monkeypatch.setattr(embedding_staging, '_stage_fixed_end', hostile_stage)
    with adopted_children(
            tmp_path, children,
            [(TOKENIZER_PROBE, {}), (WORKER_PROBE, values)], 0.15):
        encoder = q.ResidentQueryEncoder._init_fixed_end(FIXED_CLOCK_START + 20.0,
                                                         *session_args, parent=parent)
        session = encoder.cleanup_owner
        real_fixed = session._enter_fixed_end

        def interrupt_after_return(end):
            real_fixed(end)
            raise interrupted

        monkeypatch.setattr(session, '_enter_fixed_end', interrupt_after_return)
        with pytest.raises(KeyboardInterrupt) as caught:
            encoder._enter_fixed_end()
        # The earliest interruption identity is preserved through the genuine
        # teardown, the real children are reaped, and the exact resident
        # cleanup owner remains reachable while its isolated stage still
        # needs release.
        assert caught.value is interrupted
        assert not hasattr(interrupted, 'cleanup_owner')
        assert children[0].poll() is not None and children[1].poll() is not None
        assert encoder._state == 'refused'
        assert session._state == 'closed'
        assert session._stage is not None and session._stage_failed
        assert any(p.name.startswith('embedding-stage-') for p in parent.iterdir())
        with pytest.raises(q.QueryRefused):
            encoder.close()
        assert encoder.cleanup_owner is session and session._stage is not None
        with pytest.raises(q.QueryRefused):
            encoder.encode_query('late')
