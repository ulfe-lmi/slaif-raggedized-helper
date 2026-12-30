"""The closed operator declaration and the one approved application config read."""

import json
import math
import subprocess
import sys
from dataclasses import FrozenInstanceError
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import private_online_serving_operator_input as inputs

REFUSAL = "^private serving operator input refused$"


@pytest.fixture
def declaration(tmp_path):
    return {
        "version": 1,
        "expected_snapshot_id": "sha256:" + "ab" * 32,
        "expected_generation": 17,
        "query_profile": "fixture-query",
        "rerank_profile": "fixture-rerank",
        "code_scope": "fixture-code-scope",
        "model_scope": "fixture-model-scope",
        "runtime_scope": "fixture-runtime-scope",
        "policy_root": str(tmp_path / "policy"),
        "encoder_declaration": str(tmp_path / "encoder.json"),
        "head_bound_bytes": 4_096,
        "read_bound_bytes": 200,
        "body_ceiling_bytes": 8_100,
        "body_cap_bytes": 12_300,
        "send_chunk_bytes": 800,
        "byte_ceiling": 10_400,
        "default_result_count": 4,
        "max_result_count": 15,
        "supported_retrieval_modes": ["hybrid", "lexical"],
        "supported_response_languages": ["en", "sl", "sl-ž"],
        "total_slots": 12,
        "per_principal_slots": 3,
        "address_capacity": 231,
        "aggregate_read_cap": 118_000,
    }


@pytest.fixture
def app_data(tmp_path):
    return {
        "generator": {
            "route": {
                "base_url": "http://gateway.invalid/v1",
                "model": "fixture-generator",
                "api": "v1-responses",
                "timeout_seconds": 4,
            },
            "context_expected_tokens": 32768,
            "output_reserve_tokens": 1536,
            "deadline_seconds": 9,
            "max_inflight": 1,
        },
        "profiles": [
            {
                "name": "fixture-query",
                "purpose": "online_query_embedding",
                "device": "cpu",
                "dtype": "fp32",
            },
            {
                "name": "fixture-rerank",
                "purpose": "online_rerank",
                "device": "gpu",
                "dtype": "fp16",
            },
        ],
        "serving_listener": {"host": "127.0.0.1", "port": 0, "backlog": 7},
        "serving_process": {"accept_wait_seconds": 3, "operation_duration_seconds": 6.25},
        "serving_store_roots": {
            "originals": str(tmp_path / "originals"),
            "derived": str(tmp_path / "derived"),
            "snapshots": str(tmp_path / "snapshots"),
        },
    }


@pytest.fixture
def app_path(tmp_path, app_data):
    path = tmp_path / "app.json"
    path.write_text(json.dumps(app_data), encoding="utf-8")
    path.chmod(0o600)
    return path


@pytest.fixture
def load_calls(monkeypatch):
    real_load = cfg.load_config
    calls = []

    def observe(path):
        call = {"path": path}
        calls.append(call)
        config = real_load(path)
        call["config"] = config
        call["before"] = config.model_dump()
        return config

    monkeypatch.setattr(cfg, "load_config", observe)
    return calls


@pytest.fixture
def end(monkeypatch):
    now = 123.25
    monkeypatch.setattr(inputs, "time", SimpleNamespace(monotonic=lambda: now))
    return now + 5.0


def _raw(record):
    return json.dumps(record).encode("utf-8")


def test_preparation_preserves_the_exact_loaded_config_and_original_inputs(
    declaration, app_path, load_calls, end
):
    path = str(app_path)
    result = inputs.prepare(_raw(declaration), path, startup_end=end)

    assert len(load_calls) == 1
    call = load_calls[0]
    assert call["path"] is path
    config = call["config"]
    assert type(result) is inputs.PreparedOperatorInput
    assert result.config is config
    assert result.listener is config.serving_listener
    assert result.process is config.serving_process
    assert result.roots is config.serving_store_roots
    assert result.store_root is config.serving_store_roots.snapshots
    assert result.startup_end is end
    assert config.model_dump() == call["before"]
    assert result.process.accept_wait_seconds == 3.0
    assert result.process.operation_duration_seconds == 6.25
    assert type(result.declaration) is inputs.OperatorInput
    for field, value in declaration.items():
        if type(value) is list:
            value = frozenset(value)
        actual = getattr(result.declaration, field)
        assert type(actual) is type(value)
        assert actual == value
    assert repr(result) == "PreparedOperatorInput(<redacted>)"
    assert repr(result.declaration) == "OperatorInput(<redacted>)"
    with pytest.raises(FrozenInstanceError):
        result.startup_end = end + 1
    with pytest.raises(FrozenInstanceError):
        result.declaration.total_slots = 1


def test_exact_byte_and_list_caps_and_zero_aggregate_budget_are_admitted(declaration):
    declaration["supported_retrieval_modes"] = [f"mode-{i}" for i in range(64)]
    declaration["supported_response_languages"] = [f"language-{i}" for i in range(64)]
    declaration["expected_generation"] = 2**63 - 1
    declaration["address_capacity"] = 4_096
    declaration["aggregate_read_cap"] = 0
    bounded = _raw(declaration).ljust(16_384)

    admitted = inputs.admit(bounded)

    assert len(admitted.supported_retrieval_modes) == 64
    assert len(admitted.supported_response_languages) == 64
    assert admitted.expected_generation == 2**63 - 1
    assert admitted.address_capacity == 4_096
    assert admitted.aggregate_read_cap == 0
    with pytest.raises(inputs.OperatorInputRefused, match=REFUSAL):
        inputs.admit(bounded + b" ")


@pytest.mark.parametrize(
    "raw",
    [b"", b"\xff", b"[]", b"{}", b"null", b"{", b"[" * 65 + b"]" * 65, bytearray(b"{}")],
)
def test_malformed_declaration_bytes_refuse_before_config(raw, app_path, load_calls, end):
    with pytest.raises(inputs.OperatorInputRefused, match=REFUSAL) as refusal:
        inputs.prepare(raw, str(app_path), startup_end=end)
    assert refusal.value.__context__ is None
    assert load_calls == []


@pytest.mark.parametrize(
    "member",
    [
        b'"version":1,',
        b'"vers\\u0069on":1,',
        b'"future_field":1,',
    ],
)
def test_extra_or_duplicate_decoded_members_refuse_before_config(
    member, declaration, app_path, load_calls, end
):
    raw = b"{" + member + _raw(declaration)[1:]
    with pytest.raises(inputs.OperatorInputRefused, match=REFUSAL):
        inputs.prepare(raw, str(app_path), startup_end=end)
    assert load_calls == []


def test_missing_member_refuses_before_config(declaration, app_path, load_calls, end):
    del declaration["per_principal_slots"]
    with pytest.raises(inputs.OperatorInputRefused, match=REFUSAL):
        inputs.prepare(_raw(declaration), str(app_path), startup_end=end)
    assert load_calls == []


@pytest.mark.parametrize(
    "field, value",
    [
        ("version", 2),
        ("version", True),
        ("version", 1.0),
        ("expected_snapshot_id", "sha256:" + "A" * 64),
        ("expected_snapshot_id", "sha256:" + "a" * 64 + "\n"),
        ("expected_generation", 0),
        ("expected_generation", 2**63),
        ("expected_generation", 10**80),
        ("expected_generation", "1"),
        ("query_profile", ""),
        ("rerank_profile", "x" * 129),
        ("code_scope", "x" * 129),
        ("model_scope", "x" * 257),
        ("runtime_scope", "\ud800"),
        ("policy_root", "relative"),
        ("policy_root", "/run/../policy"),
        ("encoder_declaration", "/run//encoder"),
        ("encoder_declaration", "/run/encoder\x00"),
        ("encoder_declaration", "/" + "λ" * 128),
        ("head_bound_bytes", True),
        ("head_bound_bytes", sys.maxsize + 1),
        ("read_bound_bytes", 0),
        ("body_ceiling_bytes", -1),
        ("body_cap_bytes", 0),
        ("send_chunk_bytes", float("inf")),
        ("byte_ceiling", 1.25),
        ("default_result_count", 16),
        ("max_result_count", 61),
        ("total_slots", True),
        ("per_principal_slots", 0),
        ("address_capacity", 4_097),
        ("aggregate_read_cap", 128 * (64 * 1024**2) + 1),
        ("aggregate_read_cap", -1),
        ("supported_retrieval_modes", []),
        ("supported_retrieval_modes", ["same", "same"]),
        ("supported_retrieval_modes", {"nested": ["hybrid"]}),
        ("supported_retrieval_modes", [str(i) for i in range(65)]),
        ("supported_response_languages", ["x" * 129]),
        ("supported_response_languages", ["\ud800"]),
        ("supported_response_languages", [4]),
        ("supported_response_languages", [str(i) for i in range(65)]),
    ],
)
def test_invalid_declared_shapes_refuse_before_config(
    field, value, declaration, app_path, load_calls, end
):
    declaration[field] = value
    with pytest.raises(inputs.OperatorInputRefused, match=REFUSAL):
        inputs.prepare(_raw(declaration), str(app_path), startup_end=end)
    assert load_calls == []


@pytest.mark.parametrize("invalid_end", [123.25, 122.0, 130, True, float("inf"), float("nan")])
def test_bad_or_spent_startup_end_refuses_before_config(
    invalid_end, declaration, app_path, load_calls, end
):
    with pytest.raises(inputs.OperatorInputRefused, match=REFUSAL):
        inputs.prepare(_raw(declaration), str(app_path), startup_end=invalid_end)
    assert load_calls == []


def test_relative_app_reference_refuses_before_config(declaration, load_calls, end):
    with pytest.raises(inputs.OperatorInputRefused, match=REFUSAL):
        inputs.prepare(_raw(declaration), "app.json", startup_end=end)
    assert load_calls == []


@pytest.mark.parametrize("raw_app", [None, b"{", b"\xff", b"[" * 10_000])
def test_missing_or_malformed_app_config_has_one_fixed_refusal(
    raw_app, declaration, app_path, load_calls, end
):
    if raw_app is None:
        app_path.unlink()
    else:
        app_path.write_bytes(raw_app)
    with pytest.raises(inputs.OperatorInputRefused, match=REFUSAL) as refusal:
        inputs.prepare(_raw(declaration), str(app_path), startup_end=end)
    assert refusal.value.__context__ is None
    assert refusal.value.__cause__ is None
    assert load_calls == [{"path": str(app_path)}]


@pytest.mark.parametrize("block", ["serving_listener", "serving_process", "serving_store_roots"])
def test_app_config_without_optional_serving_block_is_admitted_by_ordinary_loader(
    block, declaration, app_data, app_path, load_calls, end
):
    del app_data[block]
    app_path.write_text(json.dumps(app_data), encoding="utf-8")
    with pytest.raises(inputs.OperatorInputRefused, match=REFUSAL):
        inputs.prepare(_raw(declaration), str(app_path), startup_end=end)
    assert len(load_calls) == 1
    assert type(load_calls[0]["config"]) is cfg.RaggedizedConfig
    assert getattr(load_calls[0]["config"], block) is None


@pytest.mark.parametrize(
    "field, name",
    [
        ("query_profile", "fixture-absent"),
        ("query_profile", "fixture-rerank"),
        ("rerank_profile", "fixture-query"),
    ],
)
def test_missing_or_wrong_purpose_profile_refuses_after_one_load(
    field, name, declaration, app_path, load_calls, end
):
    declaration[field] = name
    with pytest.raises(inputs.OperatorInputRefused, match=REFUSAL):
        inputs.prepare(_raw(declaration), str(app_path), startup_end=end)
    assert len(load_calls) == 1


def test_cutoff_observed_after_config_load_refuses_with_one_read(
    monkeypatch, declaration, app_path, load_calls, end
):
    monkeypatch.setattr(
        inputs, "time", SimpleNamespace(monotonic=lambda: end if load_calls else end - 1)
    )
    with pytest.raises(inputs.OperatorInputRefused, match=REFUSAL):
        inputs.prepare(_raw(declaration), str(app_path), startup_end=end)
    assert len(load_calls) == 1
    assert type(load_calls[0]["config"]) is cfg.RaggedizedConfig


def test_ordinary_load_fault_stays_private_and_interrupt_keeps_identity(
    monkeypatch, declaration, app_path, end
):
    calls = []
    raw = _raw(declaration)
    path = str(app_path)
    fault = OSError("fixture-only private load detail")
    interrupt = KeyboardInterrupt()
    failures = iter((fault, interrupt))

    def faulty_load(path):
        calls.append(path)
        raise next(failures)

    monkeypatch.setattr(cfg, "load_config", faulty_load)
    with pytest.raises(inputs.OperatorInputRefused, match=REFUSAL) as refusal:
        inputs.prepare(raw, path, startup_end=end)
    assert refusal.value.__context__ is None
    with pytest.raises(KeyboardInterrupt) as observed:
        inputs.prepare(raw, path, startup_end=end)
    assert observed.value is interrupt
    assert calls == [path, path]


def test_import_and_prepare_leave_launch_modules_unloaded(declaration, app_path):
    script = """
import sys
import time
from slaif_raggedized_helper import private_online_serving_operator_input as inputs

assert "slaif_raggedized_helper.private_policy_request" not in sys.modules
result = inputs.prepare(sys.stdin.buffer.read(), sys.argv[1], startup_end=time.monotonic() + 10)
assert type(result) is inputs.PreparedOperatorInput
for module in (
    "cli",
    "model_clients.gateway",
    "private_online_route_admission",
    "private_online_serving_entry",
    "private_online_serving_operator_resources",
    "private_online_serving_process",
    "private_online_serving_encoder",
    "private_online_serving_stores",
    "private_online_source_address",
    "private_policy_request",
    "raw_snapshot_selection",
):
    assert "slaif_raggedized_helper." + module not in sys.modules, module
"""
    completed = subprocess.run(
        [sys.executable, "-B", "-c", script, str(app_path)],
        input=_raw(declaration),
        capture_output=True,
        timeout=20,
    )
    assert completed.returncode == 0, completed.stderr.decode()


def test_operation_at_the_ceiling_admits_independent_larger_accept_wait(
    declaration, app_data, app_path, load_calls, end
):
    app_data["serving_process"] = {
        "operation_duration_seconds": 30.0,
        "accept_wait_seconds": 75.5,
    }
    app_path.write_text(json.dumps(app_data), encoding="utf-8")

    prepared = inputs.prepare(_raw(declaration), str(app_path), startup_end=end)

    assert len(load_calls) == 1
    assert prepared.process is load_calls[0]["config"].serving_process
    assert prepared.process.operation_duration_seconds == 30.0
    assert prepared.process.accept_wait_seconds == 75.5


@pytest.mark.parametrize(
    "duration", [math.nextafter(30.0, math.inf), 60], ids=["next-float", "60-seconds"]
)
def test_operation_above_the_ceiling_refuses_before_profile_selection(
    duration, monkeypatch, declaration, app_data, app_path, load_calls, end
):
    app_data["serving_process"] = {
        "operation_duration_seconds": duration,
        "accept_wait_seconds": 75.5,
    }
    app_path.write_text(json.dumps(app_data), encoding="utf-8")

    def unexpected_profile_selection(*_args):
        pytest.fail("profile selection reached for a duration above the ceiling")

    monkeypatch.setattr(inputs, "select_profiles", unexpected_profile_selection)

    with pytest.raises(inputs.OperatorInputRefused, match=REFUSAL) as refusal:
        inputs.prepare(_raw(declaration), str(app_path), startup_end=end)

    assert refusal.value.__context__ is None
    assert refusal.value.__cause__ is None
    assert len(load_calls) == 1
    assert load_calls[0]["path"] == str(app_path)
    config = load_calls[0]["config"]
    assert type(config) is cfg.RaggedizedConfig
    assert type(config.serving_process.operation_duration_seconds) is float
    assert config.serving_process.operation_duration_seconds == duration
    assert config.serving_process.accept_wait_seconds == 75.5


def test_operator_operation_ceiling_matches_the_route_deadline_cap():
    from slaif_raggedized_helper.private_online_route_admission import _MAX_DEADLINE_MS

    assert inputs._MAX_OPERATION_DURATION_SECONDS == _MAX_DEADLINE_MS / 1000.0
