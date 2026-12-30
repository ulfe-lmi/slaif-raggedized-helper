"""Scored operation tests over the actual private socket and native tokenizer."""

from __future__ import annotations

import asyncio
import os
import sys
import time
from concurrent.futures import CancelledError, ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from queue import Queue
from threading import Event
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_rerank_operation as operation
from slaif_raggedized_helper import private_rerank_scoring as scoring
from slaif_raggedized_helper import rerank_pair_admission as admission
from slaif_raggedized_helper.rerank_local_transport import (
    RerankLocalClient,
    RerankLocalTransport,
    RerankTransportRefusal,
)
from slaif_raggedized_helper.rerank_request_ownership import (
    CANCELLED,
    EXPIRED,
    FAILED,
    RUNNING,
    STARTING,
    SUCCESS,
)
from slaif_raggedized_helper.rerank_wire import (
    RerankWireExecuted,
    RerankWirePair,
    RerankWireRequest,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_native_tokenizers import make_native  # noqa: E402

MODEL = "sha256:" + "a" * 64
MARKER = "synthetic non-authoritative marker"


@pytest.fixture
def native_config(tmp_path):
    artifacts, runtime, make = make_native(tmp_path)
    return make(artifacts[0], role="reranker_pair"), runtime


class Collaborator:
    def __init__(self, hold_start):
        self.started = Queue()
        self.cancelled = Queue()
        self.release_start = Event()
        if not hold_start:
            self.release_start.set()

    def start(self, work):
        self.started.put_nowait(work)
        assert self.release_start.wait(3)

    def cancel(self, work):
        self.cancelled.put_nowait(work)

    def warm(self):
        pass

    def stop(self):
        pass


def _wait_for(check):
    end = time.monotonic() + 3
    while not check():
        assert time.monotonic() < end
        time.sleep(0.001)


@contextmanager
def _roundtrip(root, native_config, *, clock=time.monotonic, hold_start=False):
    definition, _ = native_config
    passages = ("café 世界", "hello", MARKER, "世界", "hello café")
    request = RerankWireRequest(
        "synthetic-scored-operation",
        MODEL,
        "sha256:" + admission.definition_fingerprint(definition),
        8.0,
        tuple(RerankWirePair(f"pair-{i}", "hello", passage) for i, passage in enumerate(passages)),
    )
    root.mkdir(mode=0o700)
    collaborator = Collaborator(hold_start)
    transport = RerankLocalTransport(
        root, os.getuid(), collaborator, clock=clock, model_fingerprint=MODEL,
        tokenizer_fingerprint=request.tokenizer_fingerprint,
    )
    client = RerankLocalClient(
        root, expected_model_fingerprint=MODEL,
        expected_tokenizer_fingerprint=request.tokenizer_fingerprint,
    )
    transport.open()
    try:
        with ThreadPoolExecutor(max_workers=1) as pool:
            reply = pool.submit(client.rerank, request)
            work = collaborator.started.get(timeout=3)
            try:
                if not hold_start:
                    _wait_for(lambda: transport.state(work.operation) == RUNNING)
                yield transport, client, collaborator, work, reply
            finally:
                collaborator.release_start.set()
                # Test teardown runs after any test-owned scoring thread joined.
                if transport.inflight_count:
                    _wait_for(lambda: transport.state(work.operation) != STARTING)
                    transport.abnormal(work.operation)
                    transport.stop_ack(work.operation)
    finally:
        assert transport.close()


def _run(transport, work, native_config, score_batch):
    definition, runtime = native_config
    return operation.run_scored_operation(
        transport, work, expected_model_fingerprint=MODEL, definition=definition, runtime=runtime,
        pair_limit=12, batch_size=2, score_batch=score_batch,
    )


def _scores(batch):
    return tuple((pair.pair_id, -float(pair.count.count)) for pair in reversed(batch))


def _watch(monkeypatch, transport, method):
    calls = []
    real = getattr(transport, method)

    def record(*args):
        calls.append(args)
        return real(*args)

    monkeypatch.setattr(transport, method, record)
    return calls


def test_complete_native_scores_use_one_delivery_and_observed_times(
    tmp_path, native_config, monkeypatch,
):
    clock = SimpleNamespace(now=time.monotonic())
    batches = []
    admissions = []
    real_admit = admission.admit_pairs

    def admit(definition, runtime, limit, pairs, operation_end):
        assert operation_end is work.deadline
        assert pairs == tuple((p.pair_id, p.query, p.passage) for p in work.wire.pairs)
        observed = real_admit(definition, runtime, limit, pairs, operation_end)
        admissions.append(tuple(p.count for p in observed))
        return observed

    def score(batch):
        assert len(admissions) == 1
        batches.append(tuple(p.pair_id for p in batch))
        clock.now += 0.125
        return _scores(batch)

    monkeypatch.setattr(admission, "admit_pairs", admit)
    with _roundtrip(tmp_path / "s", native_config, clock=lambda: clock.now) as lane:
        transport, _, _, work, reply = lane
        deliveries = _watch(monkeypatch, transport, "submit_result")
        clock.now += 0.25
        assert _run(transport, work, native_config, score) == SUCCESS
        executed = reply.result(timeout=3)
        assert transport.inflight_count == 0
        assert transport.state(work.operation) == SUCCESS
        with pytest.raises(operation.RerankOperationError):
            _run(transport, work, native_config, score)

    expected = dict(zip(work.wire.pair_ids, (-6.0, -5.0, -9.0, -5.0, -6.0), strict=True))
    assert batches == [work.wire.pair_ids[:2], work.wire.pair_ids[2:4], work.wire.pair_ids[4:]]
    assert deliveries == [(work.operation, expected, 0.25, 0.375)]
    assert type(executed) is RerankWireExecuted
    assert (executed.request_id, executed.model_fingerprint) == (work.request_id, MODEL)
    assert dict(executed.scores) == expected
    assert (executed.queue_seconds, executed.compute_seconds) == (0.25, 0.375)


def test_equal_live_operation_strings_and_copied_work_cannot_cross_the_binding(
    tmp_path, native_config, monkeypatch,
):
    now = time.monotonic()

    def clock():
        return now

    with (_roundtrip(tmp_path / "a", native_config, clock=clock) as left,
          _roundtrip(tmp_path / "b", native_config, clock=clock) as right):
        a, _, _, work_a, reply_a = left
        b, _, _, work_b, reply_b = right
        assert work_a.operation == work_b.operation
        assert work_a.request == work_b.request and work_a.request is not work_b.request
        assert work_a.wire == work_b.wire and work_a.wire is not work_b.wire
        effects = [_watch(monkeypatch, t, name) for t in (a, b)
                   for name in ("submit_result", "stop_ack", "abnormal")]
        calls = []
        mismatches = (
            (b, work_a), (a, work_b),
            (a, replace(work_a, request=replace(work_a.request))),
            (a, replace(work_a, wire=replace(work_a.wire))),
            (a, replace(work_a, wire=work_b.wire)),
        )
        for transport, work in mismatches:
            with pytest.raises(operation.RerankOperationError, match="association refused") as exc:
                _run(transport, work, native_config, calls.append)
            assert MARKER not in repr(exc.value)
        assert not calls and not any(effects)
        assert a.inflight_count == b.inflight_count == 1
        assert a.state(work_a.operation) == b.state(work_b.operation) == RUNNING
        assert _run(a, work_a, native_config, _scores) == SUCCESS
        assert b.state(work_b.operation) == RUNNING
        assert _run(b, work_b, native_config, _scores) == SUCCESS
        assert a.inflight_count == b.inflight_count == 0
        assert type(reply_a.result(timeout=3)) is RerankWireExecuted
        assert type(reply_b.result(timeout=3)) is RerankWireExecuted


@pytest.mark.parametrize("cancel_during_start", [False, True])
def test_start_must_be_acknowledged_even_after_cancellation(
    tmp_path, native_config, monkeypatch, cancel_during_start,
):
    with _roundtrip(tmp_path / "s", native_config, hold_start=True) as lane:
        transport, client, collaborator, work, reply = lane
        acks = _watch(monkeypatch, transport, "stop_ack")
        calls = []
        assert transport.state(work.operation) == STARTING
        if cancel_during_start:
            client.cancel(work.request_id, work.operation)
            assert transport.state(work.operation) == CANCELLED
        with pytest.raises(operation.RerankOperationError, match="start unacknowledged"):
            _run(transport, work, native_config, calls.append)
        assert not calls and not acks and transport.inflight_count == 1
        if cancel_during_start:
            assert client.live_operations() == {}
            with pytest.raises(operation.RerankOperationError, match="start unacknowledged"):
                _run(transport, work, native_config, calls.append)
            assert transport.inflight_count == 1 and not acks

        collaborator.release_start.set()
        if cancel_during_start:
            cancelled = collaborator.cancelled.get(timeout=3)
            assert cancelled.request is work.request
            assert _run(transport, work, native_config, calls.append) == CANCELLED
            assert acks == [(work.operation,)] and not calls
            with pytest.raises(RerankTransportRefusal, match="operation cancelled"):
                reply.result(timeout=3)
        else:
            _wait_for(lambda: transport.state(work.operation) == RUNNING)
            assert _run(transport, work, native_config, _scores) == SUCCESS
            assert type(reply.result(timeout=3)) is RerankWireExecuted
        assert transport.inflight_count == 0


@pytest.mark.parametrize("terminal", [CANCELLED, EXPIRED])
def test_pruned_acknowledged_terminal_handoff_only_acknowledges_stop(
    tmp_path, native_config, monkeypatch, terminal,
):
    clock = SimpleNamespace(now=time.monotonic())
    with _roundtrip(tmp_path / "s", native_config, clock=lambda: clock.now) as lane:
        transport, client, _, work, reply = lane
        deliveries = _watch(monkeypatch, transport, "submit_result")
        acks = _watch(monkeypatch, transport, "stop_ack")
        failures = _watch(monkeypatch, transport, "abnormal")
        calls = []

        def unexpected_score(*args, **kwargs):
            calls.append((args, kwargs))
            pytest.fail("the terminal handoff reached scoring")

        monkeypatch.setattr(operation, "score_admitted_work", unexpected_score)
        if terminal == CANCELLED:
            client.cancel(work.request_id, work.operation)
        else:
            clock.now = work.deadline
            _wait_for(lambda: transport.state(work.operation) == EXPIRED)
        assert transport.state(work.operation) == terminal
        assert client.live_operations() == {}
        assert work.operation not in transport._ops
        assert transport.inflight_count == 1

        copied = replace(work, request=replace(work.request))
        with pytest.raises(operation.RerankOperationError, match="association refused"):
            _run(transport, copied, native_config, calls.append)
        assert transport.inflight_count == 1 and not acks
        assert _run(transport, work, native_config, calls.append) == terminal
        assert transport.state(work.operation) == terminal
        assert transport.inflight_count == 0 and transport.results(work.owner) == {}
        assert acks == [(work.operation,)] and not (calls or deliveries or failures)
        if terminal == CANCELLED:
            with pytest.raises(RerankTransportRefusal, match="operation cancelled"):
                reply.result(timeout=3)
        else:
            assert reply.result(timeout=3).reason == "deadline exceeded"


@pytest.mark.parametrize("terminal", [CANCELLED, EXPIRED])
def test_terminal_during_second_batch_keeps_slot_until_batch_stops(
    tmp_path, native_config, monkeypatch, terminal,
):
    clock = SimpleNamespace(now=time.monotonic())
    monkeypatch.setattr(scoring, "_monotonic", lambda: clock.now)
    entered, release = Event(), Event()
    batches = []

    def score(batch):
        batches.append(tuple(pair.pair_id for pair in batch))
        if len(batches) == 2:
            entered.set()
            assert release.wait(3)
        return _scores(batch)

    with _roundtrip(tmp_path / "s", native_config, clock=lambda: clock.now) as lane:
        transport, client, _, work, reply = lane
        deliveries = _watch(monkeypatch, transport, "submit_result")
        acks = _watch(monkeypatch, transport, "stop_ack")
        failures = _watch(monkeypatch, transport, "abnormal")
        with ThreadPoolExecutor(max_workers=1) as pool:
            completed = pool.submit(_run, transport, work, native_config, score)
            try:
                assert entered.wait(3)
                with pytest.raises(operation.RerankOperationError, match="already claimed"):
                    _run(transport, work, native_config, score)
                if terminal == CANCELLED:
                    client.cancel(work.request_id, work.operation)
                else:
                    clock.now = work.deadline
                    _wait_for(lambda: transport.state(work.operation) == EXPIRED)
                assert transport.state(work.operation) == terminal
                assert transport.inflight_count == 1
                assert not completed.done() and not acks
                assert transport.results(work.owner) == {}
                assert client.live_operations() == {}
                with pytest.raises(operation.RerankOperationError, match="already claimed"):
                    _run(transport, work, native_config, score)
                assert transport.inflight_count == 1 and not acks
            finally:
                release.set()
            assert completed.result(timeout=3) == terminal
        assert batches == [work.wire.pair_ids[:2], work.wire.pair_ids[2:4]]
        assert not deliveries and not failures and acks == [(work.operation,)]
        assert transport.inflight_count == 0 and transport.results(work.owner) == {}
        if terminal == CANCELLED:
            with pytest.raises(RerankTransportRefusal, match="operation cancelled"):
                reply.result(timeout=3)
        else:
            assert reply.result(timeout=3).reason == "deadline exceeded"


def test_score_observes_deadline_without_ticking_another_operation(
    tmp_path, native_config, monkeypatch,
):
    clock = SimpleNamespace(now=time.monotonic())
    monkeypatch.setattr(scoring, "_monotonic", lambda: clock.now)

    def score(batch):
        clock.now = work.deadline
        return _scores(batch)

    with _roundtrip(tmp_path / "s", native_config, clock=lambda: clock.now) as lane:
        transport, client, collaborator, work, reply = lane
        monkeypatch.setattr(transport._owner, "process_deadlines", lambda: ())
        deliveries = _watch(monkeypatch, transport, "submit_result")
        acks = _watch(monkeypatch, transport, "stop_ack")
        other_request = replace(work.wire, request_id="synthetic-other-operation")
        with ThreadPoolExecutor(max_workers=1) as pool:
            other_reply = pool.submit(client.rerank, other_request)
            other = collaborator.started.get(timeout=3)
            try:
                _wait_for(lambda: transport.state(other.operation) == RUNNING)
                assert other.deadline == work.deadline
                assert _run(transport, work, native_config, score) == EXPIRED
                assert transport.state(other.operation) == RUNNING
                assert transport.inflight_count == 1
            finally:
                transport.abnormal(other.operation)
            assert other_reply.result(timeout=3).reason == "reranker unavailable"
        assert not deliveries and acks == [(work.operation,)]
        assert transport.inflight_count == 0 and transport.results(work.owner) == {}
        assert reply.result(timeout=3).reason == "deadline exceeded"


@pytest.mark.parametrize("terminal", [CANCELLED, EXPIRED])
def test_owner_terminal_wins_at_delivery(tmp_path, native_config, monkeypatch, terminal):
    clock = SimpleNamespace(now=time.monotonic())
    with _roundtrip(tmp_path / "s", native_config, clock=lambda: clock.now) as lane:
        transport, client, _, work, reply = lane
        real_submit = transport.submit_result
        deliveries = []
        acks = _watch(monkeypatch, transport, "stop_ack")
        failures = _watch(monkeypatch, transport, "abnormal")
        monkeypatch.setattr(transport._owner, "process_deadlines", lambda: ())

        def deliver(operation_id, scores, queue_seconds, compute_seconds):
            deliveries.append((operation_id, tuple(scores)))
            if terminal == CANCELLED:
                client.cancel(work.request_id, work.operation)
            else:
                clock.now = work.deadline
            return real_submit(operation_id, scores, queue_seconds, compute_seconds)

        monkeypatch.setattr(transport, "submit_result", deliver)
        assert _run(transport, work, native_config, _scores) == terminal
        assert deliveries == [(work.operation, work.wire.pair_ids)]
        assert not failures and acks == [(work.operation,)]
        assert transport.inflight_count == 0 and transport.results(work.owner) == {}
        if terminal == CANCELLED:
            with pytest.raises(RerankTransportRefusal, match="operation cancelled"):
                reply.result(timeout=3)
        else:
            assert reply.result(timeout=3).reason == "deadline exceeded"


@pytest.mark.parametrize(
    "fault",
    [
        OSError,
        KeyboardInterrupt,
        SystemExit,
        asyncio.CancelledError,
        CancelledError,
        InterruptedError,
    ],
)
def test_second_batch_failure_or_interruption_cleans_before_return(
    tmp_path, native_config, monkeypatch, fault,
):
    failure = fault(MARKER)
    batches = []

    def score(batch):
        batches.append(tuple(pair.pair_id for pair in batch))
        if len(batches) == 2:
            raise failure
        return _scores(batch)

    with _roundtrip(tmp_path / "s", native_config) as lane:
        transport, _, _, work, reply = lane
        deliveries = _watch(monkeypatch, transport, "submit_result")
        failures = _watch(monkeypatch, transport, "abnormal")
        acks = _watch(monkeypatch, transport, "stop_ack")
        if fault is OSError:
            assert _run(transport, work, native_config, score) == FAILED
        else:
            with pytest.raises(fault) as caught:
                _run(transport, work, native_config, score)
            assert caught.value is failure
        assert batches == [work.wire.pair_ids[:2], work.wire.pair_ids[2:4]]
        assert not deliveries and not acks and failures == [(work.operation,)]
        assert transport.state(work.operation) == FAILED
        assert transport.inflight_count == 0 and transport.results(work.owner) == {}
        refused = reply.result(timeout=3)
        assert refused.reason == "reranker unavailable" and MARKER not in repr(refused)
