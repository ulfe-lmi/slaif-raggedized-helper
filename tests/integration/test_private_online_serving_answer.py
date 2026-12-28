"""Bounded trusted serving answer operation witnesses (objective
014, PAR-014-SERVING-ACCEPTED-ANSWER-OPERATION-A).

One private bounded composition
(``private_online_serving_answer.
execute_online_serving_answer``) of the accepted input owner's exact
answer handoff (``private_online_serving_input.
read_online_serving_input``), the existing bounded serving operation
slot (``private_online_serving_slots.admit_serving_operation``) and
the already-admitted guarded answer entry
(``private_online_answer_route.
_execute_admitted_online_answer_route_admitted``): the ordinary
synthetic answer request is read through the real input owner over
the owned connected socketpair, its exact handoff reaches the slot
owner and the already-admitted answer entry under the same original
end, one owned model-backed fixture call, the full citation batch
under the guarded registry and one slot release after the owned work
and cleanup.  The focused witnesses reuse the reusable retained proof
world and the existing controlled loopback worker fixture under the
genuine answer route principal: the answered success with one raw
application admission, the same request and original end, the exact
response bytes proven byte-identical against the independent
re-derivation through the reviewed owner and wire, the complete
server-assigned address batch with the previously registered exact
and unrelated addresses retaining their values, and the slot held
during the owned work by the witness's per-read observation and
released exactly once after it; the real insufficient case producing
its existing complete no-answer result with no generation started
and no new address; the bounded handoff faults (the mismatched or
non-primitive original end, the absent route outcome and the
non-primitive recorded identity), the definite observed expiry and
the actual full-slot control stopping before any answer work with
the pool untouched or the slot cut's one recheck only; the cleanup
control keeping the fixed 502 provider-failure row with the original
slot release after cleanup; and the non-Exception interruption
during the slot-held owned work propagating by identity with the
original slot release and no model work completed.  All synthetic and
offline: the owned socket-pair input and the cached synthetic
fixtures are the only execution.  Bounded pytest in owned scratch:
wall 120 s, CPU 60 s, address space 1 GiB, one thread.
Baseline NOT_RUN.  DHA NONE.
"""

from dataclasses import replace
import json
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    TEMPLATE_ID,
)
from test_private_evidence_retained_fixture import (  # noqa: E402
    retained_proof_world,  # noqa: F401
)
from test_evidence_original_support import (  # noqa: E402
    support_world,  # noqa: F401
)
import test_private_online_answer_route as tar  # noqa: E402
import test_private_online_serving_input as sir  # noqa: E402

from slaif_raggedized_helper import (  # noqa: E402
    citation_registry as cr,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_evidence_pack as packs,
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
    private_online_http_envelope as hpe,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_operation_admission as pooa,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_refusal_wire as prw,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_request as por,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_request_body as rob,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_route_admission as pra,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_address as osa,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_request as ppr,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_answer as psa,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_input as sio,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_slots as sots,
)


def _world_and_pool(retained_proof_world, tmp_path, monkeypatch,  # noqa: F811
                    *, read_hook=None, pool=None):
    # One genuine current-policy answer world over the retained proof
    # fixture, plus the witness's bounded serving operation pool
    # created before the policy world so the optional per-read hook
    # can observe the pool state on every policy read.
    if pool is None:
        pool = sots.ServingOperationSlots(2, 2)
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = tar._witness_world(
        retained_proof_world, tmp_path, monkeypatch,
        read_hook=read_hook)
    return (fx, d, reader, plan, annotation_owner, definition,
            runtime, root, payload, counts, entries, pool)


def _owned_answer_input(reader, end):
    # One ordinary synthetic answer request through the real input
    # owner over the owned connected socketpair: the exact admitted
    # head and body in one owned send under the same original end,
    # with the complete body buffered in the one read.
    body = json.dumps(tar._answer_doc()).encode("utf-8")
    owner, peer = sir._pair()
    owner.settimeout(1.25)
    peer.sendall(
        sir._answer_head(body, auth=b"Bearer " + tar.SUPPLIED) + body)
    handoff = sio.read_online_serving_input(
        owner,
        end=end,
        head_bound_bytes=sir.HEAD_BOUND,
        read_bound_bytes=sir.HEAD_BOUND,
        body_ceiling_bytes=sir.CEILING,
        request_id=tar.REQUEST_ID,
        reader=reader,
        max_result_count=tar.MAX_RESULT_COUNT,
        supported_retrieval_modes=tar.MODES,
        supported_response_languages=tar.LANGUAGES,
    )
    return owner, peer, handoff, body


def _assert_answer_handoff(handoff, end, body):
    # The exact answer handoff from the accepted input owner: the
    # admitted answer envelope with its complete body consumption,
    # the same original end, the exact admitted route outcome and
    # the exact converted supplied form.
    assert type(handoff) is sio.ServingInputHandoff
    assert handoff.envelope.route is hpe.HTTPRouteKind.ANSWER
    assert handoff.envelope.method == "POST"
    assert handoff.envelope.body_length == len(body)
    assert handoff.end == end
    assert handoff.consumed_prefix_bytes == len(body)
    assert handoff.unconsumed_suffix == b""
    assert handoff.supplied_form == tar.SUPPLIED
    admission = handoff.route_admission
    assert type(admission) is pra.OnlineRouteAdmission
    assert admission.route is rob.OnlineRoute.ANSWER
    assert admission.request_id == tar.REQUEST_ID
    assert admission.end == end
    assert type(admission.request) is por.OnlineAnswerRequest
    assert admission.request.question == tar.DOC
    assert type(admission.operation) is pooa.OnlineOperationAdmission
    assert admission.operation.required_operations == tar.ANSWER_OPERATIONS
    record = admission.operation.admission
    assert type(record) is ppr.PolicyRequestAdmission
    assert record._end == end


def _run_operation(handoff, fx, d, pool, *, composition, stable,
                   generator, plan, annotation_owner, address_owner,
                   budget=10000):
    # One bounded serving answer operation over the fixture serving
    # world under the accepted handoff's exact admitted bindings.
    return psa.execute_online_serving_answer(
        handoff,
        pool=pool,
        originals=d["store"],
        derived=d["derived"],
        store_root=str(fx["root"]),
        encoder=fx["encoder"],
        composition=composition,
        expected_snapshot_id=fx["final"],
        expected_generation=2,
        owners=d["owners"],
        grants=stable,
        restrictions=None,
        template_id=TEMPLATE_ID,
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


def _arm_zero_admission(monkeypatch):
    # The bounded witness that no raw admission occurs inside the
    # composed run.
    admission_calls = []
    real_admit = pra._admit_online_route_request_fixed_end

    def counting_admit(*args, **kwargs):
        admission_calls.append(1)
        return real_admit(*args, **kwargs)

    monkeypatch.setattr(
        pra, "_admit_online_route_request_fixed_end",
        counting_admit)
    return admission_calls


def test_positive_answered_reaches_the_slot_and_the_admitted_entry(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The ordinary synthetic answer request through the real input
    # owner: its exact handoff reaches the slot owner and the
    # already-admitted guarded answer entry under the same original
    # end, with one owned model-backed fixture call during the
    # composed run, the full citation batch under the guarded
    # registry and one slot release after the owned work and
    # cleanup.  The independent re-derivation through the reviewed
    # owner runs first under its own original end and a direct
    # reference admission, so the composed run's original window is
    # still whole at the slot cut.
    t0 = time.monotonic()
    end_ref = t0 + 30.0
    holds = []
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries, pool) = _world_and_pool(
        retained_proof_world, tmp_path, monkeypatch,
        read_hook=lambda: holds.append(pool._active))
    srv, generator, _calls, _gcounts = tar._generator(
        server, tar.ANSWERED_JSON, tar.RENDER_CAPACITY)
    transport, client, composition = tar._fresh_rerank(
        tmp_path, "p16-a", definition, runtime)
    transport_b, client_b, composition_b = tar._fresh_rerank(
        tmp_path, "p16-b", definition, runtime)
    owner = peer = None
    try:
        # One raw application admission for the independent
        # re-derivation, under its own original end.
        c0 = dict(counts)
        admission_ref = tar._route_admission(
            tar._answer_doc(), reader, end_ref)
        assert counts["capture"] == c0["capture"] + 1
        assert counts["read_selection"] == c0["read_selection"] + 1
        assert counts["admit"] == c0["admit"] + 1
        assert counts["match"] == c0["match"] + 1
        c_ref = dict(counts)
        stable_ref = admission_ref.operation.admission.grants
        tar._bind_support_authority(monkeypatch, d["owners"],
                                    admission_ref)
        # The independent re-derivation through the reviewed owner
        # over the reference admitted record and world.
        owner_handoff = tar._run_owner(
            fx, d, admission_ref, generator=generator,
            grants=stable_ref, composition=composition, plan=plan,
            annotation_owner=annotation_owner)
        c_owner = dict(counts)
        assert type(owner_handoff) is pao.AnswerOwnerHandoff
        candidate = owner_handoff.candidate
        assert type(candidate) is ar.AnswerResultCandidate
        assert candidate.kind == ar.KIND_ANSWERED
        assert candidate.request_id == tar.REQUEST_ID
        assert candidate.snapshot_id == fx["final"]
        assert candidate.answer == "synthetic answer"
        assert candidate.stage_kind == tar.ordering.KIND_RERANKED
        assert len(candidate.citations) == 1
        assert srv.count(tar.RESPONSES_PATH) == 1
        d_cap = c_owner["capture"] - c_ref["capture"]
        d_rs = c_owner["read_selection"] - c_ref["read_selection"]
        d_ad = c_owner["admit"] - c_ref["admit"]
        d_mt = c_owner["match"] - c_ref["match"]
        # The previously registered exact address, through the
        # established ordinary registration, and a genuine unrelated
        # address on the same held original block.
        address_owner = osa.SourceAddressOwner(4)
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
        owner, peer, handoff, body = _owned_answer_input(reader, end)
        _assert_answer_handoff(handoff, end, body)
        admission = handoff.route_admission
        stable = admission.operation.admission.grants
        tar._bind_support_authority(monkeypatch, d["owners"],
                                    admission)
        admission_calls = _arm_zero_admission(monkeypatch)
        c_hold = len(holds)
        c_srv = srv.count(tar.RESPONSES_PATH)
        # The bounded serving answer operation over the exact
        # accepted handoff and the same original end.
        result = _run_operation(
            handoff, fx, d, pool, composition=composition_b,
            stable=stable, generator=generator, plan=plan,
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
        # One owned model-backed fixture call during the composed
        # run, and zero raw admission inside it.
        assert srv.count(tar.RESPONSES_PATH) == c_srv + 1
        assert admission_calls == []
        # The complete server-assigned address batch under the
        # guarded registry: the exact previously registered address
        # and the unrelated address retain their values byte for
        # byte.
        assert (osa.read_source_address(address_owner, rev, span)
                is stored_exact)
        assert (osa.read_source_address(address_owner,
                                        sel.revision_id, span_u)
                is binding_u)
        assert address_owner.remaining == 2
        # The same policy work as the direct owner run, plus the
        # input owner's one raw application admission and the slot
        # cut's one recheck and the one genuine terminal recheck:
        # no additional capture, admit or match.
        assert counts["capture"] == c_owner["capture"] + 1 + d_cap
        assert counts["read_selection"] == (
            c_owner["read_selection"] + 1 + d_rs + 2)
        assert counts["admit"] == c_owner["admit"] + 1 + d_ad
        assert counts["match"] == c_owner["match"] + 1 + d_mt
        assert admission.operation.admission._invalid is False
        # The slot held during the owned work and released exactly
        # once after the owned work and cleanup: the slot cut's own
        # recheck read before the allocation, then the owned work
        # and the terminal recheck under the held slot.
        product_reads = holds[c_hold:]
        assert product_reads[0] == 0
        assert all(v == 1 for v in product_reads[1:])
        assert len(product_reads) == d_rs + 2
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


def test_real_insufficient_releases_the_complete_no_answer_result(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The real insufficient case: the bounded budget under the
    # admitted source count produces the existing complete no-answer
    # result with no generation started and no new address, with the
    # slot held through the owned work and released exactly once
    # after it under the same original end.  The independent
    # re-derivation through the reviewed owner runs first under its
    # own original end and a direct reference admission, so the
    # composed run's original window is still whole at the slot cut.
    t0 = time.monotonic()
    end_ref = t0 + 30.0
    holds = []
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries, pool) = _world_and_pool(
        retained_proof_world, tmp_path, monkeypatch,
        read_hook=lambda: holds.append(pool._active))
    srv, generator, _calls, _gcounts = tar._generator(
        server, tar.ANSWERED_JSON, tar.RENDER_CAPACITY)
    transport, client, composition = tar._fresh_rerank(
        tmp_path, "p17-a", definition, runtime)
    transport_b, client_b, composition_b = tar._fresh_rerank(
        tmp_path, "p17-b", definition, runtime)
    owner = peer = None
    try:
        # One raw application admission for the independent
        # re-derivation, under its own original end.
        c0 = dict(counts)
        admission_ref = tar._route_admission(
            tar._answer_doc(), reader, end_ref)
        assert counts["capture"] == c0["capture"] + 1
        assert counts["read_selection"] == c0["read_selection"] + 1
        assert counts["admit"] == c0["admit"] + 1
        assert counts["match"] == c0["match"] + 1
        c_ref = dict(counts)
        stable_ref = admission_ref.operation.admission.grants
        tar._bind_support_authority(monkeypatch, d["owners"],
                                    admission_ref)
        # The held snapshot has evidence, but the bounded budget is
        # under the admitted source count, so no answer is
        # fabricated and no generation starts.
        owner_handoff = tar._run_owner(
            fx, d, admission_ref, generator=generator,
            grants=stable_ref, composition=composition, plan=plan,
            annotation_owner=annotation_owner, budget=1)
        c_owner = dict(counts)
        assert type(owner_handoff) is ar.InsufficientResultCandidate
        assert owner_handoff.kind == ar.KIND_INSUFFICIENT
        assert owner_handoff.request_id == tar.REQUEST_ID
        assert owner_handoff.snapshot_id == fx["final"]
        assert owner_handoff.reason == packs.INSUFF_EVIDENCE
        assert owner_handoff.citations == ()
        assert srv.count(tar.RESPONSES_PATH) == 0
        d_cap = c_owner["capture"] - c_ref["capture"]
        d_rs = c_owner["read_selection"] - c_ref["read_selection"]
        d_ad = c_owner["admit"] - c_ref["admit"]
        d_mt = c_owner["match"] - c_ref["match"]
        address_owner = osa.SourceAddressOwner(2)
        # The ordinary synthetic answer request through the real
        # input owner under its own original end: the composed
        # run's original window is still whole at the slot cut.
        t1 = time.monotonic()
        end = t1 + 30.0
        owner, peer, handoff, body = _owned_answer_input(reader, end)
        _assert_answer_handoff(handoff, end, body)
        admission = handoff.route_admission
        stable = admission.operation.admission.grants
        tar._bind_support_authority(monkeypatch, d["owners"],
                                    admission)
        admission_calls = _arm_zero_admission(monkeypatch)
        c_hold = len(holds)
        # The bounded serving answer operation over the exact
        # accepted handoff and the same original end.
        result = _run_operation(
            handoff, fx, d, pool, composition=composition_b,
            stable=stable, generator=generator, plan=plan,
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
        # No generation started, zero raw admission inside the
        # composed run and no new address.
        assert srv.count(tar.RESPONSES_PATH) == 0
        assert admission_calls == []
        assert address_owner.remaining == 2
        # The same policy work as the direct owner run, plus the
        # input owner's one raw application admission and the slot
        # cut's one recheck and the one genuine terminal recheck:
        # no additional capture, admit or match.
        assert counts["capture"] == c_owner["capture"] + 1 + d_cap
        assert counts["read_selection"] == (
            c_owner["read_selection"] + 1 + d_rs + 2)
        assert counts["admit"] == c_owner["admit"] + 1 + d_ad
        assert counts["match"] == c_owner["match"] + 1 + d_mt
        assert admission.operation.admission._invalid is False
        # The slot held during the owned work and released exactly
        # once after the owned work and cleanup.
        product_reads = holds[c_hold:]
        assert product_reads[0] == 0
        assert all(v == 1 for v in product_reads[1:])
        assert len(product_reads) == d_rs + 2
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


@pytest.mark.parametrize("case", ("end-mismatch", "end-shape",
                                  "no-route-outcome", "identity-shape"))
def test_handoff_faults_refuse_before_slot_or_answer_work(
        retained_proof_world, tmp_path, monkeypatch, server,  # noqa: F811
        case):
    # The wrong or incomplete exact input binding of the accepted
    # handoff fails before any slot or answer work: the mismatched
    # original end, the non-primitive end, the absent route outcome
    # and the non-primitive recorded identity each keep the owning
    # input phase's one fixed generic refusal, with the pool
    # untouched, no policy work after the input owner, no model work
    # and the registry untouched.
    t0 = time.monotonic()
    end = t0 + 30.0
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries, pool) = _world_and_pool(
        retained_proof_world, tmp_path, monkeypatch)
    srv, generator, _calls, _gcounts = tar._generator(
        server, tar.ANSWERED_JSON, tar.RENDER_CAPACITY)
    transport, client, composition = tar._fresh_rerank(
        tmp_path, "p18-a", definition, runtime)
    owner = peer = None
    try:
        owner, peer, handoff, body = _owned_answer_input(reader, end)
        c_input = dict(counts)
        _assert_answer_handoff(handoff, end, body)
        address_owner = osa.SourceAddressOwner(2)
        if case == "end-mismatch":
            # The bounded synthetic mismatched original end.
            perturbed = replace(handoff, end=handoff.end + 0.5)
        elif case == "end-shape":
            # The bounded synthetic non-primitive end.
            perturbed = replace(handoff, end=30)
        elif case == "no-route-outcome":
            # The bounded synthetic absent route outcome.
            perturbed = replace(handoff, route_admission=None)
        else:
            # The bounded synthetic non-primitive recorded identity.
            bound_admission = replace(
                handoff.route_admission, request_id=123)
            perturbed = replace(handoff, route_admission=bound_admission)
        with pytest.raises(sio.ServingInputRefused) as refused:
            _run_operation(
                perturbed, fx, d, pool, composition=composition,
                stable=handoff.route_admission.operation.admission.grants,
                generator=generator, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner)
        # The owning input phase's one fixed generic refusal,
        # content-free and without a retained chain.
        assert str(refused.value) == "serving input refused"
        assert refused.value.reason == sio._REFUSED
        assert refused.value.__cause__ is None
        assert refused.value.__context__ is None
        # No slot, no policy work after the input owner, no model
        # work and the registry untouched.
        assert pool._active == 0
        assert pool._answer_active == 0
        assert pool._principals == {}
        assert pool._live == set()
        assert counts == c_input
        assert srv.count(tar.RESPONSES_PATH) == 0
        assert address_owner.remaining == 2
    finally:
        client.close()
        transport.close()
        if owner is not None:
            owner.close()
        if peer is not None:
            peer.close()


def test_spent_end_returns_the_deadline_outcome_before_answer_work(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The definite observed expiry of the one original end: the
    # unchanged accepted handoff under the spent end keeps the
    # owning slot phase's bounded deadline outcome before any answer
    # work, with the pool untouched, no policy work after the input
    # owner, no model work and the record not latched.
    t0 = time.monotonic()
    end = t0 + 0.25
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries, pool) = _world_and_pool(
        retained_proof_world, tmp_path, monkeypatch)
    srv, generator, _calls, _gcounts = tar._generator(
        server, tar.ANSWERED_JSON, tar.RENDER_CAPACITY)
    transport, client, composition = tar._fresh_rerank(
        tmp_path, "p19-a", definition, runtime)
    owner = peer = None
    try:
        # The real input owner under the short original end.
        owner, peer, handoff, body = _owned_answer_input(reader, end)
        c_input = dict(counts)
        _assert_answer_handoff(handoff, end, body)
        # The same end, spent before the slot cut.
        time.sleep(0.5)
        out = _run_operation(
            handoff, fx, d, pool, composition=composition,
            stable=handoff.route_admission.operation.admission.grants,
            generator=generator, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=osa.SourceAddressOwner(2))
        # The owning slot phase's bounded definite expiry.
        assert type(out) is sots.ServingSlotOutcome
        assert out.kind == "serving-slot-deadline-expired"
        # No slot held, no policy work after the input owner, no
        # model work, the registry untouched and the record not
        # latched by the unentered observation.
        assert pool._active == 0
        assert pool._answer_active == 0
        assert pool._principals == {}
        assert pool._live == set()
        assert counts == c_input
        assert srv.count(tar.RESPONSES_PATH) == 0
        assert handoff.route_admission.operation.admission._invalid is False
    finally:
        client.close()
        transport.close()
        if owner is not None:
            owner.close()
        if peer is not None:
            peer.close()


def test_full_answer_slot_returns_the_limit_outcome_before_answer_work(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The actual full-slot control: the profile-constrained answer
    # slot already held admits no second answer operation, and the
    # existing finite limit outcome stays the owning slot phase's
    # before any answer work, with the composed cut's one recheck
    # only, no model work and the pre-held slot released intact.
    t0 = time.monotonic()
    end = t0 + 30.0
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries, pool) = _world_and_pool(
        retained_proof_world, tmp_path, monkeypatch)
    srv, generator, _calls, _gcounts = tar._generator(
        server, tar.ANSWERED_JSON, tar.RENDER_CAPACITY)
    transport, client, composition = tar._fresh_rerank(
        tmp_path, "p20-a", definition, runtime)
    owner = peer = None
    pre = None
    try:
        owner, peer, handoff, body = _owned_answer_input(reader, end)
        _assert_answer_handoff(handoff, end, body)
        admission = handoff.route_admission
        # The pre-held profile-constrained answer slot.
        pre = sots.admit_serving_operation(admission, pool)
        assert type(pre) is sots.ServingOperationSlot
        assert pool._active == 1
        c_before = dict(counts)
        out = _run_operation(
            handoff, fx, d, pool, composition=composition,
            stable=admission.operation.admission.grants,
            generator=generator, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=osa.SourceAddressOwner(2))
        # The owning slot phase's bounded full-pool limit outcome.
        assert type(out) is sots.ServingSlotOutcome
        assert out.kind == "serving-slot-limit"
        # The composed cut's one genuine recheck only: no capture,
        # admit or match, no model work and the registry untouched.
        assert counts["read_selection"] == c_before["read_selection"] + 1
        assert counts["capture"] == c_before["capture"]
        assert counts["admit"] == c_before["admit"]
        assert counts["match"] == c_before["match"]
        assert pool._active == 1
        assert pool._answer_active == 1
        assert srv.count(tar.RESPONSES_PATH) == 0
    finally:
        if pre is not None:
            pre.release()
        client.close()
        transport.close()
        if owner is not None:
            owner.close()
        if peer is not None:
            peer.close()
    # The pre-held slot released: the pool empty again.
    assert pool._active == 0
    assert pool._answer_active == 0
    assert pool._principals == {}
    assert pool._live == set()


def test_provider_failure_keeps_the_fixed_row_and_releases_the_slot(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The ordinary typed provider failure over the real exchange:
    # the already-admitted entry keeps its fixed 502 from its
    # existing bounded outcome, the slot is held through the owned
    # work and its cleanup and released exactly once after them
    # under the same original end, with no terminal recheck over the
    # failure outcome and no new address.
    t0 = time.monotonic()
    end = t0 + 30.0
    holds = []
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries, pool) = _world_and_pool(
        retained_proof_world, tmp_path, monkeypatch,
        read_hook=lambda: holds.append(pool._active))
    srv, generator, _calls, _gcounts = tar._failed_server(server)
    transport_b, client_b, composition_b = tar._fresh_rerank(
        tmp_path, "p21-a", definition, runtime)
    owner = peer = None
    try:
        owner, peer, handoff, body = _owned_answer_input(reader, end)
        _assert_answer_handoff(handoff, end, body)
        admission = handoff.route_admission
        stable = admission.operation.admission.grants
        tar._bind_support_authority(monkeypatch, d["owners"], admission)
        address_owner = osa.SourceAddressOwner(2)
        c_hold = len(holds)
        # The ordinary typed provider failure over the real
        # exchange, under the one bounded serving operation.
        wire = _run_operation(
            handoff, fx, d, pool, composition=composition_b,
            stable=stable, generator=generator, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        # The established typed provider failure keeps its fixed
        # 502, mapped only from its existing bounded outcome.
        assert type(wire) is prw.RouteRefusalWire
        assert (wire.status, wire.code, wire.message, wire.field) == (
            502, "provider-failure", "downstream service unavailable",
            None)
        assert wire.request_id == tar.REQUEST_ID
        # One ordinary model-backed fixture call over the real
        # exchange, and the slot held through the owned work and its
        # cleanup: the slot cut's one recheck read before the
        # allocation, then the owned work under the held slot, with
        # no terminal recheck over the provider failure outcome.
        assert srv.count(tar.RESPONSES_PATH) == 1
        product_reads = holds[c_hold:]
        assert product_reads[0] == 0
        assert all(v == 1 for v in product_reads[1:])
        assert len(product_reads) >= 2
        # The original slot release after the owned work and
        # cleanup, with no new address.
        assert pool._active == 0
        assert pool._answer_active == 0
        assert pool._principals == {}
        assert pool._live == set()
        assert address_owner.remaining == 2
    finally:
        client_b.close()
        transport_b.close()
        if owner is not None:
            owner.close()
        if peer is not None:
            peer.close()


def test_interruption_propagates_by_identity_and_releases_the_slot(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # A non-Exception interruption during the slot-held owned work:
    # it propagates by identity after the original slot release,
    # with no model work completed, zero raw admission inside the
    # composed run and the pool empty again under the same original
    # end.
    t0 = time.monotonic()
    end = t0 + 30.0
    pool = sots.ServingOperationSlots(2, 2)
    stop = KeyboardInterrupt("synthetic interruption")
    state = {"raised": False}

    def hold_hook():
        if pool._active == 1 and not state["raised"]:
            state["raised"] = True
            raise stop

    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries, pool) = _world_and_pool(
        retained_proof_world, tmp_path, monkeypatch,
        read_hook=hold_hook, pool=pool)
    srv, generator, _calls, _gcounts = tar._generator(
        server, tar.ANSWERED_JSON, tar.RENDER_CAPACITY)
    transport_b, client_b, composition_b = tar._fresh_rerank(
        tmp_path, "p22-a", definition, runtime)
    owner = peer = None
    try:
        owner, peer, handoff, body = _owned_answer_input(reader, end)
        c_input = dict(counts)
        _assert_answer_handoff(handoff, end, body)
        admission = handoff.route_admission
        stable = admission.operation.admission.grants
        tar._bind_support_authority(monkeypatch, d["owners"], admission)
        admission_calls = _arm_zero_admission(monkeypatch)
        # The synthetic non-Exception interruption at the first
        # policy read under the held slot.
        with pytest.raises(KeyboardInterrupt) as caught:
            _run_operation(
                handoff, fx, d, pool, composition=composition_b,
                stable=stable, generator=generator, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=osa.SourceAddressOwner(2))
        # The interruption propagated by identity after the
        # original slot release.
        assert caught.value is stop
        # The slot cut's one recheck read before the allocation and
        # exactly one owned-work read under the held slot: the
        # synthetic vehicle fired once.
        assert state["raised"] is True
        assert counts["read_selection"] == c_input["read_selection"] + 2
        # No model work completed and zero raw admission inside the
        # composed run.
        assert srv.count(tar.RESPONSES_PATH) == 0
        assert admission_calls == []
        # The original slot release after the interruption.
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
