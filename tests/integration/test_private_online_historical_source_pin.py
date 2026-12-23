"""Bounded owned source-only historical pin witnesses of the exact
factory-owned pre-acquisition source span admission (objective 014,
PAR-014-HISTORICAL-SOURCE-PIN-A).

The one private source-only acquisition
(``raw_snapshot_pin.SourceOnlyPinOwner._acquire_admitted_historical_source``)
takes the exact factory-owned ``SourceSpanAdmission`` of
``private_online_source_read.admit_source_span`` over already
opened, approved stores: the admitted registered snapshot ID is
the only immutable target, no selected generation is taken,
compared or retained, and the exact fresh source-only
authorization supplies the one original monotonic end.  The
focused witnesses reuse the reviewed retained source test setup
of ``test_private_citation_source`` directly (the actual staged
enriched worlds over the shared verified blob, the trusted
fixture policy and the reader counting) and the registered
address path of
``test_private_online_source_span_admission`` over it: the exact
prior retained target is held after the selection advances to a
different snapshot and again after it advances once more, the
source-only capture carries the nominal source-only held
value that the selected query and catalog owners refuse before
any protected work, whose private historical held revalidation
preserves the one original end, refuses the expired or detached
state before any loader and reobserves the exact fresh source
authority through its bounded genuine recheck without any full
load or ordinary selected check, the selected expected route
still refuses a missing generation
before any namespace work, the selected pin still uses the real
selected evidence and coexists with the capture under the shared
target lock, and directory and lock ownership close on all
exits.  A revoked admission refuses at the first genuine
observation and latches the authority, an expired admission
refuses before any namespace resource, a missing immutable
target and a detached on-disk identity refuse through the
bounded finalized enriched directory reader and the descriptor
association, an exclusive lifetime target-lock contention blocks
to the fixed original end and then releases to the shared
acquisition, and late completed work - the synthetic clock
crossing the fixed end only after the final genuine recheck
observation has itself completed - releases no active result.
The route performs no query, search or answer work, no source
excerpt release and no transport, and its only original I/O is
the bounded verified original read of the two protected full
loads, exactly the legacy enriched route's read profile over the
same retained snapshot; the current legacy raw, enriched and
source-span pin behavior is unchanged.
All synthetic and offline: the owned 127.0.0.1 loopback, the
cached synthetic native fixture and the existing retained
original test setup are the only execution; no canonical, live,
supplied-policy or service resource is touched and no production
hook is added.
Baseline NOT_RUN. DHA NONE.
"""

import fcntl
import os
import threading
import time
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_private_citation_source import (  # noqa: E402
    SUPPLIED,
    _acquire,
    _documents,
    _forbidden_session,
    _install_policy_world,
    _owners,
    _publish_selection,
    _read_trace,
    _stage,
    cited_world,  # noqa: F401
    v2,
)
from test_private_online_source_span_admission import (  # noqa: E402
    _admitted,
    _cycles,
    _registered_address,
)
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    final_id_of,
    publish,
    readback,
    select,
)
from test_enriched_snapshot_file_builder_composition import (  # noqa: E402
    econtext,
)
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_raw_snapshot_directory_composition import (  # noqa: F401
    restore_owned_directories,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    private_policy_capture as capture,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_read as psr,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_directory as directory,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_file_builder as bfb,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_selection as selection,
)


def _hist_start(owner, d, root, admission):
    # The one private source-only historical pin start: the
    # trusted owner supplies the stores and the existing bounded
    # admitted resource configuration of the enriched route; the
    # admission supplies the only immutable target and the one
    # original end, and no selected generation is supplied at all.
    owner._acquire_admitted_historical_source(
        admission,
        d["store"],
        d["derived"],
        str(root),
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )


def _span_start(owner, d, root, admission, generation=1):
    # The reviewed selected source-span pin start, kept for the
    # selected-evidence witness beside the source-only capture:
    # the trusted owner supplies the exact selected generation.
    owner._acquire_admitted_source_span(
        admission,
        d["store"],
        d["derived"],
        str(root),
        generation=generation,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )


def _counting_full_loads(monkeypatch):
    # Count every genuine nested full load through the actual
    # enriched directory reader seam, delegating to the real reader.
    loads = {"full": 0}
    real_load = directory.load_enriched_directory

    def counting_load(*args, **kwargs):
        loads["full"] += 1
        return real_load(*args, **kwargs)

    monkeypatch.setattr(directory, "load_enriched_directory", counting_load)
    return loads


def _world_setup(w, tmp_path, monkeypatch):
    # The locked synthetic setup shared by every witness: one
    # actual staged enriched world under its own root, the
    # trusted fixture policy admitting both revisions, and the
    # first owned enriched pin over the same selected snapshot.
    da, db = w["worlds"]
    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
    )
    reads = _read_trace(w, monkeypatch)
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    # The reviewed legacy enriched route's bounded verified
    # original reads over the first selected snapshot: the exact
    # profile the new route must match, on the loaded revision
    # only.
    legacy_reads = reads[:]
    assert len(legacy_reads) == 4
    assert all(
        revision_id == da["revision"].revision_id
        for revision_id, _ in legacy_reads
    )
    return (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        legacy_reads,
    )


def _advanced(w, da, db, root_a):
    # The real synthetic advance: the second staged world is
    # published on the same root and selected at its own
    # generation, while the first snapshot stays retained.
    staged_b = bfb.build_enriched(
        db["store"],
        db["derived"],
        db["map_bytes"],
        (db["bundle_id"],),
        (),
        econtext(),
        owners=_owners(db),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )
    final_b = final_id_of(staged_b.core_bytes)
    published_b = publish(
        db, root_a, staged_b.core_bytes, staged_b.files,
        owners=_owners(db))
    assert published_b.created and published_b.snapshot_id == final_b
    current = readback(da, root_a, owners=_owners(da))
    advanced = select(
        db, root_a, final_b, current.pointer.pointer_bytes,
        owners=_owners(db))
    assert (advanced.pointer.generation, advanced.pointer.snapshot_id) == (
        2, final_b)
    return final_b, advanced


def _admitted_setup(w, tmp_path, monkeypatch):
    # The shared prefix of every witness: the genuine authorized
    # pre-acquisition source span admission over the registered
    # address, after the real selection advance to a different
    # snapshot beside the admitted retained target.
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        legacy_reads,
    ) = _world_setup(w, tmp_path, monkeypatch)
    excerpt, pack, owner, binding = _registered_address(
        w, da, root_a, final_a, owner_a, reader)
    assert counts == _cycles(1)
    reads = _read_trace(w, monkeypatch)
    final_b, advanced = _advanced(w, da, db, root_a)
    admission = psr.admit_source_span(
        owner, binding.revision_id, binding.span_id, reader,
        SUPPLIED, end=time.monotonic() + 20.0)
    _admitted(admission)
    assert counts == {
        "capture": 2,
        "read_selection": 3,
        "admit": 2,
        "match": 2,
        "match_operations": [("sources:read",)] * 2,
    }
    return (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    )


def test_prior_retained_target_held_after_selection_advances(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    end = admission.authorization._end
    try:
        reads = _read_trace(w, monkeypatch)
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        # The three bounded genuine rechecks of the same source
        # authorization under the unchanged original end add
        # selected rereads only: no new current authorization
        # cycle.
        assert counts == {
            "capture": 2,
            "read_selection": 6,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        # The exact prior retained target is held after the
        # selection advanced to the different snapshot: the
        # source-only capture carries the actually opened target
        # and the verified retained data, with no selection
        # evidence at all.
        assert owner_h.state == "ACTIVE"
        # The nominal source-only held value: the nominal None
        # pointer, the verified retained data and the one
        # original absolute monotonic end of the admitted
        # authorization.
        assert type(owner_h.value) is pin.SourceOnlyPinData
        assert owner_h.value.pointer is None
        assert owner_h.value.snapshot_id == final_a
        assert owner_h.value.data.snapshot_id == final_a
        assert owner_h.value.data == owner_a.value.data
        assert owner_h.value.end == end
        # The one original monotonic end, unchanged and fixed on
        # the working operation: no re-derived relative deadline.
        assert owner_h.op.end == end
        assert owner_h.op.end == admission.authorization._end
        # The two genuine protected full loads perform exactly
        # the same bounded verified original reads as the legacy
        # route's one protected acquisition and no other
        # original I/O.
        assert loads["full"] == 2
        assert reads == legacy_reads
        # The factory-owned source authority is preserved for the
        # next owner to consume: not latched.
        assert admission.authorization._invalid is False
        # The private historical held revalidation serves the
        # same nominal held value while the different snapshot is
        # the current selection: the one original end is
        # preserved, no full load runs, and the bounded genuine
        # recheck reobserves the exact fresh source authority.
        assert owner_h.check() == owner_h.value
        assert owner_h.op.end == end
        assert owner_h.value.end == end
        assert loads["full"] == 2
        assert counts == {
            "capture": 2,
            "read_selection": 7,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        # The current selection advances once more to a new
        # generation of the retained snapshot: the source-only
        # capture still holds the exact prior retained target.
        advanced_a = select(
            da, root_a, final_a, advanced.pointer.pointer_bytes,
            owners=_owners(da))
        assert (advanced_a.pointer.generation,
                advanced_a.pointer.snapshot_id) == (3, final_a)
        # The second held revalidation: the same nominal held
        # value, the one original end preserved, no full load,
        # and one more bounded genuine recheck of the exact fresh
        # source authority: the selection advance above performs
        # only its own verification I/O, which the capture's
        # revalidation does not add to.
        before_second_check = loads["full"]
        assert owner_h.check() == owner_h.value
        assert owner_h.op.end == end
        assert loads["full"] == before_second_check
        assert counts == {
            "capture": 2,
            "read_selection": 8,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        # The selected pin still uses the real selected evidence:
        # the same admission starts the reviewed selected route
        # with the real current pointer and coexists with the
        # source-only capture under the shared target lock.
        owner_s = pin.PinOwner()
        _span_start(owner_s, da, root_a, admission, generation=3)
        assert owner_s.state == "ACTIVE"
        assert type(owner_s.value.pointer) is selection.Pointer
        assert owner_s.value.pointer.snapshot_id == final_a
        assert owner_s.value.pointer.generation == 3
        assert owner_s.value.pointer == readback(
            da, root_a, owners=_owners(da)).pointer
        assert owner_s.value.data == owner_h.value.data
        assert counts == {
            "capture": 2,
            "read_selection": 11,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        # The preserved owner state and cleanup: the selected pin
        # closes and the source-only capture revalidates and
        # closes exactly.
        owner_s.close()
        assert owner_s.state == "CLOSED"
        assert owner_h.check() == owner_h.value
        assert owner_h.op.end == end
        assert counts == {
            "capture": 2,
            "read_selection": 12,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        owner_h.close()
        assert owner_h.state == "CLOSED"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_source_only_capture_ineligible_for_query_use(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    try:
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        assert owner_h.value.pointer is None
        assert owner_h.value.data.snapshot_id == final_a
        after_start = dict(counts)
        assert after_start == {
            "capture": 2,
            "read_selection": 6,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        # The held query route requires the selected PinData with
        # a real selected pointer: the nominal source-only held
        # value refuses with the one fixed content-free refusal
        # before any recheck reread, directory or catalog
        # revalidation and original read, and releases no source
        # bytes.
        result = psr.read_source_span_held(
            admission, da["store"], da["derived"], str(root_a), owner_h)
        assert type(result) is psr.SourceSpanRefused
        assert result.kind == psr.KIND_REFUSED
        assert result.reason == psr.REASON_REFUSED
        assert counts == after_start
        # The capture stays active and closes exactly.
        assert owner_h.state == "ACTIVE"
        owner_h.close()
        assert owner_h.state == "CLOSED"
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_revoked_admission_refuses_at_first_genuine_recheck(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    after_admission = dict(counts)
    try:
        # The current policy selection changes under the original
        # reader's trusted root after the original source
        # admission and before any pin work.
        _publish_selection(root, 2, payload)
        loads = _counting_full_loads(monkeypatch)
        reads = _read_trace(w, monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        with pytest.raises(pin.PinError):
            _hist_start(owner_h, da, root_a, admission)
        # The genuine shared selection lock, the actual target
        # descriptor and its shared lifetime lock were bound, and
        # the first bounded genuine recheck of the same source
        # authorization then observed the changed selection and
        # refused there: one reread only, no protected full read,
        # no original read, no usable value and no new current
        # authorization cycle.
        assert counts == {
            **after_admission,
            "read_selection": after_admission["read_selection"] + 1,
        }
        assert loads["full"] == 0
        assert reads == []
        assert owner_h.state == "CLOSED"
        assert owner_h.value is None
        # The bound target descriptor closed on the exit.
        with pytest.raises(OSError):
            os.fstat(owner_h.target)
        # The observed change latched the factory-owned authority
        # invalid permanently; a later recheck refuses without any
        # further reader call.
        assert admission.authorization._invalid is True
        assert admission.authorization.recheck(deadline_ms=30000) is False
        assert counts == {
            **after_admission,
            "read_selection": after_admission["read_selection"] + 1,
        }
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_expired_admission_refuses_before_any_namespace_resource(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    after_admission = dict(counts)
    end = admission.authorization._end
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        # The synthetic clock crosses the fixed original end
        # before any pin work: the authorization's original end is
        # already elapsed.
        with monkeypatch.context() as point:
            point.setattr(time, "monotonic", lambda: end + 0.005)
            with pytest.raises(pin.PinError):
                _hist_start(owner_h, da, root_a, admission)
        # The exact end shape was refused before any namespace
        # resource: no operation, no full load, no observation.
        assert loads["full"] == 0
        assert owner_h.state == "CLOSED"
        assert owner_h.op is None
        assert owner_h.value is None
        assert owner_h.target is None
        assert counts == after_admission
        # The refusal was not an observed selection change: the
        # factory-owned authority is not latched and still
        # rechecks under the restored clock with one genuine
        # selected reread only.
        assert admission.authorization._invalid is False
        assert admission.authorization.recheck(deadline_ms=30000) is True
        assert counts == {
            **after_admission,
            "read_selection": after_admission["read_selection"] + 1,
        }
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_missing_immutable_target_refuses_and_closes_ownership(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    after_admission = dict(counts)
    try:
        # The admitted immutable target is detached on disk after
        # the original source admission and before any pin work.
        moved = str(root_a / "snapshots" / (final_a[7:] + ".moved"))
        os.rename(str(root_a / "snapshots" / final_a[7:]), moved)
        loads = _counting_full_loads(monkeypatch)
        reads = _read_trace(w, monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        with pytest.raises(pin.PinError):
            _hist_start(owner_h, da, root_a, admission)
        # The genuine shared selection lock passed; the actual
        # target descriptor then could not be opened over the
        # detached immutable target, before any observation,
        # protected full read or verified original read, and the
        # repeated exact full validation never started.
        assert counts == after_admission
        assert loads["full"] == 0
        assert reads == []
        assert owner_h.state == "CLOSED"
        assert owner_h.value is None
        assert owner_h.target is None
        # The refusal was not an observed selection change: the
        # factory-owned authority is not latched.
        assert admission.authorization._invalid is False
        assert admission.authorization.recheck(deadline_ms=30000) is True
        # Directory and lock ownership closed on the exit: the
        # exclusive namespace description is free again ...
        fd = os.open(str(root_a / "snapshots"), os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)
        # ... the first retained target is restored ...
        os.rename(moved, str(root_a / "snapshots" / final_a[7:]))
        # ... and the current selection reads back cleanly beside
        # the unchanged first owner.
        assert readback(db, root_a,
                        owners=_owners(db)).pointer.snapshot_id == final_b
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_exclusive_lifetime_contention_refuses_at_fixed_end(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    try:
        # The exact fresh factory-owned admission for the blocked
        # start, under its own short original end.
        blocked = psr.admit_source_span(
            owner, binding.revision_id, binding.span_id, reader,
            SUPPLIED, end=time.monotonic() + 2.0)
        _admitted(blocked)
        # The first owner closes and releases its shared target
        # lock before the trusted exclusive lifetime holder takes
        # the actual target directory.
        owner_a.close()
        assert owner_a.state == "CLOSED"
        # The trusted exclusive lifetime target lock over the
        # same root, held by a separate thread for its whole
        # active lifetime.
        after_block_admission = dict(counts)
        acquired = threading.Event()

        def holder():
            fd = os.open(
                str(root_a / "snapshots" / final_a[7:]),
                os.O_RDONLY | os.O_DIRECTORY)
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            acquired.set()
            time.sleep(4.0)
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)

        holder_thread = threading.Thread(target=holder)
        holder_thread.start()
        assert acquired.wait(5.0)
        loads = _counting_full_loads(monkeypatch)
        reads = _read_trace(w, monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        with pytest.raises(pin.PinError):
            _hist_start(owner_h, da, root_a, blocked)
        # The genuine shared selection lock and the actual target
        # descriptor passed; the shared lifetime target lock then
        # blocked on the exclusive lifetime lock until the fixed
        # original end: no observation, no protected full read,
        # no original read, no usable value, and the blocked
        # authority was not latched.
        assert loads["full"] == 0
        assert reads == []
        assert owner_h.state == "CLOSED"
        assert owner_h.value is None
        # The bound target descriptor closed on the exit.
        with pytest.raises(OSError):
            os.fstat(owner_h.target)
        assert blocked.authorization._invalid is False
        assert counts == after_block_admission
        holder_thread.join(timeout=10.0)
        assert not holder_thread.is_alive()
        # The exclusive lifetime released: the namespace lock and
        # the lifetime target lock are free again, and the
        # selection reads back cleanly.
        fd = os.open(str(root_a / "snapshots"), os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)
        fd = os.open(
            str(root_a / "snapshots" / final_a[7:]),
            os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)
        assert readback(db, root_a,
                        owners=_owners(db)).pointer.snapshot_id == final_b
        assert owner_a.state == "CLOSED"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_exclusive_lifetime_contention_releases_to_shared_acquisition(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    try:
        # The exact fresh factory-owned admission for the
        # contended start, under its own original end.
        contended = psr.admit_source_span(
            owner, binding.revision_id, binding.span_id, reader,
            SUPPLIED, end=time.monotonic() + 10.0)
        _admitted(contended)
        data_a = owner_a.value.data
        owner_a.close()
        assert owner_a.state == "CLOSED"
        acquired = threading.Event()
        release = threading.Event()

        def holder():
            fd = os.open(
                str(root_a / "snapshots" / final_a[7:]),
                os.O_RDONLY | os.O_DIRECTORY)
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            acquired.set()
            release.wait(timeout=30.0)
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)

        holder_thread = threading.Thread(target=holder)
        holder_thread.start()
        assert acquired.wait(5.0)
        loads = _counting_full_loads(monkeypatch)
        result = {}

        def start():
            owner_c = pin.SourceOnlyPinOwner()
            try:
                _hist_start(owner_c, da, root_a, contended)
                result["owner"] = owner_c
            except BaseException as exc:
                result["error"] = exc

        start_thread = threading.Thread(target=start)
        start_thread.start()
        # The shared lifetime target lock is blocked on the
        # exclusive lifetime lock; the holder then releases it for
        # the rest of the start.
        time.sleep(0.5)
        release.set()
        start_thread.join(timeout=30.0)
        assert not start_thread.is_alive()
        assert "error" not in result
        holder_thread.join(timeout=10.0)
        assert not holder_thread.is_alive()
        # The blocked shared start completed after the exclusive
        # lifetime released: the exact prior retained target is
        # held as the nominal source-only held value, with no
        # selection evidence, under the contended admission's
        # unchanged original end.
        owner_c = result["owner"]
        assert owner_c.state == "ACTIVE"
        assert type(owner_c.value) is pin.SourceOnlyPinData
        assert owner_c.value.pointer is None
        assert owner_c.value.snapshot_id == final_a
        assert owner_c.value.data.snapshot_id == final_a
        assert owner_c.value.data == data_a
        assert owner_c.value.end == contended.authorization._end
        assert owner_c.op.end == contended.authorization._end
        assert loads["full"] == 2
        # The private historical held revalidation preserves the
        # one original end and performs no full load.
        assert owner_c.check() == owner_c.value
        assert owner_c.op.end == contended.authorization._end
        assert loads["full"] == 2
        owner_c.close()
        assert owner_c.state == "CLOSED"
        assert owner_a.state == "CLOSED"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_detached_on_disk_identity_refuses_after_first_load(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    after_admission = dict(counts)
    try:
        # The synthetic detached on-disk identity: the actual
        # shared target lock and the first full load all complete,
        # and the retained snapshot directory is renamed away
        # under the same open target descriptor immediately after
        # the first full load returns.
        real_load = pin.SourceOnlyPinOwner._load
        detached = {"done": False}

        def detaching_load(self, snapshot_id):
            data = real_load(self, snapshot_id)
            if not detached["done"]:
                detached["done"] = True
                os.rename(
                    str(root_a / "snapshots" / final_a[7:]),
                    str(root_a / "snapshots" / (final_a[7:] + ".detached")),
                )
            return data

        monkeypatch.setattr(pin.SourceOnlyPinOwner, "_load", detaching_load)
        loads = _counting_full_loads(monkeypatch)
        reads = _read_trace(w, monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        with pytest.raises(pin.PinError):
            _hist_start(owner_h, da, root_a, admission)
        # The shared target lock, the first genuine recheck and
        # the first full load all ran; the descriptor association
        # then observed the detached on-disk identity and refused
        # before the repeated exact full validation.
        assert counts == {
            **after_admission,
            "read_selection": after_admission["read_selection"] + 1,
        }
        assert loads["full"] == 1
        assert reads == legacy_reads[:2]
        assert all(
            revision_id == da["revision"].revision_id
            for revision_id, _ in reads
        )
        assert owner_h.state == "CLOSED"
        # No usable result was released: the held revalidation
        # refuses on the closed state machine.
        with pytest.raises(pin.PinError):
            owner_h.check()
        # The target descriptor closed on the exit ...
        with pytest.raises(OSError):
            os.fstat(owner_h.target)
        # ... the refusal was not an observed selection change ...
        assert admission.authorization._invalid is False
        # ... the retained target is restored ...
        os.rename(
            str(root_a / "snapshots" / (final_a[7:] + ".detached")),
            str(root_a / "snapshots" / final_a[7:]),
        )
        # ... and directory and lock ownership closed on the
        # exit: the exclusive namespace description is free again
        # and the current selection reads back cleanly.
        fd = os.open(str(root_a / "snapshots"), os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)
        assert readback(db, root_a,
                        owners=_owners(db)).pointer.snapshot_id == final_b
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_late_completed_work_releases_no_active_result(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    end = admission.authorization._end
    try:
        reads = _read_trace(w, monkeypatch)
        loads = _counting_full_loads(monkeypatch)
        # The synthetic clock crosses the fixed end only after the
        # final genuine recheck observation has itself completed:
        # the trigger sits inside the real sixth selected reread -
        # the third bounded genuine recheck of the pin start - and
        # fires only after that real read returns, so the crossing
        # directly observes the completion of the final
        # observation instead of counting clock calls.
        state = {"jumped": False}
        jump_to = end + 0.005
        real_read = capture.PolicyCaptureReader.read_selection.__get__(
            reader, type(reader))

        def triggering_read(*args, **kwargs):
            counts["read_selection"] += 1
            value = real_read(*args, **kwargs)
            if counts["read_selection"] >= 6:
                state["jumped"] = True
            return value

        monkeypatch.setattr(reader, "read_selection", triggering_read)
        real_clock = time.monotonic

        def crossed_clock():
            now = real_clock()
            if state["jumped"]:
                return max(now, jump_to)
            return now

        owner_h = pin.SourceOnlyPinOwner()
        with monkeypatch.context() as point:
            point.setattr(time, "monotonic", crossed_clock)
            with pytest.raises(pin.PinError):
                _hist_start(owner_h, da, root_a, admission)
        # The genuine completed work: both actual full loads and
        # the final recheck's real selected reread finished, and
        # only then did the clock cross the fixed end - the late
        # usable success was refused at the final handoff
        # observation, with no active result and the working
        # operation's end unchanged.
        assert loads["full"] == 2
        assert state["jumped"]
        assert reads == legacy_reads
        assert counts == {
            "capture": 2,
            "read_selection": 6,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        assert owner_h.state == "CLOSED"
        # No usable result was released: the state machine is
        # closed, not active, and the held revalidation refuses.
        with pytest.raises(pin.PinError):
            owner_h.check()
        assert owner_h.op.end == end
        assert owner_h.op.end == admission.authorization._end
        # The late completion latched the authority; a later
        # recheck refuses without any further reader call.
        assert admission.authorization._invalid is True
        assert admission.authorization.recheck(deadline_ms=30000) is False
        assert counts == {
            "capture": 2,
            "read_selection": 6,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"
