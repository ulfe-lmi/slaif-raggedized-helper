"""Exercise the caller-thread loop over the private socket with a synthetic model."""

import os
from concurrent.futures import CancelledError, ThreadPoolExecutor
from dataclasses import replace
from threading import Event, current_thread
from time import monotonic

import pytest

from slaif_raggedized_helper import rerank_pair_admission as admission
from slaif_raggedized_helper.private_rerank_handoff import AcknowledgedRerankHandoff
from slaif_raggedized_helper.private_rerank_operation import RerankDeviceCompletionError
from slaif_raggedized_helper.private_rerank_process import (
    RerankProcessOutcome as Outcome,
)
from slaif_raggedized_helper.private_rerank_process import serve_private_rerank_process
from slaif_raggedized_helper.private_rerank_resident import RerankResident
from slaif_raggedized_helper.private_rerank_worker import PrivateRerankWorker
from slaif_raggedized_helper.rerank_local_transport import (
    RERANK_SOCKET_NAME,
    RerankLocalClient,
    RerankTransportRefusal,
)
from slaif_raggedized_helper.rerank_request_ownership import CANCELLED, FAILED, SUCCESS
from slaif_raggedized_helper.rerank_wire import (
    RerankWireExecuted,
    RerankWirePair,
    RerankWireRefusal,
    RerankWireRequest,
)

from test_private_rerank_forward import RecordingClassifier, RecordingTorch
from test_private_rerank_operation import MARKER, MODEL, _wait_for
from test_private_rerank_operation import native_config as native_config

WAIT = 0.04


@pytest.fixture
def rig(tmp_path, native_config):
    definition, runtime = native_config
    tokenizer = "sha256:" + admission.definition_fingerprint(definition)
    framework = RecordingTorch()
    observations = []

    def confirm():
        observations.append(current_thread())
        return len(observations) == 1 or not uncertain.is_set()

    uncertain = Event()
    resident = RerankResident(
        model=RecordingClassifier(framework), framework=framework,
        expected_model_fingerprint=MODEL, definition=definition, runtime=runtime,
        pair_limit=12, batch_ceiling=2, startup_end=monotonic() + 20,
        warm_query="hello", warm_passage="café " * 8, confirm_device_completion=confirm,
    )
    root = tmp_path / "r"
    root.mkdir(mode=0o700)
    worker = PrivateRerankWorker(
        root, os.getuid(), resident=resident, model_fingerprint=MODEL,
        tokenizer_fingerprint=tokenizer,
    )
    client = RerankLocalClient(
        root, expected_model_fingerprint=MODEL, expected_tokenizer_fingerprint=tokenizer,
    )
    request = RerankWireRequest(
        "synthetic-request", MODEL, tokenizer, 8.0,
        (RerankWirePair("pair-z", "hello", "café 世界"),
         RerankWirePair("pair-a", "café", "hello")),
    )
    try:
        yield worker, client, root / RERANK_SOCKET_NAME, request, observations, uncertain, framework
    finally:
        client.close()
        worker.recover(lambda: True)
        assert worker.close()


def _assert_draining(worker, client, request):
    assert not worker.readiness()
    assert client.readiness().status == "running"
    with pytest.raises(RerankTransportRefusal, match="^worker closed$"):
        client.rerank(replace(request, request_id="synthetic-after-withdrawal"))


def test_serial_requests_idle_wait_refusal_and_coordinated_stop(rig, monkeypatch):
    worker, client, path, request, observations, _, framework = rig
    stop, idle, loop_returned, deliveries_accounted = Event(), Event(), Event(), Event()
    hold_forward, forward_held, finish_forward, cancelled_turn = (Event() for _ in range(4))
    turn, start = worker.run_turn, worker.start
    record = framework.record
    turns, starts, stops = [], [], []

    def counted_start():
        starts.append(current_thread())
        return start()

    def observe_stop():
        stops.append(current_thread())
        return stop.is_set()

    def timed_turn(timeout):
        began = monotonic()
        result = turn(timeout)
        turns.append((current_thread(), timeout, result, monotonic() - began))
        if len(turns) == 2:
            idle.set()
        if result == CANCELLED:
            cancelled_turn.set()
        return result

    def record_forward(event):
        record(event)
        if event[0] == "model" and hold_forward.is_set():
            forward_held.set()
            assert finish_forward.wait(3)

    def serve_and_close():
        result = serve_private_rerank_process(
            worker, wait_seconds=WAIT, stop_requested=observe_stop,
        )
        loop_returned.set()
        assert deliveries_accounted.wait(3)
        assert worker.close()
        return result

    monkeypatch.setattr(worker, "start", counted_start)
    monkeypatch.setattr(worker, "run_turn", timed_turn)
    monkeypatch.setattr(framework, "record", record_forward)
    with ThreadPoolExecutor(max_workers=2) as pool:
        driver = pool.submit(serve_and_close)
        try:
            assert idle.wait(3)
            assert client.readiness().status == "warmed"
            assert all(result is None and WAIT <= elapsed < 1
                       for _, _, result, elapsed in turns[:2])
            first = client.rerank(replace(request, request_id="synthetic-first"))
            refused = client.rerank(replace(
                request, request_id="synthetic-pair-budget",
                pairs=(RerankWirePair("oversized", "hello", "café " * 20),),
            ))
            cancelled = replace(request, request_id="synthetic-cancelled")
            hold_forward.set()
            response = pool.submit(client.rerank, cancelled)
            assert forward_held.wait(3)
            (operation, name), = client.live_operations().items()
            assert name == cancelled.request_id
            client.cancel(name, operation)
            hold_forward.clear()
            finish_forward.set()
            with pytest.raises(RerankTransportRefusal, match="^operation cancelled$"):
                response.result(timeout=3)
            assert cancelled_turn.wait(3)
            second = client.rerank(replace(request, request_id="synthetic-second"))
            assert type(refused) is RerankWireRefusal
            assert (refused.request_id, refused.reason) == (
                "synthetic-pair-budget", "reranker unavailable",
            )
            for reply, name in ((first, "synthetic-first"), (second, "synthetic-second")):
                assert type(reply) is RerankWireExecuted and reply.request_id == name
                assert reply.model_fingerprint == MODEL
                assert set(reply.scores) == {"pair-z", "pair-a"}
            stop.set()
            assert loop_returned.wait(3)
            assert path.is_socket() and client.live_operations() == {}
            _assert_draining(worker, client, request)
        finally:
            stop.set()
            finish_forward.set()
            deliveries_accounted.set()
        assert driver.result(timeout=3) is Outcome.STOPPED
    assert not path.exists()
    consumer, = starts
    assert len(stops) == len(turns) + 2 and all(thread is consumer for thread in stops)
    assert all(thread is consumer and timeout == WAIT for thread, timeout, _, _ in turns)
    assert [result for _, _, result, _ in turns if result is not None] == [
        SUCCESS, FAILED, CANCELLED, SUCCESS,
    ]
    assert observations == [consumer] * 4
    assert sum(event[0] == "model" for event in framework.events) == 4


def test_withdrawal_during_idle_keeps_earlier_ack_for_same_thread_settlement(rig, monkeypatch):
    worker, client, path, request, observations, _, framework = rig
    staged, acknowledge, loop_returned, empty_seen, delivered, stop = (Event() for _ in range(6))
    stage = AcknowledgedRerankHandoff.start

    def hold_ack(handoff, work):
        stage(handoff, work)
        staged.set()
        assert acknowledge.wait(3)

    def serve_and_settle():
        result = serve_private_rerank_process(
            worker, wait_seconds=WAIT, stop_requested=stop.is_set,
        )
        loop_returned.set()
        assert worker.run_turn(WAIT) is None
        assert worker.close() is False
        empty_seen.set()
        assert acknowledge.wait(3)
        end = monotonic() + 2
        while (settlement := worker.run_turn(WAIT)) is None:
            assert monotonic() < end
        assert settlement == FAILED
        assert delivered.wait(3)
        assert worker.close()
        return result

    monkeypatch.setattr(AcknowledgedRerankHandoff, "start", hold_ack)
    with ThreadPoolExecutor(max_workers=2) as pool:
        driver = pool.submit(serve_and_settle)
        try:
            _wait_for(worker.readiness)
            response = pool.submit(client.rerank, request)
            assert staged.wait(3)
            worker.begin_drain()
            assert loop_returned.wait(3)
            _assert_draining(worker, client, request)
            assert empty_seen.wait(3)
            assert path.is_socket() and not response.done()
            acknowledge.set()
            reply = response.result(timeout=3)
            assert type(reply) is RerankWireRefusal
            assert (reply.request_id, reply.reason) == (request.request_id, "reranker unavailable")
        finally:
            acknowledge.set()
            stop.set()
            delivered.set()
        assert driver.result(timeout=3) is Outcome.RUNTIME_UNAVAILABLE
    assert not path.exists() and len(observations) == 1
    assert sum(event[0] == "model" for event in framework.events) == 1


def test_stop_before_start_keeps_worker_fresh(rig):
    worker, _, path, _, observations, _, _ = rig
    assert serve_private_rerank_process(
        worker, wait_seconds=WAIT, stop_requested=lambda: True,
    ) is Outcome.STOPPED
    assert observations == [] and not path.exists() and not worker.readiness()
    assert worker.start()
    assert worker.close()


@pytest.mark.parametrize("wait", [0, -0.01, 0.001, 0.251, True, float("nan"), float("inf"), "0.04"])
def test_invalid_wait_leaves_worker_unstarted(rig, wait):
    worker, _, path, _, observations, _, _ = rig
    assert serve_private_rerank_process(
        worker, wait_seconds=wait, stop_requested=pytest.fail,
    ) is Outcome.STARTUP_UNAVAILABLE
    assert observations == [] and not path.exists() and not worker.readiness()
    assert worker.start()
    assert worker.close()


def test_malformed_initial_stop_or_worker_has_fixed_startup_outcome(rig):
    worker, _, path, _, observations, _, _ = rig

    def failed_stop():
        raise OSError(MARKER)

    for stop in (None, lambda: 1, failed_stop):
        assert serve_private_rerank_process(
            worker, wait_seconds=WAIT, stop_requested=stop,
        ) is Outcome.STARTUP_UNAVAILABLE
    assert serve_private_rerank_process(
        object(), wait_seconds=WAIT, stop_requested=pytest.fail,
    ) is Outcome.STARTUP_UNAVAILABLE
    assert observations == [] and not path.exists() and not worker.readiness()
    assert worker.start()
    assert worker.close()


def test_malformed_live_stop_withdraws_before_first_wait(rig, monkeypatch):
    worker, client, path, request, _, _, _ = rig
    stops = iter((False, 1))
    monkeypatch.setattr(worker, "run_turn", pytest.fail)
    assert serve_private_rerank_process(
        worker, wait_seconds=WAIT, stop_requested=lambda: next(stops),
    ) is Outcome.RUNTIME_UNAVAILABLE
    assert path.is_socket()
    _assert_draining(worker, client, request)
    assert worker.close() and not path.exists()


def test_startup_fault_is_redacted_and_caller_retains_the_worker(rig):
    worker, _, path, _, observations, _, _ = rig
    path.write_text(MARKER)
    result = serve_private_rerank_process(worker, wait_seconds=WAIT, stop_requested=lambda: False)
    assert result is Outcome.STARTUP_UNAVAILABLE and MARKER not in repr(result)
    assert len(observations) == 1 and not worker.readiness()
    assert worker.close() and path.read_text() == MARKER


@pytest.mark.parametrize("interrupt", [None, InterruptedError, CancelledError, KeyboardInterrupt])
def test_uncertain_turn_holds_until_explicit_caller_recovery(rig, interrupt):
    worker, client, path, request, observations, uncertain, framework = rig
    uncertain.set()
    error = None if interrupt is None else interrupt(MARKER)

    def send():
        _wait_for(worker.readiness)
        if error is not None:
            framework.fail_at = "model"
            framework.failure = error
        return client.rerank(request)

    with ThreadPoolExecutor(max_workers=1) as pool:
        response = pool.submit(send)
        if error is None:
            result = serve_private_rerank_process(
                worker, wait_seconds=WAIT, stop_requested=lambda: False,
            )
            assert result is Outcome.RUNTIME_UNAVAILABLE
        else:
            with pytest.raises(interrupt) as caught:
                serve_private_rerank_process(
                    worker, wait_seconds=WAIT, stop_requested=lambda: False,
                )
            assert caught.value is error
            assert isinstance(error.__cause__, RerankDeviceCompletionError)
        _assert_draining(worker, client, request)
        assert observations == [current_thread()] * 2
        assert worker.run_turn(WAIT) is None
        assert list(client.live_operations().values()) == [request.request_id]
        assert not response.done() and worker.close() is False and path.is_socket()
        assert worker.recover(lambda: False) is False
        assert not response.done() and worker.close() is False
        assert worker.recover(lambda: True) is True
        reply = response.result(timeout=3)
        assert type(reply) is RerankWireRefusal
        assert (reply.request_id, reply.reason) == (request.request_id, "reranker unavailable")
    assert worker.close() and not path.exists()
