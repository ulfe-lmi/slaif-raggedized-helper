"""Resident ownership evidence with synthetic inputs and a local transport."""

import os
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Event
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import rerank_pair_admission as admission
from slaif_raggedized_helper.private_rerank_operation import (
    RerankDeviceCompletionError,
    RerankOperationError,
)
from slaif_raggedized_helper.private_rerank_resident import RerankResident, RerankResidentError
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
    SUCCESS,
)
from slaif_raggedized_helper.rerank_wire import (
    RerankWireExecuted,
    RerankWirePair,
    RerankWireRequest,
)

from test_private_rerank_forward import RecordingClassifier, RecordingTorch, Tensor
from test_private_rerank_native_scoring import _assert_cleaned, opened as opened
from test_private_rerank_operation import (
    MARKER,
    MODEL,
    Collaborator,
    _roundtrip,
    _wait_for,
    _watch,
    native_config as native_config,
)
from test_private_rerank_resident_operation import clock as clock


@pytest.fixture
def lane(tmp_path, native_config, clock, monkeypatch):
    definition, runtime = native_config
    framework = RecordingTorch()
    model = RecordingClassifier(framework)
    observed = SimpleNamespace(calls=0, confirm=lambda: True, warm_results=[])
    startup_end = clock.value + 20
    monkeypatch.setattr(admission, "_monotonic", lambda: clock.value)

    def confirm():
        assert not framework.inference and not framework.autocast_disabled
        observed.calls += 1
        return observed.confirm()

    def make_resident():
        return RerankResident(
            model=model, framework=framework, expected_model_fingerprint=MODEL,
            definition=definition, runtime=runtime, pair_limit=12, batch_ceiling=2,
            startup_end=startup_end, warm_query="hello", warm_passage="café " * 8,
            confirm_device_completion=confirm,
        )

    resident = make_resident()

    class Consumer(Collaborator):
        def warm(self):
            observed.warm_results.append(resident.warm())

    root = tmp_path / "r"
    root.mkdir(mode=0o700)
    tokenizer = "sha256:" + admission.definition_fingerprint(definition)
    consumer = Consumer(hold_start=False)
    transport = RerankLocalTransport(
        root, os.getuid(), consumer, clock=lambda: clock.value, model_fingerprint=MODEL,
        tokenizer_fingerprint=tokenizer, max_connections=8,
    )
    client = RerankLocalClient(
        root, expected_model_fingerprint=MODEL, expected_tokenizer_fingerprint=tokenizer,
    )
    resident.bind(transport)
    transport.open()
    work_items = []
    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            def admit(name, budget=8.0):
                request = RerankWireRequest(
                    name, MODEL, tokenizer, budget,
                    (RerankWirePair("pair-z", "hello", "café 世界"),
                     RerankWirePair("pair-a", "café", "hello")),
                )
                reply = pool.submit(client.rerank, request)
                work = consumer.started.get(timeout=3)
                work_items.append(work)
                _wait_for(lambda: transport.state(work.operation) == RUNNING)
                return work, reply

            try:
                yield SimpleNamespace(
                    resident=resident, model=model, framework=framework, observed=observed,
                    transport=transport, client=client, admit=admit, make_resident=make_resident,
                    startup_end=startup_end,
                    consumer=consumer, tokenizer=tokenizer, root=root,
                )
            finally:
                # The test-owned cleanup observes quiescence after the synthetic
                # model and any test-owned execution threads have stopped.
                resident.recover(lambda: True)
                for work in work_items:
                    transport.abnormal(work.operation)
                    transport.stop_ack(work.operation)
    finally:
        assert resident.close()
        assert transport.close()


def _forwards(lane):
    return [event for event in lane.framework.events if event[0] == "model"]


def _assert_busy(lane, work):
    check = lane.resident
    with pytest.raises(RerankResidentError, match="resident busy"):
        check.warm()
    with pytest.raises(RerankResidentError, match="resident busy"):
        check.score(work)
    with pytest.raises(RerankResidentError, match="resident busy"):
        check.recover(pytest.fail)
    assert check.close() is False


def test_warm_publishes_literal_true_and_scores_exact_original_handoff(lane, opened):
    resident, transport = lane.resident, lane.transport
    work, reply = lane.admit("synthetic-original")
    with pytest.raises(RerankResidentError, match="not warmed"):
        resident.score(work)
    assert not (opened or lane.framework.events or lane.observed.calls)
    assert transport.state(work.operation) == RUNNING
    assert not transport.readiness()
    assert transport.warm() is True
    assert lane.observed.warm_results == [True] and lane.observed.warm_results[0] is True
    assert lane.client.readiness().status == "warmed"
    row = (1, 3, 2, *(4,) * 8, 2)
    assert _forwards(lane) == [("model", (row, row), ((1,) * 12,) * 2)]

    lane.model.logits = Tensor(
        lane.framework, [[-7.5], [2.25]], (2, 1),
        lane.framework.float16, lane.model.weights[0].device,
    )
    assert resident.score(work) == SUCCESS
    executed = reply.result(timeout=3)
    assert type(executed) is RerankWireExecuted
    assert (executed.request_id, executed.model_fingerprint) == (work.request_id, MODEL)
    assert executed.scores == {"pair-z": -7.5, "pair-a": 2.25}
    encoded = _assert_cleaned(opened, work)
    assert [(query, passage, limit) for query, passage, limit, _ in encoded] == [
        ("hello", "café 世界", 12), ("café", "hello", 12),
    ]
    assert len(_forwards(lane)) == lane.observed.calls == 2
    before = list(lane.framework.events)
    with pytest.raises(RerankOperationError):
        resident.score(work)
    assert resident.recover(pytest.fail) is True
    assert lane.framework.events == before and not transport.inflight_count


@pytest.mark.parametrize("outcome", [False, 1, OSError, InterruptedError],
                         ids=["false", "truthy", "fault", "interrupted"])
def test_warm_uncertainty_precedes_readiness_translation(lane, outcome):
    resident, transport = lane.resident, lane.transport
    assert transport.warm() is True
    work, reply = lane.admit("synthetic-untouched")
    if isinstance(outcome, type):
        error = outcome(MARKER)

        def observe():
            raise error

        lane.observed.confirm = observe
    else:
        lane.observed.confirm = lambda: outcome
    if outcome is InterruptedError:
        with pytest.raises(InterruptedError) as caught:
            transport.warm()
        assert caught.value is error
        assert type(error.__cause__) is RerankDeviceCompletionError
    else:
        assert transport.warm() is False
    assert lane.client.readiness().status == "running"
    assert lane.observed.warm_results == [True]
    before = list(lane.framework.events)
    with pytest.raises(RerankResidentError, match="completion held"):
        resident.warm()
    with pytest.raises(RerankResidentError, match="completion held"):
        resident.score(work)
    assert resident.close() is False
    assert resident.recover(lambda: False) is False
    assert resident.recover(lambda: 1) is False
    assert transport.state(work.operation) == RUNNING and not reply.done()
    assert transport.inflight_count == 1
    assert resident.recover(lambda: True) is True
    assert resident.recover(pytest.fail) is True
    with pytest.raises(RerankResidentError, match="not warmed"):
        resident.score(work)
    assert lane.framework.events == before and lane.observed.calls == 2

    # The external consumer settles the exact untouched handoff on shutdown.
    assert transport.abnormal(work.operation).state == FAILED
    assert reply.result(timeout=3).reason == "reranker unavailable"
    assert resident.close() is True
    assert resident.close() is True
    with pytest.raises(RerankResidentError, match="resident closed"):
        resident.warm()
    with pytest.raises(RerankResidentError, match="resident closed"):
        resident.score(work)
    assert lane.framework.events == before


def test_in_progress_warm_refuses_concurrent_actions_and_keeps_startup_end(lane, clock):
    transport = lane.transport
    work, _ = lane.admit("synthetic-warm-busy", budget=25.0)
    entered, finish = Event(), Event()

    def observe():
        entered.set()
        return finish.wait(3)

    lane.observed.confirm = observe
    with ThreadPoolExecutor(max_workers=1) as pool:
        warming = pool.submit(transport.warm)
        try:
            assert entered.wait(3)
            assert not transport.readiness()
            _assert_busy(lane, work)
            assert not transport.close()
            assert len(_forwards(lane)) == 1
            clock.value = lane.startup_end
        finally:
            finish.set()
        assert warming.result(timeout=3) is False
    assert lane.resident.recover(pytest.fail) is True
    assert not transport.readiness() and lane.observed.calls == 1
    assert transport.warm() is False
    with pytest.raises(RerankResidentError, match="not warmed"):
        lane.resident.score(work)
    assert len(_forwards(lane)) == 1


def test_warm_hold_survives_transport_close_and_recovery_interruption(lane):
    resident, transport = lane.resident, lane.transport
    lane.observed.confirm = lambda: False
    assert transport.warm() is False
    assert transport.close() is True
    assert resident.close() is False
    fault = InterruptedError(MARKER)

    def recovery():
        raise fault

    with pytest.raises(InterruptedError) as caught:
        resident.recover(recovery)
    assert caught.value is fault
    assert resident.close() is False
    assert resident.recover(lambda: True) is True
    assert resident.recover(pytest.fail) is True
    with pytest.raises(RerankResidentError, match="transport unavailable"):
        resident.warm()
    assert resident.close() is True
    assert len(_forwards(lane)) == lane.observed.calls == 1


@pytest.mark.parametrize("terminal", [FAILED, CANCELLED, EXPIRED])
def test_score_recovery_settles_only_held_work(lane, clock, monkeypatch, opened, terminal):
    resident, transport = lane.resident, lane.transport
    assert transport.warm() is True
    work, reply = lane.admit("synthetic-held")
    other, other_reply = lane.admit("synthetic-unrelated", budget=16.0)
    deliveries, failures, acks = (
        _watch(monkeypatch, transport, method)
        for method in ("submit_result", "abnormal", "stop_ack")
    )
    entered, finish = Event(), Event()
    fault = InterruptedError(MARKER)
    if terminal == FAILED:
        lane.framework.fail_at = "model"
        lane.framework.failure = fault

    def observe():
        entered.set()
        assert finish.wait(3)
        return False

    lane.observed.confirm = observe
    with ThreadPoolExecutor(max_workers=1) as pool:
        scoring = pool.submit(resident.score, work)
        try:
            assert entered.wait(3)
            _assert_busy(lane, other)
            assert transport.inflight_count == 2
            assert not (deliveries or failures or acks or reply.done())
        finally:
            finish.set()
        expected = InterruptedError if terminal == FAILED else RerankDeviceCompletionError
        with pytest.raises(expected) as caught:
            scoring.result(timeout=3)
    if terminal == FAILED:
        assert caught.value is fault
        assert type(fault.__cause__) is RerankDeviceCompletionError
    else:
        assert str(caught.value) == "reranker device completion unconfirmed"
    assert len(_assert_cleaned(opened, work)) == 2
    before = list(lane.framework.events)
    assert resident._pending is work.request
    assert transport.readiness()
    assert transport.state(work.operation) == RUNNING
    assert not transport.close() and not resident.close()
    with pytest.raises(RerankResidentError, match="completion held"):
        resident.score(work)
    with pytest.raises(RerankResidentError, match="completion held"):
        resident.score(other)
    assert transport.warm() is False
    assert lane.client.readiness().status == "running"

    def observation_fault():
        raise OSError(MARKER)

    assert resident.recover(observation_fault) is False
    assert resident.recover(lambda: 1) is False
    assert transport.inflight_count == 2 and not (deliveries or failures or acks)

    entered.clear()
    finish.clear()

    def recovery():
        entered.set()
        return finish.wait(3)

    with ThreadPoolExecutor(max_workers=1) as pool:
        recovering = pool.submit(resident.recover, recovery)
        try:
            assert entered.wait(3)
            _assert_busy(lane, other)
            if terminal == CANCELLED:
                lane.client.cancel(work.request_id, work.operation)
            elif terminal == EXPIRED:
                clock.value = work.deadline
                _wait_for(lambda: transport.state(work.operation) == EXPIRED)
            if terminal != FAILED:
                assert lane.client.live_operations() == {other.operation: other.request_id}
                assert work.operation not in transport._ops
            assert transport.inflight_count == 2 and not (deliveries or failures or acks)
        finally:
            finish.set()
        assert recovering.result(timeout=3) is True
    assert resident.recover(pytest.fail) is True
    assert resident._pending is None
    assert transport.state(work.operation) == terminal
    assert transport.state(other.operation) == RUNNING and not other_reply.done()
    assert transport.inflight_count == 1 and not deliveries
    assert failures == ([(work.operation,)] if terminal == FAILED else [])
    assert acks == ([] if terminal == FAILED else [(work.operation,)])
    if terminal == CANCELLED:
        with pytest.raises(RerankTransportRefusal, match="operation cancelled"):
            reply.result(timeout=3)
    else:
        reason = "deadline exceeded" if terminal == EXPIRED else "reranker unavailable"
        assert reply.result(timeout=3).reason == reason
    with pytest.raises(RerankResidentError, match="not warmed"):
        resident.score(other)
    assert lane.framework.events == before and lane.observed.calls == 2

    lane.observed.confirm = lambda: True
    lane.framework.fail_at = None
    assert transport.warm() is True
    before = list(lane.framework.events)
    with pytest.raises(RerankOperationError):
        resident.score(work)
    assert lane.framework.events == before
    assert resident.score(other) == SUCCESS
    assert type(other_reply.result(timeout=3)) is RerankWireExecuted
    assert [call[0] for call in deliveries] == [other.operation]


def test_binding_and_wrong_associations_leave_admissions_untouched(lane, native_config, clock):
    resident, transport = lane.resident, lane.transport
    unbound = lane.make_resident()
    with pytest.raises(RerankResidentError, match="transport unavailable"):
        unbound.warm()
    for model, tokenizer in (("sha256:" + "b" * 64, lane.tokenizer),
                             (MODEL, "sha256:" + "b" * 64)):
        mismatch = RerankLocalTransport(
            lane.root, os.getuid(), lane.consumer, clock=lambda: clock.value,
            model_fingerprint=model, tokenizer_fingerprint=tokenizer,
        )
        with pytest.raises(RerankResidentError, match="transport association refused"):
            unbound.bind(mismatch)
    unbound.bind(transport)
    assert unbound.close() is True
    with pytest.raises(RerankResidentError, match="already bound"):
        resident.bind(transport)
    assert not lane.framework.events

    assert transport.warm() is True
    work, reply = lane.admit("synthetic-local")
    before = list(lane.framework.events)
    with _roundtrip(lane.root.parent / "other", native_config, clock=lambda: clock.value) as other:
        foreign_transport, _, _, foreign_work, foreign_reply = other
        assert foreign_work.operation == work.operation
        for candidate in (foreign_work, replace(work, request=replace(work.request)),
                          replace(work, wire=replace(work.wire))):
            with pytest.raises(RerankOperationError, match="association refused"):
                resident.score(candidate)
        assert foreign_transport.state(foreign_work.operation) == RUNNING
        assert not foreign_reply.done()
        assert transport.state(work.operation) == RUNNING and not reply.done()
        assert lane.framework.events == before and lane.observed.calls == 1
    assert resident.score(work) == SUCCESS
    assert type(reply.result(timeout=3)) is RerankWireExecuted
