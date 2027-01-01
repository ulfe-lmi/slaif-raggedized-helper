"""Public CLI epoch comparison over disposable, approved local inputs."""

import json
import socket
import subprocess
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from time import monotonic

import pytest

from slaif_raggedized_helper import cli
from slaif_raggedized_helper import private_evaluate_input_file as checked_file
from slaif_raggedized_helper import private_online_serve_cli as serve_cli
from slaif_raggedized_helper import private_policy_capture as policy

_MATCH = '{"schema":1,"status":"epochs_match","scope":"policy_epochs"}\n'
_FAILED = '{"schema":1,"status":"epochs_check_failed","scope":"policy_epochs"}\n'
_SHA = "1" * 64
_MARKER = "synthetic-non-authoritative-marker"


def _write(path, row):
    raw = json.dumps(row, sort_keys=True, separators=(",", ":")).encode("ascii")
    path.write_bytes(raw)
    path.chmod(0o600)
    return sha256(raw).hexdigest()


def _select(root, generation=2, digest=_SHA):
    staged = root / "next.json"
    _write(staged, {
        "schema": 1, "kind": "slaif-current-policy-selection-v1",
        "generation": generation, "wire_bytes": 100, "wire_sha256": digest,
    })
    staged.chmod(0o400)
    staged.replace(root / "current-policy.json")


@dataclass
class Inputs:
    root: Path
    policy_root: Path
    plan: dict
    gateway: dict
    rerank: dict

    def args(self):
        path = self.root / "plan.json"
        pin = _write(path, self.plan)
        return ["serve", "--plan-sha256", pin, "--check-epochs", "--plan", str(path)]


@pytest.fixture
def inputs(tmp_path):
    root = tmp_path / _MARKER
    root.mkdir(mode=0o700)
    policy_root = root / "policy"
    policy_root.mkdir(mode=0o700)
    _select(policy_root)
    declaration = {
        "version": 1, "expected_snapshot_id": "sha256:" + _SHA, "expected_generation": 1,
        "query_profile": "query", "rerank_profile": "rerank", "code_scope": "code",
        "model_scope": "model", "runtime_scope": "runtime", "policy_root": str(policy_root),
        "encoder_declaration": str(root / "absent-encoder"),
        "head_bound_bytes": 1024, "read_bound_bytes": 1024, "body_ceiling_bytes": 1024,
        "body_cap_bytes": 1024, "send_chunk_bytes": 1024, "byte_ceiling": 1024,
        "default_result_count": 1, "max_result_count": 1,
        "supported_retrieval_modes": ["contextual_hybrid_reranked"],
        "supported_response_languages": ["en"], "total_slots": 1, "per_principal_slots": 1,
        "address_capacity": 1, "aggregate_read_cap": 0,
    }
    declaration_path = root / "declaration.json"
    _write(declaration_path, declaration)
    plan = {
        "schema": 1, "declaration_path": str(declaration_path),
        "config_path": str(root / "absent-config"), "count": 1, "budget": 100,
        "output_reserve": 20, "deadline_ms": 1,
    } | {
        name: {"path": str(root / name), "sha256": _SHA}
        for name in ("batch", "annotation", "rerank", "gateway_current", "rerank_current")
    }
    gateway = {
        "schema": 1, "route_identity": "sha256:" + _SHA, "api": "v1-responses",
        "policy_epoch": 2, "runtime_scope": "runtime", "ready": False, "qualification": None,
    }
    rerank = {
        "schema": 1, "gate_evidence": {}, "worker": {
            "profile": "rerank", "model_revision": "model", "model_artifact_sha256": None,
            "tokenizer_revision": None, "observed_tokenizer_definition_fingerprint": None,
            "epoch": 2, "running": False, "warmed": False,
        },
    }
    result = Inputs(root, policy_root, plan, gateway, rerank)
    for role, row in (("gateway_current", gateway), ("rerank_current", rerank)):
        plan[role]["sha256"] = _write(root / role, row)
    return result


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded epoch check reached an unrelated operation")


def test_matching_unavailable_observations_only_read_approved_files(inputs, monkeypatch, capsys):
    argv = inputs.args()
    checked = checked_file._read_checked
    read_selection = policy.PolicyCaptureReader.read_selection
    reads = []
    ends = []

    def observe_file(path, end, *args):
        reads.append(Path(path).name)
        ends.append(end)
        assert Path(path).parent == inputs.root
        return checked(path, end, *args)

    def observe_selection(reader, *, deadline_ms):
        reads.append("selection")
        assert 1 <= deadline_ms <= 5000
        return read_selection(reader, deadline_ms=deadline_ms)

    monkeypatch.setattr(checked_file, "_read_checked", observe_file)
    monkeypatch.setattr(policy.PolicyCaptureReader, "read_selection", observe_selection)
    monkeypatch.setattr(policy.PolicyCaptureReader, "capture", _unexpected)
    monkeypatch.setattr(cli, "load_config", _unexpected)
    monkeypatch.setattr(socket, "socket", _unexpected)
    monkeypatch.setattr(subprocess, "Popen", _unexpected)

    before = monotonic()
    assert cli.main(argv) == 0
    assert capsys.readouterr() == (_MATCH, "")
    assert reads == [
        "plan.json", "declaration.json", "selection", "gateway_current", "rerank_current",
        "selection",
    ]
    assert len(set(ends)) == 1
    assert before + 5.0 <= ends[0] <= monotonic() + 5.0
    assert [item.name for item in inputs.policy_root.iterdir()] == ["current-policy.json"]


@pytest.mark.parametrize("role", ["gateway_current", "rerank_current", "absent_worker"])
def test_stale_epoch_or_absent_worker_is_refused(inputs, capsys, role):
    if role == "gateway_current":
        inputs.gateway["policy_epoch"] = 1
    elif role == "rerank_current":
        inputs.rerank["worker"]["epoch"] = 1
    else:
        inputs.rerank["worker"] = None
    observation = "gateway_current" if role == "gateway_current" else "rerank_current"
    row = inputs.gateway if observation == "gateway_current" else inputs.rerank
    inputs.plan[observation]["sha256"] = _write(inputs.root / observation, row)
    assert cli.main(inputs.args()) == 2
    assert capsys.readouterr() == (_FAILED, "")


@pytest.mark.parametrize("generation", [2, 3])
def test_release_rechecks_exact_selection_bytes(inputs, monkeypatch, capsys, generation):
    original = policy.PolicyCaptureReader.read_selection
    observations = []

    def change_after_first_read(reader, *, deadline_ms):
        selection = original(reader, deadline_ms=deadline_ms)
        observations.append(selection.generation)
        if len(observations) == 1:
            _select(inputs.policy_root, generation=generation, digest="2" * 64)
        return selection

    monkeypatch.setattr(policy.PolicyCaptureReader, "read_selection", change_after_first_read)
    assert cli.main(inputs.args()) == 2
    assert observations == [2, generation]
    assert capsys.readouterr() == (_FAILED, "")


@pytest.mark.parametrize("role", ["plan.json", "gateway_current", "rerank_current"])
def test_pin_mismatch_is_refused(inputs, capsys, role):
    argv = inputs.args()
    (inputs.root / role).write_bytes((inputs.root / role).read_bytes() + b" ")
    assert cli.main(argv) == 2
    assert capsys.readouterr() == (_FAILED, "")


@pytest.mark.parametrize("role", [
    "plan.json", "declaration.json", "policy/current-policy.json",
    "gateway_current", "rerank_current",
])
def test_missing_or_unapproved_mode_is_refused(inputs, capsys, role):
    argv = inputs.args()
    path = inputs.root / role
    if role == "policy/current-policy.json":
        path.unlink()
    else:
        path.chmod(0o644)
    assert cli.main(argv) == 2
    assert capsys.readouterr() == (_FAILED, "")


@pytest.mark.parametrize("tail", [
    [], ["--plan", "/" + _MARKER], ["--plan=/" + _MARKER, "--plan-sha256", _SHA],
    ["--plan", "/" + _MARKER, "--plan", _SHA],
    ["--plan", "/" + _MARKER, "--plan-sha256", _SHA, "--help"],
])
def test_malformed_epoch_args_stop_before_file_work(monkeypatch, capsys, tail):
    monkeypatch.setattr(checked_file, "_read_checked", _unexpected)
    assert cli.main(["serve", "--check-epochs", *tail]) == 2
    assert capsys.readouterr() == (_FAILED, "")


@pytest.mark.parametrize(("mixed", "output"), [
    ("--run-plan", '{"schema":1,"status":"refused","scope":"plan_run"}\n'),
    ("--check-plan", '{"schema":1,"status":"plan_check_failed","scope":"plan_only"}\n'),
])
def test_mixture_keeps_existing_refusal(inputs, monkeypatch, capsys, mixed, output):
    monkeypatch.setattr(checked_file, "_read_checked", _unexpected)
    assert cli.main([*inputs.args(), mixed]) == 2
    assert capsys.readouterr() == (output, "")


@pytest.mark.parametrize("crossing", ["setup", "plan", "selection", "gateway", "release"])
def test_original_deadline_withholds_success(inputs, monkeypatch, capsys, crossing):
    real_file = checked_file._read_checked
    real_selection = policy.PolicyCaptureReader.read_selection
    checks = 0
    selection_reads = 0
    expired = False

    def clock():
        nonlocal checks
        checks += 1
        return monotonic() + (6.0 if expired or (crossing == "setup" and checks > 1) else 0)

    def observe_file(path, end, *args):
        nonlocal expired
        raw = real_file(path, end, *args)
        if (crossing, Path(path).name) in (("plan", "plan.json"), ("gateway", "gateway_current")):
            expired = True
        return raw

    def observe_selection(reader, *, deadline_ms):
        nonlocal expired, selection_reads
        selection = real_selection(reader, deadline_ms=deadline_ms)
        selection_reads += 1
        if (crossing, selection_reads) in (("selection", 1), ("release", 2)):
            expired = True
        return selection

    monkeypatch.setattr(serve_cli, "monotonic", clock)
    monkeypatch.setattr(checked_file, "_read_checked", observe_file)
    monkeypatch.setattr(policy.PolicyCaptureReader, "read_selection", observe_selection)
    assert cli.main(inputs.args()) == 2
    assert capsys.readouterr() == (_FAILED, "")


@pytest.mark.parametrize("fault_type", [OSError, KeyboardInterrupt])
def test_clock_fault_has_fixed_output_or_preserves_interruption(
    inputs, monkeypatch, capsys, fault_type,
):
    fault = fault_type(_MARKER)

    def fail_clock():
        raise fault

    monkeypatch.setattr(serve_cli, "monotonic", fail_clock)
    monkeypatch.setattr(checked_file, "_read_checked", _unexpected)
    if fault_type is KeyboardInterrupt:
        with pytest.raises(KeyboardInterrupt) as caught:
            cli.main(inputs.args())
        assert caught.value is fault
        assert capsys.readouterr() == ("", "")
    else:
        assert cli.main(inputs.args()) == 2
        assert capsys.readouterr() == (_FAILED, "")


def test_help_describes_offline_comparison(capsys):
    assert cli.main(["serve", "--help"]) == 0
    out, err = capsys.readouterr()
    assert "raggedized serve --check-epochs --plan PATH --plan-sha256 HEX" in out
    assert "Epoch agreement does not establish readiness or grant permission." in out
    assert err == ""
