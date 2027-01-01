"""Atomic native-frame seam with owned pipes and a synthetic reply producer."""

from contextlib import ExitStack
import hashlib
import json
import os
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import embedding_tokenizer as native
from slaif_raggedized_helper import gpu_embedding_worker as gpu
from slaif_raggedized_helper import isolated_gpu_embedding as bridge

SESSION = bridge.GPUTextEmbeddingSession
DEFINITION = SimpleNamespace(
    sha256="a" * 64, backend_version="0.21.4", role="bge_representation",
    model_revision="b" * 40, preprocessing="identity",
)


def _line(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=True).encode("ascii") + b"\n"


def _reply(frame):
    return dict(
        nonce=frame["nonce"], count=2, ids=[1, 2], version="0.21.4",
        digest=hashlib.sha256(_line([frame["text"], None])[:-1]).hexdigest(),
    )


@pytest.fixture
def seam(monkeypatch):
    with ExitStack() as stack:
        request_read, request_write = os.pipe()
        reply_read, reply_write = os.pipe()
        for fd in (request_read, reply_write):
            stack.callback(os.close, fd)
        stdin = stack.enter_context(os.fdopen(request_write, "wb"))
        stdout = stack.enter_context(os.fdopen(reply_read, "rb"))
        os.set_blocking(request_write, False)
        os.set_blocking(reply_read, False)
        child = SimpleNamespace(stdin=stdin, stdout=stdout, poll=lambda: None)
        owner = native.TokenIDSession.__new__(native.TokenIDSession)
        state = SimpleNamespace(
            exchanges=[], scalars=[], reads=[], forwarded=[], observations=[], now=100.0,
            mutation=None, chunk=16385, closes=0,
            pipe_bound=os.fpathconf(request_write, "PC_PIPE_BUF"),
        )
        owner._child = child
        owner._tmp = object()
        owner._policy = native.Policy()
        owner._definition = DEFINITION
        owner._deadline = 101.0
        owner._buffer = bytearray()
        owner._calls = owner._input = owner._output = 0
        native._OWNERS.add(owner)

        def close():
            state.closes += 1
            owner._child = owner._tmp = None
            native._OWNERS.discard(owner)

        owner.close = close
        session = SESSION.__new__(SESSION)
        record = session._admit()
        session._native = owner
        session._definition = DEFINITION
        session._vocab = 20
        session._max_rows = 128
        session._ready = b"{}"
        session._plan = bridge.PlannedContract(
            b"execution", "execution-id", b"native", "space", "definition", "intended",
        )

        def observe(session):
            state.observations.append(owner._calls)

        def forward(worker, rows):
            state.forwarded.append(rows)
            return gpu.RawCLSResult((), tuple((1.0,) + (0.0,) * 1023 for _ in rows))

        def scalar(owner, text):
            state.scalars.append(text)
            nonce = f"{len(state.scalars):032x}"
            result = _reply(dict(text=text, nonce=nonce))
            return native.TokenIDReceipt(
                (1, 2), 2, DEFINITION.sha256, DEFINITION.backend_version, DEFINITION.role,
                DEFINITION.model_revision, DEFINITION.preprocessing, result["digest"], nonce,
            )

        def write(fd, payload):
            assert fd == request_write
            assert len(payload) <= state.pipe_bound and payload.endswith(b"\n")
            frames = [json.loads(line) for line in payload.splitlines()]
            state.exchanges.append(payload)
            if state.mutation == "short":
                return len(payload) - 1
            if state.mutation == "interrupt":
                raise KeyboardInterrupt
            assert os.write(fd, payload) == len(payload)
            assert os.read(request_read, len(payload)) == payload
            replies = [_reply(frame) for frame in frames]
            if state.mutation == "extra":
                replies.append(replies[0])
            if state.mutation == "swapped":
                replies.reverse()
            if state.mutation == "duplicate":
                replies[1] = replies[0]
            if state.mutation == "malformed":
                replies[1]["count"] = True
            if state.mutation == "digest":
                replies[1]["digest"] = "0" * 64
            raw = b"".join(map(_line, replies))
            assert os.write(reply_write, raw) == len(raw)
            return len(payload)

        def read(fd, maximum):
            assert fd == reply_read
            if state.mutation == "overlong":
                return b"x" * maximum
            data = os.read(fd, min(maximum, state.chunk))
            state.reads.append(data)
            if state.mutation == "timeout":
                state.now = owner._deadline
            return data

        def pipe_bound(fd, name):
            value = os.fpathconf(fd, name)
            if state.mutation == "stale":
                owner._creator_pid = -1
            if state.mutation == "blocking":
                os.set_blocking(fd, True)
            if state.mutation == "shrunk":
                state.bounds = getattr(state, "bounds", 0) + 1
                if state.bounds > 1:
                    return value // 100
            return value

        class PipeIO:
            def __getattr__(self, name):
                return {"write": write, "read": read, "fpathconf": pipe_bound}.get(
                    name, getattr(os, name)
                )

        monkeypatch.setattr(bridge, "os", PipeIO())
        monkeypatch.setattr(bridge, "time", SimpleNamespace(monotonic=lambda: state.now))
        monkeypatch.setattr(SESSION, "_check", observe)
        monkeypatch.setattr(SESSION, "_renew", lambda *_: False)
        monkeypatch.setattr(SESSION, "_budget", lambda *_: None)
        monkeypatch.setattr(gpu.GPUEmbeddingWorker, "forward_cls", forward)
        monkeypatch.setattr(native.TokenIDSession, "encode", scalar)
        record[3] = owner
        record[4] = (object(),) + (None,) * 7 + (SESSION._guards(),)
        record[5] = (child, owner._tmp, owner._deadline, "synthetic", SESSION._pipes(child))
        try:
            yield session, owner, state
        finally:
            session.close()


@pytest.mark.parametrize("chunk", [7, 16385])
def test_atomic_group_reads_fragmented_and_coalesced_replies(seam, chunk):
    session, owner, state = seam
    state.chunk = chunk
    texts = ["line\nbreak", "café 世界"]
    result = session.encode(texts)
    assert len(state.exchanges) == 1
    assert [json.loads(line)["text"] for line in state.exchanges[0].splitlines()] == texts
    assert [r.input_sha256 for r in result.receipts] == [
        _reply(dict(text=text, nonce=""))["digest"] for text in texts
    ]
    assert len({r.nonce for r in result.receipts}) == 2
    assert (owner._calls, owner._input, owner._output) == (
        2, len(state.exchanges[0]), sum(map(len, state.reads)),
    )
    assert state.forwarded == [[[1, 2], [1, 2]]]
    assert state.observations == [0, 2, 2, 2]
    assert state.scalars == []
    assert (len(state.reads) == 1) is (chunk == 16385)


def test_atomic_boundary_uses_contiguous_measured_sizes_and_scalar_route(seam):
    session, _, state = seam
    overhead = len(_line(dict(text="", nonce="0" * 32)))
    first = "a" * (state.pipe_bound // 2 - overhead)
    second = "b" * (state.pipe_bound - state.pipe_bound // 2 - overhead)
    oversized = "x" * state.pipe_bound
    lone = second + "!"
    result = session.encode([first, second, oversized, lone, first])
    assert [len(payload) for payload in state.exchanges] == [state.pipe_bound]
    assert state.scalars == [oversized, lone, first]
    assert len(result.receipts) == 5
    assert state.forwarded == [[[1, 2]] * 5]


@pytest.mark.parametrize(
    "fault",
    ["short", "interrupt", "extra", "swapped", "duplicate", "malformed", "digest", "timeout",
     "shrunk", "blocking", "overlong", "stale"],
)
def test_group_fault_drains_without_scalar_retry_or_gpu_dispatch(seam, fault):
    session, owner, state = seam
    state.mutation = fault
    if fault == "timeout":
        state.chunk = 7
    expected = KeyboardInterrupt if fault == "interrupt" else bridge.SessionRefused
    with pytest.raises(expected):
        session.encode(["one", "two"])
    assert state.scalars == state.forwarded == []
    assert state.closes == 1 and owner._child is None
    assert len(state.exchanges) == (0 if fault in {"blocking", "shrunk", "stale"} else 1)
    if fault == "timeout":
        assert len(state.reads) == 1
