"""Borrowed historical source span read witnesses from the exact
factory-owned pre-acquisition source span admission (objective 014,
PAR-014-HISTORICAL-SOURCE-OPEN-HELD-A).

The one private borrowed historical original opener
(``private_online_source_read.read_historical_source_span_held``)
composes the existing original opener's verified selector, scope,
revision, retained catalog and row admission and the actual original
excerpt for the already established ``SourceSpanAdmission`` over the
nominal active source-only owner, keeping the already owned single
source-only policy admission and its original absolute end: the
focused witnesses reuse the reviewed source-only pin setup of
``test_private_online_historical_source_pin`` directly (the actual
former selected enriched snapshot after the selection advances, the
real verified original-backed server registration and the genuine
fresh source-only current policy) and count the historical catalog
entry's two held revalidations, the reborrowed bound authorization
confirmation and the final release observation separately: the
previously registered literal span over the actual former selected
enriched snapshot releases the verified literal excerpt bytes and the
full canonical span metadata, bound field-for-field to the same
validated selector over the old immutable revision; a mismatched held
admission or row refuses at the exact original admission identity
against the owner's stored admission, a current withdrawal refuses at
the first genuine held revalidation, an elapsed end refuses before
any work, and a late completed work - the synthetic clock crossing
the fixed end only after the final release observation has itself
completed - releases no usable span; a close or a replacement
between borrows refuses under the reborrows guard before any original
work, a non-Exception interruption object propagates by identity with
the guard released, and the borrowed owner stays active in every
witness, released by its caller.  The already owned selected-source
entry also checks the original end immediately after its genuine
final policy observation and before returning the staged span, as the
exact h evidence's clock fixture reaching that deadline in the gap
after the observation and after the actual pin close proves.
This order borrows an active source-only owner: the caller's original
ownership, state and held revalidation are preserved by every
witness, and the enclosing route, retained-address dispatch, public
output and service activity remain separately scoped.
All synthetic and offline: no representative measurement, deployed
service, GPU, precision or installed-service qualification is
established.  Baseline NOT_RUN. DHA NONE.
"""

import dataclasses
import time
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_private_citation_source import (  # noqa: E402
    DOC_ID,
    _digest,
    _forbidden_session,
    _owners,
    _policy_scope_digest,
    _publish_selection,
    cited_world,  # noqa: F401
)
from test_private_online_historical_source_pin import (  # noqa: E402
    _admitted_setup as _hist_admitted_setup,
    _counting_full_loads,
    _hist_start,
)
from test_private_online_fresh_source_owner import (  # noqa: E402
    _counting_closes,
    _owned_span,
)
from test_private_online_source_span_pin import (  # noqa: E402
    _admitted_setup,
)
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    readback,
)
from test_raw_snapshot_directory_composition import (  # noqa: F402
    restore_owned_directories,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    private_policy_capture as capture,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_read as psr,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)


def _refused(result):
    # One fixed content-free refusal of the bounded source span
    # read: no source bytes and no partial result.
    assert type(result) is psr.SourceSpanRefused
    assert result.kind == psr.KIND_REFUSED
    assert result.reason == psr.REASON_REFUSED
    assert dataclasses.asdict(result) == {
        "kind": psr.KIND_REFUSED, "reason": psr.REASON_REFUSED}
    return result


def test_historical_source_span_releases_exact_retained_span(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _hist_admitted_setup(w, tmp_path, monkeypatch)
    end = admission.authorization._end
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        envelope = owner_h.value
        after_start = dict(counts)
        reads_before = reads[:]
        size = len(w["raw"])
        # The exact factory-owned admission: the registered literal
        # span over the actual former selected enriched snapshot,
        # after the selection advances, bound to the one actual
        # fresh source-only authorization.
        selector = pack._registry.pack.selectors[0]
        assert admission.selector is selector
        assert admission.snapshot_id == final_a
        assert admission.catalog_id == excerpt.catalog_id
        assert admission.chunk_id == binding.chunk_id
        assert admission.representation_id == binding.representation_id
        # The old immutable revision and the exact original byte
        # range, over the same borrowed capture.
        span = psr.read_historical_source_span_held(
            admission, da["store"], da["derived"], str(root_a), owner_h)
        # The verified literal excerpt bytes: the native block text
        # slice, a verbatim substring of the original file bytes,
        # distinct from the enriched render stored on the same row.
        expected = da["block"].text[selector.start:selector.end].encode(
            "utf-8")
        assert span.span_bytes == expected
        assert span.span_bytes in w["raw"]
        # All the actual release rechecks counted separately: the
        # two held revalidations of the historical catalog entry,
        # the bound authorization confirmation under the reborrows
        # guard and the final release observation - no new current
        # authorization cycle.
        assert counts == {
            "capture": 2,
            "read_selection": after_start["read_selection"] + 4,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        # The one explicit verified original read: the exact-size
        # read of the declared revision only; the historical catalog
        # materialization performs its own bounded protected verified
        # read of the same declared revision, and no other revision
        # is read.
        assert reads == reads_before + [
            (da["revision"].revision_id, 2000000),
            (da["revision"].revision_id, size),
        ]
        # No protected full load runs for the historical catalog
        # materialization.
        assert loads["full"] == 2
        # The full canonical span metadata, bound field-for-field to
        # the same validated selector over the actual historical
        # snapshot.
        source = catalog.load_historical_source_catalog(
            owner_h, da["store"], da["derived"], str(root_a))
        row = source.rows[da["ordinal"]]
        assert row.rendered_bytes != span.span_bytes
        assert (
            span.document_id,
            span.snapshot_id,
            span.revision_id,
            span.block_id,
            span.start,
            span.end,
            span.block_chars,
            span.anchor,
        ) == (
            DOC_ID,
            final_a,
            da["revision"].revision_id,
            da["block"].block_id,
            selector.start,
            selector.end,
            len(da["block"].text),
            da["block"].anchor,
        )
        assert span.character_count == selector.end - selector.start
        assert span.extraction_id == da["extraction_id"]
        assert (
            span.text_sha256 == _digest(expected)
            and span.scope_sha256 == da["scope_sha256"]
            == _digest(row.scope_bytes)
            and span.scope_digest == _policy_scope_digest(da["scope"])
            and span.source_sha256 == _digest(w["raw"])
        )
        assert (span.authorization_status, span.qualification) == (
            "SUPPLIED_POLICY_MATCH_ONLY", "NOT_QUALIFIED")
        # The borrowed owner stays active, released by its caller:
        # the held value, the original end and the factory-owned
        # source authority are unchanged and still usable under the
        # same one original end by one genuine selected reread only.
        assert owner_h.state == "ACTIVE"
        assert owner_h.value is envelope
        assert owner_h.value.end == end
        assert owner_h.op.end == end
        assert owner_h.check() == owner_h.value
        authorization = admission.authorization
        assert authorization._invalid is False
        assert authorization._end == end
        assert counts == {
            "capture": 2,
            "read_selection": after_start["read_selection"] + 7,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        # No public route or original-span publication: the current
        # selection is still the actual advance, unchanged.
        assert readback(
            db, root_a, owners=_owners(db)).pointer == advanced.pointer
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_mismatched_held_admission_or_row_releases_no_usable_bytes(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _hist_admitted_setup(w, tmp_path, monkeypatch)
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        envelope = owner_h.value
        after_start = dict(counts)
        reads_before = reads[:]
        # The synthetic tampered admission: the genuine factory-
        # owned authorization and registered identifiers, with only
        # the named retained context detached.
        def tampered(catalog_id=admission.catalog_id,
                     chunk_id=admission.chunk_id):
            result = object.__new__(psr.SourceSpanAdmission)
            object.__setattr__(result, "selector", admission.selector)
            object.__setattr__(result, "snapshot_id",
                               admission.snapshot_id)
            object.__setattr__(result, "catalog_id", catalog_id)
            object.__setattr__(result, "chunk_id", chunk_id)
            object.__setattr__(result, "representation_id",
                               admission.representation_id)
            object.__setattr__(result, "authorization",
                               admission.authorization)
            return result

        # The retained catalog identity detached from the registered
        # context.
        before = len(reads)
        result = psr.read_historical_source_span_held(
            tampered(catalog_id="sha256:" + "0" * 64),
            da["store"], da["derived"], str(root_a), owner_h)
        _refused(result)
        # The refusal is the exact original admission identity
        # against the owner's stored admission: zero new original
        # reads, zero catalog materialization, zero recheck rereads
        # and no usable output.
        assert counts == after_start
        assert reads[before:] == []
        assert loads["full"] == 2
        assert admission.authorization._invalid is False
        # A second tampered admission: the genuine retained catalog,
        # but the verified chunk identifier detached from every
        # retained row of the registered catalog.
        result = psr.read_historical_source_span_held(
            tampered(chunk_id="sha256:" + "1" * 64),
            da["store"], da["derived"], str(root_a), owner_h)
        _refused(result)
        # The same identity refusal: still zero recheck rereads,
        # still no original read, still not latched.
        assert counts == after_start
        assert reads == reads_before
        assert owner_h.state == "ACTIVE"
        assert owner_h.value is envelope
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_current_withdrawal_refuses_before_work(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _hist_admitted_setup(w, tmp_path, monkeypatch)
    end = admission.authorization._end
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        after_start = dict(counts)
        reads_before = reads[:]
        # The current selection changes under the original reader's
        # trusted root: the next generation of the selection record
        # over the same installed policy, so the captured selection
        # bytes no longer match - after the source-only capture and
        # before any historical read work.
        _publish_selection(root, 2, payload)
        result = psr.read_historical_source_span_held(
            admission, da["store"], da["derived"], str(root_a), owner_h)
        _refused(result)
        # The first genuine held revalidation of the historical
        # catalog entry observed the changed selection and latched
        # the factory-owned authority: one reread only, no protected
        # materialization, no original read and no usable bytes.
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 1,
        }
        assert reads == reads_before
        assert loads["full"] == 2
        assert admission.authorization._invalid is True
        assert admission.authorization.recheck(deadline_ms=30000) is False
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 1,
        }
        # The owner stays active with the held value intact,
        # released by its caller.
        assert owner_h.state == "ACTIVE"
        assert owner_h.value.end == end
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_elapsed_end_before_work_releases_no_usable_span(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _hist_admitted_setup(w, tmp_path, monkeypatch)
    end = admission.authorization._end
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        after_start = dict(counts)
        reads_before = reads[:]
        with monkeypatch.context() as point:
            # The synthetic clock crosses the preserved original end
            # before any historical read work.
            point.setattr(time, "monotonic", lambda: end + 0.005)
            result = psr.read_historical_source_span_held(
                admission, da["store"], da["derived"], str(root_a),
                owner_h)
        _refused(result)
        # The elapsed original end was refused before any protected
        # work: no catalog materialization, no original read and no
        # observation.
        assert loads["full"] == 2
        assert reads == reads_before
        assert counts == after_start
        # The refusal is not an observed selection change: the
        # factory-owned authority is not latched and still rechecks
        # under the restored clock with one genuine selected reread
        # only, and the owner stays active.
        assert admission.authorization._invalid is False
        assert owner_h.state == "ACTIVE"
        assert owner_h.check() == owner_h.value
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 1,
        }
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_late_completed_work_releases_no_usable_span(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _hist_admitted_setup(w, tmp_path, monkeypatch)
    end = admission.authorization._end
    size = len(w["raw"])
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        reads_before = reads[:]
        # The synthetic clock crosses the fixed end only after the
        # final release observation has itself completed: the
        # trigger sits inside the real tenth selected reread - the
        # usable release recheck of the historical read - and fires
        # only after that real read returns, so the crossing directly
        # observes the completion of the final observation instead
        # of counting clock calls.
        state = {"jumped": False}
        jump_to = end + 0.005
        real_read = capture.PolicyCaptureReader.read_selection.__get__(
            reader, type(reader))

        def triggering_read(*args, **kwargs):
            counts["read_selection"] += 1
            value = real_read(*args, **kwargs)
            if counts["read_selection"] >= 10:
                state["jumped"] = True
            return value

        monkeypatch.setattr(reader, "read_selection", triggering_read)
        real_clock = time.monotonic

        def crossed_clock():
            now = real_clock()
            if state["jumped"]:
                return max(now, jump_to)
            return now

        with monkeypatch.context() as point:
            point.setattr(time, "monotonic", crossed_clock)
            result = psr.read_historical_source_span_held(
                admission, da["store"], da["derived"], str(root_a),
                owner_h)
        assert type(result) is psr.SourceSpanRefused
        assert result.kind == psr.KIND_REFUSED
        assert result.reason == psr.REASON_REFUSED
        # The genuine completed work: the historical catalog
        # materialization and the one explicit verified original
        # read finished, and only then did the clock cross the fixed
        # end - the late usable success was refused at the usable
        # release observation, with no usable span and no protected
        # full load beyond the capture's own.
        assert state["jumped"]
        assert loads["full"] == 2
        assert reads == reads_before + [
            (da["revision"].revision_id, 2000000),
            (da["revision"].revision_id, size),
        ]
        assert counts == {
            "capture": 2,
            "read_selection": 10,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        # The late completion latched the authority; a later recheck
        # refuses without any further reader call.
        assert admission.authorization._invalid is True
        assert admission.authorization.recheck(deadline_ms=30000) is False
        assert counts == {
            "capture": 2,
            "read_selection": 10,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        assert owner_h.state == "ACTIVE"
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_closed_between_borrows_refuses(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _hist_admitted_setup(w, tmp_path, monkeypatch)
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        after_start = dict(counts)
        reads_before = reads[:]
        # The bounded close between borrows: the historical catalog
        # entry completes its own guarded borrow, and the owner is
        # closed while the original opener reborrows.
        real_load = catalog.load_historical_source_catalog

        def closing_load(*args, **kwargs):
            result = real_load(*args, **kwargs)
            owner_h.close()
            return result

        with monkeypatch.context() as point:
            point.setattr(
                catalog, "load_historical_source_catalog", closing_load)
            result = psr.read_historical_source_span_held(
                admission, da["store"], da["derived"], str(root_a),
                owner_h)
        _refused(result)
        # The refusal is the close at the reborrow: the catalog
        # entry completed its two genuine held revalidations and its
        # bounded protected verified read, and the original opener
        # refused under the reborrows guard before any original work
        # - no bound authorization observation, no explicit
        # verified original read and no usable bytes.
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 2,
        }
        assert reads == reads_before + [
            (da["revision"].revision_id, 2000000)
        ]
        assert loads["full"] == 2
        # The guard is free again, and the factory-owned authority
        # is not latched.
        assert owner_h.state == "CLOSED"
        assert owner_h.guard.acquire(blocking=False)
        owner_h.guard.release()
        assert admission.authorization._invalid is False
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_replaced_admission_between_borrows_refuses(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _hist_admitted_setup(w, tmp_path, monkeypatch)
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        after_start = dict(counts)
        reads_before = reads[:]
        # The synthetic replacement: a distinct factory-shaped
        # admission object carrying the same registered context,
        # substituted while the original opener reborrows.
        replacement = object.__new__(psr.SourceSpanAdmission)
        object.__setattr__(replacement, "selector", admission.selector)
        object.__setattr__(replacement, "snapshot_id",
                           admission.snapshot_id)
        object.__setattr__(replacement, "catalog_id", admission.catalog_id)
        object.__setattr__(replacement, "chunk_id", admission.chunk_id)
        object.__setattr__(replacement, "representation_id",
                           admission.representation_id)
        object.__setattr__(replacement, "authorization",
                           admission.authorization)
        real_load = catalog.load_historical_source_catalog

        def replacing_load(*args, **kwargs):
            result = real_load(*args, **kwargs)
            owner_h.source_admission = replacement
            return result

        with monkeypatch.context() as point:
            point.setattr(
                catalog, "load_historical_source_catalog",
                replacing_load)
            result = psr.read_historical_source_span_held(
                admission, da["store"], da["derived"], str(root_a),
                owner_h)
        _refused(result)
        # The refusal is the original admission identity at the
        # reborrow: the catalog entry completed its two genuine held
        # revalidations under the original admission and its bounded
        # protected verified read, and the original opener refused
        # before any original work - no bound authorization
        # observation, no explicit verified original read and no
        # usable bytes.
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 2,
        }
        assert reads == reads_before + [
            (da["revision"].revision_id, 2000000)
        ]
        assert loads["full"] == 2
        assert owner_h.source_admission is replacement
        # The original registered context still revalidates the
        # held value under the original authority, with one genuine
        # selected reread only.
        owner_h.source_admission = admission
        assert owner_h.check() == owner_h.value
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 3,
        }
        assert admission.authorization._invalid is False
        assert owner_h.state == "ACTIVE"
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_non_exception_interruption_propagates_by_identity(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _hist_admitted_setup(w, tmp_path, monkeypatch)
    try:
        loads = _counting_full_loads(monkeypatch)
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        after_start = dict(counts)
        reads_before = reads[:]
        marker = KeyboardInterrupt()

        def interrupt(*args, **kwargs):
            raise marker

        monkeypatch.setattr(reader, "read_selection", interrupt)
        with pytest.raises(KeyboardInterrupt) as excinfo:
            psr.read_historical_source_span_held(
                admission, da["store"], da["derived"], str(root_a),
                owner_h)
        # The non-Exception interruption object propagates by
        # identity, unconverted to the fixed refusal.
        assert excinfo.value is marker
        # The interrupted recheck made no observation: no reread, no
        # original read and no latch, the guard is free again, and
        # the borrowed owner stays active.
        assert counts == after_start
        assert loads["full"] == 2
        assert reads == reads_before
        assert admission.authorization._invalid is False
        assert owner_h.state == "ACTIVE"
        assert owner_h.guard.acquire(blocking=False)
        owner_h.guard.release()
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_selected_owner_checks_end_after_the_terminal_observation(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    try:
        # The exact h evidence's clock fixture: the original end is
        # reached only after the genuine terminal policy observation
        # has itself completed and after the actual pin close, in
        # the gap before the staged span is released.
        end = time.monotonic() + 20.0
        closes = _counting_closes(monkeypatch)
        authorization = type(admission.authorization)
        genuine_recheck = authorization.recheck
        completed = []
        actual_clock = time.monotonic

        def observed_recheck(self, *, deadline_ms):
            current = genuine_recheck(self, deadline_ms=deadline_ms)
            if closes and current is True:
                completed.append(self._end)
            return current

        monkeypatch.setattr(authorization, "recheck", observed_recheck)
        monkeypatch.setattr(psr, "time", SimpleNamespace(
            monotonic=lambda: end if completed else actual_clock()))
        result = _owned_span(
            w, da, root_a, owner, binding.span_id, reader, end=end)
        # The clock fixture reached the original end in the gap
        # after the observation and after the actual pin close: the
        # selected owner releases no usable span.
        assert completed == [end]
        assert [outcome for _, _, outcome in closes] == ["CLOSED"]
        _refused(result)
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_changed_stored_end_after_first_observation_refuses_before_original_work(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _hist_admitted_setup(w, tmp_path, monkeypatch)
    try:
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        envelope = owner_h.value
        after_start = dict(counts)
        reads_before = reads[:]
        end = admission.authorization._end
        authorization = type(admission.authorization)
        genuine_recheck = authorization.recheck
        observed = []

        def drifting_recheck(self, *, deadline_ms):
            observed.append(self._end)
            result = genuine_recheck(self, deadline_ms=deadline_ms)
            if len(observed) == 3:
                object.__setattr__(self, "_end", end + 1.0)
            return result

        monkeypatch.setattr(authorization, "recheck", drifting_recheck)
        # The source authority's stored end drifts immediately
        # after the first real observation of the reborrowed guard
        # - the genuine bound authorization recheck - and before
        # any verified original read.
        result = psr.read_historical_source_span_held(
            admission, da["store"], da["derived"], str(root_a), owner_h)
        _refused(result)
        # The drift is proven at the third genuine observation
        # only: the two held catalog revalidations and the genuine
        # bound authorization recheck of the reborrowed guard.
        assert observed == [end, end, end]
        assert admission.authorization._end == end + 1.0
        assert admission.authorization._invalid is False
        # The refusal is the exact bound context under the
        # reborrowed guard: no verified original read, no terminal
        # observation and no latch.
        assert reads == reads_before + [
            (da["revision"].revision_id, 2000000)]
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 3,
        }
        # The borrowed owner stays active, released by its caller,
        # and revalidates under the drifted stored end with one
        # genuine selected reread only.
        assert owner_h.state == "ACTIVE"
        assert owner_h.value is envelope
        assert owner_h.check() == owner_h.value
        assert observed == [end, end, end, end + 1.0]
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 4,
        }
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_changed_stored_end_at_terminal_completion_refuses_staged_span(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission, final_b, advanced,
        legacy_reads,
    ) = _hist_admitted_setup(w, tmp_path, monkeypatch)
    try:
        owner_h = pin.SourceOnlyPinOwner()
        _hist_start(owner_h, da, root_a, admission)
        assert owner_h.state == "ACTIVE"
        envelope = owner_h.value
        after_start = dict(counts)
        reads_before = reads[:]
        size = len(w["raw"])
        end = admission.authorization._end
        authorization = type(admission.authorization)
        genuine_recheck = authorization.recheck
        observed = []

        def drifting_recheck(self, *, deadline_ms):
            observed.append(self._end)
            result = genuine_recheck(self, deadline_ms=deadline_ms)
            if len(observed) == 4:
                object.__setattr__(self, "_end", end + 1.0)
            return result

        monkeypatch.setattr(authorization, "recheck", drifting_recheck)
        # The source authority's stored end drifts only after the
        # genuine terminal observation has itself completed under
        # the original stored end, at terminal completion.
        result = psr.read_historical_source_span_held(
            admission, da["store"], da["derived"], str(root_a), owner_h)
        _refused(result)
        # The terminal observation ran genuine under the original
        # stored end; the drift lands immediately after it.
        assert observed == [end, end, end, end]
        assert admission.authorization._end == end + 1.0
        assert admission.authorization._invalid is False
        # The terminal completed work: both genuine verified
        # original reads ran - the catalog materialization's and
        # the opener's exact-size read - before the refusal.
        assert reads == reads_before + [
            (da["revision"].revision_id, 2000000),
            (da["revision"].revision_id, size),
        ]
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 4,
        }
        # The borrowed owner stays active, released by its caller,
        # and revalidates under the drifted stored end with one
        # genuine selected reread only.
        assert owner_h.state == "ACTIVE"
        assert owner_h.value is envelope
        assert owner_h.check() == owner_h.value
        assert observed == [end, end, end, end, end + 1.0]
        assert counts == {
            **after_start,
            "read_selection": after_start["read_selection"] + 5,
        }
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_h.close()
        assert owner_h.state == "CLOSED"
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_selected_owner_refuses_a_changed_stored_end_at_terminal_completion(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    try:
        # The source authority's stored end drifts only after the
        # genuine terminal policy observation has itself completed
        # and after the actual pin close: the elapsed time against
        # the saved float still says within the original end, so
        # only the bound authorization's own stored end can refuse
        # the staged span.
        end = time.monotonic() + 20.0
        closes = _counting_closes(monkeypatch)
        authorization = type(admission.authorization)
        genuine_recheck = authorization.recheck
        drifted = []
        drifted_self = []

        def observed_recheck(self, *, deadline_ms):
            current = genuine_recheck(self, deadline_ms=deadline_ms)
            if closes and current is True:
                object.__setattr__(self, "_end", end + 1.0)
                drifted.append(self._end)
                drifted_self.append(self)
            return current

        monkeypatch.setattr(authorization, "recheck", observed_recheck)
        result = _owned_span(
            w, da, root_a, owner, binding.span_id, reader, end=end)
        # The drift landed after the genuine terminal observation
        # and the actual pin close, on the selected owner's own
        # fresh bound authorization: this entry owns its own
        # source-only admission, so the setup admission was never
        # its target, and the bound authorization keeps the changed
        # stored end and latches nothing with no usable span.
        assert drifted == [end + 1.0]
        assert len(drifted_self) == 1
        bound = drifted_self[0]
        assert bound is not admission.authorization
        assert bound._end == end + 1.0
        assert bound._invalid is False
        assert [outcome for _, _, outcome in closes] == ["CLOSED"]
        _refused(result)
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"
