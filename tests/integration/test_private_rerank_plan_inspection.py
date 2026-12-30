"""Offline inspection with pinned synthetic inputs and real profile metadata checks."""

import asyncio
import builtins
import hashlib
import importlib
import importlib.util
import json
import os
import shutil
import socket
import subprocess
import sys
import tomllib
from concurrent.futures import CancelledError
from pathlib import Path
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import gpu_device_lease
from slaif_raggedized_helper import gpu_worker_protocol as wire
from slaif_raggedized_helper import private_rerank_classifier
from slaif_raggedized_helper import private_rerank_plan as plan
from slaif_raggedized_helper.private_rerank_owned_worker import RerankOwnedWorker
from slaif_raggedized_helper.tokenizer_session import Session

ROOT = Path(__file__).resolve().parents[2]
LOCK = ROOT / "worker_profiles/gpu/uv.lock"
CHECKED = plan.RerankPlanInspection.INPUTS_CHECKED
UNAVAILABLE = plan.RerankPlanInspection.INPUTS_UNAVAILABLE


def _write_metadata(root, name, version):
    directory = root / f"{name.replace('-', '_')}-{version}.dist-info"
    directory.mkdir()
    target = directory / "METADATA"
    target.write_text(
        f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n", encoding="utf-8",
    )
    return target


@pytest.fixture
def inputs(tmp_path, monkeypatch):
    framework = tmp_path / "framework-packages"
    framework.mkdir()
    inventory = {
        row["name"]: _write_metadata(framework, row["name"], row["version"])
        for row in tomllib.loads(LOCK.read_text(encoding="utf-8"))["package"]
        if "registry" in row.get("source", {})
    }
    assert len(inventory) == 57
    monkeypatch.syspath_prepend(str(framework))

    runtime = tmp_path / "native-runtime"
    executable = runtime / "bin/python3.12"
    executable.parent.mkdir(parents=True)
    executable.touch()
    native_module = tmp_path / "native-packages/tokenizers/__init__.py"
    native_module.parent.mkdir(parents=True)
    native_module.touch()
    artifact = tmp_path / "tokenizer.json"
    artifact.write_bytes(b'{"synthetic":true}')
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    revision = "a" * 40
    fingerprint_preimage = (
        f'{{"artifact_sha256":"{digest}","backend_version":"0.21.4","mode":"pair",'
        f'"model_revision":"{revision}","preprocessing":"identity","role":"reranker_pair",'
        '"serialization":"utf8-json-v1;no-truncation;no-padding;special-tokens","version":1}'
    )
    fields = dict(
        schema_version=1, classifier_name="BAAI/bge-reranker-v2-m3",
        classifier_directory=str(tmp_path / "unavailable-classifier"),
        classifier_revision=revision, classifier_artifact_sha256="b" * 64,
        classifier_config_sha256="c" * 64, tokenizer_revision=revision,
        tokenizer_artifact=str(artifact), tokenizer_artifact_sha256=digest,
        tokenizer_preprocessing="identity",
        expected_tokenizer_fingerprint=(
            "sha256:" + hashlib.sha256(fingerprint_preimage.encode()).hexdigest()
        ),
        native_runtime_root=str(runtime), native_packages_root=str(native_module.parents[1]),
        native_python="python3.12", device_uuid="GPU-aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
        private_socket_root=str(tmp_path / "unavailable-socket"), authorized_uid=os.getuid(),
        pair_limit=12, batch_ceiling=2, warm_query="synthetic", warm_passage="synthetic pair",
    )
    directory = tmp_path / "approved"
    directory.mkdir(mode=0o700)
    path = directory / "plan.json"

    def write():
        raw = json.dumps(fields).encode()
        path.write_bytes(raw)
        path.chmod(0o600)
        return hashlib.sha256(raw).hexdigest()

    def inspect(pin=None, *, end=None, entry=plan.inspect_private_rerank_plan):
        return entry(
            str(path), plan_sha256=write() if pin is None else pin,
            end=monotonic() + 10.0 if end is None else end,
        )

    return SimpleNamespace(
        fields=fields, path=path, framework=framework, inventory=inventory, artifact=artifact,
        runtime=runtime, executable=executable, native_module=native_module,
        write=write, inspect=inspect,
    )


def _synthetic_interpreter(monkeypatch, module, *, implementation="CPython", version=(3, 12)):
    monkeypatch.setattr(
        module, "platform", SimpleNamespace(python_implementation=lambda: implementation),
    )
    monkeypatch.setattr(
        module, "sys", SimpleNamespace(version_info=version, exception=sys.exception),
    )


@pytest.fixture
def synthetic_cpython312(monkeypatch):
    _synthetic_interpreter(monkeypatch, plan)


@pytest.fixture(autouse=True)
def dormant_boundaries(monkeypatch):
    observed_imports = {"torch", "transformers", "safetensors", "tokenizers"}

    def forbidden(*args, **kwargs):
        pytest.fail("inspection touched a dormant runtime boundary")

    def guard_import(original):
        def guarded(name, *args, **kwargs):
            if name.split(".")[0] in observed_imports:
                forbidden()
            return original(name, *args, **kwargs)
        return guarded

    monkeypatch.setattr(builtins, "__import__", guard_import(builtins.__import__))
    monkeypatch.setattr(importlib, "import_module", guard_import(importlib.import_module))
    monkeypatch.setattr(subprocess, "Popen", forbidden)
    monkeypatch.setattr(socket, "socket", forbidden)
    monkeypatch.setattr(gpu_device_lease, "acquire", forbidden)
    monkeypatch.setattr(private_rerank_classifier, "verify_rerank_artifacts", forbidden)
    monkeypatch.setattr(RerankOwnedWorker, "assemble", forbidden)
    monkeypatch.setattr(Session, "__init__", forbidden)


@pytest.fixture
def installed_module(tmp_path, monkeypatch):
    app_root = tmp_path / "installed"
    package = app_root / "slaif_raggedized_helper"
    bundled_lock = package / "_worker_profiles/gpu/uv.lock"
    bundled_lock.parent.mkdir(parents=True)
    shutil.copyfile(LOCK, bundled_lock)
    _write_metadata(app_root, "slaif-raggedized-helper", "0.1.0")
    implementation = package / Path(plan.__file__).name
    shutil.copyfile(plan.__file__, implementation)
    spec = importlib.util.spec_from_file_location(
        f"{plan.__package__}._installed_inspection_fixture", implementation,
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    _synthetic_interpreter(monkeypatch, module)
    return module, bundled_lock


def test_source_profile_checks_inputs(inputs, synthetic_cpython312):
    assert inputs.inspect() is CHECKED
    assert str(CHECKED) == "inputs checked"
    assert not Path(inputs.fields["private_socket_root"]).exists()
    assert not Path(inputs.fields["classifier_directory"]).exists()


def test_separate_installed_layout_uses_bundled_lock(inputs, installed_module):
    module, lock = installed_module
    inspect = module.inspect_private_rerank_plan
    outcomes = module.RerankPlanInspection
    assert inputs.inspect(entry=inspect) is outcomes.INPUTS_CHECKED
    lock.write_bytes(lock.read_bytes() + b"\n")
    assert inputs.inspect(entry=inspect) is outcomes.INPUTS_UNAVAILABLE
    lock.unlink()
    assert inputs.inspect(entry=inspect) is outcomes.INPUTS_UNAVAILABLE


def test_actual_interpreter_contract(inputs, monkeypatch):
    calls = []
    profile = wire.profile

    def observe(lock, packages):
        calls.append(packages)
        return profile(lock, packages)

    monkeypatch.setattr(wire, "profile", observe)
    if sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12):
        assert inputs.inspect() is CHECKED
        assert calls == [inputs.framework]
    else:
        assert inputs.inspect() is UNAVAILABLE
        assert calls == []


@pytest.mark.parametrize("kind", ["implementation", "version"])
def test_synthetic_interpreter_mismatch(inputs, monkeypatch, kind):
    overrides = {"implementation": "PyPy"} if kind == "implementation" else {"version": (3, 14)}
    _synthetic_interpreter(monkeypatch, plan, **overrides)

    def unexpected(_):
        pytest.fail("interpreter refusal reached profile selection")

    monkeypatch.setattr(wire, "_profile_path", unexpected)
    assert inputs.inspect() is UNAVAILABLE


@pytest.mark.parametrize("change", ["pin", "fingerprint", "schema"])
def test_plan_refusals_precede_profile(inputs, synthetic_cpython312, monkeypatch, change):
    def unexpected(_):
        pytest.fail("plan refusal reached profile selection")

    monkeypatch.setattr(wire, "_profile_path", unexpected)
    if change == "pin":
        pin = inputs.write()
        inputs.path.write_bytes(inputs.path.read_bytes() + b"\n")
    else:
        if change == "fingerprint":
            inputs.fields["expected_tokenizer_fingerprint"] = "sha256:" + "d" * 64
        else:
            inputs.fields["unexpected"] = True
        pin = inputs.write()
    result = inputs.inspect(pin)
    assert result is UNAVAILABLE
    assert str(result) == "inputs unavailable"


@pytest.mark.parametrize(
    "change",
    ["missing-torch", "missing-dependency", "extra", "co-installed", "wrong-version",
     "duplicate-header"],
)
def test_framework_inventory_refusal(inputs, synthetic_cpython312, monkeypatch, change):
    if change in {"missing-torch", "missing-dependency"}:
        name = "torch" if change == "missing-torch" else "safetensors"
        shutil.rmtree(inputs.inventory[name].parent)
    elif change == "extra":
        _write_metadata(inputs.framework, "synthetic-extra", "1.0")
    elif change == "co-installed":
        _write_metadata(inputs.framework, "slaif-raggedized-helper", "0.1.0")
    elif change == "wrong-version":
        inputs.inventory["torch"].write_text("Name: torch\nVersion: 0.0\n", encoding="utf-8")
    else:
        with inputs.inventory["torch"].open("a", encoding="utf-8") as target:
            target.write("Name: torch\n")

    def unexpected(*args):
        pytest.fail("framework refusal reached native checks")

    monkeypatch.setattr(plan, "_check_native_inputs", unexpected)
    assert inputs.inspect() is UNAVAILABLE


@pytest.mark.parametrize(
    "change", ["same-root", "nested-native-root", "ancestor-native-root", "missing-root",
               "missing-python", "missing-module", "altered-artifact"],
)
def test_native_input_refusal(inputs, synthetic_cpython312, change):
    if change in {"same-root", "nested-native-root", "ancestor-native-root", "missing-root"}:
        packages = {
            "same-root": inputs.framework,
            "nested-native-root": inputs.framework / "nested",
            "ancestor-native-root": inputs.framework.parent,
            "missing-root": inputs.framework.parent / "missing",
        }[change]
        if change != "missing-root":
            module = packages / "tokenizers/__init__.py"
            module.parent.mkdir(parents=True, exist_ok=True)
            module.touch()
        inputs.fields["native_packages_root"] = str(packages)
    elif change == "missing-python":
        inputs.executable.unlink()
    elif change == "missing-module":
        inputs.native_module.unlink()
    else:
        inputs.artifact.write_bytes(b'{"changed":true}')
    assert inputs.inspect() is UNAVAILABLE


@pytest.mark.parametrize("end_kind", ["expired", "over-reader-cap", "nonfinite"])
def test_initial_end_refusal(inputs, synthetic_cpython312, monkeypatch, end_kind):
    ends = {
        "expired": monotonic(),
        "over-reader-cap": monotonic() + 60.0,
        "nonfinite": float("inf"),
    }

    def unexpected(_):
        pytest.fail("invalid end reached profile selection")

    monkeypatch.setattr(wire, "_profile_path", unexpected)
    assert inputs.inspect(end=ends[end_kind]) is UNAVAILABLE


@pytest.mark.parametrize(
    "boundary", ["file", "lock-selection", "distribution", "profile", "native"],
)
def test_expiry_at_boundary(inputs, synthetic_cpython312, monkeypatch, boundary):
    end = monotonic() + 10.0
    elapsed = False
    observed = []

    def observe(name, original):
        def wrapped(*args, **kwargs):
            nonlocal elapsed
            observed.append(name)
            if name == "file":
                assert args[1] is end
            result = original(*args, **kwargs)
            if name == boundary:
                elapsed = True
            return result
        return wrapped

    checks = [
        ("file", plan, "read_serving_declaration"),
        ("lock-selection", wire, "_profile_path"),
        ("distribution", plan.metadata, "distribution"),
        ("profile", wire, "profile"),
        ("native", plan, "_check_native_inputs"),
    ]
    for name, module, attribute in checks:
        monkeypatch.setattr(module, attribute, observe(name, getattr(module, attribute)))
    monkeypatch.setattr(plan, "monotonic", lambda: end if elapsed else end - 1.0)

    assert inputs.inspect(end=end) is UNAVAILABLE
    order = [name for name, _, _ in checks]
    assert observed == order[:order.index(boundary) + 1] + (
        ["distribution"] if boundary == "native" else []
    )


@pytest.mark.parametrize(
    "error_type", [InterruptedError, CancelledError, asyncio.CancelledError, KeyboardInterrupt],
)
def test_original_interruption_from_profile(inputs, synthetic_cpython312, monkeypatch, error_type):
    original = error_type("synthetic non-authoritative marker")

    def interrupted(*args):
        raise original

    monkeypatch.setattr(wire, "profile", interrupted)
    with pytest.raises(error_type) as caught:
        inputs.inspect()
    assert caught.value is original


def test_original_interruption_from_native_files(inputs, synthetic_cpython312, monkeypatch):
    original = InterruptedError("synthetic non-authoritative marker")
    resolve = Path.resolve

    def interrupted(path, *args, **kwargs):
        if path == inputs.runtime:
            raise original
        return resolve(path, *args, **kwargs)

    monkeypatch.setattr(Path, "resolve", interrupted)
    with pytest.raises(InterruptedError) as caught:
        inputs.inspect()
    assert caught.value is original


def test_native_refusal_during_unrelated_interruption(inputs, synthetic_cpython312):
    inputs.executable.unlink()
    try:
        raise InterruptedError("synthetic non-authoritative marker")
    except InterruptedError:
        assert inputs.inspect() is UNAVAILABLE
