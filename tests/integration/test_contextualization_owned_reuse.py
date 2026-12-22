"""Owned loopback witness for the accepted-artifact publication and reuse (010).

ONE actual combined seam extended from the owned dispatch witness: owned
manifest -> OriginalStore -> real structured text extraction ->
provenance.Registry -> deterministic chunk-counter fixture chunks ->
ParentRequestBuilder -> the parity-gated annotation job plan -> the real
AnnotationJournal (the caller's owned context) -> the pinned gateway
envelope on owned 127.0.0.1 loopback HTTP -> the exact context result
validator -> the accepted codec's canonical typed member on the
job-specific immutable derived store -> the durable locator attach under
the same RUNNING revision -> the terminal COMPLETE bound to the retained
verified locator -> the fresh-owner reuse entry over the reopened
journal and store.

Acceptance coverage (order PAR-010-OWNED-REUSE-A):

- the accepted attempt publishes the canonical typed representation
  through the exact job-specific immutable store, attaches its locator
  under the same RUNNING revision and only then promotes to COMPLETE on
  a clean publish exit; the publish closure is established by the
  dispatch itself at the actual dispatch success, capturing the exact
  accepted result and the actually available usage as its lexical
  variables, takes only the store and has no replaceable record shape,
  and a substituted nominal witness cannot drive it; a controlled
  interruption after the durable attach leaves
  a recoverable RUNNING, and the fresh-owner reuse entry recovers it
  against durable evidence with the typed member review and the live
  current-policy observation, the last caller observation of each
  repair epoch, near the CAS -- one total owned loopback call across
  dispatch, recovery and reuse, the complete accepted identity/scope
  returned with no new transport invocation;
- the clean publish path yields a completed journal whose terminal
  attempt carries the fixed CONTEXT_ACCEPTED diagnostic, the bound
  verified output and the actually available usage of the observed
  result, and the fresh-owner reuse over the reopened journal and
  store returns the exact accepted record;
- the foreign-support and review-required fixtures persist the fixed
  distinct terminal raw-only states, keep the original raw availability
  and expose no reusable accepted evidence (the reuse entry observes
  the fixed no-retry refusal);
- the uncertain transport result persists UNKNOWN_COMPLETION with the
  durable attempt identity and the unchanged original material, with no
  retry and no re-dispatch;
- a parent or prompt revision recomputes a different generation and job
  identity without reusing the prior artifact;
- a decodable payload whose original-view identity differs leaves its
  retained RUNNING uncompleted, even though the derived store and the
  outer job binding can read the member;
- a RUNNING without a verified locator has no automatic retry, a
  changed current policy or runtime declaration has no reuse or retry,
  and a changed current-policy observation between the repair epochs,
  with the source and the durable member staying fixed, refuses with
  no COMPLETE commit.

All synthetic and offline: owned 127.0.0.1 loopback, unique synthetic
canary key, no external network, product services, real keys, GPU or
model downloads.  No worker scheduler or live retry behavior, no batch
or explicit retry policy in this lane.  DHA NONE.
"""

from __future__ import annotations

import hashlib
import json
import inspect
import dataclasses
from dataclasses import replace

import pytest

from slaif_raggedized_helper import context_artifacts as ca
from slaif_raggedized_helper import context_worker as cw
from slaif_raggedized_helper import derived_store, job_records as records
from slaif_raggedized_helper import jobs, structured_text as st
from slaif_raggedized_helper.context_generation import Sampling
from slaif_raggedized_helper.context_job_plan import build_job_plan
from slaif_raggedized_helper.schema import Capability, ModelIdentity, fingerprint

from test_parent_request_seam_composition import (
    GRANTS_OK,
    MODEL_NAME,
    TEMPLATE_ID,
    build_journey,
    make_builder,
    make_generator,
)

POLICY = fingerprint(
    {"kind": "context-annotation-policy-v1", "definition": "owned-annotation-policy"}
)
# A different current policy: no automatic retry under the bound plan.
POLICY_OTHER = fingerprint(
    {"kind": "context-annotation-policy-v1", "definition": "other-annotation-policy"}
)

# The route-attested model identity (same as the owned dispatch witness).
MODEL_ROUTE = ModelIdentity(
    name=MODEL_NAME,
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


def _wire(value) -> bytes:
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).encode("utf-8")


def _journey(tmp_path):
    store, rev_a, rev_b, struct_a, struct_b, registry, result_a, result_b = build_journey(tmp_path)
    target1, target2 = result_a.chunks
    blocks = struct_a.blocks
    extraction_id = struct_a.dependency.extraction_id
    return (
        store,
        rev_a,
        rev_b,
        struct_a,
        struct_b,
        registry,
        blocks,
        extraction_id,
        target1,
        target2,
        result_a,
        result_b,
    )


def _plan_for(builder, rev_a, extraction_id, blocks, target):
    built = builder.build_request(rev_a.revision_id, extraction_id, blocks, target)
    plan = build_job_plan(built, target, template_id=TEMPLATE_ID, policy=POLICY)
    return built, plan


def _dispatch(
    root,
    plan_bytes,
    builder,
    generator,
    *,
    rev_a,
    registry,
    blocks,
    target,
    grants=GRANTS_OK,
    restrictions=None,
):
    return cw.owned_annotation_attempt(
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
        template_id=TEMPLATE_ID,
        policy=POLICY,
    )


def _reuse(
    root,
    plan_bytes,
    builder,
    store,
    *,
    rev_a,
    registry,
    blocks,
    target,
    grants=GRANTS_OK,
    restrictions=None,
    policy=POLICY,
    runtime=None,
    policy_observation=None,
):
    return cw.owned_annotation_reuse(
        root,
        plan_bytes,
        builder,
        original=rev_a,
        registry=registry,
        approved_blocks=blocks,
        target=target,
        grants=grants,
        restrictions=restrictions,
        template_id=TEMPLATE_ID,
        policy=policy,
        runtime=runtime,
        policy_observation=policy_observation,
        store=store,
    )


def _read_journal(root, plan_bytes):
    """Reopen the durable journal as a fresh owner and return its envelope."""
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
                "id": "resp_owned",
                "object": "response",
                "created_at": 123,
                "status": "completed",
                "model": MODEL_NAME,
                "output": output_items,
                "usage": {"input_tokens": usage[0], "output_tokens": usage[1]},
            },
        )

    return scenario


def _annotation_json(context, supports, needs_review=False) -> str:
    return json.dumps(
        {"context": context, "support_block_ids": supports, "needs_review": needs_review}
    )


def _widest_source_fragment(target):
    """The target's substantive original fragment: the widest source fragment."""
    source = [f for f in target.fragments if f.kind == "source"]
    return max(source, key=lambda fragment: fragment.end - fragment.start)


def _grounded_context(fragment) -> str:
    """Controlled context taken directly from the fragment's own text."""
    return " ".join(fragment.copied_text.split()[:12])


class _InterruptingGenerator:
    """Test-owned protocol adapter: fails once the call is in flight."""

    def __init__(self, identity: ModelIdentity) -> None:
        self.identity = identity
        self.calls = 0

    def generate(self, request):
        self.calls += 1
        raise ConnectionError("synthetic post-submission interruption")


def _assert_raw_available(store, rev_a, blocks):
    """The original records stay intact and raw-only available."""
    _, raw = store.read_verified(rev_a.revision_id, max_bytes=2**20)
    assert hashlib.sha256(raw).hexdigest() == rev_a.source.sha256
    assert st.extract(store, rev_a.revision_id).blocks == blocks


def test_owned_reuse_interrupted_recover_one_call(tmp_path, server):
    (
        store,
        rev_a,
        rev_b,
        struct_a,
        struct_b,
        registry,
        blocks,
        extraction_id,
        target1,
        target2,
        result_a,
        result_b,
    ) = _journey(tmp_path)
    try:
        support = _widest_source_fragment(target1)
        ctx1 = _grounded_context(support)
        srv = server(
            _completed_scenario(
                [_message_item("m_acc", _annotation_json(ctx1, [support.block_id]))]
            )
        )
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = _journal_root(tmp_path, "journal-recover")
        store_root = _store_root(tmp_path, "store-recover")
        store_pub = derived_store.Store(store_root)
        try:
            with _dispatch(
                journal_root,
                plan1.plan_bytes,
                builder,
                generator,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target1,
            ) as outcome:
                assert srv.count("/v1/responses") == 1
                assert outcome.status == "RUNNING"
                assert outcome.accepted is not None
                # Stop after the locator is recorded, before the terminal
                # commit: a controlled interruption inside the publish
                # context, after the durable attach.
                with pytest.raises(ConnectionError) as excinfo:
                    with outcome.publish(store_pub) as pub:
                        assert pub.container_id
                        assert pub.job_id == plan1.job_id
                        assert pub.attempt_id == outcome.attempt_id
                        envelope, _ = outcome.journal.read()
                        assert envelope["events"][-1]["state"]["status"] == "RUNNING"
                        entry = envelope["outputs"][0]
                        assert entry["attempt_id"] == outcome.attempt_id
                        assert entry["output"]["ref"] == "sha256:" + pub.container_id
                        assert entry["output"]["availability"] == "verified"
                        raise ConnectionError("synthetic interruption before the terminal commit")
        finally:
            store_pub.close()

        # The first interruption carried the retained publish outcome;
        # the journal retained the recoverable RUNNING with the locator.
        pub_outcome = excinfo.value.owned_publish_outcome
        assert pub_outcome.container_id == pub.container_id
        envelope = _read_journal(journal_root, plan1.plan_bytes)
        assert [event["state"]["status"] for event in envelope["events"]] == [
            "PENDING",
            "CLAIMED",
            "RUNNING",
        ]
        assert envelope["outputs"][0]["output"]["ref"] == "sha256:" + pub_outcome.container_id

        # Reopen the journal and the immutable store as a fresh owner:
        # recover against the durable evidence, no new transport call.
        store_reuse = derived_store.Store(store_root)
        try:
            with _reuse(
                journal_root,
                plan1.plan_bytes,
                builder,
                store_reuse,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target1,
            ) as reused:
                # The complete accepted identity/scope, the exact record.
                assert reused.status == "COMPLETE"
                assert reused.job_id == plan1.job_id
                assert reused.accepted == outcome.accepted
                assert reused.accepted.context == ctx1
                assert reused.accepted.support_block_ids == (support.block_id,)
                assert reused.accepted.original_view_fingerprint == built1.parent.fingerprint
                assert built1.generation_fingerprint == plan1.generation_fingerprint
                assert reused.accepted.generation_fingerprint == plan1.generation_fingerprint
                assert reused.accepted.request_id == built1.request.request_id
                assert reused.accepted.model == built1.request.model
                assert reused.accepted.target_chunk_id == target1.chunk_id
                assert reused.accepted.enriched_scope == outcome.accepted.enriched_scope
                envelope, _ = reused.journal.read()
                last = envelope["events"][-1]
                assert last["state"]["status"] == "COMPLETE"
                assert last["state"]["output"]["ref"] == "sha256:" + pub_outcome.container_id
                assert last["attempt"]["diagnostic_code"] == "RECOVERED_VALID_OUTPUT"
                # The frozen repair record carries no live request
                # identity; the durable request identity is the
                # accepted record's own.
                assert last["attempt"]["request_id"] is None
        finally:
            store_reuse.close()

        # One total call across dispatch, recovery and reuse.
        assert srv.count("/v1/responses") == 1
        assert srv.paths == ["/v1/responses"]
        _assert_raw_available(store, rev_a, blocks)
    finally:
        store.close()


def test_owned_reuse_clean_publish_then_reuse(tmp_path, server):
    (
        store,
        rev_a,
        rev_b,
        struct_a,
        struct_b,
        registry,
        blocks,
        extraction_id,
        target1,
        target2,
        result_a,
        result_b,
    ) = _journey(tmp_path)
    try:
        support = _widest_source_fragment(target1)
        ctx1 = _grounded_context(support)
        srv = server(
            _completed_scenario(
                [_message_item("m_acc", _annotation_json(ctx1, [support.block_id]))]
            )
        )
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = _journal_root(tmp_path, "journal-clean")
        store_root = _store_root(tmp_path, "store-clean")
        store_pub = derived_store.Store(store_root)
        try:
            with _dispatch(
                journal_root,
                plan1.plan_bytes,
                builder,
                generator,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target1,
            ) as outcome:
                assert outcome.status == "RUNNING"
                with outcome.publish(store_pub) as pub:
                    container = pub.container_id
                # The clean publish exit promoted the attempt to
                # COMPLETE bound to the retained verified locator.
                envelope, _ = outcome.journal.read()
                last = envelope["events"][-1]
                assert last["state"]["status"] == "COMPLETE"
                assert last["state"]["output"]["ref"] == "sha256:" + container
                assert last["attempt"]["diagnostic_code"] == "CONTEXT_ACCEPTED"
                assert last["attempt"]["request_id"] == built1.request.request_id
                assert last["attempt"]["attempt_id"] == outcome.attempt_id
                # The actually available usage of the observed result
                # is preserved in the same-owner COMPLETE attempt.
                assert last["attempt"]["input_tokens"] == 111
                assert last["attempt"]["output_tokens"] == 6
        finally:
            store_pub.close()

        # The completed result yields the exact accepted record through
        # the reuse path with no new transport invocation.
        store_reuse = derived_store.Store(store_root)
        try:
            with _reuse(
                journal_root,
                plan1.plan_bytes,
                builder,
                store_reuse,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target1,
            ) as reused:
                assert reused.status == "COMPLETE"
                assert reused.accepted == outcome.accepted
        finally:
            store_reuse.close()
        assert srv.count("/v1/responses") == 1
        _assert_raw_available(store, rev_a, blocks)
    finally:
        store.close()


def test_owned_reuse_source_handoff_binds_verified_record_to_target(tmp_path, server):
    """The private owner entry issues the owner-verified handoff.

    completion -> reopen -> the private owner-scoped entry over the
    verified COMPLETE evidence: it invokes the existing verified
    reuse context under the actual trusted current declarations and
    the existing observation and reader gates, and yields the bound
    data inside that live context (exact target, generation,
    original view, support scope and text), with a counted
    no-new-transport observation, the ordinary reuse result shape and
    the public exports preserved, and the original raw availability
    intact.
    """
    (
        store,
        rev_a,
        rev_b,
        struct_a,
        struct_b,
        registry,
        blocks,
        extraction_id,
        target1,
        target2,
        result_a,
        result_b,
    ) = _journey(tmp_path)
    try:
        support = _widest_source_fragment(target1)
        ctx1 = _grounded_context(support)
        srv = server(
            _completed_scenario(
                [_message_item("m_acc", _annotation_json(ctx1, [support.block_id]))]
            )
        )
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = _journal_root(tmp_path, "journal-handoff")
        store_root = _store_root(tmp_path, "store-handoff")
        store_pub = derived_store.Store(store_root)
        try:
            with _dispatch(
                journal_root,
                plan1.plan_bytes,
                builder,
                generator,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target1,
            ) as outcome:
                with outcome.publish(store_pub):
                    pass
        finally:
            store_pub.close()
        assert srv.count("/v1/responses") == 1

        # The ordinary reuse result shape and the public exports are
        # preserved: the handoff is not added to either.
        assert [f.name for f in dataclasses.fields(cw.OwnedReuseOutcome)] == [
            "job_id",
            "status",
            "accepted",
            "revision",
            "journal",
        ]
        assert cw.__all__ == [
            "ContextWorkerError",
            "OwnedDispatchOutcome",
            "owned_annotation_attempt",
            "OwnedPublishOutcome",
            "OwnedReuseOutcome",
            "owned_annotation_reuse",
        ]

        # The private owner-scoped entry over the reopened verified
        # evidence, under the actual trusted current declarations
        # (the same policy as the bound plan) and the existing live
        # observation gate, yields the bound data inside the live
        # context.
        store_reuse = derived_store.Store(store_root)
        try:
            with cw._owned_source_handoff(
                journal_root,
                plan1.plan_bytes,
                builder,
                original=rev_a,
                registry=registry,
                approved_blocks=blocks,
                target=target1,
                grants=GRANTS_OK,
                restrictions=None,
                template_id=TEMPLATE_ID,
                policy=POLICY,
                policy_observation=lambda: POLICY,
                store=store_reuse,
            ) as handoff:
                assert type(handoff) is cw._SourceHandoff
                assert handoff.job_id == plan1.job_id
                # The exact original target chunk: the admitted
                # current source/target identity is the live chunk
                # itself, not a copy carried by the record.
                assert handoff.target is target1
                assert handoff.target.chunk_id == target1.chunk_id
                # The exact target, generation, original view, support
                # scope and text of the durably verified record.
                assert handoff.accepted == outcome.accepted
                assert handoff.accepted.target_chunk_id == target1.chunk_id
                assert (
                    handoff.accepted.generation_fingerprint
                    == built1.generation_fingerprint
                )
                assert (
                    handoff.accepted.original_view_fingerprint
                    == built1.parent.fingerprint
                )
                assert handoff.accepted.support_block_ids == (support.block_id,)
                assert handoff.accepted.enriched_scope == registry.bind_chunk(target1)
                assert handoff.accepted.context == ctx1
        finally:
            store_reuse.close()
        # The counted no-new-transport observation: the handoff was
        # issued on the reopened verified evidence with the transport
        # count unchanged since the one dispatch invocation.
        assert srv.count("/v1/responses") == 1
        _assert_raw_available(store, rev_a, blocks)
    finally:
        store.close()


def test_owned_reuse_source_handoff_bounded_refusals(tmp_path, server):
    """Bounded fixed refusals around the owner-verified handoff.

    The closed entry surface accepts no detached AcceptedContext,
    accepted value or carrier as a parameter (no detached admission
    path); the negative authority comes from the actual owner gate
    through the private entry: a wrong caller-supplied target and an
    incompatible generation are fixed pre-journal refusals over the
    verified COMPLETE evidence, with no journal mutation, no new
    transport and the raw availability preserved.
    """
    (
        store,
        rev_a,
        rev_b,
        struct_a,
        struct_b,
        registry,
        blocks,
        extraction_id,
        target1,
        target2,
        result_a,
        result_b,
    ) = _journey(tmp_path)
    try:
        support = _widest_source_fragment(target1)
        ctx1 = _grounded_context(support)
        srv = server(
            _completed_scenario(
                [_message_item("m_acc", _annotation_json(ctx1, [support.block_id]))]
            )
        )
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = _journal_root(tmp_path, "journal-handoff-refusal")
        store_root = _store_root(tmp_path, "store-handoff-refusal")
        store_pub = derived_store.Store(store_root)
        try:
            with _dispatch(
                journal_root,
                plan1.plan_bytes,
                builder,
                generator,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target1,
            ) as outcome:
                with outcome.publish(store_pub) as pub:
                    container = pub.container_id
        finally:
            store_pub.close()
        assert srv.count("/v1/responses") == 1
        envelope = _read_journal(journal_root, plan1.plan_bytes)
        assert envelope["events"][-1]["state"]["status"] == "COMPLETE"

        # The closed entry surface: the private owner entry carries
        # the same authoritative boundary as the reuse context and no
        # parameter accepts a detached decoded record, an accepted
        # value or a carrier; the public entries are unchanged.
        handoff_params = list(inspect.signature(cw._owned_source_handoff).parameters)
        assert handoff_params == [
            "journal_root",
            "plan_bytes",
            "builder",
            "original",
            "registry",
            "approved_blocks",
            "target",
            "grants",
            "restrictions",
            "template_id",
            "policy",
            "runtime",
            "policy_observation",
            "store",
        ]
        reuse_params = list(inspect.signature(cw.owned_annotation_reuse).parameters)
        assert reuse_params == [
            "journal_root",
            "plan_bytes",
            "builder",
            "original",
            "registry",
            "approved_blocks",
            "target",
            "grants",
            "restrictions",
            "template_id",
            "policy",
            "runtime",
            "policy_observation",
            "store",
        ]
        dispatch_params = list(inspect.signature(cw.owned_annotation_attempt).parameters)
        assert dispatch_params == [
            "journal_root",
            "plan_bytes",
            "builder",
            "generator",
            "original",
            "registry",
            "approved_blocks",
            "target",
            "grants",
            "restrictions",
            "template_id",
            "policy",
            "runtime",
        ]

        store_reuse = derived_store.Store(store_root)
        try:
            # The detached codec record: the durable member decodes
            # out-of-band to the same value, but no entry accepts it
            # and the decode alone carries no ownership.
            member = store_reuse.load(container).members[0].data
            detached = ca.decode_accepted(member)
            assert detached == outcome.accepted

            # Wrong caller-supplied target over the verified COMPLETE
            # evidence through the actual owner gate: the supplied
            # plan is not the complete admission plan of the
            # reconstruction of that target; the fixed pre-journal
            # refusal, no handoff, no journal mutation.
            with pytest.raises(cw.ContextWorkerError) as refused:
                with cw._owned_source_handoff(
                    journal_root,
                    plan1.plan_bytes,
                    builder,
                    original=rev_a,
                    registry=registry,
                    approved_blocks=blocks,
                    target=target2,
                    grants=GRANTS_OK,
                    restrictions=None,
                    template_id=TEMPLATE_ID,
                    policy=POLICY,
                    store=store_reuse,
                ):
                    pass
            assert refused.value.code == "plan"

            # Incompatible generation through the actual owner gate:
            # a changed sampling recomputes the generation, so the
            # bound plan is not that builder's complete admission
            # plan; the fixed pre-journal refusal, no cross-generation
            # availability.
            builder_prompt = make_builder(
                registry, model=MODEL_ROUTE, sampling=Sampling(temperature=0.5, top_p=0.9)
            )
            with pytest.raises(cw.ContextWorkerError) as refused:
                with cw._owned_source_handoff(
                    journal_root,
                    plan1.plan_bytes,
                    builder_prompt,
                    original=rev_a,
                    registry=registry,
                    approved_blocks=blocks,
                    target=target1,
                    grants=GRANTS_OK,
                    restrictions=None,
                    template_id=TEMPLATE_ID,
                    policy=POLICY,
                    store=store_reuse,
                ):
                    pass
            assert refused.value.code == "plan"

            # The verified evidence is unchanged by the refusals.
            envelope = _read_journal(journal_root, plan1.plan_bytes)
            assert envelope["events"][-1]["state"]["status"] == "COMPLETE"
            assert envelope["events"][-1]["state"]["output"]["ref"] == "sha256:" + container
            assert store_reuse.load(container).members[0].data == member
        finally:
            store_reuse.close()
        assert srv.count("/v1/responses") == 1
        _assert_raw_available(store, rev_a, blocks)
    finally:
        store.close()


def test_owned_reuse_substituted_witness_cannot_publish(tmp_path, server):
    (
        store,
        rev_a,
        rev_b,
        struct_a,
        struct_b,
        registry,
        blocks,
        extraction_id,
        target1,
        target2,
        result_a,
        result_b,
    ) = _journey(tmp_path)
    try:
        support = _widest_source_fragment(target1)
        ctx1 = _grounded_context(support)
        srv = server(
            _completed_scenario(
                [_message_item("m_acc", _annotation_json(ctx1, [support.block_id]))]
            )
        )
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = _journal_root(tmp_path, "journal-witness")
        store_root = _store_root(tmp_path, "store-witness")
        store_pub = derived_store.Store(store_root)
        try:
            with _dispatch(
                journal_root,
                plan1.plan_bytes,
                builder,
                generator,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target1,
            ) as outcome:
                # The publish callable is the dispatch's own closure:
                # it takes only the store and has no replaceable
                # record shape, and a replaced outcome record cannot
                # select bytes for publication.
                assert outcome.publish is not None
                assert callable(outcome.publish)
                assert list(inspect.signature(outcome.publish).parameters) == ["store"]
                assert not hasattr(outcome.publish, "accepted")
                assert not hasattr(outcome.publish, "usage")
                # A controlled nominal copy of the outcome with the
                # different original view cannot drive it: no
                # parameter surface accepts the substitute, and the
                # operation publishes the dispatch's own record.
                other_view = "sha256:" + hashlib.sha256(b"other-view").hexdigest()
                variant = replace(outcome.accepted, original_view_fingerprint=other_view)
                substitute = replace(outcome, accepted=variant)
                assert substitute.publish is outcome.publish
                with substitute.publish(store_pub) as pub:
                    pass
                # The durable evidence is the dispatch's own accepted
                # record: the substituted witness produced no locator
                # for the variant and no COMPLETE of the variant.
                snapshot = store_pub.load(pub.container_id)
                assert snapshot.members[0].data == ca.encode_accepted(outcome.accepted)
                assert snapshot.members[0].data != ca.encode_accepted(variant)
                envelope, _ = outcome.journal.read()
                last = envelope["events"][-1]
                assert last["state"]["status"] == "COMPLETE"
                assert last["state"]["output"]["ref"] == "sha256:" + pub.container_id
                assert last["attempt"]["diagnostic_code"] == "CONTEXT_ACCEPTED"
                assert last["attempt"]["input_tokens"] == 111
                assert last["attempt"]["output_tokens"] == 6
        finally:
            store_pub.close()
        assert srv.count("/v1/responses") == 1
        _assert_raw_available(store, rev_a, blocks)
    finally:
        store.close()


def test_owned_reuse_foreign_support_and_review_raw_availability(tmp_path, server):
    (
        store,
        rev_a,
        rev_b,
        struct_a,
        struct_b,
        registry,
        blocks,
        extraction_id,
        target1,
        target2,
        result_a,
        result_b,
    ) = _journey(tmp_path)
    try:
        builder = make_builder(registry, model=MODEL_ROUTE)

        # Foreign support: fixed distinct terminal, raw availability,
        # no reusable accepted evidence.
        foreign_support = max(struct_b.blocks, key=lambda b: len(b.text)).block_id
        assert foreign_support not in {b.block_id for b in blocks}
        ctx2 = _grounded_context(_widest_source_fragment(target2))
        srv_ref = server(
            _completed_scenario([_message_item("m_ref", _annotation_json(ctx2, [foreign_support]))])
        )
        generator_ref, _ = make_generator(srv_ref.url)
        built2, plan2 = _plan_for(builder, rev_a, extraction_id, blocks, target2)
        journal_ref = _journal_root(tmp_path, "journal-foreign")
        store_ref = derived_store.Store(_store_root(tmp_path, "store-foreign"))
        try:
            with _dispatch(
                journal_ref,
                plan2.plan_bytes,
                builder,
                generator_ref,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target2,
            ) as out:
                assert out.status == "REJECTED"
                assert out.accepted is None
                event = out.journal.read()[0]["events"][-1]
                assert event["attempt"]["diagnostic_code"] == "CONTEXT_REJECT_VIEW"
                assert event["state"]["output"] is None
                assert out.journal.read()[0]["outputs"] == []
            with pytest.raises(cw.ContextWorkerError) as refused:
                with _reuse(
                    journal_ref,
                    plan2.plan_bytes,
                    builder,
                    store_ref,
                    rev_a=rev_a,
                    registry=registry,
                    blocks=blocks,
                    target=target2,
                ):
                    pass
            assert refused.value.code == "retry"
        finally:
            store_ref.close()
        assert srv_ref.count("/v1/responses") == 1
        _assert_raw_available(store, rev_a, blocks)

        # Review-required: held out, fixed distinct diagnostic, raw
        # availability, no reusable accepted evidence.
        support = _widest_source_fragment(target1)
        ctx1 = _grounded_context(support)
        srv_review = server(
            _completed_scenario(
                [
                    _message_item(
                        "m_review", _annotation_json(ctx1, [support.block_id], needs_review=True)
                    )
                ]
            )
        )
        generator_review, _ = make_generator(srv_review.url)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_review = _journal_root(tmp_path, "journal-review")
        store_review = derived_store.Store(_store_root(tmp_path, "store-review"))
        try:
            with _dispatch(
                journal_review,
                plan1.plan_bytes,
                builder,
                generator_review,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target1,
            ) as out:
                assert out.status == "REJECTED"
                assert out.accepted is None
                event = out.journal.read()[0]["events"][-1]
                assert event["attempt"]["diagnostic_code"] == "CONTEXT_NEEDS_REVIEW"
                assert event["state"]["output"] is None
            with pytest.raises(cw.ContextWorkerError) as refused:
                with _reuse(
                    journal_review,
                    plan1.plan_bytes,
                    builder,
                    store_review,
                    rev_a=rev_a,
                    registry=registry,
                    blocks=blocks,
                    target=target1,
                ):
                    pass
            assert refused.value.code == "retry"
        finally:
            store_review.close()
        assert srv_review.count("/v1/responses") == 1
        _assert_raw_available(store, rev_a, blocks)
    finally:
        store.close()


def test_owned_reuse_uncertain_result_durable_identity(tmp_path, server):
    (
        store,
        rev_a,
        rev_b,
        struct_a,
        struct_b,
        registry,
        blocks,
        extraction_id,
        target1,
        target2,
        result_a,
        result_b,
    ) = _journey(tmp_path)
    try:

        def scenario(h, r) -> None:
            # Accept the POST, then close before any headers: completion
            # is unknown after dispatch.
            h._accept_then_close()

        srv = server(scenario)
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = _journal_root(tmp_path, "journal-unknown")
        store_root = _store_root(tmp_path, "store-unknown")
        art_store = derived_store.Store(store_root)
        try:
            with _dispatch(
                journal_root,
                plan1.plan_bytes,
                builder,
                generator,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target1,
            ) as outcome:
                assert srv.count("/v1/responses") == 1
                assert outcome.status == "UNKNOWN_COMPLETION"
                assert outcome.accepted is None
                assert outcome.usage is None
                # Durable attempt identity with the genuinely unavailable
                # counters.
                envelope, _ = outcome.journal.read()
                event = envelope["events"][-1]
                assert event["state"]["status"] == "UNKNOWN_COMPLETION"
                assert event["state"]["attempt_id"] == outcome.attempt_id
                assert event["attempt"]["attempt_id"] == outcome.attempt_id
                assert event["attempt"]["request_id"] == built1.request.request_id
                assert event["attempt"]["diagnostic_code"] == "CONTEXT_UNKNOWN_COMPLETION"
                assert event["attempt"]["input_tokens"] is None
                assert event["attempt"]["output_tokens"] is None
                assert event["state"]["output"] is None
                assert envelope["outputs"] == []
            # No reusable accepted evidence; the original material is
            # unchanged.
            with pytest.raises(cw.ContextWorkerError) as refused:
                with _reuse(
                    journal_root,
                    plan1.plan_bytes,
                    builder,
                    art_store,
                    rev_a=rev_a,
                    registry=registry,
                    blocks=blocks,
                    target=target1,
                ):
                    pass
            assert refused.value.code == "retry"
        finally:
            art_store.close()

        _assert_raw_available(store, rev_a, blocks)
        # No re-dispatch on the ineligible existing attempt: no new call.
        with pytest.raises(cw.ContextWorkerError) as refused:
            with _dispatch(
                journal_root,
                plan1.plan_bytes,
                builder,
                generator,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target1,
            ):
                pass
        assert refused.value.code == "journal"
        assert srv.count("/v1/responses") == 1
    finally:
        store.close()


def test_owned_reuse_generation_and_job_identity_recompute(tmp_path, server):
    (
        store,
        rev_a,
        rev_b,
        struct_a,
        struct_b,
        registry,
        blocks,
        extraction_id,
        target1,
        target2,
        result_a,
        result_b,
    ) = _journey(tmp_path)
    try:
        support = _widest_source_fragment(target1)
        ctx1 = _grounded_context(support)
        srv = server(
            _completed_scenario(
                [_message_item("m_acc", _annotation_json(ctx1, [support.block_id]))]
            )
        )
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = _journal_root(tmp_path, "journal-recompute")
        store_root = _store_root(tmp_path, "store-recompute")
        store_pub = derived_store.Store(store_root)
        try:
            # A prior accepted artifact under the baseline identity.
            with _dispatch(
                journal_root,
                plan1.plan_bytes,
                builder,
                generator,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target1,
            ) as outcome:
                with outcome.publish(store_pub):
                    pass
        finally:
            store_pub.close()
        assert srv.count("/v1/responses") == 1

        # Prompt revision: a changed sampling recomputes the generation
        # and the job identity.
        builder_prompt = make_builder(
            registry, model=MODEL_ROUTE, sampling=Sampling(temperature=0.5, top_p=0.9)
        )
        built_p, plan_p = _plan_for(builder_prompt, rev_a, extraction_id, blocks, target1)
        assert built_p.parent.fingerprint == built1.parent.fingerprint
        assert plan_p.generation_fingerprint != plan1.generation_fingerprint
        assert plan_p.job_id != plan1.job_id

        # Parent revision: a changed parent recomputes the generation
        # and the job identity.
        built_b, plan_b = _plan_for(
            builder, rev_b, struct_b.dependency.extraction_id, struct_b.blocks, result_b.chunks[0]
        )
        assert built_b.parent.fingerprint != built1.parent.fingerprint
        assert plan_b.generation_fingerprint != plan1.generation_fingerprint
        assert plan_b.job_id != plan1.job_id

        # Without reusing the prior artifact: the new job identity holds
        # a fresh PENDING ledger at the same journal root, with no
        # visible artifact and no reusable accepted evidence.
        store_reuse = derived_store.Store(store_root)
        try:
            with pytest.raises(cw.ContextWorkerError) as refused:
                with _reuse(
                    journal_root,
                    plan_p.plan_bytes,
                    builder_prompt,
                    store_reuse,
                    rev_a=rev_a,
                    registry=registry,
                    blocks=blocks,
                    target=target1,
                ):
                    pass
            assert refused.value.code == "retry"
            envelope = _read_journal(journal_root, plan_p.plan_bytes)
            assert [event["state"]["status"] for event in envelope["events"]] == ["PENDING"]
            assert envelope["outputs"] == []
        finally:
            store_reuse.close()
        assert srv.count("/v1/responses") == 1
    finally:
        store.close()


def test_owned_reuse_altered_original_view_retains_running(tmp_path, server):
    (
        store,
        rev_a,
        rev_b,
        struct_a,
        struct_b,
        registry,
        blocks,
        extraction_id,
        target1,
        target2,
        result_a,
        result_b,
    ) = _journey(tmp_path)
    try:
        support = _widest_source_fragment(target1)
        ctx1 = _grounded_context(support)
        srv = server(
            _completed_scenario(
                [_message_item("m_acc", _annotation_json(ctx1, [support.block_id]))]
            )
        )
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = _journal_root(tmp_path, "journal-other-view")
        store_root = _store_root(tmp_path, "store-other-view")
        store_pub = derived_store.Store(store_root)
        try:
            with _dispatch(
                journal_root,
                plan1.plan_bytes,
                builder,
                generator,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target1,
            ) as outcome:
                assert outcome.status == "RUNNING"
                # A decodable member whose original-view identity
                # differs: published and attached directly on the
                # retained RUNNING (the outer job binding can read it).
                other_view = "sha256:" + hashlib.sha256(b"other-view").hexdigest()
                assert other_view != outcome.accepted.original_view_fingerprint
                variant = replace(outcome.accepted, original_view_fingerprint=other_view)
                member = ca.encode_accepted(variant)
                metadata = _wire(
                    {
                        "format": jobs.OUTPUT_FORMAT,
                        "job_id": plan1.job_id,
                        "results": [
                            {
                                "chunk_id": target1.chunk_id,
                                "generation_fingerprint": plan1.generation_fingerprint,
                                "accepted": True,
                                "payload_sha256": "sha256:" + hashlib.sha256(member).hexdigest(),
                            }
                        ],
                    }
                )
                container = store_pub.publish(metadata, (derived_store.Member("t0", member),))
                envelope, rev = outcome.journal.read()
                current = envelope["events"][-1]["state"]
                outcome.journal.attach_running_locator(
                    rev,
                    records.serialize(records.admit(records.JobState, current)),
                    store=store_pub,
                    metadata_bytes=metadata,
                    container_id=container,
                )
                assert envelope["events"][-1]["state"]["status"] == "RUNNING"
        finally:
            store_pub.close()

        # The retained RUNNING stays uncompleted: the typed member
        # review refuses before the repair epoch, even though the
        # derived store and the outer job binding can read the member.
        store_reuse = derived_store.Store(store_root)
        try:
            with pytest.raises(cw.ContextWorkerError) as refused:
                with _reuse(
                    journal_root,
                    plan1.plan_bytes,
                    builder,
                    store_reuse,
                    rev_a=rev_a,
                    registry=registry,
                    blocks=blocks,
                    target=target1,
                ):
                    pass
            assert refused.value.code == "artifact"
            envelope = _read_journal(journal_root, plan1.plan_bytes)
            assert [event["state"]["status"] for event in envelope["events"]] == [
                "PENDING",
                "CLAIMED",
                "RUNNING",
            ]
            assert envelope["outputs"][0]["output"]["ref"] == "sha256:" + container
            assert store_reuse.load(container).members[0].data == member
        finally:
            store_reuse.close()
        assert srv.count("/v1/responses") == 1
        _assert_raw_available(store, rev_a, blocks)
    finally:
        store.close()


def test_owned_reuse_running_without_locator_no_retry(tmp_path, server):
    (
        store,
        rev_a,
        rev_b,
        struct_a,
        struct_b,
        registry,
        blocks,
        extraction_id,
        target1,
        target2,
        result_a,
        result_b,
    ) = _journey(tmp_path)
    try:
        srv = server(_completed_scenario([_message_item("m_unused", "never sent")]))
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        generator = _InterruptingGenerator(built1.request.model)
        journal_root = _journal_root(tmp_path, "journal-nolocator")
        store_root = _store_root(tmp_path, "store-nolocator")
        art_store = derived_store.Store(store_root)
        try:
            with pytest.raises(ConnectionError):
                with _dispatch(
                    journal_root,
                    plan1.plan_bytes,
                    builder,
                    generator,
                    rev_a=rev_a,
                    registry=registry,
                    blocks=blocks,
                    target=target1,
                ):
                    pass
            assert generator.calls == 1
            assert srv.paths == []
            # The retained RUNNING carries no verified locator: no
            # automatic retry under this order, state unchanged.
            with pytest.raises(cw.ContextWorkerError) as refused:
                with _reuse(
                    journal_root,
                    plan1.plan_bytes,
                    builder,
                    art_store,
                    rev_a=rev_a,
                    registry=registry,
                    blocks=blocks,
                    target=target1,
                ):
                    pass
            assert refused.value.code == "retry"
            envelope = _read_journal(journal_root, plan1.plan_bytes)
            assert [event["state"]["status"] for event in envelope["events"]] == [
                "PENDING",
                "CLAIMED",
                "RUNNING",
            ]
            assert envelope["outputs"] == []
        finally:
            art_store.close()
    finally:
        store.close()


def _interrupted_running(tmp_path, server, builder, rev_a, registry, blocks, target, plan, name):
    """One dispatch with an accepted result, interrupted inside the
    publish context after the durable attach; returns the journal root,
    store root and the loopback call counter."""
    journal_root = _journal_root(tmp_path, "journal-" + name)
    store_root = _store_root(tmp_path, "store-" + name)
    store_pub = derived_store.Store(store_root)
    srv = server(
        _completed_scenario(
            [
                _message_item(
                    "m_acc",
                    _annotation_json(
                        _grounded_context(_widest_source_fragment(target)),
                        [_widest_source_fragment(target).block_id],
                    ),
                )
            ]
        )
    )
    generator, _ = make_generator(srv.url)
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
            with pytest.raises(ConnectionError):
                with outcome.publish(store_pub):
                    raise ConnectionError("synthetic interruption before the terminal commit")
    finally:
        store_pub.close()
    return journal_root, store_root, srv


def test_owned_reuse_changed_current_policy_no_retry(tmp_path, server):
    (
        store,
        rev_a,
        rev_b,
        struct_a,
        struct_b,
        registry,
        blocks,
        extraction_id,
        target1,
        target2,
        result_a,
        result_b,
    ) = _journey(tmp_path)
    try:
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root, store_root, srv = _interrupted_running(
            tmp_path, server, builder, rev_a, registry, blocks, target1, plan1, "policy"
        )
        store_reuse = derived_store.Store(store_root)
        try:
            # A changed current policy validates against the bound plan
            # and approves no repair epoch: no automatic retry.
            with pytest.raises(cw.ContextWorkerError) as refused:
                with _reuse(
                    journal_root,
                    plan1.plan_bytes,
                    builder,
                    store_reuse,
                    rev_a=rev_a,
                    registry=registry,
                    blocks=blocks,
                    target=target1,
                    policy=POLICY_OTHER,
                ):
                    pass
            assert refused.value.code == "retry"
            envelope = _read_journal(journal_root, plan1.plan_bytes)
            assert [event["state"]["status"] for event in envelope["events"]] == [
                "PENDING",
                "CLAIMED",
                "RUNNING",
            ]
            assert envelope["outputs"][0]["attempt_id"] is not None
        finally:
            store_reuse.close()
        assert srv.count("/v1/responses") == 1
    finally:
        store.close()


def test_owned_reuse_changed_runtime_declaration_no_retry(tmp_path, server):
    (
        store,
        rev_a,
        rev_b,
        struct_a,
        struct_b,
        registry,
        blocks,
        extraction_id,
        target1,
        target2,
        result_a,
        result_b,
    ) = _journey(tmp_path)
    try:
        support = _widest_source_fragment(target1)
        ctx1 = _grounded_context(support)
        srv = server(
            _completed_scenario(
                [_message_item("m_acc", _annotation_json(ctx1, [support.block_id]))]
            )
        )
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = _journal_root(tmp_path, "journal-runtime")
        store_root = _store_root(tmp_path, "store-runtime")
        store_pub = derived_store.Store(store_root)
        try:
            with _dispatch(
                journal_root,
                plan1.plan_bytes,
                builder,
                generator,
                rev_a=rev_a,
                registry=registry,
                blocks=blocks,
                target=target1,
            ) as outcome:
                with outcome.publish(store_pub):
                    pass
        finally:
            store_pub.close()
        store_reuse = derived_store.Store(store_root)
        try:
            # The plan's absent runtime normalizes to None; a different
            # supplied current runtime declaration has no reuse and no
            # automatic retry, with no new transport invocation.
            with pytest.raises(cw.ContextWorkerError) as refused:
                with _reuse(
                    journal_root,
                    plan1.plan_bytes,
                    builder,
                    store_reuse,
                    rev_a=rev_a,
                    registry=registry,
                    blocks=blocks,
                    target=target1,
                    runtime="sha256:" + "ab" * 32,
                ):
                    pass
            assert refused.value.code == "retry"
        finally:
            store_reuse.close()
        assert srv.count("/v1/responses") == 1
    finally:
        store.close()


def test_owned_reuse_changed_policy_observation_between_repair_checks(tmp_path, server):
    (
        store,
        rev_a,
        rev_b,
        struct_a,
        struct_b,
        registry,
        blocks,
        extraction_id,
        target1,
        target2,
        result_a,
        result_b,
    ) = _journey(tmp_path)
    try:
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root, store_root, srv = _interrupted_running(
            tmp_path, server, builder, rev_a, registry, blocks, target1, plan1, "flaky"
        )
        # The bounded public current-policy observation changes between
        # the two repair epochs while the source and the durable member
        # stay fixed: the repair is refused with no COMPLETE commit and
        # the retained RUNNING stays.
        observations = iter([POLICY, POLICY_OTHER])
        seen = {"n": 0}

        def observe():
            seen["n"] += 1
            return next(observations)

        store_reuse = derived_store.Store(store_root)
        try:
            with pytest.raises(cw.ContextWorkerError) as refused:
                with _reuse(
                    journal_root,
                    plan1.plan_bytes,
                    builder,
                    store_reuse,
                    rev_a=rev_a,
                    registry=registry,
                    blocks=blocks,
                    target=target1,
                    policy_observation=observe,
                ):
                    pass
            assert refused.value.code == "retry"
            assert seen["n"] == 2
            envelope = _read_journal(journal_root, plan1.plan_bytes)
            assert [event["state"]["status"] for event in envelope["events"]] == [
                "PENDING",
                "CLAIMED",
                "RUNNING",
            ]
            assert all(event["state"]["status"] != "COMPLETE" for event in envelope["events"])
            assert envelope["outputs"][0]["attempt_id"] is not None
        finally:
            store_reuse.close()
        assert srv.count("/v1/responses") == 1
    finally:
        store.close()
