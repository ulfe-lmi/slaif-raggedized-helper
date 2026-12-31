"""Normal source-span owner witnesses composing the server-owned
request context, the current source-over-registered-address gate,
the reviewed owned source pin start and the borrowed original opener
(objective 014, PAR-014-FRESH-SOURCE-OWNER-A).

The one private normal source-span owner
(``private_online_source_read.read_source_span_owner``) composes the
current source-over-registered-address gate
(``private_online_source_read.admit_source_span``), the reviewed
owned source pin start
(``raw_snapshot_pin.PinOwner._acquire_admitted_source_span``) and
the borrowed original opener
(``private_online_source_read.read_source_span_held``) under one
owner-established absolute source deadline that starts before
lookup and remains the same through all three existing owners: the
focused witnesses reuse the reviewed retained source test setup of
``test_private_citation_source`` and the registered admitted address
path of ``test_private_online_source_span_pin`` directly, and count
the entry's one fresh source-only admission, the owned pin start's
three bounded genuine rechecks, the borrowed opener's four bounded
rechecks and the one terminal release-boundary reobservation after
the actual close separately: the actually registered span over the
test-owned finalized catalog shows one fresh source-only admission,
exact observation phases, the verified literal excerpt bytes and the
full canonical span metadata, the fixed end and the actual held pin
closed once on completion before the final usable publication cut;
an absent address, a missing current scope, a later revocation, a
different selected generation or snapshot, a same-content newer
revision, a clock crossing or a selection change at the close, a
late completed work and a read interruption paired with an ordinary
close fault release no usable bytes; a non-Exception interruption
object propagates by identity; and the unchanged legacy borrowed read
keeps its exact fixed profile.  All synthetic and offline: no
representative measurement, deployed service, GPU, precision or
installed-service qualification is established.  Baseline NOT_RUN.
DHA NONE.
"""

import dataclasses
import time
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_private_citation_source import (  # noqa: E402
    CORPORA,
    DOC_ID,
    LABELS,
    OPERATIONS_SRC,
    PRINCIPAL_ID,
    SUPPLIED,
    VERIFIER,
    _digest,
    _documents,
    _forbidden_session,
    _owners,
    _policy_scope_digest,
    _publish_selection,
    _read_trace,
    cited_world,  # noqa: F401
    encode_policy,
    v2,
)
from test_private_online_source_span_pin import (  # noqa: E402
    _admitted_setup,
)
from test_raw_snapshot_directory_composition import (  # noqa: F401
    restore_owned_directories,  # noqa: F401
)
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_enriched_snapshot_file_builder_composition import (  # noqa: E402
    econtext,
)
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    final_id_of,
    publish,
    readback,
    select,
)

from slaif_raggedized_helper import (  # noqa: E402
    private_policy_capture as capture,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_payload as payload_install,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_read as psr,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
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


def _refused(result):
    # One fixed content-free refusal of the bounded source span
    # owner: no source bytes and no partial result.
    assert type(result) is psr.SourceSpanRefused
    assert result.kind == psr.KIND_REFUSED
    assert result.reason == psr.REASON_REFUSED
    assert dataclasses.asdict(result) == {
        "kind": psr.KIND_REFUSED, "reason": psr.REASON_REFUSED}
    return result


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


def _counting_closes(monkeypatch):
    # Observe each held pin close at its real completion point,
    # delegating to the real close and recording the actual state and
    # working-operation end around it, including a close that itself
    # faults after its real work.
    closes = []
    real_close = pin._Capture.close

    def counting_close(self):
        pre = self.state
        op_end = self.op.end if self.op is not None else None
        try:
            real_close(self)
        except BaseException:
            closes.append((pre, op_end, self.state))
            raise
        closes.append((pre, op_end, self.state))

    monkeypatch.setattr(pin.PinOwner, "close", counting_close)
    return closes


def _owned_span(w, da, root, address_owner, span_id, reader, *, end,
                generation=1):
    # The one private normal source-span owner: the trusted serving
    # profile supplies the current expected selected generation and
    # the approved stores and loader declarations; the entry owns
    # the fresh source-only admission, the single pin over the exact
    # registered snapshot and the close of that actual held pin.
    return psr.read_source_span_owner(
        address_owner, da["revision"].revision_id, span_id,
        w["store"], w["derived"], str(root), reader, SUPPLIED,
        end=end, generation=generation, owners=_owners(da),
        grants=GRANTS_OK, restrictions=None, template_id=TEMPLATE_ID,
        policy=v2.POLICY, policy_observation=lambda: v2.POLICY)


def _setup_counts(counts):
    # The exact reader effects of the setup's genuine cycles, as a
    # stable snapshot: the counting wrapper appends to the live
    # match_operations list in place.
    assert counts == {
        "capture": 2,
        "read_selection": 3,
        "admit": 2,
        "match": 2,
        "match_operations": [("sources:read",)] * 2,
    }
    out = dict(counts)
    out["match_operations"] = list(counts["match_operations"])
    return out


def _after_admission(counts):
    # The entry's one fresh source-only admission: one genuine full
    # view cycle on top of the setup's exact reader effects.
    out = dict(counts)
    out["capture"] += 1
    out["read_selection"] += 1
    out["admit"] += 1
    out["match"] += 1
    out["match_operations"] = counts["match_operations"] + [
        ("sources:read",)
    ]
    return out


def test_registered_span_owner_releases_exact_retained_span(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    _setup_counts(counts)
    try:
        # The exact factory-owned setup admission: the registered
        # literal span over the genuine held enriched snapshot, bound
        # to the one actual fresh source-only authorization.
        selector = pack._registry.pack.selectors[0]
        assert admission.selector is selector
        assert admission.snapshot_id == final_a
        assert admission.catalog_id == excerpt.catalog_id
        assert admission.chunk_id == binding.chunk_id
        assert admission.representation_id == binding.representation_id
        # The one private normal source-span owner over the actually
        # registered span: one fresh source-only admission, the owned
        # pin start and the borrowed opener under the same one
        # original end.
        end = time.monotonic() + 20.0
        closes = _counting_closes(monkeypatch)
        span = _owned_span(
            w, da, root_a, owner, binding.span_id, reader, end=end)
        entry_closes = list(closes)
        # The exact observation phases: the entry's one fresh
        # source-only admission, the three bounded genuine rechecks
        # of the owned pin start, the four bounded rechecks of the
        # borrowed opener and the one terminal current check of the
        # same authorization at the owner's release boundary after
        # the actual close - all under the entry's one actual
        # source-only authorization and the same one original end,
        # adding selected rereads only with no second initial source
        # admission cycle.
        assert counts == {
            "capture": 3,
            "read_selection": 12,
            "admit": 3,
            "match": 3,
            "match_operations": [("sources:read",)] * 3,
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
        # read of the declared revision only; the owned pin start's
        # two protected full loads, the held directory revalidation
        # and the retained catalog materialization perform their
        # bounded protected verified reads of the same declared
        # revision, and no other revision is read.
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
        # Resource closure: the actual held pin closed exactly once
        # on completion, before the final usable publication cut -
        # the genuine close over the active owned pin, with no
        # ownership transferred outward.
        assert len(entry_closes) == 1
        pre, op_end, post = entry_closes[0]
        assert (pre, post) == ("ACTIVE", "CLOSED")
        # The working operation's end at close is the original end
        # clipped by the held revalidation's own cooperative end fix:
        # the same absolute budget through all three owners, never a
        # re-derived later relative deadline.
        assert end - 0.001 <= op_end <= end + 0.002
        # The caller's own pin stays owned by the caller: the
        # original pin ownership, state and held revalidation are
        # preserved.
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_absent_address_releases_no_usable_bytes(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    setup = _setup_counts(counts)
    try:
        # An absent address: the same bounded revision with a
        # validly shaped but unregistered span ID.
        loads = _counting_full_loads(monkeypatch)
        closes = _counting_closes(monkeypatch)
        before = len(reads)
        end = time.monotonic() + 20.0
        result = _owned_span(
            w, da, root_a, owner, "f" * 64, reader, end=end)
        entry_closes = list(closes)
        _refused(result)
        # The lookup miss performs no current policy or source-store
        # read at all, no pin acquisition and no original work: no
        # usable bytes on any failure.
        assert counts == setup
        assert loads["full"] == 0
        assert reads[before:] == []
        assert entry_closes == []
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_missing_current_scope_releases_no_usable_bytes(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    setup = _setup_counts(counts)
    try:
        # A missing current scope: the trusted principal and versions
        # unchanged, but the installed policy documents naming the
        # newer peer's revision only - the registered revision's
        # admitted pair is absent - installed at its own immutable
        # digest name and published as the next selection generation
        # under the same trusted root, before any entry work.
        principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, tuple(CORPORA),
                     ("1", "2"), LABELS)
        payload_n = encode_policy([principal], _documents(w["worlds"], (1,)))
        receipt = payload_install.install_policy_payload(
            payload_n, directory=str(root), deadline_ms=30000)
        assert receipt.outcome is payload_install.PayloadInstallOutcome.INSTALLED
        _publish_selection(root, 2, payload_n)
        loads = _counting_full_loads(monkeypatch)
        closes = _counting_closes(monkeypatch)
        end = time.monotonic() + 20.0
        result = _owned_span(
            w, da, root_a, owner, binding.span_id, reader, end=end)
        entry_closes = list(closes)
        _refused(result)
        # The entry's one fresh source-only admission ran its genuine
        # full view cycle - capture, decode, match and the fresh
        # selected reread - and the current per-document admission of
        # the exact revision/scope-digest pair refused there: no
        # usable authorization, no pin acquisition, no original read
        # and no usable bytes.
        assert counts == _after_admission(setup)
        assert loads["full"] == 0
        assert reads == []
        assert entry_closes == []
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_later_revocation_releases_no_usable_bytes(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    setup = _setup_counts(counts)
    after_admission = _after_admission(setup)
    try:
        # A later revocation: the next generation of the selection
        # record over the same installed policy, so the captured
        # selection bytes no longer match - published from inside the
        # real fourth selected reread, the entry's own fresh
        # admission's final selected reread, after that real read has
        # returned, so the entry's own source authorization is the
        # one that observes the change at the owned pin start's first
        # genuine recheck.
        state = {"revoked": False}
        real_read = capture.PolicyCaptureReader.read_selection.__get__(
            reader, type(reader))

        def revoking_read(*args, **kwargs):
            counts["read_selection"] += 1
            value = real_read(*args, **kwargs)
            if counts["read_selection"] >= 4 and not state["revoked"]:
                state["revoked"] = True
                _publish_selection(root, 2, payload)
            return value

        monkeypatch.setattr(reader, "read_selection", revoking_read)
        loads = _counting_full_loads(monkeypatch)
        closes = _counting_closes(monkeypatch)
        before = len(reads)
        end = time.monotonic() + 20.0
        result = _owned_span(
            w, da, root_a, owner, binding.span_id, reader, end=end)
        entry_closes = list(closes)
        _refused(result)
        assert state["revoked"]
        # The entry's one fresh source-only admission completed its
        # genuine full view cycle, the genuine shared selection lock
        # and the exact selected-pointer comparison passed - the
        # current pointer is unchanged - and the first bounded
        # genuine recheck of the same source authorization then
        # observed the changed selection and refused there: one
        # reread only, no nested full load, no original read and no
        # usable pin.
        assert counts == {
            **after_admission,
            "read_selection": after_admission["read_selection"] + 1,
        }
        assert loads["full"] == 0
        assert reads[before:] == []
        # The actual held pin's own failure cleanup ran, and the
        # entry's close was the idempotent no-op over it.
        assert entry_closes == [("CLOSED", end, "CLOSED")]
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_different_selected_generation_releases_no_usable_bytes(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    setup = _setup_counts(counts)
    after_admission = _after_admission(setup)
    try:
        # A different selected generation: the current selection
        # advances its own generation under the real shared selection
        # lock over the same selected snapshot, after the original
        # source admission of the setup and before any entry work.
        current = readback(da, root_a, owners=_owners(da))
        assert (current.pointer.generation, current.pointer.snapshot_id) == (
            1, final_a)
        advanced = select(
            da, root_a, final_a, current.pointer.pointer_bytes,
            owners=_owners(da))
        assert (advanced.pointer.generation, advanced.pointer.snapshot_id) == (
            2, final_a)
        loads = _counting_full_loads(monkeypatch)
        # Only the entry's own work is traced and counted from here
        # on: the selection writer's genuine candidate validation is
        # not the entry's.
        reads = _read_trace(w, monkeypatch)
        closes = _counting_closes(monkeypatch)
        end = time.monotonic() + 20.0
        result = _owned_span(
            w, da, root_a, owner, binding.span_id, reader, end=end,
            generation=1)
        entry_closes = list(closes)
        _refused(result)
        # The entry's one fresh source-only admission completed, and
        # the exact selected-pointer comparison under the shared
        # selection lock refused the changed generation before any
        # nested full load, before the first genuine recheck and
        # before any original read: no usable pin and no usable
        # bytes.
        assert counts == after_admission
        assert loads["full"] == 0
        assert reads == []
        assert entry_closes == [("CLOSED", end, "CLOSED")]
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_different_selected_snapshot_releases_no_usable_bytes(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    setup = _setup_counts(counts)
    after_admission = _after_admission(setup)
    try:
        # A different selected snapshot: the permitted newer revision
        # over the identical verified blob, staged beside the admitted
        # one under the same current root and selected as the current
        # pointer - the registered old address never changes to this
        # selected replacement with equal-looking content.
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
        assert final_b != final_a
        current = readback(da, root_a, owners=_owners(da))
        assert (current.pointer.generation, current.pointer.snapshot_id) == (
            1, final_a)
        published_b = publish(
            db, root_a, staged_b.core_bytes, staged_b.files,
            owners=_owners(db))
        assert published_b.created and published_b.snapshot_id == final_b
        advanced_b = select(
            db, root_a, final_b, current.pointer.pointer_bytes,
            owners=_owners(db))
        assert (advanced_b.pointer.generation, advanced_b.pointer.snapshot_id) == (
            2, final_b)
        # The registered old address is unchanged beside the selected
        # replacement.
        assert binding.snapshot_id == final_a
        assert binding.selector.snapshot_id == final_a
        loads = _counting_full_loads(monkeypatch)
        # Only the entry's own work is traced and counted from here
        # on: the selection writer's genuine candidate validation is
        # not the entry's.
        reads = _read_trace(w, monkeypatch)
        closes = _counting_closes(monkeypatch)
        end = time.monotonic() + 20.0
        result = _owned_span(
            w, da, root_a, owner, binding.span_id, reader, end=end,
            generation=1)
        entry_closes = list(closes)
        _refused(result)
        # The entry's one fresh source-only admission completed, and
        # the exact selected-pointer comparison under the shared
        # selection lock refused the different current snapshot
        # before any nested full load, before the first genuine
        # recheck and before any original read: no usable pin and no
        # usable bytes.
        assert counts == after_admission
        assert loads["full"] == 0
        assert reads == []
        assert entry_closes == [("CLOSED", end, "CLOSED")]
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_late_completed_work_releases_no_usable_span(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    setup = _setup_counts(counts)
    size = len(w["raw"])
    try:
        # The synthetic clock crosses the fixed end only after the
        # final genuine observation has itself completed: the trigger
        # sits inside the real twelfth selected reread - the entry's
        # terminal release-boundary reobservation of the same
        # source-only authorization after the actual close - and
        # fires only after that real read returns, so the crossing
        # directly observes the completion of the final observation
        # instead of counting clock calls.
        end = time.monotonic() + 20.0
        state = {"jumped": False}
        jump_to = end + 0.005
        real_read = capture.PolicyCaptureReader.read_selection.__get__(
            reader, type(reader))

        def triggering_read(*args, **kwargs):
            counts["read_selection"] += 1
            value = real_read(*args, **kwargs)
            if counts["read_selection"] >= 12:
                state["jumped"] = True
            return value

        monkeypatch.setattr(reader, "read_selection", triggering_read)
        real_clock = time.monotonic

        def crossed_clock():
            now = real_clock()
            if state["jumped"]:
                return max(now, jump_to)
            return now

        closes = _counting_closes(monkeypatch)
        with monkeypatch.context() as point:
            point.setattr(time, "monotonic", crossed_clock)
            result = _owned_span(
                w, da, root_a, owner, binding.span_id, reader, end=end)
        entry_closes = list(closes)
        _refused(result)
        assert state["jumped"]
        # The genuine completed work: the owned pin start's two
        # actual full loads and the borrowed opener's original excerpt
        # work with its one explicit verified original read finished,
        # the actual close completed, and only then did the clock
        # cross the fixed end - the late usable success was refused
        # at the terminal release-boundary reobservation, its
        # post-comparison cutoff at the fixed end latching the same
        # source-only authorization, with no usable span.
        assert [(rid, mb) for rid, mb in reads if mb == size] == [
            (da["revision"].revision_id, size)
        ]
        assert all(rid == da["revision"].revision_id for rid, _ in reads)
        assert counts == {
            **setup,
            "capture": setup["capture"] + 1,
            "read_selection": setup["read_selection"] + 9,
            "admit": setup["admit"] + 1,
            "match": setup["match"] + 1,
            "match_operations": setup["match_operations"]
            + [("sources:read",)],
        }
        # The actual held pin, active on the late refusal, was closed
        # exactly once by the entry before the late refusal itself,
        # under the original end clipped by the held revalidation's
        # own cooperative end fix.
        assert len(entry_closes) == 1
        pre, op_end, post = entry_closes[0]
        assert (pre, post) == ("ACTIVE", "CLOSED")
        assert end - 0.001 <= op_end <= end + 0.002
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_cutoff_at_close_releases_no_usable_span(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    setup = _setup_counts(counts)
    size = len(w["raw"])
    try:
        # A clock crossing at the close: the synthetic clock crosses
        # the fixed end only after the actual close has itself
        # completed, observed directly inside the real close rather
        # than by counting clock calls, so the final usable
        # publication cut - the one original end observed one last
        # time after the actual close - refuses the staged span
        # before the release-boundary observation.
        end = time.monotonic() + 20.0
        state = {"jumped": False}
        jump_to = end + 0.005
        closes = []
        real_close = pin._Capture.close
        real_clock = time.monotonic

        def cutting_close(self):
            pre = self.state
            op_end = self.op.end if self.op is not None else None
            real_close(self)
            state["jumped"] = True
            closes.append((pre, op_end, self.state))

        monkeypatch.setattr(pin.PinOwner, "close", cutting_close)

        def crossed_clock():
            now = real_clock()
            if state["jumped"]:
                return max(now, jump_to)
            return now

        with monkeypatch.context() as point:
            point.setattr(time, "monotonic", crossed_clock)
            result = _owned_span(
                w, da, root_a, owner, binding.span_id, reader, end=end)
        entry_closes = list(closes)
        _refused(result)
        assert state["jumped"]
        # The genuine completed work: the owned pin start's two
        # actual full loads and the borrowed opener's original
        # excerpt work with its one explicit verified original read
        # finished, the actual close completed, and only then did
        # the clock cross the fixed end - the usable span was
        # refused at the final usable publication cut after the
        # actual close, with no release-boundary observation and no
        # usable span.
        assert [(rid, mb) for rid, mb in reads if mb == size] == [
            (da["revision"].revision_id, size)
        ]
        assert all(rid == da["revision"].revision_id for rid, _ in reads)
        assert counts == {
            **setup,
            "capture": setup["capture"] + 1,
            "read_selection": setup["read_selection"] + 8,
            "admit": setup["admit"] + 1,
            "match": setup["match"] + 1,
            "match_operations": setup["match_operations"]
            + [("sources:read",)],
        }
        # The actual held pin, active at the close, was closed
        # exactly once by the entry, under the original end clipped
        # by the held revalidation's own cooperative end fix.
        assert len(entry_closes) == 1
        pre, op_end, post = entry_closes[0]
        assert (pre, post) == ("ACTIVE", "CLOSED")
        assert end - 0.001 <= op_end <= end + 0.002
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_selection_changed_at_close_releases_no_usable_span(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    setup = _setup_counts(counts)
    size = len(w["raw"])
    try:
        # A selection change at the close: the next generation of
        # the selection record over the same installed policy is
        # published from inside the real close, only after it has
        # itself completed, so the same source-only authorization's
        # release-boundary observation - after the successful close
        # and the original finite cutoff - reads the changed
        # selection and refuses the staged span.
        end = time.monotonic() + 20.0
        state = {"published": False}
        closes = []
        real_close = pin._Capture.close

        def changing_close(self):
            pre = self.state
            op_end = self.op.end if self.op is not None else None
            real_close(self)
            if not state["published"]:
                state["published"] = True
                _publish_selection(root, 2, payload)
            closes.append((pre, op_end, self.state))

        monkeypatch.setattr(pin.PinOwner, "close", changing_close)
        result = _owned_span(
            w, da, root_a, owner, binding.span_id, reader, end=end)
        entry_closes = list(closes)
        _refused(result)
        assert state["published"]
        # The genuine completed work: the owned pin start's two
        # actual full loads and the borrowed opener's original
        # excerpt work with its one explicit verified original read
        # finished, the actual close completed and the selection
        # changed only after it; the final usable publication cut
        # passed under the real clock and the release-boundary
        # reobservation refused the staged span at the changed
        # selection, with no usable span.
        assert [(rid, mb) for rid, mb in reads if mb == size] == [
            (da["revision"].revision_id, size)
        ]
        assert all(rid == da["revision"].revision_id for rid, _ in reads)
        assert counts == {
            **setup,
            "capture": setup["capture"] + 1,
            "read_selection": setup["read_selection"] + 9,
            "admit": setup["admit"] + 1,
            "match": setup["match"] + 1,
            "match_operations": setup["match_operations"]
            + [("sources:read",)],
        }
        # The actual held pin, active at the close, was closed
        # exactly once by the entry, under the original end clipped
        # by the held revalidation's own cooperative end fix.
        assert len(entry_closes) == 1
        pre, op_end, post = entry_closes[0]
        assert (pre, post) == ("ACTIVE", "CLOSED")
        assert end - 0.001 <= op_end <= end + 0.002
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_read_interruption_with_close_fault_propagates_by_identity(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    setup = _setup_counts(counts)
    size = len(w["raw"])
    try:
        # A read interruption paired with an ordinary close fault:
        # the interruption lands at the held read's first bounded
        # recheck, and the close at the owner's context-managed exit
        # faults ordinarily after its real work, so the interruption
        # must propagate by identity, unmasked by the close fault.
        marker = KeyboardInterrupt()
        state = {"faulted": False}
        real_read = capture.PolicyCaptureReader.read_selection.__get__(
            reader, type(reader))

        def interrupting_read(*args, **kwargs):
            # The setup's three rereads, the entry's one fresh
            # admission reread and the pin start's three genuine
            # rechecks are the only real reads: the eighth attempt,
            # the held read's first bounded recheck, is the
            # interruption.
            if counts["read_selection"] >= 7:
                raise marker
            counts["read_selection"] += 1
            return real_read(*args, **kwargs)

        monkeypatch.setattr(reader, "read_selection", interrupting_read)
        real_cleanup = selection._Operation.cleanup

        def faulting_cleanup(self):
            # One ordinary close fault: the real cleanup runs first,
            # then the one-shot fault; the later real cleanup of the
            # caller's own pin at test end sees the real outcome.
            error = real_cleanup(self)
            if not state["faulted"]:
                state["faulted"] = True
                return ValueError("ordinary close fault")
            return error

        monkeypatch.setattr(
            selection._Operation, "cleanup", faulting_cleanup)
        closes = _counting_closes(monkeypatch)
        end = time.monotonic() + 20.0
        with pytest.raises(KeyboardInterrupt) as excinfo:
            _owned_span(
                w, da, root_a, owner, binding.span_id, reader, end=end)
        entry_closes = list(closes)
        # The non-Exception interruption object propagates by
        # identity, unconverted to the fixed refusal and unmasked by
        # the ordinary close fault at the owner's context-managed
        # exit.
        assert excinfo.value is marker
        assert state["faulted"]
        # No full-size original read, no release-boundary
        # observation and no usable output: the interruption is the
        # only effect past the setup, the fresh admission and the
        # pin start.
        assert counts == {
            **setup,
            "capture": setup["capture"] + 1,
            "read_selection": setup["read_selection"] + 4,
            "admit": setup["admit"] + 1,
            "match": setup["match"] + 1,
            "match_operations": setup["match_operations"]
            + [("sources:read",)],
        }
        assert [(rid, mb) for rid, mb in reads if mb == size] == []
        assert all(rid == da["revision"].revision_id for rid, _ in reads)
        # The actual held pin was closed exactly once by the
        # entry's context-managed exit: the real close ran over the
        # active owned pin and its ordinary fault left the pending
        # state, with the working operation's end still the original
        # end, never re-anchored by a held revalidation.
        assert entry_closes == [("ACTIVE", end, "CLEANUP_PENDING")]
        assert owner_a.state == "ACTIVE"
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
    setup = _setup_counts(counts)
    try:
        marker = KeyboardInterrupt()

        def interrupt(*args, **kwargs):
            raise marker

        monkeypatch.setattr(reader, "capture", interrupt)
        closes = _counting_closes(monkeypatch)
        with pytest.raises(KeyboardInterrupt) as excinfo:
            _owned_span(
                w, da, root_a, owner, binding.span_id, reader,
                end=time.monotonic() + 20.0)
        # The non-Exception interruption object propagates by
        # identity, unconverted to the fixed refusal.
        assert excinfo.value is marker
        # The interrupted entry made no observation: no reader call,
        # no pin acquisition, no original read and no usable output.
        assert counts == setup
        assert reads == []
        assert list(closes) == []
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_unchanged_legacy_borrowed_read_keeps_exact_profile(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    setup = _setup_counts(counts)
    size = len(w["raw"])
    try:
        # The unchanged legacy borrowed read: the same exact
        # registered literal span over the caller's own active
        # borrowed pin, under the setup admission's one original end -
        # the four genuine bounded rechecks of the same source-only
        # authorization add selected rereads only.
        held_a = owner_a.check()
        span = psr.read_source_span_held(
            admission, w["store"], w["derived"], str(root_a), owner_a)
        assert counts == {
            **setup,
            "read_selection": setup["read_selection"] + 4,
        }
        # The same verified literal excerpt bytes and full canonical
        # span metadata through the unchanged shared original opener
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
        # The caller's original pin ownership, state and held
        # revalidation are preserved.
        assert owner_a.state == "ACTIVE"
        assert owner_a.check() == held_a
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"
