"""A checked disposable plan through the caller-thread private lifecycle."""

from concurrent.futures import CancelledError, ThreadPoolExecutor
from threading import current_thread
from time import monotonic
from types import SimpleNamespace

import pytest
from test_private_rerank_forward import RecordingClassifier, RecordingTorch
from test_private_rerank_placement import assert_lease_held
from test_private_rerank_plan import case as case
from test_private_rerank_plan import lane, native_config, placement_ready, staging_ready  # noqa: F401

from slaif_raggedized_helper import private_rerank_plan as plan
from slaif_raggedized_helper import private_rerank_plan_process as process
from slaif_raggedized_helper import rerank_pair_admission as admission
from slaif_raggedized_helper.gpu_device_lease import DeviceLease
from slaif_raggedized_helper.private_rerank_owned_worker import RerankOwnedWorker
from slaif_raggedized_helper.private_rerank_plan_process import (
    RerankPlanProcess,
    RerankPlanProcessOutcome as Outcome,
)
from slaif_raggedized_helper.private_rerank_worker import PrivateRerankWorker
from slaif_raggedized_helper.rerank_local_transport import RerankLocalClient
from slaif_raggedized_helper.rerank_request_ownership import SUCCESS
from slaif_raggedized_helper.rerank_wire import (
    RerankWireExecuted,
    RerankWirePair,
    RerankWireRequest,
)

WAIT = 0.04
MARKER = "synthetic non-authoritative marker"


@pytest.fixture
def rig(case, monkeypatch):  # noqa: F811
    lifecycle = RerankPlanProcess()
    owner = lifecycle._owner
    assert type(owner) is RerankOwnedWorker
    device = case.lane.device
    recorder = RecordingTorch()
    recorder.float16 = device.torch.float16
    classifier = RecordingClassifier(recorder)
    for name in ("long", "float32", "is_tensor", "tensor", "inference_mode", "autocast"):
        monkeypatch.setattr(device.torch, name, getattr(recorder, name), raising=False)
    monkeypatch.setattr(
        type(device.cpu.runtime.model), "__call__", lambda _, **kw: classifier(**kw), raising=False,
    )
    monkeypatch.setattr(admission, "_monotonic", monotonic)
    drains, serves = [], []
    drain, serve = owner.drain_and_cleanup, process.serve_private_rerank_process

    def observe_drain(self, wait_seconds):
        drains.append((self, current_thread(), wait_seconds))
        return drain(wait_seconds)

    def observe_serve(worker, *, wait_seconds, stop_requested):
        assert worker is owner._worker
        serves.append((worker, current_thread(), wait_seconds, stop_requested))
        return serve(worker, wait_seconds=wait_seconds, stop_requested=stop_requested)

    monkeypatch.setattr(RerankOwnedWorker, "drain_and_cleanup", observe_drain)
    monkeypatch.setattr(process, "serve_private_rerank_process", observe_serve)
    params = dict(
        path=str(case.path), plan_sha256=case.write(), lease=case.lane.inputs["lease"],
        end=case.lane.inputs["end"], wait_seconds=WAIT, stop_requested=lambda: False,
    )

    def run(**overrides):
        return lifecycle.run(**(params | overrides))

    yield SimpleNamespace(
        case=case, lifecycle=lifecycle, owner=owner, device=device, recorder=recorder,
        params=params, run=run, serves=serves, drains=drains,
    )

    device.on_event = lambda _: None
    if owner._worker is not None or owner._placement._held is not None:
        assert lifecycle.reconcile() is True
    assert_lease_held(device)


def _assert_drains(rig, count):
    assert rig.drains == [(rig.owner, current_thread(), WAIT)] * count


def _assert_released(rig, worker):
    assert rig.owner._worker is rig.owner._placement._held is None
    if worker is not None:
        transport = worker._transport
        assert worker._resident._closed and transport._released and transport.owned_threads == 0
        assert not transport.socket_path.exists()
    assert_lease_held(rig.device)


def test_checked_plan_serves_one_native_turn_and_settles_on_original_thread(rig, monkeypatch):
    end = rig.params["end"]
    consumer = current_thread()
    model = "sha256:" + rig.case.fields["classifier_artifact_sha256"]
    tokenizer = rig.case.fields["expected_tokenizer_fingerprint"]
    client = RerankLocalClient(
        rig.case.lane.root, expected_model_fingerprint=model,
        expected_tokenizer_fingerprint=tokenizer,
    )
    request = RerankWireRequest(
        "synthetic-turn", model, tokenizer, 8.0, (RerankWirePair("pair-a", "hello", "café 世界"),),
    )
    stops, requests, turns = [], [], []

    def observe_turn(worker, wait_seconds):
        result = original_turn(worker, wait_seconds)
        turns.append((current_thread(), wait_seconds, result))
        return result

    # The independent startup clock crosses the original end after warmup.
    expired = False
    monkeypatch.setattr(plan, "monotonic", lambda: end if expired else monotonic())
    original_turn = PrivateRerankWorker.run_turn
    monkeypatch.setattr(PrivateRerankWorker, "run_turn", observe_turn)

    with ThreadPoolExecutor(max_workers=1) as pool:
        def request_when_warmed():
            assert client.readiness().status == "warmed"
            return client.rerank(request)

        def stop():
            nonlocal expired
            stops.append(current_thread())
            worker = rig.owner._worker
            if worker is not None and worker.readiness() and not requests:
                expired = True
                requests.append(pool.submit(request_when_warmed))
            return bool(
                requests and requests[0].done() and worker._transport.connections == 0
            )

        try:
            assert rig.run(stop_requested=stop) is Outcome.STOPPED
            response = requests[0].result(timeout=3)
        finally:
            client.close()

    assert type(response) is RerankWireExecuted
    assert response.request_id == request.request_id and response.scores == {"pair-a": -7.5}
    assert rig.case.reads == [(rig.params["path"], end)] and rig.case.reads[0][1] is end
    [(owner, _, _, delegated)] = rig.case.assemblies
    assert owner is rig.owner and delegated["lease"] is rig.params["lease"]
    assert delegated["end"] is end
    [(worker, serving_thread, wait, observer)] = rig.serves
    assert serving_thread is consumer and wait is WAIT and observer is stop
    assert worker._handoff._consumer is consumer
    assert len(stops) >= 4 and all(thread is consumer for thread in stops)
    assert all(thread is consumer and wait is WAIT for thread, wait, _ in turns)
    assert [result for _, _, result in turns if result is not None] == [SUCCESS]
    warm_ids = (1, 3, 2) + (4,) * 8 + (2,)
    turn_ids = (1, 3, 2, 4, 5, 2)
    assert [event for event in rig.recorder.events if event[0] == "model"] == [
        ("model", (warm_ids, warm_ids), ((1,) * 12,) * 2),
        ("model", (turn_ids,), ((1,) * 6,)),
    ]
    _assert_drains(rig, 1)
    _assert_released(rig, worker)
    assert rig.lifecycle.reconcile() is True
    assert rig.run() is Outcome.STARTUP_UNAVAILABLE
    _assert_drains(rig, 1)
    assert len(rig.case.assemblies) == len(rig.serves) == 1


@pytest.mark.parametrize(
    "invalid",
    [
        "wait-small", "wait-large", "wait-bool", "wait-nan", "observer",
        "observer-result", "path", "pin", "lease", "end-type", "end-expired", "end-too-far",
    ],
)
def test_setup_refusal_is_dormant_and_consumes_one_shot(rig, invalid):
    observer_calls = []

    def observe():
        observer_calls.append(current_thread())
        return 0 if invalid == "observer-result" else False

    overrides = {
        "wait-small": {"wait_seconds": 0.009},
        "wait-large": {"wait_seconds": 0.251},
        "wait-bool": {"wait_seconds": False},
        "wait-nan": {"wait_seconds": float("nan")},
        "observer": {"stop_requested": None},
        "observer-result": {},
        "path": {"path": "relative-plan"},
        "pin": {"plan_sha256": "z" * 64},
        "lease": {"lease": object.__new__(DeviceLease)},
        "end-type": {"end": 1},
        "end-expired": {"end": monotonic()},
        "end-too-far": {"end": monotonic() + 60.0},
    }
    assert rig.lifecycle.reconcile() is False
    result = rig.run(**({"stop_requested": observe} | overrides[invalid]))
    assert result is Outcome.STARTUP_UNAVAILABLE
    assert observer_calls == ([current_thread()] if invalid == "observer-result" else [])
    assert rig.run() is Outcome.STARTUP_UNAVAILABLE
    assert rig.lifecycle.reconcile() is True
    assert rig.case.reads == rig.case.assemblies == rig.serves == rig.drains == []
    assert rig.device.moves == []
    _assert_released(rig, None)


def test_observed_stop_precedes_plan_read_and_assembly(rig):
    observations = []

    def stop():
        observations.append(current_thread())
        return True

    assert rig.run(stop_requested=stop) is Outcome.STOPPED
    assert observations == [current_thread()]
    assert rig.case.reads == rig.case.assemblies == rig.serves == rig.drains == []
    assert rig.run(stop_requested=stop) is Outcome.STARTUP_UNAVAILABLE
    assert observations == [current_thread()]
    _assert_released(rig, None)


def test_checked_pin_refusal_reports_startup_unavailable_after_one_settlement(rig):
    assert rig.run(plan_sha256="0" * 64) is Outcome.STARTUP_UNAVAILABLE
    assert len(rig.case.reads) == 1
    assert rig.case.assemblies == rig.serves == []
    _assert_drains(rig, 1)
    _assert_released(rig, None)


def test_short_native_warmup_reports_startup_unavailable(rig):
    rig.case.fields["warm_passage"] = "café"
    assert rig.run(plan_sha256=rig.case.write()) is Outcome.STARTUP_UNAVAILABLE
    [(worker, _, _, _)] = rig.serves
    assert worker._startup_attempted
    assert not [event for event in rig.recorder.events if event[0] == "model"]
    _assert_drains(rig, 1)
    _assert_released(rig, worker)


@pytest.mark.parametrize("boundary", ["assembly-final-check", "before-serve"])
def test_original_end_crossing_settles_cold_worker_without_serving(rig, monkeypatch, boundary):
    end = rig.params["end"]
    expired = False
    retained = []
    plan_assemble = process.assemble_private_rerank_plan
    owner_assemble = RerankOwnedWorker.assemble

    def expire_after(action, *args, **kwargs):
        nonlocal expired
        worker = action(*args, **kwargs)
        retained.append(worker)
        expired = True
        return worker

    if boundary == "assembly-final-check":
        monkeypatch.setattr(
            RerankOwnedWorker, "assemble",
            lambda *args, **kwargs: expire_after(owner_assemble, *args, **kwargs),
        )
    else:
        monkeypatch.setattr(
            process, "assemble_private_rerank_plan",
            lambda *args, **kwargs: expire_after(plan_assemble, *args, **kwargs),
        )
    monkeypatch.setattr(plan, "monotonic", lambda: end if expired else monotonic())

    assert rig.run() is Outcome.STARTUP_UNAVAILABLE
    worker, = retained
    assert not worker._startup_attempted and rig.serves == []
    assert len(rig.case.assemblies) == 1
    _assert_drains(rig, 1)
    _assert_released(rig, worker)


def test_runtime_unavailable_is_distinct_after_confirmed_settlement(rig):
    observations = iter((False, False, None))
    assert rig.run(stop_requested=lambda: next(observations)) is Outcome.RUNTIME_UNAVAILABLE
    [(worker, _, _, _)] = rig.serves
    assert worker._startup_attempted
    assert len([event for event in rig.recorder.events if event[0] == "model"]) == 1
    _assert_drains(rig, 1)
    _assert_released(rig, worker)


def test_unconfirmed_stop_retains_exact_owner_and_refuses_overlap_and_other_threads(rig):
    def uncertain_cleanup(event):
        if event == "synchronize" and len(rig.device.synchronizations) >= 3:
            raise OSError(MARKER)

    rig.device.on_event = uncertain_cleanup
    with ThreadPoolExecutor(max_workers=1) as pool:
        def stop():
            worker = rig.owner._worker
            if worker is None or not worker.readiness():
                return False
            assert rig.lifecycle.reconcile() is False
            assert rig.run() is Outcome.SETTLEMENT_UNCONFIRMED
            assert pool.submit(rig.lifecycle.reconcile).result(timeout=3) is False
            assert pool.submit(rig.run).result(timeout=3) is Outcome.SETTLEMENT_UNCONFIRMED
            assert rig.drains == []
            return True

        assert rig.run(stop_requested=stop) is Outcome.SETTLEMENT_UNCONFIRMED
        _assert_drains(rig, 1)
        [(worker, _, _, _)] = rig.serves
        placement = rig.owner._placement._held
        assert placement is not None
        assert worker._handoff._consumer is current_thread()
        assert_lease_held(rig.device)

        assert pool.submit(rig.lifecycle.reconcile).result(timeout=3) is False
        assert rig.run() is Outcome.SETTLEMENT_UNCONFIRMED
        _assert_drains(rig, 1)
        assert rig.lifecycle.reconcile() is False
        _assert_drains(rig, 2)
        assert rig.owner._placement._held is placement

    rig.device.on_event = lambda _: None
    assert rig.lifecycle.reconcile() is True
    _assert_drains(rig, 3)
    _assert_released(rig, worker)
    assert rig.lifecycle.reconcile() is True
    assert rig.run() is Outcome.STARTUP_UNAVAILABLE
    assert len(rig.case.assemblies) == len(rig.serves) == 1
    _assert_drains(rig, 3)


@pytest.mark.parametrize("failure", [OSError, InterruptedError])
def test_original_assembly_interruption_survives_separate_cleanup_failure(rig, failure):
    original = CancelledError(MARKER)
    cleanup_error = failure("separate synthetic non-authoritative marker")

    def fail_after_acquisition(event):
        if event == "move":
            raise original
        if event == "synchronize":
            raise cleanup_error

    rig.device.on_event = fail_after_acquisition
    with pytest.raises(CancelledError) as caught:
        rig.run()
    assert caught.value is original
    assert rig.serves == [] and len(rig.case.assemblies) == 1
    assert rig.owner._placement._held is not None
    _assert_drains(rig, 1)
    assert_lease_held(rig.device)

    rig.device.on_event = lambda _: None
    assert rig.lifecycle.reconcile() is True
    _assert_drains(rig, 2)
    _assert_released(rig, None)


def test_independent_cleanup_interruption_keeps_its_identity_and_custody(rig):
    original = KeyboardInterrupt(MARKER)

    def fail_cleanup(event):
        if event == "synchronize" and len(rig.device.synchronizations) >= 3:
            raise original

    rig.device.on_event = fail_cleanup
    stop = iter((False, False, True))
    with pytest.raises(KeyboardInterrupt) as caught:
        rig.run(stop_requested=lambda: next(stop))
    assert caught.value is original
    [(worker, _, _, _)] = rig.serves
    assert rig.owner._placement._held is not None
    _assert_drains(rig, 1)
    assert_lease_held(rig.device)

    rig.device.on_event = lambda _: None
    assert rig.lifecycle.reconcile() is True
    _assert_drains(rig, 2)
    _assert_released(rig, worker)


def test_original_serving_interruption_survives_separate_cleanup_interruption(rig):
    original = InterruptedError(MARKER)
    cleanup_error = KeyboardInterrupt("separate synthetic non-authoritative marker")

    def fail_cleanup(event):
        if event == "synchronize":
            raise cleanup_error

    def stop():
        worker = rig.owner._worker
        if worker is not None and worker.readiness():
            rig.device.on_event = fail_cleanup
            raise original
        return False

    with pytest.raises(InterruptedError) as caught:
        rig.run(stop_requested=stop)
    assert caught.value is original
    [(worker, _, _, _)] = rig.serves
    assert worker._startup_attempted and not worker.readiness()
    assert rig.owner._placement._held is not None
    _assert_drains(rig, 1)
    assert_lease_held(rig.device)

    rig.device.on_event = lambda _: None
    assert rig.lifecycle.reconcile() is True
    _assert_drains(rig, 2)
    _assert_released(rig, worker)
