"""Bounded owned historical source span route witnesses over the
already registered immutable source span (objective 014,
PAR-014-HISTORICAL-SOURCE-OWNER-A).

The one private owned route
(``private_online_historical_source_owner.read_historical_source_span_owner``)
composes the reviewed pieces for the actual former selected enriched
snapshot after the selection advances: exactly one real fresh
``private_online_source_read.admit_source_span`` under the trusted
server's one original absolute end before any namespace work, the
reviewed source-only pin
(``raw_snapshot_pin.SourceOnlyPinOwner._acquire_admitted_historical_source``)
over that exact admission with context-managed cleanup through every
exit, and the reviewed borrowed historical source opener
(``private_online_source_read.read_historical_source_span_held``)
over that actual held pin, with the exact source span staged until
the actual close and one final genuine authorization observation
under the original end and the terminal identity, stored-end and
strict-clock checks at the terminal observation and before release.
The focused witnesses reuse the reviewed retained source test setup
of ``test_private_citation_source`` and the registered address and
historical pin setups of the reviewed lanes directly: the one
initial admission, the opened exact historical target, the literal
original bytes and the real close before usable release are counted
separately from the composition's release profile; an unknown
address has no policy or original read, no admission and no pin
acquisition; a trusted withdrawal published under the original
reader's trusted root at the actual release boundary latches the
factory-owned authority at the owner's final genuine observation and
releases no staged span; a synthetic clock seam crossing the one
original end at the actual terminal cut, and a changed stored end on
the route's own bound authorization at the same cut, each refuse the
fully staged span after the real close with nothing latched; and a
authorization of another genuinely admitted same-address same-end
admission substituted on the entry's admission at the actual close
refuses the fully staged span at the terminal cut with no terminal
observation on the substitute; and a non-Exception interruption at
the historical opener's first bounded recheck propagates by
identity after the established cleanup, with the owned pin closed
exactly once at its real completion.  The
route grants no query authority, the ordinary selected source owner
and its checked cutoffs are unchanged, and the route ends at the
transport-neutral span result.
All synthetic and offline: the owned 127.0.0.1 loopback, the cached
synthetic native fixture and the existing retained original test
setup are the only execution; no canonical, live, supplied-policy or
service resource is touched and no production hook is added.
Baseline NOT_RUN. DHA NONE.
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
    SUPPLIED,
    _digest,
    _forbidden_session,
    _owners,
    _policy_scope_digest,
    _publish_selection,
    _read_trace,
    cited_world,  # noqa: F401
    v2,
)
from test_private_online_source_span_admission import (  # noqa: E402
    _cycles,
    _registered_address,
)
from test_private_online_historical_source_pin import (  # noqa: E402
    _advanced,
    _counting_full_loads,
    _world_setup,
)
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    readback,
)
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_raw_snapshot_directory_composition import (  # noqa: F402
    restore_owned_directories,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    private_policy_capture as capture,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_historical_source_owner as hiso,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_read as psr,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_source_read as prs,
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


def _owner_setup(w, tmp_path, monkeypatch):
    # The shared prefix of every witness: the locked synthetic
    # world, the real registered source address and the actual
    # selection advance to a different snapshot beside the admitted
    # retained target - with no admission at all: the entry under
    # test owns the one real fresh admission.
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        legacy_reads,
    ) = _world_setup(w, tmp_path, monkeypatch)
    excerpt, pack, owner, binding = _registered_address(
        w, da, root_a, final_a, owner_a, reader)
    assert counts == _cycles(1)
    reads = _read_trace(w, monkeypatch)
    final_b, advanced = _advanced(w, da, db, root_a)
    return (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, final_b, advanced,
        legacy_reads,
    )


def _capturing_admissions(monkeypatch):
    # Capture the entry's real fresh admissions without adding any
    # observation, delegating to the real pre-acquisition entry.
    admissions = []
    real_admit = psr.admit_source_span

    def capturing_admit(*args, **kwargs):
        admission = real_admit(*args, **kwargs)
        admissions.append(admission)
        return admission

    monkeypatch.setattr(psr, "admit_source_span", capturing_admit)
    return admissions


def _counting_owner_closes(monkeypatch):
    # Observe each owned pin close at its real completion point,
    # delegating to the real close and recording the actual state
    # around it, including a close that itself faults after its
    # real work.
    closes = []
    real_close = pin._Capture.close

    def counting_close(self):
        pre = self.state
        try:
            real_close(self)
        except BaseException:
            closes.append((pre, self.state))
            raise
        closes.append((pre, self.state))

    monkeypatch.setattr(pin._Capture, "close", counting_close)
    return closes


def _owned_hist(da, root_a, address_owner, revision_id, span_id,
                reader, *, end):
    # The one private owned historical source span route: the same
    # approved stores and profile of the fixed enriched route, with
    # the entry owning the one fresh admission, the source-only pin
    # and the terminal publication cut.
    return hiso.read_historical_source_span_owner(
        address_owner, revision_id, span_id,
        da["store"], da["derived"], str(root_a), reader, SUPPLIED,
        end=end, owners=_owners(da), grants=GRANTS_OK, restrictions=None,
        template_id=TEMPLATE_ID, policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY)


def _pin_start_reads(da):
    # The source-only pin start's verified original reads on the
    # declared revision only: its two genuine protected full loads
    # each perform the legacy protected acquisition's two bounded
    # verified original reads (the membership rebuild and the
    # verified enriched partition).
    return [
        (da["revision"].revision_id, 2000000),
        (da["revision"].revision_id, 2000000),
        (da["revision"].revision_id, 2000000),
        (da["revision"].revision_id, 2000000),
    ]


def _opener_reads(da, size):
    # The historical opener's verified original reads on the
    # declared revision only: the historical catalog
    # materialization's own bounded protected verified read, then
    # the one explicit exact-size verified original read.
    return [
        (da["revision"].revision_id, 2000000),
        (da["revision"].revision_id, size),
    ]


def test_historical_source_owner_releases_exact_retained_span(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, final_b, advanced,
        legacy_reads,
    ) = _owner_setup(w, tmp_path, monkeypatch)
    setup = dict(counts)
    try:
        loads = _counting_full_loads(monkeypatch)
        closes = _counting_owner_closes(monkeypatch)
        admissions = _capturing_admissions(monkeypatch)
        reads_before = reads[:]
        size = len(w["raw"])
        end = time.monotonic() + 20.0
        span = _owned_hist(
            da, root_a, owner, binding.revision_id, binding.span_id,
            reader, end=end)
        entry_closes = list(closes)
        # One initial admission: the single real fresh admission
        # cycle over the registered address, bound to the exact
        # registered selector, the actual former selected snapshot
        # and the one original absolute end.
        assert len(admissions) == 1
        admission = admissions[0]
        selector = pack._registry.pack.selectors[0]
        assert type(admission) is psr.SourceSpanAdmission
        assert admission.selector is selector
        assert admission.snapshot_id == final_a
        assert admission.catalog_id == excerpt.catalog_id
        assert admission.chunk_id == binding.chunk_id
        assert admission.representation_id == binding.representation_id
        assert admission.authorization._end == end
        assert admission.authorization._invalid is False
        # The verified literal excerpt bytes: the native block text
        # slice, a verbatim substring of the original file bytes.
        expected = da["block"].text[selector.start:selector.end].encode(
            "utf-8")
        assert span.span_bytes == expected
        assert span.span_bytes in w["raw"]
        # The opened exact historical target: the full canonical
        # span metadata bound field-for-field to the same validated
        # selector over the old immutable revision.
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
            and span.scope_digest == _policy_scope_digest(da["scope"])
            and span.source_sha256 == _digest(w["raw"])
        )
        assert (span.authorization_status, span.qualification) == (
            "SUPPLIED_POLICY_MATCH_ONLY", "NOT_QUALIFIED")
        # The full release profile of the composition: the one
        # initial admission cycle, the three bounded genuine
        # rechecks of the source-only pin start, the two held
        # revalidations of the historical catalog entry plus the
        # reborrowed bound authorization confirmation plus the
        # opener's final release observation, and the owner's one
        # final release observation - all selected rereads of the
        # same one sources:read cycle, no new current
        # authorization cycle.
        assert counts == {
            "capture": 2,
            "read_selection": setup["read_selection"] + 9,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        # The full release profile's verified original reads on
        # the declared revision only: the source-only pin start's
        # two genuine protected full loads, the historical catalog
        # materialization's bounded protected verified read and the
        # one explicit exact-size verified original read.
        release_reads = _pin_start_reads(da) + _opener_reads(da, size)
        assert reads == reads_before + release_reads
        # The two genuine protected full loads of the source-only
        # pin start, and no protected full load for the historical
        # catalog materialization.
        assert loads["full"] == 2
        # The actual close before usable release: the owned pin is
        # closed exactly once, at its real completion, before the
        # staged span is released.
        assert entry_closes == [("ACTIVE", "CLOSED")]
        # No public route or original-span publication: the current
        # selection is still the actual advance, unchanged.
        assert readback(
            db, root_a, owners=_owners(db)).pointer == advanced.pointer
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_unknown_address_releases_no_usable_bytes(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, final_b, advanced,
        legacy_reads,
    ) = _owner_setup(w, tmp_path, monkeypatch)
    setup = dict(counts)
    try:
        loads = _counting_full_loads(monkeypatch)
        closes = _counting_owner_closes(monkeypatch)
        admissions = _capturing_admissions(monkeypatch)
        before = len(reads)
        end = time.monotonic() + 20.0
        # An unknown address: the same bounded revision with a
        # validly shaped but unregistered span ID.
        result = _owned_hist(
            da, root_a, owner, binding.revision_id, "f" * 64,
            reader, end=end)
        entry_closes = list(closes)
        _refused(result)
        # The lookup miss performs no current policy or source-store
        # read at all: the one attempted admission is itself the
        # fixed refusal, no pin acquisition and no original work,
        # and no usable bytes are released on any failure.
        assert counts == setup
        assert len(admissions) == 1
        _refused(admissions[0])
        assert loads["full"] == 0
        assert reads[before:] == []
        assert entry_closes == []
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_trusted_withdrawal_refuses_at_release(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, final_b, advanced,
        legacy_reads,
    ) = _owner_setup(w, tmp_path, monkeypatch)
    setup = dict(counts)
    try:
        loads = _counting_full_loads(monkeypatch)
        closes = _counting_owner_closes(monkeypatch)
        admissions = _capturing_admissions(monkeypatch)
        reads_before = reads[:]
        size = len(w["raw"])
        end = time.monotonic() + 20.0
        # The current selection changes under the original reader's
        # trusted root at the actual release boundary: the next
        # generation of the selection record over the same installed
        # policy, so the captured selection bytes no longer match -
        # published only after the opener's own terminal
        # observation, before the owner's final release observation.
        genuine_recheck = prs.SourceReadAuthorization.recheck
        calls = []

        def observed_recheck(self, *, deadline_ms):
            current = genuine_recheck(self, deadline_ms=deadline_ms)
            calls.append(self)
            if len(calls) == 7 and current is True:
                _publish_selection(root, 2, payload)
            return current

        monkeypatch.setattr(
            prs.SourceReadAuthorization, "recheck", observed_recheck)
        result = _owned_hist(
            da, root_a, owner, binding.revision_id, binding.span_id,
            reader, end=end)
        entry_closes = list(closes)
        _refused(result)
        # The withdrawal took effect at the actual release boundary:
        # the span was fully staged - the full verified original
        # read profile completed and the owned pin closed - but the
        # owner's final genuine observation observed the changed
        # selection, latched the factory-owned authority and
        # released no usable span.
        assert len(admissions) == 1
        admission = admissions[0]
        assert len(calls) == 8
        assert all(c is admission.authorization for c in calls)
        assert admission.authorization._invalid is True
        assert admission.authorization.recheck(deadline_ms=30000) is False
        assert counts == {
            "capture": 2,
            "read_selection": setup["read_selection"] + 9,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        release_reads = _pin_start_reads(da) + _opener_reads(da, size)
        assert reads == reads_before + release_reads
        assert loads["full"] == 2
        assert entry_closes == [("ACTIVE", "CLOSED")]
        assert readback(
            db, root_a, owners=_owners(db)).pointer == advanced.pointer
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_elapsed_end_at_terminal_cut_releases_no_span(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, final_b, advanced,
        legacy_reads,
    ) = _owner_setup(w, tmp_path, monkeypatch)
    setup = dict(counts)
    try:
        loads = _counting_full_loads(monkeypatch)
        closes = _counting_owner_closes(monkeypatch)
        admissions = _capturing_admissions(monkeypatch)
        reads_before = reads[:]
        size = len(w["raw"])
        end = time.monotonic() + 20.0
        # The synthetic clock crosses the one original end at the
        # actual terminal cut: after the opener's own terminal
        # observation and the actual pin close, before the owner's
        # publication cut.
        genuine_recheck = prs.SourceReadAuthorization.recheck
        calls = []
        crossed = []
        actual_clock = time.monotonic

        def observed_recheck(self, *, deadline_ms):
            current = genuine_recheck(self, deadline_ms=deadline_ms)
            calls.append(current)
            if len(calls) == 7:
                crossed.append(True)
            return current

        monkeypatch.setattr(
            prs.SourceReadAuthorization, "recheck", observed_recheck)
        monkeypatch.setattr(
            hiso, "time", SimpleNamespace(
                monotonic=lambda: end if crossed else actual_clock()))
        result = _owned_hist(
            da, root_a, owner, binding.revision_id, binding.span_id,
            reader, end=end)
        entry_closes = list(closes)
        _refused(result)
        # The elapsed original end was observed at the terminal cut
        # after the actual close: the span was fully staged - the
        # full verified original read profile completed and the
        # owned pin closed - but the strict clock released no usable
        # span, and the refusal is not an observed selection change,
        # so nothing latched and the final observation never ran.
        assert len(calls) == 7
        assert len(admissions) == 1
        admission = admissions[0]
        assert admission.authorization._invalid is False
        assert counts == {
            "capture": 2,
            "read_selection": setup["read_selection"] + 8,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        release_reads = _pin_start_reads(da) + _opener_reads(da, size)
        assert reads == reads_before + release_reads
        assert loads["full"] == 2
        assert entry_closes == [("ACTIVE", "CLOSED")]
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_changed_stored_end_at_terminal_cut_releases_no_span(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, final_b, advanced,
        legacy_reads,
    ) = _owner_setup(w, tmp_path, monkeypatch)
    setup = dict(counts)
    try:
        loads = _counting_full_loads(monkeypatch)
        closes = _counting_owner_closes(monkeypatch)
        admissions = _capturing_admissions(monkeypatch)
        reads_before = reads[:]
        size = len(w["raw"])
        end = time.monotonic() + 20.0
        # The stored end of the route's own bound authorization
        # drifts at the actual terminal cut: after the opener's own
        # terminal observation and the actual pin close, before the
        # owner's publication cut.
        genuine_recheck = prs.SourceReadAuthorization.recheck
        calls = []
        drifted = []

        def observed_recheck(self, *, deadline_ms):
            current = genuine_recheck(self, deadline_ms=deadline_ms)
            calls.append(self)
            if len(calls) == 7:
                object.__setattr__(self, "_end", end + 1.0)
                drifted.append(self._end)
            return current

        monkeypatch.setattr(
            prs.SourceReadAuthorization, "recheck", observed_recheck)
        result = _owned_hist(
            da, root_a, owner, binding.revision_id, binding.span_id,
            reader, end=end)
        entry_closes = list(closes)
        _refused(result)
        # The drifted stored end on the route's own bound
        # authorization refused the staged span at the terminal
        # cut's stored-end check: the span was fully staged - the
        # full verified original read profile completed and the
        # owned pin closed - and the refusal is not an observed
        # selection change, so nothing latched and the final
        # observation never ran.
        assert len(calls) == 7
        assert drifted == [end + 1.0]
        assert len(admissions) == 1
        admission = admissions[0]
        assert calls[6] is admission.authorization
        assert admission.authorization._end == end + 1.0
        assert admission.authorization._invalid is False
        assert counts == {
            "capture": 2,
            "read_selection": setup["read_selection"] + 8,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        release_reads = _pin_start_reads(da) + _opener_reads(da, size)
        assert reads == reads_before + release_reads
        assert loads["full"] == 2
        assert entry_closes == [("ACTIVE", "CLOSED")]
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_interruption_propagates_and_closes_the_owned_pin(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, final_b, advanced,
        legacy_reads,
    ) = _owner_setup(w, tmp_path, monkeypatch)
    setup = dict(counts)
    try:
        loads = _counting_full_loads(monkeypatch)
        closes = _counting_owner_closes(monkeypatch)
        admissions = _capturing_admissions(monkeypatch)
        reads_before = reads[:]
        end = time.monotonic() + 20.0
        # A non-Exception interruption at the historical opener's
        # first bounded recheck: the setup's two rereads, the
        # entry's one fresh admission reread and the source-only pin
        # start's three genuine rechecks are the only real reads, so
        # the seventh attempt is the interruption.
        marker = KeyboardInterrupt()
        real_read = capture.PolicyCaptureReader.read_selection.__get__(
            reader, type(reader))

        def interrupting_read(*args, **kwargs):
            if counts["read_selection"] >= 6:
                raise marker
            counts["read_selection"] += 1
            return real_read(*args, **kwargs)

        monkeypatch.setattr(reader, "read_selection", interrupting_read)
        with pytest.raises(KeyboardInterrupt) as excinfo:
            _owned_hist(
                da, root_a, owner, binding.revision_id, binding.span_id,
                reader, end=end)
        entry_closes = list(closes)
        # The non-Exception interruption object propagates by
        # identity, unconverted to the fixed refusal, after the
        # established cleanup: the owned pin is closed exactly once
        # at its real completion.
        assert excinfo.value is marker
        assert entry_closes == [("ACTIVE", "CLOSED")]
        # The interrupted recheck made no observation: no reread
        # beyond the admission cycle, no catalog materialization,
        # no exact-size read and no latch; the only original reads
        # are the source-only pin start's two protected full loads.
        assert len(admissions) == 1
        admission = admissions[0]
        assert type(admission) is psr.SourceSpanAdmission
        assert admission.authorization._invalid is False
        assert counts == {
            "capture": 2,
            "read_selection": setup["read_selection"] + 4,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",)] * 2,
        }
        assert reads == reads_before + _pin_start_reads(da)
        assert loads["full"] == 2
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_close_phase_authorization_substitute_releases_no_span(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, final_b, advanced,
        legacy_reads,
    ) = _owner_setup(w, tmp_path, monkeypatch)
    end = time.monotonic() + 20.0
    # Another genuinely admitted same-address same-end admission:
    # the close-phase control's real substitute authorization,
    # established beside the entry so this witness's own count
    # baseline already contains its admission cycle.
    substitute = psr.admit_source_span(
        owner, binding.revision_id, binding.span_id, reader,
        SUPPLIED, end=end)
    assert type(substitute) is psr.SourceSpanAdmission
    setup = dict(counts)
    try:
        loads = _counting_full_loads(monkeypatch)
        admissions = _capturing_admissions(monkeypatch)
        closes = []
        real_close = pin._Capture.close

        def swap_close(self):
            # The close-phase control: the actual owned close
            # completes, and then the live admission's
            # authorization becomes the genuinely admitted
            # substitute.
            pre = self.state
            try:
                real_close(self)
            finally:
                object.__setattr__(
                    admissions[0], "authorization",
                    substitute.authorization)
            closes.append((pre, self.state))

        monkeypatch.setattr(pin._Capture, "close", swap_close)
        genuine_recheck = prs.SourceReadAuthorization.recheck
        calls = []

        def observed_recheck(self, *, deadline_ms):
            current = genuine_recheck(self, deadline_ms=deadline_ms)
            calls.append(self)
            return current

        monkeypatch.setattr(
            prs.SourceReadAuthorization, "recheck", observed_recheck)
        reads_before = reads[:]
        size = len(w["raw"])
        result = _owned_hist(
            da, root_a, owner, binding.revision_id, binding.span_id,
            reader, end=end)
        entry_closes = list(closes)
        _refused(result)
        # The substituted authorization was never observed and the
        # staged span was refused at the terminal cut's live
        # comparison: the seven genuine observations of the pin
        # start and the historical opener all ran on the captured
        # original, and the entry's terminal observation never ran.
        assert len(admissions) == 1
        admission = admissions[0]
        assert admission.authorization is substitute.authorization
        assert len(calls) == 7
        assert all(c is calls[0] for c in calls)
        assert calls[0] is not substitute.authorization
        original = calls[0]
        assert original._invalid is False
        assert substitute.authorization._invalid is False
        assert counts == {
            "capture": 3,
            "read_selection": setup["read_selection"] + 8,
            "admit": 3,
            "match": 3,
            "match_operations": [("sources:read",)] * 3,
        }
        assert reads == reads_before + _pin_start_reads(da) + (
            _opener_reads(da, size))
        assert loads["full"] == 2
        assert entry_closes == [("ACTIVE", "CLOSED")]
        assert readback(
            db, root_a, owners=_owners(db)).pointer == advanced.pointer
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"
