"""Private offline selection over synthetic approved files and existing stores."""

from contextlib import closing
import fcntl
from hashlib import sha256
import json
import os
from threading import Thread
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_offline_selection as offline
from slaif_raggedized_helper import raw_snapshot_directory as directory
from slaif_raggedized_helper import raw_snapshot_selection as selector
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_policy_capture import _make_root
from test_private_selection_policy import _enriched, _wire

_CANDIDATE = "sha256:" + "a" * 64
_PREVIOUS = "sha256:" + "b" * 64
_POLICY = "synthetic annotation policy"


def _write(path, record):
    raw = json.dumps(record, sort_keys=True).encode()
    path.write_bytes(raw)
    path.chmod(0o600)
    return sha256(raw).hexdigest()


def _unexpected(*args, **kwargs):
    pytest.fail("the fixture reached an unavailable stage")


@pytest.fixture
def prepared(tmp_path, monkeypatch):
    end = monotonic() + 15.0
    original_root = tmp_path / "original"
    derived_root = tmp_path / "derived"
    derived_root.mkdir(mode=0o700)
    with closing(OriginalStore(original_root)), Store(derived_root):
        pass
    snapshot_root = tmp_path / "selection"
    snapshot_root.mkdir(mode=0o700)
    (snapshot_root / "snapshots").mkdir(mode=0o700)
    pointer = snapshot_root / "current.json"
    wire = _wire()
    policy_root = _make_root(tmp_path / "policy", 1, wire)
    plan_path = tmp_path / "plan.json"
    plan = {
        "schema": 1, "declaration_path": str(tmp_path / "decl.json"),
        "config_path": str(tmp_path / "unused-config"),
        "count": 2, "budget": 496, "output_reserve": 16, "deadline_ms": 1000,
    }
    for role in ("batch", "annotation", "rerank", "gateway_current", "rerank_current"):
        plan[role] = {"path": str(tmp_path / role), "sha256": "c" * 64}
    plan_pin = _write(plan_path, plan)
    approval_path = tmp_path / "approval.json"
    approval = dict(
        schema=1, action="activate", candidate_snapshot_id=_CANDIDATE,
        expected_generation=1, previous_snapshot_id=None,
        plan_path=str(plan_path), plan_sha256=plan_pin,
        snapshot_root=str(snapshot_root), policy_root=str(policy_root),
        policy_generation=1, policy_wire_sha256=sha256(wire).hexdigest(), exclusive_offline=True,
    )
    data = SimpleNamespace(
        end=end, approval=approval, approval_path=approval_path, plan_path=plan_path, plan=plan,
        policy_root=policy_root, pointer=pointer, original_root=original_root,
        derived_root=derived_root, annotation_checks=[], loads=[], prepared_calls=[],
        before=None, after=None, scoped=True, later_missing_rule=False, observed_approval=[],
    )
    wanted = dict(
        owners=(), grants=None, restrictions=None, template_id="synthetic template",
        policy=_POLICY, runtime=None,
    )

    def annotation():
        data.annotation_checks.append(pointer.exists())
        return _POLICY

    def approved():
        return data.scoped

    def with_candidate(
        path, pin, *, candidate_snapshot_id, expected_generation, pair, snapshot_root,
        policy_root, operation,
    ):
        data.prepared_calls.append(pair)
        assert path == str(plan_path) and pin == plan_pin
        assert candidate_snapshot_id == _CANDIDATE
        assert expected_generation == approval["expected_generation"]
        assert snapshot_root == approval["snapshot_root"] and policy_root == approval["policy_root"]
        assert pair.end is end
        pair.acquire(str(original_root), str(derived_root))
        try:
            if data.before is not None:
                data.before()
            result = operation(
                pair.original, pair.derived, snapshot_root,
                policy_observation=annotation, approved=approved, **wanted,
            )
        finally:
            pair.release()
        if data.after is not None:
            data.after()
        return result

    def synthetic_load(owner, originals, derived, root, snapshot_id, parse, validate):
        assert root == str(snapshot_root) and snapshot_id == _CANDIDATE
        assert originals is data.prepared_calls[-1].original
        assert derived is data.prepared_calls[-1].derived
        assert not originals._closed and not derived._closed and owner.end is end
        data.loads.append(pointer.read_bytes() if pointer.exists() else None)
        return SimpleNamespace(
            snapshot_id=snapshot_id, core_bytes=b"synthetic core",
            membership=_enriched(zero_row=data.later_missing_rule and len(data.loads) == 2),
        )

    real_select = offline.EnrichedTransition.select

    def watch_select(transition, originals, derived, root, **options):
        assert options["policy_observation"] is annotation
        assert options["policy"] == _POLICY
        assert options["expected_generation"] == approval["expected_generation"]
        data.observed_approval.append(options["approved"])
        return real_select(transition, originals, derived, root, **options)

    monkeypatch.setattr(offline.candidate, "_with_serving_candidate", with_candidate, raising=False)
    monkeypatch.setattr(offline.EnrichedTransition, "select", watch_select)
    monkeypatch.setattr(directory, "_load", synthetic_load)
    monkeypatch.setattr(selector, "_final_enriched_core", lambda raw: None)
    return data


def _apply(owner, prepared, *, action=None, target=_CANDIDATE, pin=None):
    actual_pin = _write(prepared.approval_path, prepared.approval)
    return owner.apply(
        prepared.approval["action"] if action is None else action, target,
        path=str(prepared.approval_path), expected_sha256=actual_pin if pin is None else pin,
    )


@pytest.mark.parametrize("action", ["activate", "rollback"])
def test_one_exact_transition_under_reader_policy(prepared, action):
    owner = offline.OfflineSelection(prepared.end)
    old = None
    if action == "rollback":
        prepared.approval.update(
            action="rollback", expected_generation=2, previous_snapshot_id=_PREVIOUS,
        )
        old = selector._encode_enriched(1, _PREVIOUS)
        prepared.pointer.write_bytes(old)
        prepared.pointer.chmod(0o400)

    def verify_lock():
        fd = os.open(prepared.policy_root, os.O_DIRECTORY | os.O_RDONLY)
        try:
            with pytest.raises(BlockingIOError):
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        finally:
            os.close(fd)

    prepared.before = verify_lock
    prepared.after = verify_lock
    assert _apply(owner, prepared) is True
    new = selector._encode_enriched(prepared.approval["expected_generation"], _CANDIDATE)
    assert prepared.loads == [old, new]
    assert prepared.pointer.read_bytes() == new
    assert len(prepared.prepared_calls) == len(prepared.observed_approval) == 1
    assert prepared.annotation_checks
    assert prepared.observed_approval[0]() is False
    assert owner.attempted and not owner.cleanup_pending
    assert _apply(owner, prepared) is False
    assert owner.retry_cleanup() is True
    assert prepared.pointer.read_bytes() == new


@pytest.mark.parametrize("case", ["action", "candidate", "approval-pin", "plan-pin", "policy-pin"])
def test_bad_entry_refuses_before_store_setup(prepared, case):
    owner = offline.OfflineSelection(prepared.end)
    options = {}
    if case == "action":
        options["action"] = "choose"
    elif case == "candidate":
        options["target"] = _PREVIOUS
    elif case == "approval-pin":
        options["pin"] = "d" * 64
    elif case == "plan-pin":
        prepared.approval["plan_sha256"] = "d" * 64
    else:
        prepared.approval["policy_wire_sha256"] = "d" * 64
    assert _apply(owner, prepared, **options) is False
    assert prepared.prepared_calls == prepared.loads == []
    assert not owner.attempted and not owner.cleanup_pending


@pytest.mark.parametrize("case", ["plan", "approval", "scope", "late-approval", "late-eligibility"])
def test_freshness_refusal_keeps_attempt_evidence(prepared, case):
    owner = offline.OfflineSelection(prepared.end)

    def drift():
        if case == "plan":
            _write(prepared.plan_path, prepared.plan | {"count": 3})
        elif case in {"approval", "late-approval"}:
            _write(prepared.approval_path, prepared.approval | {"policy_generation": 2})
        else:
            prepared.scoped = False

    if case == "late-approval":
        prepared.after = drift
    elif case == "late-eligibility":
        prepared.later_missing_rule = True
    else:
        prepared.before = drift
    assert _apply(owner, prepared) is False
    late = case.startswith("late-")
    assert owner.attempted is late
    assert prepared.pointer.exists() is late and not owner.cleanup_pending
    if late:
        assert prepared.pointer.read_bytes() == selector._encode_enriched(1, _CANDIDATE)
    assert _apply(owner, prepared) is False


@pytest.mark.parametrize("end", [1, True, float("inf"), float("nan"), 0.0])
def test_bad_end_and_nonconsumed_cleanup(prepared, end):
    owner = offline.OfflineSelection(end)
    assert owner.retry_cleanup() is False
    assert _apply(owner, prepared) is False
    assert not prepared.prepared_calls and not owner.attempted and not owner.cleanup_pending


def test_reentry_other_thread_and_wrong_process_do_not_disturb_apply(prepared, monkeypatch):
    owner = offline.OfflineSelection(prepared.end)
    pid = os.getpid()
    with monkeypatch.context() as patch:
        patch.setattr(offline.os, "getpid", lambda: pid + 1)
        assert owner.apply("activate", _CANDIDATE, path="foreign", expected_sha256="") is False
        assert owner.retry_cleanup() is False

    def reenter():
        def attempt():
            return owner.apply("activate", _CANDIDATE, path="busy", expected_sha256="")

        replies = []
        thread = Thread(target=lambda: replies.append((attempt(), owner.retry_cleanup())))
        thread.start()
        thread.join(timeout=2)
        assert not thread.is_alive() and replies == [(False, False)]
        assert attempt() is False and owner.retry_cleanup() is False

    prepared.before = reenter
    assert _apply(owner, prepared) is True


@pytest.mark.parametrize("interrupted", [False, True])
def test_partial_pair_acquisition_is_reachable_for_quiescent_cleanup(
    prepared, monkeypatch, interrupted,
):
    owner = offline.OfflineSelection(prepared.end)
    fault = KeyboardInterrupt("synthetic partial acquisition interruption")

    def partial(*args, pair, **kwargs):
        pair.acquire_original(str(prepared.original_root))
        prepared.prepared_calls.append(pair)
        if interrupted:
            raise fault
        raise OSError("synthetic partial acquisition refusal")

    monkeypatch.setattr(offline.candidate, "_with_serving_candidate", partial)
    if interrupted:
        with pytest.raises(KeyboardInterrupt) as caught:
            _apply(owner, prepared)
        assert caught.value is fault
    else:
        assert _apply(owner, prepared) is False
    pair, = prepared.prepared_calls
    assert owner.cleanup_pending and not owner.attempted
    assert pair.original is not None and not pair.original._closed
    assert owner.retry_cleanup() is True
    assert pair.original._closed and not owner.cleanup_pending
    assert not prepared.pointer.exists()


def test_attempted_interruption_and_unknown_pair_close_remain_distinct(prepared, monkeypatch):
    owner = offline.OfflineSelection(prepared.end)
    fault = KeyboardInterrupt("synthetic postwrite interruption")
    real_close = Store.close

    def fail_after():
        raise fault

    def close(store):
        real_close(store)
        if prepared.prepared_calls and store is prepared.prepared_calls[0].derived:
            store._pending = True

    prepared.after = fail_after
    monkeypatch.setattr(Store, "close", close)
    with pytest.raises(KeyboardInterrupt) as caught:
        _apply(owner, prepared)
    assert caught.value is fault
    assert owner.attempted and owner.cleanup_pending
    assert prepared.pointer.read_bytes() == selector._encode_enriched(1, _CANDIDATE)
    monkeypatch.setattr(offline.ExistingStorePair, "release", _unexpected)
    assert owner.retry_cleanup() is False
    assert owner.cleanup_pending


def test_missing_sibling_refuses_without_attempting(prepared, monkeypatch):
    monkeypatch.delattr(offline.candidate, "_with_serving_candidate")
    owner = offline.OfflineSelection(prepared.end)
    assert _apply(owner, prepared) is False
    assert not owner.attempted and not owner.cleanup_pending


def test_retry_releases_exact_retained_selector_without_replaying(prepared, monkeypatch):
    owner = offline.OfflineSelection(prepared.end)
    retained = []

    def interrupted_release(operation):
        retained.append(operation)
        selector._pending.append(operation)
        return OSError("synthetic selector cleanup not completed")

    with monkeypatch.context() as patch:
        patch.setattr(selector._Operation, "cleanup", interrupted_release)
        assert _apply(owner, prepared) is False
    operation, = retained
    assert owner.attempted and owner.cleanup_pending
    assert operation.owner.fds and operation.directory is None
    assert all(pair.original._closed and pair.derived._closed for pair in prepared.prepared_calls)
    pointer = prepared.pointer.read_bytes()
    assert pointer == selector._encode_enriched(1, _CANDIDATE)

    monkeypatch.setattr(offline.EnrichedTransition, "select", _unexpected)
    assert owner.retry_cleanup() is True
    assert operation not in selector._pending and not operation.owner.fds
    assert owner.attempted and not owner.cleanup_pending
    assert prepared.pointer.read_bytes() == pointer
