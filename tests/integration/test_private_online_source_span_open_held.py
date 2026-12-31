"""Borrowed held-pin source span read witnesses from the exact
factory-owned pre-acquisition source span admission (objective 014,
PAR-014-SOURCE-SPAN-OPEN-HELD-A).

The one private borrowed held-pin entry
(``private_online_source_read.read_source_span_held``) composes the
existing original opener's verified selector, scope, revision,
retained catalog and row admission and the actual original excerpt
for the already established ``SourceSpanAdmission`` over an active
borrowed enriched pin, keeping the already owned single source-only
policy admission and its original absolute end: the focused
witnesses reuse the reviewed retained source test setup of
``test_private_citation_source`` and the registered admitted address
path of ``test_private_online_source_span_pin`` directly, and count
the initial current admission and all actual release rechecks
separately: the previously registered literal span over a genuine
held enriched snapshot and exact current source operation releases
the verified literal excerpt bytes and the full canonical span
metadata, with the four genuine bounded rechecks of the same
source-only authorization - before the held directory revalidation,
before the retained catalog materialization, before the original
excerpt work and at usable release - adding selected rereads only;
a same-content newer revision, a detached retained catalog or row
and a changed policy release no usable bytes; the unchanged direct
existing caller keeps its exact fresh behavior through the same
shared original opener logic; a non-Exception interruption object
propagates by identity with no usable span; and late completed work
- the synthetic clock crossing the fixed end only after the final
recheck observation has itself completed - releases no usable span.
This order borrows an active pin: the caller's original pin
ownership, state and held revalidation are preserved by every
witness.
All synthetic and offline: no representative measurement, deployed
service, GPU, precision or installed-service qualification is
established.  Baseline NOT_RUN. DHA NONE.
"""

import dataclasses
import time
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_private_citation_source import (  # noqa: E402
    DOC_ID,
    SUPPLIED,
    _acquire,
    _digest,
    _forbidden_session,
    _policy_scope_digest,
    _publish_selection,
    _stage,
    cited_world,  # noqa: F401
    v2,
)
from test_private_online_source_span_pin import (  # noqa: E402
    _admitted_setup,
)
from test_raw_snapshot_directory_composition import (  # noqa: F401
    restore_owned_directories,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_read as psr,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_capture as capture,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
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


def test_held_admission_releases_exact_retained_span(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    end = admission.authorization._end
    try:
        # The exact factory-owned admission: the registered literal
        # span over the genuine held enriched snapshot, bound to the
        # one actual fresh source-only authorization.
        selector = pack._registry.pack.selectors[0]
        assert admission.selector is selector
        assert admission.snapshot_id == final_a
        assert admission.catalog_id == excerpt.catalog_id
        assert admission.chunk_id == binding.chunk_id
        assert admission.representation_id == binding.representation_id
        # The initial current admission counted separately: the
        # exact reader effects of the setup's genuine cycles.
        assert counts == {
            "capture": 2,
            "read_selection": 3,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        held_a = owner_a.check()
        span = psr.read_source_span_held(
            admission, w["store"], w["derived"], str(root_a), owner_a)
        # All the actual release rechecks counted separately: the
        # four genuine bounded rechecks of the same source-only
        # authorization add selected rereads only - no new current
        # authorization cycle.
        assert counts == {
            "capture": 2,
            "read_selection": 7,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        # The verified literal excerpt bytes: the native block text
        # slice, a verbatim substring of the original file bytes,
        # distinct from the enriched render stored on the same row.
        expected = da["block"].text[selector.start:selector.end].encode(
            "utf-8")
        assert span.span_bytes == expected
        assert span.span_bytes in w["raw"]
        source = catalog.load_retained_enriched_catalog(
            owner_a, w["store"], w["derived"], str(root_a))
        row = source.rows[da["ordinal"]]
        assert row.rendered_bytes != span.span_bytes
        # The one explicit verified original read: the exact-size
        # read of the declared revision only; the held directory
        # revalidation and the retained catalog materialization
        # perform their bounded protected verified reads of the same
        # declared revision, and no other revision is read.
        size = len(w["raw"])
        assert [(rid, mb) for rid, mb in reads if mb == size] == [
            (da["revision"].revision_id, size)
        ]
        assert all(rid == da["revision"].revision_id for rid, _ in reads)
        # The full canonical span metadata, bound field-for-field to
        # the same validated selector over the actual held snapshot.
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
        # The original pin ownership and the already owned source-
        # only admission: unchanged, not latched and still usable
        # under the same one original end by one genuine selected
        # reread only.
        assert owner_a.state == "ACTIVE"
        assert owner_a.check() == held_a
        authorization = admission.authorization
        assert authorization._invalid is False
        assert authorization._end == end
        assert authorization.recheck(deadline_ms=30000) is True
        assert counts == {
            "capture": 2,
            "read_selection": 8,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_same_content_newer_revision_releases_no_usable_bytes(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    after_admission = dict(counts)
    try:
        # The permitted newer revision over the identical verified
        # blob, under its own actual retained snapshot and its own
        # active borrowed pin.
        root_b = tmp_path / "enriched-root-b"
        root_b.mkdir(mode=0o700)
        final_b = _stage(db, root_b)
        owner_b = _acquire(db, root_b, final_b, [v2.POLICY])
        # The borrowed pin's exact active in-memory snapshot context
        # is detached from the registered admission's snapshot.
        assert final_b != final_a
        assert owner_b.value.pointer.snapshot_id == final_b
        before = len(reads)
        result = psr.read_source_span_held(
            admission, w["store"], w["derived"], str(root_b), owner_b)
        _refused(result)
        # The refusal is at the exact active in-memory PinData
        # snapshot binding: zero new original reads, zero directory
        # or catalog revalidation, zero recheck rereads and no
        # usable output.
        assert counts == after_admission
        assert reads[before:] == []
        # Not latched; the original pin ownership is preserved.
        assert admission.authorization._invalid is False
        assert owner_a.state == "ACTIVE"
        assert owner_b.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        owner_b.close()
        assert owner_a.state == "CLOSED"
        assert owner_b.state == "CLOSED"


def test_detached_retained_catalog_or_row_releases_no_usable_bytes(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    after_admission = dict(counts)
    size = len(w["raw"])
    try:
        # The synthetic tampered admission: the genuine factory-
        # owned authorization and registered identifiers, with only
        # the named retained context detached.
        def tampered(catalog_id=admission.catalog_id,
                     chunk_id=admission.chunk_id):
            result = object.__new__(psr.SourceSpanAdmission)
            object.__setattr__(result, "selector", admission.selector)
            object.__setattr__(result, "snapshot_id", admission.snapshot_id)
            object.__setattr__(result, "catalog_id", catalog_id)
            object.__setattr__(result, "chunk_id", chunk_id)
            object.__setattr__(result, "representation_id",
                               admission.representation_id)
            object.__setattr__(result, "authorization",
                               admission.authorization)
            return result

        # The retained catalog identity detached from the held
        # snapshot's actual retained catalog.
        before = len(reads)
        result = psr.read_source_span_held(
            tampered(catalog_id="sha256:" + "0" * 64),
            w["store"], w["derived"], str(root_a), owner_a)
        _refused(result)
        # The two genuine rechecks before the held directory
        # revalidation and before the retained catalog
        # materialization ran, and the post-load catalog identity
        # check refused: no explicit verified excerpt read.
        assert counts == {
            **after_admission,
            "read_selection": after_admission["read_selection"] + 2,
        }
        assert all(
            rid == da["revision"].revision_id for rid, _ in reads[before:]
        )
        assert [(rid, mb) for rid, mb in reads[before:] if mb == size] == []
        assert admission.authorization._invalid is False
        # A second tampered admission: the genuine retained catalog,
        # but the verified chunk identifier detached from every
        # retained row of the held snapshot.
        before = len(reads)
        result = psr.read_source_span_held(
            tampered(chunk_id="sha256:" + "1" * 64),
            w["store"], w["derived"], str(root_a), owner_a)
        _refused(result)
        # Two further genuine rechecks, and the exact retained row
        # binding refused: still no explicit verified excerpt read,
        # still not latched.
        assert counts == {
            **after_admission,
            "read_selection": after_admission["read_selection"] + 4,
        }
        assert all(
            rid == da["revision"].revision_id for rid, _ in reads[before:]
        )
        assert [(rid, mb) for rid, mb in reads[before:] if mb == size] == []
        assert admission.authorization._invalid is False
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_changed_policy_release_releases_no_usable_bytes(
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
        # admission and before any held read work.
        _publish_selection(root, 2, payload)
        result = psr.read_source_span_held(
            admission, w["store"], w["derived"], str(root_a), owner_a)
        _refused(result)
        # The first held reobservation's genuine reread observed the
        # changed selection and refused there: one reread only, no
        # held directory revalidation, no retained catalog
        # materialization, no original read and no usable bytes.
        assert counts == {
            **after_admission,
            "read_selection": after_admission["read_selection"] + 1,
        }
        assert reads == []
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
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_unchanged_direct_existing_caller_keeps_exact_behavior(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    size = len(w["raw"])
    try:
        held_a = owner_a.check()
        span = psr.read_source_span(
            owner, binding.revision_id, binding.span_id,
            w["store"], w["derived"], str(root_a), owner_a, reader,
            SUPPLIED, end=time.monotonic() + 20.0)
        # The complete fresh excerpt cycle of the unchanged direct
        # entry: one genuine capture, the authorization's fresh
        # selected reread and the release recheck's reread, one
        # genuine sources:read-only match.
        assert counts == {
            "capture": 3,
            "read_selection": 5,
            "admit": 3,
            "match": 3,
            "match_operations": [("sources:read",)] * 3,
        }
        # The same verified literal excerpt bytes and full canonical
        # span metadata through the same shared original opener
        # logic.
        selector = admission.selector
        expected = da["block"].text[selector.start:selector.end].encode(
            "utf-8")
        assert span.span_bytes == expected
        assert span.span_bytes in w["raw"]
        source = catalog.load_retained_enriched_catalog(
            owner_a, w["store"], w["derived"], str(root_a))
        row = source.rows[da["ordinal"]]
        assert row.rendered_bytes != span.span_bytes
        assert [(rid, mb) for rid, mb in reads if mb == size] == [
            (da["revision"].revision_id, size)
        ]
        assert all(rid == da["revision"].revision_id for rid, _ in reads)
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
        assert owner_a.state == "ACTIVE"
        assert owner_a.check() == held_a
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_non_exception_interruption_propagates_by_identity(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    after_admission = dict(counts)
    marker = KeyboardInterrupt()
    try:
        def interrupt(*args, **kwargs):
            raise marker

        monkeypatch.setattr(reader, "read_selection", interrupt)
        with pytest.raises(KeyboardInterrupt) as excinfo:
            psr.read_source_span_held(
                admission, w["store"], w["derived"], str(root_a), owner_a)
        # The non-Exception interruption object propagates by
        # identity, unconverted to the fixed refusal.
        assert excinfo.value is marker
        # The interrupted recheck made no observation: no reread,
        # no original read and no latch, and the original pin
        # ownership is preserved.
        assert counts == after_admission
        assert reads == []
        assert admission.authorization._invalid is False
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_late_completed_work_releases_no_usable_span(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (da, db, root_a, final_a, root, payload, reader, counts, owner_a,
     excerpt, pack, owner, binding, reads, admission) = _admitted_setup(
        w, tmp_path, monkeypatch)
    end = admission.authorization._end
    size = len(w["raw"])
    try:
        # The synthetic clock crosses the fixed end only after the
        # final recheck observation has itself completed: the
        # trigger sits inside the real seventh selected reread -
        # the usable release recheck of the held read - and fires
        # only after that real read returns, so the crossing
        # directly observes the completion of the final observation
        # instead of counting clock calls.
        state = {"jumped": False}
        jump_to = end + 0.005
        real_read = capture.PolicyCaptureReader.read_selection.__get__(
            reader, type(reader))

        def triggering_read(*args, **kwargs):
            counts["read_selection"] += 1
            value = real_read(*args, **kwargs)
            if counts["read_selection"] >= 7:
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
            result = psr.read_source_span_held(
                admission, w["store"], w["derived"], str(root_a),
                owner_a)
        assert type(result) is psr.SourceSpanRefused
        assert result.kind == psr.KIND_REFUSED
        assert result.reason == psr.REASON_REFUSED
        # The genuine completed work: the original excerpt work
        # finished its one explicit verified original read, and only
        # then did the clock cross the fixed end - the late usable
        # success was refused at the usable release observation,
        # with no usable span.
        assert state["jumped"]
        assert [(rid, mb) for rid, mb in reads if mb == size] == [
            (da["revision"].revision_id, size)
        ]
        assert all(rid == da["revision"].revision_id for rid, _ in reads)
        assert counts == {
            "capture": 2,
            "read_selection": 7,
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
            "read_selection": 7,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"
