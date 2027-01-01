"""Bounded owned caller-held answer store pair witnesses
(objective 014, PAR-014-ANSWER-PAIR-BEFORE-PUBLICATION-A).

One private opt-in composition
(``private_online_serving_answer.
_execute_online_serving_answer_store_pair``) of the accepted input
owner's exact answer handoff, the existing bounded serving
operation slot and the already-admitted guarded answer entry over
the exact caller-held existing store pair: the ordinary synthetic
answer request is read through the real input owner, its exact
handoff reaches the slot owner and the admitted entry under the
same original end, the static private owned mode acquires the
caller's empty existing store pair after the readiness, slot and
binding checks, feeds its exact handle objects to the one
store-dependent answer owner call and closes derived then original
after the real pin and the retained answer-owner observation and
before any strict staging or address work, while the original slot
stays held and is released exactly once after the owned work and
cleanup.  The focused witnesses reuse the reusable retained proof
world and the existing controlled loopback worker fixture under
the genuine answer route principal: the answered success with the
exact newly acquired handles reaching the actual owner under the
original end, the pin cleanup preceding the pair cleanup, both
store close observations under the same held slot and original end
with the address entries and capacity unchanged, the strict stage
seeing both stores closed, the genuine guard publishing the
complete bounded staged cited associations and the answered bytes
verified after one slot release; the real staged support
withdrawal keeping the original retained record with the
unchanged fixed refusal and zero prospective addresses; the
genuinely insufficient evidence releasing the pair before the
terminal policy with the existing bounded no-answer result and no
guarded address transaction or gateway dispatch; the invalid or
mixed resource-form, mismatched original end, not-ready and
full-slot controls with zero owned opens; the owned-only
entry's resource-form boundary - the absent pair with its
role roots, the pair supplied alongside borrowed handles
and the partial owned and borrowed forms - keeping the
existing fixed refusal with zero borrowed owner calls and
zero owned acquisitions; the second-open fault
with the existing rollback before answer work; the pending
derived close completing the independent original close once and
leaving the exact caller-held known pending state for the
supported later retry with zero stage and guard calls; the bounded
interruptions preserving the earliest actual interruption by
identity, completing the independent close attempts and releasing
the slot once; and the crossed-clock controls keeping the cleanup
fault contract and pending handle, and the clean close with the
definite original end crossing giving the existing deadline
refusal with zero staging or registry work.  All synthetic and
offline: the owned socket-pair input and the cached synthetic
fixtures are the only execution.  Bounded pytest in owned scratch:
wall 120 s, CPU 60 s, address space 1 GiB, one thread.
Baseline NOT_RUN.  DHA NONE.
"""

import errno
import json
import os
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_private_evidence_retained_fixture import (  # noqa: E402
    retained_proof_world,  # noqa: F401
)
from test_evidence_original_support import (  # noqa: E402
    support_world,  # noqa: F401
)
import test_private_online_answer_route as tar  # noqa: E402
import test_private_online_owned_store_span as tspan  # noqa: E402
import test_private_online_serving_answer as tsa  # noqa: E402

from slaif_raggedized_helper import (  # noqa: E402
    citation_registry as cr,
)
from slaif_raggedized_helper import (  # noqa: E402
    derived_store,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_answer_owner as pao,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_answer_result as ar,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_answer_route as par,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_answer_wire as paw,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_refusal_wire as prw,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_address as osa,
    private_online_serving_source_span as source_span,
    raw_snapshot_pin as pin,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_request as ppr,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_answer as psa,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_slots as sots,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_stores as ess,
)
from slaif_raggedized_helper.source_admission import (  # noqa: E402
    OriginalStore,
)

def _fd_identity(fd):
    entry = os.fstat(fd)
    return fd, entry.st_dev, entry.st_ino


def _fd_snapshot():
    # listdir closes its enumeration handle before returning. Other
    # fixture handles can also settle between enumeration and fstat.
    identities = set()
    for name in os.listdir("/proc/self/fd"):
        try:
            identities.add(_fd_identity(int(name)))
        except OSError as exc:
            if exc.errno != errno.EBADF:
                raise
    return identities


def _assert_fds(baseline, observed, expected, closed=frozenset()):
    assert not (expected - observed), "missing expected descriptor identities"
    assert not (closed & observed), "closed store descriptor identities remain open"
    assert not (observed - baseline - expected), "unexpected new descriptor identities"


def _assert_store_fds(state, baseline, observed, *live_roles):
    opened = state["opened_fds"]
    for role, count in (("original", 3), ("derived", 5)):
        if role in opened:
            assert len(opened[role]) == count
    expected = set().union(*(opened[role] for role in live_roles))
    closed = set().union(*(fds for role, fds in opened.items() if role not in live_roles))
    _assert_fds(baseline, observed, expected, closed)


def test_descriptor_observation_allows_unrelated_closure(tmp_path):
    with (tmp_path / "unrelated").open("wb") as unrelated:
        baseline = _fd_snapshot()
        with (tmp_path / "expected").open("wb") as expected:
            identity = _fd_identity(expected.fileno())
            unrelated.close()
            _assert_fds(baseline, _fd_snapshot(), {identity})


@pytest.mark.parametrize("reuse", [False, True], ids=["closed", "reused"])
def test_descriptor_observation_detects_missing_expected_handle(tmp_path, reuse):
    with (tmp_path / "other").open("wb") as other:
        baseline = _fd_snapshot()
        with (tmp_path / "expected").open("wb") as expected:
            identity = _fd_identity(expected.fileno())
            if reuse:
                # The replacement offsets the missing handle in a count.
                os.dup2(other.fileno(), expected.fileno())
                assert len(_fd_snapshot() - baseline) == 1
            else:
                expected.close()
            with pytest.raises(AssertionError, match="missing expected"):
                _assert_fds(baseline, _fd_snapshot(), {identity})


def test_descriptor_observation_detects_unexpected_retained_handle(tmp_path):
    with (tmp_path / "unrelated").open("wb") as unrelated:
        baseline = _fd_snapshot()
        with (tmp_path / "expected").open("wb") as expected:
            with (tmp_path / "retained").open("wb") as retained:
                # The retained file reuses a baseline number with a new identity.
                os.dup2(retained.fileno(), unrelated.fileno())
            with pytest.raises(AssertionError, match="unexpected new"):
                _assert_fds(baseline, _fd_snapshot(), {_fd_identity(expected.fileno())})


_REAL_EXISTING_OPENS = {}


def _real_existing_opens():
    # The exact underlying existing-only typed opens, captured once
    # per process: the second arm of the same test must not wrap the
    # first arm's spy, or the first case's close behavior would run
    # under the second case's store, its held read guard turning the
    # second case's clean close into the pending-close fault.
    if not _REAL_EXISTING_OPENS:
        _REAL_EXISTING_OPENS["original"] = OriginalStore._open_existing
        _REAL_EXISTING_OPENS["derived"] = (
            derived_store.Store._open_existing)
    return _REAL_EXISTING_OPENS


class _armed_clock:
    # The bounded polling clock of the crossed-end controls: the
    # fixture-owned readings never advance on their own.
    def __init__(self):
        # A nearby whole second keeps the fixture's 30 s ends and
        # 31 s advances exact even across a binary exponent boundary.
        self.now = float(int(time.monotonic()))

    def __call__(self):
        return self.now

    def advance(self, delta):
        self.now += delta


@pytest.mark.parametrize("sample", [2033.001, 2002.001], ids=["first-interval", "second-interval"])
def test_armed_clock_preserves_exact_caps_and_crossings(monkeypatch, sample):
    monkeypatch.setattr(time, "monotonic", lambda: sample)
    clock = _armed_clock()
    assert 0.0 <= sample - clock() < 1.0

    for _ in range(2):
        start = clock()
        end = start + 30.0
        assert end - start == 30.0
        clock.advance(31.0)
        assert clock() - start == 31.0
        assert clock() - end == 1.0


def _arm_pair_spies(monkeypatch, state):
    # The bounded witness over the existing-only typed opens: the
    # exact (root, end) open calls and the acquired handle objects,
    # with the instance read, load and close observations on the
    # exact handles.  The optional close behavior per store name is
    # the witness's own bounded fault or crossing vehicle.
    original_calls = []
    derived_calls = []
    real_opens = _real_existing_opens()
    real_original_open = real_opens["original"]
    real_derived_open = real_opens["derived"]

    def close_trace(name, store, real_close):
        def traced():
            owner = state["address_owner"]
            state["close_events"].append(
                (name, state["pool"]._active, _fd_snapshot(),
                 owner.remaining if owner is not None else None,
                 state["counts"]["read_selection"]))
            behavior = state["faults"].get(name)
            if behavior in ("busy", "advance-busy"):
                if behavior == "advance-busy":
                    state["clock"].advance(31.0)
                guard = store._read_guard
                guard.acquire()
                try:
                    real_close()
                finally:
                    guard.release()
            elif behavior == "interrupt":
                real_close()
                raise state["sentinel"]
            elif behavior == "advance-clean":
                state["clock"].advance(31.0)
                real_close()
            else:
                real_close()
        return traced

    def spy_original(_cls, root, *, end):
        original_calls.append((root, end))
        store = real_original_open(root, end=end)
        state["captures"]["original"] = store
        state["opened_fds"]["original"] = {_fd_identity(fd) for fd in store._owner.fds}
        real_read = store.read_verified
        real_close = store.close
        state["real_closes"]["original"] = real_close

        def read_trace(revision_id, *, max_bytes):
            state["reads"].append((revision_id, max_bytes))
            return real_read(revision_id, max_bytes=max_bytes)

        store.read_verified = read_trace
        store.close = close_trace("original", store, real_close)
        return store

    def spy_derived(_cls, root, *, end):
        derived_calls.append((root, end))
        store = real_derived_open(root, end=end)
        state["captures"]["derived"] = store
        state["opened_fds"]["derived"] = {_fd_identity(fd) for fd in store._owner.fds}
        real_load = store.load
        real_close = store.close
        state["real_closes"]["derived"] = real_close

        def load_trace(container_id):
            state["loads"].append(container_id)
            return real_load(container_id)

        store.load = load_trace
        store.close = close_trace("derived", store, real_close)
        return store

    monkeypatch.setattr(OriginalStore, "_open_existing",
                        classmethod(spy_original))
    monkeypatch.setattr(derived_store.Store, "_open_existing",
                        classmethod(spy_derived))
    return original_calls, derived_calls


def _spy_state(pool, counts):
    return {
        "pool": pool,
        "counts": counts,
        "address_owner": None,
        "captures": {},
        "opened_fds": {},
        "close_events": [],
        "reads": [],
        "loads": [],
        "real_closes": {},
        "faults": {},
        "clock": None,
        "sentinel": None,
    }


def _arm_staging(monkeypatch, stage_state, pair):
    # The bounded staging seam: the real strict answer wire codec is
    # unchanged, and its complete staged result with the pair close
    # state at the strict stage is recorded for the witness.
    real_stage = paw.stage_answer_response_wire

    def staged(*args, **kwargs):
        result = real_stage(*args, **kwargs)
        stage_state["staged"] = result
        stage_state["derived_closed"] = pair.derived._closed
        stage_state["original_closed"] = pair.original._closed
        return result

    monkeypatch.setattr(paw, "stage_answer_response_wire", staged)


def _observe_owner(monkeypatch, owner_calls):
    # The bounded witness that the exact caller-held pair handles,
    # not borrowed stores, feed the one store-dependent owner call.
    real_owner = pao._execute_admitted_online_answer_owner

    def observing(admission, originals, derived, store_root, encoder,
                  **kwargs):
        owner_calls.append((originals, derived))
        return real_owner(admission, originals, derived, store_root,
                          encoder, **kwargs)

    monkeypatch.setattr(pao, "_execute_admitted_online_answer_owner",
                        observing)
    return owner_calls


def _run_owned(handoff, fx, d, pool, pair, *, composition, generator,
               plan, annotation_owner, address_owner, budget=10000,
               derived_root=None, store_custody=None):
    # One bounded owned serving answer operation over the fixture
    # serving world under the accepted handoff's exact admitted
    # bindings and the exact caller-held existing store pair.
    stable = handoff.route_admission.operation.admission.grants
    return psa._execute_online_serving_answer_store_pair(
        handoff,
        pool=pool,
        store_pair=pair,
        store_custody=store_custody,
        original_root=str(d["store_root"]),
        derived_root=(str(d["derived_root"])
                      if derived_root is None else derived_root),
        store_root=str(fx["root"]),
        encoder=fx["encoder"],
        composition=composition,
        expected_snapshot_id=fx["final"],
        expected_generation=2,
        owners=d["owners"],
        grants=stable,
        restrictions=None,
        template_id=tar.TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
        count=1,
        budget=budget,
        count_sequence=tar._character_count,
        generator=generator,
        output_reserve=16,
        deadline_seconds=tar.DEADLINE,
        support_plan=plan,
        annotation_owner=annotation_owner,
        address_owner=address_owner,
        byte_ceiling=tar.BYTE_CEILING,
    )


def _generic_wire():
    return prw.RouteRefusalWire(
        500, "route-internal", "internal route failure",
        tar.REQUEST_ID, None)


def _reference_owner(fx, d, reader, monkeypatch, counts, *,
                     generator, composition, plan, annotation_owner,
                     budget):
    # The independent re-derivation through the reviewed owner over
    # a direct reference admission under its own original end: one
    # raw application admission, the reference counts, the stable
    # grants and the owner handoff with its policy-work deltas.
    t0 = time.monotonic()
    end_ref = t0 + 30.0
    c0 = dict(counts)
    admission_ref = tar._route_admission(
        tar._answer_doc(), reader, end_ref)
    assert counts["capture"] == c0["capture"] + 1
    c_ref = dict(counts)
    stable_ref = admission_ref.operation.admission.grants
    tar._bind_support_authority(monkeypatch, d["owners"], admission_ref)
    owner_handoff = tar._run_owner(
        fx, d, admission_ref, generator=generator,
        grants=stable_ref, composition=composition, plan=plan,
        annotation_owner=annotation_owner, budget=budget)
    c_owner = dict(counts)
    deltas = {
        key: c_owner[key] - c_ref[key]
        for key in ("capture", "read_selection", "admit", "match")
    }
    return admission_ref, stable_ref, owner_handoff, c_owner, deltas


def test_owned_answered_releases_the_batch_after_the_pair_closes(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The actual synthetic answer witness: a ready accepted
    # operation, one policy-rechecked slot, the exact runtime and
    # the genuine existing store pair, the real selected pin and
    # the guarded gateway support.  The exact observed handles
    # reach the actual store-dependent owner under the original
    # end, the pin cleanup precedes the pair cleanup, both store
    # close observations see the same slot and original end with
    # the address entries and capacity unchanged, the strict stage
    # sees both stores closed and the genuine guard rereads the
    # retained policy and publishes the complete bounded staged
    # cited associations, with the answered result and literal
    # evidence verified after one slot release.
    holds = []
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries, pool) = tsa._world_and_pool(
        retained_proof_world, tmp_path, monkeypatch,
        read_hook=lambda: holds.append(pool._active))
    srv, generator, _calls, _gcounts = tar._generator(
        server, tar.ANSWERED_JSON, tar.RENDER_CAPACITY)
    transport, client, composition = tar._fresh_rerank(
        tmp_path, "p31-a", definition, runtime)
    transport_b, client_b, composition_b = tar._fresh_rerank(
        tmp_path, "p31-b", definition, runtime)
    owner = peer = None
    state = _spy_state(pool, counts)
    stage_state = {"staged": None}
    owner_calls = []
    pair = None
    try:
        # One raw application admission for the independent
        # re-derivation, under its own original end.
        (_, _, owner_handoff, c_owner, deltas) = _reference_owner(
            fx, d, reader, monkeypatch, counts,
            generator=generator, composition=composition,
            plan=plan, annotation_owner=annotation_owner, budget=10000)
        assert type(owner_handoff) is pao.AnswerOwnerHandoff
        candidate = owner_handoff.candidate
        assert type(candidate) is ar.AnswerResultCandidate
        assert candidate.kind == ar.KIND_ANSWERED
        assert srv.count(tar.RESPONSES_PATH) == 1
        # The previously registered exact address, through the
        # established ordinary registration, and a genuine unrelated
        # address on the same held original block.
        address_owner = osa.SourceAddressOwner(4)
        state["address_owner"] = address_owner
        seeded = osa.register_answer_citations(
            address_owner, owner_handoff.answer.answer,
            owner_handoff.pack, tar.REQUEST_ID,
            tuple(c.short_id for c in candidate.citations))
        assert type(seeded) is osa.SourceAddressRegistration
        sel = tar._released_selector(owner_handoff)
        span = cr.span_id(sel)
        rev = d["rev_b"].revision_id
        stored_exact = osa.read_source_address(address_owner, rev, span)
        assert type(stored_exact) is osa.SourceAddressBinding
        assert stored_exact is seeded.bindings[0]
        span_u, binding_u = tar._unrelated_binding(owner_handoff, d, fx)
        address_owner._entries[(sel.revision_id, span_u)] = binding_u
        assert address_owner.remaining == 2
        # The ordinary synthetic answer request through the real
        # input owner under its own original end: the composed
        # run's original window is still whole at the slot cut.
        t1 = time.monotonic()
        end = t1 + 30.0
        owner, peer, handoff, body = tsa._owned_answer_input(reader, end)
        tsa._assert_answer_handoff(handoff, end, body)
        admission = handoff.route_admission
        tar._bind_support_authority(monkeypatch, d["owners"], admission)
        admission_calls = tsa._arm_zero_admission(monkeypatch)
        # The exact caller-held pair bound to the operation's
        # original end, the bounded open and close witnesses over
        # its existing-only typed opens, and the identity witness
        # on the one store-dependent owner call.
        original_calls, derived_calls = _arm_pair_spies(monkeypatch, state)
        pair = ess.ExistingStorePair(end)
        _arm_staging(monkeypatch, stage_state, pair)
        _observe_owner(monkeypatch, owner_calls)
        baseline = _fd_snapshot()
        c_hold = len(holds)
        c_srv = srv.count(tar.RESPONSES_PATH)
        # The bounded owned serving answer operation over the exact
        # accepted handoff, the same original end and the exact
        # caller-held pair.
        result = _run_owned(
            handoff, fx, d, pool, pair, composition=composition_b,
            generator=generator, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        # The complete existing answered result, with the exact
        # response bytes proven byte-identical against the
        # independent re-derivation through the reviewed owner and
        # wire.
        assert type(result) is par.OnlineAnswerRouteResult
        assert result.request_id == tar.REQUEST_ID
        assert result.status == par.STATUS_SUCCESS
        assert result.payload == tar._expected_answered_bytes(candidate)
        assert 1 <= len(result.payload) <= tar.BYTE_CEILING
        # The one exact caller-held pair: the exact role-specific
        # roots under the operation's original end, the exact
        # handle objects reaching the one store-dependent owner
        # call, and the derived store's genuine loaded container.
        assert original_calls == [(str(d["store_root"]), end)]
        assert derived_calls == [(str(d["derived_root"]), end)]
        assert pair.end is end and pair._claimed is True
        assert len(owner_calls) == 1
        assert owner_calls[0][0] is state["captures"]["original"]
        assert owner_calls[0][1] is state["captures"]["derived"]
        assert state["captures"]["original"] is pair.original
        assert state["captures"]["derived"] is pair.derived
        assert len(state["loads"]) >= 1
        # One owned model-backed fixture call during the composed
        # run, and zero raw admission inside it.
        assert srv.count(tar.RESPONSES_PATH) == c_srv + 1
        assert admission_calls == []
        # The derived close precedes the original close, both under
        # the same held slot: the pin cleanup already released its
        # custody at the first pair close, and the derived custody
        # already released at the second.
        assert [e[0] for e in state["close_events"]] == [
            "derived", "original"]
        assert all(e[1] == 1 for e in state["close_events"])
        _assert_store_fds(
            state, baseline, state["close_events"][0][2], "original", "derived")
        _assert_store_fds(
            state, baseline, state["close_events"][1][2], "original")
        # Both close observations see the original end and the
        # address entries and capacity unchanged.
        assert all(e[3] == 2 for e in state["close_events"])
        # The strict stage saw both stores closed.
        assert type(stage_state["staged"]) is paw.AnswerWireStaged
        assert stage_state["derived_closed"] is True
        assert stage_state["original_closed"] is True
        # The genuine guard reread the retained policy and
        # published the complete bounded staged cited
        # associations: the exact previously registered address and
        # the unrelated address retain their values byte for byte.
        assert (osa.read_source_address(address_owner, rev, span)
                is stored_exact)
        assert (osa.read_source_address(address_owner,
                                        sel.revision_id, span_u)
                is binding_u)
        assert address_owner.remaining == 2
        assert admission.operation.admission._invalid is False
        # The same policy work as the direct owner run, plus the
        # input owner's one raw application admission and the slot
        # cut's one recheck and the one genuine terminal recheck:
        # no additional capture, admit or match.
        assert counts["capture"] == c_owner["capture"] + 1 + deltas["capture"]
        assert counts["read_selection"] == (
            c_owner["read_selection"] + 1 + deltas["read_selection"] + 2)
        assert counts["admit"] == c_owner["admit"] + 1 + deltas["admit"]
        assert counts["match"] == c_owner["match"] + 1 + deltas["match"]
        # The slot held during the owned work and released exactly
        # once after the owned work and cleanup.
        product_reads = holds[c_hold:]
        assert product_reads[0] == 0
        assert all(v == 1 for v in product_reads[1:])
        assert len(product_reads) == deltas["read_selection"] + 2
        assert pool._active == 0
        assert pool._answer_active == 0
        assert pool._principals == {}
        assert pool._live == set()
        # The pair closed derived then original under its own
        # custody, with the caller-held pair object retained.
        assert pair.derived._closed is True
        assert pair.original._closed is True
        assert pair.derived._owner.fds == set()
        assert pair.original._owner.fds == set()
        _assert_store_fds(state, baseline, _fd_snapshot())
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()
        if owner is not None:
            owner.close()
        if peer is not None:
            peer.close()


def test_owned_withdrawn_policy_after_staging_refuses_generically(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The real staged support withdrawal: the policy withdrawal
    # after the real codec first returned complete bytes is
    # observed by the guarded entry's genuine terminal current-
    # policy recheck, with the original retained record, the
    # unchanged fixed refusal, the pair already closed derived
    # then original under the held slot and zero prospective
    # addresses.
    stage_state = {"staged": None}
    state = {"fired": False}
    changed_payload_box = {"root": None, "payload": None}

    def withdrawal_hook():
        if stage_state["staged"] is None or state["fired"]:
            return
        staged = stage_state["staged"]
        assert type(staged) is paw.AnswerWireStaged
        document = json.loads(staged.payload)
        assert document["request_id"] == tar.REQUEST_ID
        assert document["status"] == paw.STATUS_ANSWERED
        assert document["answer"] == "synthetic answer"
        assert [c["id"] for c in document["citations"]] == ["E1"]
        state["fired"] = True
        tar._publish_selection(changed_payload_box["root"], 2,
                               changed_payload_box["payload"])

    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries, pool) = tsa._world_and_pool(
        retained_proof_world, tmp_path, monkeypatch,
        read_hook=withdrawal_hook)
    # The changed selected publication: the same admitted principal
    # with one exact admitted membership pair withdrawn, a different
    # wire digest.
    first = entries[0]
    withdraw_document = tar.p.admit_record(
        "Scope", first.scope_bytes).document_id
    withdraw = (withdraw_document,
                (first.revision_id, first.source_scope_sha256))
    changed_documents = tar._policy_documents(entries, withdraw=withdraw)
    changed_payload = tar.encode_policy([tar.ANSWER_PRINCIPAL],
                                        changed_documents)
    assert changed_payload != payload
    changed_payload_box.update(root=root, payload=changed_payload)
    srv, generator, _calls, _gcounts = tar._generator(
        server, tar.ANSWERED_JSON, tar.RENDER_CAPACITY)
    transport, client, composition = tar._fresh_rerank(
        tmp_path, "p32-a", definition, runtime)
    transport_b, client_b, composition_b = tar._fresh_rerank(
        tmp_path, "p32-b", definition, runtime)
    owner = peer = None
    spy_state = _spy_state(pool, counts)
    address_owner = osa.SourceAddressOwner(2)
    spy_state["address_owner"] = address_owner
    pair = None
    try:
        (_, _, owner_handoff, c_owner, deltas) = _reference_owner(
            fx, d, reader, monkeypatch, counts,
            generator=generator, composition=composition,
            plan=plan, annotation_owner=annotation_owner, budget=10000)
        assert type(owner_handoff) is pao.AnswerOwnerHandoff
        assert srv.count(tar.RESPONSES_PATH) == 1
        # The ordinary synthetic answer request through the real
        # input owner under its own original end.
        t1 = time.monotonic()
        end = t1 + 30.0
        owner, peer, handoff, body = tsa._owned_answer_input(reader, end)
        tsa._assert_answer_handoff(handoff, end, body)
        admission = handoff.route_admission
        record = admission.operation.admission
        tar._bind_support_authority(monkeypatch, d["owners"], admission)
        admission_calls = tsa._arm_zero_admission(monkeypatch)
        original_calls, derived_calls = _arm_pair_spies(monkeypatch,
                                                        spy_state)
        pair = ess.ExistingStorePair(end)
        baseline = _fd_snapshot()
        with monkeypatch.context() as cm:
            _arm_staging(cm, stage_state, pair)
            wire = _run_owned(
                handoff, fx, d, pool, pair, composition=composition_b,
                generator=generator, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner)
        # The existing safe generic route failure, without
        # inferring a more specific cause.
        assert type(wire) is prw.RouteRefusalWire
        assert wire == _generic_wire()
        assert original_calls == [(str(d["store_root"]), end)]
        assert derived_calls == [(str(d["derived_root"]), end)]
        # The withdrawal was observed by the guarded entry's
        # genuine terminal current-policy recheck, after the
        # complete staged bytes and the pair close.
        assert state["fired"]
        assert [e[0] for e in spy_state["close_events"]] == [
            "derived", "original"]
        assert all(e[1] == 1 for e in spy_state["close_events"])
        _assert_store_fds(
            spy_state, baseline, spy_state["close_events"][0][2], "original", "derived")
        assert pair.derived._closed is True
        assert pair.original._closed is True
        _assert_store_fds(spy_state, baseline, _fd_snapshot())
        # The same policy work as the direct owner run, plus the
        # input owner's one raw application admission and the slot
        # cut's one recheck and the one genuine terminal recheck.
        assert counts["capture"] == c_owner["capture"] + 1 + deltas["capture"]
        assert counts["read_selection"] == (
            c_owner["read_selection"] + 1 + deltas["read_selection"] + 2)
        assert counts["admit"] == c_owner["admit"] + 1 + deltas["admit"]
        assert counts["match"] == c_owner["match"] + 1 + deltas["match"]
        # The original retained record: the observed withdrawal
        # latches the admission invalid under its preserved
        # original end, and the later rechecks at the exhausted
        # end refuse without a further selection read.
        c_read = counts["read_selection"]
        with monkeypatch.context() as cm:
            cm.setattr(ppr, "time", SimpleNamespace(monotonic=lambda: end))
            assert record.recheck(deadline_ms=1000) is False
            assert record._invalid is True
            assert record.recheck(deadline_ms=1000) is False
        assert record._end == end
        assert counts["read_selection"] == c_read
        # Nothing published: zero prospective addresses, one slot
        # release.
        assert address_owner.remaining == 2
        assert pool._active == 0
        assert pool._answer_active == 0
        assert pool._live == set()
        assert admission_calls == []
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()
        if owner is not None:
            owner.close()
        if peer is not None:
            peer.close()


def test_owned_insufficient_releases_the_pair_before_terminal_policy(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The insufficient witness: the bounded budget under the
    # admitted source count keeps the existing bounded no-answer
    # result, with the pair released derived then original before
    # the terminal policy observation, no guarded address
    # transaction and no gateway dispatch for genuinely
    # insufficient evidence.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries, pool) = tsa._world_and_pool(
        retained_proof_world, tmp_path, monkeypatch)
    srv, generator, _calls, _gcounts = tar._generator(
        server, tar.ANSWERED_JSON, tar.RENDER_CAPACITY)
    transport, client, composition = tar._fresh_rerank(
        tmp_path, "p33-a", definition, runtime)
    transport_b, client_b, composition_b = tar._fresh_rerank(
        tmp_path, "p33-b", definition, runtime)
    owner = peer = None
    state = _spy_state(pool, counts)
    stage_state = {"staged": None}
    pair = None
    try:
        # The held snapshot has evidence, but the bounded budget is
        # under the admitted source count, so no answer is
        # fabricated and no generation starts.
        (_, _, owner_handoff, c_owner, deltas) = _reference_owner(
            fx, d, reader, monkeypatch, counts,
            generator=generator, composition=composition,
            plan=plan, annotation_owner=annotation_owner, budget=1)
        assert type(owner_handoff) is ar.InsufficientResultCandidate
        assert owner_handoff.reason == tar.packs.INSUFF_EVIDENCE
        assert srv.count(tar.RESPONSES_PATH) == 0
        address_owner = osa.SourceAddressOwner(2)
        state["address_owner"] = address_owner
        # The ordinary synthetic answer request through the real
        # input owner under its own original end.
        t1 = time.monotonic()
        end = t1 + 30.0
        owner, peer, handoff, body = tsa._owned_answer_input(reader, end)
        tsa._assert_answer_handoff(handoff, end, body)
        admission = handoff.route_admission
        tar._bind_support_authority(monkeypatch, d["owners"], admission)
        admission_calls = tsa._arm_zero_admission(monkeypatch)
        original_calls, derived_calls = _arm_pair_spies(monkeypatch, state)
        pair = ess.ExistingStorePair(end)
        _arm_staging(monkeypatch, stage_state, pair)
        baseline = _fd_snapshot()
        # The bounded owned serving answer operation over the
        # exact accepted handoff and the same original end.
        result = _run_owned(
            handoff, fx, d, pool, pair, composition=composition_b,
            generator=generator, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner, budget=1)
        assert type(result) is par.OnlineAnswerRouteResult
        assert result.request_id == tar.REQUEST_ID
        assert result.status == par.STATUS_SUCCESS
        # The complete distinct staged wire shape, proven
        # byte-identical against the independent re-derivation.
        assert result.payload == tar._expected_insufficient_bytes(
            owner_handoff)
        assert 1 <= len(result.payload) <= tar.BYTE_CEILING
        # The pair released derived then original under the held
        # slot, before the terminal policy observation: the close
        # observation saw one fewer selection read than the
        # terminal release's genuine recheck.
        assert original_calls == [(str(d["store_root"]), end)]
        assert derived_calls == [(str(d["derived_root"]), end)]
        assert [e[0] for e in state["close_events"]] == [
            "derived", "original"]
        assert all(e[1] == 1 for e in state["close_events"])
        _assert_store_fds(
            state, baseline, state["close_events"][0][2], "original", "derived")
        assert (state["close_events"][0][4]
                == counts["read_selection"] - 1)
        assert pair.derived._closed is True
        assert pair.original._closed is True
        _assert_store_fds(state, baseline, _fd_snapshot())
        # The strict stage saw both stores closed.
        assert type(stage_state["staged"]) is paw.AnswerWireStaged
        assert stage_state["derived_closed"] is True
        assert stage_state["original_closed"] is True
        # No generation started, zero raw admission inside the
        # composed run, no guarded address transaction.
        assert srv.count(tar.RESPONSES_PATH) == 0
        assert admission_calls == []
        assert address_owner.remaining == 2
        assert admission.operation.admission._invalid is False
        # The same policy work as the direct owner run, plus the
        # input owner's one raw application admission and the slot
        # cut's one recheck and the one genuine terminal recheck.
        assert counts["capture"] == c_owner["capture"] + 1 + deltas["capture"]
        assert counts["read_selection"] == (
            c_owner["read_selection"] + 1 + deltas["read_selection"] + 2)
        assert counts["admit"] == c_owner["admit"] + 1 + deltas["admit"]
        assert counts["match"] == c_owner["match"] + 1 + deltas["match"]
        assert pool._active == 0
        assert pool._answer_active == 0
        assert pool._principals == {}
        assert pool._live == set()
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()
        if owner is not None:
            owner.close()
        if peer is not None:
            peer.close()


def test_owned_rejected_boundaries_refuse_before_any_owned_open(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The invalid or mixed resource-form, mismatched original end,
    # not-ready and full-slot controls: each rejected boundary
    # keeps its existing fixed refusal with zero owned opens, no
    # model work and the caller's exact empty pair retained.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries, pool) = tsa._world_and_pool(
        retained_proof_world, tmp_path, monkeypatch)
    srv, generator, _calls, _gcounts = tar._generator(
        server, tar.ANSWERED_JSON, tar.RENDER_CAPACITY)
    transport, client, composition = tar._fresh_rerank(
        tmp_path, "p34-a", definition, runtime)
    transport_b, client_b, composition_b = tar._fresh_rerank(
        tmp_path, "p34-b", definition, runtime)
    owner = peer = None
    owner_short = peer_short = None
    pre = None
    state = _spy_state(pool, counts)
    address_owner = osa.SourceAddressOwner(2)
    state["address_owner"] = address_owner
    original_calls, derived_calls = _arm_pair_spies(monkeypatch, state)
    try:
        t1 = time.monotonic()
        end = t1 + 30.0
        owner, peer, handoff, body = tsa._owned_answer_input(reader, end)
        tsa._assert_answer_handoff(handoff, end, body)
        admission = handoff.route_admission
        tar._bind_support_authority(monkeypatch, d["owners"], admission)
        # The wrong resource form: the owned mode is refused before
        # any owned open.
        out = _run_owned(
            handoff, fx, d, pool, "not-a-pair",
            composition=composition_b, generator=generator, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        assert out == _generic_wire()
        assert original_calls == [] and derived_calls == []
        assert srv.count(tar.RESPONSES_PATH) == 0
        # The already claimed pair: a prior refused over-ceiling
        # acquisition claimed it before any typed open, and the
        # owned mode refuses it before any owned open.
        claimed = ess.ExistingStorePair(time.monotonic() + 31.0)
        with pytest.raises(ess.StorePairError):
            claimed.acquire(str(d["store_root"]), str(d["derived_root"]))
        assert claimed._claimed is True
        assert claimed.original is None and claimed.derived is None
        out = _run_owned(
            handoff, fx, d, pool, claimed, composition=composition_b,
            generator=generator, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        assert out == _generic_wire()
        assert original_calls == [] and derived_calls == []
        assert srv.count(tar.RESPONSES_PATH) == 0
        # The non-float pair end: the exact nominal float primitive
        # before any comparison, refused before any owned open.
        bad_float = ess.ExistingStorePair(end)
        bad_float.end = 60
        out = _run_owned(
            handoff, fx, d, pool, bad_float, composition=composition_b,
            generator=generator, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        assert out == _generic_wire()
        assert original_calls == [] and derived_calls == []
        assert srv.count(tar.RESPONSES_PATH) == 0
        # The mismatched original end: the pair's one end must
        # equal the operation's original end, refused before any
        # owned open.
        mismatched = ess.ExistingStorePair(time.monotonic() + 25.0)
        out = _run_owned(
            handoff, fx, d, pool, mismatched, composition=composition_b,
            generator=generator, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        assert out == _generic_wire()
        assert original_calls == [] and derived_calls == []
        assert srv.count(tar.RESPONSES_PATH) == 0
        # The not-ready control: the definite observed expiry of
        # the one original end keeps the owning slot phase's
        # bounded deadline outcome before any owned open.
        end_short = time.monotonic() + 0.25
        (owner_short, peer_short, handoff_short,
         body_short) = tsa._owned_answer_input(reader, end_short)
        tsa._assert_answer_handoff(handoff_short, end_short, body_short)
        time.sleep(0.5)
        spent = ess.ExistingStorePair(end_short)
        out = _run_owned(
            handoff_short, fx, d, pool, spent, composition=composition_b,
            generator=generator, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        assert type(out) is sots.ServingSlotOutcome
        assert out.kind == "serving-slot-deadline-expired"
        assert spent._claimed is False
        assert original_calls == [] and derived_calls == []
        assert srv.count(tar.RESPONSES_PATH) == 0
        assert pool._active == 0
        # The full-slot control: the profile-constrained answer
        # slot already held admits no second answer operation, and
        # the existing finite limit outcome stays the owning slot
        # phase's with the pair untouched.
        pre = sots.admit_serving_operation(admission, pool)
        assert type(pre) is sots.ServingOperationSlot
        assert pool._active == 1
        full = ess.ExistingStorePair(end)
        out = _run_owned(
            handoff, fx, d, pool, full, composition=composition_b,
            generator=generator, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        assert type(out) is sots.ServingSlotOutcome
        assert out.kind == "serving-slot-limit"
        assert full._claimed is False
        assert full.original is None and full.derived is None
        assert original_calls == [] and derived_calls == []
        assert srv.count(tar.RESPONSES_PATH) == 0
        assert address_owner.remaining == 2
    finally:
        if pre is not None:
            pre.release()
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()
        if owner is not None:
            owner.close()
        if peer is not None:
            peer.close()
        if owner_short is not None:
            owner_short.close()
        if peer_short is not None:
            peer_short.close()
    # The pre-held slot released: the pool empty again, with no
    # owned open on any rejected boundary.
    assert pool._active == 0
    assert pool._answer_active == 0
    assert pool._principals == {}
    assert pool._live == set()
    assert original_calls == [] and derived_calls == []
    assert state["close_events"] == []


def test_incomplete_or_mixed_resource_forms_refuse_before_owner_work(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The owned-only answer entry's resource-form boundary: the
    # absent pair with its two role roots, the pair supplied
    # alongside borrowed handles and the partial owned and
    # borrowed forms each keep the existing fixed refusal with
    # zero borrowed owner calls and zero owned acquisitions, no
    # model work and the caller's exact empty pair retained for
    # its later use.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries, pool) = tsa._world_and_pool(
        retained_proof_world, tmp_path, monkeypatch)
    srv, generator, _calls, _gcounts = tar._generator(
        server, tar.ANSWERED_JSON, tar.RENDER_CAPACITY)
    transport_b, client_b, composition_b = tar._fresh_rerank(
        tmp_path, "p39-a", definition, runtime)
    owner = peer = None
    owner_calls = []
    state = _spy_state(pool, counts)
    address_owner = osa.SourceAddressOwner(2)
    state["address_owner"] = address_owner
    original_calls, derived_calls = _arm_pair_spies(monkeypatch, state)

    def no_owner(*args, **kwargs):
        owner_calls.append(1)
        return object()

    def no_publication(*args, **kwargs):
        pytest.fail("incomplete resource form reached strict staging or publication")

    monkeypatch.setattr(pao, "_execute_admitted_online_answer_owner",
                        no_owner)
    monkeypatch.setattr(paw, "stage_answer_response_wire", no_publication)
    monkeypatch.setattr(osa, "register_answer_citations_guarded_at_end", no_publication)
    try:
        t1 = time.monotonic()
        end = t1 + 30.0
        owner, peer, handoff, body = tsa._owned_answer_input(reader, end)
        tsa._assert_answer_handoff(handoff, end, body)
        admission = handoff.route_admission
        stable = admission.operation.admission.grants
        pair = ess.ExistingStorePair(end)
        borrowed_original = object()
        borrowed_derived = object()
        custody = ess.AnswerStoreCustody()
        original_root, derived_root = str(d["store_root"]), str(d["derived_root"])
        owned_fields = dict(originals=None, derived=None, store_pair=None,
                            original_root=original_root, derived_root=derived_root)
        forms = (
            dict(store_pair=None, originals=None, derived=None,
                 original_root=str(d["store_root"]),
                 derived_root=str(d["derived_root"])),
            dict(store_pair=pair, originals=borrowed_original,
                 derived=borrowed_derived,
                 original_root=str(d["store_root"]),
                 derived_root=str(d["derived_root"])),
            dict(store_pair=pair, originals=None, derived=None,
                 original_root=str(d["store_root"]),
                 derived_root=None),
            dict(store_pair=None, originals=borrowed_original,
                 derived=None, original_root=None,
                 derived_root=None),
            owned_fields | dict(store_custody=object()),
            owned_fields | dict(store_custody=object.__new__(ess.AnswerStoreCustody)),
            owned_fields | dict(store_custody=ess.SearchStoreCustody()),
            owned_fields | dict(store_custody=ess.RetainedSpanStoreCustody()),
            owned_fields | dict(store_custody=custody, store_pair=pair),
            owned_fields | dict(store_custody=custody, derived=borrowed_derived),
            owned_fields | dict(store_custody=custody, original_root=None),
            owned_fields | dict(store_custody=custody, derived_root="relative"),
        )
        for form in forms:
            wire = par._execute_admitted_online_answer_route_admitted(
                admission, tar.REQUEST_ID, end=end,
                store_root=str(fx["root"]), encoder=fx["encoder"],
                composition=composition_b,
                expected_snapshot_id=fx["final"],
                expected_generation=2,
                owners=d["owners"], grants=stable,
                restrictions=None, template_id=tar.TEMPLATE_ID,
                policy=v2.POLICY, policy_observation=lambda: v2.POLICY,
                count=1, budget=10000,
                count_sequence=tar._character_count, generator=generator,
                output_reserve=16, deadline_seconds=tar.DEADLINE,
                support_plan=plan, annotation_owner=annotation_owner,
                address_owner=address_owner, byte_ceiling=tar.BYTE_CEILING,
                **form)
            # The one fixed content-free refusal for every
            # incomplete or mixed form, before the borrowed
            # owner entry or the owned pair acquisition.
            assert wire == _generic_wire()
            assert owner_calls == []
            assert original_calls == [] and derived_calls == []
            assert srv.count(tar.RESPONSES_PATH) == 0
            assert state["close_events"] == []
            assert address_owner.remaining == 2
            assert pool._active == 0
        # No owned acquisition was attempted: the caller's exact
        # empty pair stays unclaimed and empty for its later use.
        assert pair._claimed is False
        assert pair.original is None and pair.derived is None
        assert custody.pair is None and not custody._reservation.locked()
    finally:
        client_b.close()
        transport_b.close()
        if owner is not None:
            owner.close()
        if peer is not None:
            peer.close()
    assert pool._active == 0
    assert pool._answer_active == 0
    assert pool._principals == {}
    assert pool._live == set()
    assert original_calls == [] and derived_calls == []
    assert state["close_events"] == []


def test_owned_second_open_fault_keeps_rollback_before_answer_work(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The second-open fault: the genuine derived layout refusal
    # after the original typed open exercises the pair's existing
    # partial rollback with one busy original close before answer
    # work: exactly one lower rollback attempt keeps the same
    # pending original attached for the explicit caller retry,
    # with the fixed safe generic route failure, no answer,
    # staging or address work and one slot release.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries, pool) = tsa._world_and_pool(
        retained_proof_world, tmp_path, monkeypatch)
    srv, generator, _calls, _gcounts = tar._generator(
        server, tar.ANSWERED_JSON, tar.RENDER_CAPACITY)
    transport_b, client_b, composition_b = tar._fresh_rerank(
        tmp_path, "p35-a", definition, runtime)
    owner = peer = None
    # A genuine second-open refusal: an approved directory without
    # the existing derived layout.
    bad_root = tmp_path / "derived-bare"
    bad_root.mkdir(mode=0o700)
    state = _spy_state(pool, counts)
    address_owner = osa.SourceAddressOwner(2)
    state["address_owner"] = address_owner
    # The rollback's original close is the busy fault, so the
    # original stays pending and attached for the explicit caller
    # retry.
    state["faults"]["original"] = "busy"
    stage_state = {"staged": None}
    pair = None
    try:
        t1 = time.monotonic()
        end = t1 + 30.0
        owner, peer, handoff, body = tsa._owned_answer_input(reader, end)
        tsa._assert_answer_handoff(handoff, end, body)
        admission = handoff.route_admission
        tar._bind_support_authority(monkeypatch, d["owners"], admission)
        admission_calls = tsa._arm_zero_admission(monkeypatch)
        original_calls, derived_calls = _arm_pair_spies(monkeypatch, state)
        pair = ess.ExistingStorePair(end)
        _arm_staging(monkeypatch, stage_state, pair)
        baseline = _fd_snapshot()
        wire = _run_owned(
            handoff, fx, d, pool, pair, composition=composition_b,
            generator=generator, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner, derived_root=str(bad_root))
        # The existing safe generic route failure, with the
        # original typed open left pending by the pair's own
        # existing partial rollback before answer work.
        assert wire == _generic_wire()
        assert original_calls == [(str(d["store_root"]), end)]
        assert derived_calls == [(str(bad_root), end)]
        # Exactly one lower rollback attempt under the held slot:
        # the pair's own busy original close, with no second
        # consumer-level attempt after the failed acquisition.
        assert [e[0] for e in state["close_events"]] == ["original"]
        assert all(e[1] == 1 for e in state["close_events"])
        _assert_store_fds(
            state, baseline, state["close_events"][0][2], "original")
        assert pair.derived is None
        assert type(pair.original) is OriginalStore
        # The same pending original handle attached at open stays
        # on the pair for the explicit caller retry.
        assert pair.original is state["captures"]["original"]
        assert pair.original._closed is False
        assert len(pair.original._owner.fds) == 3
        assert pair.original._owner.unknown == set()
        _assert_store_fds(state, baseline, _fd_snapshot(), "original")
        # No answer, staging or address work: zero model work,
        # zero raw admission, no staging or guard work and the
        # registry untouched.
        assert srv.count(tar.RESPONSES_PATH) == 0
        assert admission_calls == []
        assert stage_state["staged"] is None
        assert address_owner.remaining == 2
        assert pool._active == 0
        assert pool._answer_active == 0
        assert pool._principals == {}
        assert pool._live == set()
        # The explicit caller retry: the restored genuine
        # original close releases the known-pending state cleanly.
        pair.original.close = state["real_closes"]["original"]
        pair.release()
        assert pair.original._closed is True
        assert pair.original._owner.fds == set()
        assert pair.original._owner.unknown == set()
        _assert_store_fds(state, baseline, _fd_snapshot())
    finally:
        client_b.close()
        transport_b.close()
        if owner is not None:
            owner.close()
        if peer is not None:
            peer.close()


def test_owned_pending_derived_close_keeps_the_caller_retry_state(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The pending derived close: the owned answer owner and the
    # real pin finish before the bounded close fault, the derived
    # close faults ordinarily while the independent original close
    # completes once, the fixed safe generic route failure keeps
    # zero stage and guard calls with the registry unchanged, and
    # the exact caller-held pair keeps the known-open derived
    # state for the supported later retry.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries, pool) = tsa._world_and_pool(
        retained_proof_world, tmp_path, monkeypatch)
    srv, generator, _calls, _gcounts = tar._generator(
        server, tar.ANSWERED_JSON, tar.RENDER_CAPACITY)
    transport, client, composition = tar._fresh_rerank(
        tmp_path, "p36-a", definition, runtime)
    transport_b, client_b, composition_b = tar._fresh_rerank(
        tmp_path, "p36-b", definition, runtime)
    owner = peer = None
    state = _spy_state(pool, counts)
    state["faults"]["derived"] = "busy"
    address_owner = osa.SourceAddressOwner(2)
    state["address_owner"] = address_owner
    stage_state = {"staged": None}
    pair = None
    held_fds = None
    try:
        (_, _, owner_handoff, _c_owner, _deltas) = _reference_owner(
            fx, d, reader, monkeypatch, counts,
            generator=generator, composition=composition,
            plan=plan, annotation_owner=annotation_owner, budget=10000)
        assert type(owner_handoff) is pao.AnswerOwnerHandoff
        # The ordinary synthetic answer request through the real
        # input owner under its own original end.
        t1 = time.monotonic()
        end = t1 + 30.0
        owner, peer, handoff, body = tsa._owned_answer_input(reader, end)
        tsa._assert_answer_handoff(handoff, end, body)
        admission = handoff.route_admission
        tar._bind_support_authority(monkeypatch, d["owners"], admission)
        admission_calls = tsa._arm_zero_admission(monkeypatch)
        original_calls, derived_calls = _arm_pair_spies(monkeypatch, state)
        pair = ess.ExistingStorePair(end)
        _arm_staging(monkeypatch, stage_state, pair)
        baseline = _fd_snapshot()
        wire = _run_owned(
            handoff, fx, d, pool, pair, composition=composition_b,
            generator=generator, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        # The ordinary pending-close fault keeps the fixed safe
        # generic route failure.
        assert wire == _generic_wire()
        # The owner completed: one genuine gateway dispatch, then
        # the close fault with the independent original close.
        assert srv.count(tar.RESPONSES_PATH) == 2
        assert [e[0] for e in state["close_events"]] == [
            "derived", "original"]
        assert all(e[1] == 1 for e in state["close_events"])
        # The exact caller-held known pending state: the derived
        # store keeps its held custody for the supported retry,
        # the original store closed once.
        assert pair.derived._closed is False
        assert pair.original._closed is True
        assert pair.original._owner.fds == set()
        held_fds = set(pair.derived._owner.fds)
        assert len(held_fds) == 5
        _assert_store_fds(state, baseline, _fd_snapshot(), "derived")
        # Zero stage and guard calls, the registry and capacity
        # unchanged.
        assert stage_state["staged"] is None
        assert address_owner.remaining == 2
        assert admission_calls == []
        assert pool._active == 0
        assert pool._answer_active == 0
        assert pool._principals == {}
        assert pool._live == set()
        # The supported retry: the restored genuine derived close
        # releases the known-open state cleanly.
        pair.derived.close = state["real_closes"]["derived"]
        pair.release()
        assert pair.derived._closed is True
        assert pair.derived._owner.fds == set()
        assert pair.derived._owner.unknown == set()
        _assert_store_fds(state, baseline, _fd_snapshot())
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()
        if owner is not None:
            owner.close()
        if peer is not None:
            peer.close()


def test_owned_interruption_preserves_identity_and_completes_the_closes(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The bounded interruption controls: the earliest actual
    # interruption keeps its identity, the independent close
    # attempts complete, the slot is released exactly once and no
    # prospective addresses appear.
    #
    # Vehicle one: the non-Exception interruption at the first
    # policy read under the held slot, after the pair acquire.
    t0 = time.monotonic()
    end = t0 + 30.0
    pool = sots.ServingOperationSlots(2, 2)
    stop = KeyboardInterrupt("synthetic interruption")
    hook_state = {"raised": False}

    def hold_hook():
        if pool._active == 1 and not hook_state["raised"]:
            hook_state["raised"] = True
            raise stop

    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries, pool) = tsa._world_and_pool(
        retained_proof_world, tmp_path, monkeypatch,
        read_hook=hold_hook, pool=pool)
    srv, generator, _calls, _gcounts = tar._generator(
        server, tar.ANSWERED_JSON, tar.RENDER_CAPACITY)
    transport_b, client_b, composition_b = tar._fresh_rerank(
        tmp_path, "p37-a", definition, runtime)
    owner = peer = None
    state = _spy_state(pool, counts)
    stage_state = {"staged": None}
    pair = None
    try:
        owner, peer, handoff, body = tsa._owned_answer_input(reader, end)
        c_input = dict(counts)
        tsa._assert_answer_handoff(handoff, end, body)
        admission = handoff.route_admission
        tar._bind_support_authority(monkeypatch, d["owners"], admission)
        admission_calls = tsa._arm_zero_admission(monkeypatch)
        original_calls, derived_calls = _arm_pair_spies(monkeypatch, state)
        pair = ess.ExistingStorePair(end)
        _arm_staging(monkeypatch, stage_state, pair)
        baseline = _fd_snapshot()
        with pytest.raises(KeyboardInterrupt) as caught:
            _run_owned(
                handoff, fx, d, pool, pair, composition=composition_b,
                generator=generator, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=osa.SourceAddressOwner(2))
        # The interruption propagated by identity after the
        # original slot release.
        assert caught.value is stop
        assert hook_state["raised"] is True
        assert original_calls == [(str(d["store_root"]), end)]
        assert derived_calls == [(str(d["derived_root"]), end)]
        # The independent close attempts completed under the held
        # slot, derived then original, with the pin already
        # released.
        assert [e[0] for e in state["close_events"]] == [
            "derived", "original"]
        assert all(e[1] == 1 for e in state["close_events"])
        _assert_store_fds(
            state, baseline, state["close_events"][0][2], "original", "derived")
        assert pair.derived._closed is True
        assert pair.original._closed is True
        _assert_store_fds(state, baseline, _fd_snapshot())
        # No model work completed, zero raw admission, no staging,
        # no prospective addresses.
        assert counts["read_selection"] == c_input["read_selection"] + 2
        assert srv.count(tar.RESPONSES_PATH) == 0
        assert admission_calls == []
        assert stage_state["staged"] is None
        assert pool._active == 0
        assert pool._answer_active == 0
        assert pool._principals == {}
        assert pool._live == set()
    finally:
        client_b.close()
        transport_b.close()
        if owner is not None:
            owner.close()
        if peer is not None:
            peer.close()
    #
    # Vehicle two: the non-Exception interruption from the derived
    # close during cleanup, with the owner completed and the
    # independent original close still attempted, over a second
    # bounded current-policy world beside the first vehicle's.
    world_two = tmp_path / "world-two"
    world_two.mkdir(mode=0o700)
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries, pool) = tsa._world_and_pool(
        retained_proof_world, world_two, monkeypatch)
    srv, generator, _calls, _gcounts = tar._generator(
        server, tar.ANSWERED_JSON, tar.RENDER_CAPACITY)
    transport, client, composition = tar._fresh_rerank(
        tmp_path, "p37-c", definition, runtime)
    transport_b, client_b, composition_b = tar._fresh_rerank(
        tmp_path, "p37-b", definition, runtime)
    owner = peer = None
    state = _spy_state(pool, counts)
    sentinel = KeyboardInterrupt("cleanup interruption witness")
    state["faults"]["derived"] = "interrupt"
    state["sentinel"] = sentinel
    address_owner = osa.SourceAddressOwner(2)
    state["address_owner"] = address_owner
    stage_state = {"staged": None}
    pair = None
    try:
        (_, _, owner_handoff, _c_owner, _deltas) = _reference_owner(
            fx, d, reader, monkeypatch, counts,
            generator=generator, composition=composition,
            plan=plan, annotation_owner=annotation_owner, budget=10000)
        assert type(owner_handoff) is pao.AnswerOwnerHandoff
        t1 = time.monotonic()
        end2 = t1 + 30.0
        owner, peer, handoff, body = tsa._owned_answer_input(reader, end2)
        tsa._assert_answer_handoff(handoff, end2, body)
        admission = handoff.route_admission
        tar._bind_support_authority(monkeypatch, d["owners"], admission)
        admission_calls = tsa._arm_zero_admission(monkeypatch)
        original_calls, derived_calls = _arm_pair_spies(monkeypatch, state)
        pair = ess.ExistingStorePair(end2)
        _arm_staging(monkeypatch, stage_state, pair)
        baseline = _fd_snapshot()
        with pytest.raises(KeyboardInterrupt) as caught:
            _run_owned(
                handoff, fx, d, pool, pair, composition=composition_b,
                generator=generator, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner)
        # The cleanup interruption kept its identity over the
        # completed owner, with the independent original close
        # completed and the slot released exactly once.
        assert caught.value is sentinel
        assert original_calls == [(str(d["store_root"]), end2)]
        assert derived_calls == [(str(d["derived_root"]), end2)]
        assert pair.derived._closed is True
        assert pair.original._closed is True
        _assert_store_fds(state, baseline, _fd_snapshot())
        assert srv.count(tar.RESPONSES_PATH) == 2
        assert stage_state["staged"] is None
        assert admission_calls == []
        assert address_owner.remaining == 2
        assert pool._active == 0
        assert pool._answer_active == 0
        assert pool._principals == {}
        assert pool._live == set()
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()
        if owner is not None:
            owner.close()
        if peer is not None:
            peer.close()


def test_owned_crossed_clock_keeps_the_cleanup_fault_and_deadline_contracts(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The crossed-clock controls under the bounded polling clock:
    # the pending close and crossed clock keep the cleanup fault
    # contract and the pending handle, and the clean close with
    # the definite original end crossing gives the existing
    # deadline refusal with zero staging or registry work.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries, pool) = tsa._world_and_pool(
        retained_proof_world, tmp_path, monkeypatch)
    # The one bounded polling clock is established before the
    # generator, so the guarded generator and the dispatching
    # witnesses share the exact armed end instead of drifting on
    # the wall clock.
    clock = _armed_clock()
    # Each dispatching case below takes its own fresh bound client,
    # as the owner's single retained-query dispatch is admitted by
    # that client alone, and no reference re-derivation is needed:
    # both controls are fixed wire rows with zero staging or
    # registry work, so the bounded proof holds the two owned runs
    # under the existing CPU bound.
    scenario = tar.loopback_scenario(
        server, answer_text=tar.ANSWERED_JSON)
    config = tar.make_config(scenario.url)
    fp = tar.gateway_backend_fingerprint(config.route)
    observe, _calls, _gcounts = tar.make_observe(tar.RENDER_CAPACITY, fp)
    generator = tar._guarded_generator(config, observe=observe,
                                       capacity=tar.RENDER_CAPACITY,
                                       clock=clock)
    transport_b, client_b, composition_b = tar._fresh_rerank(
        tmp_path, "p38-b", definition, runtime)
    transport_c, client_c, composition_c = tar._fresh_rerank(
        tmp_path, "p38-c", definition, runtime)
    owner = peer = None
    state = _spy_state(pool, counts)
    address_owner = osa.SourceAddressOwner(2)
    state["address_owner"] = address_owner
    stage_state = {"staged": None}
    pair = None
    try:
        #
        # Case one: the pending close and the crossed clock keep
        # the cleanup fault contract and the pending handle, not
        # the deadline refusal.
        monkeypatch.setattr(time, "monotonic", clock)
        state["clock"] = clock
        state["faults"]["derived"] = "advance-busy"
        end = clock() + 30.0
        owner, peer, handoff, body = tsa._owned_answer_input(reader, end)
        tsa._assert_answer_handoff(handoff, end, body)
        admission = handoff.route_admission
        tar._bind_support_authority(monkeypatch, d["owners"], admission)
        original_calls, derived_calls = _arm_pair_spies(monkeypatch, state)
        pair = ess.ExistingStorePair(end)
        _arm_staging(monkeypatch, stage_state, pair)
        baseline = _fd_snapshot()
        wire = _run_owned(
            handoff, fx, d, pool, pair, composition=composition_b,
            generator=generator, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        # The ordinary pending-close fault keeps the fixed safe
        # generic route failure, not the deadline refusal, even
        # though the original end has crossed.
        assert wire == _generic_wire()
        assert original_calls == [(str(d["store_root"]), end)]
        assert derived_calls == [(str(d["derived_root"]), end)]
        assert pair.derived._closed is False
        assert pair.original._closed is True
        assert len(pair.derived._owner.fds) == 5
        _assert_store_fds(state, baseline, _fd_snapshot(), "derived")
        assert stage_state["staged"] is None
        assert address_owner.remaining == 2
        assert pool._active == 0
        assert pool._live == set()
        # The supported retry releases the known-open state after
        # the clock crossing, under the same bounded clock: the
        # exact five derived handle numbers are all closed.
        pair.derived.close = state["real_closes"]["derived"]
        pair.release()
        assert pair.derived._closed is True
        assert pair.derived._owner.fds == set()
        _assert_store_fds(state, baseline, _fd_snapshot())
        owner.close()
        peer.close()
        owner = peer = None
        #
        # Case two: the clean close with the definite original end
        # crossing under the same bounded clock keeps the existing
        # deadline refusal with zero staging or registry work.
        # The second dispatching witness takes its own fresh bound
        # client, as the owner's single retained-query dispatch is
        # admitted by that client alone.
        state = _spy_state(pool, counts)
        state["address_owner"] = address_owner
        state["clock"] = clock
        state["faults"]["derived"] = "advance-clean"
        end2 = clock() + 30.0
        (owner, peer, handoff,
         body) = tsa._owned_answer_input(reader, end2)
        tsa._assert_answer_handoff(handoff, end2, body)
        admission = handoff.route_admission
        tar._bind_support_authority(monkeypatch, d["owners"], admission)
        original_calls, derived_calls = _arm_pair_spies(monkeypatch, state)
        pair = ess.ExistingStorePair(end2)
        stage_state = {"staged": None}
        _arm_staging(monkeypatch, stage_state, pair)
        baseline = _fd_snapshot()
        wire = _run_owned(
            handoff, fx, d, pool, pair, composition=composition_c,
            generator=generator, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        # The definite observed crossing after the clean release
        # keeps the existing definite deadline cause before strict
        # staging or any registry work.
        assert wire == prw.RouteRefusalWire(
            504, "deadline-exceeded", "deadline exceeded",
            tar.REQUEST_ID, None)
        assert original_calls == [(str(d["store_root"]), end2)]
        assert derived_calls == [(str(d["derived_root"]), end2)]
        assert pair.derived._closed is True
        assert pair.original._closed is True
        assert pair.derived._owner.fds == set()
        assert pair.original._owner.fds == set()
        _assert_store_fds(state, baseline, _fd_snapshot())
        assert stage_state["staged"] is None
        assert address_owner.remaining == 2
        assert pool._active == 0
        assert pool._live == set()
    finally:
        client_b.close()
        transport_b.close()
        client_c.close()
        transport_c.close()
        if owner is not None:
            owner.close()
        if peer is not None:
            peer.close()


@pytest.fixture
def custody_answer_world(retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     _, _, counts, entries, pool) = tsa._world_and_pool(retained_proof_world, tmp_path, monkeypatch)
    gateway, generator, _, _ = tar._generator(server, tar.ANSWERED_JSON, tar.RENDER_CAPACITY)
    transport, client, composition = tar._fresh_rerank(
        tmp_path, "answer-custody", definition, runtime,
    )
    try:
        registry = osa.SourceAddressOwner(2)
        state = _spy_state(pool, counts)
        state["address_owner"] = registry
        opens = _arm_pair_spies(monkeypatch, state)
        yield SimpleNamespace(
            fx=fx, d=d, reader=reader, plan=plan, annotation_owner=annotation_owner, pool=pool,
            registry=registry, state=state, opens=opens, generator=generator, gateway=gateway,
            composition=composition, entries=entries,
        )
    finally:
        client.close()
        transport.close()


def _custody_answer(world, custody, handoff, patch):
    with patch.context() as support:
        tar._bind_support_authority(support, world.d["owners"], handoff.route_admission)
        return _run_owned(
            handoff, world.fx, world.d, world.pool, None, composition=world.composition,
            generator=world.generator, plan=world.plan, annotation_owner=world.annotation_owner,
            address_owner=world.registry, store_custody=custody,
        )


def _assert_custody_slot_released(world):
    assert world.pool._active == world.pool._answer_active == 0
    assert world.pool._live == set() and world.pool._principals == {}


def _read_custody_citation(world, answer, answer_end, tmp_path, monkeypatch):
    citation, = json.loads(answer.payload)["citations"]
    revision = citation["document_revision"]
    span_id = citation["source_path"].rsplit("/", 1)[1]
    binding = osa.read_source_address(world.registry, revision, span_id)
    assert type(binding) is osa.SourceAddressBinding
    principal = (tspan.PRINCIPAL_ID, tspan.VERIFIER, tspan.OPERATIONS_SRC, tspan.CORPORA,
                 ("1",), tspan.LABELS)
    _, _, reader, _ = tar._install_policy_world(
        tmp_path, monkeypatch, "policy-answer-custody-span", principal,
        tar._policy_documents(world.entries),
    )
    span_end = time.monotonic() + 25.0
    assert span_end is not answer_end
    owner, peer = tspan._pair()
    with owner, peer:
        owner.settimeout(1.25)
        peer.sendall(tspan._span_head(citation["source_path"], tspan.AUTH))
        handoff = tspan._input_call(owner, reader, end=span_end)
        assert handoff.end is span_end and handoff.route_admission is None
        span = source_span.read_online_serving_source_span(
            handoff, world.registry, world.d["store"], world.d["derived"],
            str(world.fx["root"]), reader, request_id=tspan.SPAN_REQUEST_ID,
            byte_ceiling=tar.BYTE_CEILING, end=span_end, owners=world.d["owners"],
            grants=tar.GRANTS_OK, restrictions=None, template_id=tar.TEMPLATE_ID,
            policy=v2.POLICY, policy_observation=lambda: v2.POLICY,
        )
    assert span.status == tspan.psor.STATUS_SUCCESS
    document = json.loads(span.payload)
    assert document["request_id"] == tspan.SPAN_REQUEST_ID
    assert document["snapshot_id"] == world.fx["final"] and document["revision_id"] == revision
    expected_span, = citation["source_spans"]
    block = world.d["alpha_block"]
    assert expected_span["block_id"] == block.block_id
    assert document["source_span"] == {**expected_span, "anchor": block.anchor}
    assert document["excerpt"] == block.text[expected_span["start"]:expected_span["end"]]


@pytest.mark.parametrize("case", ("answered", "clean-cutoff", "failed-settlement-later-retry"))
def test_answer_custody_gates_publication_on_its_own_settlement(
    custody_answer_world, tmp_path, monkeypatch, case,
):
    world = custody_answer_world
    custody = ess.AnswerStoreCustody()
    end = time.monotonic() + 30.0
    phases, pairs, confirmations, owner_calls = [], [], [], []
    real_attach, real_settle = custody.attach, custody.settle
    real_confirm = custody._confirmed_clean
    real_pin_close = pin.PinOwner.close
    real_stage = paw.stage_answer_response_wire
    real_register = osa.register_answer_citations_guarded_at_end
    real_clock = time.monotonic
    _observe_owner(monkeypatch, owner_calls)

    def attach(pair):
        assert world.pool._answer_active == 1 and world.opens == ([], [])
        assert type(pair) is ess.ExistingStorePair and pair.end is end
        assert pair.original is pair.derived is None and not pair._claimed
        real_attach(pair)
        pairs.append(pair)
        phases.append("attach")

    def close_pin(owner):
        pair, = pairs
        assert (owner.originals, owner.derived) == (pair.original, pair.derived)
        assert world.pool._answer_active == 1 and world.state["close_events"] == []
        real_pin_close(owner)
        assert owner.state == "CLOSED"
        phases.append("pin-close")

    def confirm(pair):
        assert custody._reservation.locked() and pair is pairs[0]
        confirmations.append(pair)
        if case == "failed-settlement-later-retry" and len(confirmations) == 1:
            raise OSError("bounded confirmation observation fault")
        return real_confirm(pair)

    def settle():
        pair, = pairs
        assert world.pool._answer_active == 1 and owner_calls == [(pair.original, pair.derived)]
        assert phases == ["attach", "pin-close"]
        assert [event[0] for event in world.state["close_events"]] == ["derived", "original"]
        assert pair.original._closed and pair.derived._closed and world.registry.remaining == 2
        confirmed = real_settle()
        phases.append("settle")
        if case == "failed-settlement-later-retry":
            assert confirmed is False and custody.pair is pair
            assert not custody._reservation.locked()
            custody.retry_release()
            assert confirmations == [pair, pair]
            phases.append("later-retry")
        else:
            assert confirmed is True
        assert custody.pair is None
        return confirmed

    def stage(*args, **kwargs):
        assert custody.pair is None and phases[-1] == "settle"
        assert world.registry.remaining == 2 and world.pool._answer_active == 1
        phases.append("stage")
        return real_stage(*args, **kwargs)

    def register(owner, answer, pack, request_id, admission, operation, record, ids, cutoff):
        assert phases[-1] == "stage" and owner is world.registry and cutoff is end
        assert world.pool._answer_active == 1 and owner.remaining == 2
        phases.append("register")
        return real_register(
            owner, answer, pack, request_id, admission, operation, record, ids, cutoff,
        )

    def clock():
        if case == "clean-cutoff" and phases[-1:] == ["settle"]:
            return end
        return real_clock()

    monkeypatch.setattr(custody, "attach", attach)
    monkeypatch.setattr(pin.PinOwner, "close", close_pin)
    monkeypatch.setattr(custody, "_confirmed_clean", confirm)
    monkeypatch.setattr(custody, "settle", settle)
    monkeypatch.setattr(paw, "stage_answer_response_wire", stage)
    monkeypatch.setattr(osa, "register_answer_citations_guarded_at_end", register)
    monkeypatch.setattr(par, "time", SimpleNamespace(monotonic=clock))
    owner, peer, handoff, body = tsa._owned_answer_input(world.reader, end)
    with owner, peer:
        tsa._assert_answer_handoff(handoff, end, body)
        result = _custody_answer(world, custody, handoff, monkeypatch)

    _assert_custody_slot_released(world)
    assert world.opens == (
        [(str(world.d["store_root"]), end)], [(str(world.d["derived_root"]), end)],
    )
    assert world.opens[0][0][1] is world.opens[1][0][1] is end
    assert world.gateway.count(tar.RESPONSES_PATH) == 1
    assert len(pairs) == 1 and custody.pair is None and not custody._reservation.locked()
    if case == "answered":
        assert type(result) is par.OnlineAnswerRouteResult and result.status == par.STATUS_SUCCESS
        assert phases == ["attach", "pin-close", "settle", "stage", "register"]
        assert world.registry.remaining == 1
        _read_custody_citation(world, result, end, tmp_path, monkeypatch)
    elif case == "clean-cutoff":
        assert result == prw.RouteRefusalWire(
            504, "deadline-exceeded", "deadline exceeded", tar.REQUEST_ID, None,
        )
        assert phases == ["attach", "pin-close", "settle"] and world.registry.remaining == 2
    else:
        assert result == _generic_wire()
        assert phases == ["attach", "pin-close", "settle", "later-retry"]
        assert world.registry.remaining == 2


def test_answer_custody_keeps_one_pending_pair_and_the_existing_full_slot_priority(
    custody_answer_world, monkeypatch,
):
    world = custody_answer_world
    custody = ess.AnswerStoreCustody()
    attempts, owner_calls = [], []
    real_reserve = custody.reserve
    _observe_owner(monkeypatch, owner_calls)
    world.state["faults"]["derived"] = "busy"

    def reserve():
        assert world.pool._answer_active == 1
        attempts.append(custody.pair)
        real_reserve()

    def no_publication(*args, **kwargs):
        pytest.fail("pending pair reached strict staging or publication")

    monkeypatch.setattr(custody, "reserve", reserve)
    monkeypatch.setattr(paw, "stage_answer_response_wire", no_publication)
    monkeypatch.setattr(osa, "register_answer_citations_guarded_at_end", no_publication)
    # This custody test uses exact admission intervals. The real loopback
    # exchange and cleanup remain under the external test runner's bounds.
    clock = _armed_clock()
    config = tar.make_config(world.gateway.url)
    fingerprint = tar.gateway_backend_fingerprint(config.route)
    observe, _, _ = tar.make_observe(tar.RENDER_CAPACITY, fingerprint)
    world.generator = tar._guarded_generator(
        config, observe=observe, capacity=tar.RENDER_CAPACITY, clock=clock,
    )
    with monkeypatch.context() as scoped:
        scoped.setattr(time, "monotonic", clock)
        end = clock() + 30.0
        owner, peer, handoff, _ = tsa._owned_answer_input(world.reader, end)
        with owner, peer:
            assert _custody_answer(world, custody, handoff, monkeypatch) == _generic_wire()

        pending = custody.pair
        assert type(pending) is ess.ExistingStorePair and pending.end is end
        assert pending.original._closed and pending.original._owner.fds == set()
        assert not pending.derived._closed and pending.derived._owner.fds
        assert not custody._reservation.locked()
        _assert_custody_slot_released(world)

        clock.advance(1.0)
        next_end = clock() + 30.0
        owner, peer, handoff, _ = tsa._owned_answer_input(world.reader, next_end)
        with owner, peer:
            held = sots.admit_serving_operation(handoff.route_admission, world.pool)
            assert type(held) is sots.ServingOperationSlot
            try:
                assert _custody_answer(world, custody, handoff, monkeypatch) is sots._LIMIT_OUTCOME
                assert attempts == [None] and world.pool._answer_active == 1
            finally:
                held.release()
            assert _custody_answer(world, custody, handoff, monkeypatch) == _generic_wire()

        assert attempts == [None, pending] and custody.pair is pending
        assert [len(calls) for calls in world.opens] == [1, 1]
        assert len(owner_calls) == world.gateway.count(tar.RESPONSES_PATH) == 1
        assert world.registry.remaining == 2
        assert [event[0] for event in world.state["close_events"]] == ["derived", "original"]
        _assert_custody_slot_released(world)
        pending.derived.close = world.state["real_closes"]["derived"]
        custody.retry_release()
        assert custody.pair is None and pending.derived._closed
        assert pending.derived._owner.fds == set() and not custody._reservation.locked()


def test_answer_custody_keeps_uncertain_close_and_first_interruption(
    custody_answer_world, monkeypatch,
):
    world = custody_answer_world
    custody = ess.AnswerStoreCustody()
    fault = KeyboardInterrupt("bounded answer pin interruption")
    cleanup_fault = SystemExit("bounded answer numerical close interruption")
    hits = []
    real_derived_close = derived_store.Store.close
    real_close = os.close

    def interrupted_pin(*args, **kwargs):
        raise fault

    def uncertain_close(store):
        target = min(store._owner.fds)

        def interrupted(fd):
            if fd == target:
                hits.append(fd)
                real_close(fd)
                raise cleanup_fault
            return real_close(fd)

        with monkeypatch.context() as patch:
            patch.setattr(os, "close", interrupted)
            return real_derived_close(store)

    def no_publication(*args, **kwargs):
        pytest.fail("interrupted answer reached strict staging or publication")

    monkeypatch.setattr(pin.PinOwner, "_acquire_admitted_online_route", interrupted_pin)
    monkeypatch.setattr(derived_store.Store, "close", uncertain_close)
    monkeypatch.setattr(paw, "stage_answer_response_wire", no_publication)
    monkeypatch.setattr(osa, "register_answer_citations_guarded_at_end", no_publication)
    end = time.monotonic() + 30.0
    owner, peer, handoff, _ = tsa._owned_answer_input(world.reader, end)
    with owner, peer, pytest.raises(KeyboardInterrupt) as caught:
        _custody_answer(world, custody, handoff, monkeypatch)

    assert caught.value is fault
    owning_names = {
        "_execute_online_serving_answer_store_pair",
        "_execute_admitted_online_answer_route_admitted",
        "_release_admitted_online_answer", "_execute_owned_answer_owner",
    }
    observed = set()
    trace = fault.__traceback__
    while trace is not None:
        frame = trace.tb_frame
        if frame.f_code.co_name in owning_names:
            observed.add(frame.f_code.co_name)
            assert all(frame.f_locals[name] is None for name in (
                "store_custody", "store_pair", "original_root", "derived_root", "store_root",
            ))
        trace = trace.tb_next
    assert observed == owning_names
    pending = custody.pair
    assert type(pending) is ess.ExistingStorePair and len(hits) == 1
    assert pending.original._closed and pending.original._owner.fds == set()
    assert pending.derived._closed and pending.derived._owner.fds == set()
    assert pending.derived._owner.unknown == set(hits) and not custody._reservation.locked()

    def retry_close(fd):
        assert fd not in hits
        return real_close(fd)

    with monkeypatch.context() as patch:
        patch.setattr(os, "close", retry_close)
        with pytest.raises(ess.StorePairError):
            custody.retry_release()
    assert custody.pair is pending and pending.derived._owner.unknown == set(hits)
    assert world.registry.remaining == 2 and world.gateway.count(tar.RESPONSES_PATH) == 0
    _assert_custody_slot_released(world)
