"""Expected-generation retained pin composition over the fixed
enriched family (PAR-011-ENRICHED-RETAINED-PIN-A).

The fixed private enriched owner route
(``raw_snapshot_pin.PinOwner._acquire_expected_enriched_selected_data``)
acquires and retains one exact selected enriched snapshot under its
expected generation through the existing lifetime operation and
private filesystem ownership:

- the exact expected enriched pointer, final snapshot identity and
  generation are compared under the actual shared selection lock
  before the first full load, and the fixed enriched selection
  operation (the distinct enriched pointer kind and the actual
  enriched directory reader requiring the exact admitted final
  validation policy and passed identity) is reused;
- the retained target handoff, the independent complete-data
  equality and the final pointer observation share that same actual
  selection lock with the closed raw owner, and the retained
  revalidation reopens the same final enriched snapshot through the
  same gated route while preserving the exact captured data;
- an actual subsequent generation advances the root while the held
  pin retains the first identity and exact source evidence, a
  subsequent acquisition observes the new generation, a stale
  expected state refuses before any full load, a missing annotation
  owner refuses to release fresh data without initializing its
  journal, and a changed current policy observation refuses the
  retained check while the saved PinData, original selection and
  durable accepted state stay unchanged;
- the existing raw lifetime, guarded expected acquisition,
  revalidation, retirement exclusion and content-free failure
  behavior stay compatible (the frozen raw pin suites re-pass on the
  changed tree).

All synthetic and offline: the fixture's owned 127.0.0.1 loopback and
the cached synthetic native fixture are the only execution; no model,
tokenization transport, query or external service is involved.  The
retained data is bounded verified data only: a later pinned catalog
or query composition must still supply its own current scope and
ranking authorization.  DHA NONE.
"""

import fcntl
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_enriched_snapshot_file_builder_composition import (  # noqa: E402
    _build,
    _ids,
    _third_original,
)
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    final_core_of,
    final_id_of,
    publish,
    readback,
    select,
    tree,
)
from test_enriched_snapshot_source_rows_composition import (  # noqa: E402
    _durable_evidence,
    _forbidden_session,
)
from test_enriched_verified_partition_composition import (  # noqa: E402
    _durable,
    _owners,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    _counts,
    dual,  # noqa: F401
)
from test_raw_snapshot_directory_composition import restore_owned_directories  # noqa: F401, E402

from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_partitions as esp,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_directory as directory,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_selection as selection,
)


def acquire(d, root, owner, snapshot_id, generation, owners=None):
    end = time.monotonic() + 30.0
    return owner._acquire_expected_enriched_selected_data(
        d["store"],
        d["derived"],
        str(root),
        snapshot_id,
        generation,
        end=end,
        owners=_owners(d) if owners is None else owners,
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )


def ids_ac(d):
    return tuple(sorted({r.bundle_container_id for r in d["wire_rows"]}))


def test_enriched_retained_pin_holds_first_identity_across_advance(dual, tmp_path, monkeypatch):  # noqa: F811
    """Acquire and retain one exact selected enriched snapshot under
    its expected generation, then revalidate the held data without
    changing that pin while an actual subsequent generation advances
    the root: the held pin retains the first identity and exact
    source evidence, the retained target lock and retirement
    exclusion stay exact, a subsequent acquisition observes the new
    generation, and close releases the lifetime boundary."""
    d = dual

    # The genuine third original (no enriched row) uses the shared
    # synthetic native session before the tokenizer arming.
    _, bundle_e_id = _third_original(d, tmp_path)
    reached = _forbidden_session(monkeypatch)

    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)

    # Two genuine final enriched candidates from the actual staged
    # builder output.
    staged1 = _build(d, _ids(d, bundle_e_id))
    assert staged1.validation_state == "unproven" and staged1.validator_fingerprint is None
    staged2 = _build(d, ids_ac(d))
    final_core1 = final_core_of(staged1.core_bytes)
    final1 = final_id_of(staged1.core_bytes)
    final2 = final_id_of(staged2.core_bytes)
    assert final1 != final2

    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)

    # The genuine finalized and selected enriched directories.
    published1 = publish(d, root, staged1.core_bytes, staged1.files)
    assert published1.created and published1.snapshot_id == final1
    first = select(d, root, final1)
    assert first.pointer.generation == 1

    # The fixed private enriched owner route: the exact expected
    # enriched pointer, final snapshot identity and generation are
    # compared under the selection lock before the first full load.
    owner = pin.PinOwner()
    held = acquire(d, root, owner, final1, 1)
    assert owner.state == "ACTIVE"
    assert held.pointer.pointer_bytes == selection._encode_enriched(1, final1)
    assert (held.pointer.generation, held.pointer.snapshot_id, held.pointer.core_sha256) == (
        1,
        final1,
        final1[7:],
    )
    assert held.data.snapshot_id == final1 and held.data.core_bytes == final_core1
    assert held.data == first.data

    # The retained target lock is held shared for the lifetime: a
    # separate interpreter's exclusive description conflicts while
    # the pin is live, and an independent same-process open
    # description also conflicts.
    code = (
        "import fcntl,os,sys; f=os.open(sys.argv[1],os.O_RDONLY|os.O_DIRECTORY); "
        "fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)"
    )
    target = str(root / "snapshots" / final1[7:])
    child = subprocess.run(
        [sys.executable, "-c", code, target], capture_output=True, timeout=10, check=False
    )
    assert child.returncode != 0 and b"BlockingIOError" in child.stderr
    fd = os.open(target, os.O_RDONLY | os.O_DIRECTORY)
    try:
        with pytest.raises(BlockingIOError):
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    finally:
        os.close(fd)

    # The retirement exclusion on the enriched family: the raw
    # retirement owner cannot read the distinct enriched pointer
    # kind, refuses content-free and never attempts the enriched
    # target lock.
    lock_calls = []
    real_lock = pin._target_lock

    def record_lock(op, fd_, exclusive):
        lock_calls.append(exclusive)
        return real_lock(op, fd_, exclusive)

    monkeypatch.setattr(pin, "_target_lock", record_lock)
    blocked = pin.RetirementOwner()
    with pytest.raises(pin.PinError):
        blocked.acquire_unselected_data(
            d["store"], d["derived"], str(root), final1, deadline_ms=1000
        )
    assert blocked.state == "CLOSED" and lock_calls == []

    # An actual subsequent generation advances the root...
    published2 = publish(d, root, staged2.core_bytes, staged2.files)
    assert published2.created and published2.snapshot_id == final2
    second = select(d, root, final2, first.pointer.pointer_bytes)
    assert second.pointer.generation == 2
    post_pointer = (root / "current.json").read_bytes()
    post_tree = tree(root)

    # ...while the held pin retains the first identity and exact
    # source evidence: the retained check reopens the same final
    # enriched snapshot and preserves the exact captured data.
    retained = owner.check()
    assert retained == held
    assert retained.data == held.data == first.data
    assert retained.pointer.pointer_bytes == selection._encode_enriched(1, final1)
    assert (root / "current.json").read_bytes() == post_pointer
    assert tree(root) == post_tree

    # A subsequent acquisition observes the new generation.
    owner2 = pin.PinOwner()
    observed = acquire(d, root, owner2, final2, 2)
    assert observed.pointer.generation == 2 and observed.pointer.snapshot_id == final2
    assert observed.pointer.pointer_bytes == selection._encode_enriched(2, final2)
    assert observed.data == second.data

    # The lifetime boundary: close releases the retained target lock
    # and the state machine stays exact (one attempt, idempotent
    # close, no re-acquisition after close).
    owner.close()
    assert owner.state == "CLOSED"
    owner.close()
    child = subprocess.run(
        [sys.executable, "-c", code, target], capture_output=True, timeout=10, check=False
    )
    assert child.returncode == 0
    with pytest.raises(pin.PinError):
        acquire(d, root, owner, final2, 2)
    owner2.close()
    assert owner2.state == "CLOSED"

    # No new annotation, tokenizer start or current selection with
    # the durable evidence unchanged.
    assert _counts(d) == pre_counts
    assert _durable(d)[0] == pre_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]
    assert not reached


def test_enriched_stale_expected_refused_before_any_full_load(dual, tmp_path, monkeypatch):  # noqa: F811
    """Stale expected state refuses under the selection lock before
    any full load: a stale identity, a stale generation on the
    current identity and the previous identity at the current
    generation are each refused content-free with no load of any
    directory, and the durable evidence stays unchanged."""
    d = dual
    _, bundle_e_id = _third_original(d, tmp_path)
    reached = _forbidden_session(monkeypatch)
    root = tmp_path / "private"
    root.mkdir(mode=0o700)

    staged1 = _build(d, _ids(d, bundle_e_id))
    staged2 = _build(d, ids_ac(d))
    final1 = final_id_of(staged1.core_bytes)
    final2 = final_id_of(staged2.core_bytes)
    publish(d, root, staged1.core_bytes, staged1.files)
    first = select(d, root, final1)
    publish(d, root, staged2.core_bytes, staged2.files)
    second = select(d, root, final2, first.pointer.pointer_bytes)
    assert first.pointer.generation == 1 and second.pointer.generation == 2
    pointer_bytes = (root / "current.json").read_bytes()
    root_tree = tree(root)
    current_readback = readback(d, root)
    assert current_readback == second

    # The controlled full load: any attempt to load any directory
    # through the enriched reader is recorded and refused.
    loads = []

    def controlled(*args, **kwargs):
        loads.append(kwargs.get("snapshot_id", args[3] if len(args) > 3 else None))
        raise directory.DirectoryError("controlled full load refused")

    monkeypatch.setattr(selection.reader, "load_enriched_directory", controlled)

    # The stale identity at the previous generation.
    stale1 = pin.PinOwner()
    with pytest.raises(pin.PinError):
        acquire(d, root, stale1, final1, 1)
    assert stale1.state == "CLOSED" and loads == []
    # The stale generation on the current identity.
    stale2 = pin.PinOwner()
    with pytest.raises(pin.PinError):
        acquire(d, root, stale2, final2, 1)
    assert stale2.state == "CLOSED" and loads == []
    # The previous identity at the current generation.
    stale3 = pin.PinOwner()
    with pytest.raises(pin.PinError):
        acquire(d, root, stale3, final1, 2)
    assert stale3.state == "CLOSED" and loads == []

    assert (root / "current.json").read_bytes() == pointer_bytes
    assert tree(root) == root_tree
    assert not list(root.glob(".selection-*"))
    assert not reached
    monkeypatch.undo()
    assert readback(d, root) == second


def test_enriched_missing_owner_and_stale_policy_refuse_fresh_data(dual, tmp_path, monkeypatch):  # noqa: F811
    """A missing annotation owner refuses to release fresh data
    without initializing its journal, and a changed current policy
    observation refuses the retained check on the actual acquired
    pin while the saved PinData, original selection and durable
    accepted state stay unchanged; the selection, the owned stores
    and the annotation counts stay byte-stable throughout."""
    d = dual
    _, bundle_e_id = _third_original(d, tmp_path)
    reached = _forbidden_session(monkeypatch)
    root = tmp_path / "private"
    root.mkdir(mode=0o700)

    staged1 = _build(d, _ids(d, bundle_e_id))
    final1 = final_id_of(staged1.core_bytes)
    publish(d, root, staged1.core_bytes, staged1.files)
    first = select(d, root, final1)
    pointer_bytes = (root / "current.json").read_bytes()
    root_tree = tree(root)
    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)

    ha, hc = d["handles"]["a"], d["handles"]["c"]

    # The missing journal: the declaration's journal directory is
    # absent and must not be initialized.
    absent = tmp_path / "absent-pin-journal"
    missing = (
        esp.OwnerDeclaration(d["targets"]["a"].chunk_id, absent, ha[1].plan_bytes, ha[0]),
        esp.OwnerDeclaration(d["targets"]["c"].chunk_id, hc[2], hc[1].plan_bytes, hc[0]),
    )
    owner = pin.PinOwner()
    with pytest.raises(pin.PinError):
        acquire(d, root, owner, final1, 1, owners=missing)
    assert owner.state == "CLOSED"
    assert not absent.exists()
    assert (root / "current.json").read_bytes() == pointer_bytes
    assert tree(root) == root_tree
    assert _durable(d)[0] == pre_trees
    assert _counts(d) == pre_counts

    # The actual acquired pin with its genuine current owners, and a
    # test-owned current policy observation.
    observation = [v2.POLICY]
    live = pin.PinOwner()
    held = live._acquire_expected_enriched_selected_data(
        d["store"],
        d["derived"],
        str(root),
        final1,
        1,
        end=time.monotonic() + 30.0,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: observation[0],
    )
    assert live.state == "ACTIVE" and held.data == first.data
    mid_trees, mid_evidence = _durable(d)

    # The changed current policy observation refuses the retained
    # check (fresh data) while the pin stays held: the saved PinData,
    # the original selection and the durable accepted state are
    # unchanged, and the restored observation revalidates the exact
    # held data.
    observation[0] = v2.POLICY_OTHER
    with pytest.raises(pin.PinError):
        live.check()
    assert live.state == "ACTIVE"
    assert (root / "current.json").read_bytes() == pointer_bytes
    assert tree(root) == root_tree
    assert _durable(d)[0] == mid_trees
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == mid_evidence[h[2]]
    assert _counts(d) == pre_counts
    observation[0] = v2.POLICY
    assert live.check() == held

    live.close()
    assert live.state == "CLOSED"
    assert (root / "current.json").read_bytes() == pointer_bytes
    assert _durable(d)[0] == mid_trees
    assert _counts(d) == pre_counts
    assert not reached
    assert readback(d, root) == first
