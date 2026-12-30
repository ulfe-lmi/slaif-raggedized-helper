"""Checked plan assembly with an owned file, recorded device and disposable lease."""

import asyncio
import hashlib
import json
import subprocess
import sys
import time
from concurrent.futures import CancelledError
from pathlib import Path
from threading import current_thread
from types import SimpleNamespace

import pytest
from test_private_rerank_forward import RecordingClassifier, RecordingTorch
from test_private_rerank_owned_worker import lane as lane
from test_private_rerank_owned_worker import native_config as native_config
from test_private_rerank_owned_worker import placement_ready as placement_ready
from test_private_rerank_owned_worker import staging_ready as staging_ready
from test_private_rerank_placement import assert_lease_held

from slaif_raggedized_helper import private_rerank_plan as plan
from slaif_raggedized_helper import private_rerank_warmup as warmup
from slaif_raggedized_helper import rerank_pair_admission as admission
from slaif_raggedized_helper.private_rerank_owned_worker import RerankOwnedWorker
from slaif_raggedized_helper.private_rerank_worker import PrivateRerankWorker
from slaif_raggedized_helper.schema import LicenseStatus, ModelLock


@pytest.fixture
def case(lane, tmp_path, monkeypatch):  # noqa: F811
    inputs = lane.inputs
    lock, definition, runtime = inputs["lock"], inputs["definition"], inputs["runtime"]
    # Independent canonical preimage for this fixed synthetic definition.
    pair_wire = (
        f'{{"artifact_sha256":"{definition.sha256}","backend_version":"0.21.4","mode":"pair",'
        f'"model_revision":"{lock.revision}","preprocessing":"identity","role":"reranker_pair",'
        '"serialization":"utf8-json-v1;no-truncation;no-padding;special-tokens","version":1}'
    )
    fields = dict(
        schema_version=1, classifier_directory=str(inputs["directory"]),
        classifier_name=lock.model_name, classifier_revision=lock.revision,
        classifier_artifact_sha256=lock.artifact_sha256,
        classifier_config_sha256=inputs["config_sha256"],
        tokenizer_revision=lock.tokenizer_revision, tokenizer_artifact=str(definition.artifact),
        tokenizer_artifact_sha256=definition.sha256, tokenizer_preprocessing="identity",
        expected_tokenizer_fingerprint="sha256:" + hashlib.sha256(pair_wire.encode()).hexdigest(),
        native_runtime_root=str(runtime.root), native_packages_root=str(runtime.packages),
        native_python=runtime.python, device_uuid=inputs["expected_device_uuid"],
        private_socket_root=str(lane.root), authorized_uid=inputs["authorized_uid"],
        pair_limit=12, batch_ceiling=2, warm_query=inputs["warm_query"],
        warm_passage=inputs["warm_passage"],
    )
    approved = tmp_path / "approved-plan"
    approved.mkdir(mode=0o700)
    path = approved / "worker.json"
    read, assemble = plan.read_serving_declaration, RerankOwnedWorker.assemble
    reads, assemblies = [], []

    def observe_read(path, end):
        reads.append((path, end))
        return read(path, end)

    def observe_assembly(owner, directory, lock, **kwargs):
        assemblies.append((owner, directory, lock, kwargs))
        return assemble(owner, directory, lock, **kwargs)

    monkeypatch.setattr(plan, "read_serving_declaration", observe_read)
    monkeypatch.setattr(RerankOwnedWorker, "assemble", observe_assembly)

    def write(raw=None):
        data = json.dumps(fields).encode("utf-8") if raw is None else raw
        path.write_bytes(data)
        path.chmod(0o600)
        return hashlib.sha256(data).hexdigest()

    def assemble_plan(pin, **overrides):
        kwargs = dict(plan_sha256=pin, owner=lane.owner, lease=inputs["lease"], end=inputs["end"])
        return plan.assemble_private_rerank_plan(**({"path": str(path)} | kwargs | overrides))

    return SimpleNamespace(
        lane=lane, fields=fields, path=path, write=write, assemble=assemble_plan,
        reads=reads, assemblies=assemblies,
    )


def _refused(case, pin, **kwargs):
    with pytest.raises(plan.RerankPlanError) as caught:
        case.assemble(pin, **kwargs)
    assert caught.value.args == ("private reranker plan refused",)
    assert caught.value.__cause__ is caught.value.__context__ is None


def _assert_unattempted(case):
    assert case.assemblies == case.lane.place_calls == []
    assert not case.lane.owner._attempted
    assert_lease_held(case.lane.device)


def _assert_cold(case, worker):
    assert type(worker) is PrivateRerankWorker
    assert worker is case.lane.owner._worker
    assert not worker._startup_attempted and not worker._resident._warmed
    assert not worker.readiness()
    assert worker._transport._listener is worker._transport._accept_thread is None
    assert not list(case.lane.root.iterdir())


def test_checked_file_assembles_exact_cold_borrow_and_settles(case):
    pin = case.write()
    case.path.chmod(0o400)

    worker = case.assemble(pin)

    lane = case.lane
    inputs = lane.inputs
    _assert_cold(case, worker)
    assert case.reads == [(str(case.path), inputs["end"])]
    assert case.reads[0][1] is inputs["end"]
    [(owner, directory, lock, delegated)] = case.assemblies
    assert owner is lane.owner and directory == str(inputs["directory"])
    assert type(lock) is ModelLock and lock == inputs["lock"]
    assert lock.license_status is LicenseStatus.UNKNOWN
    expected = {key: value for key, value in inputs.items() if key not in ("directory", "lock")}
    expected.update(private_root=str(lane.root))
    assert delegated == expected
    assert delegated["lease"] is inputs["lease"] and delegated["end"] is inputs["end"]
    resident = worker._resident
    assert resident._definition is delegated["definition"]
    assert resident._runtime is delegated["runtime"] and resident._startup_end is inputs["end"]
    assert resident._model is lane.device.cpu.runtime.model
    assert resident._framework is lane.device.torch
    assert worker._transport._tokenizer_fingerprint == case.fields["expected_tokenizer_fingerprint"]
    assert worker._transport._model_fingerprint == "sha256:" + lock.artifact_sha256
    assert len(lane.place_calls) == 1
    assert lane.device.moves == [{"device": "cuda:0", "dtype": lane.device.torch.float16}]
    assert lane.device.synchronizations == ["cuda:0"]

    assert owner.drain_and_cleanup(0) is True
    assert resident._closed and resident._model is resident._framework is None
    assert worker._transport._released and worker._transport.owned_threads == 0
    assert owner._worker is owner._placement._held is None
    assert lane.device.synchronizations == ["cuda:0", "cuda:0"]
    assert_lease_held(lane.device)


@pytest.mark.parametrize("full_width", [True, False], ids=["full-width", "short-width"])
def test_checked_plan_warmup_width_controls_readiness_and_drain(case, monkeypatch, full_width):
    pair_limit = 1280
    passage_tokens = pair_limit - 4 if full_width else 1
    query, passage = " hello ", "café " * passage_tokens
    case.fields.update(pair_limit=pair_limit, warm_query=query, warm_passage=passage)
    encoded = []
    encode = warmup._encode_fixture

    def observe_encoding(query, passage, definition, runtime, limit, end):
        result = encode(query, passage, definition, runtime, limit, end)
        encoded.append((query, passage, limit, end, result))
        return result

    monkeypatch.setattr(warmup, "_encode_fixture", observe_encoding)
    worker = case.assemble(case.write())
    _assert_cold(case, worker)
    assert encoded == []
    owner, device = case.lane.owner, case.lane.device
    recorder = RecordingTorch()
    recorder.float16 = device.torch.float16
    classifier = RecordingClassifier(recorder)
    for name in ("long", "float32", "is_tensor", "tensor", "inference_mode", "autocast"):
        monkeypatch.setattr(device.torch, name, getattr(recorder, name), raising=False)
    resident, transport = worker._resident, worker._transport
    monkeypatch.setattr(
        type(resident._model), "__call__", lambda _, **kw: classifier(**kw), raising=False,
    )
    monkeypatch.setattr(admission, "_monotonic", time.monotonic)

    assert worker.start() is full_width
    assert worker.readiness() is full_width
    assert transport.socket_path.exists() is full_width
    [(actual_query, actual_passage, limit, end, result)] = encoded
    assert (actual_query, actual_passage, limit) == (query, passage, pair_limit)
    assert end is case.lane.inputs["end"]
    row = (1, 3, 2) + (4,) * passage_tokens + (2,)
    assert result.ids == row and result.count.count == len(row)
    model_calls = [event for event in recorder.events if event[0] == "model"]
    accept_thread = transport._accept_thread
    if full_width:
        assert model_calls == [("model", (row, row), ((1,) * pair_limit,) * 2)]
        assert worker.run_turn(0) is None and worker._handoff._consumer is current_thread()
        assert accept_thread is not None
    else:
        assert model_calls == [] and accept_thread is None
    assert owner.drain_and_cleanup(0) is True
    assert not worker.readiness() and not transport.socket_path.exists()
    if accept_thread is not None:
        assert not accept_thread.is_alive()
    assert resident._closed and transport._released and transport.owned_threads == 0
    assert owner._worker is owner._placement._held is None
    assert device.synchronizations == ["cuda:0"] * (3 if full_width else 2)
    assert_lease_held(device)


def test_wrong_raw_pin_precedes_decode(case, monkeypatch):
    actual_pin = case.write(b"\xff")
    wrong_pin = "0" * 64
    assert actual_pin != wrong_pin
    seen = []
    decode = plan._decode_plan

    def observe(raw):
        seen.append(raw)
        return decode(raw)

    monkeypatch.setattr(plan, "_decode_plan", observe)
    _refused(case, wrong_pin)
    assert len(case.reads) == 1 and seen == []
    _refused(case, actual_pin)
    assert len(case.reads) == 2 and seen == [b"\xff"]
    _assert_unattempted(case)


@pytest.mark.parametrize("kind", ["mode", "linked", "oversize"])
def test_checked_plan_file_refusal_precedes_decode(case, monkeypatch, kind):
    pin = case.write()
    if kind == "mode":
        case.path.chmod(0o644)
    elif kind == "linked":
        target = case.path.rename(case.path.with_name("target.json"))
        case.path.symlink_to(target)
    else:
        pin = case.write(b" " * 16_385)
    decoded = []
    monkeypatch.setattr(plan, "_decode_plan", decoded.append)
    _refused(case, pin)
    assert len(case.reads) == 1 and decoded == []
    _assert_unattempted(case)


@pytest.mark.parametrize(
    "raw",
    [b"\xff", b"\xef\xbb\xbf{}", b"[]", b"{}", b"{}{}", b'{"a":NaN}', b"\x00{}"],
    ids=["utf8", "bom", "array", "missing", "trailing", "constant", "nul"],
)
def test_malformed_pinned_bytes_refused(case, raw):
    _refused(case, case.write(raw))
    _assert_unattempted(case)


@pytest.mark.parametrize("key", ['"schema_version"', '"schema_\\u0076ersion"'])
def test_duplicate_decoded_field_refused(case, key):
    raw = ("{" + key + ":1," + json.dumps(case.fields)[1:]).encode("utf-8")
    _refused(case, case.write(raw))
    _assert_unattempted(case)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("extra", None),
        ("schema_version", 2),
        ("schema_version", True),
        ("schema_version", 1.0),
        ("classifier_name", "synthetic-other-model"),
        ("classifier_revision", "A" * 40),
        ("classifier_artifact_sha256", "A" * 64),
        ("classifier_config_sha256", "0" * 63),
        ("tokenizer_artifact_sha256", False),
        ("tokenizer_preprocessing", " "),
        ("tokenizer_preprocessing", "x" * 257),
        ("tokenizer_preprocessing", "\ud800"),
        ("tokenizer_preprocessing", "identity\x00"),
        ("tokenizer_revision", "b" * 40),
        ("expected_tokenizer_fingerprint", "sha256:" + "B" * 64),
        ("expected_tokenizer_fingerprint", "sha256:" + "b" * 64),
        ("native_python", "/bin/python3.12"),
        ("native_python", "python3.13"),
        ("device_uuid", "GPU-12345678-1234-1234-1234-123456789abD"),
        ("authorized_uid", True),
        ("authorized_uid", 2**32),
        ("pair_limit", 0),
        ("pair_limit", 1281),
        ("batch_ceiling", True),
        ("batch_ceiling", 3),
        ("classifier_directory", "/./example"),
        ("tokenizer_artifact", "/example/../tokenizer.json"),
        ("native_runtime_root", "//native"),
        ("native_packages_root", "/packages/"),
        ("private_socket_root", "sockets"),
        ("private_socket_root", "/"),
        ("private_socket_root", "/ab\\cd"),
        ("private_socket_root", "/ab:cd"),
        ("private_socket_root", "/" + "é" * 128),
        ("native_runtime_root", "/" + "/".join(["a"] * 65)),
        ("native_packages_root", "/" + "/".join(["a" * 255] * 17)),
    ],
    ids=[
        "extra", "version", "bool-version", "float-version", "name", "revision-format",
        "artifact-pin", "config-pin", "tokenizer-pin", "blank-preprocessing",
        "long-preprocessing", "surrogate", "control", "revision-mismatch",
        "fingerprint-format", "fingerprint-mismatch", "python-path", "python-version",
        "uuid", "bool-uid", "uid-limit", "zero-limit", "oversize-limit", "bool-batch",
        "batch-choice", "dot", "dotdot", "double-slash", "trailing-slash", "relative",
        "root", "backslash", "colon", "component-bytes", "component-count", "path-bytes",
    ],
)
def test_exact_schema_and_pair_binding_precede_delegate(case, field, value):
    case.fields[field] = value
    _refused(case, case.write())
    _assert_unattempted(case)


@pytest.mark.parametrize("field", ["warm_query", "warm_passage"])
@pytest.mark.parametrize(
    "value", [None, "", " \t\n", 12, "\ud800"],
    ids=["missing", "empty", "blank", "integer", "surrogate"],
)
def test_warmup_fields_are_required_nonblank_utf8_strings(case, field, value):
    if value is None:
        del case.fields[field]
    else:
        case.fields[field] = value
    _refused(case, case.write())
    _assert_unattempted(case)


@pytest.mark.parametrize(
    "kind",
    ["path-object", "path-alias", "pin-format", "pin-type", "owner-type", "lease-type", "spent",
     "nan"],
)
def test_invalid_caller_arguments_precede_read(case, kind):
    class PinString(str):
        pass

    pin = case.write()
    overrides = {
        "path-object": {"path": case.path},
        "path-alias": {"path": str(case.path.parent) + "/./worker.json"},
        "pin-format": {"plan_sha256": pin.upper()},
        "pin-type": {"plan_sha256": PinString(pin)},
        "owner-type": {"owner": object()},
        "lease-type": {"lease": object()},
        "spent": {"end": time.monotonic() - 1.0},
        "nan": {"end": float("nan")},
    }
    _refused(case, pin, **overrides[kind])
    assert case.reads == []
    _assert_unattempted(case)


@pytest.mark.parametrize("boundary", ["read_serving_declaration", "_decode_plan",
                                      "definition_fingerprint"])
def test_elapsed_boundary_refuses_before_delegate(case, monkeypatch, boundary):
    expired = False
    original = getattr(plan, boundary)
    end = case.lane.inputs["end"]

    def finish(*args, **kwargs):
        nonlocal expired
        result = original(*args, **kwargs)
        expired = True
        return result

    monkeypatch.setattr(plan, boundary, finish)
    monkeypatch.setattr(plan, "monotonic", lambda: end if expired else time.monotonic())
    _refused(case, case.write())
    assert len(case.reads) == 1 and expired
    _assert_unattempted(case)


def test_final_expiry_retains_actual_worker_for_settlement(case, monkeypatch):
    assemble = RerankOwnedWorker.assemble
    workers = []

    def assemble_at_cutoff(owner, *args, **kwargs):
        worker = assemble(owner, *args, **kwargs)
        workers.append(worker)
        return worker

    end = case.lane.inputs["end"]
    monkeypatch.setattr(RerankOwnedWorker, "assemble", assemble_at_cutoff)
    monkeypatch.setattr(plan, "monotonic", lambda: end if workers else time.monotonic())
    _refused(case, case.write())

    [worker] = workers
    assert len(case.assemblies) == 1
    _assert_cold(case, worker)
    assert_lease_held(case.lane.device)
    assert case.lane.owner.drain_and_cleanup(0) is True
    assert worker._resident._closed and worker._transport._released
    assert case.lane.owner._worker is case.lane.owner._placement._held is None
    assert_lease_held(case.lane.device)


def test_non_nominal_result_refused(case, monkeypatch):
    monkeypatch.setattr(RerankOwnedWorker, "assemble", lambda *_args, **_kw: object())
    _refused(case, case.write())
    _assert_unattempted(case)


@pytest.mark.parametrize(
    "error_type", [OSError, InterruptedError, CancelledError, asyncio.CancelledError,
                   KeyboardInterrupt],
)
def test_assembly_fault_preserves_owner_and_interruptions(case, error_type):
    error = error_type("synthetic transfer fault")

    def record(event):
        if event == "move":
            raise error

    lane = case.lane
    lane.device.on_event = record
    pin = case.write()
    if error_type is OSError:
        _refused(case, pin)
    else:
        with pytest.raises(error_type) as caught:
            case.assemble(pin)
        assert caught.value is error

    assert len(case.assemblies) == len(lane.place_calls) == 1
    assert lane.owner._worker is None and lane.owner._placement._held is not None
    assert not list(lane.root.iterdir())
    assert_lease_held(lane.device)
    assert lane.device.synchronizations == []
    lane.device.now = lane.device.end
    assert lane.owner.cleanup() is True
    assert lane.owner._placement._held is None
    assert lane.device.synchronizations == ["cuda:0"]
    assert_lease_held(lane.device)


def test_import_is_dormant():
    script = """
import sys

def observe(event, args):
    assert not event.startswith(('socket.', 'subprocess.', 'os.exec', 'os.posix_spawn'))
    assert event != 'os.system'
    if event == 'import':
        assert args[0].split('.')[0] not in ('torch', 'transformers', 'tokenizers')

sys.addaudithook(observe)
from slaif_raggedized_helper import private_rerank_plan
assert callable(private_rerank_plan.assemble_private_rerank_plan)
assert not {'torch', 'transformers', 'tokenizers'}.intersection(sys.modules)
"""
    completed = subprocess.run(
        [sys.executable, "-B", "-c", script],
        cwd=Path(__file__).resolve().parents[2], capture_output=True, timeout=5,
    )
    assert completed.returncode == 0, completed.stderr.decode()
