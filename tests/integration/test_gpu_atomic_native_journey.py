"""Atomic native pipe exposure through the owned GPU bridge."""

import json
import math
import os
from pathlib import Path

import pytest

from slaif_raggedized_helper import embedding_tokenizer
from slaif_raggedized_helper import isolated_gpu_embedding as bridge
from test_isolated_gpu_embedding_composition import owned_parent as owned_parent

TEXTS = ("hello", "café 世界", "hello café 世界")


@pytest.fixture
def trace_bridge(monkeypatch):
    events = []
    check = bridge.GPUTextEmbeddingSession._check
    raw_rows = bridge._raw_rows
    normalize = bridge.embedding_vectors.normalize_rows

    def observe(session):
        check(session)
        events.append(("check", session._native._child))

    def receive(*args):
        rows = raw_rows(*args)
        events.append(("response", None))
        return rows

    def normalize_rows(rows):
        vectors = normalize(rows)
        events.append(("normalized", None))
        return vectors

    monkeypatch.setattr(bridge.GPUTextEmbeddingSession, "_check", observe)
    monkeypatch.setattr(bridge, "_raw_rows", receive)
    monkeypatch.setattr(bridge.embedding_vectors, "normalize_rows", normalize_rows)
    return events


def trace_pipes(monkeypatch, session, worker, events, *, short=False):
    write = os.write
    exposures = []

    def spy(fd, data):
        child = session._native._child
        if child is not None and child.stdin is not None and fd == child.stdin.fileno():
            events.append(("native", child))
            data = bytes(data)
            bound = os.fpathconf(fd, "PC_PIPE_BUF")
            assert not os.get_blocking(fd)
            payload = data[:-1] if short and not exposures else data
            count = write(fd, payload)
            exposures.append((child, data, bound, count))
            return count
        if fd == worker._pump.stdin:
            events.append(("dispatch", None))
        return write(fd, data)

    monkeypatch.setattr(os, "write", spy)
    return exposures


def assert_released(owner, child, directory, parent_process):
    assert child.poll() is not None
    assert owner._child is None and owner._tmp is None
    assert not directory.exists()
    assert parent_process.poll() is None


@pytest.mark.parametrize("renew", [False, True], ids=["initial", "renewed"])
def test_atomic_native_group(owned_parent, monkeypatch, trace_bridge, renew):
    worker, runtime, _ = owned_parent
    predicted = bridge.predict(worker._prepared, runtime)
    with bridge.GPUTextEmbeddingSession(worker, runtime) as session:
        with embedding_tokenizer.TokenIDSession(session._definition, runtime) as scalar:
            expected = [scalar.encode(text) for text in TEXTS]
        original = session._native
        original_child = original._child
        original_dir = Path(original._tmp.name)
        if renew:
            original._calls = original._policy.max_calls
        trace_bridge.clear()
        with monkeypatch.context() as patch:
            exposures = trace_pipes(patch, session, worker, trace_bridge)
            batch = session.encode(TEXTS)
        owner = session._native
        child = owner._child
        directory = Path(owner._tmp.name)

    assert_released(owner, child, directory, worker._process)
    assert (child is not original_child) == renew
    if renew:
        assert_released(original, original_child, original_dir, worker._process)

    assert batch.execution_record == predicted.execution_record
    assert batch.execution_fingerprint == predicted.execution_fingerprint
    assert batch.native_runtime_record == predicted.native_runtime_record
    assert [(r.ids, r.count, r.input_sha256) for r in batch.receipts] == [
        (r.ids, r.count, r.input_sha256) for r in expected
    ]
    assert len(batch.vectors.rows) == len(expected)
    for row, receipt in zip(batch.vectors.rows, expected, strict=True):
        length = math.hypot(receipt.ids[0], receipt.count)
        assert tuple(row[:2]) == pytest.approx((receipt.ids[0] / length, receipt.count / length))
        assert not any(row[2:])

    assert len(exposures) == 1, "the native group must use one host write"
    exposed_child, wire, bound, written = exposures[0]
    assert exposed_child is child
    assert wire.endswith(b"\n")
    assert written == len(wire) <= bound
    frames = [json.loads(line) for line in wire.splitlines()]
    nonces = [receipt.nonce for receipt in batch.receipts]
    assert len(set(nonces)) == len(TEXTS)
    assert frames == [
        {"text": text, "nonce": nonce} for text, nonce in zip(TEXTS, nonces, strict=True)
    ]
    index = trace_bridge.index(("native", child))
    assert index > 0 and trace_bridge[index - 1] == ("check", child)
    assert trace_bridge[index + 1 :] == [
        ("check", child),
        ("dispatch", None),
        ("response", None),
        ("check", child),
        ("normalized", None),
        ("check", child),
    ]


def test_short_native_group_write_refuses_without_retry(owned_parent, monkeypatch, trace_bridge):
    worker, runtime, _ = owned_parent
    with bridge.GPUTextEmbeddingSession(worker, runtime) as session:
        owner = session._native
        child = owner._child
        directory = Path(owner._tmp.name)
        trace_bridge.clear()
        with monkeypatch.context() as patch:
            exposures = trace_pipes(patch, session, worker, trace_bridge, short=True)
            with pytest.raises(bridge.SessionRefused):
                session.encode(TEXTS)
        assert_released(owner, child, directory, worker._process)

    assert len(exposures) == 1, "a short native group write must never be retried"
    exposed_child, wire, bound, written = exposures[0]
    assert exposed_child is child
    assert wire.count(b"\n") == len(TEXTS)
    assert written == len(wire) - 1 < bound
    assert ("dispatch", None) not in trace_bridge
