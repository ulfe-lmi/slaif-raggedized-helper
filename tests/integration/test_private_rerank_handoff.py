"""Acknowledged handoff controls over disposable private Unix sockets."""

import os
import time
from concurrent.futures import CancelledError, ThreadPoolExecutor
from dataclasses import replace
from threading import Event

import pytest

from slaif_raggedized_helper.private_rerank_handoff import (
    AcknowledgedRerankHandoff,
    RerankHandoffError,
)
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
    Outcome,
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
    return RerankWireRequest(
        request_id,
        MODEL,
        TOKENIZER,
        5.0,
        (RerankWirePair(f"pair-{request_id}", f"query {request_id}", "synthetic passage"),),
    )


def _wait_for(check):
    end = time.monotonic() + 2
    while not check():
        assert time.monotonic() < end
        time.sleep(0.002)


@pytest.fixture
def loopback(tmp_path):
    transports = []

    def open_lane(name="a", *, observe_warm=None, clock=time.monotonic, max_inflight=2):
        root = tmp_path / name
        root.mkdir(mode=0o700)
        handoff = AcknowledgedRerankHandoff(observe_warm=observe_warm)
        transport = RerankLocalTransport(
            root, os.getuid(), handoff, model_fingerprint=MODEL,
            tokenizer_fingerprint=TOKENIZER, clock=clock, max_inflight=max_inflight,
        )
        handoff.bind(transport)
        transports.append(transport)
        transport.open()
        client = RerankLocalClient(
            root, expected_model_fingerprint=MODEL, expected_tokenizer_fingerprint=TOKENIZER,
        )
        return transport, client, handoff

    yield open_lane

    for transport in transports:
        # Test-only teardown after all external consumer/test callbacks have exited.
        with transport._owner._lock:
            operations = tuple(transport._owner._inflight)
        for operation in operations:
            transport.abnormal(operation)
            transport.stop_ack(operation)
        assert transport.close()


def test_overlapping_work_transfers_exact_objects_once_with_owner_backpressure(
    loopback, monkeypatch,
):
    transport, client, handoff = loopback()
    captured = []
    start = handoff.start

    def capture(work):
        captured.append(work)
        start(work)

    monkeypatch.setattr(handoff, "start", capture)
    with ThreadPoolExecutor(max_workers=2) as pool:
        first_reply = pool.submit(client.rerank, _request("first"))
        first = handoff.take(transport, 2)
        assert first is captured[0]
        assert transport.state(first.operation) == RUNNING
        second_reply = pool.submit(client.rerank, _request("second"))
        _wait_for(lambda: len(captured) == 2)
        assert transport.inflight_count == 2
        assert transport.pending_count == 0
        assert not transport.close()
        with pytest.raises(RerankTransportRefusal, match="admission refused"):
            client.rerank(_request("overflow"))

        assert first.wire == _request("first")
        assert first.deadline is first.request.deadline
        assert transport.submit_result(first.operation, {"pair-first": -1}, 0, 0).state == SUCCESS
        second = handoff.take(transport, 2)
        assert second is captured[1]
        assert second.wire == _request("second")
        assert second.request is not first.request
        assert handoff.take(transport, 0) is None
        assert not handoff._staged
        assert transport.submit_result(second.operation, {"pair-second": 2}, 0, 0).state == SUCCESS
        for reply, work, value in ((first_reply, first, -1), (second_reply, second, 2)):
            executed = reply.result(timeout=2)
            assert isinstance(executed, RerankWireExecuted)
            assert executed.request_id == work.request_id
            assert dict(executed.scores) == {work.wire.pair_ids[0]: value}

    assert transport.inflight_count == 0
    assert len(captured) == 2


@pytest.mark.parametrize(
    "terminal", [None, CANCELLED, EXPIRED], ids=["running", "cancel", "expiry"],
)
def test_transfer_waits_for_owner_ack_even_if_discovery_prunes_terminal_wire(
    loopback, monkeypatch, terminal,
):
    offset = 0.0
    transport, client, handoff = loopback(clock=lambda: time.monotonic() + offset)
    at_ack, release = Event(), Event()
    captured = []
    acknowledge = transport._owner._start_ack
    start = handoff.start

    def capture(work):
        captured.append(work)
        start(work)

    def gated_ack(operation, request):
        at_ack.set()
        assert release.wait(3)
        return acknowledge(operation, request)

    monkeypatch.setattr(handoff, "start", capture)
    monkeypatch.setattr(transport._owner, "_start_ack", gated_ack)
    with ThreadPoolExecutor(max_workers=1) as pool:
        response = pool.submit(client.rerank, _request("gated"))
        try:
            assert at_ack.wait(2)
            original, = captured
            operation = original.operation
            deadline = original.deadline
            assert transport.state(operation) == STARTING
            assert handoff.take(transport, 0.035) is None
            assert client.live_operations() == {operation: "gated"}
            if terminal == CANCELLED:
                client.cancel("gated", operation)
            elif terminal == EXPIRED:
                offset = 6.0
                assert transport._owner.process_deadlines() == (operation,)
            if terminal is not None:
                assert transport.state(operation) == terminal
                assert client.live_operations() == {}
                assert operation not in transport._ops
                assert isinstance(transport.stop_ack(operation), Refused)
                assert handoff.take(transport, 0) is None
            assert transport.inflight_count == 1
            assert not transport.close()
        finally:
            release.set()

        work = handoff.take(transport, 2)
        assert work is original and work.deadline is deadline
        assert work.wire == _request("gated")
        assert handoff.take(transport, 0) is None
        if terminal is None:
            assert transport.state(operation) == RUNNING
            assert transport.submit_result(operation, {"pair-gated": 1}, 0, 0).state == SUCCESS
            assert isinstance(response.result(timeout=2), RerankWireExecuted)
        else:
            assert transport.state(operation) == terminal
            assert transport.inflight_count == 1
            assert transport.stop_ack(operation) is None
            assert isinstance(transport.stop_ack(operation), Refused)
            if terminal == CANCELLED:
                with pytest.raises(RerankTransportRefusal, match="operation cancelled"):
                    response.result(timeout=2)
            else:
                refused = response.result(timeout=2)
                assert isinstance(refused, RerankWireRefusal)
                assert refused.reason == "deadline exceeded"
    assert transport.inflight_count == 0


def test_terminal_discovery_before_start_wrapper_leaves_no_acknowledged_handle(
    loopback, monkeypatch,
):
    transport, client, handoff = loopback(max_inflight=1)
    in_wrapper, release = Event(), Event()
    boundary = transport._owner._col
    start = boundary.start

    def gated_start(request):
        in_wrapper.set()
        assert release.wait(3)
        start(request)

    monkeypatch.setattr(boundary, "start", gated_start)
    with ThreadPoolExecutor(max_workers=1) as pool:
        response = pool.submit(client.rerank, _request("pruned"))
        try:
            assert in_wrapper.wait(2)
            operation, = client.live_operations()
            client.cancel("pruned", operation)
            assert client.live_operations() == {}
            assert operation not in transport._ops
            assert transport.inflight_count == 1
            assert not transport.close()
        finally:
            release.set()
        _wait_for(lambda: transport.inflight_count == 0)
        assert transport.state(operation) == CANCELLED
        assert handoff.take(transport, 0.02) is None
        with pytest.raises(RerankTransportRefusal, match="operation cancelled"):
            response.result(timeout=2)


def test_copy_and_foreign_callbacks_cannot_displace_the_exact_association(
    loopback, monkeypatch,
):
    # This fixed fixture clock gives both first admissions equal nominal values.
    now = time.monotonic()
    left, left_client, handoff = loopback("a", clock=lambda: now)
    right, right_client, other = loopback("b", clock=lambda: now)
    captured = []
    start = handoff.start
    with ThreadPoolExecutor(max_workers=3) as pool:
        right_reply = pool.submit(right_client.rerank, _request("shared"))
        foreign = other.take(right, 2)

        def verify(work):
            assert work.request == foreign.request and work.request is not foreign.request
            assert work.wire == foreign.wire and work.wire is not foreign.wire
            for wrong in (
                foreign,
                replace(work, request=replace(work.request)),
                replace(work, wire=replace(work.wire)),
            ):
                with pytest.raises(RerankHandoffError, match="reranker handoff work refused"):
                    start(wrong)
            start(work)
            with pytest.raises(RerankHandoffError, match="reranker handoff work refused"):
                start(replace(work))
            captured.append(work)

        monkeypatch.setattr(handoff, "start", verify)
        with pytest.raises(RerankHandoffError, match="transport refused"):
            AcknowledgedRerankHandoff().bind(left)
        with pytest.raises(RerankHandoffError, match="transport refused"):
            handoff.bind(right)
        with pytest.raises(RerankHandoffError, match="transport refused"):
            handoff.take(right, 0)
        unbound = RerankLocalTransport(
            left.socket_path.parent, os.getuid(), handoff, model_fingerprint=MODEL,
            tokenizer_fingerprint=TOKENIZER, clock=lambda: now,
        )
        assert unbound.close()
        assert left.socket_path.is_socket()
        left_reply = pool.submit(left_client.rerank, _request("shared"))
        work = handoff.take(left, 2)
        assert work is captured[0]
        handoff.cancel(foreign)
        assert left.state(work.operation) == right.state(foreign.operation) == RUNNING
        with pytest.raises(RerankHandoffError, match="consumer refused"):
            pool.submit(handoff.take, left, 0).result(timeout=2)
        for transport, item, reply, value in (
            (left, work, left_reply, 1),
            (right, foreign, right_reply, 2),
        ):
            result = transport.submit_result(item.operation, {"pair-shared": value}, 0, 0)
            assert isinstance(result, Outcome) and result.state == SUCCESS
            assert dict(reply.result(timeout=2).scores) == {"pair-shared": value}


def test_failed_start_releases_staged_reference_for_next_admission(loopback, monkeypatch):
    transport, client, handoff = loopback(max_inflight=1)
    start = handoff.start

    def failed_start(work):
        start(work)
        raise OSError("synthetic start interruption after staging")

    with monkeypatch.context() as patch:
        patch.setattr(handoff, "start", failed_start)
        refused = client.rerank(_request("failed"))
        assert isinstance(refused, RerankWireRefusal)
        assert refused.reason == "reranker unavailable"
        assert transport.inflight_count == 0

    with ThreadPoolExecutor(max_workers=1) as pool:
        response = pool.submit(client.rerank, _request("next"))
        _wait_for(lambda: any(
            transport.state(operation) == RUNNING
            for operation, _ in transport.live_operations()
        ))
        work = handoff.take(transport, 2)
        assert work.wire == _request("next")
        assert transport.submit_result(work.operation, {"pair-next": 1}, 0, 0).state == SUCCESS
        assert response.result(timeout=2).request_id == "next"
    assert handoff.take(transport, 0) is None


def test_interrupted_wait_can_retry_without_losing_staged_work(loopback, monkeypatch):
    transport, client, handoff = loopback()
    at_ack, release = Event(), Event()
    acknowledge = transport._owner._start_ack

    def gated_ack(operation, request):
        at_ack.set()
        assert release.wait(3)
        return acknowledge(operation, request)

    def interrupted_wait(_timeout):
        raise InterruptedError("synthetic wait interruption")

    monkeypatch.setattr(transport._owner, "_start_ack", gated_ack)
    with ThreadPoolExecutor(max_workers=1) as pool:
        reply = pool.submit(client.rerank, _request("interrupted"))
        try:
            assert at_ack.wait(2)
            with monkeypatch.context() as patch:
                patch.setattr(handoff._condition, "wait", interrupted_wait)
                with pytest.raises(InterruptedError, match="synthetic wait interruption"):
                    handoff.take(transport, 1)
            assert handoff.take(transport, 0) is None
            assert transport.inflight_count == 1
        finally:
            release.set()
        work = handoff.take(transport, 2)
        assert work.wire == _request("interrupted")
        assert transport.abnormal(work.operation).state == FAILED
        assert reply.result(timeout=2).reason == "reranker unavailable"


def test_empty_wait_has_wall_bound_and_stop_wakes_it(loopback, monkeypatch):
    transport, client, handoff = loopback()
    waiting = Event()
    waits = []
    wait = handoff._condition.wait

    def observed_wait(timeout):
        waits.append(timeout)
        waiting.set()
        return wait(timeout)

    monkeypatch.setattr(handoff._condition, "wait", observed_wait)
    for invalid in (-1, float("inf"), float("nan"), True, 61):
        with pytest.raises(RerankHandoffError, match="wait refused"):
            handoff.take(transport, invalid)
    with ThreadPoolExecutor(max_workers=1) as pool:
        before = time.monotonic()
        assert pool.submit(handoff.take, transport, 0.04).result(timeout=1) is None
        assert 0.03 <= time.monotonic() - before < 1
        assert len(waits) == 1 and 0 < waits[0] <= 0.04
        waiting.clear()
        stopped_wait = pool.submit(handoff.take, transport, 20)
        assert waiting.wait(1)
        assert transport.close()
        assert stopped_wait.result(timeout=1) is None
        assert pool.submit(handoff.take, transport, 20).result(timeout=1) is None
    assert len(waits) == 2
    assert not transport.socket_path.exists()
    assert transport.owned_threads == 0
    client.close()


def test_warm_failure_and_busy_warm_close_preserve_readiness(loopback):
    observed, release = Event(), Event()
    calls = []

    def observe():
        calls.append(None)
        if len(calls) == 1:
            observed.set()
            assert release.wait(3)
            return True
        if len(calls) == 2:
            raise OSError("synthetic warm observation failure")
        return 1

    transport, client, _ = loopback(observe_warm=observe)
    cold, cold_client, _ = loopback("b")
    assert not cold.warm()
    assert cold_client.readiness().status == "running"
    with ThreadPoolExecutor(max_workers=1) as pool:
        warming = pool.submit(transport.warm)
        try:
            assert observed.wait(1)
            assert client.readiness().status == "running"
            assert not transport.close()
        finally:
            release.set()
        assert warming.result(timeout=1)
    assert client.readiness().status == "warmed"
    assert not transport.warm()
    assert client.readiness().status == "running"
    assert not transport.warm()
    assert client.readiness().status == "running"


@pytest.mark.parametrize("kind", [InterruptedError, CancelledError])
def test_warm_callback_preserves_interruption_identity_and_cause(loopback, kind):
    interruption = kind("synthetic warm interruption")
    uncertainty = RuntimeError("synthetic completion uncertainty")

    def observe():
        raise interruption from uncertainty

    transport, client, handoff = loopback(observe_warm=observe)
    with pytest.raises(kind) as observed:
        handoff.warm()
    assert observed.value is interruption
    assert observed.value.__cause__ is uncertainty
    assert client.readiness().status == "running"
    assert transport.close()


def test_warm_callback_keeps_ordinary_failure_generic(loopback):
    def observe():
        raise OSError("synthetic warm failure detail")

    _, client, handoff = loopback(observe_warm=observe)
    with pytest.raises(RerankHandoffError) as observed:
        handoff.warm()
    assert str(observed.value) == "reranker warm observation failed"
    assert observed.value.__cause__ is None and observed.value.__context__ is None
    assert client.readiness().status == "running"
