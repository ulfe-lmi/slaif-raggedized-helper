"""Placement proof using CPU staging, recording modules and a disposable lease."""

import asyncio
import gc
import importlib
import threading
import uuid
import weakref
from concurrent.futures import CancelledError
from types import SimpleNamespace

import pytest
from test_private_rerank_classifier import _HOST, _UUID, Classifier
from test_private_rerank_classifier import ready as staging_ready  # noqa: F401

from slaif_raggedized_helper import gpu_device_lease
from slaif_raggedized_helper import private_rerank_classifier as staging
from slaif_raggedized_helper import private_rerank_placement as placement

_OTHER_UUID = "GPU-12345678-1234-1234-1234-123456789abd"
_REFUSAL = "reranker placement refused"
_MARKER = "synthetic non-authoritative marker"


class RecordedUUID:
    def __init__(self, value):
        self.bytes = list(uuid.UUID(value.removeprefix("GPU-")).bytes)


class RecordingPlacement:
    def __init__(self, staged):
        self.cpu = staged
        self.end = staged.end
        self.now = self.end - 1
        self.owner = placement.RerankPlacementOwner()
        self.uuid = RecordedUUID(_UUID)
        self.available = True
        self.count = 1
        self.on_event = lambda _: None
        self.load_calls = []
        self.moves = []
        self.synchronizations = []
        self.devices = []
        self.torch = staged.runtime.torch
        self.torch._C = SimpleNamespace(_CUuuid=RecordedUUID)
        self.torch.cuda = SimpleNamespace(
            is_available=self.available_device, device_count=self.device_count,
            get_device_properties=self.properties, synchronize=self.synchronize,
        )

    @property
    def events(self):
        return self.cpu.runtime.events

    def record(self, name):
        self.events.append(name)
        return self.on_event(name)

    def available_device(self):
        self.record("available")
        return self.available

    def device_count(self):
        self.record("count")
        return self.count

    def properties(self, device):
        self.devices.append(device)
        self.record("properties")
        return SimpleNamespace(uuid=self.uuid)

    def synchronize(self, device):
        self.synchronizations.append(device)
        return self.record("synchronize")

    def move(self, model, **kwargs):
        self.moves.append(kwargs)
        for tensor in (*model.parameters(), *model.buffers()):
            tensor.device = SimpleNamespace(type="cuda", index=0)
        alternative = self.record("move")
        return model if alternative is None else alternative

    def place(self, **overrides):
        inputs = dict(
            directory=self.cpu.directory, lock=self.cpu.lock, config_sha256=self.cpu.config_pin,
            lease=self.cpu.lease, expected_device_uuid=_UUID, end=self.end,
        )
        return self.owner.place(**(inputs | overrides))


@pytest.fixture
def ready(staging_ready, monkeypatch):  # noqa: F811
    state = RecordingPlacement(staging_ready)
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", _UUID)
    monkeypatch.setattr(placement, "time", SimpleNamespace(monotonic=lambda: state.now))
    monkeypatch.setattr(
        Classifier, "to", lambda model, **kwargs: state.move(model, **kwargs), raising=False,
    )
    monkeypatch.setattr(
        Classifier, "parameters", lambda model: (p for _, p in model.named_parameters()),
        raising=False,
    )
    model = staging_ready.runtime.model
    model.buffer.is_complex = lambda: False
    model.buffer.is_floating_point = lambda: False
    load = staging.load_rerank_classifier

    def record_load(*args, **kwargs):
        state.load_calls.append((args, kwargs))
        return load(*args, **kwargs)

    monkeypatch.setattr(staging, "load_rerank_classifier", record_load)
    return state


def refused(action, **kwargs):
    with pytest.raises(placement.RerankPlacementRefused) as caught:
        action(**kwargs)
    assert caught.value.args == (_REFUSAL,)
    assert caught.value.__cause__ is None and caught.value.__context__ is None
    assert all(frame.name != "_place" for frame in caught.traceback)


def assert_lease_held(ready):
    ready.cpu.lease.assert_owned()
    with pytest.raises(gpu_device_lease.DeviceLeaseRefused):
        gpu_device_lease.acquire(str(ready.cpu.directory.parent), _HOST, _UUID)


def test_confirmed_placement_is_the_single_verified_model(ready):
    assert ready.owner.cleanup() is None
    result = ready.place()
    assert result.model is ready.cpu.runtime.model and result.torch is ready.torch
    assert result.model_fingerprint == "sha256:" + ready.cpu.lock.artifact_sha256
    assert repr(result) == "PlacedRerankClassifier()"
    assert _UUID not in repr(ready.owner)
    args, inputs = ready.load_calls[0]
    assert args == (ready.cpu.directory, ready.cpu.lock) and args[1] is ready.cpu.lock
    assert inputs == dict(
        config_sha256=ready.cpu.config_pin, end=ready.end, expected_device_uuid=_UUID,
        lease=ready.cpu.lease,
    )
    assert inputs["end"] is ready.end and inputs["lease"] is ready.cpu.lease
    assert ready.events == [
        "verified", "torch", "transformers", "transformers.models.xlm_roberta.modeling_xlm_roberta",
        "enter cpu", "load", *(["finite"] * 5), "leave cpu",
        "available", "count", "properties", "move", "synchronize",
        "available", "count", "properties",
    ]
    assert ready.moves == [{"device": "cuda:0", "dtype": ready.torch.float16}]
    assert ready.devices == [0, 0] and ready.synchronizations == ["cuda:0"]
    assert_lease_held(ready)

    model = weakref.ref(result.model)
    del result
    ready.cpu.runtime.model = None
    gc.collect()
    assert model() is not None
    ready.now = ready.end
    assert ready.owner.cleanup() is None and ready.owner.cleanup() is None
    gc.collect()
    assert model() is None
    refused(ready.place)
    assert len(ready.load_calls) == len(ready.moves) == 1
    assert ready.synchronizations == ["cuda:0", "cuda:0"]
    assert_lease_held(ready)


@pytest.mark.parametrize("kind", [
    "unmapped", "multi-device-env", "wrong-lease", "lookalike", "forged", "closed",
    "bool-end", "nan-end", "infinite-end", "elapsed-end", "overflow-end",
])
def test_bad_initial_binding_keeps_staging_and_cuda_dormant(ready, monkeypatch, kind):
    overrides = {}
    if kind == "unmapped":
        monkeypatch.delenv("CUDA_VISIBLE_DEVICES")
    elif kind == "multi-device-env":
        monkeypatch.setenv("CUDA_VISIBLE_DEVICES", _UUID + "," + _OTHER_UUID)
    elif kind == "wrong-lease":
        monkeypatch.setenv("CUDA_VISIBLE_DEVICES", _OTHER_UUID)
        overrides["expected_device_uuid"] = _OTHER_UUID
    elif kind == "lookalike":
        overrides["lease"] = SimpleNamespace(assert_owned=lambda: None)
    elif kind == "forged":
        overrides["lease"] = object.__new__(gpu_device_lease.DeviceLease)
    elif kind == "closed":
        ready.cpu.lease.close()
    else:
        overrides["end"] = {
            "bool-end": True, "nan-end": float("nan"), "infinite-end": float("inf"),
            "elapsed-end": ready.now, "overflow-end": 10**400,
        }[kind]
    refused(ready.place, **overrides)
    assert ready.owner.cleanup() is None
    assert ready.load_calls == ready.events == []
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", _UUID)
    refused(ready.place)
    assert ready.load_calls == ready.events == []
    if kind != "closed":
        assert_lease_held(ready)


@pytest.mark.parametrize("failure", ["unavailable", "count", "physical-uuid", "uuid-type"])
def test_device_mismatch_refuses_before_moving_the_loaded_model(ready, failure):
    if failure == "unavailable":
        ready.available = 1
    elif failure == "count":
        ready.count = True
    elif failure == "physical-uuid":
        ready.uuid = RecordedUUID(_OTHER_UUID)
    else:
        ready.uuid = SimpleNamespace(bytes=ready.uuid.bytes)
    refused(ready.place)
    assert len(ready.load_calls) == ready.events.count("load") == 1
    assert ready.moves == ready.synchronizations == []
    assert ready.owner.cleanup() is None
    assert ready.synchronizations == []
    assert_lease_held(ready)


def test_cpu_input_refusal_precedes_framework_and_device_work(ready):
    refused(ready.place, config_sha256="0" * 64)
    assert len(ready.load_calls) == 1 and ready.events == []
    assert ready.owner.cleanup() is None
    assert_lease_held(ready)


@pytest.mark.parametrize("event", ["properties", "move", "synchronize"])
@pytest.mark.parametrize("error_type", [
    KeyboardInterrupt, InterruptedError, CancelledError, asyncio.CancelledError,
])
def test_interruption_preserves_identity_and_only_possible_transfer_needs_confirmation(
    ready, event, error_type,
):
    error = error_type(_MARKER)

    def interrupted(observed):
        if observed == event:
            raise error

    ready.on_event = interrupted
    with pytest.raises(error_type) as caught:
        ready.place()
    assert caught.value is error
    refused(ready.place)
    assert len(ready.load_calls) == 1
    assert len(ready.moves) == (event != "properties")
    assert_lease_held(ready)

    ready.on_event = lambda _: None
    ready.now = ready.end
    prior = len(ready.synchronizations)
    assert ready.owner.cleanup() is None
    assert len(ready.synchronizations) == prior + (event != "properties")
    assert_lease_held(ready)


def test_wrong_returned_identity_keeps_both_references_until_confirmation(ready):
    original = weakref.ref(ready.cpu.runtime.model)
    substitute = Classifier()
    alternate = weakref.ref(substitute)
    ready.on_event = lambda event, returned=substitute: returned if event == "move" else None
    refused(ready.place)
    assert ready.events[-1] == "move" and ready.synchronizations == []
    ready.cpu.runtime.model = None
    ready.on_event = lambda _: None
    del substitute
    gc.collect()
    assert original() is not None and alternate() is not None
    assert ready.owner.cleanup() is None
    gc.collect()
    assert original() is None and alternate() is None
    assert len(ready.moves) == 1 and ready.synchronizations == ["cuda:0"]
    assert_lease_held(ready)


@pytest.mark.parametrize("failure", ["child-training", "parameter-device", "parameter-dtype",
                                      "buffer-index", "buffer-dtype", "complex-buffer"])
def test_forward_model_validation_rejects_bad_placement(ready, failure):
    def invalid(observed):
        if observed != "move":
            return
        model = ready.cpu.runtime.model
        if failure == "child-training":
            model.classifier.dense.training = True
        elif failure == "parameter-device":
            model.classifier.out_proj.bias.device.type = "cpu"
        elif failure == "parameter-dtype":
            model.backbone.dtype = object()
        elif failure == "buffer-index":
            model.buffer.device.index = 1
        elif failure == "buffer-dtype":
            model.buffer.is_floating_point = lambda: True
            model.buffer.dtype = object()
        else:
            model.buffer.is_complex = lambda: True

    ready.on_event = invalid
    refused(ready.place)
    assert len(ready.moves) == 1 and ready.synchronizations == []
    assert ready.owner.cleanup() is None
    assert ready.synchronizations == ["cuda:0"]
    assert_lease_held(ready)


@pytest.mark.parametrize("event", ["move", "synchronize", "final-properties"])
def test_original_end_withholds_publication_and_cleanup_uses_live_binding(ready, event):
    def expire(observed):
        if observed == event or (
            event == "final-properties" and observed == "properties" and ready.synchronizations
        ):
            ready.now = ready.end

    ready.on_event = expire
    refused(ready.place)
    assert len(ready.moves) == 1
    assert len(ready.synchronizations) == (event != "move")
    ready.on_event = lambda _: None
    assert ready.owner.cleanup() is None
    assert len(ready.synchronizations) == 1 + (event != "move")
    assert_lease_held(ready)


def test_end_crossed_during_first_device_check_prevents_transfer(ready):
    def expire(observed):
        if observed == "properties":
            ready.now = ready.end

    ready.on_event = expire
    refused(ready.place)
    assert ready.events[-1] == "properties"
    assert ready.owner.cleanup() is None
    assert ready.moves == ready.synchronizations == []
    assert_lease_held(ready)


@pytest.mark.parametrize("mismatch", ["visibility", "physical-uuid"])
def test_final_device_change_withholds_placement_and_fences_cleanup(ready, monkeypatch, mismatch):
    def change(observed):
        if observed == "synchronize":
            if mismatch == "visibility":
                monkeypatch.setenv("CUDA_VISIBLE_DEVICES", _OTHER_UUID)
            else:
                ready.uuid = RecordedUUID(_OTHER_UUID)

    ready.on_event = change
    refused(ready.place)
    assert ready.synchronizations == ["cuda:0"]
    ready.on_event = lambda _: None
    refused(ready.owner.cleanup)
    assert ready.synchronizations == ["cuda:0"]

    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", _UUID)
    ready.uuid = RecordedUUID(_UUID)
    assert ready.owner.cleanup() is None
    assert ready.synchronizations == ["cuda:0", "cuda:0"]
    assert_lease_held(ready)


def test_cleanup_requires_original_live_lease_even_with_matching_replacement(ready):
    def lose_lease(observed):
        if observed == "synchronize":
            ready.cpu.lease.close()

    ready.on_event = lose_lease
    refused(ready.place)
    ready.on_event = lambda _: None
    model = weakref.ref(ready.cpu.runtime.model)
    ready.cpu.runtime.model = None
    with gpu_device_lease.acquire(str(ready.cpu.directory.parent), _HOST, _UUID) as replacement:
        refused(ready.owner.cleanup)
        assert ready.synchronizations == ["cuda:0"] and model() is not None
        replacement.assert_owned()


def test_refused_and_interrupted_confirmation_keep_binding_for_recovery(ready):
    def transfer_fault(observed):
        if observed == "move":
            raise OSError(_MARKER)

    model = weakref.ref(ready.cpu.runtime.model)
    ready.on_event = transfer_fault
    refused(ready.place)
    ready.cpu.runtime.model = None
    ready.now = ready.end
    ready.on_event = lambda event: False if event == "synchronize" else None
    refused(ready.owner.cleanup)
    gc.collect()
    assert model() is not None
    assert_lease_held(ready)

    interruption = CancelledError(_MARKER)

    def confirmation_fault(observed):
        if observed == "synchronize":
            raise interruption

    ready.on_event = confirmation_fault
    with pytest.raises(CancelledError) as caught:
        ready.owner.cleanup()
    assert caught.value is interruption and model() is not None
    del caught
    interruption.__traceback__ = None
    ready.on_event = lambda _: None
    assert ready.owner.cleanup() is None and ready.owner.cleanup() is None
    gc.collect()
    assert model() is None and ready.synchronizations == ["cuda:0"] * 3
    assert_lease_held(ready)


def test_binding_change_during_cleanup_confirmation_keeps_references(ready, monkeypatch):
    def confirm_fault(observed):
        if observed == "synchronize":
            raise OSError(_MARKER)

    ready.on_event = confirm_fault
    refused(ready.place)
    model = weakref.ref(ready.cpu.runtime.model)
    ready.cpu.runtime.model = None

    def change_visibility(observed):
        if observed == "synchronize":
            monkeypatch.setenv("CUDA_VISIBLE_DEVICES", _OTHER_UUID)

    ready.on_event = change_visibility
    refused(ready.owner.cleanup)
    gc.collect()
    assert model() is not None
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", _UUID)
    ready.on_event = lambda _: None
    assert ready.owner.cleanup() is None
    gc.collect()
    assert model() is None
    assert ready.synchronizations == ["cuda:0"] * 3
    assert_lease_held(ready)


@pytest.mark.parametrize("busy_action", ["place", "cleanup"])
def test_busy_owner_refuses_concurrent_placement_and_cleanup(ready, busy_action):
    entered = threading.Event()
    release = threading.Event()
    outcomes = []

    def pause(observed):
        if observed == ("move" if busy_action == "place" else "synchronize"):
            entered.set()
            assert release.wait(5)

    if busy_action == "cleanup":
        ready.place()
    operation = ready.place if busy_action == "place" else ready.owner.cleanup

    def attempt():
        try:
            outcomes.append(operation())
        except BaseException as error:
            outcomes.append(error)

    ready.on_event = pause
    thread = threading.Thread(target=attempt)
    thread.start()
    try:
        assert entered.wait(5)
        refused(ready.place)
        refused(ready.owner.cleanup)
    finally:
        release.set()
        thread.join(5)
    assert not thread.is_alive() and len(outcomes) == 1
    if busy_action == "place":
        assert outcomes[0].model is ready.cpu.runtime.model
        outcomes.clear()
    else:
        assert outcomes[0] is None
    ready.on_event = lambda _: None
    assert ready.owner.cleanup() is None
    assert len(ready.moves) == len(ready.load_calls) == 1
    assert ready.synchronizations == ["cuda:0", "cuda:0"]
    assert_lease_held(ready)


def test_module_import_and_unused_owner_keep_framework_dormant(monkeypatch):
    from builtins import __import__ as original_import

    def guarded(name, *args, **kwargs):
        assert name.split(".")[0] not in {"torch", "transformers", "tokenizers", "safetensors"}
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr("builtins.__import__", guarded)
    monkeypatch.setattr(importlib, "import_module", lambda name: pytest.fail(name))
    for module in (staging, placement.gpu_embedding_backend, placement.private_rerank_forward,
                   placement):
        importlib.reload(module)
    assert placement.RerankPlacementOwner().cleanup() is None
