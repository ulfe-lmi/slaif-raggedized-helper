"""Cold private assembly and recovery with a disposable lease and recording framework."""

import asyncio
import os
from concurrent.futures import CancelledError, ThreadPoolExecutor
from dataclasses import replace
from threading import Event
from types import SimpleNamespace

import pytest
from test_private_rerank_classifier import _UUID
from test_private_rerank_classifier import ready as staging_ready  # noqa: F401
from test_private_rerank_forward import RecordingClassifier, RecordingTorch
from test_private_rerank_operation import native_config as native_config
from test_private_rerank_placement import _OTHER_UUID, RecordedUUID, assert_lease_held
from test_private_rerank_placement import ready as placement_ready  # noqa: F401

from slaif_raggedized_helper import private_rerank_classifier as staging
from slaif_raggedized_helper import private_rerank_forward as forward
from slaif_raggedized_helper import private_rerank_owned_worker as owned
from slaif_raggedized_helper import rerank_pair_admission as admission
from slaif_raggedized_helper.private_rerank_operation import RerankDeviceCompletionError
from slaif_raggedized_helper.private_rerank_placement import RerankPlacementOwner
from slaif_raggedized_helper.private_rerank_resident import RerankResident
from slaif_raggedized_helper.private_rerank_worker import PrivateRerankWorker

_MARKER = "synthetic non-authoritative marker"


def _fingerprint(definition):
    return "sha256:" + admission.definition_fingerprint(definition)


@pytest.fixture
def lane(tmp_path, placement_ready, native_config, monkeypatch):  # noqa: F811
    device = placement_ready
    cpu = device.cpu
    definition, runtime = native_config
    definition = replace(definition, model_revision=cpu.lock.revision)
    lock = cpu.lock.model_copy(update={"tokenizer_revision": cpu.lock.revision})
    root = tmp_path / "r"
    root.mkdir(mode=0o700)
    owner = owned.RerankOwnedWorker()
    inputs = dict(
        directory=cpu.directory, lock=lock,
        config_sha256=cpu.config_pin, lease=cpu.lease, expected_device_uuid=_UUID,
        end=device.end, private_root=root, authorized_uid=os.getuid(),
        definition=definition, expected_tokenizer_fingerprint=_fingerprint(definition),
        runtime=runtime, pair_limit=12, batch_ceiling=2,
        warm_query="hello", warm_passage="café " * 8,
    )
    monkeypatch.setattr(owned, "metadata", staging.importlib.metadata)
    monkeypatch.setattr(admission, "_monotonic", lambda: device.now)

    place = RerankPlacementOwner.place
    place_calls = []

    def observe_place(placement, *args, **kwargs):
        place_calls.append((placement, args, kwargs))
        return place(placement, *args, **kwargs)

    monkeypatch.setattr(RerankPlacementOwner, "place", observe_place)

    def assemble(**overrides):
        return owner.assemble(**(inputs | overrides))

    yield SimpleNamespace(
        owner=owner, assemble=assemble, inputs=inputs, device=device,
        place_calls=place_calls, root=root,
    )

    device.on_event = lambda _: None
    device.uuid = RecordedUUID(_UUID)
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", _UUID)
    if owner._worker is not None:
        assert owner.recover() is True
    assert owner.cleanup() is True
    assert_lease_held(device)


def _refused(action, **overrides):
    with pytest.raises(owned.RerankOwnedWorkerError) as caught:
        action(**overrides)
    assert caught.value.args == ("owned reranker worker refused",)
    assert caught.value.__context__ is caught.value.__cause__ is None


def _assert_unpublished(lane, worker):
    assert not list(lane.root.iterdir())
    assert worker._transport._listener is None
    assert worker._transport._accept_thread is None
    assert not worker.readiness()


def test_cold_assembly_binds_exact_placement_and_derived_pair_identity(lane):
    worker = lane.assemble()
    assert type(worker) is PrivateRerankWorker and type(worker._resident) is RerankResident
    resident = worker._resident
    assert resident._model is lane.device.cpu.runtime.model
    assert resident._framework is lane.device.torch
    assert resident._definition is lane.inputs["definition"]
    assert resident._runtime is lane.inputs["runtime"]
    assert resident._startup_end is lane.inputs["end"]
    assert resident._confirm is lane.owner._confirm
    assert (resident._pair_limit, resident._batch_ceiling) == (12, 2)
    assert resident._warm_query == lane.inputs["warm_query"]
    assert resident._warm_passage == lane.inputs["warm_passage"]
    verified_model = "sha256:" + lane.device.cpu.lock.artifact_sha256
    assert resident._model_fingerprint == worker._transport._model_fingerprint == verified_model
    pair = _fingerprint(lane.inputs["definition"])
    assert resident._tokenizer_fingerprint == worker._transport._tokenizer_fingerprint == pair
    assert len(lane.place_calls) == 1
    placement, args, inputs = lane.place_calls[0]
    assert placement is lane.owner._placement
    assert args == (lane.inputs["directory"], lane.inputs["lock"])
    assert args[1] is lane.inputs["lock"]
    assert inputs["end"] is lane.inputs["end"]
    assert inputs["lease"] is lane.inputs["lease"]
    assert inputs["expected_device_uuid"] == _UUID
    assert inputs["config_sha256"] == lane.inputs["config_sha256"]
    assert lane.device.synchronizations == ["cuda:0"]
    assert not worker._startup_attempted and not resident._warmed
    _assert_unpublished(lane, worker)
    assert all(
        value not in repr(lane.owner)
        for value in (str(lane.root), _UUID, pair, verified_model, lane.inputs["warm_query"])
    )
    _refused(lane.assemble)

    def observe_cleanup(event):
        if event == "synchronize":
            assert worker._transport._released and resident._closed
            assert resident._model is None
            assert_lease_held(lane.device)

    lane.device.on_event = observe_cleanup
    assert lane.owner.cleanup() is True
    assert resident._closed and resident._model is resident._framework is None
    assert lane.owner._placement._held is None
    assert lane.device.synchronizations == ["cuda:0", "cuda:0"]
    assert lane.owner.cleanup() is True
    assert lane.device.synchronizations == ["cuda:0", "cuda:0"]
    assert_lease_held(lane.device)


@pytest.mark.parametrize(
    "change",
    ["pair-fingerprint", "pair-role", "tokenizer-revision", "pair-revision", "pair-pin",
     "pair-limit", "batch-ceiling", "fixture-encoding", "fixture-size", "fixture-empty",
     "runtime-type", "framework-packages", "uid", "root", "lease", "uuid", "expired",
     "infinite", "end-type", "confirmation"],
)
def test_startup_refusals_precede_placement(lane, change, monkeypatch):
    inputs = lane.inputs
    definition, lock, runtime = (inputs[name] for name in ("definition", "lock", "runtime"))
    changed_definition = {
        "pair-role": replace(definition, role="bge_body"),
        "pair-revision": replace(definition, model_revision="b" * 40),
        "pair-pin": replace(definition, sha256="d" * 64),
    }.get(change)
    if changed_definition is not None:
        overrides = dict(
            definition=changed_definition,
            expected_tokenizer_fingerprint=_fingerprint(changed_definition),
        )
    else:
        overrides = {
            "pair-fingerprint": dict(expected_tokenizer_fingerprint="sha256:" + "e" * 64),
            "tokenizer-revision": dict(lock=lock.model_copy(update={"tokenizer_revision": None})),
            "pair-limit": dict(pair_limit=1281),
            "batch-ceiling": dict(batch_ceiling=True),
            "fixture-encoding": dict(warm_query="\ud800"),
            "fixture-size": dict(warm_passage="a" * 100_000),
            "fixture-empty": dict(warm_query=""),
            "runtime-type": dict(runtime=None),
            "framework-packages": dict(runtime=replace(runtime, packages=lane.device.cpu.packages)),
            "uid": dict(authorized_uid=True),
            "root": dict(private_root=lane.root / "absent"),
            "lease": dict(lease=None),
            "uuid": dict(expected_device_uuid=_OTHER_UUID),
            "expired": dict(end=lane.device.now),
            "infinite": dict(end=float("inf")),
            "end-type": dict(end=True),
            "confirmation": dict(confirm_device_completion=lambda: True),
        }[change]
    if change == "uuid":
        monkeypatch.setenv("CUDA_VISIBLE_DEVICES", _OTHER_UUID)
    _refused(lane.assemble, **overrides)
    assert lane.place_calls == lane.device.load_calls == lane.device.moves == []
    assert lane.owner.cleanup() is True
    assert lane.device.synchronizations == []
    assert not list(lane.root.iterdir())
    assert_lease_held(lane.device)


@pytest.mark.parametrize(
    "error_type",
    [OSError, InterruptedError, CancelledError, asyncio.CancelledError, KeyboardInterrupt],
)
def test_transfer_fault_retains_placement_and_original_interruptions(lane, error_type):
    error = error_type(_MARKER)

    def observe(event):
        if event == "move":
            raise error

    lane.device.on_event = observe
    if error_type is OSError:
        _refused(lane.assemble)
    else:
        with pytest.raises(error_type) as caught:
            lane.assemble()
        assert caught.value is error

    assert lane.owner._worker is lane.owner._resident is None
    assert lane.owner._placement._held is not None
    assert len(lane.device.moves) == 1 and lane.device.synchronizations == []
    assert_lease_held(lane.device)
    lane.device.now = lane.device.end
    assert lane.owner.cleanup() is True
    assert lane.owner._placement._held is None
    assert lane.device.synchronizations == ["cuda:0"]


@pytest.mark.parametrize("construction", ["resident", "worker"])
def test_constructor_failure_releases_only_after_downstream_close(lane, monkeypatch, construction):
    cls = RerankResident if construction == "resident" else PrivateRerankWorker
    original = cls.__init__

    def faulty_constructor(obj, *args, **kwargs):
        original(obj, *args, **kwargs)
        raise OSError(_MARKER)

    monkeypatch.setattr(cls, "__init__", faulty_constructor)
    _refused(lane.assemble)
    resident = lane.owner._resident
    assert (resident is not None) is (construction == "worker")
    assert lane.owner._worker is None
    assert lane.owner._placement._held is not None
    assert lane.device.synchronizations == ["cuda:0"]
    assert not list(lane.root.iterdir())
    interruption = InterruptedError(_MARKER)

    def observe(event):
        if event == "synchronize":
            if resident is not None:
                assert resident._closed and resident._model is None
            assert_lease_held(lane.device)
            raise interruption

    lane.device.on_event = observe
    with pytest.raises(InterruptedError) as caught:
        lane.owner.cleanup()
    assert caught.value is interruption
    assert lane.owner._placement._held is not None
    assert_lease_held(lane.device)
    lane.device.on_event = lambda _: None
    assert lane.owner.cleanup() is True


@pytest.mark.parametrize("changed", ["end", "physical-device", "mapping"])
def test_release_rechecks_startup_and_retains_cold_worker(lane, monkeypatch, changed):
    original = PrivateRerankWorker.__init__

    def observe_construction(worker, *args, **kwargs):
        original(worker, *args, **kwargs)
        if changed == "end":
            lane.device.now = lane.device.end
        elif changed == "physical-device":
            lane.device.uuid = RecordedUUID(_OTHER_UUID)
        else:
            monkeypatch.setenv("CUDA_VISIBLE_DEVICES", _OTHER_UUID)

    monkeypatch.setattr(PrivateRerankWorker, "__init__", observe_construction)
    _refused(lane.assemble)
    worker = lane.owner._worker
    assert type(worker) is PrivateRerankWorker
    assert worker._resident._model is lane.device.cpu.runtime.model
    _assert_unpublished(lane, worker)
    assert_lease_held(lane.device)
    if changed != "end":
        _refused(lane.owner.cleanup)
        assert worker._resident._closed
        assert lane.owner._placement._held is not None
        lane.device.uuid = RecordedUUID(_UUID)
        monkeypatch.setenv("CUDA_VISIBLE_DEVICES", _UUID)
    assert lane.owner.cleanup() is True
    assert worker._resident._closed and lane.owner._placement._held is None


def test_overlapping_owner_actions_cannot_displace_active_assembly(lane):
    entered, finish = Event(), Event()

    def observe(event):
        if event == "move":
            entered.set()
            assert finish.wait(3)

    lane.device.on_event = observe
    with ThreadPoolExecutor(max_workers=1) as pool:
        running = pool.submit(lane.assemble)
        try:
            assert entered.wait(3)
            _refused(lane.assemble)
            _refused(lane.owner.recover)
            _refused(lane.owner.cleanup)
            assert lane.owner._placement._held is not None
            assert lane.device.synchronizations == []
        finally:
            finish.set()
        worker = running.result(timeout=3)
    _assert_unpublished(lane, worker)
    assert len(lane.place_calls) == 1
    assert lane.owner.cleanup() is True


def test_active_borrow_and_uncertain_completion_hold_model_until_recovery(lane, monkeypatch):
    worker = lane.assemble()
    resident = worker._resident
    recorder = RecordingTorch()
    classifier = RecordingClassifier(recorder)
    for name in ("long", "float32", "is_tensor", "tensor", "inference_mode", "autocast"):
        monkeypatch.setattr(lane.device.torch, name, getattr(recorder, name), raising=False)
    monkeypatch.setattr(
        type(resident._model), "__call__", lambda _, **kw: classifier(**kw), raising=False,
    )
    monkeypatch.setattr(forward, "time", SimpleNamespace(monotonic=lambda: lane.device.now))
    entered, finish = Event(), Event()
    interruption = InterruptedError(_MARKER)

    def uncertain(event):
        if event == "synchronize":
            assert not recorder.inference and not recorder.autocast_disabled
            entered.set()
            assert finish.wait(3)
            lane.device.now = lane.device.end
            raise interruption

    lane.device.on_event = uncertain
    with ThreadPoolExecutor(max_workers=1) as pool:
        starting = pool.submit(worker.start)
        try:
            assert entered.wait(3)
            assert lane.owner.cleanup() is False
            assert resident._model is lane.device.cpu.runtime.model
            _refused(lane.owner.recover)
            assert lane.device.synchronizations == ["cuda:0", "cuda:0"]
        finally:
            finish.set()
        with pytest.raises(InterruptedError) as caught:
            starting.result(timeout=3)
    assert caught.value is interruption
    assert isinstance(interruption.__cause__, RerankDeviceCompletionError)
    assert resident._pending == "warm"
    with pytest.raises(admission.PairOperationDeadline):
        admission._operation_end_checked(lane.device.end)
    _assert_unpublished(lane, worker)
    assert lane.owner.cleanup() is False
    assert resident._model is lane.device.cpu.runtime.model
    assert_lease_held(lane.device)

    lane.device.on_event = lambda _: None
    lane.device.uuid = RecordedUUID(_OTHER_UUID)
    assert lane.owner.recover() is False
    assert lane.device.synchronizations == ["cuda:0", "cuda:0"]

    lane.device.uuid = RecordedUUID(_UUID)

    def shifted_device(event):
        if event == "synchronize":
            lane.device.uuid = RecordedUUID(_OTHER_UUID)

    lane.device.on_event = shifted_device
    assert lane.owner.recover() is False
    assert resident._pending == "warm"
    assert lane.owner.cleanup() is False
    assert lane.device.synchronizations == ["cuda:0"] * 3

    lane.device.uuid = RecordedUUID(_UUID)
    lane.device.on_event = lambda _: None
    observations = []
    lease_type = type(lane.inputs["lease"])
    assert_owned = lease_type.assert_owned

    def observe_lease(lease):
        assert_owned(lease)
        observations.append((lease, len(lane.device.synchronizations)))

    monkeypatch.setattr(lease_type, "assert_owned", observe_lease)
    assert lane.owner.recover() is True
    assert resident._pending is None
    assert lane.owner.recover() is True
    assert [count for _, count in observations] == [3, 3, 4, 4]
    assert all(lease is lane.inputs["lease"] for lease, _ in observations)
    assert lane.device.synchronizations == ["cuda:0"] * 4
    assert sum(event[0] == "model" for event in recorder.events) == 1
    _assert_unpublished(lane, worker)
    assert lane.owner.cleanup() is True
    assert resident._closed and resident._model is None
    assert lane.owner._placement._held is None
    assert lane.device.synchronizations == ["cuda:0"] * 5
    assert_lease_held(lane.device)
