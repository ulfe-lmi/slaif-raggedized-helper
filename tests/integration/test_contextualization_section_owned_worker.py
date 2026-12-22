"""Owned loopback witness for the section mode on the actual owned worker (010).

ONE actual combined seam extended from the owned dispatch/reuse witness
with the admitted v3 section entry: owned manifest -> OriginalStore ->
real structured text extraction -> provenance.Registry -> the genuine
admitted oversized Markdown original (the actual whole-parent
structural overflow selects the section_plus_references construction on
the real unchanged navigator) -> ParentRequestBuilder.build_adapted_request
-> the parity-gated v3 section job plan (the exact declared mode, source
revision/extraction, validated view, generation, template, policy and
runtime) -> the real AnnotationJournal (the caller's owned context) ->
the pinned gateway envelope on owned 127.0.0.1 loopback HTTP -> the
exact context result validator (support restricted to the exposed
original section and referenced bodies) -> the accepted codec's
canonical typed member on the job-specific immutable derived store ->
the durable locator attach under the same RUNNING revision -> the
terminal COMPLETE bound to the retained verified locator -> the
fresh-owner reuse entry over the reopened journal and store.

Acceptance coverage (order PAR-010-SECTION-OWNED-WORKER-A):

- the caller's exact supplied v3 plan is bound to the actual
  authoritative adapted request of the same builder; the section plan
  is admitted only on a genuine supported section result of that
  builder with the exact declared v3 mode, source revision/extraction,
  target, validated view, generation, template, policy and runtime,
  rebuilt under the same current original, registry, grants and
  restrictions before any journal or dispatch; a data-only section
  plan, a mismatched original binding, a switched declared policy and a
  switched section view are fixed refusals with no journal and no call;
- the existing owned attempt runs over the exact admitted section
  request with the one actual adapter invocation, the attempt state,
  the typed validator and the genuine observed usage; the supported
  evidence is one genuine exposed section support plus one
  referenced-only body; unknown completion and validation refusal stay
  raw-only with no implicit retry; the hidden original block outside
  the admitted view cannot support the result;
- publication uses the existing typed codec and owned
  claim/locator completion gates with the per-target generation
  fingerprint derived from the persisted v3 plan (the exact
  association between the persisted v3 generation, the original-view
  identity and the current source scope);
- the fresh-owner reuse recovers the verified artifact with zero new
  calls; the one retained RUNNING locator goes through the fresh typed
  reconstruction and the live policy observation before COMPLETE; a
  terminal non-accepted state has no reuse;
- the established v2 whole-parent behavior is preserved through the
  same entry (legacy build_request, v2 plan, attempt, publication and
  reuse with the available evidence fields unchanged).

All synthetic and offline: owned 127.0.0.1 loopback, unique synthetic
canary key, no external network, product services, real keys, GPU or
model downloads.  DHA NONE.
"""

from __future__ import annotations

import hashlib
import json

import pytest

from slaif_raggedized_helper import context_artifacts as ca
from slaif_raggedized_helper import context_job_plan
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
from test_parent_request_seam_composition import make_generator

POLICY = fingerprint(
    {"kind": "context-annotation-policy-v1", "definition": "owned-annotation-policy"}
)
# A different declared policy: the supplied plan is not the admitted
# plan with the exact trusted declarations.
POLICY_OTHER = fingerprint(
    {"kind": "context-annotation-policy-v1", "definition": "other-annotation-policy"}
)

# The route-attested model identity (same as the owned dispatch witness:
# no adapter revision, so the builder model carries no revision).
MODEL_ROUTE = ModelIdentity(
    name="synthetic-qwen",
    adapter="gateway-responses",
    declared_capabilities=frozenset({Capability.TEXT, Capability.JSON_MODE}),
)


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


def _make_builder(registry):
    return ParentRequestBuilder(
        registry,
        grants=GRANTS_OK,
        restrictions=None,
        model=MODEL_ROUTE,
        template_id=TEMPLATE_ID,
        instruction=INSTRUCTION,
        sampling=SAMPLING,
        deadline_seconds=30.0,
    )


def _section_request(registry, rev_a, struct_a):
    """The actual adaptive reconstruction on the genuine admitted
    oversized original: the section_plus_references entry."""
    blocks = struct_a.blocks
    rev_id, ext_id = rev_a.revision_id, struct_a.dependency.extraction_id
    note, target = req_target(blocks, rev_a, struct_a)
    builder = _make_builder(registry)
    adapted = builder.build_adapted_request(rev_a, rev_id, ext_id, blocks, target)
    assert isinstance(adapted, SectionAnnotationRequest)
    return blocks, note, target, builder, adapted


def _dispatch(root, plan_bytes, builder, generator, *, rev_a, registry, blocks, target):
    return cw.owned_annotation_attempt(
        root,
        plan_bytes,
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
    )


def _reuse(root, plan_bytes, builder, store, *, rev_a, registry, blocks, target,
           policy_observation=None):
    return cw.owned_annotation_reuse(
        root,
        plan_bytes,
        builder,
        original=rev_a,
        registry=registry,
        approved_blocks=blocks,
        target=target,
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=POLICY,
        runtime=None,
        policy_observation=policy_observation,
        store=store,
    )


def _read_journal(root, plan_bytes):
    handle = jobs.AnnotationJournal(root).own(plan_bytes)
    with handle:
        envelope, _ = handle.read()
    return envelope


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


def test_section_owned_dispatch_publish_and_reuse(tmp_path, server):
    store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry = _journey(tmp_path)
    try:
        blocks, note, target, builder, adapted = _section_request(
            registry, rev_a, struct_a
        )
        warm_decl = block_by_prefix(blocks, '<a id="warmup">')
        ctx = _grounded_context(note)
        # The exact v3 plan of the actual admitted section request: the
        # declared mode, source revision/extraction, validated view,
        # generation, template, policy and runtime.
        plan = context_job_plan.build_section_job_plan(
            adapted, target, template_id=TEMPLATE_ID, policy=POLICY
        )
        assert plan.plan_bytes == json.dumps(
            json.loads(plan.plan_bytes),
            sort_keys=True,
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode("utf-8")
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
        journal_root = _journal_root(tmp_path, "journal-section")
        store_root = _store_root(tmp_path, "store-section")
        store_pub = derived_store.Store(store_root)
        try:
            with _dispatch(
                journal_root,
                plan.plan_bytes,
                builder,
                generator,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target,
            ) as outcome:
                # The one actual owned adapter invocation.
                assert srv.count("/v1/responses") == 1
                assert srv.paths == ["/v1/responses"]
                assert outcome.status == "RUNNING"
                assert outcome.interrupted is False
                assert outcome.job_id == plan.job_id
                assert outcome.accepted is not None
                accepted = outcome.accepted
                # One genuine exposed section support plus one
                # referenced-only body as the supported evidence.
                assert accepted.context == ctx
                assert accepted.support_block_ids == (note.block_id, warm_decl.block_id)
                assert accepted.request_id == adapted.request.request_id
                assert accepted.target_chunk_id == target.chunk_id
                assert accepted.generation_fingerprint == adapted.generation_fingerprint
                assert accepted.original_view_fingerprint == adapted.section.fingerprint
                assert accepted.model == adapted.request.model
                assert accepted.enriched_scope == registry.bind_chunk(target)
                # The genuine observed usage of the result.
                assert outcome.usage.input_tokens == 111
                assert outcome.usage.output_tokens == 6
                # The typed validator outcome is carried.
                assert outcome.validation.status == "accepted"
                assert outcome.validation.accepted is accepted
                # The exact association between the persisted v3
                # generation, the original-view identity and the
                # current source scope.
                envelope, _ = outcome.journal.read()
                persisted = envelope["plan"]
                assert persisted["format"] == jobs.SECTION_PLAN_FORMAT
                assert persisted["mode"] == jobs.SECTION_PLAN_MODE
                assert persisted["section_view_fingerprint"] == adapted.section.fingerprint
                assert persisted["revision_id"] == rev_a.revision_id
                assert persisted["extraction_id"] == struct_a.dependency.extraction_id
                assert jobs.section_plan_generation_fingerprints(persisted) == (
                    adapted.generation_fingerprint,
                )
                # The clean publish: the existing typed codec and owned
                # claim/locator completion gates.
                with outcome.publish(store_pub) as pub:
                    container = pub.container_id
                    assert pub.job_id == plan.job_id
                    assert pub.attempt_id == outcome.attempt_id
                envelope, _ = outcome.journal.read()
                last = envelope["events"][-1]
                assert last["state"]["status"] == "COMPLETE"
                assert last["state"]["output"]["ref"] == "sha256:" + container
                assert last["attempt"]["diagnostic_code"] == "CONTEXT_ACCEPTED"
                assert last["attempt"]["request_id"] == adapted.request.request_id
                assert last["attempt"]["input_tokens"] == 111
                assert last["attempt"]["output_tokens"] == 6
                # The real typed store codec carries the exact record.
                snapshot = store_pub.load(container)
                assert len(snapshot.members) == 1
                assert ca.decode_accepted(snapshot.members[0].data) == accepted
        finally:
            store_pub.close()

        # The fresh-owner reuse over the reopened journal and store:
        # zero new calls, the exact accepted record.
        store_reuse = derived_store.Store(store_root)
        try:
            with _reuse(
                journal_root,
                plan.plan_bytes,
                builder,
                store_reuse,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target,
            ) as reused:
                assert reused.status == "COMPLETE"
                assert reused.job_id == plan.job_id
                assert reused.accepted == accepted
                envelope, _ = reused.journal.read()
                assert envelope["events"][-1]["state"]["status"] == "COMPLETE"
        finally:
            store_reuse.close()
        assert srv.count("/v1/responses") == 1
        _assert_raw_available(store_a, rev_a, blocks)
    finally:
        store_a.close()
        store_b.close()


def test_section_owned_reuse_source_handoff_binds_verified_record_to_target(
    tmp_path, server
):
    """The private owner entry issues the section-mode handoff.

    completion -> reopen -> the private owner-scoped entry over the
    verified COMPLETE evidence of the admitted v3 section
    construction: it invokes the existing verified reuse context
    under the actual trusted current declarations and the existing
    observation and reader gates, and yields the bound data inside
    that live context (exact target, generation, original view,
    support scope and text), with a counted no-new-transport
    observation and the original raw availability preserved.
    """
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
                        "m_sec_hand",
                        _annotation_json(ctx, [note.block_id, warm_decl.block_id]),
                    )
                ]
            )
        )
        generator, _ = make_generator(srv.url)
        journal_root = _journal_root(tmp_path, "journal-section-handoff")
        store_root = _store_root(tmp_path, "store-section-handoff")
        store_pub = derived_store.Store(store_root)
        try:
            with _dispatch(
                journal_root,
                plan.plan_bytes,
                builder,
                generator,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target,
            ) as outcome:
                assert outcome.status == "RUNNING"
                with outcome.publish(store_pub):
                    pass
        finally:
            store_pub.close()
        assert srv.count("/v1/responses") == 1

        # The private owner-scoped entry over the reopened verified
        # evidence, under the actual trusted current declarations
        # (the same policy as the bound plan) and the existing live
        # observation gate, yields the bound data of the section
        # construction inside the live context.
        store_reuse = derived_store.Store(store_root)
        try:
            with cw._owned_source_handoff(
                journal_root,
                plan.plan_bytes,
                builder,
                original=rev_a,
                registry=registry,
                approved_blocks=blocks,
                target=target,
                grants=GRANTS_OK,
                restrictions=None,
                template_id=TEMPLATE_ID,
                policy=POLICY,
                policy_observation=lambda: POLICY,
                store=store_reuse,
            ) as handoff:
                assert type(handoff) is cw._SourceHandoff
                assert handoff.job_id == plan.job_id
                # The exact original target chunk of the admitted
                # section construction: the live chunk itself.
                assert handoff.target is target
                assert handoff.target.chunk_id == target.chunk_id
                # The exact target, generation, original view, support
                # scope and text of the durably verified record.
                assert handoff.accepted == outcome.accepted
                assert handoff.accepted.target_chunk_id == target.chunk_id
                assert (
                    handoff.accepted.generation_fingerprint
                    == adapted.generation_fingerprint
                )
                assert (
                    handoff.accepted.original_view_fingerprint
                    == adapted.section.fingerprint
                )
                assert handoff.accepted.support_block_ids == (
                    note.block_id,
                    warm_decl.block_id,
                )
                assert handoff.accepted.enriched_scope == registry.bind_chunk(target)
                assert handoff.accepted.context == ctx
        finally:
            store_reuse.close()
        # The counted no-new-transport observation.
        assert srv.count("/v1/responses") == 1
        _assert_raw_available(store_a, rev_a, blocks)
    finally:
        store_a.close()
        store_b.close()


def test_section_owned_interrupted_publish_repaired_reuse(tmp_path, server):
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
        journal_root = _journal_root(tmp_path, "journal-repair")
        store_root = _store_root(tmp_path, "store-repair")
        store_pub = derived_store.Store(store_root)
        try:
            with _dispatch(
                journal_root,
                plan.plan_bytes,
                builder,
                generator,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target,
            ) as outcome:
                assert outcome.status == "RUNNING"
                assert outcome.accepted is not None
                # Stop after the locator is recorded, before the
                # terminal commit: a controlled interruption inside the
                # publish context, after the durable attach.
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

        # The first interruption carried the retained publish outcome;
        # the journal retained the recoverable RUNNING with the
        # verified locator.
        pub_outcome = excinfo.value.owned_publish_outcome
        assert pub_outcome.container_id == pub.container_id
        envelope = _read_journal(journal_root, plan.plan_bytes)
        assert [event["state"]["status"] for event in envelope["events"]] == [
            "PENDING",
            "CLAIMED",
            "RUNNING",
        ]
        assert envelope["outputs"][0]["output"]["ref"] == "sha256:" + pub_outcome.container_id

        # The fresh-owner repair: the one retained RUNNING locator goes
        # through the fresh typed reconstruction and the live policy
        # observation before COMPLETE, with zero new calls.
        store_reuse = derived_store.Store(store_root)
        observations = []

        def observe():
            observations.append(POLICY)
            return POLICY

        try:
            with _reuse(
                journal_root,
                plan.plan_bytes,
                builder,
                store_reuse,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target,
                policy_observation=observe,
            ) as reused:
                assert reused.status == "COMPLETE"
                assert reused.job_id == plan.job_id
                assert reused.accepted == outcome.accepted
                assert reused.accepted.original_view_fingerprint == adapted.section.fingerprint
                envelope, _ = reused.journal.read()
                last = envelope["events"][-1]
                assert last["state"]["status"] == "COMPLETE"
                assert last["state"]["output"]["ref"] == "sha256:" + pub_outcome.container_id
                assert last["attempt"]["diagnostic_code"] == "RECOVERED_VALID_OUTPUT"
                assert last["attempt"]["request_id"] is None
        finally:
            store_reuse.close()
        # The live policy observation ran at the repair epoch (near the
        # CAS) and again before the reusable data was returned.
        assert observations and set(observations) == {POLICY}
        assert srv.count("/v1/responses") == 1
        _assert_raw_available(store_a, rev_a, blocks)
    finally:
        store_a.close()
        store_b.close()


def test_section_plan_grants_no_source_authority(tmp_path, server):
    store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry = _journey(tmp_path)
    try:
        blocks, note, target, builder, adapted = _section_request(
            registry, rev_a, struct_a
        )
        plan = context_job_plan.build_section_job_plan(
            adapted, target, template_id=TEMPLATE_ID, policy=POLICY
        )
        srv = server(
            _completed_scenario(
                [
                    _message_item(
                        "m_sec", _annotation_json("unused", [note.block_id])
                    )
                ]
            )
        )
        generator, _ = make_generator(srv.url)

        # A mismatched original binding: the trusted builder refuses
        # the exact request before any authority is granted.
        journal_root = _journal_root(tmp_path, "journal-mismatch")
        with pytest.raises(cw.ContextWorkerError) as excinfo:
            with _dispatch(
                journal_root,
                plan.plan_bytes,
                builder,
                generator,
                rev_a=rev_b,
                registry=registry,
                blocks=blocks,
                target=target,
            ):
                raise AssertionError("mismatched original admission")
        assert excinfo.value.code == "request"
        assert list(journal_root.iterdir()) == []
        assert srv.count("/v1/responses") == 0

        # A switched declared policy: the supplied plan is not the
        # admitted plan with the exact trusted declarations.
        plan_other = context_job_plan.build_section_job_plan(
            adapted, target, template_id=TEMPLATE_ID, policy=POLICY_OTHER
        )
        journal_root = _journal_root(tmp_path, "journal-policy")
        with pytest.raises(cw.ContextWorkerError) as excinfo:
            with _dispatch(
                journal_root,
                plan_other.plan_bytes,
                builder,
                generator,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target,
            ):
                raise AssertionError("switched declared policy admission")
        assert excinfo.value.code == "plan"
        assert list(journal_root.iterdir()) == []
        assert srv.count("/v1/responses") == 0

        # A switched section view: the genuine v3 plan of the other
        # admitted section of the same original is data only against
        # this target; the builder's actual reconstruction of this
        # target is the authority and does not match the plan.
        warm_body = block_by_prefix(blocks, "warm0000")
        target_other = manual_chunk(
            (warm_body,),
            derived_paths(blocks)[warm_body.block_id],
            revision_id=rev_a.revision_id,
            extraction_id=struct_a.dependency.extraction_id,
        )
        journal_root = _journal_root(tmp_path, "journal-view")
        with pytest.raises(cw.ContextWorkerError) as excinfo:
            with _dispatch(
                journal_root,
                plan.plan_bytes,
                builder,
                generator,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target_other,
            ):
                raise AssertionError("switched section view admission")
        assert excinfo.value.code == "plan"
        assert list(journal_root.iterdir()) == []
        assert srv.count("/v1/responses") == 0
        _assert_raw_available(store_a, rev_a, blocks)
    finally:
        store_a.close()
        store_b.close()


def test_section_hidden_block_support_refused_raw_only(tmp_path, server):
    store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry = _journey(tmp_path)
    try:
        blocks, note, target, builder, adapted = _section_request(
            registry, rev_a, struct_a
        )
        plan = context_job_plan.build_section_job_plan(
            adapted, target, template_id=TEMPLATE_ID, policy=POLICY
        )
        # A hidden original block outside the admitted view (selected
        # section plus referenced bodies): it cannot support the result.
        hidden = block_by_prefix(blocks, "fill0000")
        ctx = _grounded_context(note)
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
        journal_root = _journal_root(tmp_path, "journal-hidden")
        with _dispatch(
            journal_root,
            plan.plan_bytes,
            builder,
            generator,
            rev_a=rev_a,
            registry=registry,
            blocks=blocks,
            target=target,
        ) as outcome:
            assert srv.count("/v1/responses") == 1
            assert outcome.status == "REJECTED"
            assert outcome.accepted is None
            assert outcome.publish is None
            assert outcome.request_id == adapted.request.request_id
            assert outcome.validation.status == "rejected"
            assert outcome.validation.reason == "view"
            # The genuine observed usage is retained on the raw-only
            # terminal attempt.
            assert outcome.usage.input_tokens == 111
            assert outcome.usage.output_tokens == 6
            envelope, _ = outcome.journal.read()
            last = envelope["events"][-1]
            assert last["state"]["status"] == "REJECTED"
            assert last["attempt"]["diagnostic_code"] == "CONTEXT_REJECT_VIEW"
            assert last["attempt"]["output"] is None
            assert envelope["outputs"] == []
        # No implicit retry, no reusable accepted evidence.
        assert srv.count("/v1/responses") == 1
        store_root = _store_root(tmp_path, "store-hidden")
        store_reuse = derived_store.Store(store_root)
        try:
            with pytest.raises(cw.ContextWorkerError) as excinfo:
                with _reuse(
                    journal_root,
                    plan.plan_bytes,
                    builder,
                    store_reuse,
                    rev_a=rev_a,
                    registry=registry,
                    blocks=blocks,
                    target=target,
                ):
                    raise AssertionError("terminal non-accepted reuse")
            assert excinfo.value.code == "retry"
        finally:
            store_reuse.close()
        _assert_raw_available(store_a, rev_a, blocks)
    finally:
        store_a.close()
        store_b.close()


def test_whole_parent_entry_preserved(tmp_path, server):
    store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry = _journey(tmp_path)
    try:
        # The established v2 whole-parent behavior through the same
        # entry: the legacy build_request on the still-fitting small
        # original, the v2 plan, attempt, publication and reuse.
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
        plan = context_job_plan.build_job_plan(
            built, target_b, template_id=TEMPLATE_ID, policy=POLICY
        )
        ctx = _grounded_context(body)
        srv = server(
            _completed_scenario(
                [_message_item("m_parent", _annotation_json(ctx, [body.block_id]))]
            )
        )
        generator, _ = make_generator(srv.url)
        journal_root = _journal_root(tmp_path, "journal-parent")
        store_root = _store_root(tmp_path, "store-parent")
        store_pub = derived_store.Store(store_root)
        try:
            with cw.owned_annotation_attempt(
                journal_root,
                plan.plan_bytes,
                builder,
                generator,
                original=rev_b,
                registry=registry,
                approved_blocks=blocks_b,
                target=target_b,
                grants=GRANTS_OK,
                restrictions=None,
                template_id=TEMPLATE_ID,
                policy=POLICY,
            ) as outcome:
                assert srv.count("/v1/responses") == 1
                assert outcome.status == "RUNNING"
                accepted = outcome.accepted
                assert accepted is not None
                assert accepted.context == ctx
                assert accepted.support_block_ids == (body.block_id,)
                assert accepted.original_view_fingerprint == built.parent.fingerprint
                assert accepted.generation_fingerprint == built.generation_fingerprint
                assert accepted.request_id == built.request.request_id
                assert outcome.usage.input_tokens == 111
                with outcome.publish(store_pub) as pub:
                    container = pub.container_id
                envelope, _ = outcome.journal.read()
                last = envelope["events"][-1]
                assert last["state"]["status"] == "COMPLETE"
                assert last["state"]["output"]["ref"] == "sha256:" + container
                assert last["attempt"]["diagnostic_code"] == "CONTEXT_ACCEPTED"
                assert last["attempt"]["request_id"] == built.request.request_id
                assert last["attempt"]["input_tokens"] == 111
                assert last["attempt"]["output_tokens"] == 6
        finally:
            store_pub.close()
        store_reuse = derived_store.Store(store_root)
        try:
            with cw.owned_annotation_reuse(
                journal_root,
                plan.plan_bytes,
                builder,
                original=rev_b,
                registry=registry,
                approved_blocks=blocks_b,
                target=target_b,
                grants=GRANTS_OK,
                restrictions=None,
                template_id=TEMPLATE_ID,
                policy=POLICY,
                runtime=None,
                policy_observation=None,
                store=store_reuse,
            ) as reused:
                assert reused.status == "COMPLETE"
                assert reused.job_id == plan.job_id
                assert reused.accepted == accepted
        finally:
            store_reuse.close()
        assert srv.count("/v1/responses") == 1
        _assert_raw_available(store_b, rev_b, blocks_b)
    finally:
        store_a.close()
        store_b.close()
