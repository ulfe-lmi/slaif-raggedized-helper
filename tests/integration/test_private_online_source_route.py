"""Bounded private historical source span route result witnesses
(objective 014, PAR-014-HISTORICAL-SOURCE-ROUTE-RESULT-A).

The one private route result
(``private_online_source_route.read_historical_source_route``) joins
the reviewed owned historical source span composition, the reviewed
strict source span wire and the content-free route result, bound by
the trusted server's bounded request identity, the trusted positive
transport byte ceiling and one original absolute end established
before any work: the entry shares the private checked composition
of the reviewed transport-neutral owner entry - the one genuine
initial source admission and the capture of the exact original
authorization under that end before any namespace work, the
reviewed source-only pin
(``raw_snapshot_pin.SourceOnlyPinOwner.
_acquire_admitted_historical_source``) over that exact admission
with context-managed cleanup through every exit, the reviewed
borrowed historical source opener
(``private_online_source_read.read_historical_source_span_held``)
over that actual held pin with the original scope retained through
the actual pin closure, and the terminal observation after the
actual close under the original end with the terminal identity,
stored-cutoff and strict-clock checks before and after it and the
final monotonic cut immediately before release - and selects the
reviewed source wire
(``private_online_source_wire.stage_source_span_wire``) between the
shared ownership and the shared terminal observation, staging the
complete outward document of the exact released span under the
trusted byte ceiling.  The focused witnesses reuse the reviewed
retained source test setup of ``test_private_citation_source`` and
the registered address, historical pin and policy world setups of
the reviewed lanes directly: the genuine witness shows a registered
original excerpt after the current selection advances, with the
exact native revision, address, bytes and anchor in the exact
public field set, the one initial admission under the one original
end, the actual owned closure and the terminal observation; the
bounded controls place a policy withdrawal, a deadline expiry and a
stored cutoff drift after real byte staging, directly observed as
the genuine wire staging call returning the complete bytes, with
the actual closure and no usable output confirmed, and the
established cleanup, show the unknown and the currently denied
addresses sharing the same fixed non-disclosing source result,
enforce the exact public field set and the complete byte cap, keep
the content-free failure for a malformed trusted route setup or a
wire oversize with no partial payload, and preserve a non-Exception
interruption's identity through the owned cleanup.  All synthetic and offline: the
owned 127.0.0.1 loopback, the cached synthetic native fixture and
the existing retained original test setup are the only execution;
no canonical, live, supplied-policy or service resource is touched
and no production hook is added.  Baseline NOT_RUN. DHA NONE.
"""

import dataclasses
import json
import time
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_private_citation_source import (  # noqa: E402
    DOC_ID,
    SUPPLIED,
    _documents,
    _forbidden_session,
    _install_policy_world,
    _owners,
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
    private_online_source_route as psor,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_wire as ssw,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_source_read as prs,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)

_WORKTREE = Path(__file__).resolve().parents[2]

REQUEST_ID = "request-014-source-route"

CEILING = 1048576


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


def _owned_hist_route(da, root_a, address_owner, revision_id, span_id,
                      reader, *, request_id=REQUEST_ID,
                      byte_ceiling=CEILING, end):
    # The one private historical source span route: the same
    # approved stores and profile of the fixed enriched route, with
    # the entry owning the one fresh admission, the source-only pin,
    # the wire staging and the terminal publication cut.
    return psor.read_historical_source_route(
        address_owner, revision_id, span_id,
        da["store"], da["derived"], str(root_a), reader, SUPPLIED,
        request_id=request_id, byte_ceiling=byte_ceiling, end=end,
        owners=_owners(da), grants=GRANTS_OK, restrictions=None,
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


def _expected_wire_payload(da, selector, final_a):
    # The exact complete wire document of the exact released span
    # under the exact request identity: the ceiling it occupies,
    # byte for byte.
    return json.dumps({
        "request_id": REQUEST_ID,
        "snapshot_id": final_a,
        "document_id": DOC_ID,
        "revision_id": da["revision"].revision_id,
        "excerpt": da["block"].text[selector.start:selector.end],
        "source_span": {
            "block_id": da["block"].block_id,
            "start": selector.start,
            "end": selector.end,
            "anchor": da["block"].anchor,
        },
    }, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def _observing_wire(monkeypatch, da, selector, final_a, on_staged):
    # Observe the genuine wire staging call returning the complete
    # bytes, delegating to the real wire and running the bounded
    # control at the real staging point: after the genuine wire
    # call has returned the complete document, before the entry's
    # terminal observation.  No assertion runs inside the wrapper:
    # an assertion there would be swallowed by the entry's own
    # fixed failure results, so the recorded staged values are
    # asserted after the call.
    staged = []
    real_wire = ssw.stage_source_span_wire

    def observing_wire(*args, **kwargs):
        out = real_wire(*args, **kwargs)
        staged.append(out)
        on_staged()
        return out

    monkeypatch.setattr(ssw, "stage_source_span_wire", observing_wire)
    return staged


def _fixed_refused(result):
    # One fixed content-free refusal of the bounded source span
    # read: no source bytes and no partial result.
    assert type(result) is psr.SourceSpanRefused
    assert result.kind == psr.KIND_REFUSED
    assert result.reason == psr.REASON_REFUSED
    assert dataclasses.asdict(result) == {
        "kind": psr.KIND_REFUSED, "reason": psr.REASON_REFUSED}
    return result


def _route_result(result, status, request_id=REQUEST_ID):
    # One fixed content-free route result: the exact admitted
    # server request identity (the fixed empty value when the
    # identity itself failed bounded admission), the fixed safe
    # status and no bytes at all.
    assert type(result) is psor.OnlineSourceRouteResult
    assert result.request_id == request_id
    assert result.status == status
    assert result.payload == b""
    return result


def _source_result(result, request_id=REQUEST_ID):
    # The same non-disclosing source result of every ordinary
    # unknown, unavailable and denied source outcome.
    return _route_result(result, psor.STATUS_SOURCE_UNAVAILABLE,
                         request_id)


def _deadline_result(result, request_id=REQUEST_ID):
    # The established fixed result of a definite observed request
    # timeout.
    return _route_result(result, psor.STATUS_DEADLINE_EXPIRED,
                         request_id)


def _failed_result(result, request_id=REQUEST_ID):
    # The content-free failure of a malformed trusted route setup
    # or a wire oversize: no partial payload released.
    return _route_result(result, psor.STATUS_ROUTE_FAILED, request_id)


def test_module_origin_and_public_surface():
    # This lane's product module at its exact path in this
    # worktree, with the closed public surface, the fixed safe
    # status vocabulary and the redacted frozen route result.
    assert psor.__file__ == str(
        _WORKTREE / "src" / "slaif_raggedized_helper"
        / "private_online_source_route.py")
    assert psor.__all__ == (
        "OnlineSourceRouteResult",
        "STATUS_DEADLINE_EXPIRED",
        "STATUS_ROUTE_FAILED",
        "STATUS_SOURCE_UNAVAILABLE",
        "STATUS_SUCCESS",
        "read_historical_source_route",
    )
    assert psor.STATUS_SUCCESS == "success"
    assert psor.STATUS_SOURCE_UNAVAILABLE == "source-unavailable"
    assert psor.STATUS_DEADLINE_EXPIRED == "deadline-exceeded"
    assert psor.STATUS_ROUTE_FAILED == "route-internal"
    assert [f.name for f in dataclasses.fields(
        psor.OnlineSourceRouteResult)] == [
            "request_id", "status", "payload"]
    result = psor.OnlineSourceRouteResult(
        "request-1", psor.STATUS_SUCCESS, b"{}")
    assert repr(result) == "OnlineSourceRouteResult(<redacted>)"
    with pytest.raises(dataclasses.FrozenInstanceError):
        result.request_id = "X"


def test_malformed_trusted_route_setup_has_content_free_failure():
    # No trusted input is admitted before any work: every malformed
    # trusted route setup - the request identity, the transport
    # byte ceiling or the one original absolute end beyond the
    # existing whole-request ceiling - has the content-free
    # failure, with the fixed empty identity when the request
    # identity itself is malformed and the exact admitted identity
    # otherwise, and no downstream work at all.
    def call(**over):
        kwargs = dict(
            address_owner=None,
            revision_id="r" * 64,
            span_id="s" * 64,
            originals=None,
            derived=None,
            store_root=None,
            reader=None,
            supplied=None,
            request_id=REQUEST_ID,
            byte_ceiling=CEILING,
            end=time.monotonic() + 20.0,
            owners=None,
            grants=None,
            restrictions=None,
            template_id=None,
            policy=None,
        )
        kwargs.update(over)
        return psor.read_historical_source_route(**kwargs)

    for byte_ceiling in (0, -1, True, 1.5, "1024", None):
        _failed_result(call(byte_ceiling=byte_ceiling))
    for end in (7, float("inf"), float("-inf"),
                time.monotonic() + 100000.0):
        _failed_result(call(end=end))
    for request_id in ("", "r" * 129, 7, None, "bad\ud800id"):
        _failed_result(call(request_id=request_id), request_id="")
    # The definite observed crossing of the one original end
    # before any work: the established fixed result, carrying the
    # exact admitted request identity.
    _deadline_result(call(end=time.monotonic() - 5.0))


def test_source_route_releases_exact_retained_span(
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
        result = _owned_hist_route(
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
        # The released route result: the exact admitted request
        # identity, the fixed safe status and the complete staged
        # bytes of the exact released span.
        assert type(result) is psor.OnlineSourceRouteResult
        assert result.request_id == REQUEST_ID
        assert result.status == psor.STATUS_SUCCESS
        # The staged bytes are the exact public field set of the
        # exact registered original excerpt after the current
        # selection advances: the request identity, the exact
        # immutable snapshot, the original document and the exact
        # native revision, the literal original excerpt as strict
        # UTF-8 text and the exact native block range and anchor.
        document = json.loads(result.payload)
        assert list(document) == [
            "request_id", "snapshot_id", "document_id", "revision_id",
            "excerpt", "source_span"]
        assert (
            document["request_id"],
            document["snapshot_id"],
            document["document_id"],
            document["revision_id"],
        ) == (REQUEST_ID, final_a, DOC_ID, da["revision"].revision_id)
        expected_excerpt = da["block"].text[selector.start:selector.end]
        assert document["excerpt"] == expected_excerpt
        # The exact native bytes: the literal excerpt is a verbatim
        # substring of the original file bytes.
        assert expected_excerpt.encode("utf-8") in w["raw"]
        assert list(document["source_span"]) == [
            "block_id", "start", "end", "anchor"]
        assert (
            document["source_span"]["block_id"],
            document["source_span"]["start"],
            document["source_span"]["end"],
            document["source_span"]["anchor"],
        ) == (
            da["block"].block_id,
            selector.start,
            selector.end,
            da["block"].anchor,
        )
        # The full release profile of the composition: the one
        # initial admission cycle, the three bounded genuine
        # rechecks of the source-only pin start, the two held
        # revalidations of the historical catalog entry plus the
        # reborrowed bound authorization confirmation plus the
        # opener's final release observation, and the route's one
        # final terminal observation - all selected rereads of the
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
        # staged bytes are released.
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


def test_source_route_enforces_the_exact_byte_cap(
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
        reads_before = reads[:]
        size = len(w["raw"])
        selector = pack._registry.pack.selectors[0]
        # The exact complete wire document of the exact released
        # span under the exact request identity: the ceiling it
        # occupies, byte for byte.
        expected = _expected_wire_payload(da, selector, final_a)
        ceiling = len(expected)
        # The complete byte cap: the exact ceiling releases the
        # complete document byte for byte, and one byte below it
        # the wire oversize has the content-free failure.
        exact = _owned_hist_route(
            da, root_a, owner, binding.revision_id, binding.span_id,
            reader, byte_ceiling=ceiling, end=time.monotonic() + 20.0)
        assert type(exact) is psor.OnlineSourceRouteResult
        assert exact.request_id == REQUEST_ID
        assert exact.status == psor.STATUS_SUCCESS
        assert exact.payload == expected
        over = _owned_hist_route(
            da, root_a, owner, binding.revision_id, binding.span_id,
            reader, byte_ceiling=ceiling - 1,
            end=time.monotonic() + 20.0)
        entry_closes = list(closes)
        _failed_result(over)
        # The wire oversize refusal happens after real byte
        # staging: both runs completed the full verified original
        # read profile and the owned pin closed exactly once at
        # each real completion, but the oversize run's terminal
        # observation never ran and no partial payload is released.
        assert counts == {
            "capture": 3,
            "read_selection": setup["read_selection"] + 17,
            "admit": 3,
            "match": 3,
            "match_operations": [("sources:read",)] * 3,
        }
        release_reads = _pin_start_reads(da) + _opener_reads(da, size)
        assert reads == reads_before + release_reads * 2
        assert loads["full"] == 4
        assert entry_closes == [
            ("ACTIVE", "CLOSED"), ("ACTIVE", "CLOSED")]
        assert readback(
            db, root_a, owners=_owners(db)).pointer == advanced.pointer
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_unknown_address_releases_no_source_result(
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
        result = _owned_hist_route(
            da, root_a, owner, binding.revision_id, "f" * 64,
            reader, end=end)
        entry_closes = list(closes)
        _source_result(result)
        # The lookup miss performs no current policy or source-store
        # read at all: the one attempted admission is itself the
        # fixed refusal, no pin acquisition and no original work,
        # and no prospective source bytes are released.
        assert counts == setup
        assert len(admissions) == 1
        _fixed_refused(admissions[0])
        assert loads["full"] == 0
        assert reads[before:] == []
        assert entry_closes == []
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_denied_address_shares_the_fixed_source_result(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, final_b, advanced,
        legacy_reads,
    ) = _owner_setup(w, tmp_path, monkeypatch)
    # A fresh policy admitting only the identical-content newer
    # peer: the two revisions share the one verified blob, but the
    # current admission carries only the newer revision/scope pair,
    # so the registered old-revision address is currently denied.
    # The fresh reader's own counting bounds the denied admission's
    # effects.
    _, _, new_reader, new_counts = _install_policy_world(
        tmp_path, monkeypatch, "policy-newer-only",
        versions=("1", "2"),
        documents=_documents(w["worlds"], (1,)),
    )
    setup = dict(counts)
    try:
        loads = _counting_full_loads(monkeypatch)
        closes = _counting_owner_closes(monkeypatch)
        admissions = _capturing_admissions(monkeypatch)
        before = len(reads)
        # The unknown address performs no policy read at all: the
        # original reader's counters stay exactly at the setup.
        unknown = _owned_hist_route(
            da, root_a, owner, binding.revision_id, "f" * 64,
            reader, end=time.monotonic() + 20.0)
        _source_result(unknown)
        assert counts == setup
        # The currently denied address refuses after its one
        # genuine admission cycle, bounded by the fresh reader's
        # own counting: one capture, the one fresh selected reread
        # and one genuine sources:read-only match, refused before
        # any later boundary - no verified read, no pin acquisition
        # and no usable authorization.  The two outcomes share the
        # same non-disclosing source result, with the prospective
        # source bytes absent.
        denied = _owned_hist_route(
            da, root_a, owner, binding.revision_id, binding.span_id,
            new_reader, end=time.monotonic() + 20.0)
        entry_closes = list(closes)
        _source_result(denied)
        assert dataclasses.asdict(unknown) == dataclasses.asdict(denied)
        assert new_counts == {
            "capture": 1,
            "read_selection": 1,
            "admit": 1,
            "match": 1,
            "match_operations": [("sources:read",)],
        }
        assert len(admissions) == 2
        _fixed_refused(admissions[0])
        _fixed_refused(admissions[1])
        assert loads["full"] == 0
        assert reads[before:] == []
        assert entry_closes == []
        assert owner_a.state == "ACTIVE"
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_policy_withdrawal_after_real_byte_staging(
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
        selector = pack._registry.pack.selectors[0]
        # The current selection changes under the original reader's
        # trusted root at the actual release boundary: the next
        # generation of the selection record over the same installed
        # policy, so the captured selection bytes no longer match -
        # published after the genuine wire staging call returned
        # the complete bytes and the actual pin close, before the
        # entry's terminal observation.
        staged = _observing_wire(
            monkeypatch, da, selector, final_a,
            on_staged=lambda: _publish_selection(root, 2, payload))
        genuine_recheck = prs.SourceReadAuthorization.recheck
        calls = []

        def observed_recheck(self, *, deadline_ms):
            current = genuine_recheck(self, deadline_ms=deadline_ms)
            calls.append(self)
            return current

        monkeypatch.setattr(
            prs.SourceReadAuthorization, "recheck", observed_recheck)
        result = _owned_hist_route(
            da, root_a, owner, binding.revision_id, binding.span_id,
            reader, end=end)
        entry_closes = list(closes)
        _source_result(result)
        # The withdrawal took effect after the real byte staging
        # and the actual close: the genuine wire staging call
        # returned the complete bytes and the owned pin closed, but
        # the entry's terminal observation observed the changed
        # selection, latched the factory-owned authority and
        # released the same non-disclosing source result with the
        # prospective source bytes absent.
        assert len(staged) == 1
        assert type(staged[0]) is ssw.SourceSpanWireStaged
        assert staged[0].kind == ssw.KIND_STAGED
        assert staged[0].payload == _expected_wire_payload(
            da, selector, final_a)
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


def test_deadline_expiry_after_real_byte_staging(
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
        selector = pack._registry.pack.selectors[0]
        # The synthetic clock crosses the one original end at the
        # actual terminal cut: directly observed as the genuine wire
        # staging call returning the complete bytes, after the
        # actual pin close, before the entry's terminal
        # observation.
        crossed = []
        staged = _observing_wire(
            monkeypatch, da, selector, final_a,
            on_staged=lambda: crossed.append(True))
        actual_clock = time.monotonic
        monkeypatch.setattr(
            hiso, "time", SimpleNamespace(
                monotonic=lambda: end if crossed else actual_clock()))
        genuine_recheck = prs.SourceReadAuthorization.recheck
        calls = []

        def observed_recheck(self, *, deadline_ms):
            current = genuine_recheck(self, deadline_ms=deadline_ms)
            calls.append(self)
            return current

        monkeypatch.setattr(
            prs.SourceReadAuthorization, "recheck", observed_recheck)
        result = _owned_hist_route(
            da, root_a, owner, binding.revision_id, binding.span_id,
            reader, end=end)
        entry_closes = list(closes)
        # The definite observed request timeout at the terminal
        # cut, where the controller has that evidence: the
        # established fixed result.  The genuine wire staging call
        # returned the complete bytes and the owned pin closed, but
        # the strict clock released no usable bytes, and the
        # refusal is not an observed selection change, so nothing
        # latched and the terminal observation never ran.
        _deadline_result(result)
        assert len(staged) == 1
        assert type(staged[0]) is ssw.SourceSpanWireStaged
        assert staged[0].kind == ssw.KIND_STAGED
        assert staged[0].payload == _expected_wire_payload(
            da, selector, final_a)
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


def test_stored_cutoff_drift_after_real_byte_staging(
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
        selector = pack._registry.pack.selectors[0]
        # The stored end of the route's own bound authorization
        # drifts at the actual release boundary: directly observed
        # as the genuine wire staging call returning the complete
        # bytes, after the actual pin close, before the entry's
        # terminal observation.
        drifted = []

        def drift_stored_end():
            object.__setattr__(
                admissions[0].authorization, "_end", end + 1.0)
            drifted.append(end + 1.0)

        staged = _observing_wire(
            monkeypatch, da, selector, final_a,
            on_staged=drift_stored_end)
        genuine_recheck = prs.SourceReadAuthorization.recheck
        calls = []

        def observed_recheck(self, *, deadline_ms):
            current = genuine_recheck(self, deadline_ms=deadline_ms)
            calls.append(self)
            return current

        monkeypatch.setattr(
            prs.SourceReadAuthorization, "recheck", observed_recheck)
        result = _owned_hist_route(
            da, root_a, owner, binding.revision_id, binding.span_id,
            reader, end=end)
        entry_closes = list(closes)
        _source_result(result)
        # The drifted stored end on the route's own bound
        # authorization refused the staged span at the terminal
        # cut's stored-end check: the genuine wire staging call
        # returned the complete bytes and the owned pin closed, and
        # the refusal is not an observed selection change, so
        # nothing latched and the terminal observation never ran.
        assert len(staged) == 1
        assert type(staged[0]) is ssw.SourceSpanWireStaged
        assert staged[0].kind == ssw.KIND_STAGED
        assert staged[0].payload == _expected_wire_payload(
            da, selector, final_a)
        assert len(calls) == 7
        assert drifted == [end + 1.0]
        assert len(admissions) == 1
        admission = admissions[0]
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


def test_cancellation_preserves_identity_through_owned_cleanup(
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
            _owned_hist_route(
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


def test_close_phase_authorization_substitute_releases_no_result(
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
        result = _owned_hist_route(
            da, root_a, owner, binding.revision_id, binding.span_id,
            reader, end=end)
        entry_closes = list(closes)
        _source_result(result)
        # The substituted authorization was never observed and the
        # staged span was refused at the terminal cut's live
        # comparison: the seven genuine observations of the pin
        # start and the historical opener all ran on the captured
        # original, the wire staged the complete document, and the
        # entry's terminal observation never ran.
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
