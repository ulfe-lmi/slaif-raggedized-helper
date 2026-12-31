"""Read exact pinned approvals without opening any referenced inputs."""

from dataclasses import FrozenInstanceError, asdict
from hashlib import sha256
import json
from time import monotonic

import pytest

from slaif_raggedized_helper import private_selection_approval as approval
from slaif_raggedized_helper.raw_snapshot_selection import parse_enriched_pointer

_CANDIDATE = "sha256:" + "a" * 64
_PREVIOUS = "sha256:" + "b" * 64


@pytest.fixture
def record(tmp_path):
    return {
        "schema": 1, "action": "activate", "candidate_snapshot_id": _CANDIDATE,
        "expected_generation": 1, "previous_snapshot_id": None,
        "plan_path": str(tmp_path / "absent-plan"), "plan_sha256": "c" * 64,
        "snapshot_root": str(tmp_path / "absent-snapshots"),
        "policy_root": str(tmp_path / "absent-policy"), "policy_generation": 2**63 - 1,
        "policy_wire_sha256": "d" * 64, "exclusive_offline": True,
    }


@pytest.fixture
def read(tmp_path):
    directory = tmp_path / "private"
    directory.mkdir(mode=0o700)

    def verify(data, *, mode=0o600, pin=None, end=None):
        raw = data if type(data) is bytes else json.dumps(data).encode()
        path = directory / "approval.json"
        path.write_bytes(raw)
        path.chmod(mode)
        return approval.read_selection_approval(
            str(path), sha256(raw).hexdigest() if pin is None else pin,
            monotonic() + 10.0 if end is None else end,
        )

    return verify


@pytest.mark.parametrize(("action", "generation", "previous"), [
    ("activate", 1, None),
    ("activate", 2, _PREVIOUS),
    ("rollback", 2**63 - 1, _PREVIOUS),
])
def test_exact_approval_and_previous_pointer(read, record, action, generation, previous):
    record.update(action=action, expected_generation=generation, previous_snapshot_id=previous)
    result = read(record)
    assert type(result) is approval.SelectionApproval and asdict(result) == record
    assert repr(result) == "SelectionApproval(<redacted>)" and not hasattr(result, "__dict__")
    with pytest.raises(FrozenInstanceError):
        result.action = "other"
    if previous is None:
        assert result.expected_pointer_bytes is None
    else:
        pointer = parse_enriched_pointer(result.expected_pointer_bytes)
        assert pointer.generation == generation - 1
        assert pointer.snapshot_id == previous and pointer.core_sha256 == previous[7:]


@pytest.mark.parametrize("changes", [
    {"schema": True}, {"schema": 2}, {"action": []}, {"action": "select"},
    {"exclusive_offline": 1}, {"exclusive_offline": False},
    {"expected_generation": True}, {"expected_generation": 2.0},
    {"expected_generation": 0}, {"expected_generation": 2**63},
    {"policy_generation": "1"}, {"policy_generation": -1},
    {"policy_generation": 2**63},
    {"candidate_snapshot_id": "sha256:" + "A" * 64},
    {"candidate_snapshot_id": "a" * 64}, {"plan_sha256": "c" * 63},
    {"policy_wire_sha256": "sha256:" + "d" * 64},
    {"previous_snapshot_id": _PREVIOUS}, {"action": "rollback"},
    {"expected_generation": 2}, {"expected_generation": 2, "previous_snapshot_id": _CANDIDATE},
    {"expected_generation": 2, "previous_snapshot_id": False},
    {"plan_path": "relative"}, {"snapshot_root": "/path/../snapshot"},
    {"policy_root": "/path//policy"}, {"plan_path": "/path/\x00"},
])
def test_field_validation(read, record, changes):
    assert read(record | changes) is None


def test_closed_shape_unique_keys_and_bounded_input(read, record):
    raw = json.dumps(record).encode()
    assert read(record | {"unexpected": None}) is None
    del record["policy_root"]
    assert read(record) is None
    for invalid in (
        br'{"sch\u0065ma":1,' + raw[1:], raw[:-1], b"\xff", b"[]",
        b'{"schema":' + b"9" * 1000 + b"}", b"[" * 2048 + b"]" * 2048,
        b'{"schema":NaN}',
    ):
        assert read(invalid) is None
    boundary = raw.ljust(64 * 1024)
    assert read(boundary) is not None
    assert read(boundary + b" ") is None


def test_paths_pins_and_file_permissions(read, record):
    for left, right in (
        ("plan_path", "snapshot_root"), ("plan_path", "policy_root"),
        ("policy_root", "snapshot_root"),
    ):
        assert read(record | {left: record[right]}) is None
    assert read(record, mode=0o644) is None
    assert read(record, pin="0" * 64) is None
    assert read(record, pin="A" * 64) is None


def test_fixed_end_including_final_validation(read, record, monkeypatch):
    end = monotonic() + 10.0
    assert read(record, end=monotonic() - 1) is None
    assert read(record, end=float("inf")) is None
    assert read(record, end=monotonic() + 31.0) is None
    real_read = approval.checked_file._read_checked

    def observe(path, supplied_end, cap, refusal):
        assert supplied_end is end and cap == 64 * 1024
        return real_read(path, supplied_end, cap, refusal)

    monkeypatch.setattr(approval.checked_file, "_read_checked", observe)
    monkeypatch.setattr(approval, "monotonic", lambda: end)
    assert read(record, end=end) is None


def test_interruption_preserves_identity(read, record, monkeypatch):
    interruption = KeyboardInterrupt()

    def interrupt(*args):
        raise interruption

    monkeypatch.setattr(approval, "_decode", interrupt)
    with pytest.raises(KeyboardInterrupt) as caught:
        read(record)
    assert caught.value is interruption
