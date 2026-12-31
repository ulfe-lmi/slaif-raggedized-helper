"""Owned synthetic current-file evidence and existing rerank readiness."""

from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import time

import pytest

from slaif_raggedized_helper import private_evaluate_input_file as checked_file
from slaif_raggedized_helper import private_online_serving_rerank_attachment as attachment
from slaif_raggedized_helper import private_online_serving_rerank_current_file as current
from slaif_raggedized_helper import rerank_local_transport as transport
from slaif_raggedized_helper import rerank_profile_readiness as readiness
from slaif_raggedized_helper.schema import QualificationRecord

from test_private_evaluate_input_file import _assert_serving_release, _observe_serving_read
from test_private_online_serving_rerank_attachment import approved_attachment  # noqa: F401
import test_rerank_profile_readiness as fixtures


_GATE = "RERANK-01"
_OTHER_GATE = "V100-MEM-01"
_CAP = 32 * 1024


def _wire(worker, gates):
    return {
        "schema": 1,
        "worker": asdict(worker) if worker is not None else None,
        "gate_evidence": {key: record.model_dump(mode="json") for key, record in gates.items()},
    }


def _bytes(row):
    return json.dumps(row, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def _write(path, raw, mode=0o600):
    path.write_bytes(raw)
    path.chmod(mode)
    return sha256(raw).hexdigest()


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded fixture reached a later owner")


@pytest.fixture
def approved_path(tmp_path):
    parent = tmp_path / "approved-rerank-current"
    parent.mkdir(mode=0o700)
    return parent / "current.json"


@pytest.fixture
def row():
    return _wire(fixtures.worker(), fixtures.gate_facts())


@pytest.mark.parametrize("size", ["ordinary", "exact-cap"])
def test_approved_bytes_preserve_identity_and_feed_readiness(approved_path, monkeypatch, size):
    worker = fixtures.worker()
    recorded_at = datetime(2026, 12, 22, 12, 9, tzinfo=timezone(timedelta(hours=3, minutes=30)))
    gates = fixtures.gate_facts(**{
        _GATE: {"recorded_at": recorded_at, "metrics": {"synthetic-meritev-β": 7.25}},
    })
    raw = _bytes(_wire(worker, gates))
    if size == "exact-cap":
        raw = raw.ljust(_CAP, b" ")
    digest = _write(approved_path, raw, mode=0o400 if size == "exact-cap" else 0o600)
    end = time.monotonic() + 10.0
    with monkeypatch.context() as track:
        observed = _observe_serving_read(track)
        result = current.read_approved_serving_rerank_current(str(approved_path), digest, end)

    _assert_serving_release(observed, end, leaf_opens=1)
    assert observed.reads == [(len(raw), len(raw)), (1, 0)]
    assert type(result) is current.ServingRerankCurrentEvidence
    assert type(result.worker) is readiness.WorkerObservation
    assert all(type(gate) is QualificationRecord for gate in result.gate_evidence.values())
    assert result.worker == worker and result.gate_evidence == gates
    assert result.gate_evidence[_GATE].recorded_at.utcoffset() == recorded_at.utcoffset()
    assert _wire(result.worker, result.gate_evidence) == _wire(worker, gates)
    assert repr(result) == "ServingRerankCurrentEvidence()"

    scope = fixtures.serving_scope()
    assessment = readiness.assess_readiness(
        fixtures.qualified_manifest(), result.worker, scope.profile, fixtures.WORKER_EPOCH,
        result.gate_evidence, scope,
    )
    assert assessment.status == readiness.READINESS_READY and assessment.reasons == ()


def test_file_facts_transfer_to_the_private_attachment(
    approved_path, approved_attachment, monkeypatch,  # noqa: F811
):
    inputs = approved_attachment
    digest = _write(approved_path, _bytes(_wire(inputs["worker"], inputs["gate_evidence"])))
    monkeypatch.setattr(transport.RerankLocalClient, "_socket_exchange", _unexpected)
    result = current.read_approved_serving_rerank_current(
        str(approved_path), digest, inputs["end"],
    )
    assert result is not None
    prepared = attachment.prepare_serving_rerank_attachment(
        **(inputs | {"worker": result.worker, "gate_evidence": result.gate_evidence}),
    )
    assert prepared.worker is result.worker and prepared.gate_evidence is result.gate_evidence
    for key in ("manifest", "serving_scope", "definition", "runtime"):
        assert getattr(prepared, key) is inputs[key]


@pytest.mark.parametrize(("changes", "reasons"), [
    ({"worker": None}, ("worker not observed",)),
    ({"no_gates": True}, ("RERANK-01 gate evidence missing", "V100-MEM-01 gate evidence missing")),
    ({"missing_gate": True}, ("V100-MEM-01 gate evidence missing",)),
    ({"worker.running": False, "worker.warmed": False},
     ("worker not running", "worker not warmed")),
    ({"worker.epoch": 5}, ("observation epoch mismatch",)),
    ({"worker.model_artifact_sha256": None}, ("artifact identity mismatch",)),
    ({"worker.tokenizer_revision": None}, ("tokenizer identity mismatch",)),
    ({"worker.observed_tokenizer_definition_fingerprint": None},
     ("tokenizer definition mismatch",)),
    ({"worker.observed_tokenizer_definition_fingerprint": "sha256:" + "d" * 64},
     ("tokenizer definition mismatch",)),
    ({"gate.mode": "mock"}, ("RERANK-01 gate evidence mock",)),
    ({"gate.status": "fail"}, ("RERANK-01 gate evidence failed",)),
    ({"gate.status": "not_run"}, ("RERANK-01 gate evidence failed",)),
    ({"gate.status": "blocked"}, ("RERANK-01 gate evidence failed",)),
    ({"gate.runtime_scope": "synthetic-other-scope"}, ("serving scope identity mismatch",)),
], ids=[
    "missing-worker", "empty-gates", "partial-gates", "unavailable-worker", "stale-worker",
    "unknown-artifact", "unknown-tokenizer", "unknown-definition", "other-definition", "mock",
    "failed", "not-run", "blocked", "other-scope",
])
def test_missing_and_inapplicable_facts_stay_unready(approved_path, row, changes, reasons):
    if changes.get("no_gates"):
        row["gate_evidence"].clear()
    if changes.get("missing_gate"):
        del row["gate_evidence"][_OTHER_GATE]
    for field, value in changes.items():
        section, _, key = field.partition(".")
        if field == "worker":
            row["worker"] = value
        elif section == "worker":
            row["worker"][key] = value
        elif section == "gate":
            row["gate_evidence"][_GATE][key] = value
    digest = _write(approved_path, _bytes(row))
    result = current.read_approved_serving_rerank_current(
        str(approved_path), digest, time.monotonic() + 10.0,
    )
    assert type(result) is current.ServingRerankCurrentEvidence
    assert _wire(result.worker, result.gate_evidence) == row
    scope = fixtures.serving_scope()
    assessment = readiness.assess_readiness(
        fixtures.qualified_manifest(), result.worker, scope.profile, fixtures.WORKER_EPOCH,
        result.gate_evidence, scope,
    )
    assert assessment.status == readiness.READINESS_UNREADY
    assert assessment.reasons == reasons
    if row["worker"] is None:
        assert result.worker is None
        assert assessment.running is assessment.warmed is None


@pytest.mark.parametrize(("member_path", "value"), [
    (("schema",), True),
    (("schema",), 1.0),
    (("schema",), 2),
    (("serving_scope",), {}),
    (("worker",), []),
    (("worker", "unknown"), None),
    (("worker", "epoch"), True),
    (("worker", "epoch"), 7.0),
    (("worker", "epoch"), -1),
    (("worker", "running"), 1),
    (("worker", "warmed"), "true"),
    (("worker", "profile"), "\ud800"),
    (("worker", "tokenizer_revision"), 123),
    (("gate_evidence",), None),
    (("gate_evidence", "extra-gate"), {}),
    (("gate_evidence", _GATE), None),
    (("gate_evidence", _GATE, "extra"), "synthetic-extra"),
    (("gate_evidence", _GATE, "test_name"), _OTHER_GATE),
    (("gate_evidence", _GATE, "schema_version"), True),
    (("gate_evidence", _GATE, "schema_version"), 1.0),
    (("gate_evidence", _GATE, "recorded_at"), 1_800_000_000),
    (("gate_evidence", _GATE, "recorded_at"), "2026-12-22T12:09:00"),
    (("gate_evidence", _GATE, "mode"), "synthetic-mode"),
    (("gate_evidence", _GATE, "status"), True),
    (("gate_evidence", _GATE, "metrics"), {"synthetic-value": True}),
    (("gate_evidence", _GATE, "metrics"), {"synthetic-value": "7.25"}),
    (("gate_evidence", _GATE, "metrics"), {"synthetic-value": float("inf")}),
    (("gate_evidence", _GATE, "metrics"), {"synthetic-bad-\udfff": 1.0}),
    (("gate_evidence", _GATE, "code_scope"), "synthetic-bad-\udfff"),
], ids=[
    "boolean-schema", "fractional-schema-type", "other-schema", "extra-top-member",
    "worker-array", "extra-worker-member", "boolean-epoch", "fractional-epoch-type",
    "negative-epoch", "numeric-running", "string-warmed", "worker-surrogate",
    "numeric-tokenizer", "null-gates", "extra-gate", "null-record", "extra-record-member",
    "inconsistent-gate-name", "boolean-gate-schema", "fractional-gate-schema-type",
    "numeric-timestamp", "naive-timestamp", "invalid-mode", "boolean-status", "boolean-metric",
    "string-metric", "nonstandard-infinity", "metric-key-surrogate", "gate-scope-surrogate",
])
def test_malformed_members_return_fixed_absence(approved_path, row, member_path, value):
    parent = row
    for key in member_path[:-1]:
        parent = parent[key]
    parent[member_path[-1]] = value
    digest = _write(approved_path, _bytes(row))
    assert current.read_approved_serving_rerank_current(
        str(approved_path), digest, time.monotonic() + 10.0,
    ) is None


@pytest.mark.parametrize(("original", "replacement"), [
    (b'"schema":1', b'"schema":1,"schema":1'),
    (b'"epoch":7', b'"epoch":7,"\\u0065poch":7'),
    (b'"gate_evidence":{', b'"gate_evidence":{"RERANK-01":{},'),
    (b'"test_name":"RERANK-01"', b'"test_name":"RERANK-01","test_name":"RERANK-01"'),
    (b'"metrics":null', b'"metrics":{"synthetic":1,"synthetic":1}'),
    (b',"warmed":true', b''),
    (b'"schema":1,', b''),
    (b'"metrics":null', b'"metrics":{"synthetic":1e999}'),
    (b'"metrics":null', b'"metrics":{"synthetic":[[]]}'),
    (b'synthetic-revision-1', b'synthetic-\xff'),
], ids=[
    "duplicate-top", "duplicate-escaped-worker", "duplicate-gate", "duplicate-record",
    "duplicate-metric", "missing-worker-member", "missing-top-member", "overflowed-metric",
    "excessive-depth", "invalid-utf8",
])
def test_malformed_wire_returns_fixed_absence(approved_path, row, original, replacement):
    raw = _bytes(row)
    assert original in raw
    digest = _write(approved_path, raw.replace(original, replacement, 1))
    assert current.read_approved_serving_rerank_current(
        str(approved_path), digest, time.monotonic() + 10.0,
    ) is None


@pytest.mark.parametrize("case", [
    "missing", "empty", "oversize", "wrong-mode", "directory", "symlink",
])
def test_unusable_checked_leaf_refuses_before_decoding(approved_path, monkeypatch, case):
    raw = _bytes(_wire(None, {}))
    if case == "directory":
        approved_path.mkdir(mode=0o700)
    elif case == "symlink":
        target = approved_path.with_name("target.json")
        _write(target, raw)
        approved_path.symlink_to(target)
    elif case != "missing":
        if case == "empty":
            raw = b""
        elif case == "oversize":
            raw = raw.ljust(_CAP + 1, b" ")
        _write(approved_path, raw, mode=0o644 if case == "wrong-mode" else 0o600)
    monkeypatch.setattr(current, "_decode", _unexpected)
    end = time.monotonic() + 10.0
    with monkeypatch.context() as track:
        observed = _observe_serving_read(track)
        result = current.read_approved_serving_rerank_current(
            str(approved_path), sha256(raw).hexdigest(), end,
        )
    assert result is None
    _assert_serving_release(observed, end, leaf_opens=0)


@pytest.mark.parametrize("case", ["unchecked-bytes", "upper", "prefix", "missing", "other-type"])
def test_only_exact_independently_approved_bytes_are_decoded(approved_path, monkeypatch, row, case):
    raw = _bytes(row)
    approved = sha256(raw).hexdigest()
    if case == "unchecked-bytes":
        _write(approved_path, raw + b"\n")
    else:
        _write(approved_path, raw)
    digest = {
        "unchecked-bytes": approved, "upper": approved.upper(), "prefix": f"sha256:{approved}",
        "missing": None, "other-type": approved.encode("ascii"),
    }[case]
    monkeypatch.setattr(current, "_decode", _unexpected)
    assert current.read_approved_serving_rerank_current(
        str(approved_path), digest, time.monotonic() + 10.0,
    ) is None


@pytest.mark.parametrize("offset", [-1.0, 60.0, float("inf"), float("nan")])
def test_unusable_startup_end_refuses_before_any_file_open(approved_path, monkeypatch, offset):
    digest = _write(approved_path, _bytes(_wire(None, {})))
    monkeypatch.setattr(checked_file, "_read", _unexpected)
    assert current.read_approved_serving_rerank_current(
        str(approved_path), digest, time.monotonic() + offset,
    ) is None


def test_end_elapsed_at_release_withholds_decoded_result(approved_path, monkeypatch):
    digest = _write(approved_path, _bytes(_wire(None, {})))
    end = time.monotonic() + 10.0
    decoded = []
    decode = current._decode

    def decode_at_cut(raw):
        decoded.append(decode(raw))
        return decoded[-1]

    monkeypatch.setattr(current, "_decode", decode_at_cut)
    monkeypatch.setattr(current, "monotonic", lambda: end)
    assert current.read_approved_serving_rerank_current(str(approved_path), digest, end) is None
    assert decoded == [current.ServingRerankCurrentEvidence(None, {})]


def test_checked_reader_preserves_interruption_identity(approved_path, monkeypatch):
    digest = _write(approved_path, _bytes(_wire(None, {})))
    end = time.monotonic() + 10.0
    interruption = KeyboardInterrupt()

    def interrupted_read(owner, path, cap, read_end):
        assert read_end is end
        raise interruption

    monkeypatch.setattr(checked_file, "_read", interrupted_read)
    with pytest.raises(KeyboardInterrupt) as caught:
        current.read_approved_serving_rerank_current(str(approved_path), digest, end)
    assert caught.value is interruption
