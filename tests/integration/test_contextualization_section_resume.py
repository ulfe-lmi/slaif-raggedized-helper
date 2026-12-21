"""Owned loopback witness for the explicit one-target v3 section resume (010).

ONE composition over the nearest owned witnesses: the admitted v3
section worker witness and the trusted whole-parent resume witness
compose the shipped owned worker's pre-journal admission, the durable
journal owner, the dispatch's bounded publish closure and the
fresh-owner reuse/repair entry into the resume's explicit section
operation over one admitted v3 section plan, on the existing bounded
orchestration.

Acceptance coverage (order PAR-010-SECTION-RESUME-A):

- with a one-call allowance the fresh PENDING reaches one existing
  owned attempt on the actually admitted structured section with the
  explicit same-parent references, the real journal and the typed
  output store: one real generator adapter invocation and publication
  through the dispatch's own bounded publish closure on the caller's
  separate already-owned writable output store, and the completed job
  then resumes through the fresh-owner reuse entry with no dispatch
  and no new transport invocation; the yielded receipt is the exact
  fixed content-free field set;
- the zero allowance inspects the fresh PENDING with no attempt and
  no transport invocation (zero allowance may inspect or reuse), and
  the same fresh job then dispatches exactly once under the one
  allowance;
- the established whole-parent default retains the v2 durable
  behavior and refuses the exact v3 section plan by default before
  any journal state or invocation, and the explicit section selection
  refuses the exact v2 whole-parent plan before any journal state or
  invocation: no implicit mode selection;
- a mismatched mode, plan, target or current scope, policy/runtime
  declaration or nominal generator identity for the section
  invocation is refused before journal creation and before model
  activity at both the zero and the one allowance (the inspect-only
  path included) where the shared admissions place the gate; the
  nominal generator identity keeps the dispatch entry's revision
  requirement; a data-only section plan of the other admitted section
  of the same original never authorizes related source blocks;
- a refusal result persists its fixed terminal raw-only state and
  stays retained on the next section resume: no replay, no new call;
- the changed current policy keeps the lower worker's no-retry
  refusal after a completed job: no reuse, no dispatch fallback, no
  new call;
- the one retained RUNNING locator (seeded through the section owned
  worker's own dispatch entry and bounded publish closure with the
  controlled publish interruption, the worker witness's exact
  interruption oracle) goes through the fresh typed reconstruction
  and the live current-policy observation before COMPLETE, with zero
  new calls.

The resume receipt carries no journal or publish operation: durable
evidence is read through the existing journal owner, and the bounded
publish closure belongs to the dispatch outcome of the lower worker
entry.

All synthetic and offline: owned 127.0.0.1 loopback, unique synthetic
canary key, no external network, product services, real keys, GPU or
model downloads.  Whole 010 PARTIAL, representative baseline
NOT_RUN.  DHA NONE.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import re
import time

import pytest

from slaif_raggedized_helper import context_artifacts as ca
from slaif_raggedized_helper import context_job_plan
from slaif_raggedized_helper import context_resume as cr
from slaif_raggedized_helper import context_worker as cw
from slaif_raggedized_helper import derived_store, jobs
from slaif_raggedized_helper import structured_text as st
from slaif_raggedized_helper.context_generation import (
    ParentAnnotationRequest,
    ParentRequestBuilder,
    SectionAnnotationRequest,
)
from slaif_raggedized_helper.schema import (
    Capability,
    ModelIdentity,
)
from slaif_raggedized_helper.schema import fingerprint

from test_contextualization_section_request import (
    GRANTS_OK,
    INSTRUCTION,
    SAMPLING,
    TEMPLATE_ID,
    block_by_prefix,
    build_two_doc_journey,
    derived_paths,
    manual_chunk,
    req_target,
)
from test_parent_request_seam_composition import (
    MODEL,
    make_generator,
)

POLICY = fingerprint(
    {"kind": "context-annotation-policy-v1", "definition": "owned-annotation-policy"}
)
# A different declared policy: the supplied plan is not the admitted
# plan with the exact trusted declarations.
POLICY_OTHER = fingerprint(
    {"kind": "context-annotation-policy-v1", "definition": "other-annotation-policy"}
)

# The route-attested model identity (same as the section owned-worker
# witness: no adapter revision, so the builder model carries no
# revision on the positive path).
MODEL_ROUTE = ModelIdentity(
    name="synthetic-qwen",
    adapter="gateway-responses",
    declared_capabilities=frozenset({Capability.TEXT, Capability.JSON_MODE}),
)

# A builder model that requires a specific revision: the gateway
# adapter identity cannot attest a revision.
MODEL_REVISED = MODEL

MODEL_OTHER_NAME = ModelIdentity(
    name="synthetic-other",
    adapter="gateway-responses",
    declared_capabilities=frozenset({Capability.TEXT, Capability.JSON_MODE}),
)


def _now() -> float:
    return time.monotonic()


def _live_end(seconds: float = 10.0) -> float:
    return _now() + seconds


def _journal_root(tmp_path, name):
    root = tmp_path / name
    root.mkdir()
    root.chmod(0o700)
    return root


def _store_root(tmp_path, name):
    root = tmp_path / name
    root.mkdir(mode=0o700)
    return root


def _journey(tmp_path):
    """The genuine admitted oversized original plus the distinct small
    original, both under one registry."""
    store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry = (
        build_two_doc_journey(tmp_path)
    )
    return (
        store_a,
        store_b,
        rev_a,
        rev_b,
        struct_a,
        struct_b,
        registry,
    )


def _make_builder(registry, model=MODEL_ROUTE):
    return ParentRequestBuilder(
        registry,
        grants=GRANTS_OK,
        restrictions=None,
        model=model,
        template_id=TEMPLATE_ID,
        instruction=INSTRUCTION,
        sampling=SAMPLING,
        deadline_seconds=30.0,
    )


def _section_request(registry, rev_a, struct_a):
    """The actual adaptive reconstruction on the genuine admitted
    oversized original: the section_plus_references entry with the
    explicit same-parent references."""
    blocks = struct_a.blocks
    rev_id, ext_id = rev_a.revision_id, struct_a.dependency.extraction_id
    note, target = req_target(blocks, rev_a, struct_a)
    builder = _make_builder(registry)
    adapted = builder.build_adapted_request(rev_a, rev_id, ext_id, blocks, target)
    assert isinstance(adapted, SectionAnnotationRequest)
    return blocks, note, target, builder, adapted


def _v2_request(registry, rev_b, struct_b):
    """The established v2 whole-parent entry on the distinct small
    original."""
    blocks_b = struct_b.blocks
    body = block_by_prefix(blocks_b, "other0000")
    target_b = manual_chunk(
        (body,),
        derived_paths(blocks_b)[body.block_id],
        revision_id=rev_b.revision_id,
        extraction_id=struct_b.dependency.extraction_id,
    )
    builder = _make_builder(registry)
    built = builder.build_request(
        rev_b.revision_id, struct_b.dependency.extraction_id, blocks_b, target_b
    )
    assert isinstance(built, ParentAnnotationRequest)
    return blocks_b, body, target_b, builder, built


def _section_resume(root, plan_bytes, builder, generator, *, rev_a, registry, blocks,
                    target, grants=GRANTS_OK, restrictions=None,
                    template_id=TEMPLATE_ID, policy=POLICY, runtime=None,
                    call_allowance=1, outer_end=None, store,
                    policy_observation=None):
    if outer_end is None:
        outer_end = _live_end()
    return cr.owned_section_annotation_resume(
        root,
        plan_bytes,
        builder,
        generator,
        original=rev_a,
        registry=registry,
        approved_blocks=blocks,
        target=target,
        grants=grants,
        restrictions=restrictions,
        template_id=template_id,
        policy=policy,
        runtime=runtime,
        call_allowance=call_allowance,
        outer_end=outer_end,
        store=store,
        policy_observation=policy_observation,
    )


def _default_resume(root, plan_bytes, builder, generator, *, rev_a, registry, blocks,
                    target, grants=GRANTS_OK, restrictions=None,
                    template_id=TEMPLATE_ID, policy=POLICY, runtime=None,
                    call_allowance=1, outer_end=None, store,
                    policy_observation=None):
    if outer_end is None:
        outer_end = _live_end()
    return cr.owned_annotation_resume(
        root,
        plan_bytes,
        builder,
        generator,
        original=rev_a,
        registry=registry,
        approved_blocks=blocks,
        target=target,
        grants=grants,
        restrictions=restrictions,
        template_id=template_id,
        policy=policy,
        runtime=runtime,
        call_allowance=call_allowance,
        outer_end=outer_end,
        store=store,
        policy_observation=policy_observation,
    )


def _read_journal(root, plan_bytes):
    handle = jobs.AnnotationJournal(root).own(plan_bytes)
    with handle:
        envelope, _ = handle.read()
    return envelope


def _statuses(envelope):
    return [event["state"]["status"] for event in envelope["events"]]


def _message_item(item_id, text, status="completed"):
    return {
        "id": item_id,
        "type": "message",
        "status": status,
        "role": "assistant",
        "content": [
            {
                "type": "output_text",
                "text": text,
                "annotations": [],
                "logprobs": None,
            }
        ],
        "phase": None,
    }


def _completed_scenario(output_items, usage=(111, 6)):
    def scenario(h, r) -> None:
        h._send_json(
            200,
            {
                "id": "resp_section",
                "object": "response",
                "created_at": 123,
                "status": "completed",
                "model": MODEL_ROUTE.name,
                "output": output_items,
                "usage": {"input_tokens": usage[0], "output_tokens": usage[1]},
            },
        )

    return scenario


def _annotation_json(context, supports, needs_review=False) -> str:
    return json.dumps(
        {"context": context, "support_block_ids": supports, "needs_review": needs_review}
    )


def _grounded_context(block) -> str:
    """Controlled context taken directly from the block's own text."""
    return " ".join(block.text.split()[:12])


def _assert_raw_available(store, rev, blocks):
    _, raw = store.read_verified(rev.revision_id, max_bytes=2**20)
    assert hashlib.sha256(raw).hexdigest() == rev.source.sha256
    assert st.extract(store, rev.revision_id).blocks == blocks


def test_section_resume_fresh_dispatch_publish_then_no_call_reuse(tmp_path, server):
    store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry = _journey(tmp_path)
    try:
        blocks, note, target, builder, adapted = _section_request(
            registry, rev_a, struct_a
        )
        warm_decl = block_by_prefix(blocks, '<a id="warmup">')
        ctx = _grounded_context(note)
        # The exact v3 plan of the actual admitted section request:
        # the declared mode, source revision/extraction, validated
        # view, generation, template, policy and runtime.
        plan = context_job_plan.build_section_job_plan(
            adapted, target, template_id=TEMPLATE_ID, policy=POLICY
        )
        srv = server(
            _completed_scenario(
                [
                    _message_item(
                        "m_sec",
                        _annotation_json(ctx, [note.block_id, warm_decl.block_id]),
                    )
                ]
            )
        )
        generator, _ = make_generator(srv.url)
        journal_root = _journal_root(tmp_path, "journal-resume-section")
        store_root = _store_root(tmp_path, "store-resume-section")
        store_pub = derived_store.Store(store_root)
        try:
            with _section_resume(journal_root, plan.plan_bytes, builder, generator,
                                 rev_a=rev_a, registry=registry, blocks=blocks,
                                 target=target, call_allowance=1, store=store_pub) as outcome:
                # One real generator adapter invocation through the
                # exact owned section worker; the typed output store
                # receives the published record.
                assert srv.count("/v1/responses") == 1
                assert srv.paths == ["/v1/responses"]
                assert outcome.job_id == plan.job_id
                assert outcome.path == "dispatch"
                assert outcome.durable_status == "COMPLETE"
                assert outcome.adapter_invocations == 1
                assert outcome.usage is not None
                assert outcome.usage.input_tokens == 111
                assert outcome.usage.output_tokens == 6
                assert re.fullmatch(r"sha256:[0-9a-f]{64}", outcome.container_id)
                assert outcome.outer_end_expired is False
                envelope = _read_journal(journal_root, plan.plan_bytes)
                persisted = envelope["plan"]
                assert persisted["format"] == jobs.SECTION_PLAN_FORMAT
                assert persisted["mode"] == jobs.SECTION_PLAN_MODE
                assert persisted["section_view_fingerprint"] == adapted.section.fingerprint
                assert persisted["revision_id"] == rev_a.revision_id
                assert persisted["extraction_id"] == struct_a.dependency.extraction_id
                last = envelope["events"][-1]
                assert last["state"]["status"] == "COMPLETE"
                assert last["attempt"]["diagnostic_code"] == "CONTEXT_ACCEPTED"
                assert last["state"]["output"]["ref"] == outcome.container_id
                # The real typed store codec carries the exact record,
                # with the section original-view identity.
                snapshot = store_pub.load(outcome.container_id[7:])
                assert len(snapshot.members) == 1
                accepted = ca.decode_accepted(snapshot.members[0].data)
                assert accepted.context == ctx
                assert accepted.support_block_ids == (note.block_id, warm_decl.block_id)
                assert accepted.original_view_fingerprint == adapted.section.fingerprint
                assert accepted.generation_fingerprint == adapted.generation_fingerprint
                assert accepted.model == adapted.request.model
        finally:
            store_pub.close()

        # The resume receipt is the exact fixed content-free field set.
        fields = {f.name for f in dataclasses.fields(cr.OwnedResumeOutcome)}
        assert fields == {
            "job_id", "path", "durable_status", "adapter_invocations",
            "usage", "container_id", "outer_end_expired",
        }

        # The completed job resumes through the fresh-owner reuse
        # entry: no dispatch, no new transport invocation, at the
        # zero allowance.
        store_reuse = derived_store.Store(store_root)
        try:
            with _section_resume(journal_root, plan.plan_bytes, builder, generator,
                                 rev_a=rev_a, registry=registry, blocks=blocks,
                                 target=target, call_allowance=0, store=store_reuse) as resumed:
                assert resumed.path == "reuse"
                assert resumed.durable_status == "COMPLETE"
                assert resumed.adapter_invocations == 0
                assert resumed.usage is None
                assert resumed.container_id == outcome.container_id
                assert resumed.outer_end_expired is False
        finally:
            store_reuse.close()
        assert srv.count("/v1/responses") == 1
        assert srv.paths == ["/v1/responses"]
        _assert_raw_available(store_a, rev_a, blocks)
    finally:
        store_a.close()
        store_b.close()


def test_section_resume_zero_allowance_inspects_fresh_pending(tmp_path, server):
    store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry = _journey(tmp_path)
    try:
        blocks, note, target, builder, adapted = _section_request(
            registry, rev_a, struct_a
        )
        warm_decl = block_by_prefix(blocks, '<a id="warmup">')
        ctx = _grounded_context(note)
        plan = context_job_plan.build_section_job_plan(
            adapted, target, template_id=TEMPLATE_ID, policy=POLICY
        )
        srv = server(
            _completed_scenario(
                [
                    _message_item(
                        "m_sec",
                        _annotation_json(ctx, [note.block_id, warm_decl.block_id]),
                    )
                ]
            )
        )
        generator, _ = make_generator(srv.url)
        journal_root = _journal_root(tmp_path, "journal-resume-section-zero")
        store_root = _store_root(tmp_path, "store-resume-section-zero")
        store_pub = derived_store.Store(store_root)
        try:
            # The zero allowance is a valid no-dispatch inspection of
            # the fresh PENDING: no attempt, no transport invocation.
            with _section_resume(journal_root, plan.plan_bytes, builder, generator,
                                 rev_a=rev_a, registry=registry, blocks=blocks,
                                 target=target, call_allowance=0, store=store_pub) as outcome:
                assert outcome.job_id == plan.job_id
                assert outcome.path == "inspect"
                assert outcome.durable_status == "PENDING"
                assert outcome.adapter_invocations == 0
                assert outcome.usage is None
                assert outcome.container_id is None
                assert outcome.outer_end_expired is False
            assert srv.paths == []
            envelope = _read_journal(journal_root, plan.plan_bytes)
            assert _statuses(envelope) == ["PENDING"]
            # The one allowance then reaches the same fresh job
            # exactly once.
            with _section_resume(journal_root, plan.plan_bytes, builder, generator,
                                 rev_a=rev_a, registry=registry, blocks=blocks,
                                 target=target, call_allowance=1, store=store_pub) as dispatched:
                assert dispatched.path == "dispatch"
                assert dispatched.durable_status == "COMPLETE"
                assert dispatched.adapter_invocations == 1
        finally:
            store_pub.close()
        assert srv.count("/v1/responses") == 1
        _assert_raw_available(store_a, rev_a, blocks)
    finally:
        store_a.close()
        store_b.close()


def test_section_resume_default_refuses_v3_plan(tmp_path, server):
    store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry = _journey(tmp_path)
    try:
        blocks, note, target, builder, adapted = _section_request(
            registry, rev_a, struct_a
        )
        plan = context_job_plan.build_section_job_plan(
            adapted, target, template_id=TEMPLATE_ID, policy=POLICY
        )
        srv = server(_completed_scenario([
            _message_item("m_unused", "never sent")]))
        generator, _ = make_generator(srv.url)
        store_root = _store_root(tmp_path, "store-resume-default-v3")
        store_pub = derived_store.Store(store_root)
        try:
            # The established whole-parent default retains the v2
            # durable behavior: the exact v3 section plan is refused
            # by default before any journal state or invocation, at
            # both the zero and the one allowance.
            for i, allowance in enumerate((0, 1)):
                root = _journal_root(tmp_path, f"journal-resume-default-v3-{i}")
                with pytest.raises(cw.ContextWorkerError) as refused:
                    with _default_resume(root, plan.plan_bytes, builder, generator,
                                         rev_a=rev_a, registry=registry,
                                         blocks=blocks, target=target,
                                         call_allowance=allowance, store=store_pub):
                        pass
                assert refused.value.code == "plan"
                assert not (root / jobs.JOURNAL_DIR).exists()
            assert srv.paths == []
        finally:
            store_pub.close()
        _assert_raw_available(store_a, rev_a, blocks)
    finally:
        store_a.close()
        store_b.close()


def test_section_resume_refuses_v2_plan(tmp_path, server):
    store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry = _journey(tmp_path)
    try:
        blocks_b, body, target_b, builder, built = _v2_request(
            registry, rev_b, struct_b
        )
        plan = context_job_plan.build_job_plan(
            built, target_b, template_id=TEMPLATE_ID, policy=POLICY
        )
        srv = server(_completed_scenario([
            _message_item("m_unused", "never sent")]))
        generator, _ = make_generator(srv.url)
        store_root = _store_root(tmp_path, "store-resume-section-v2")
        store_pub = derived_store.Store(store_root)
        try:
            # The explicit section selection: the exact v2
            # whole-parent plan is the mismatched mode and is refused
            # before any journal state or invocation, at both the
            # zero and the one allowance.
            for i, allowance in enumerate((0, 1)):
                root = _journal_root(tmp_path, f"journal-resume-section-v2-{i}")
                with pytest.raises(cw.ContextWorkerError) as refused:
                    with _section_resume(root, plan.plan_bytes, builder, generator,
                                         rev_a=rev_b, registry=registry,
                                         blocks=blocks_b, target=target_b,
                                         call_allowance=allowance, store=store_pub):
                        pass
                assert refused.value.code == "plan"
                assert not (root / jobs.JOURNAL_DIR).exists()
            assert srv.paths == []
        finally:
            store_pub.close()
        _assert_raw_available(store_b, rev_b, blocks_b)
    finally:
        store_a.close()
        store_b.close()


def test_section_resume_mismatched_target_scope_policy_identity_before_journal(
    tmp_path, server):
    store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry = _journey(tmp_path)
    try:
        blocks, note, target, builder, adapted = _section_request(
            registry, rev_a, struct_a
        )
        plan = context_job_plan.build_section_job_plan(
            adapted, target, template_id=TEMPLATE_ID, policy=POLICY
        )
        srv = server(_completed_scenario([
            _message_item("m_unused", "never sent")]))
        generator, _ = make_generator(srv.url)
        store_root = _store_root(tmp_path, "store-resume-section-mismatch")
        store_pub = derived_store.Store(store_root)
        try:
            # A mismatched original binding: not the exact approved
            # structured-text original of the built target parent;
            # the trusted builder refuses the exact request before
            # any journal state or invocation, at both allowances.
            for i, allowance in enumerate((0, 1)):
                root = _journal_root(tmp_path, f"journal-resume-section-target-{i}")
                with pytest.raises(cw.ContextWorkerError) as refused:
                    with _section_resume(root, plan.plan_bytes, builder, generator,
                                         rev_a=rev_b, registry=registry,
                                         blocks=blocks, target=target,
                                         call_allowance=allowance, store=store_pub):
                        pass
                assert refused.value.code == "request"
                assert not (root / jobs.JOURNAL_DIR).exists()

            # A mismatching current policy on the fresh plan: the
            # existing typed no-retry refusal before any journal
            # state, at both allowances (the inspect-only path
            # included).
            for i, allowance in enumerate((0, 1)):
                root = _journal_root(tmp_path, f"journal-resume-section-policy-{i}")
                with pytest.raises(cw.ContextWorkerError) as refused:
                    with _section_resume(root, plan.plan_bytes, builder, generator,
                                         rev_a=rev_a, registry=registry,
                                         blocks=blocks, target=target,
                                         call_allowance=allowance,
                                         policy=POLICY_OTHER, store=store_pub):
                        pass
                assert refused.value.code == "retry"
                assert not (root / jobs.JOURNAL_DIR).exists()

            assert srv.paths == []
        finally:
            store_pub.close()

        # The nominal generator identity keeps the dispatch entry's
        # revision requirement: a builder model that requires a
        # specific revision can only be attested by an identity that
        # carries exactly that revision; the gateway adapter identity
        # cannot.  The refusal runs before any journal state and
        # before model activity, at both the zero and the one
        # allowance (the inspect-only path included).
        builder_rev = _make_builder(registry, model=MODEL_REVISED)
        adapted_rev = builder_rev.build_adapted_request(
            rev_a, rev_a.revision_id, struct_a.dependency.extraction_id,
            blocks, target,
        )
        assert isinstance(adapted_rev, SectionAnnotationRequest)
        plan_rev = context_job_plan.build_section_job_plan(
            adapted_rev, target, template_id=TEMPLATE_ID, policy=POLICY
        )
        for i, allowance in enumerate((0, 1)):
            root_rev = _journal_root(
                tmp_path, f"journal-resume-section-identity-rev-{i}")
            with pytest.raises(cw.ContextWorkerError) as refused_rev:
                with _section_resume(root_rev, plan_rev.plan_bytes,
                                     builder_rev, generator, rev_a=rev_a,
                                     registry=registry, blocks=blocks,
                                     target=target, call_allowance=allowance,
                                     store=store_pub):
                    pass
            assert refused_rev.value.code == "identity"
            assert not (root_rev / jobs.JOURNAL_DIR).exists()

        # A mismatched route name: the nominal generator identity
        # does not serve the construction's model; refused before any
        # journal state, at both allowances.
        builder_other = _make_builder(registry, model=MODEL_OTHER_NAME)
        adapted_other = builder_other.build_adapted_request(
            rev_a, rev_a.revision_id, struct_a.dependency.extraction_id,
            blocks, target,
        )
        assert isinstance(adapted_other, SectionAnnotationRequest)
        plan_other = context_job_plan.build_section_job_plan(
            adapted_other, target, template_id=TEMPLATE_ID, policy=POLICY
        )
        for i, allowance in enumerate((0, 1)):
            root_other = _journal_root(
                tmp_path, f"journal-resume-section-identity-name-{i}")
            with pytest.raises(cw.ContextWorkerError) as refused_other:
                with _section_resume(root_other, plan_other.plan_bytes,
                                     builder_other, generator, rev_a=rev_a,
                                     registry=registry, blocks=blocks,
                                     target=target, call_allowance=allowance,
                                     store=store_pub):
                    pass
            assert refused_other.value.code == "identity"
            assert not (root_other / jobs.JOURNAL_DIR).exists()

        # No model activity on any mismatched identity.
        assert srv.paths == []
        _assert_raw_available(store_a, rev_a, blocks)
    finally:
        store_a.close()
        store_b.close()


def test_section_resume_data_only_plan_grants_no_authority(tmp_path, server):
    store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry = _journey(tmp_path)
    try:
        blocks, note, target, builder, adapted = _section_request(
            registry, rev_a, struct_a
        )
        plan = context_job_plan.build_section_job_plan(
            adapted, target, template_id=TEMPLATE_ID, policy=POLICY
        )
        srv = server(_completed_scenario([
            _message_item("m_unused", "never sent")]))
        generator, _ = make_generator(srv.url)
        store_root = _store_root(tmp_path, "store-resume-section-dataonly")
        store_pub = derived_store.Store(store_root)
        try:
            # A switched section view: the genuine v3 plan of the
            # other admitted section of the same original is data
            # only against this target; the builder's actual
            # reconstruction of this target is the authority and does
            # not match the plan.  No related source block is
            # authorized, at both allowances.
            warm_body = block_by_prefix(blocks, "warm0000")
            target_other = manual_chunk(
                (warm_body,),
                derived_paths(blocks)[warm_body.block_id],
                revision_id=rev_a.revision_id,
                extraction_id=struct_a.dependency.extraction_id,
            )
            for i, allowance in enumerate((0, 1)):
                root = _journal_root(
                    tmp_path, f"journal-resume-section-dataonly-{i}")
                with pytest.raises(cw.ContextWorkerError) as refused:
                    with _section_resume(root, plan.plan_bytes, builder,
                                         generator, rev_a=rev_a,
                                         registry=registry, blocks=blocks,
                                         target=target_other,
                                         call_allowance=allowance,
                                         store=store_pub):
                        pass
                assert refused.value.code == "plan"
                assert not (root / jobs.JOURNAL_DIR).exists()
            assert srv.paths == []
        finally:
            store_pub.close()
        _assert_raw_available(store_a, rev_a, blocks)
    finally:
        store_a.close()
        store_b.close()


def test_section_resume_refusal_result_retained_no_replay(tmp_path, server):
    store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry = _journey(tmp_path)
    try:
        blocks, note, target, builder, adapted = _section_request(
            registry, rev_a, struct_a
        )
        ctx = _grounded_context(note)
        plan = context_job_plan.build_section_job_plan(
            adapted, target, template_id=TEMPLATE_ID, policy=POLICY
        )
        # A hidden original block outside the admitted view (selected
        # section plus referenced bodies): it cannot support the
        # result, and the refusal persists its fixed terminal raw-only
        # state.
        hidden = block_by_prefix(blocks, "fill0000")
        srv = server(
            _completed_scenario(
                [
                    _message_item(
                        "m_hidden",
                        _annotation_json(ctx, [note.block_id, hidden.block_id]),
                    )
                ]
            )
        )
        generator, _ = make_generator(srv.url)
        journal_root = _journal_root(tmp_path, "journal-resume-section-retain")
        store_root = _store_root(tmp_path, "store-resume-section-retain")
        store_pub = derived_store.Store(store_root)
        try:
            with _section_resume(journal_root, plan.plan_bytes, builder, generator,
                                 rev_a=rev_a, registry=registry, blocks=blocks,
                                 target=target, call_allowance=1, store=store_pub) as outcome:
                assert srv.count("/v1/responses") == 1
                assert outcome.path == "dispatch"
                assert outcome.durable_status == "REJECTED"
                assert outcome.adapter_invocations == 1
                assert outcome.usage is not None
                assert outcome.usage.input_tokens == 111
                assert outcome.usage.output_tokens == 6
                assert outcome.container_id is None
                envelope = _read_journal(journal_root, plan.plan_bytes)
                last = envelope["events"][-1]
                assert last["state"]["status"] == "REJECTED"
                assert last["attempt"]["diagnostic_code"] == "CONTEXT_REJECT_VIEW"
                assert last["attempt"]["output"] is None
                assert envelope["outputs"] == []
            # The retained raw-only terminal state stays retained on
            # the next section resume: no replay, no new call.
            with _section_resume(journal_root, plan.plan_bytes, builder, generator,
                                 rev_a=rev_a, registry=registry, blocks=blocks,
                                 target=target, call_allowance=1, store=store_pub) as retained:
                assert retained.path == "inspect"
                assert retained.durable_status == "REJECTED"
                assert retained.adapter_invocations == 0
                assert retained.usage is None
                assert retained.container_id is None
            assert srv.count("/v1/responses") == 1
        finally:
            store_pub.close()
        _assert_raw_available(store_a, rev_a, blocks)
    finally:
        store_a.close()
        store_b.close()


def test_section_resume_changed_current_policy_no_reuse_no_fallback(tmp_path, server):
    store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry = _journey(tmp_path)
    try:
        blocks, note, target, builder, adapted = _section_request(
            registry, rev_a, struct_a
        )
        warm_decl = block_by_prefix(blocks, '<a id="warmup">')
        ctx = _grounded_context(note)
        plan = context_job_plan.build_section_job_plan(
            adapted, target, template_id=TEMPLATE_ID, policy=POLICY
        )
        srv = server(
            _completed_scenario(
                [
                    _message_item(
                        "m_sec",
                        _annotation_json(ctx, [note.block_id, warm_decl.block_id]),
                    )
                ]
            )
        )
        generator, _ = make_generator(srv.url)
        journal_root = _journal_root(tmp_path, "journal-resume-section-policy")
        store_root = _store_root(tmp_path, "store-resume-section-policy")
        store_pub = derived_store.Store(store_root)
        try:
            with _section_resume(journal_root, plan.plan_bytes, builder, generator,
                                 rev_a=rev_a, registry=registry, blocks=blocks,
                                 target=target, call_allowance=1, store=store_pub) as outcome:
                assert outcome.path == "dispatch"
                assert outcome.durable_status == "COMPLETE"
            # A changed current policy keeps the lower worker's
            # no-retry refusal: no reuse, no dispatch fallback, no
            # new call, state unchanged.
            with pytest.raises(cw.ContextWorkerError) as refused:
                with _section_resume(journal_root, plan.plan_bytes, builder,
                                     generator, rev_a=rev_a, registry=registry,
                                     blocks=blocks, target=target,
                                     call_allowance=1, policy=POLICY_OTHER,
                                     store=store_pub):
                    pass
            assert refused.value.code == "retry"
            assert srv.count("/v1/responses") == 1
            envelope = _read_journal(journal_root, plan.plan_bytes)
            assert envelope["events"][-1]["state"]["status"] == "COMPLETE"
        finally:
            store_pub.close()
        _assert_raw_available(store_a, rev_a, blocks)
    finally:
        store_a.close()
        store_b.close()


def test_section_resume_running_locator_repaired(tmp_path, server):
    store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry = _journey(tmp_path)
    try:
        blocks, note, target, builder, adapted = _section_request(
            registry, rev_a, struct_a
        )
        warm_decl = block_by_prefix(blocks, '<a id="warmup">')
        ctx = _grounded_context(note)
        plan = context_job_plan.build_section_job_plan(
            adapted, target, template_id=TEMPLATE_ID, policy=POLICY
        )
        srv = server(
            _completed_scenario(
                [
                    _message_item(
                        "m_sec",
                        _annotation_json(ctx, [note.block_id, warm_decl.block_id]),
                    )
                ]
            )
        )
        generator, _ = make_generator(srv.url)
        journal_root = _journal_root(tmp_path, "journal-resume-section-repair")
        store_root = _store_root(tmp_path, "store-resume-section-repair")
        store_pub = derived_store.Store(store_root)
        # Seed the verified RUNNING through the section owned
        # worker's own dispatch entry and bounded publish closure (the
        # worker witness's exact interruption oracle), not through the
        # resume receipt, which carries no publish operation.
        try:
            with cw.owned_annotation_attempt(
                journal_root,
                plan.plan_bytes,
                builder,
                generator,
                original=rev_a,
                registry=registry,
                approved_blocks=blocks,
                target=target,
                grants=GRANTS_OK,
                restrictions=None,
                template_id=TEMPLATE_ID,
                policy=POLICY,
            ) as outcome:
                # The one actual adapter invocation of the exact
                # owned section worker.
                assert srv.count("/v1/responses") == 1
                assert srv.paths == ["/v1/responses"]
                assert outcome.status == "RUNNING"
                assert outcome.accepted is not None

                # Stop after the locator is recorded, before the
                # terminal commit: a controlled interruption inside
                # the publish context, after the durable attach.
                with pytest.raises(ConnectionError) as excinfo:
                    with outcome.publish(store_pub) as pub:
                        assert pub.container_id
                        envelope, _ = outcome.journal.read()
                        assert envelope["events"][-1]["state"]["status"] == "RUNNING"
                        entry = envelope["outputs"][0]
                        assert entry["attempt_id"] == outcome.attempt_id
                        assert entry["output"]["ref"] == "sha256:" + pub.container_id
                        assert entry["output"]["availability"] == "verified"
                        raise ConnectionError(
                            "synthetic interruption before the terminal commit"
                        )
        finally:
            store_pub.close()

        # The first interruption carried the retained publish
        # outcome; the journal retained the recoverable RUNNING with
        # the verified locator.
        pub_outcome = excinfo.value.owned_publish_outcome
        assert pub_outcome.container_id == pub.container_id
        container = "sha256:" + pub_outcome.container_id
        envelope = _read_journal(journal_root, plan.plan_bytes)
        assert [event["state"]["status"] for event in envelope["events"]] == [
            "PENDING",
            "CLAIMED",
            "RUNNING",
        ]
        assert envelope["outputs"][0]["output"]["ref"] == "sha256:" + pub_outcome.container_id

        # The fresh-owner repair: the one retained RUNNING locator
        # goes through the fresh typed reconstruction and the live
        # current-policy observation before COMPLETE, with zero new
        # calls.
        store_reuse = derived_store.Store(store_root)
        observations = []

        def observe():
            observations.append(POLICY)
            return POLICY

        try:
            with _section_resume(journal_root, plan.plan_bytes, builder, generator,
                                 rev_a=rev_a, registry=registry, blocks=blocks,
                                 target=target, call_allowance=1,
                                 policy_observation=observe, store=store_reuse) as repaired:
                assert repaired.path == "repair"
                assert repaired.durable_status == "COMPLETE"
                assert repaired.adapter_invocations == 0
                assert repaired.usage is None
                assert repaired.container_id == container
                assert repaired.outer_end_expired is False
        finally:
            store_reuse.close()
        # The live policy observation ran at the repair epoch (near
        # the CAS) and again before the reusable data was returned.
        assert observations and set(observations) == {POLICY}
        envelope = _read_journal(journal_root, plan.plan_bytes)
        last = envelope["events"][-1]
        assert last["state"]["status"] == "COMPLETE"
        assert last["state"]["output"]["ref"] == "sha256:" + pub_outcome.container_id
        assert last["attempt"]["diagnostic_code"] == "RECOVERED_VALID_OUTPUT"
        assert last["attempt"]["request_id"] is None
        assert srv.count("/v1/responses") == 1
        _assert_raw_available(store_a, rev_a, blocks)
    finally:
        store_a.close()
        store_b.close()
