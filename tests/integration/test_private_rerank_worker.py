"""Private socket and resident lifecycle evidence for one synchronous worker."""

import os
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_rerank_operation as operation
from slaif_raggedized_helper import rerank_pair_admission as admission
from slaif_raggedized_helper.private_rerank_handoff import RerankHandoffError
from slaif_raggedized_helper.private_rerank_operation import RerankDeviceCompletionError
from slaif_raggedized_helper.private_rerank_resident import RerankResident, RerankResidentError
from slaif_raggedized_helper.private_rerank_worker import PrivateRerankWorker, RerankWorkerError
from slaif_raggedized_helper.rerank_local_transport import (
    RerankLocalClient,
    RerankReadiness,
    RerankTransportError,
    RerankTransportRefusal,
)
from slaif_raggedized_helper.rerank_request_ownership import CANCELLED, FAILED, RUNNING, SUCCESS
from slaif_raggedized_helper.rerank_wire import (
    RerankWireExecuted,
    RerankWirePair,
    RerankWireRefusal,
    RerankWireRequest,
)

from test_private_rerank_forward import RecordingClassifier, RecordingTorch, Tensor
from test_private_rerank_operation import MARKER, MODEL, _wait_for, _watch
from test_private_rerank_operation import native_config as native_config


@pytest.fixture
def lane(tmp_path, native_config):
    definition, runtime = native_config
    framework = RecordingTorch()
    model = RecordingClassifier(framework)
    observed = SimpleNamespace(confirm=lambda: True, calls=0)

    def confirm():
        assert not framework.inference and not framework.autocast_disabled
        observed.calls += 1
        return observed.confirm()

    resident = RerankResident(
        model=model, framework=framework, expected_model_fingerprint=MODEL,
        definition=definition, runtime=runtime, pair_limit=12, batch_ceiling=2,
        startup_end=monotonic() + 20, warm_query="hello", warm_passage="café " * 8,
        confirm_device_completion=confirm,
    )
    tokenizer = "sha256:" + admission.definition_fingerprint(definition)
    root = tmp_path / "r"
    root.mkdir(mode=0o700)

    def make_worker(*, model_identity=MODEL, tokenizer_identity=tokenizer):
        return PrivateRerankWorker(
            root, os.getuid(), resident=resident, model_fingerprint=model_identity,
            tokenizer_fingerprint=tokenizer_identity,
        )

    def request(name):
        return RerankWireRequest(
            name, MODEL, tokenizer, 8.0,
            (RerankWirePair("pair-z", "hello", "café 世界"),
             RerankWirePair("pair-a", "café", "hello")),
        )

    for identities in (
        {"model_identity": "sha256:" + "b" * 64},
        {"tokenizer_identity": "sha256:" + "c" * 64},
    ):
        with pytest.raises(RerankResidentError, match="association refused"):
            make_worker(**identities)
    worker = make_worker()
    with pytest.raises(RerankResidentError, match="already bound"):
        make_worker()
    client = RerankLocalClient(
        root, expected_model_fingerprint=MODEL, expected_tokenizer_fingerprint=tokenizer,
    )
    transport = worker._transport
    try:
        yield SimpleNamespace(
            worker=worker, transport=transport, client=client, resident=resident,
            request=request, tokenizer=tokenizer, observed=observed, framework=framework,
            model=model,
        )
    finally:
        client.close()
        worker.begin_drain()
        worker.recover(lambda: True)
        # All test-owned calls have returned. Teardown can settle test fixture
        # work left by a failed assertion after synthetic device quiescence.
        with transport._owner._lock:
            operations = tuple(transport._owner._inflight)
        for operation in operations:
            transport.abnormal(operation)
            transport.stop_ack(operation)
        assert worker.close()


def _forwards(lane):
    return [event for event in lane.framework.events if event[0] == "model"]


def _assert_draining(lane):
    assert not lane.worker.readiness()
    assert lane.client.readiness() == RerankReadiness("running", MODEL, lane.tokenizer)
    with pytest.raises(RerankTransportRefusal, match="^worker closed$"):
        lane.client.rerank(lane.request("synthetic-later"))


def _assert_closed(lane):
    thread = lane.transport._accept_thread
    assert lane.worker.close() is True
    assert lane.worker.close() is True
    assert not lane.worker.readiness() and not lane.transport.socket_path.exists()
    assert thread is None or not thread.is_alive()
    assert lane.transport.connections == 0
    assert lane.resident._closed


def test_warm_before_listener_and_reply_with_exact_acknowledged_work(lane, monkeypatch):
    worker, transport, client = lane.worker, lane.transport, lane.client
    started = _watch(monkeypatch, worker._handoff, "start")
    scored = _watch(monkeypatch, lane.resident, "score")
    delivered = _watch(monkeypatch, transport, "submit_result")

    def observe_warm():
        assert not transport.socket_path.exists()
        assert not worker.readiness()
        return True

    lane.observed.confirm = observe_warm
    assert worker.start() is True
    row = (1, 3, 2, *(4,) * 8, 2)
    assert _forwards(lane) == [("model", (row, row), ((1,) * 12,) * 2)]
    assert client.readiness() == RerankReadiness("warmed", MODEL, lane.tokenizer)
    assert worker.readiness()
    with pytest.raises(RerankWorkerError, match="startup refused"):
        worker.start()
    assert worker.run_turn(0.01) is None

    lane.observed.confirm = lambda: True
    lane.model.logits = Tensor(
        lane.framework, [[-7.5], [2.25]], (2, 1),
        lane.framework.float16, lane.model.weights[0].device,
    )
    request = lane.request("synthetic-exact")
    with ThreadPoolExecutor(max_workers=1) as pool:
        with pytest.raises(RerankHandoffError, match="consumer refused"):
            pool.submit(worker.run_turn, 0).result(timeout=2)
        response = pool.submit(client.rerank, request)
        assert worker.run_turn(3) == SUCCESS
        reply = response.result(timeout=3)
    (original,), = started
    (actual,), = scored
    assert actual is original and actual.request is original.request and actual.wire == request
    assert type(reply) is RerankWireExecuted
    assert (reply.request_id, reply.model_fingerprint) == (request.request_id, MODEL)
    assert reply.scores == {"pair-z": -7.5, "pair-a": 2.25}
    assert delivered == [(original.operation, dict(reply.scores), reply.queue_seconds,
                          reply.compute_seconds)]
    assert reply.queue_seconds >= 0 and reply.compute_seconds >= 0
    assert len(_forwards(lane)) == lane.observed.calls == 2
    assert transport.inflight_count == 0
    _assert_closed(lane)


@pytest.mark.parametrize("interrupt", [False, True], ids=["unconfirmed", "interrupted"])
def test_warm_failure_keeps_listener_absent_and_recovery_available(lane, interrupt):
    worker = lane.worker
    error = InterruptedError(MARKER)

    def observe():
        if interrupt:
            raise error
        return False

    lane.observed.confirm = observe
    if interrupt:
        with pytest.raises(InterruptedError) as caught:
            worker.start()
        assert caught.value is error
        assert isinstance(error.__cause__, RerankDeviceCompletionError)
    else:
        assert worker.start() is False
    assert not worker.readiness() and not lane.transport.socket_path.exists()
    assert lane.transport._accept_thread is None
    with pytest.raises(RerankWorkerError, match="startup refused"):
        worker.start()
    assert worker.close() is False
    assert worker.recover(lambda: False) is False
    assert worker.close() is False
    assert worker.recover(lambda: True) is True
    assert worker.recover(pytest.fail) is True
    assert len(_forwards(lane)) == lane.observed.calls == 1
    _assert_closed(lane)


def test_concurrent_drain_invalidates_successful_warm_before_publication(lane):
    entered, finish = Event(), Event()
    worker = lane.worker

    def observe():
        entered.set()
        return finish.wait(3)

    lane.observed.confirm = observe
    with ThreadPoolExecutor(max_workers=1) as pool:
        starting = pool.submit(worker.start)
        try:
            assert entered.wait(3)
            with pytest.raises(RerankWorkerError, match="worker busy"):
                worker.start()
            worker.begin_drain()
            worker.begin_drain()
            assert worker.close() is False
            assert not worker.readiness() and not lane.transport.socket_path.exists()
        finally:
            finish.set()
        assert starting.result(timeout=3) is False
    assert lane.transport._accept_thread is None
    assert len(_forwards(lane)) == lane.observed.calls == 1
    _assert_closed(lane)


def test_listener_refusal_preserves_existing_path_and_ends_startup(lane):
    worker, transport = lane.worker, lane.transport
    transport.socket_path.write_text(MARKER)
    try:
        with pytest.raises(RerankTransportError, match="^stale socket$"):
            worker.start()
        assert not worker.readiness() and transport._accept_thread is None
        assert worker.close() is True
        assert transport.socket_path.read_text() == MARKER
        with pytest.raises(RerankWorkerError, match="startup refused"):
            worker.start()
    finally:
        transport.socket_path.unlink()
    _assert_closed(lane)


def test_score_interruption_withdraws_and_holds_until_distinct_recovery(lane, monkeypatch):
    worker, transport, client = lane.worker, lane.transport, lane.client
    assert worker.start()
    settlements = _watch(monkeypatch, transport, "abnormal")
    deliveries = _watch(monkeypatch, transport, "submit_result")
    scoring_error = InterruptedError(MARKER)
    lane.framework.fail_at = "model"
    lane.framework.failure = scoring_error
    lane.observed.confirm = lambda: False
    request = lane.request("synthetic-held")
    with ThreadPoolExecutor(max_workers=1) as pool:
        response = pool.submit(client.rerank, request)
        with pytest.raises(InterruptedError) as caught:
            worker.run_turn(3)
        assert caught.value is scoring_error
        assert isinstance(scoring_error.__cause__, RerankDeviceCompletionError)
        _assert_draining(lane)
        operation, = client.live_operations()
        assert client.live_operations() == {operation: request.request_id}
        assert transport.state(operation) == RUNNING
        assert transport.inflight_count == 1 and not response.done()
        assert worker.close() is False
        assert worker.recover(lambda: False) is False
        assert worker.recover(lambda: 1) is False
        recovery_error = InterruptedError(MARKER)

        def interrupted():
            raise recovery_error

        with pytest.raises(InterruptedError) as caught:
            worker.recover(interrupted)
        assert caught.value is recovery_error
        assert worker.close() is False and not (settlements or deliveries)
        assert worker.recover(lambda: True) is True
        assert worker.recover(pytest.fail) is True
        reply = response.result(timeout=3)
    assert type(reply) is RerankWireRefusal
    assert (reply.request_id, reply.reason) == (request.request_id, "reranker unavailable")
    assert settlements == [(operation,)] and deliveries == []
    assert transport.inflight_count == 0 and transport.state(operation) == FAILED
    assert len(_forwards(lane)) == lane.observed.calls == 2
    _assert_closed(lane)


def test_confirmed_scoring_interruption_releases_the_settled_handle(lane):
    worker, transport, client = lane.worker, lane.transport, lane.client
    assert worker.start()
    error = InterruptedError(MARKER)
    lane.framework.fail_at = "model"
    lane.framework.failure = error
    request = lane.request("synthetic-settled")
    with ThreadPoolExecutor(max_workers=1) as pool:
        response = pool.submit(client.rerank, request)
        with pytest.raises(InterruptedError) as caught:
            worker.run_turn(3)
        assert caught.value is error
        assert worker._work is None
        _assert_draining(lane)
        reply = response.result(timeout=3)
    assert type(reply) is RerankWireRefusal
    assert (reply.request_id, reply.reason) == (request.request_id, "reranker unavailable")
    assert transport.inflight_count == 0
    assert len(_forwards(lane)) == lane.observed.calls == 2
    assert worker.recover(pytest.fail) is True
    _assert_closed(lane)
    assert worker._work is None


def test_close_withdraws_while_a_scoring_turn_has_the_model(lane, monkeypatch):
    worker, transport, client = lane.worker, lane.transport, lane.client
    assert worker.start()
    entered, finish = Event(), Event()
    record = lane.framework.record

    def hold_model(event):
        record(event)
        if event[0] == "model":
            entered.set()
            assert finish.wait(3)

    monkeypatch.setattr(lane.framework, "record", hold_model)
    request = lane.request("synthetic-active")
    with ThreadPoolExecutor(max_workers=2) as pool:
        response = pool.submit(client.rerank, request)
        turn = pool.submit(worker.run_turn, 3)
        try:
            assert entered.wait(3)
            assert worker.close() is False
            worker.begin_drain()
            _assert_draining(lane)
            assert transport.inflight_count == 1 and not response.done()
            with pytest.raises(RerankWorkerError, match="worker busy"):
                worker.run_turn(0)
        finally:
            finish.set()
        assert turn.result(timeout=3) == SUCCESS
        reply = response.result(timeout=3)
    assert type(reply) is RerankWireExecuted and reply.request_id == request.request_id
    assert len(_forwards(lane)) == lane.observed.calls == 2
    assert transport.inflight_count == 0
    _assert_closed(lane)


def test_preclaim_refusal_leaves_exact_work_for_a_drained_turn(lane, monkeypatch):
    worker, transport, client = lane.worker, lane.transport, lane.client
    assert worker.start()
    claim = operation._claim
    refusal = operation.RerankOperationError("reranker operation association refused")
    started = _watch(monkeypatch, worker._handoff, "start")
    claims = []

    def refuse(bound_transport, work):
        assert bound_transport is transport
        claims.append(work)
        raise refusal

    monkeypatch.setattr(operation, "_claim", refuse)
    request = lane.request("synthetic-untouched")
    with ThreadPoolExecutor(max_workers=2) as pool:
        response = pool.submit(client.rerank, request)
        with pytest.raises(operation.RerankOperationError) as caught:
            worker.run_turn(3)
        assert caught.value is refusal
        (original,), = started
        assert len(claims) == 1 and claims[0] is original
        _assert_draining(lane)
        assert transport.state(original.operation) == RUNNING
        assert worker.close() is False and not response.done()
        with pytest.raises(RerankHandoffError, match="consumer refused"):
            pool.submit(worker.run_turn, 0).result(timeout=2)
        for invalid_wait in (-1, 61, True, float("inf"), float("nan")):
            with pytest.raises(RerankHandoffError, match="wait refused"):
                worker.run_turn(invalid_wait)
        assert transport.inflight_count == 1 and not response.done()
        monkeypatch.setattr(operation, "_claim", claim)
        assert worker.run_turn(0) == FAILED
        reply = response.result(timeout=3)
    assert type(reply) is RerankWireRefusal
    assert (reply.request_id, reply.reason) == (request.request_id, "reranker unavailable")
    assert transport.inflight_count == 0 and len(_forwards(lane)) == lane.observed.calls == 1
    _assert_closed(lane)


def test_drain_settles_pending_and_acknowledged_cancelled_work(lane, monkeypatch):
    worker, transport, client = lane.worker, lane.transport, lane.client
    assert worker.start()
    dispatch_allowed, first_staged, ack_allowed = Event(), Event(), Event()
    dispatch = transport._owner.dispatch
    stage = worker._handoff.start

    def hold_dispatch():
        assert dispatch_allowed.wait(3)
        return dispatch()

    def hold_first_ack(work):
        stage(work)
        if work.request_id == "synthetic-first":
            first_staged.set()
            assert ack_allowed.wait(3)

    monkeypatch.setattr(transport._owner, "dispatch", hold_dispatch)
    monkeypatch.setattr(worker._handoff, "start", hold_first_ack)
    first = lane.request("synthetic-first")
    second = lane.request("synthetic-second")
    with ThreadPoolExecutor(max_workers=2) as pool:
        first_reply = pool.submit(client.rerank, first)
        try:
            _wait_for(lambda: transport.queue == (first.request_id,))
            second_reply = pool.submit(client.rerank, second)
            _wait_for(lambda: transport.queue == (first.request_id, second.request_id))
            worker.begin_drain()
            assert worker.close() is False
            _assert_draining(lane)
            dispatch_allowed.set()
            assert first_staged.wait(3)
            assert transport.queue == (second.request_id,)
            operation = next(op for op, rid in client.live_operations().items()
                             if rid == first.request_id)
            client.cancel(first.request_id, operation)
            assert worker.run_turn(0) is None
            assert worker.close() is False
            assert transport.state(operation) == CANCELLED and transport.inflight_count == 1
        finally:
            ack_allowed.set()
            dispatch_allowed.set()
        assert worker.run_turn(3) == CANCELLED
        with pytest.raises(RerankTransportRefusal, match="^operation cancelled$"):
            first_reply.result(timeout=3)
        assert worker.run_turn(3) == FAILED
        reply = second_reply.result(timeout=3)
    assert type(reply) is RerankWireRefusal
    assert (reply.request_id, reply.reason) == (second.request_id, "reranker unavailable")
    assert transport.pending_count == transport.inflight_count == 0
    assert len(_forwards(lane)) == lane.observed.calls == 1
    assert worker.run_turn(0) is None
    _assert_closed(lane)


def test_close_retries_incomplete_owned_socket_cleanup(lane, monkeypatch):
    worker, transport = lane.worker, lane.transport
    assert worker.start()
    remove = transport._remove_socket
    monkeypatch.setattr(transport, "_remove_socket", lambda: None)
    assert worker.close() is False
    assert not worker.readiness() and transport.socket_path.exists()
    assert not lane.resident._closed
    monkeypatch.setattr(transport, "_remove_socket", remove)
    _assert_closed(lane)
