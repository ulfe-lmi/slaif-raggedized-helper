"""Private policy hold over disposable installed-policy inputs."""

from dataclasses import replace
import fcntl
from hashlib import sha256
import json
import os
import threading
from time import monotonic

import pytest

from slaif_raggedized_helper import private_report_publication as publication
from slaif_raggedized_helper import private_selection_policy as hold
from slaif_raggedized_helper import raw_snapshot_membership, schema, supplied_policy
from test_private_policy_capture import _make_root, _write_private

_REVISION = "sha256:" + "1" * 64
_DOCUMENT = "synthetic-document"


def _membership():
    scope = dict(
        schema_version=1, document_id=_DOCUMENT, revision_id=_REVISION, corpus="fixture",
        version="v1", labels=["staff"], processing_approved=True, redistribution_rights="allowed",
    )
    digest = schema.fingerprint({"kind": "embedding-source-scope-v1", "scope": scope})[7:]
    partition = schema.fingerprint({
        "schema": 1, "corpus": "fixture", "version": "v1", "labels": ["staff"],
    })
    raw = json.dumps({
        "schema": 1, "kind": "slaif-raw-source-membership-v1", "row_map_sha256": "2" * 64,
        "row_count": 1, "withdrawn_revisions": [],
        "entries": [dict(
            revision_id=_REVISION, extraction_id="sha256:" + "3" * 64,
            bundle_container_id="4" * 64, bundle_metadata_sha256="5" * 64,
            chunk_policy_fingerprint="6" * 64, source_scope_sha256=digest,
            partition_id=partition, scope=scope, ordinals=[0],
        )],
    }, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")
    return raw_snapshot_membership.parse(raw)


def _wire(allow=True, include_rule=True):
    member = _membership().entries[0]
    pairs = ((member.revision_id, member.source_scope_sha256),) if allow else ()
    documents = ((_DOCUMENT, pairs),) if include_rule else ()
    return b"".join(supplied_policy._framed_payload((), documents))


@pytest.fixture
def installed(tmp_path):
    payload = _wire()
    root = _make_root(tmp_path / "policy", 1, payload)
    return root, sha256(payload).hexdigest()


def _run(owner, installed, callback, **changes):
    root, pin = installed
    options = dict(generation=1, wire_sha256=pin, operation=callback)
    return owner.run(str(root), **(options | changes))


def _unexpected(*args, **kwargs):
    pytest.fail("the refused hold reached the operation")


def test_exact_policy_witnesses_hold_the_real_writer_lock(installed):
    root, _ = installed
    before = {p.name: p.read_bytes() for p in root.iterdir()}
    owner = hold.SelectionPolicyHold(monotonic() + 10)
    calls = []

    def operation(current, eligible):
        calls.extend((current, eligible))
        assert not owner.cleanup_pending
        fd = os.open(root, os.O_DIRECTORY | os.O_RDONLY)
        try:
            with pytest.raises(BlockingIOError):
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        finally:
            os.close(fd)
        return current() and eligible(_membership())

    assert _run(owner, installed, operation) is True
    assert owner.cleanup_pending is False
    current, eligible = calls
    assert current() is False and eligible(_membership()) is False
    assert _run(owner, installed, _unexpected) is False
    fd = os.open(root, os.O_DIRECTORY | os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    finally:
        os.close(fd)
    assert {p.name: p.read_bytes() for p in root.iterdir()} == before


@pytest.mark.parametrize("changes", [
    {"generation": True}, {"generation": 1.0}, {"generation": 0}, {"generation": 2},
    {"generation": 2**63}, {"wire_sha256": "a" * 64}, {"wire_sha256": "A" * 64},
    {"wire_sha256": b"a" * 64}, {"operation": object()},
])
def test_bad_policy_pins_refuse_before_callback(installed, changes):
    owner = hold.SelectionPolicyHold(monotonic() + 10)
    assert _run(owner, installed, _unexpected, **changes) is False
    assert owner.cleanup_pending is False


@pytest.mark.parametrize("end", [1, True, float("inf"), float("nan"), 0.0])
def test_bad_end_never_opens_root(installed, monkeypatch, end):
    monkeypatch.setattr(hold, "_walk", _unexpected)
    owner = hold.SelectionPolicyHold(end)
    assert _run(owner, installed, _unexpected) is False
    assert owner.cleanup_pending is False


def test_excessive_end_never_opens_root(installed, monkeypatch):
    monkeypatch.setattr(hold, "_walk", _unexpected)
    assert _run(hold.SelectionPolicyHold(monotonic() + 31), installed, _unexpected) is False


@pytest.mark.parametrize("fault", ["wrong-pin", "bad-wire", "bad-record"])
def test_capture_and_semantic_refusals(tmp_path, fault):
    payload = b"synthetic invalid policy frame" * 2 if fault == "bad-wire" else _wire()
    pin = sha256(payload).hexdigest()
    root = _make_root(
        tmp_path / "policy", 1, payload,
        payload_content=b"x" * len(payload) if fault == "wrong-pin" else None,
        selection_bytes=(b"{}" if fault == "bad-record" else None),
    )
    owner = hold.SelectionPolicyHold(monotonic() + 10)
    assert _run(owner, (root, pin), _unexpected) is False
    assert owner.cleanup_pending is False


@pytest.mark.parametrize("mode", ["empty-rule", "missing-rule", "invalid-membership"])
def test_ignored_eligibility_refusal_prevents_success(tmp_path, mode):
    wire = _wire(allow=mode == "invalid-membership", include_rule=mode != "missing-rule")
    root = _make_root(tmp_path / "policy", 1, wire)
    owner = hold.SelectionPolicyHold(monotonic() + 10)

    def operation(current, eligible):
        assert current() is True
        member = None if mode == "invalid-membership" else _membership()
        assert eligible(member) is False
        return True

    assert _run(owner, (root, sha256(wire).hexdigest()), operation) is False
    assert owner.cleanup_pending is False


@pytest.mark.parametrize("drift", ["selection", "payload", "namespace", "final"])
def test_rechecks_held_policy_before_release(installed, drift):
    root, pin = installed
    owner = hold.SelectionPolicyHold(monotonic() + 10)

    def operation(current, eligible):
        assert current() and eligible(_membership())
        if drift == "namespace":
            root.rename(root.with_name("previous"))
            root.mkdir(mode=0o700)
        else:
            path = root / (pin + ".bin" if drift == "payload" else "current-policy.json")
            replacement = root / "synthetic-replacement"
            _write_private(replacement, path.read_bytes())
            replacement.replace(path)
        if drift != "final":
            assert current() is False
        return True

    assert _run(owner, installed, operation) is False
    assert owner.cleanup_pending is False


def test_reentry_does_not_disturb_the_active_call(installed):
    owner = hold.SelectionPolicyHold(monotonic() + 10)

    def operation(current, eligible):
        attempted = []
        thread = threading.Thread(target=lambda: attempted.append(
            _run(owner, installed, _unexpected),
        ))
        thread.start()
        thread.join(timeout=2)
        assert not thread.is_alive() and attempted == [False]
        assert _run(owner, installed, _unexpected) is False
        return current() and eligible(_membership())

    assert _run(owner, installed, operation) is True
    assert owner.cleanup_pending is False


def test_foreign_thread_witness_is_refused_and_latched(installed):
    owner = hold.SelectionPolicyHold(monotonic() + 10)

    def operation(current, eligible):
        attempted = []
        thread = threading.Thread(target=lambda: attempted.append(current()))
        thread.start()
        thread.join(timeout=2)
        assert not thread.is_alive() and attempted == [False]
        assert eligible(_membership()) is False
        return True

    assert _run(owner, installed, operation) is False
    assert owner.cleanup_pending is False


def test_wrong_process_use_does_not_consume_original_owner(installed, monkeypatch):
    owner = hold.SelectionPolicyHold(monotonic() + 10)
    creator_pid = os.getpid()
    with monkeypatch.context() as patch:
        patch.setattr(hold.os, "getpid", lambda: creator_pid + 1)
        assert _run(owner, installed, _unexpected) is False
    assert _run(owner, installed, lambda current, eligible: eligible(_membership())) is True


@pytest.mark.parametrize("result", [False, 1, None, OSError("synthetic callback refusal")])
def test_operation_exact_result_and_ordinary_failure(installed, result):
    owner = hold.SelectionPolicyHold(monotonic() + 10)
    captured = []

    def operation(current, eligible):
        captured.append(current)
        if isinstance(result, Exception):
            raise result
        return result

    assert _run(owner, installed, operation) is False
    assert captured[0]() is False and owner.cleanup_pending is False


def test_expiry_during_operation_withholds_success_and_releases(installed, monkeypatch):
    end = monotonic() + 10
    owner = hold.SelectionPolicyHold(end)

    def operation(current, eligible):
        assert current()
        monkeypatch.setattr(hold.time, "monotonic", lambda: end)
        assert eligible(_membership()) is False
        return True

    assert _run(owner, installed, operation) is False
    assert owner.cleanup_pending is False


@pytest.mark.parametrize("interrupted", [False, True])
def test_owned_close_uncertainty_and_first_interruption(installed, monkeypatch, interrupted):
    owner = hold.SelectionPolicyHold(monotonic() + 10)
    close_calls, unwinding, escaped = [], [], []
    fault = KeyboardInterrupt("synthetic operation interruption")
    real_close, cleanup = os.close, hold._cleanup

    class CloseProbe:
        def __getattr__(self, name):
            return getattr(os, name)

        def close(self, descriptor):
            real_close(descriptor)
            if unwinding and descriptor == unwinding[0]:
                close_calls.append(descriptor)
                if interrupted:
                    raise SystemExit("synthetic secondary close interruption")
                raise OSError("synthetic ambiguous close")

    def observe_cleanup(slot, end):
        unwinding.append(slot.root)
        return cleanup(slot, end)

    def operation(current, eligible):
        escaped.extend((current, eligible))
        if interrupted:
            raise fault
        return current()

    with monkeypatch.context() as patch:
        patch.setattr(hold, "_cleanup", observe_cleanup)
        patch.setattr(publication, "os", CloseProbe())
        if interrupted:
            with pytest.raises(KeyboardInterrupt) as caught:
                _run(owner, installed, operation)
            assert caught.value is fault
        else:
            assert _run(owner, installed, operation) is False
    assert owner.cleanup_pending is True and close_calls == unwinding
    assert len(close_calls) == 1
    assert _run(owner, installed, _unexpected) is False
    assert escaped[0]() is False and escaped[1](_membership()) is False
    assert _run(hold.SelectionPolicyHold(monotonic() + 10), installed, lambda c, e: c()) is True
    assert owner.cleanup_pending is True


def test_a_caught_witness_interruption_still_ends_the_hold(installed, monkeypatch):
    owner = hold.SelectionPolicyHold(monotonic() + 10)
    fault = KeyboardInterrupt("synthetic eligibility interruption")

    def refuse(*args):
        raise fault

    def operation(current, eligible):
        with pytest.raises(KeyboardInterrupt) as caught:
            eligible(_membership())
        assert caught.value is fault
        return True

    monkeypatch.setattr(hold, "unavailable_partitions", refuse)
    with pytest.raises(KeyboardInterrupt) as caught:
        _run(owner, installed, operation)
    assert caught.value is fault and owner.cleanup_pending is False



def _enriched(*, zero_row=False):
    envelope = json.loads(_membership().membership_bytes)
    envelope["kind"] = "slaif-enriched-source-membership-v1"
    envelope["owner_references"] = [{
        "ordinal": 0, "job_id": "sha256:" + "7" * 64, "plan_sha256": "8" * 64,
        "member_sha256": "9" * 64,
    }]
    if zero_row:
        entry = dict(envelope["entries"][0])
        scope = entry["scope"] | {
            "document_id": "synthetic-zero-row", "revision_id": "sha256:" + "a" * 64,
            "labels": ["review"],
        }
        entry.update(
            revision_id=scope["revision_id"], bundle_container_id="b" * 64, scope=scope,
            source_scope_sha256=schema.fingerprint({
                "kind": "embedding-source-scope-v1", "scope": scope,
            })[7:],
            partition_id=schema.fingerprint({
                "schema": 1, "corpus": scope["corpus"], "version": scope["version"],
                "labels": scope["labels"],
            }),
            ordinals=[],
        )
        envelope["entries"].append(entry)
    raw = json.dumps(envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return raw_snapshot_membership._parse_enriched(raw.encode("ascii"))


def test_enriched_uses_independently_admitted_entries_and_keeps_raw_path(installed, monkeypatch):
    offered = _enriched()
    real = hold._unavailable_enriched
    checked = []

    def inspect_entries(policy, entries):
        assert entries == offered.entries and entries is not offered.entries
        assert entries[0] is not offered.entries[0]
        checked.append(entries)
        return real(policy, entries)

    def operation(current, eligible):
        assert current() and eligible(_membership())
        return eligible(offered)

    monkeypatch.setattr(hold, "_unavailable_enriched", inspect_entries)
    owner = hold.SelectionPolicyHold(monotonic() + 10)
    assert _run(owner, installed, operation) is True
    assert len(checked) == 1 and not owner.cleanup_pending


def test_enriched_zero_row_document_counts_for_missing_rule(installed):
    offered = _enriched(zero_row=True)
    assert offered.entries[1].ordinals == ()
    root, _ = installed

    def operation(current, eligible):
        assert current()
        assert eligible(offered) is False
        return True

    assert _run(hold.SelectionPolicyHold(monotonic() + 10), installed, operation) is False

    docs = tuple(
        (name, ((entry.revision_id, entry.source_scope_sha256),))
        for name, entry in zip((_DOCUMENT, "synthetic-zero-row"), offered.entries, strict=True)
    )
    wire = b"".join(supplied_policy._framed_payload((), docs))
    approved_root = _make_root(root.with_name("policy-both-approved"), 1, wire)
    approved = approved_root, sha256(wire).hexdigest()
    assert _run(
        hold.SelectionPolicyHold(monotonic() + 10), approved,
        lambda current, eligible: eligible(offered),
    ) is True


def test_enriched_withdrawn_approval_cannot_be_ignored(tmp_path):
    payload = _wire(allow=False)
    root = _make_root(tmp_path / "policy", 1, payload)
    installed = root, sha256(payload).hexdigest()

    def operation(current, eligible):
        assert current()
        assert eligible(_enriched()) is False
        return True

    assert _run(hold.SelectionPolicyHold(monotonic() + 10), installed, operation) is False


@pytest.mark.parametrize("kind", ["count", "entries", "references", "ordinal", "wire", "withdrawn"])
def test_enriched_mismatches_refuse_before_policy_derivation(installed, monkeypatch, kind):
    offered = _enriched()
    mismatches = {
        "count": replace(offered, row_count=True),
        "entries": replace(offered, entries=()),
        "references": replace(offered, references=()),
        "ordinal": replace(offered, references=(replace(offered.references[0], ordinal=False),)),
        "wire": replace(offered, membership_bytes=_membership().membership_bytes),
        "withdrawn": replace(offered, withdrawn_revisions=(_REVISION,)),
    }
    monkeypatch.setattr(hold, "_unavailable_enriched", _unexpected)

    def operation(current, eligible):
        assert eligible(mismatches[kind]) is False
        return True

    owner = hold.SelectionPolicyHold(monotonic() + 10)
    assert _run(owner, installed, operation) is False
    assert not owner.cleanup_pending


def test_enriched_reference_drift_during_derivation_refuses(installed, monkeypatch):
    offered = _enriched()
    real = hold._unavailable_enriched

    def mutate(policy, entries):
        result = real(policy, entries)
        object.__setattr__(offered, "references", ())
        return result

    monkeypatch.setattr(hold, "_unavailable_enriched", mutate)

    def operation(current, eligible):
        assert eligible(offered) is False
        return True

    assert _run(hold.SelectionPolicyHold(monotonic() + 10), installed, operation) is False
