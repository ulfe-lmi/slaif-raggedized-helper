"""Pair ID release from the pinned isolated tokenizer and bounded protocol controls."""
import json
import sys
import time
from dataclasses import FrozenInstanceError
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import native_tokenizers as native
from slaif_raggedized_helper import tokenizer_session as sessions

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'unit'))
from test_native_tokenizers import make_native  # noqa: E402


_REFUSAL = '^tokenizer session refused$'
_MAX_ID = 2_147_483_647
_ROLE = 'reranker_pair'


@pytest.fixture
def definitions(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    artifact = json.loads(paths[1].read_bytes())
    artifact['model']['vocab']['hello'] = _MAX_ID
    paths[1].write_text(json.dumps(artifact), encoding='utf-8')
    return make(paths[0]), make(paths[1], role=_ROLE), runtime


def test_native_ids_keep_full_pair_order_and_count_identity(definitions):
    body, pair, runtime = definitions
    query, passage = 'hello café', '世界 hello'
    with sessions.Session((body, pair), runtime) as session:
        child = session._child
        first = session.count(_ROLE, query, passage)
        encoded = session._encode_reranker_pair(query, passage, limit=8)
        assert encoded.ids == (1, _MAX_ID, 4, 2, 2, 0, _MAX_ID, 2)
        assert encoded.count == first == native.count(pair, runtime, query, passage)
        assert encoded.count.count == len(encoded.ids)
        assert session.count('bge_body', query) == native.count(body, runtime, query)
        reversed_pair = session._encode_reranker_pair(passage, query, limit=8)
        assert reversed_pair.ids == (1, 0, _MAX_ID, 2, 2, _MAX_ID, 4, 2)
        assert reversed_pair.count.input_sha256 != first.input_sha256
        assert session.count(_ROLE, query, passage) == first
        assert session._calls == 5
        assert session._child is child
        assert str(_MAX_ID) not in repr(encoded) and query not in repr(encoded)
        with pytest.raises(FrozenInstanceError):
            encoded.ids = ()
    assert child.poll() is not None


def test_maximum_complete_native_pair_exceeds_ordinary_frame(definitions):
    _, pair, runtime = definitions
    passage = 'hello ' * 1275 + 'café'
    with sessions.Session((pair,), runtime) as session:
        before = session._output
        encoded = session._encode_reranker_pair('', passage, limit=1280)
        assert 4097 < session._output - before <= 16385
        assert encoded.ids == (1, 2, 2) + (_MAX_ID,) * 1275 + (4, 2)
        assert encoded.count == session.count(_ROLE, '', passage)
        assert encoded.count.count == 1280


def test_overlong_pair_has_count_but_worker_releases_no_ids(definitions):
    _, pair, runtime = definitions
    passage = 'hello ' * 1277
    with sessions.Session((pair,), runtime) as session:
        assert session.count(_ROLE, '', passage).count == 1281
        child, before = session._child, session._output
        with pytest.raises(native.TokenizerError, match=_REFUSAL):
            session._encode_reranker_pair('', passage, limit=1280)
        assert session._output == before
        assert child.poll() is not None


def test_limit_one_accepts_one_native_id(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    artifact = json.loads(paths[0].read_bytes())
    artifact['post_processor'] = None
    paths[0].write_text(json.dumps(artifact), encoding='utf-8')
    with sessions.Session((make(paths[0], role=_ROLE),), runtime) as session:
        encoded = session._encode_reranker_pair('', 'hello', limit=1)
        assert encoded.ids == (3,)
        assert encoded.count == session.count(_ROLE, '', 'hello')


@pytest.mark.parametrize(('query', 'passage', 'limit'), [
    ('hello', '', True), ('hello', '', 0), ('hello', '', 1281), ('hello', '', 7.0),
    ('hello', '', '7'), ('hello', '', None), ('hello', None, 7), (False, '', 7),
])
def test_invalid_pair_calls_refuse_before_write(definitions, query, passage, limit):
    _, pair, runtime = definitions
    with sessions.Session((pair,), runtime) as session:
        child = session._child
        with pytest.raises(native.TokenizerError, match=_REFUSAL):
            session._encode_reranker_pair(query, passage, limit=limit)
        assert session._input == 0
        assert child.poll() is not None


def test_body_definition_cannot_supply_pair_ids(definitions):
    body, _, runtime = definitions
    with sessions.Session((body,), runtime) as session:
        child = session._child
        with pytest.raises(native.TokenizerError, match=_REFUSAL):
            session._encode_reranker_pair('hello', '', limit=5)
        assert session._input == 0
        assert child.poll() is not None


@pytest.mark.parametrize('change', [
    {'ids': [True, 3, 2, 2, 2]}, {'ids': [1, -1, 2, 2, 2]},
    {'ids': [1, _MAX_ID + 1, 2, 2, 2]}, {'ids': [1, 3.0, 2, 2, 2]},
    {'ids': [1, 3, 2, 2]}, {'ids': '1,3,2,2,2'},
    {'count': 6, 'ids': [1, 3, 2, 2, 2, 2]}, {'count': True},
    {'nonce': 'wrong'}, {'role': 'bge_body'}, {'artifact': True}, {'artifact': 1},
    {'digest': 'wrong'}, {'version': '0.23.1'}, {'extra': 1}, {},
], ids=[
    'bool-id', 'negative-id', 'large-id', 'float-id', 'count-mismatch', 'ids-type',
    'over-limit', 'bool-count', 'nonce', 'role', 'bool-artifact', 'artifact',
    'digest', 'version', 'extra-field', 'count-only-reply',
])
def test_malformed_pair_reply_closes_worker(definitions, monkeypatch, change):
    _, pair, runtime = definitions
    with sessions.Session((pair,), runtime) as session:
        child = session._child
        read = session._read

        def malformed(*args):
            reply = json.loads(read(*args))
            reply.update(change)
            if not change:
                del reply['ids']
            return json.dumps(reply).encode()

        monkeypatch.setattr(session, '_read', malformed)
        with pytest.raises(native.TokenizerError, match=_REFUSAL):
            session._encode_reranker_pair('hello', '', limit=5)
        assert child.poll() is not None


@pytest.mark.parametrize('payload', [b'\xff', b'{"ids":NaN}', b'{"ids":[],"ids":[]}'])
def test_invalid_pair_json_closes_worker(definitions, monkeypatch, payload):
    _, pair, runtime = definitions
    with sessions.Session((pair,), runtime) as session:
        child = session._child
        read = session._read

        def malformed(*args):
            read(*args)
            return payload

        monkeypatch.setattr(session, '_read', malformed)
        with pytest.raises(native.TokenizerError, match=_REFUSAL):
            session._encode_reranker_pair('hello', '', limit=5)
        assert child.poll() is not None


@pytest.mark.parametrize(('pair_ids', 'size', 'accepted'), [
    (False, 4096, True), (False, 4097, False), (True, 16384, True), (True, 16385, False),
], ids=['count-exact', 'count-over', 'ids-exact', 'ids-over'])
def test_pipe_reply_frame_limits(definitions, monkeypatch, pair_ids, size, accepted):
    _, pair, runtime = definitions
    # This synthetic peer controls line size while preserving valid correlation and JSON.
    peer = """
import hashlib, json, sys
print('{"ready":"0.21.4"}', flush=True)
request = json.loads(sys.stdin.buffer.readline())
reply = {key: request[key] for key in ('nonce', 'role', 'artifact')}
inputs = json.dumps([request['text'], request['pair']], separators=(',', ':')).encode()
reply.update(count=5, digest=hashlib.sha256(inputs).hexdigest(), version='0.21.4')
if 'pair_id_limit' in request:
    reply['ids'] = [1, 3, 2, 2, 2]
print(json.dumps(reply).ljust(int(sys.argv[1])), flush=True)
"""
    popen = sessions.subprocess.Popen
    monkeypatch.setattr(sessions.subprocess, 'Popen',
                        lambda argv, **kwargs: popen([sys.executable, '-B', '-c', peer, str(size)],
                                                    **kwargs))
    with sessions.Session((pair,), runtime) as session:
        def request():
            if pair_ids:
                return session._encode_reranker_pair('hello', '', limit=5).count
            return session.count(_ROLE, 'hello', '')

        if accepted:
            assert request().count == 5
        else:
            with pytest.raises(native.TokenizerError, match=_REFUSAL):
                request()


@pytest.mark.parametrize(('quota', 'exhausted'), [
    ('_calls', 16_384), ('_input', 32_000_000), ('_output', 4_000_000),
], ids=['calls', 'input-bytes', 'output-bytes'])
def test_pair_ids_share_session_budgets(definitions, quota, exhausted):
    _, pair, runtime = definitions
    with sessions.Session((pair,), runtime) as session:
        child = session._child
        session.count(_ROLE, 'hello', '')
        setattr(session, quota, exhausted)
        with pytest.raises(native.TokenizerError, match=_REFUSAL):
            session._encode_reranker_pair('hello', '', limit=5)
        assert child.poll() is not None


@pytest.mark.parametrize('late_reply', [False, True], ids=['before-write', 'after-reply'])
def test_pair_ids_keep_the_original_operation_end(definitions, monkeypatch, late_reply):
    _, pair, runtime = definitions
    end = time.monotonic() + 10
    with sessions.Session((pair,), runtime, operation_end=end) as session:
        child = session._child
        clock = SimpleNamespace(monotonic=lambda: end - 1)
        monkeypatch.setattr(sessions, 'time', clock)
        if late_reply:
            read = session._read

            def late(*args):
                assert args[0] == end
                reply = read(*args)
                clock.monotonic = lambda: end
                return reply

            monkeypatch.setattr(session, '_read', late)
        else:
            clock.monotonic = lambda: end
        before = session._output
        with pytest.raises(native.TokenizerError, match=_REFUSAL):
            session._encode_reranker_pair('hello', '', limit=5)
        assert (session._output > before) is late_reply
        assert child.poll() is not None


def test_pair_ids_preserve_interruption_and_cleanup(definitions, monkeypatch):
    _, pair, runtime = definitions
    interruption = KeyboardInterrupt()
    with sessions.Session((pair,), runtime) as session:
        child = session._child

        def interrupted(*args):
            raise interruption

        monkeypatch.setattr(session, '_read', interrupted)
        with pytest.raises(KeyboardInterrupt) as caught:
            session._encode_reranker_pair('hello', '', limit=5)
        assert caught.value is interruption
        assert child.poll() is not None
