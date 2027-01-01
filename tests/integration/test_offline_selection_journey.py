"""Apply a pinned offline selection against a real mixed synthetic candidate."""

from hashlib import sha256
import json
import os
from pathlib import Path
from time import monotonic

import pytest

from slaif_raggedized_helper import raw_snapshot_membership, raw_snapshot_selection
from slaif_raggedized_helper.private_online_serving_plan import read_approved_serving_plan
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_policy_payload import (
    PayloadInstallOutcome,
    install_policy_payload,
)
from slaif_raggedized_helper.private_policy_selection import select_installed_policy
from slaif_raggedized_helper.private_selection_approval import read_selection_approval
from slaif_raggedized_helper.private_selection_observation import (
    SelectionObservation,
    compare_selection,
)
from slaif_raggedized_helper.provenance_records import admit_record
from test_contextualization_command_input import _write_private
from test_mixed_candidate_check import (
    _retained_bytes,
    app_data,
    candidate_inputs,
    declaration,
    mixed_corpus,
    pdf_stores,
    restore_owned_directories,
)
from test_private_policy_fixed_end_composition import _install_policy, _payload, _publish_selection

__all__ = [
    "app_data", "candidate_inputs", "declaration", "mixed_corpus", "pdf_stores",
    "restore_owned_directories",
]


def _pinned(root, name, record):
    raw = json.dumps(record, sort_keys=True, separators=(",", ":")).encode("ascii")
    return _write_private(root, name, raw), sha256(raw).hexdigest()


@pytest.fixture
def offline_inputs(candidate_inputs, tmp_path):  # noqa: F811
    fixture = candidate_inputs
    root = fixture.pointer.parent
    directory = root / "snapshots" / fixture.candidate[7:]
    core = (directory / ".core.json").read_bytes()
    assert "sha256:" + sha256(core).hexdigest() == fixture.candidate
    member_path = directory / json.loads(core)["membership_path"]
    membership = raw_snapshot_membership._parse_enriched(member_path.read_bytes())
    documents = sorted(
        (
            admit_record("Scope", entry.scope_bytes).document_id,
            [(entry.revision_id, entry.source_scope_sha256)],
        )
        for entry in membership.entries
    )
    assert membership.row_count == len(documents) == 2 and documents[0][0] != documents[1][0]
    policy, full = _install_policy(tmp_path, "offline-policy", documents)
    _publish_selection(policy, 1, full)
    denied = _payload(documents[:1])
    receipt = install_policy_payload(denied, directory=str(policy))
    assert receipt.outcome is PayloadInstallOutcome.INSTALLED
    approval_root = tmp_path / "offline-inputs"

    def prepare(name, *, plan_name="pdf-first", **changes):
        selected = PolicyCaptureReader(str(policy)).read_selection()
        raw_plan, _ = fixture.plans[plan_name]
        plan = json.loads(Path(raw_plan).read_bytes())
        declared = json.loads(Path(plan["declaration_path"]).read_bytes())
        declared.update(policy_root=str(policy), expected_generation=1)
        plan["declaration_path"], _ = _pinned(approval_root, f"{name}-declaration.json", declared)
        plan_path, plan_pin = _pinned(approval_root, f"{name}-plan.json", plan)
        approval = dict(
            schema=1, action="activate", candidate_snapshot_id=fixture.candidate,
            expected_generation=1, previous_snapshot_id=None,
            plan_path=plan_path, plan_sha256=plan_pin,
            snapshot_root=str(root), policy_root=str(policy), policy_generation=selected.generation,
            policy_wire_sha256=selected.wire_sha256, exclusive_offline=True,
        ) | changes
        path, digest = _pinned(approval_root, f"{name}-approval.json", approval)
        end = monotonic() + 10.0
        assert read_approved_serving_plan(plan_path, plan_pin, end) is not None
        assert read_selection_approval(path, digest, end) is not None
        return path, digest

    return fixture, policy, full, denied, prepare


def _observe(fixture):
    return compare_selection(
        str(fixture.pointer.parent), expected_pointer_bytes=None,
        candidate_snapshot_id=fixture.candidate, expected_generation=1, end=monotonic() + 10.0,
    )


def _evidence(fixture, policy):
    data = _retained_bytes((*fixture.roots, policy))
    data.pop(fixture.pointer, None)
    return data


def _confirmed_pointer(fixture):
    expected = raw_snapshot_selection._encode_enriched(1, fixture.candidate)
    actual = raw_snapshot_selection.parse_enriched_pointer(fixture.pointer.read_bytes())
    assert actual.pointer_bytes == expected
    assert (actual.generation, actual.snapshot_id) == (1, fixture.candidate)
    assert _observe(fixture) is SelectionObservation.TARGET


def test_offline_activation_checks_pins_coverage_and_current_policy(offline_inputs, tmp_path):
    from slaif_raggedized_helper.private_offline_selection import OfflineSelection

    fixture, policy, full, denied, prepare = offline_inputs
    seed = prepare("seed")
    mismatch, missing = tmp_path / "other-policy", tmp_path / "missing-policy"
    mismatch.mkdir(mode=0o700)
    before = _evidence(fixture, policy)

    def refuse(path_and_pin, *, action="activate"):
        path, digest = path_and_pin
        operation = OfflineSelection(monotonic() + 25.0)
        previous = fixture.pointer.read_bytes() if fixture.pointer.exists() else None
        assert operation.apply(
            action, fixture.candidate, path=path, expected_sha256=digest,
        ) is False
        actual = fixture.pointer.read_bytes() if fixture.pointer.exists() else None
        assert actual == previous
        assert operation.attempted is False and operation.cleanup_pending is False
        assert _evidence(fixture, policy) == before

    assert _observe(fixture) is SelectionObservation.PREVIOUS
    wrong_digest = ("0" if seed[1][0] != "0" else "1") + seed[1][1:]
    refuse((seed[0], wrong_digest))
    refuse(seed, action="rollback")
    refuse(prepare("subset", plan_name="pdf-only"))
    refuse(prepare("root-mismatch", policy_root=str(mismatch)))

    selected_path = policy / "current-policy.json"
    hidden = missing / selected_path.name
    missing.mkdir(mode=0o700)
    selected_path.rename(hidden)
    try:
        before = _evidence(fixture, policy)
        refuse(seed)
        assert not selected_path.exists()
    finally:
        hidden.rename(selected_path)
    assert _observe(fixture) is SelectionObservation.PREVIOUS

    next_policy = select_installed_policy(denied, directory=str(policy))
    assert next_policy.generation == 2
    before = _evidence(fixture, policy)
    refuse(prepare("current-but-ineligible"))
    assert _observe(fixture) is SelectionObservation.PREVIOUS

    restored = select_installed_policy(full, directory=str(policy))
    assert restored.generation == 3
    before = _evidence(fixture, policy)
    path, digest = approved = prepare("approved")
    operation = OfflineSelection(monotonic() + 25.0)
    assert operation.apply("activate", fixture.candidate, path=path, expected_sha256=digest) is True
    assert operation.attempted is True and operation.cleanup_pending is False
    _confirmed_pointer(fixture)
    refuse(approved)
    _confirmed_pointer(fixture)
    assert _evidence(fixture, policy) == before


def test_offline_activation_reconciles_real_replacement_after_fault(offline_inputs, monkeypatch):
    from slaif_raggedized_helper.private_offline_selection import OfflineSelection

    fixture, policy, _, _, prepare = offline_inputs
    path, digest = prepare("uncertain")
    before = _evidence(fixture, policy)
    real_replace = os.replace
    replacements = []

    def replace_and_fault(source, destination, **kwargs):
        real_replace(source, destination, **kwargs)
        if destination == "current.json":
            replacements.append(fixture.pointer.read_bytes())
            raise OSError("synthetic post-replacement fault")

    operation = OfflineSelection(monotonic() + 25.0)
    with monkeypatch.context() as patch:
        patch.setattr(raw_snapshot_selection.os, "replace", replace_and_fault)
        assert operation.apply(
            "activate", fixture.candidate, path=path, expected_sha256=digest,
        ) is False
        assert operation.attempted is True
        assert operation.apply(
            "activate", fixture.candidate, path=path, expected_sha256=digest,
        ) is False
    assert replacements == [raw_snapshot_selection._encode_enriched(1, fixture.candidate)]
    assert operation.retry_cleanup() is True and operation.cleanup_pending is False
    _confirmed_pointer(fixture)
    assert _evidence(fixture, policy) == before
