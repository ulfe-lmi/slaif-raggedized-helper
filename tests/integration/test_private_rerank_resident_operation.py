"""Synthetic resident operation evidence over the private transport."""

import time
from concurrent.futures import CancelledError, ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import replace
from threading import Event
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_rerank_forward as forward
from slaif_raggedized_helper import private_rerank_operation as operation
from slaif_raggedized_helper import private_rerank_scoring as scoring
from slaif_raggedized_helper.rerank_local_transport import RerankTransportRefusal
from slaif_raggedized_helper.rerank_request_ownership import (
    CANCELLED,
    EXPIRED,
    FAILED,
    RUNNING,
    SUCCESS,
)
from slaif_raggedized_helper.rerank_wire import RerankWireExecuted

from test_private_rerank_forward import RecordingClassifier, RecordingTorch, Tensor
from test_private_rerank_native_scoring import _assert_cleaned, opened as opened
from test_private_rerank_operation import (
    MARKER,
    MODEL,
    _roundtrip,
    _run,
    _wait_for,
    _watch,
    native_config as native_config,
)


class PhysicalCompletion:
    def __init__(self):
        self.entered = Event()
        self.release = Event()
        self.calls = 0

    def confirm(self):
        self.calls += 1
        self.entered.set()
        return self.release.wait(3)

    @contextmanager
    def running(self, callback, *args):
        with ThreadPoolExecutor(max_workers=1) as pool:
            result = pool.submit(callback, *args, self.confirm)
            try:
                assert self.entered.wait(3)
                yield result
            finally:
                self.release.set()


@pytest.fixture
def resident(monkeypatch):
    framework = RecordingTorch()
    model = RecordingClassifier(framework)
    record = framework.record
    logits = iter(((-1.25, 2.5), (0.0, -3.25), (4.5,)))

    def record_scoring(event):
        record(event)
        if event[0] == "model":
            values = next(logits)
            assert len(values) == len(event[1])
            model.logits = Tensor(framework, [[value] for value in values], (len(values), 1),
                                  framework.float16, model.weights[0].device)

    monkeypatch.setattr(framework, "record", record_scoring)
    return model, framework


@pytest.fixture
def clock(monkeypatch):
    now = SimpleNamespace(value=time.monotonic())
    monkeypatch.setattr(scoring, "_monotonic", lambda: now.value)
    monkeypatch.setattr(forward, "time", SimpleNamespace(monotonic=lambda: now.value))
    return now


def _resident(transport, work, native_config, resident, confirm):
    definition, runtime = native_config
    model, framework = resident
    return operation.run_resident_rerank_operation(
        transport, work, model=model, framework=framework, expected_model_fingerprint=MODEL,
        definition=definition, runtime=runtime, pair_limit=12, batch_size=2,
        confirm_device_completion=confirm,
    )


def _effects(monkeypatch, transport):
    return tuple(_watch(monkeypatch, transport, method)
                 for method in ("submit_result", "abnormal", "stop_ack"))


def test_complete_native_scores_wait_for_physical_completion(
    tmp_path, native_config, resident, clock, opened, monkeypatch,
):
    completion = PhysicalCompletion()
    with _roundtrip(tmp_path / "r", native_config, clock=lambda: clock.value) as lane:
        transport, _, _, work, reply = lane
        deliveries, failures, acks = _effects(monkeypatch, transport)
        clock.value += 0.25
        with completion.running(_resident, transport, work, native_config, resident) as scored:
            assert transport.state(work.operation) == RUNNING
            assert transport.inflight_count == 1 and not transport.close()
            assert not scored.done() and not reply.done()
            assert not (deliveries or failures or acks or transport.results(work.owner))
            assert len(_assert_cleaned(opened, work)) == 5
            clock.value += 0.5
        assert scored.result(timeout=3) == SUCCESS
        assert transport.inflight_count == 0 and not (failures or acks)
        assert completion.calls == 1
        expected = tuple(zip(work.wire.pair_ids, (-1.25, 2.5, 0.0, -3.25, 4.5), strict=True))
        [(handle, scores, queue, compute)] = deliveries
        assert handle == work.operation and tuple(scores.items()) == expected
        assert (queue, compute) == (0.25, 0.5)
        executed = reply.result(timeout=3)
        assert type(executed) is RerankWireExecuted
        assert (executed.request_id, executed.model_fingerprint) == (work.request_id, MODEL)
        assert tuple(executed.scores.items()) == expected
        assert (executed.queue_seconds, executed.compute_seconds) == (0.25, 0.5)
    events = resident[1].events
    assert [event for event in events if event[0] == "model"] == [
        ("model", ((1, 3, 2, 4, 5, 2), (1, 3, 2, 3, 2, 1)),
         ((1, 1, 1, 1, 1, 1), (1, 1, 1, 1, 1, 0))),
        ("model", ((1, 3, 2, 0, 0, 0, 0, 0, 2), (1, 3, 2, 5, 2, 1, 1, 1, 1)),
         ((1, 1, 1, 1, 1, 1, 1, 1, 1), (1, 1, 1, 1, 1, 0, 0, 0, 0))),
        ("model", ((1, 3, 2, 3, 4, 2),), ((1, 1, 1, 1, 1, 1),)),
    ]
    assert not transport.socket_path.exists()


@pytest.mark.parametrize("terminal", [CANCELLED, EXPIRED])
def test_terminal_during_physical_completion_keeps_claim_and_slot(
    tmp_path, native_config, resident, clock, opened, monkeypatch, terminal,
):
    completion = PhysicalCompletion()
    with _roundtrip(tmp_path / "r", native_config, clock=lambda: clock.value) as lane:
        transport, client, _, work, reply = lane
        deliveries, failures, acks = _effects(monkeypatch, transport)
        with completion.running(_resident, transport, work, native_config, resident) as scored:
            if terminal == CANCELLED:
                client.cancel(work.request_id, work.operation)
                with pytest.raises(RerankTransportRefusal, match="operation cancelled"):
                    reply.result(timeout=3)
            else:
                clock.value = work.deadline
                assert reply.result(timeout=3).reason == "deadline exceeded"
            assert transport.state(work.operation) == terminal
            assert client.live_operations() == {} and work.operation not in transport._ops
            before = list(resident[1].events)
            with pytest.raises(operation.RerankOperationError, match="already claimed"):
                _resident(transport, work, native_config, resident, completion.confirm)
            assert resident[1].events == before and completion.calls == 1
            assert transport.inflight_count == 1 and not transport.close() and not scored.done()
            assert not (deliveries or failures or acks or transport.results(work.owner))
            _assert_cleaned(opened, work)
        assert scored.result(timeout=3) == terminal
        assert transport.inflight_count == 0 and acks == [(work.operation,)]
        assert not (deliveries or failures or transport.results(work.owner))
    assert not transport.socket_path.exists()


@pytest.mark.parametrize("event", ["tensor", "model"])
@pytest.mark.parametrize("error", [OSError, InterruptedError, KeyboardInterrupt])
def test_dispatch_fault_waits_before_settlement_and_preserves_interruption(
    tmp_path, native_config, resident, opened, monkeypatch, event, error,
):
    framework = resident[1]
    framework.fail_at = event
    framework.failure = error(MARKER)
    completion = PhysicalCompletion()
    with _roundtrip(tmp_path / "r", native_config) as lane:
        transport, _, _, work, reply = lane
        deliveries, failures, acks = _effects(monkeypatch, transport)
        with completion.running(_resident, transport, work, native_config, resident) as scored:
            assert [item[0] for item in framework.events].count(event) == 1
            assert not framework.inference and not framework.autocast_disabled
            assert len(_assert_cleaned(opened, work)) == 2
            assert transport.inflight_count == 1 and not (deliveries or failures or acks)
            assert not scored.done() and not reply.done()
        if error is OSError:
            assert scored.result(timeout=3) == FAILED
        else:
            with pytest.raises(error) as caught:
                scored.result(timeout=3)
            assert caught.value is framework.failure
        assert transport.state(work.operation) == FAILED and transport.inflight_count == 0
        assert not (deliveries or acks or transport.results(work.owner))
        assert completion.calls == 1 and failures == [(work.operation,)]
        refused = reply.result(timeout=3)
        assert refused.reason == "reranker unavailable" and MARKER not in repr(refused)


@pytest.mark.parametrize("outcome", [False, 1, OSError, CancelledError, InterruptedError],
                         ids=["false", "truthy", "fault", "cancelled", "interrupted"])
def test_unconfirmed_completion_holds_capacity_until_owner_recovery(
    tmp_path, native_config, resident, opened, monkeypatch, outcome,
):
    callback_error = outcome(MARKER) if isinstance(outcome, type) else None
    calls = []

    def confirm():
        calls.append(True)
        if callback_error is not None:
            raise callback_error
        return outcome

    with _roundtrip(tmp_path / "r", native_config) as lane:
        transport, client, _, work, reply = lane
        deliveries, failures, acks = _effects(monkeypatch, transport)
        if outcome in (CancelledError, InterruptedError):
            with pytest.raises(outcome) as caught:
                _resident(transport, work, native_config, resident, confirm)
            assert caught.value is callback_error
            failure = caught.value.__cause__
        else:
            with pytest.raises(operation.RerankDeviceCompletionError) as caught:
                _resident(transport, work, native_config, resident, confirm)
            failure = caught.value
        assert type(failure) is operation.RerankDeviceCompletionError
        assert str(failure) == "reranker device completion unconfirmed"
        assert failure.__cause__ is None and failure.__context__ is None
        assert calls == [True] and transport.inflight_count == 1
        assert not (deliveries or failures or acks or transport.results(work.owner))
        assert not transport.close() and not reply.done()
        assert transport.state(work.operation) == RUNNING
        assert len(_assert_cleaned(opened, work)) == 5

        before = list(resident[1].events)
        with pytest.raises(operation.RerankOperationError, match="already claimed"):
            _resident(transport, work, native_config, resident, confirm)
        client.cancel(work.request_id, work.operation)
        assert client.live_operations() == {} and work.operation not in transport._ops
        with pytest.raises(operation.RerankOperationError, match="already claimed"):
            _run(transport, work, native_config, pytest.fail)
        assert resident[1].events == before and calls == [True]
        assert transport.inflight_count == 1 and not (deliveries or failures or acks)
        with pytest.raises(RerankTransportRefusal, match="operation cancelled"):
            reply.result(timeout=3)

        # The synthetic owner observes completion before acknowledging stop.
        recovery = PhysicalCompletion()
        recovery.release.set()
        assert recovery.confirm() is True
        assert transport.stop_ack(work.operation) is None
        assert transport.inflight_count == 0 and acks == [(work.operation,)]
    assert not transport.socket_path.exists()


def test_scoring_interruption_keeps_identity_when_completion_also_fails(
    tmp_path, native_config, resident, opened, monkeypatch,
):
    framework = resident[1]
    framework.fail_at = "model"
    framework.failure = InterruptedError(MARKER)

    def confirm():
        raise OSError(MARKER)

    with _roundtrip(tmp_path / "r", native_config) as lane:
        transport, _, _, work, reply = lane
        deliveries, failures, acks = _effects(monkeypatch, transport)
        with pytest.raises(InterruptedError) as caught:
            _resident(transport, work, native_config, resident, confirm)
        assert caught.value is framework.failure
        assert type(caught.value.__cause__) is operation.RerankDeviceCompletionError
        assert len(_assert_cleaned(opened, work)) == 2
        assert transport.inflight_count == 1 and not (deliveries or failures or acks)
        assert not reply.done()
        # An independently confirmed synthetic recovery uses abnormal settlement.
        recovery = PhysicalCompletion()
        recovery.release.set()
        assert recovery.confirm() is True
        assert transport.abnormal(work.operation).state == FAILED
        assert reply.result(timeout=3).reason == "reranker unavailable"


@pytest.mark.parametrize("terminal", [CANCELLED, EXPIRED])
def test_pruned_terminal_and_refused_associations_never_enter_resident_scoring(
    tmp_path, native_config, resident, clock, opened, monkeypatch, terminal,
):
    completion = PhysicalCompletion()
    with _roundtrip(tmp_path / "r", native_config, clock=lambda: clock.value) as lane:
        transport, client, _, work, reply = lane
        deliveries, failures, acks = _effects(monkeypatch, transport)
        for copy in (replace(work, request=replace(work.request)),
                     replace(work, wire=replace(work.wire))):
            with pytest.raises(operation.RerankOperationError, match="association refused"):
                _resident(transport, copy, native_config, resident, completion.confirm)
        assert transport.inflight_count == 1 and not (deliveries or failures or acks)
        assert not (opened or resident[1].events or completion.calls)
        if terminal == CANCELLED:
            client.cancel(work.request_id, work.operation)
        else:
            clock.value = work.deadline
            _wait_for(lambda: transport.state(work.operation) == EXPIRED)
        assert client.live_operations() == {} and work.operation not in transport._ops
        assert _resident(transport, work, native_config, resident, completion.confirm) == terminal
        assert transport.inflight_count == 0 and acks == [(work.operation,)]
        assert not (deliveries or failures or opened or resident[1].events or completion.calls)
        if terminal == CANCELLED:
            with pytest.raises(RerankTransportRefusal, match="operation cancelled"):
                reply.result(timeout=3)
        else:
            assert reply.result(timeout=3).reason == "deadline exceeded"
