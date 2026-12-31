"""Drain observations over an owned Unix socket and acknowledged work handoff."""

import os
import time
from concurrent.futures import ThreadPoolExecutor
from threading import Event

import pytest

from slaif_raggedized_helper.private_rerank_handoff import AcknowledgedRerankHandoff
from slaif_raggedized_helper.rerank_local_transport import (
    RerankLocalClient,
    RerankLocalTransport,
    RerankReadiness,
    RerankTransportRefusal,
)
from slaif_raggedized_helper.rerank_request_ownership import (
    CANCELLED,
    FAILED,
    REF_BUSY,
    RUNNING,
    STARTING,
    SUCCESS,
    Refused,
)
from slaif_raggedized_helper.rerank_wire import (
    RerankWireExecuted,
    RerankWirePair,
    RerankWireRefusal,
    RerankWireRequest,
)

MODEL = "sha256:" + "a" * 64
TOKENIZER = "sha256:" + "b" * 64


def _request(request_id):
    pair = RerankWirePair(f"pair-{request_id}", "synthetic query", "synthetic passage")
    return RerankWireRequest(request_id, MODEL, TOKENIZER, 5.0, (pair,))


@pytest.fixture
def open_lane(tmp_path, monkeypatch):
    def open_transport(observe_warm, *, clock=time.monotonic):
        root = tmp_path / "r"
        root.mkdir(mode=0o700)
        handoff = AcknowledgedRerankHandoff(observe_warm=observe_warm)
        stopped = []
        stop = handoff.stop

        def observe_stop():
            stopped.append(True)
            stop()

        monkeypatch.setattr(handoff, "stop", observe_stop)
        transport = RerankLocalTransport(
            root, os.getuid(), handoff, model_fingerprint=MODEL,
            tokenizer_fingerprint=TOKENIZER, clock=clock,
            max_inflight=2, max_connections=8,
        )
        handoff.bind(transport)
        transport.open()
        client = RerankLocalClient(
            root, expected_model_fingerprint=MODEL, expected_tokenizer_fingerprint=TOKENIZER,
        )
        opened.append((transport, client))
        return transport, client, handoff, stopped

    opened = []
    yield open_transport

    for transport, client in opened:
        client.close()
        # Test teardown runs after the synthetic effects have all returned.
        with transport._owner._lock:
            operations = tuple(transport._owner._inflight)
        for operation in operations:
            transport.abnormal(operation)
            transport.stop_ack(operation)
        assert transport.close()


def _assert_draining(transport, client):
    assert not transport.readiness()
    assert transport.status == "running"
    assert client.readiness() == RerankReadiness("running", MODEL, TOKENIZER)
    with pytest.raises(RerankTransportRefusal) as refusal:
        client.rerank(_request("new"))
    assert refusal.value.reason == "worker closed"


def _assert_stopped(transport, handoff, stopped):
    assert transport.close()
    transport.begin_drain()
    assert transport.close()
    assert transport.status == "closed"
    assert not transport.readiness()
    assert not transport.socket_path.exists()
    assert handoff.take(transport, 0) is None
    assert stopped == [True]


def test_drain_withdraws_warmth_and_keeps_earlier_delivery_reachable(open_lane):
    transport, client, handoff, stopped = open_lane(lambda: True)
    assert transport.warm()
    assert client.readiness() == RerankReadiness("warmed", MODEL, TOKENIZER)
    with ThreadPoolExecutor(max_workers=1) as requester:
        response = requester.submit(client.rerank, _request("earlier"))
        work = handoff.take(transport, 2)
        assert work is not None and work.wire == _request("earlier")
        assert not transport.close()
        assert transport.readiness()

        transport.begin_drain()
        transport.begin_drain()
        assert not transport.close()
        _assert_draining(transport, client)
        assert client.live_operations() == {work.operation: "earlier"}
        assert transport.inflight_count == 1
        assert transport.submit_result(work.operation, {"pair-earlier": 3}, 0, 0).state == SUCCESS
        reply = response.result(timeout=2)
        assert isinstance(reply, RerankWireExecuted)
        assert reply.request_id == "earlier"
        assert dict(reply.scores) == {"pair-earlier": 3.0}

    assert transport.inflight_count == 0
    _assert_draining(transport, client)
    _assert_stopped(transport, handoff, stopped)


def test_drain_keeps_cancelled_start_until_acknowledged_and_stopped(open_lane, monkeypatch):
    transport, client, handoff, stopped = open_lane(lambda: True)
    assert transport.warm()
    staged, release = Event(), Event()
    captured = []
    start = handoff.start

    def delayed_start(work):
        start(work)
        captured.append(work)
        staged.set()
        assert release.wait(3)

    monkeypatch.setattr(handoff, "start", delayed_start)
    with ThreadPoolExecutor(max_workers=1) as requester:
        response = requester.submit(client.rerank, _request("starting"))
        try:
            assert staged.wait(2)
            original, = captured
            operation = original.operation
            assert transport.state(operation) == STARTING
            transport.begin_drain()
            _assert_draining(transport, client)
            assert handoff.take(transport, 0) is None
            assert client.live_operations() == {operation: "starting"}
            client.cancel("starting", operation)
            assert transport.state(operation) == CANCELLED
            assert client.live_operations() == {}
            assert transport.stop_ack(operation) == Refused(REF_BUSY)
            assert transport.inflight_count == 1
            assert not transport.close()
        finally:
            release.set()

        assert handoff.take(transport, 2) is original
        assert transport.inflight_count == 1
        assert not transport.close()
        with pytest.raises(RerankTransportRefusal) as refusal:
            response.result(timeout=2)
        assert refusal.value.reason == "operation cancelled"
        assert stopped == []
        assert transport.stop_ack(operation) is None
        assert isinstance(transport.stop_ack(operation), Refused)

    assert transport.state(operation) == CANCELLED
    assert transport.inflight_count == 0
    _assert_stopped(transport, handoff, stopped)


@pytest.mark.parametrize("expire", [False, True], ids=["dispatch-failure", "expiry"])
def test_drain_preserves_pending_settlement(open_lane, monkeypatch, expire):
    offset = 0.0
    transport, client, handoff, stopped = open_lane(
        lambda: True, clock=lambda: time.monotonic() + offset,
    )
    pending, release = Event(), Event()
    dispatch = transport._owner.dispatch

    def delayed_dispatch():
        pending.set()
        assert release.wait(3)
        return dispatch()

    monkeypatch.setattr(transport._owner, "dispatch", delayed_dispatch)
    with ThreadPoolExecutor(max_workers=1) as requester:
        response = requester.submit(client.rerank, _request("pending"))
        try:
            assert pending.wait(2)
            assert transport.queue == ("pending",)
            assert transport.inflight_count == 0
            transport.begin_drain()
            assert not transport.close()
            assert transport.queue == ("pending",)
            _assert_draining(transport, client)
            if expire:
                offset = 6.0
        finally:
            release.set()

        if not expire:
            work = handoff.take(transport, 2)
            assert work is not None and work.wire == _request("pending")
            assert transport.state(work.operation) == RUNNING
            assert transport.abnormal(work.operation).state == FAILED
        reply = response.result(timeout=2)
        assert isinstance(reply, RerankWireRefusal)
        assert reply.reason == ("deadline exceeded" if expire else "reranker unavailable")

    assert handoff.take(transport, 0) is None
    assert transport.pending_count == transport.inflight_count == 0
    _assert_stopped(transport, handoff, stopped)


def test_successful_overlapping_warm_cannot_publish_after_drain(open_lane):
    entered, release = Event(), Event()
    observed = []

    def observe():
        observed.append(True)
        entered.set()
        assert release.wait(3)
        return True

    transport, client, handoff, stopped = open_lane(observe)
    with ThreadPoolExecutor(max_workers=1) as warmer:
        callback = warmer.submit(transport.warm)
        try:
            assert entered.wait(2)
            transport.begin_drain()
            _assert_draining(transport, client)
            assert not transport.warm()
            assert not transport.close()
            assert stopped == []
        finally:
            release.set()

        assert callback.result(timeout=2) is True
    assert not transport.warm()
    assert observed == [True]
    _assert_draining(transport, client)
    _assert_stopped(transport, handoff, stopped)
