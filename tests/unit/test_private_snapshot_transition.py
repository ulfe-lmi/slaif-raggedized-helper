"""Synthetic selection I/O and bounded cleanup faults."""

import gc
import os
import threading
import time
import weakref
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_snapshot_transition as transition
from slaif_raggedized_helper import raw_snapshot_directory as directory
from slaif_raggedized_helper import raw_snapshot_membership as membership
from slaif_raggedized_helper import raw_snapshot_selection as selection

_SNAPSHOT = "sha256:" + "a" * 64
_OLD = "sha256:" + "b" * 64


@pytest.fixture
def case(tmp_path, monkeypatch):
    (tmp_path / "snapshots").mkdir(mode=0o700)
    calls = []
    memberships = []
    validated = []
    empty_entry = membership.Entry(
        "revision", "extraction", "bundle", "metadata", "chunk-policy",
        "scope", "partition", b"synthetic scope", (),
    )

    def synthetic_load(owner, originals, derived, root, snapshot_id, parse, validate):
        calls.append(owner)
        record = membership.EnrichedMembership(
            b"synthetic membership", "membership", "row-map", 0, (empty_entry,), (), (),
        )
        memberships.append(record)
        return SimpleNamespace(snapshot_id=snapshot_id, core_bytes=b"synthetic", membership=record)

    monkeypatch.setattr(directory, "_load", synthetic_load)
    monkeypatch.setattr(selection, "_final_enriched_core", validated.append)
    args = dict(
        candidate_snapshot_id=_SNAPSHOT,
        expected_generation=1,
        expected_pointer_bytes=None,
        owners=(),
        grants=None,
        restrictions=None,
        template_id="template",
        policy="approved",
        runtime=None,
        policy_observation=lambda: "approved",
        approved=lambda: True,
    )
    return SimpleNamespace(
        root=tmp_path, pointer=tmp_path / "current.json", args=args, calls=calls,
        memberships=memberships, validated=validated,
        run=lambda item, **updates: item.select(
            object(), object(), str(tmp_path), **(args | updates)
        ),
    )


def fresh():
    return transition.EnrichedTransition(time.monotonic() + 10.0)


@pytest.mark.parametrize("updates", [
    {"expected_generation": True},
    {"expected_generation": 2},
    {"expected_pointer_bytes": b"{}"},
    {"expected_pointer_bytes": bytearray()},
    {"expected_pointer_bytes": selection._encode_enriched(1, _OLD)},
    {"candidate_snapshot_id": b"invalid"},
    {"approved": True},
    {"policy_observation": None},
    {"policy": 1},
])
def test_bad_transition_inputs_refuse_before_reader(case, updates):
    item = fresh()
    assert case.run(item, **updates) is False
    assert case.run(item) is False
    assert item.attempted is False and item.cleanup_pending is False
    assert not case.pointer.exists() and not case.calls


@pytest.mark.parametrize("end", [1, True, float("inf"), float("nan"), -1.0])
def test_invalid_or_elapsed_end_refuses_without_admission(case, end):
    item = transition.EnrichedTransition(end)
    assert case.run(item, approved=lambda: pytest.fail("unexpected admission")) is False
    assert not case.pointer.exists()


def test_selection_checks_all_gates_and_uses_same_end(case):
    end = time.monotonic() + 10.0
    item = transition.EnrichedTransition(end)
    states = []

    def approved():
        states.append((len(case.calls), case.pointer.exists()))
        return True

    assert case.run(item, approved=approved) is True
    assert states == [(0, False), (1, False), (2, True)]
    assert case.calls[0] is not case.calls[1]
    assert all(owner.end is end for owner in case.calls)
    assert item._operation.end is end
    assert case.pointer.read_bytes() == selection._encode_enriched(1, _SNAPSHOT)
    assert item.attempted and not item.cleanup_pending
    assert item.retry_cleanup() is True
    assert case.run(item) is False


def test_replacement_checks_exact_previous_bytes(case):
    old = selection._encode_enriched(7, _OLD)
    case.pointer.write_bytes(old)
    case.pointer.chmod(0o400)
    assert case.run(
        fresh(), expected_generation=8,
        expected_pointer_bytes=selection._encode_enriched(7, _SNAPSHOT),
    ) is False
    assert case.pointer.read_bytes() == old
    assert not case.calls
    assert case.run(fresh(), expected_generation=8, expected_pointer_bytes=old) is True
    assert case.pointer.read_bytes() == selection._encode_enriched(8, _SNAPSHOT)


@pytest.mark.parametrize("gate", ["approval", "policy", "expiry"])
def test_staged_refusal_preserves_absence(case, monkeypatch, gate):
    end = time.monotonic() + 10.0
    item = transition.EnrichedTransition(end)
    clock = time.monotonic

    def approved():
        if case.calls:
            assert list(case.root.glob(".selection-*"))
            if gate == "expiry":
                monkeypatch.setattr(time, "monotonic", lambda: max(clock(), end))
        return 1 if gate == "approval" and case.calls else True

    assert case.run(
        item, approved=approved,
        policy_observation=lambda: "changed" if gate == "policy" and case.calls else "approved",
    ) is False
    assert not case.pointer.exists() and not list(case.root.glob(".selection-*"))
    assert not item.attempted and not item.cleanup_pending


def test_staged_identity_is_rechecked_after_callback(case):
    item = fresh()

    def approved():
        if case.calls:
            (stage,) = case.root.glob(".selection-*")
            stage.chmod(0o600)
        return True

    assert case.run(item, approved=approved) is False
    assert not item.attempted and not case.pointer.exists()
    assert not item.cleanup_pending


def test_reentry_and_concurrent_call_cannot_change_custody(case):
    item = fresh()
    admitted = threading.Event()
    release = threading.Event()
    outcomes = []

    def approved():
        if not case.calls:
            assert case.run(item) is False
            assert item.retry_cleanup() is False
            admitted.set()
            assert release.wait(5)
        return True

    worker = threading.Thread(target=lambda: outcomes.append(case.run(item, approved=approved)))
    worker.start()
    try:
        assert admitted.wait(5)
        assert case.run(item) is False
        assert item.retry_cleanup() is False
    finally:
        release.set()
        worker.join(timeout=5)
    assert outcomes == [True]


@pytest.mark.parametrize("after_replace", [False, True])
def test_callback_interruption_keeps_identity_and_write_state(case, after_replace):
    item = fresh()
    interrupt = KeyboardInterrupt()

    def approved():
        if len(case.calls) == (2 if after_replace else 1):
            raise interrupt
        return True

    with pytest.raises(KeyboardInterrupt) as caught:
        case.run(item, approved=approved)
    assert caught.value is interrupt
    assert item.attempted is after_replace
    assert case.pointer.exists() is after_replace
    assert not item.cleanup_pending


def test_replace_fault_after_effect_reports_attempted(case, monkeypatch):
    item = fresh()
    replace = os.replace

    def acts_then_fails(*args, **kwargs):
        replace(*args, **kwargs)
        raise OSError("synthetic post-replace fault")

    monkeypatch.setattr(selection.os, "replace", acts_then_fails)
    assert case.run(item) is False
    assert item.attempted and not item.cleanup_pending
    assert case.pointer.read_bytes() == selection._encode_enriched(1, _SNAPSHOT)


def test_quiescent_cleanup_retries_own_stage_once(case, monkeypatch):
    item = fresh()
    unlink = os.unlink
    attempted = []

    def stage_unlink(name, *, dir_fd=None):
        attempted.append(name)
        if len(attempted) == 1:
            raise OSError("synthetic stage unlink fault")
        return unlink(name, dir_fd=dir_fd)

    with monkeypatch.context() as patch:
        patch.setattr(selection.os, "unlink", stage_unlink)
        assert case.run(item, approved=lambda: not case.calls) is False
        assert not item.attempted and item.cleanup_pending
        assert item._operation.directory is None
        assert not case.pointer.exists()
        assert item.retry_cleanup() is True
        assert item.retry_cleanup() is True
    assert len(attempted) == 2 and attempted[0] == attempted[1]
    assert not list(case.root.glob(".selection-*"))
    assert not item.cleanup_pending and not case.pointer.exists()


def test_nested_post_replace_unknown_close_stays_unresolved(case, monkeypatch):
    item = fresh()
    load = directory._load
    failed = []
    calls = []
    close = os.close

    def close_with_fault(fd):
        calls.append(fd)
        close(fd)
        if failed and fd == failed[-1]:
            raise OSError("synthetic ambiguous directory close")

    def load_with_fd(owner, *args):
        data = load(owner, *args)
        if len(case.calls) == 2:
            failed.append(owner.open(str(case.root), directory._DIR))
        return data

    with monkeypatch.context() as patch:
        patch.setattr(directory, "_load", load_with_fd)
        patch.setattr(directory.os, "close", close_with_fault)
        assert case.run(item) is False
        assert item.attempted and item.cleanup_pending
        assert not case.calls[0].unknown
        assert case.calls[1].unknown == set(failed)
        assert case.calls[1] in directory._pending
        calls_before_retry = list(calls)
        assert item.retry_cleanup() is False
        assert calls == calls_before_retry
    directory._pending.remove(case.calls[1])
    assert case.pointer.read_bytes() == selection._encode_enriched(1, _SNAPSHOT)


def test_final_policy_drift_withholds_confirmation(case):
    item = fresh()
    assert case.run(
        item, policy_observation=lambda: "changed" if case.pointer.exists() else "approved",
    ) is False
    assert item.attempted and not item.cleanup_pending
    assert case.pointer.read_bytes() == selection._encode_enriched(1, _SNAPSHOT)


@pytest.mark.parametrize("when, attempted", [(0, False), (1, False), (2, True)])
@pytest.mark.parametrize("witness", ["approval", "policy"])
def test_witness_end_drift_refuses_at_each_gate(case, when, attempted, witness):
    end = time.monotonic() + 10.0
    item = transition.EnrichedTransition(end)

    def observe():
        if len(case.calls) == when:
            item._end = end + 100.0
        return True if witness == "approval" else "approved"

    updates = {"approved" if witness == "approval" else "policy_observation": observe}
    assert case.run(item, **updates) is False
    assert item.attempted is attempted
    assert case.pointer.exists() is attempted
    assert len(case.calls) == when
    assert all(owner.end is end for owner in case.calls)
    if when:
        assert item._operation.directory is None


@pytest.mark.parametrize("outcome", ["success", "refusal", "interrupt"])
def test_quiescent_handle_releases_loader_scope(case, outcome):
    item = fresh()

    class Witness:
        def __call__(self):
            if case.calls:
                if outcome == "interrupt":
                    raise KeyboardInterrupt
                if outcome == "refusal":
                    return "changed"
            return "approved"

    witness = Witness()
    reference = weakref.ref(witness)
    if outcome == "interrupt":
        with pytest.raises(KeyboardInterrupt):
            case.run(item, policy_observation=witness)
    else:
        assert case.run(item, policy_observation=witness) is (outcome == "success")
    del witness
    gc.collect()
    assert item._operation.directory is None
    assert reference() is None


def test_selector_unknown_close_stays_pending_without_retrying_number(case, monkeypatch):
    item = fresh()
    close = os.close
    failed = []
    calls = []

    def selector_close(fd):
        calls.append(fd)
        close(fd)
        if item._operation is not None and fd == item._operation.parent:
            failed.append(fd)
            raise OSError("synthetic ambiguous selector close")

    with monkeypatch.context() as patch:
        patch.setattr(selection.os, "close", selector_close)
        assert case.run(item) is False
        op = item._operation
        assert op.directory is None
        assert item.attempted and item.cleanup_pending
        assert op in selection._pending and op.owner in directory._pending
        assert op.owner.unknown == set(failed) and len(failed) == 1
        calls_before_retry = list(calls)
        assert item.retry_cleanup() is False
        assert calls == calls_before_retry
    selection._pending.remove(op)
    directory._pending.remove(op.owner)
    assert case.pointer.read_bytes() == selection._encode_enriched(1, _SNAPSHOT)


def test_eligibility_receives_each_validated_destination_on_replacement(case):
    old = selection._encode_enriched(1, _OLD)
    case.pointer.write_bytes(old)
    case.pointer.chmod(0o400)
    new = selection._encode_enriched(2, _SNAPSHOT)
    decisions = []
    item = fresh()

    def eligible(value):
        assert len(case.validated) == len(decisions) + 1
        assert type(value) is membership.EnrichedMembership
        assert value is case.memberships[len(decisions)]
        assert value.entries[0].ordinals == ()
        assert case.pointer.read_bytes() == (new if decisions else old)
        decisions.append(value)
        return True

    assert case.run(
        item, expected_generation=2, expected_pointer_bytes=old, eligible=eligible,
    ) is True
    assert len(decisions) == len(case.calls) == 2
    assert decisions[0] is not decisions[1]
    assert item.attempted and not item.cleanup_pending


def test_noncallable_eligibility_refuses_before_admission(case):
    item = fresh()
    assert case.run(
        item, eligible=True, approved=lambda: pytest.fail("unexpected admission"),
    ) is False
    assert not case.calls and not item.attempted


def test_eligibility_follows_final_core_validation(case, monkeypatch):
    def refuse(core):
        raise ValueError("synthetic core refusal")

    monkeypatch.setattr(selection, "_final_enriched_core", refuse)
    item = fresh()
    assert case.run(item, eligible=lambda value: pytest.fail("unexpected observation")) is False
    assert len(case.calls) == 1
    assert not item.attempted and not case.pointer.exists()


@pytest.mark.parametrize("decision", [False, 1, None])
@pytest.mark.parametrize("after_replace", [False, True])
def test_eligibility_requires_exact_true_on_both_loads(case, decision, after_replace):
    item = fresh()

    def eligible(value):
        return True if after_replace and len(case.calls) == 1 else decision

    assert case.run(item, eligible=eligible) is False
    assert len(case.calls) == (2 if after_replace else 1)
    assert item.attempted is after_replace
    assert case.pointer.exists() is after_replace
    assert not item.cleanup_pending
    assert not list(case.root.glob(".selection-*"))


@pytest.mark.parametrize("after_replace", [False, True])
@pytest.mark.parametrize("fault", ["interrupt", "expiry", "drift"])
def test_eligibility_interruption_and_end_checks(case, monkeypatch, after_replace, fault):
    end = time.monotonic() + 10.0
    item = transition.EnrichedTransition(end)
    interrupt = KeyboardInterrupt()

    def eligible(value):
        if not after_replace or len(case.calls) == 2:
            if fault == "interrupt":
                raise interrupt
            if fault == "expiry":
                monkeypatch.setattr(time, "monotonic", lambda: end)
            else:
                item._end = end + 1.0
        return True

    if fault == "interrupt":
        with pytest.raises(KeyboardInterrupt) as caught:
            case.run(item, eligible=eligible)
        assert caught.value is interrupt
    else:
        assert case.run(item, eligible=eligible) is False
    assert item.attempted is after_replace
    assert case.pointer.exists() is after_replace
    assert not item.cleanup_pending


@pytest.mark.parametrize("pending", [False, True])
def test_eligibility_scope_is_released_with_or_without_pending_stage(case, monkeypatch, pending):
    item = fresh()

    class Witness:
        def __call__(self, value):
            return True

    witness = Witness()
    reference = weakref.ref(witness)

    def refuse_unlink(name, *, dir_fd=None):
        raise OSError("synthetic stage unlink refusal")

    if pending:
        with monkeypatch.context() as patch:
            patch.setattr(selection.os, "unlink", refuse_unlink)
            assert case.run(item, eligible=witness, approved=lambda: not case.calls) is False
    else:
        assert case.run(item, eligible=witness) is True
    del witness
    gc.collect()
    assert reference() is None
    assert item._operation.directory is None
    assert item.cleanup_pending is pending
    assert item.retry_cleanup() is True


def test_expiry_after_validation_withholds_eligibility_call(case, monkeypatch):
    end = time.monotonic() + 10.0
    item = transition.EnrichedTransition(end)

    def expire(core):
        monkeypatch.setattr(time, "monotonic", lambda: end)

    monkeypatch.setattr(selection, "_final_enriched_core", expire)
    assert case.run(item, eligible=lambda value: pytest.fail("unexpected observation")) is False
    assert len(case.calls) == 1
    assert not item.attempted and not case.pointer.exists()
