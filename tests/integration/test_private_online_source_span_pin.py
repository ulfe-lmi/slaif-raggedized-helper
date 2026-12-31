"""Bounded owned enriched pin start witnesses from the exact factory-
owned pre-acquisition source span admission (objective 014,
PAR-014-SOURCE-SPAN-PIN-A).

The one private owned enriched pin start
(``raw_snapshot_pin.PinOwner._acquire_admitted_source_span``) takes
the exact factory-owned ``SourceSpanAdmission`` of
``private_online_source_read.admit_source_span`` over already
opened, approved stores: the admitted registered snapshot ID is the
expected immutable target, the trusted owner supplies the exact
selected generation, the stores and the existing bounded admitted
resource configuration, and the source admission supplies the one
original monotonic end.  The focused witnesses reuse the reviewed
retained source test setup of ``test_private_citation_source``
directly (the actual staged enriched worlds over the shared verified
blob, the trusted fixture policy and the reader counting) and the
registered address path of
``test_private_online_source_span_admission`` over it: the
authorized source-only admission starts the owned enriched pin with
the exact held pointer and data under the unchanged original end,
with the factory-owned source authority preserved for the next
owner to consume and the preserved owner state and cleanup; a
changed selected snapshot or generation before any nested full load
refuses at the locked comparison with zero load effects; a current
selection change at the owned recheck phase after the original
source admission refuses at the first genuine recheck reread and
latches the authority; and late completed work - the synthetic
clock crossing the fixed end only after the final genuine recheck
observation has itself completed - releases no active result.  The
route performs no source excerpt release, no transport and no new
current authorization cycle, and its only original I/O is the
bounded verified original read of the two protected full loads,
exactly the legacy enriched route's read profile over the same
selected snapshot; the current legacy raw and enriched pin behavior
is unchanged.
All synthetic and offline: the owned 127.0.0.1 loopback, the cached
synthetic native fixture and the existing retained original test
setup are the only execution; no canonical, live, supplied-policy or
service resource is touched and no production hook is added.
Baseline NOT_RUN. DHA NONE.
"""

import time
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_private_citation_source import (  # noqa: E402
    CORPORA,
    DOC_ID,
    LABELS,
    PRINCIPAL_ID,
    SUPPLIED,
    _acquire,
    _after_cycle,
    _documents,
    _forbidden_session,
    _install_policy_world,
    _owners,
    _policy_scope_digest,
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
    citation_registry,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_citation_source as pcs,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_capture as capture,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_read as psr,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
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


def _span_start(owner, d, root, admission, generation=1):
    # The one private owned enriched pin start: the trusted owner
    # supplies the exact selected generation, the stores and the
    # existing bounded admitted resource configuration of the
    # enriched route; the admission supplies the target and the end.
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
    # The locked synthetic setup shared by every witness: one actual
    # staged enriched world under its own root, the trusted fixture
    # policy admitting both revisions, and the first owned enriched
    # pin over the same selected snapshot.
    da, db = w["worlds"]
    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
    )
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    return da, db, root_a, final_a, root, payload, reader, counts, owner_a


def _admitted_setup(w, tmp_path, monkeypatch):
    # The shared prefix of every witness: the genuine authorized
    # pre-acquisition source span admission over the registered
    # address, with the exact reader effects proven.
    da, db, root_a, final_a, root, payload, reader, counts, owner_a = _world_setup(
        w, tmp_path, monkeypatch)
    excerpt, pack, owner, binding = _registered_address(
        w, da, root_a, final_a, owner_a, reader)
    assert counts == _cycles(1)
    reads = _read_trace(w, monkeypatch)
    expected = _after_cycle(counts)
    admission = psr.admit_source_span(
        owner, binding.revision_id, binding.span_id, reader,
        SUPPLIED, end=time.monotonic() + 20.0)
    _admitted(admission)
    assert counts == expected
    return (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    )


def test_authorized_source_only_admission_starts_owned_enriched_pin(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    end = admission.authorization._end
    try:
        # The exact factory-owned immutable result: the registered
        # context consistent with the fresh source-only authority.
        selector = pack._registry.pack.selectors[0]
        assert admission.selector is selector
        assert admission.snapshot_id == final_a
        assert admission.catalog_id == excerpt.catalog_id
        assert admission.chunk_id == binding.chunk_id
        assert admission.representation_id == binding.representation_id
        authorization = admission.authorization
        assert authorization.document_id == DOC_ID
        assert authorization.revision_id == da["revision"].revision_id
        assert authorization.scope_bytes == pcs._scope_bytes(selector.scope)
        assert authorization.scope_digest == _policy_scope_digest(da["scope"])
        assert authorization.operations == ("sources:read",)
        assert authorization.principal_id == PRINCIPAL_ID
        # The one private owned enriched pin start from the exact
        # admission: the second, separate owner over the same
        # selected snapshot, under the admission's one original end.
        # The reviewed legacy enriched route's bounded verified
        # original reads over the same selected snapshot: the exact
        # profile the new route must match, on the loaded revision
        # only.
        before_x = len(reads)
        owner_x = _acquire(da, root_a, final_a, [v2.POLICY])
        legacy_reads = reads[before_x:]
        assert len(legacy_reads) == 4
        assert all(
            revision_id == da["revision"].revision_id
            for revision_id, _ in legacy_reads
        )
        owner_x.close()
        assert owner_x.state == "CLOSED"
        owner2 = pin.PinOwner()
        _span_start(owner2, da, root_a, admission, generation=1)
        # The three bounded genuine rechecks of the same source
        # authorization under the unchanged original end - after the
        # locked pointer comparison and before the first full load,
        # before the second full load, and at the final handoff -
        # add selected rereads only: no new current authorization
        # cycle.
        assert counts == {
            "capture": 2,
            "read_selection": 6,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        # The exact held pointer and data, equal to the first
        # owner's held result over the same selected snapshot.
        assert owner2.state == "ACTIVE"
        assert owner2.value.pointer.snapshot_id == final_a
        assert owner2.value.pointer.generation == 1
        assert owner2.value.pointer == owner_a.value.pointer
        assert owner2.value.data.snapshot_id == final_a
        assert owner2.value.data == owner_a.value.data
        # The one original monotonic end, unchanged and fixed on the
        # working operation: no re-derived relative deadline.
        assert owner2.op.end == end
        assert owner2.op.end == authorization._end
        # The two genuine protected full loads perform exactly the
        # same bounded verified original reads as the legacy route
        # and no other original I/O: the pin start performs no
        # source excerpt release beyond the protected loads.
        assert reads == legacy_reads * 2
        # The factory-owned source authority is preserved for the
        # next owner to consume: not latched and still usable under
        # the same one end, by one genuine selected reread only.
        assert authorization._invalid is False
        assert authorization.recheck(deadline_ms=30000) is True
        assert counts == {
            "capture": 2,
            "read_selection": 7,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        assert owner_a.state == "ACTIVE"
        # The preserved owner state and cleanup: the held
        # revalidation still serves the same validated data, and the
        # close releases the state machine exactly.
        assert owner2.check() == owner2.value
        owner2.close()
        assert owner2.state == "CLOSED"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_changed_selected_snapshot_or_generation_refuses_before_nested_full_load(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    after_admission = dict(counts)
    try:
        current = readback(da, root_a, owners=_owners(da))
        assert (current.pointer.generation, current.pointer.snapshot_id) == (
            1, final_a)
        # The current selection advances its own generation under
        # the real shared selection lock, after the original source
        # admission and before any pin work.
        advanced = select(
            da, root_a, final_a, current.pointer.pointer_bytes,
            owners=_owners(da))
        assert (advanced.pointer.generation, advanced.pointer.snapshot_id) == (
            2, final_a)
        loads = _counting_full_loads(monkeypatch)
        # Only the refused pin's own work is traced and counted from
        # here on: the selection writer's genuine candidate
        # validation is not the pin start's.
        reads = _read_trace(w, monkeypatch)
        owner2 = pin.PinOwner()
        with pytest.raises(pin.PinError):
            _span_start(owner2, da, root_a, admission, generation=1)
        # The exact selected-pointer comparison under the shared
        # selection lock refused the changed generation before any
        # nested full load, before the first observation and before
        # any target open: no load, no recheck reread, no original
        # read, no usable owner.
        assert loads["full"] == 0
        assert counts == after_admission
        assert reads == []
        assert owner2.state == "CLOSED"
        assert owner2.value is None
        assert owner2.target is None
        assert owner_a.state == "ACTIVE"
        # A different current snapshot beside the admitted one
        # refuses the same way, with the same zero load effects.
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
        final_b_a = final_id_of(staged_b.core_bytes)
        published_b = publish(
            db, root_a, staged_b.core_bytes, staged_b.files,
            owners=_owners(db))
        assert published_b.created and published_b.snapshot_id == final_b_a
        advanced_b = select(
            db, root_a, final_b_a, advanced.pointer.pointer_bytes,
            owners=_owners(db))
        assert (advanced_b.pointer.generation, advanced_b.pointer.snapshot_id) == (
            3, final_b_a)
        loads["full"] = 0
        reads = _read_trace(w, monkeypatch)
        owner3 = pin.PinOwner()
        with pytest.raises(pin.PinError):
            _span_start(owner3, da, root_a, admission, generation=1)
        assert loads["full"] == 0
        assert counts == after_admission
        assert reads == []
        assert owner3.state == "CLOSED"
        assert owner3.value is None
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_current_change_at_owned_recheck_refuses_and_latches_authority(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    after_admission = dict(counts)
    try:
        # The current selection changes under the original reader's
        # trusted root: the next generation of the selection record
        # over the same installed policy, so the captured selection
        # bytes no longer match - after the original source
        # admission and before any pin work.
        _publish_selection(root, 2, payload)
        loads = _counting_full_loads(monkeypatch)
        owner2 = pin.PinOwner()
        with pytest.raises(pin.PinError):
            _span_start(owner2, da, root_a, admission, generation=1)
        # The genuine shared selection lock and the exact
        # selected-pointer comparison passed - the current pointer
        # is unchanged - and the first bounded genuine recheck of
        # the same source authorization then observed the changed
        # selection and refused there: one reread only, no nested
        # full load, no original read, no usable owner and no new
        # current authorization cycle.
        assert counts == {
            **after_admission,
            "read_selection": after_admission["read_selection"] + 1,
        }
        assert loads["full"] == 0
        assert reads == []
        assert owner2.state == "CLOSED"
        assert owner2.value is None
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


def test_late_completed_work_releases_no_active_result(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (da, db, root_a, final_a, root, payload, reader, counts, owner_a,
     excerpt, pack, owner, binding, reads, admission) = _admitted_setup(
        w, tmp_path, monkeypatch)
    end = admission.authorization._end
    try:
        # The reviewed legacy enriched route's bounded verified
        # original reads over the same selected snapshot: the exact
        # profile of one protected acquisition, on the loaded
        # revision only.
        before_x = len(reads)
        owner_x = _acquire(da, root_a, final_a, [v2.POLICY])
        legacy_reads = reads[before_x:]
        assert len(legacy_reads) == 4
        assert all(
            revision_id == da["revision"].revision_id
            for revision_id, _ in legacy_reads
        )
        owner_x.close()
        assert owner_x.state == "CLOSED"
        loads = _counting_full_loads(monkeypatch)
        # The synthetic clock crosses the fixed end only after the
        # final genuine recheck observation has itself completed:
        # the trigger sits inside the real sixth selected reread -
        # the third bounded genuine recheck of the pin start - and
        # fires only after that real read returns, so the crossing
        # directly observes the completion of the final observation
        # instead of counting clock calls.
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

        owner2 = pin.PinOwner()
        with monkeypatch.context() as point:
            point.setattr(time, "monotonic", crossed_clock)
            with pytest.raises(pin.PinError):
                _span_start(owner2, da, root_a, admission, generation=1)
        # The genuine completed work: both actual full loads and the
        # final recheck's real selected reread finished, and only
        # then did the clock cross the fixed end - the late usable
        # success was refused at the final handoff observation, with
        # no active result and the working operation's end
        # unchanged.
        assert loads["full"] == 2
        assert state["jumped"]
        # The completed work's protected reads are exactly the
        # legacy route's read profile: both full loads finished
        # their genuine verified reads before the refusal.
        assert reads == legacy_reads * 2
        assert counts == {
            "capture": 2,
            "read_selection": 6,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        assert owner2.state == "CLOSED"
        # No usable result was released: the state machine is
        # closed, not active, and the held revalidation refuses.
        with pytest.raises(pin.PinError):
            owner2.check()
        assert owner2.op.end == end
        assert owner2.op.end == admission.authorization._end
        # The late completion latched the authority; a later recheck
        # refuses without any further reader call.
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


def test_tampered_selector_scope_refuses_before_any_pin_setup(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    after_admission = dict(counts)
    try:
        # The synthetic tampered admission: the genuine factory-
        # owned authorization and registered identifiers, but the
        # exact typed selector's canonical scope is a different
        # retained scope with the same document and revision, so
        # its fixed source scope serialization no longer equals
        # the authorization's own bound scope bytes.
        selector = pack._registry.pack.selectors[0]
        assert admission.selector is selector
        scope_x = p.Scope(
            schema_version=1,
            document_id=DOC_ID,
            revision_id=da["revision"].revision_id,
            corpus=CORPORA[0],
            version="9",
            labels=LABELS,
            processing_approved=True,
            redistribution_rights="allowed",
        )
        tampered = citation_registry.select_span(
            selector.document_id,
            selector.snapshot_id,
            selector.revision_id,
            selector.block_id,
            selector.extraction_id,
            selector.anchor,
            selector.start,
            selector.end,
            selector.block_length,
            selector.text_sha256,
            scope_x,
        )
        assert tampered.document_id == selector.document_id
        assert tampered.revision_id == selector.revision_id
        assert (
            pcs._scope_bytes(tampered.scope)
            != admission.authorization.scope_bytes)
        result = object.__new__(psr.SourceSpanAdmission)
        object.__setattr__(result, "selector", tampered)
        object.__setattr__(result, "snapshot_id", admission.snapshot_id)
        object.__setattr__(result, "catalog_id", admission.catalog_id)
        object.__setattr__(result, "chunk_id", admission.chunk_id)
        object.__setattr__(result, "representation_id",
                           admission.representation_id)
        object.__setattr__(result, "authorization", admission.authorization)
        # The exact typed selector and its canonical scope bytes
        # are validated before any namespace resource: the refusal
        # performs zero pin setup, zero full loads, zero
        # observations and releases no usable owner.
        loads = _counting_full_loads(monkeypatch)
        owner2 = pin.PinOwner()
        with pytest.raises(pin.PinError):
            _span_start(owner2, da, root_a, result, generation=1)
        assert loads["full"] == 0
        assert counts == after_admission
        assert reads == []
        assert owner2.state == "CLOSED"
        assert owner2.op is None
        assert owner2.value is None
        assert owner2.target is None
        # The genuine admission still starts a valid owner: the
        # exact held pointer, the three bounded genuine rechecks
        # and the unchanged original end.
        end = admission.authorization._end
        owner3 = pin.PinOwner()
        _span_start(owner3, da, root_a, admission, generation=1)
        assert owner3.state == "ACTIVE"
        assert owner3.value.pointer.snapshot_id == final_a
        assert owner3.value.pointer.generation == 1
        assert counts == {
            **after_admission,
            "read_selection": after_admission["read_selection"] + 3,
        }
        assert owner3.op.end == end
        assert owner3.op.end == admission.authorization._end
        owner3.close()
        assert owner3.state == "CLOSED"
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"
