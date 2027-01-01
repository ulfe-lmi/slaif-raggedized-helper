"""Reconcile a stopped caller-owned reranker over a disposable private socket."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Event, current_thread
from time import monotonic
from types import SimpleNamespace

import pytest
from test_private_rerank_forward import RecordingClassifier, RecordingTorch
from test_private_rerank_operation import _wait_for
from test_private_rerank_owned_worker import _MARKER, _refused
from test_private_rerank_owned_worker import lane as lane
from test_private_rerank_owned_worker import native_config as native_config
from test_private_rerank_owned_worker import placement_ready as placement_ready
from test_private_rerank_owned_worker import staging_ready as staging_ready
from test_private_rerank_placement import assert_lease_held

from slaif_raggedized_helper import rerank_pair_admission as admission
from slaif_raggedized_helper.private_rerank_handoff import AcknowledgedRerankHandoff
from slaif_raggedized_helper.private_rerank_operation import RerankDeviceCompletionError
from slaif_raggedized_helper.private_rerank_process import (
    RerankProcessOutcome as Outcome,
)
from slaif_raggedized_helper.private_rerank_process import serve_private_rerank_process
from slaif_raggedized_helper.private_rerank_worker import RerankWorkerError
from slaif_raggedized_helper.rerank_local_transport import RerankLocalClient, RerankTransportRefusal
from slaif_raggedized_helper.rerank_request_ownership import RUNNING
from slaif_raggedized_helper.rerank_wire import RerankWirePair, RerankWireRefusal, RerankWireRequest

WAIT = 0.04


@pytest.fixture
def serving(lane, monkeypatch):  # noqa: F811
    worker = lane.assemble()
    transport = worker._transport
    recorder = RecordingTorch()
    recorder.float16 = lane.device.torch.float16
    classifier = RecordingClassifier(recorder)
    for name in ("long", "float32", "is_tensor", "tensor", "inference_mode", "autocast"):
        monkeypatch.setattr(lane.device.torch, name, getattr(recorder, name), raising=False)
    monkeypatch.setattr(
        type(worker._resident._model), "__call__", lambda _, **kw: classifier(**kw), raising=False,
    )
    monkeypatch.setattr(admission, "_monotonic", monotonic)
    model = transport._model_fingerprint
    pair = transport._tokenizer_fingerprint
    client = RerankLocalClient(
        lane.root, expected_model_fingerprint=model, expected_tokenizer_fingerprint=pair,
    )
    request = RerankWireRequest(
        "synthetic-request", model, pair, 8.0,
        (RerankWirePair("pair-a", "hello", "café 世界"),),
    )
    try:
        yield SimpleNamespace(
            lane=lane, owner=lane.owner, worker=worker, transport=transport,
            path=transport.socket_path, client=client, request=request, recorder=recorder,
        )
    finally:
        client.close()


def _model_calls(serving):
    return sum(event[0] == "model" for event in serving.recorder.events)


def _assert_released(serving, accept_thread=None):
    assert not serving.path.exists()
    assert serving.transport._released and serving.transport.owned_threads == 0
    assert serving.transport.connections == 0
    if accept_thread is not None:
        assert not accept_thread.is_alive()
    assert serving.worker._resident._closed
    assert serving.owner._worker is serving.owner._placement._held is None
    assert_lease_held(serving.lane.device)


def _assert_reply(response, request):
    reply = response.result(timeout=3)
    assert type(reply) is RerankWireRefusal
    assert (reply.request_id, reply.reason) == (request.request_id, "reranker unavailable")


def _hold_reply(transport, monkeypatch):
    ready, release = Event(), Event()
    send = transport._send

    def send_reply(conn, code, body, end):
        if code == 200 and b'"request_id"' in body:
            ready.set()
            assert release.wait(3)
        return send(conn, code, body, end)

    monkeypatch.setattr(transport, "_send", send_reply)
    return ready, release


@pytest.mark.parametrize(
    ("ack_at_stop", "fault"), [(True, None), (False, None), (False, OSError),
                              (False, InterruptedError)],
)
def test_stop_races_acknowledgement_and_retains_delivery(serving, monkeypatch, ack_at_stop, fault):
    owner, worker, transport, client = (
        serving.owner, serving.worker, serving.transport, serving.client,
    )
    staged, acknowledge = Event(), Event()
    reply_ready, release_reply = _hold_reply(transport, monkeypatch)
    start, abnormal, run_turn = AcknowledgedRerankHandoff.start, transport.abnormal, worker.run_turn
    work_items, turns, stops = [], [], []
    error = fault(_MARKER) if fault else None

    def staged_start(handoff, work):
        start(handoff, work)
        work_items.append(work)
        staged.set()
        assert acknowledge.wait(3)

    def settle(operation):
        assert current_thread() is consumer
        if error is not None:
            raise error
        return abnormal(operation)

    def observe_turn(wait_seconds):
        turns.append((current_thread(), wait_seconds))
        return run_turn(wait_seconds)

    monkeypatch.setattr(AcknowledgedRerankHandoff, "start", staged_start)
    monkeypatch.setattr(transport, "abnormal", settle)
    monkeypatch.setattr(worker, "run_turn", observe_turn)
    consumer = current_thread()

    with ThreadPoolExecutor(max_workers=2) as pool:
        def stop():
            stops.append(current_thread())
            if len(stops) == 3:
                response_calls.append(pool.submit(client.rerank, serving.request))
                assert staged.wait(3)
                if ack_at_stop:
                    acknowledge.set()
                    _wait_for(lambda: transport.state(work_items[0].operation) == RUNNING)
                return True
            return False

        response_calls = []
        try:
            assert serve_private_rerank_process(
                worker, wait_seconds=WAIT, stop_requested=stop,
            ) is Outcome.STOPPED
            response, = response_calls
            accept_thread = transport._accept_thread
            assert accept_thread.is_alive() and serving.path.is_socket()
            assert client.readiness().status == "running"
            with pytest.raises(RerankTransportRefusal, match="^worker closed$"):
                client.rerank(replace(serving.request, request_id="synthetic-after-withdrawal"))
            pool.submit(_refused, owner.drain_and_cleanup, wait_seconds=0).result(timeout=3)
            assert worker._handoff._consumer is consumer
            work, = work_items
            assert transport.inflight_count == 1 and not response.done()
            assert owner._worker is worker and owner._placement._held is not None

            if not ack_at_stop:
                assert owner.drain_and_cleanup(WAIT) is False
                assert transport.inflight_count == 1 and not response.done()
                acknowledge.set()
                _wait_for(lambda: transport.state(work.operation) == RUNNING)
            if fault is OSError:
                _refused(owner.drain_and_cleanup, wait_seconds=0)
            elif fault is InterruptedError:
                with pytest.raises(InterruptedError) as caught:
                    owner.drain_and_cleanup(0)
                assert caught.value is error
            if fault:
                assert worker._work is work
                assert owner._worker is worker and transport.inflight_count == 1
            monkeypatch.setattr(transport, "abnormal", abnormal)

            assert owner.drain_and_cleanup(0) is False
            assert reply_ready.wait(3)
            assert transport.inflight_count == 0 and worker._work is None
            assert serving.path.is_socket() and not response.done()
            assert _model_calls(serving) == 1
            release_reply.set()
            _assert_reply(response, serving.request)
            _wait_for(lambda: transport.connections == 0)
            assert owner.drain_and_cleanup(0) is True
        finally:
            acknowledge.set()
            release_reply.set()

    assert owner.drain_and_cleanup(0) is True
    waits = [WAIT] if ack_at_stop else [WAIT, WAIT]
    assert turns == [(consumer, wait) for wait in waits + [0] * (2 + bool(fault))]
    assert stops == [consumer] * 3 and _model_calls(serving) == 1
    _assert_released(serving, accept_thread)


@pytest.mark.parametrize("phase", ["warm", "score"])
def test_uncertain_completion_needs_bound_recovery_before_close(serving, monkeypatch, phase):
    owner, worker, device = serving.owner, serving.worker, serving.lane.device
    resident = worker._resident
    error = InterruptedError(_MARKER)
    fail_at = 2 if phase == "warm" else 3
    reply_ready, release_reply = _hold_reply(serving.transport, monkeypatch)

    def uncertain(event):
        if event == "synchronize" and len(device.synchronizations) >= fail_at:
            raise error

    device.on_event = uncertain
    with ThreadPoolExecutor(max_workers=1) as pool:
        responses = []

        def stop():
            if worker.readiness() and not responses:
                responses.append(pool.submit(serving.client.rerank, serving.request))
            return False

        try:
            with pytest.raises(InterruptedError) as caught:
                serve_private_rerank_process(worker, wait_seconds=WAIT, stop_requested=stop)
            assert caught.value is error
            assert isinstance(error.__cause__, RerankDeviceCompletionError)
            pending = resident._pending
            if phase == "warm":
                assert pending == "warm" and not serving.path.exists()
            else:
                assert serving.transport.state(pending.operation) == RUNNING
                assert serving.transport.inflight_count == 1
            accept_thread = serving.transport._accept_thread
            confirm = owner._confirm

            # The recording check reports ordinary uncertainty on this retry.
            def failed_observation(event):
                if event == "synchronize":
                    raise OSError(_MARKER)

            device.on_event = failed_observation
            assert owner.drain_and_cleanup(0) is False
            assert resident._pending is pending and owner._confirm is confirm
            assert owner._worker is worker and owner._placement._held is not None
            assert resident._model is device.cpu.runtime.model
            assert_lease_held(device)

            recovery_interruption = InterruptedError(_MARKER)

            def interrupted_observation(event):
                if event == "synchronize":
                    raise recovery_interruption

            device.on_event = interrupted_observation
            with pytest.raises(InterruptedError) as caught:
                owner.drain_and_cleanup(0)
            assert caught.value is recovery_interruption
            assert resident._pending is pending and owner._confirm is confirm

            checked = []

            def confirmed(event):
                if event == "synchronize":
                    checked.append((current_thread(), resident._closed))
                    assert not worker.readiness()
                    assert_lease_held(device)

            device.on_event = confirmed
            if phase == "score":
                assert owner.drain_and_cleanup(0) is False
                assert resident._pending is None
                assert reply_ready.wait(3) and serving.path.is_socket()
                release_reply.set()
                _assert_reply(responses[0], serving.request)
                _wait_for(lambda: serving.transport.connections == 0)
            assert owner.drain_and_cleanup(0) is True
        finally:
            release_reply.set()

    assert checked == [(current_thread(), False), (current_thread(), True)]
    assert _model_calls(serving) == fail_at - 1
    _assert_released(serving, accept_thread)


def test_wrong_thread_and_invalid_wait_preserve_live_consumer(serving):
    worker, owner = serving.worker, serving.owner
    assert worker.start()
    assert worker.run_turn(0) is None
    with ThreadPoolExecutor(max_workers=1) as pool:
        pool.submit(_refused, owner.drain_and_cleanup, wait_seconds=0).result(timeout=3)
    for wait in (-0.01, 60.01, True, float("nan"), float("inf"), "0"):
        _refused(owner.drain_and_cleanup, wait_seconds=wait)
    assert worker.readiness() and worker._handoff._consumer is current_thread()
    assert _model_calls(serving) == 1
    accept_thread = serving.transport._accept_thread
    assert owner.drain_and_cleanup(0) is True
    _assert_released(serving, accept_thread)


def test_stop_before_start_terminally_closes_cold_borrow(serving):
    worker, owner = serving.worker, serving.owner
    assert serve_private_rerank_process(
        worker, wait_seconds=WAIT, stop_requested=lambda: True,
    ) is Outcome.STOPPED
    assert not worker._startup_attempted and not serving.path.exists()
    assert owner.drain_and_cleanup(60) is True
    with pytest.raises(RerankWorkerError, match="^reranker worker startup refused$"):
        worker.start()
    _refused(serving.lane.assemble)
    assert owner.drain_and_cleanup(0) is True
    assert _model_calls(serving) == 0
    _assert_released(serving)


@pytest.mark.parametrize("prior_cleanup", [False, True])
def test_terminal_before_assembly_or_after_prior_cleanup(lane, prior_cleanup):  # noqa: F811
    if prior_cleanup:
        lane.assemble()
        assert lane.owner.cleanup() is True
    synchronizations = list(lane.device.synchronizations)
    assert lane.owner.drain_and_cleanup(0) is True
    _refused(lane.assemble)
    assert lane.owner.drain_and_cleanup(0) is True
    assert lane.device.synchronizations == synchronizations
    assert len(lane.device.load_calls) == int(prior_cleanup)
    assert_lease_held(lane.device)


def test_busy_borrow_and_owner_actions_preserve_placement(serving):
    owner, worker, device = serving.owner, serving.worker, serving.lane.device
    entered, finish = Event(), Event()

    def hold_warm(event):
        if event == "synchronize":
            entered.set()
            assert finish.wait(3)

    device.on_event = hold_warm
    with ThreadPoolExecutor(max_workers=1) as pool:
        start = pool.submit(worker.start)
        try:
            assert entered.wait(3)
            assert owner.drain_and_cleanup(0) is False
            assert owner._worker is worker and owner._placement._held is not None
        finally:
            finish.set()
        assert start.result(timeout=3) is False

    calls = []

    def competing_actions(event):
        if event == "synchronize":
            calls.append(event)
            _refused(owner.recover)
            _refused(owner.cleanup)
            _refused(owner.drain_and_cleanup, wait_seconds=0)
            _refused(serving.lane.assemble)

    device.on_event = competing_actions
    assert owner.drain_and_cleanup(0) is True
    assert calls == ["synchronize"] and _model_calls(serving) == 1
    _assert_released(serving)


def test_unconfirmed_transport_close_retries_with_same_worker(serving, monkeypatch):
    owner, worker, transport = serving.owner, serving.worker, serving.transport
    readiness_checks = []

    def stop():
        readiness_checks.append(worker.readiness())
        return worker.readiness()

    assert serve_private_rerank_process(
        worker, wait_seconds=WAIT, stop_requested=stop,
    ) is Outcome.STOPPED
    accept_thread = transport._accept_thread
    release = transport._release_owned_threads
    monkeypatch.setattr(transport, "_release_owned_threads", lambda: False)
    assert owner.drain_and_cleanup(0) is False
    assert owner._worker is worker and owner._placement._held is not None
    assert serving.path.is_socket() and not worker._resident._closed
    assert not worker.readiness()

    monkeypatch.setattr(transport, "_release_owned_threads", release)
    assert owner.drain_and_cleanup(0) is True
    assert readiness_checks == [False, True]
    assert _model_calls(serving) == 1
    _assert_released(serving, accept_thread)
    assert owner.cleanup() is True
    assert owner.drain_and_cleanup(0) is True


@pytest.mark.parametrize("fault", [OSError, KeyboardInterrupt])
def test_cold_placement_failure_keeps_lease_and_retries(lane, fault):  # noqa: F811
    device, owner = lane.device, lane.owner
    error = fault(_MARKER)

    def failed_move(event):
        if event == "move":
            raise OSError(_MARKER)

    device.on_event = failed_move
    _refused(lane.assemble)
    held = owner._placement._held
    assert held is not None and owner._worker is owner._resident is None

    def failed_close(event):
        if event == "synchronize":
            raise error

    device.on_event = failed_close
    if fault is OSError:
        _refused(owner.drain_and_cleanup, wait_seconds=0)
    else:
        with pytest.raises(KeyboardInterrupt) as caught:
            owner.drain_and_cleanup(0)
        assert caught.value is error
    assert owner._placement._held is held and not list(lane.root.iterdir())
    assert_lease_held(device)

    device.on_event = lambda _: None
    assert owner.drain_and_cleanup(0) is True
    assert owner._placement._held is None
    assert_lease_held(device)
