"""CPU staging evidence from tiny local files, a real lease and recording modules."""

import asyncio
import gc
import hashlib
import json
import time
import tomllib
import weakref
from concurrent.futures import CancelledError
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import gpu_device_lease
from slaif_raggedized_helper import private_rerank_classifier as staging
from slaif_raggedized_helper.schema import ModelLock

_UUID = "GPU-12345678-1234-1234-1234-123456789abc"
_HOST = "b" * 64
_REFUSAL = "reranker classifier staging refused"
_FLOAT16 = object()
_DIMENSIONS = {
    "num_labels": 1,
    "hidden_size": 1024,
    "intermediate_size": 4096,
    "num_hidden_layers": 24,
    "num_attention_heads": 16,
    "vocab_size": 250002,
    "pad_token_id": 1,
    "max_position_embeddings": 8194,
    "type_vocab_size": 1,
}


class Parameter:
    def __init__(self, shape):
        self.shape = shape
        self.dtype = _FLOAT16
        self.device = SimpleNamespace(type="cpu")
        self.finite = True


class Linear:
    def __init__(self, inputs, outputs):
        self.weight = Parameter((outputs, inputs))
        self.bias = Parameter((outputs,))
        self.training = False


class Head:
    def __init__(self):
        self.dense = Linear(1024, 1024)
        self.out_proj = Linear(1024, 1)
        self.training = False


class Classifier:
    def __init__(self):
        self.config = SimpleNamespace(model_type="xlm-roberta", **_DIMENSIONS)
        self.num_labels = 1
        self.training = False
        self.classifier = Head()
        self.backbone = Parameter((1,))
        self.buffer = SimpleNamespace(device=SimpleNamespace(type="cpu"))

    def modules(self):
        return (self, self.classifier, self.classifier.dense, self.classifier.out_proj)

    def named_parameters(self):
        yield "roberta.synthetic", self.backbone
        for name in ("dense", "out_proj"):
            layer = getattr(self.classifier, name)
            for parameter in ("weight", "bias"):
                if hasattr(layer, parameter):
                    yield f"classifier.{name}.{parameter}", getattr(layer, parameter)

    def buffers(self):
        return (self.buffer,)


class RecordingRuntime:
    def __init__(self):
        self.events = []
        self.on_event = lambda _: None
        self.model = Classifier()
        self.info = {
            "missing_keys": set(),
            "unexpected_keys": set(),
            "mismatched_keys": set(),
            "error_msgs": [],
        }
        self.placement = None
        self.load_args = None
        self.torch = SimpleNamespace(
            __version__="2.14.0+cu126",
            float16=_FLOAT16,
            nn=SimpleNamespace(Linear=Linear),
            device=self.device,
            isfinite=self.isfinite,
        )

    def record(self, name):
        self.events.append(name)
        self.on_event(name)

    def import_module(self, name):
        self.record(name)
        modules = {
            "torch": self.torch,
            "transformers": SimpleNamespace(
                __version__="5.22.2", XLMRobertaForSequenceClassification=Classifier
            ),
            "transformers.models.xlm_roberta.modeling_xlm_roberta": SimpleNamespace(
                XLMRobertaClassificationHead=Head
            ),
        }
        return modules[name]

    @contextmanager
    def device(self, device):
        assert self.placement is None and device == "cpu"
        self.placement = device
        try:
            self.record("enter cpu")
            yield
        finally:
            self.placement = None
            self.record("leave cpu")

    def from_pretrained(self, directory, **kwargs):
        assert self.placement == "cpu"
        self.record("load")
        self.load_args = directory, kwargs
        return self.model, self.info

    def isfinite(self, parameter):
        assert self.placement == "cpu" and parameter.device.type == "cpu"
        self.record("finite")
        return SimpleNamespace(all=lambda: SimpleNamespace(item=lambda: parameter.finite))


@pytest.fixture
def ready(tmp_path, monkeypatch):
    directory = tmp_path / "synthetic-classifier"
    directory.mkdir(mode=0o700)
    config = json.dumps({
        **_DIMENSIONS,
        "architectures": ["XLMRobertaForSequenceClassification"],
        "model_type": "xlm-roberta",
        "id2label": {"0": "LABEL_0"},
        "label2id": {"LABEL_0": 0},
    }).encode()
    weights = b"synthetic classifier bytes"
    (directory / "config.json").write_bytes(config)
    (directory / "model.safetensors").write_bytes(weights)
    for path in directory.iterdir():
        path.chmod(0o600)
    lock = ModelLock(
        role="reranker", model_name="BAAI/bge-reranker-v2-m3", revision="a" * 40,
        artifact_sha256=hashlib.sha256(weights).hexdigest(),
    )
    config_pin = hashlib.sha256(config).hexdigest()

    # The real verifier checks the ordered lock and a synthetic installed inventory.
    packages = tmp_path / "packages"
    profile = Path(staging.__file__).resolve().parents[2] / "worker_profiles/gpu/uv.lock"
    for package in tomllib.loads(profile.read_text())["package"]:
        if "registry" in package.get("source", {}):
            name, version = package["name"], package["version"]
            info = packages / f"{name}-{version}.dist-info"
            info.mkdir(parents=True)
            (info / "METADATA").write_text(f"Name: {name}\nVersion: {version}\n")
    runtime = RecordingRuntime()
    monkeypatch.setattr(staging, "sys", SimpleNamespace(
        version_info=(3, 12), exception=staging.sys.exception
    ))
    monkeypatch.setattr(staging, "importlib", SimpleNamespace(
        metadata=SimpleNamespace(
            distribution=lambda _: SimpleNamespace(locate_file=lambda name: packages / name)
        ),
        import_module=runtime.import_module,
    ))
    monkeypatch.setattr(Classifier, "from_pretrained", runtime.from_pretrained, raising=False)

    original_verify = staging.verify_rerank_artifacts

    def verify(*args, **kwargs):
        result = original_verify(*args, **kwargs)
        runtime.record("verified")
        return result

    monkeypatch.setattr(staging, "verify_rerank_artifacts", verify)
    with gpu_device_lease.acquire(str(tmp_path), _HOST, _UUID) as lease:
        end = time.monotonic() + 30

        def load(**overrides):
            inputs = dict(directory=directory, lock=lock, config_sha256=config_pin,
                          lease=lease, expected_device_uuid=_UUID, end=end)
            return staging.load_rerank_classifier(**(inputs | overrides))

        yield SimpleNamespace(
            load=load, directory=directory, lock=lock, config_pin=config_pin, runtime=runtime,
            lease=lease, end=end, packages=packages,
        )


def _refused(ready, **overrides):
    with pytest.raises(staging.RerankClassifierRefused) as refused:
        ready.load(**overrides)
    assert refused.value.args == (_REFUSAL,)
    assert refused.value.__context__ is None and refused.value.__cause__ is None
    assert all(entry.name != "_stage" for entry in refused.traceback)
    return refused.value


def test_cpu_load_releases_exact_verified_binding(ready):
    result = ready.load()
    runtime = ready.runtime
    assert result.model is runtime.model and result.torch is runtime.torch
    assert result.artifacts.directory == str(ready.directory)
    assert result.artifacts.revision == ready.lock.revision
    assert result.artifacts.config_sha256 == ready.config_pin
    assert result.artifacts.model_fingerprint == "sha256:" + ready.lock.artifact_sha256
    assert repr(result) == "LoadedRerankClassifier()"
    assert runtime.events == [
        "verified", "torch", "transformers", "transformers.models.xlm_roberta.modeling_xlm_roberta",
        "enter cpu", "load", *(["finite"] * 5), "leave cpu",
    ]
    assert runtime.load_args == (str(ready.directory), {
        "local_files_only": True, "trust_remote_code": False, "token": False,
        "use_safetensors": True, "weights_only": True, "dtype": _FLOAT16,
        "output_loading_info": True,
    })
    ready.lease.assert_owned()


@pytest.mark.parametrize("kind", ["wrong-uuid", "lookalike", "forged", "closed"])
def test_lease_refusal_precedes_file_checks(ready, kind):
    def file_probe(*args, **kwargs):
        pytest.fail("the file verifier ran before lease admission")

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(staging, "verify_rerank_artifacts", file_probe)
        if kind == "wrong-uuid":
            _refused(ready, expected_device_uuid=_UUID[:-1] + "d")
        elif kind == "lookalike":
            _refused(ready, lease=SimpleNamespace(assert_owned=lambda: None))
        elif kind == "forged":
            _refused(ready, lease=object.__new__(gpu_device_lease.DeviceLease))
        else:
            ready.lease.close()
            _refused(ready)
    assert ready.runtime.events == []


@pytest.mark.parametrize("kind", ["weights", "config", "lock", "extra"])
def test_artifact_refusal_keeps_framework_dormant(ready, kind):
    overrides = {}
    if kind == "weights":
        (ready.directory / "model.safetensors").write_bytes(b"other synthetic bytes")
    elif kind == "config":
        overrides["config_sha256"] = "0" * 64
    elif kind == "lock":
        overrides["lock"] = ready.lock.model_copy(update={"role": "embedding"})
    else:
        (ready.directory / "other.safetensors").touch()
    _refused(ready, **overrides)
    assert ready.runtime.events == []
    ready.lease.assert_owned()


def test_inventory_refusal_precedes_framework_import(ready):
    metadata = ready.packages / "torch-2.14.0+cu126.dist-info/METADATA"
    metadata.write_text("Name: torch\nVersion: 0.0.0\n")
    _refused(ready)
    assert ready.runtime.events == ["verified"]


def test_wrong_imported_framework_version_precedes_class_load(ready):
    ready.runtime.torch.__version__ = "0.0.0"
    _refused(ready)
    assert ready.runtime.events == ["verified", "torch", "transformers"]


@pytest.mark.parametrize("field,value", [
    ("missing_keys", {"classifier.out_proj.bias"}),
    ("unexpected_keys", {"synthetic.unexpected"}),
    ("mismatched_keys", {"classifier.dense.weight"}),
    ("error_msgs", ["synthetic non-authoritative marker"]),
    ("missing_keys", []),
    ("error_msgs", ()),
    ("extra", []),
])
def test_dirty_or_inexact_loading_info_is_refused(ready, field, value):
    ready.runtime.info[field] = value
    _refused(ready)
    assert ready.runtime.events[-2:] == ["load", "leave cpu"]


def test_missing_loading_info_field_is_refused(ready):
    del ready.runtime.info["mismatched_keys"]
    _refused(ready)
    assert ready.runtime.events[-2:] == ["load", "leave cpu"]


@pytest.mark.parametrize("replacement", ["classifier", "head", "projection", "missing"])
def test_substituted_or_missing_classifier_head_is_refused(ready, replacement):
    model = ready.runtime.model
    if replacement == "classifier":
        class OtherClassifier(Classifier):
            pass

        ready.runtime.model = OtherClassifier()
    elif replacement == "head":
        class OtherHead(Head):
            pass

        model.classifier = OtherHead()
    elif replacement == "projection":
        model.classifier.out_proj = SimpleNamespace(**vars(model.classifier.out_proj))
    else:
        del model.classifier.out_proj.bias
    _refused(ready)
    assert "load" in ready.runtime.events and ready.runtime.placement is None


@pytest.mark.parametrize("layer,attribute", [
    ("dense", "weight"), ("dense", "bias"), ("out_proj", "weight"), ("out_proj", "bias"),
])
def test_each_learned_classifier_parameter_has_exact_shape(ready, layer, attribute):
    getattr(getattr(ready.runtime.model.classifier, layer), attribute).shape = (2,)
    _refused(ready)
    assert "load" in ready.runtime.events and ready.runtime.placement is None


@pytest.mark.parametrize("field", [*_DIMENSIONS, "model_type"])
def test_exact_loaded_config_dimensions(ready, field):
    setattr(ready.runtime.model.config, field, True)
    _refused(ready)
    assert ready.runtime.events[-2:] == ["load", "leave cpu"]


@pytest.mark.parametrize("kind", [
    "label-count", "eval", "child-eval", "dtype", "device", "buffer", "finite",
])
def test_model_state_refusals(ready, kind):
    model = ready.runtime.model
    if kind == "label-count":
        model.num_labels = 2
    elif kind == "eval":
        model.training = True
    elif kind == "child-eval":
        model.classifier.dense.training = True
    elif kind == "dtype":
        model.backbone.dtype = object()
    elif kind == "device":
        model.backbone.device.type = "cuda"
    elif kind == "buffer":
        model.buffer.device.type = "cuda"
    else:
        model.backbone.finite = False
    _refused(ready)
    assert "load" in ready.runtime.events
    if kind in {"label-count", "eval", "child-eval", "dtype", "device"}:
        assert "finite" not in ready.runtime.events


@pytest.mark.parametrize("end", [True, float("nan"), float("inf"), 0])
def test_invalid_or_elapsed_end_precedes_effects(ready, end):
    _refused(ready, end=end)
    assert ready.runtime.events == []


@pytest.mark.parametrize("event", ["verified", "torch", "enter cpu", "load", "finite", "leave cpu"])
@pytest.mark.parametrize("failure", ["expiry", "lease"])
def test_original_end_and_lease_gate_each_stage(ready, monkeypatch, event, failure):
    current = time.monotonic()
    monkeypatch.setattr(staging, "time", SimpleNamespace(monotonic=lambda: current))

    def after_event(observed):
        nonlocal current
        if observed == event:
            if failure == "expiry":
                current = ready.end
            else:
                ready.lease.close()

    ready.runtime.on_event = after_event
    _refused(ready)
    assert event in ready.runtime.events
    if event in {"verified", "torch", "enter cpu"}:
        assert "load" not in ready.runtime.events
    if event != "leave cpu":
        assert ready.runtime.events.count("finite") <= (1 if event == "finite" else 0)
    assert ready.runtime.placement is None


def test_end_crossed_during_final_ownership_check_withholds_result(ready, monkeypatch):
    current = time.monotonic()
    original = gpu_device_lease.DeviceLease.assert_owned

    def assert_owned(lease):
        nonlocal current
        original(lease)
        if ready.runtime.events[-1:] == ["leave cpu"]:
            current = ready.end

    monkeypatch.setattr(staging, "time", SimpleNamespace(monotonic=lambda: current))
    monkeypatch.setattr(gpu_device_lease.DeviceLease, "assert_owned", assert_owned)
    _refused(ready)
    assert ready.runtime.events.count("finite") == 5


@pytest.mark.parametrize("event,error_type", [
    ("torch", InterruptedError),
    ("load", KeyboardInterrupt),
    ("load", CancelledError),
    ("finite", asyncio.CancelledError),
    ("leave cpu", SystemExit),
])
def test_interruption_preserves_identity_and_lease(ready, event, error_type):
    error = error_type("synthetic non-authoritative marker")

    def interrupt(observed):
        if observed == event:
            raise error

    ready.runtime.on_event = interrupt
    with pytest.raises(error_type) as caught:
        ready.load()
    assert caught.value is error and ready.runtime.placement is None
    ready.lease.assert_owned()


@pytest.mark.parametrize("error_type", [InterruptedError, CancelledError])
def test_wrapped_descriptor_interruption_keeps_identity(ready, monkeypatch, error_type):
    error = error_type("synthetic non-authoritative marker")

    def interrupted(*args):
        raise error

    with monkeypatch.context() as patch:
        patch.setattr(staging.embedding_job_ownership.fcntl, "flock", interrupted)
        with pytest.raises(error_type) as caught:
            ready.load()
    assert caught.value is error
    assert ready.runtime.events == []
    ready.lease.assert_owned()


def test_ordinary_failure_does_not_keep_the_failed_model(ready):
    model = weakref.ref(ready.runtime.model)

    def fault(observed):
        if observed == "finite":
            raise OSError("synthetic non-authoritative marker")

    ready.runtime.on_event = fault
    refused = _refused(ready)
    ready.runtime.model = None
    gc.collect()
    assert model() is None
    assert "finite" in ready.runtime.events
    assert refused.args == (_REFUSAL,)
    ready.lease.assert_owned()


def test_module_import_keeps_framework_dormant(monkeypatch):
    import importlib
    from builtins import __import__ as original_import

    def guarded(name, *args, **kwargs):
        assert name.split(".")[0] not in {"torch", "transformers", "tokenizers", "safetensors"}
        return original_import(name, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr("builtins.__import__", guarded)
        patch.setattr(importlib, "import_module", lambda name: pytest.fail(name))
        importlib.reload(staging)
