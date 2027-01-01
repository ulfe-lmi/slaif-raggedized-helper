"""Hold a real installed policy while checking synthetic destination membership."""

from hashlib import sha256
from time import monotonic

import pytest

from slaif_raggedized_helper import raw_snapshot_membership
from slaif_raggedized_helper.private_online_query_authority import _unavailable_enriched
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_policy_payload import (
    PayloadInstallOutcome,
    install_policy_payload,
)
from slaif_raggedized_helper.private_policy_selection import (
    PolicySelectError,
    PolicySelectOutcome,
    select_installed_policy,
)
from slaif_raggedized_helper.supplied_policy_eligibility import unavailable_partitions
from slaif_raggedized_helper.supplied_policy_wire import admit_policy_bytes
from test_private_policy_fixed_end_composition import _install_policy, _payload, _publish_selection
from test_private_online_query_authority import (
    ENTRY_A,
    ENTRY_B,
    _enc,
    _enriched_membership_bytes,
    _enriched_row_map_bytes,
)


def _policy_tree(root):
    return {
        path.name: (path.stat().st_ino, path.stat().st_mode, path.read_bytes())
        for path in root.iterdir()
    }


def _destination(enriched):
    entries = [ENTRY_A, ENTRY_B]
    if enriched:
        rows = _enriched_row_map_bytes()
        membership = raw_snapshot_membership._parse_enriched(
            _enriched_membership_bytes(entries, rows, withdrawn=()),
        )
        assert type(membership) is raw_snapshot_membership.EnrichedMembership
        assert membership.row_count == 0 and all(not entry.ordinals for entry in membership.entries)
    else:
        membership = raw_snapshot_membership.parse(_enc({
            "schema": 1, "kind": "slaif-raw-source-membership-v1",
            "row_map_sha256": "a" * 64, "row_count": 2,
            "entries": [dict(entry, ordinals=[index]) for index, entry in enumerate(entries)],
            "withdrawn_revisions": [],
        }))
        assert [entry.ordinals for entry in membership.entries] == [(0,), (1,)]
    documents = [
        (entry["scope"]["document_id"], [(entry["revision_id"], entry["source_scope_sha256"])])
        for entry in entries
    ]
    return membership, documents


def _unavailable(raw, membership):
    policy = admit_policy_bytes(raw)
    if type(membership) is raw_snapshot_membership.EnrichedMembership:
        return _unavailable_enriched(policy, membership.entries)
    return unavailable_partitions(policy, membership)


@pytest.mark.parametrize(("removed_rule", "enriched"), [
    pytest.param("missing", False, id="missing"),
    pytest.param("empty", False, id="empty"),
    pytest.param("missing", True, id="enriched-missing"),
    pytest.param("empty", True, id="enriched-empty"),
])
def test_hold_keeps_policy_current_then_refuses_newly_ineligible_membership(
    tmp_path, removed_rule, enriched,
):
    """The real writer remains excluded while raw or enriched eligibility is held."""
    from slaif_raggedized_helper.private_selection_policy import SelectionPolicyHold

    membership, documents = _destination(enriched)
    root, initial = _install_policy(tmp_path, "policy", documents)
    _publish_selection(root, 1, initial)
    newer_documents = documents[:1] if removed_rule == "missing" else [
        documents[0], (documents[1][0], []),
    ]
    newer = _payload(newer_documents)
    installed = install_policy_payload(newer, directory=str(root))
    assert installed.outcome is PayloadInstallOutcome.INSTALLED
    initial_pin, newer_pin = (sha256(raw).hexdigest() for raw in (initial, newer))
    reader = PolicyCaptureReader(str(root))
    selected = reader.read_selection()
    assert (selected.generation, selected.wire_sha256) == (1, initial_pin)
    assert _unavailable(initial, membership) == ()
    assert _unavailable(newer, membership) == (
        membership.entries[1].partition_id,
    )
    before = _policy_tree(root)
    witnesses = []

    def competing_operation(current, eligible):
        witnesses.extend((current, eligible))
        assert current() is True and eligible(membership) is True
        with pytest.raises(PolicySelectError, match="^private policy selection refused$"):
            select_installed_policy(newer, directory=str(root), deadline_ms=80)
        assert _policy_tree(root) == before
        assert reader.read_selection() == selected
        assert current() is True and eligible(membership) is True
        return True

    hold = SelectionPolicyHold(monotonic() + 10.0)
    assert hold.run(
        str(root), generation=1, wire_sha256=initial_pin, operation=competing_operation,
    ) is True
    assert hold.cleanup_pending is False
    current, eligible = witnesses
    assert current() is False and eligible(membership) is False
    assert _policy_tree(root) == before

    receipt = select_installed_policy(newer, directory=str(root))
    assert receipt.outcome is PolicySelectOutcome.SELECTED
    assert (receipt.generation, receipt.wire_digest) == (2, newer_pin)
    advanced = reader.read_selection()
    assert (advanced.generation, advanced.wire_sha256, advanced.selection_bytes) == (
        2, newer_pin, receipt.selection_bytes,
    )
    after = _policy_tree(root)

    def unexpected(*args):
        pytest.fail("the old pin admitted an operation")

    stale = SelectionPolicyHold(monotonic() + 10.0)
    assert stale.run(
        str(root), generation=1, wire_sha256=initial_pin, operation=unexpected,
    ) is False
    assert stale.cleanup_pending is False

    calls = []

    def ignore_denial(current, eligible):
        assert current() is True
        calls.append(eligible(membership))
        return True

    excluded = SelectionPolicyHold(monotonic() + 10.0)
    assert excluded.run(
        str(root), generation=2, wire_sha256=newer_pin, operation=ignore_denial,
    ) is False
    assert calls == [False] and excluded.cleanup_pending is False
    assert _policy_tree(root) == after and reader.read_selection() == advanced


def test_hold_refuses_identical_replacement_of_selected_file(tmp_path):
    """A deliberate custody breach replaces the selected inode with identical bytes."""
    from slaif_raggedized_helper.private_selection_policy import SelectionPolicyHold

    root, raw = _install_policy(tmp_path, "policy")
    _publish_selection(root, 1, raw)
    path = root / "current-policy.json"
    before = _policy_tree(root)
    observed = []

    def replace_selected(current, eligible):
        assert current() is True
        _publish_selection(root, 1, raw)
        assert path.stat().st_ino != before[path.name][0]
        assert path.read_bytes() == before[path.name][2]
        observed.append(current())
        return True

    hold = SelectionPolicyHold(monotonic() + 10.0)
    assert hold.run(
        str(root), generation=1, wire_sha256=sha256(raw).hexdigest(), operation=replace_selected,
    ) is False
    assert observed == [False] and hold.cleanup_pending is False
    after = _policy_tree(root)
    assert after.keys() == before.keys()
    assert all(after[name] == before[name] for name in before if name != path.name)
    assert after[path.name][1:] == before[path.name][1:]
