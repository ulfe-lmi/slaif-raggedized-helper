"""Owned loopback witness for one fresh owned annotation attempt (010).

ONE actual combined seam: owned manifest -> OriginalStore -> real
structured text extraction -> provenance.Registry -> deterministic
chunk-counter fixture chunks -> ParentRequestBuilder -> the
parity-gated annotation job plan -> the real AnnotationJournal (the
caller's owned context) -> the pinned gateway envelope on owned
127.0.0.1 loopback HTTP -> the exact context result validator.

Acceptance coverage (order PAR-010-OWNED-DISPATCH-A criteria 1-4,
including the reviewed pre-dispatch correlations):

- the accepted attempt uses the actual configured builder, the exact
  parity-gated planned request (re-derived through the single gated
  builder-to-job translation) and the normal generator adapter; the
  journal persists CLAIMED, then RUNNING with the exact owned attempt
  identity, before the one actual owned loopback invocation; a real
  observation records the durable journal state already RUNNING when
  generate begins; the accepted result returns the exact typed
  accepted context with the journal retained RUNNING (no artifact, no
  COMPLETE, original intact) and the caller's exact owned handle
  alive inside the caller's context for the ordered publish;
- the original-support refusal persists the terminal raw-only state
  REJECTED with the fixed distinct diagnostic, no accepted output,
  raw provenance preserved, exactly one owned loopback call, and no
  new call on the ineligible existing attempt;
- the review-required diagnostic (CONTEXT_NEEDS_REVIEW) and the model
  refusal diagnostic (CONTEXT_REFUSAL) are fixed and distinct, with no
  accepted record in either case;
- the returned uncertain completion persists
  UNKNOWN_COMPLETION with the exact safe request/attempt identity and
  the genuinely unavailable usage counters, exactly one owned loopback
  call and no retry;
- a post-submission interruption with no verified result records the
  last verified state (RUNNING), propagates the first interruption
  with the retained outcome, and never silently re-dispatches; a read
  interruption after the journal is opened propagates the exact
  BaseException sentinel through the owner context unchanged, with
  release and zero calls;
- a wrong nominal generator identity, a supplied grants/registry
  configuration that is not the configured builder's, a required
  model revision the adapter identity cannot attest, an unrelated
  genuine owned original, a changed original-fragment digest in
  nominally admitted plan bytes, and an existing active/terminal
  attempt all have no dispatch: fixed refusal, zero calls, no attempt
  written (the plan-byte, configuration, and original refusals open no
  journal at all).

All synthetic and offline: owned 127.0.0.1 loopback, unique synthetic
canary key, no external network, product services, real keys, GPU or
model downloads. Durable artifact/restart proof stays for the join.
"""

from __future__ import annotations

import hashlib
import json

import pytest

from slaif_raggedized_helper import context_worker as cw
from slaif_raggedized_helper import jobs, provenance_records as p, structured_text as st
from slaif_raggedized_helper.context_job_plan import build_job_plan
from slaif_raggedized_helper.schema import Capability, ModelIdentity, fingerprint

from test_parent_request_seam_composition import (
    GRANTS_NARROW,
    GRANTS_OK,
    MODEL,
    MODEL_NAME,
    TEMPLATE_ID,
    build_journey,
    make_builder,
    make_generator,
)

POLICY = fingerprint(
    {"kind": "context-annotation-policy-v1", "definition": "owned-annotation-policy"}
)

# The route-attested model identity: the loopback route attests name and
# adapter, so the dispatched request model must not require a revision
# the adapter identity cannot attest.
MODEL_ROUTE = ModelIdentity(
    name=MODEL_NAME,
    adapter="gateway-responses",
    declared_capabilities=frozenset({Capability.TEXT, Capability.JSON_MODE}),
)

# A nominal generator identity for a different model: no dispatch.
WRONG_IDENTITY = ModelIdentity(name="synthetic-qwen-wrong", adapter="gateway-responses")


def _journal_root(tmp_path, name):
    root = tmp_path / name
    root.mkdir()
    root.chmod(0o700)
    return root


def _canonical(value) -> bytes:
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).encode("utf-8")


def _altered_fragment_plan(plan_bytes: bytes) -> bytes:
    """Nominally admitted plan bytes with one original-fragment digest
    changed: a different JobSpec but the equal generation."""
    plan = json.loads(plan_bytes.decode("utf-8"))
    plan["targets"][0]["fragments"][0]["text_sha256"] = "0" * 64
    return _canonical(plan)


def _widest_source_fragment(target):
    """The target's substantive original fragment: the widest source fragment."""
    source = [f for f in target.fragments if f.kind == "source"]
    return max(source, key=lambda fragment: fragment.end - fragment.start)


def _grounded_context(fragment) -> str:
    """Controlled context taken directly from the fragment's own text."""
    return " ".join(fragment.copied_text.split()[:12])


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


def _refusal_item(item_id):
    return {
        "id": item_id,
        "type": "message",
        "status": "refusal",
        "role": "assistant",
        "content": [
            {"type": "refusal", "refusal": "content_filter", "annotations": [], "logprobs": None}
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


def _journey(tmp_path):
    store, rev_a, rev_b, struct_a, struct_b, registry, result_a, result_b = (
        build_journey(tmp_path)
    )
    target1, target2 = result_a.chunks
    blocks = struct_a.blocks
    extraction_id = struct_a.dependency.extraction_id
    return (
        store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
        extraction_id, target1, target2, result_a, result_b,
    )


def _plan_for(builder, rev_a, extraction_id, blocks, target):
    built = builder.build_request(rev_a.revision_id, extraction_id, blocks, target)
    plan = build_job_plan(built, target, template_id=TEMPLATE_ID, policy=POLICY)
    return built, plan


def _dispatch(root, plan_bytes, builder, generator, *, rev_a, registry, blocks, target,
              grants=GRANTS_OK, restrictions=None):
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


class _WitnessGenerator:
    """Test-owned protocol adapter wrapping the actual adapter.

    Records the exact durable journal state at the moment generate
    begins (a real observation, from the journal's own file), then
    delegates to the actual adapter unchanged.
    """

    def __init__(self, inner, journal_root, job_id) -> None:
        self.identity = inner.identity
        self._inner = inner
        self._path = journal_root / jobs.JOURNAL_DIR / job_id.removeprefix("sha256:")
        self.observed_status = None
        self.calls = 0

    def generate(self, request):
        self.calls += 1
        raw = json.loads(self._path.read_bytes())
        self.observed_status = raw["events"][-1]["state"]["status"]
        return self._inner.generate(request)


class _InterruptingGenerator:
    """Test-owned protocol adapter: fails once the call is in flight."""

    def __init__(self, identity: ModelIdentity) -> None:
        self.identity = identity
        self.calls = 0

    def generate(self, request):
        self.calls += 1
        raise ConnectionError("synthetic post-submission interruption")


def _read_journal(root, plan_bytes):
    """Reopen the durable journal as a fresh owner and return its envelope."""
    handle = jobs.AnnotationJournal(root).own(plan_bytes)
    with handle:
        envelope, _ = handle.read()
    return envelope


def test_owned_dispatch_accepted_retains_running(tmp_path, server):
    (
        store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
        extraction_id, target1, target2, result_a, result_b,
    ) = _journey(tmp_path)
    try:
        # Real fixture grounding: the whole parent owns exactly two chunks.
        assert len(result_a.chunks) == 2 and len(result_b.chunks) == 1
        support_fragment = _widest_source_fragment(target1)
        support_in_view = support_fragment.block_id
        ctx1 = _grounded_context(support_fragment)
        srv = server(_completed_scenario([_message_item(
            "m_acc", _annotation_json(ctx1, [support_in_view]))]))
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = _journal_root(tmp_path, "journal-accepted")
        witness = _WitnessGenerator(generator, journal_root, plan1.job_id)

        with _dispatch(journal_root, plan1.plan_bytes, builder, witness,
                       rev_a=rev_a, registry=registry, blocks=blocks, target=target1) as outcome:
            # Exactly one actual owned loopback invocation.
            assert srv.paths == ["/v1/responses"]
            assert srv.count("/v1/responses") == 1
            # Real observation: the durable journal was already RUNNING
            # when generate began.
            assert witness.calls == 1
            assert witness.observed_status == "RUNNING"

            # Accepted result: exact typed accepted context, retained RUNNING.
            assert outcome.status == "RUNNING"
            assert outcome.interrupted is False
            assert outcome.job_id == plan1.job_id
            assert outcome.accepted is not None
            accepted = outcome.accepted
            assert accepted.context == ctx1
            assert accepted.support_block_ids == (support_in_view,)
            assert accepted.request_id == built1.request.request_id
            assert accepted.target_chunk_id == target1.chunk_id
            assert accepted.model == built1.request.model
            assert accepted.generation_fingerprint == built1.generation_fingerprint
            assert accepted.generation_fingerprint == plan1.generation_fingerprint
            assert accepted.original_view_fingerprint == built1.parent.fingerprint
            assert outcome.usage.input_tokens == 111
            assert outcome.usage.output_tokens == 6
            assert outcome.validation.status == "accepted"

            # The journal was RUNNING at dispatch and retains the exact
            # owned attempt identity: PENDING -> CLAIMED -> RUNNING, no
            # COMPLETE, no stored output; the caller's exact owned
            # handle stays alive inside the caller's context for the
            # separately ordered publish operation.
            envelope, _ = outcome.journal.read()
            events = envelope["events"]
            assert [event["state"]["status"] for event in events] == [
                "PENDING", "CLAIMED", "RUNNING",
            ]
            current = events[-1]["state"]
            assert current["status"] == "RUNNING"
            assert current["attempt_id"] == outcome.attempt_id
            assert current["owner_id"] == outcome.owner_id == outcome.journal.owner_id
            assert events[-1]["attempt"] is None
            assert envelope["outputs"] == []
            assert outcome.journal.read()[1] is not None

            # The slice claims no durable accepted annotation: the
            # original target remains unchanged and eligible on its raw
            # path.
            assert st.extract(store, rev_a.revision_id).blocks == blocks
            _, raw = store.read_verified(rev_a.revision_id, max_bytes=2**20)
            assert hashlib.sha256(raw).hexdigest() == rev_a.source.sha256
            scope = registry.bind_chunk(target1)
            assert scope.revision_id == rev_a.revision_id
            assert scope.labels == ("internal",)
    finally:
        store.close()


def test_owned_dispatch_original_support_refusal(tmp_path, server):
    (
        store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
        extraction_id, target1, target2, result_a, result_b,
    ) = _journey(tmp_path)
    try:
        # A known synthetic original outside the approved parent view.
        foreign_support = max(struct_b.blocks, key=lambda b: len(b.text)).block_id
        assert foreign_support not in {b.block_id for b in blocks}
        ctx2 = _grounded_context(_widest_source_fragment(target2))
        srv = server(_completed_scenario([_message_item(
            "m_ref", _annotation_json(ctx2, [foreign_support]))]))
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built2, plan2 = _plan_for(builder, rev_a, extraction_id, blocks, target2)
        journal_root = _journal_root(tmp_path, "journal-refused")

        with _dispatch(journal_root, plan2.plan_bytes, builder, generator,
                       rev_a=rev_a, registry=registry, blocks=blocks, target=target2) as outcome:
            # Exactly one owned loopback call; terminal raw-only state.
            assert srv.paths == ["/v1/responses"]
            assert outcome.status == "REJECTED"
            assert outcome.accepted is None
            assert outcome.validation.status == "rejected"
            assert outcome.validation.reason == "view"
            envelope, _ = outcome.journal.read()
            events = envelope["events"]
            assert [event["state"]["status"] for event in events] == [
                "PENDING", "CLAIMED", "RUNNING", "REJECTED",
            ]
            attempt = events[-1]["attempt"]
            assert attempt is not None
            assert attempt["diagnostic_code"] == "CONTEXT_REJECT_VIEW"
            assert attempt["request_id"] == built2.request.request_id
            assert attempt["attempt_id"] == outcome.attempt_id
            assert attempt["outcome"] == "REJECTED"
            assert attempt["output"] is None
            assert envelope["outputs"] == []
            assert events[-1]["state"]["owner_id"] is None

            # No accepted output on refusal; the original target remains
            # unchanged and eligible on its existing raw path.
            _, raw = store.read_verified(rev_a.revision_id, max_bytes=2**20)
            assert hashlib.sha256(raw).hexdigest() == rev_a.source.sha256
            scope = registry.bind_chunk(target2)
            assert scope.revision_id == rev_a.revision_id
            assert st.extract(store, rev_a.revision_id).blocks == blocks

        # No new call on the ineligible existing terminal attempt.
        with pytest.raises(cw.ContextWorkerError) as refused:
            with _dispatch(journal_root, plan2.plan_bytes, builder, generator,
                           rev_a=rev_a, registry=registry, blocks=blocks, target=target2):
                pass
        assert refused.value.code == "journal"
        assert srv.count("/v1/responses") == 1
    finally:
        store.close()


def test_owned_dispatch_review_and_refusal_diagnostics_distinct(tmp_path, server):
    (
        store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
        extraction_id, target1, target2, result_a, result_b,
    ) = _journey(tmp_path)
    try:
        support_fragment = _widest_source_fragment(target1)
        support_in_view = support_fragment.block_id
        ctx1 = _grounded_context(support_fragment)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)

        # Model-declared review: held out, fixed distinct diagnostic.
        srv_review = server(_completed_scenario([_message_item(
            "m_review", _annotation_json(ctx1, [support_in_view], needs_review=True))]))
        generator_review, _ = make_generator(srv_review.url)
        journal_review = _journal_root(tmp_path, "journal-review")
        dispatch_review = _dispatch(
            journal_review, plan1.plan_bytes, builder, generator_review,
            rev_a=rev_a, registry=registry, blocks=blocks, target=target1,
        )
        with dispatch_review as outcome_review:
            assert srv_review.paths == ["/v1/responses"]
            assert outcome_review.status == "REJECTED"
            assert outcome_review.accepted is None
            assert outcome_review.validation.status == "needs_review"
            review_code = (
                outcome_review.journal.read()[0]["events"][-1]["attempt"]["diagnostic_code"]
            )
        assert review_code == "CONTEXT_NEEDS_REVIEW"

        # Guarded model refusal: no accepted record, fixed distinct diagnostic.
        srv_refusal = server(_completed_scenario([_refusal_item("m_refusal")], usage=(100, 2)))
        generator_refusal, _ = make_generator(srv_refusal.url)
        journal_refusal = _journal_root(tmp_path, "journal-model-refusal")
        dispatch_refusal = _dispatch(
            journal_refusal, plan1.plan_bytes, builder, generator_refusal,
            rev_a=rev_a, registry=registry, blocks=blocks, target=target1,
        )
        with dispatch_refusal as outcome_refusal:
            assert srv_refusal.paths == ["/v1/responses"]
            assert outcome_refusal.status == "REJECTED"
            assert outcome_refusal.accepted is None
            assert outcome_refusal.validation.status == "refused"
            refusal_event = outcome_refusal.journal.read()[0]["events"][-1]
            assert refusal_event["attempt"]["diagnostic_code"] == "CONTEXT_REFUSAL"
            assert refusal_event["attempt"]["input_tokens"] == 100
            assert refusal_event["attempt"]["output_tokens"] == 2
            assert refusal_event["state"]["status"] == "REJECTED"
        assert outcome_review.validation.status != outcome_refusal.validation.status
        # The two diagnostics are fixed and distinct.
        assert review_code != refusal_event["attempt"]["diagnostic_code"]
    finally:
        store.close()


def test_owned_dispatch_uncertain_result_no_retry(tmp_path, server):
    (
        store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
        extraction_id, target1, target2, result_a, result_b,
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
        witness = _WitnessGenerator(generator, journal_root, plan1.job_id)

        with _dispatch(journal_root, plan1.plan_bytes, builder, witness,
                       rev_a=rev_a, registry=registry, blocks=blocks, target=target1) as outcome:
            # Exactly one owned loopback call: no retry on uncertain
            # completion; the durable journal was already RUNNING when
            # generate began.
            assert srv.paths == ["/v1/responses"]
            assert srv.count("/v1/responses") == 1
            assert witness.calls == 1
            assert witness.observed_status == "RUNNING"
            assert outcome.status == "UNKNOWN_COMPLETION"
            assert outcome.interrupted is False
            assert outcome.accepted is None
            assert outcome.usage is None
            envelope, _ = outcome.journal.read()
            event = envelope["events"][-1]
            state, attempt = event["state"], event["attempt"]
            assert state["status"] == "UNKNOWN_COMPLETION"
            assert attempt["request_id"] == built1.request.request_id
            assert attempt["attempt_id"] == outcome.attempt_id
            assert attempt["outcome"] == "UNKNOWN_COMPLETION"
            assert attempt["diagnostic_code"] == "CONTEXT_UNKNOWN_COMPLETION"
            # Genuinely unavailable counters stay null, never invented
            # as zero.
            assert attempt["input_tokens"] is None
            assert attempt["output_tokens"] is None
            assert attempt["output"] is None
            assert envelope["outputs"] == []
    finally:
        store.close()


def test_owned_dispatch_interrupt_preserves_state_no_redispatch(tmp_path, server):
    (
        store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
        extraction_id, target1, target2, result_a, result_b,
    ) = _journey(tmp_path)
    try:
        srv = server(_completed_scenario([_message_item("m_unused", "never sent")]))
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        generator = _InterruptingGenerator(built1.request.model)
        journal_root = _journal_root(tmp_path, "journal-interrupted")

        with pytest.raises(ConnectionError) as excinfo:
            with _dispatch(journal_root, plan1.plan_bytes, builder, generator,
                           rev_a=rev_a, registry=registry, blocks=blocks, target=target1):
                pass

        # The first interruption propagates with the retained outcome;
        # the last verified state is RUNNING, and the durable journal
        # (reopened below) confirms it.
        outcome = excinfo.value.context_worker_outcome
        assert outcome.status == "RUNNING"
        assert outcome.interrupted is True
        assert outcome.accepted is None
        assert outcome.usage is None
        assert generator.calls == 1
        assert srv.paths == []  # the real adapter was never reached
        envelope = _read_journal(journal_root, plan1.plan_bytes)
        events = envelope["events"]
        assert [event["state"]["status"] for event in events] == [
            "PENDING", "CLAIMED", "RUNNING",
        ]
        assert events[-1]["state"]["attempt_id"] == outcome.attempt_id
        assert events[-1]["state"]["owner_id"] == outcome.owner_id
        assert envelope["outputs"] == []

        # Never silently re-dispatches: the retained RUNNING state
        # refuses a second attempt without any new call.
        with pytest.raises(cw.ContextWorkerError) as refused:
            with _dispatch(journal_root, plan1.plan_bytes, builder, generator,
                           rev_a=rev_a, registry=registry, blocks=blocks, target=target1):
                pass
        assert refused.value.code == "journal"
        assert generator.calls == 1
        assert srv.paths == []
    finally:
        store.close()


class _ReadInterrupt(BaseException):
    """Fault-injection sentinel: an interruption of the journal read."""


def test_owned_dispatch_read_interrupt_preserves_sentinel(tmp_path, server, monkeypatch):
    (
        store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
        extraction_id, target1, target2, result_a, result_b,
    ) = _journey(tmp_path)
    try:
        srv = server(_completed_scenario([_message_item("m_unused", "never sent")]))
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        generator, _ = make_generator(srv.url)
        journal_root = _journal_root(tmp_path, "journal-read-interrupt")

        # Reopen a fresh PENDING ledger: seed it once, then release.
        seed = jobs.AnnotationJournal(journal_root).own(plan1.plan_bytes)
        with seed:
            pass
        envelope = _read_journal(journal_root, plan1.plan_bytes)
        assert [event["state"]["status"] for event in envelope["events"]] == ["PENDING"]

        # Fault injection: the read of the reopened owner raises the
        # exact sentinel (a BaseException, not the safe journal error).
        sentinel = _ReadInterrupt()
        real_read = jobs._AnnotationOwned.read
        calls = {"n": 0}

        def interrupted_read(self):
            calls["n"] += 1
            if calls["n"] == 1:
                raise sentinel
            return real_read(self)

        monkeypatch.setattr(jobs._AnnotationOwned, "read", interrupted_read)
        with pytest.raises(_ReadInterrupt) as excinfo:
            with _dispatch(journal_root, plan1.plan_bytes, builder, generator,
                           rev_a=rev_a, registry=registry, blocks=blocks, target=target1):
                pass

        # The exact sentinel propagates through the owner context
        # unchanged (not wrapped), with release: zero calls and the
        # ledger still exactly fresh PENDING.
        assert excinfo.value is sentinel
        assert type(excinfo.value) is _ReadInterrupt
        assert srv.paths == []
        envelope = _read_journal(journal_root, plan1.plan_bytes)
        events = envelope["events"]
        assert [event["state"]["status"] for event in events] == ["PENDING"]
        assert events[0]["state"]["attempt_id"] is None
        assert envelope["outputs"] == []
    finally:
        store.close()


def test_owned_dispatch_pre_dispatch_refusals_write_no_state(tmp_path, server):
    (
        store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
        extraction_id, target1, target2, result_a, result_b,
    ) = _journey(tmp_path)
    try:
        srv = server(_completed_scenario([_message_item("m_unused", "never sent")]))
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)

        # Wrong nominal generator identity: no dispatch, no journal.
        journal_identity = _journal_root(tmp_path, "journal-identity")
        generator_wrong = _InterruptingGenerator(WRONG_IDENTITY)
        with pytest.raises(cw.ContextWorkerError) as refused:
            with _dispatch(journal_identity, plan1.plan_bytes, builder, generator_wrong,
                           rev_a=rev_a, registry=registry, blocks=blocks, target=target1):
                pass
        assert refused.value.code == "identity"
        assert generator_wrong.calls == 0
        assert not (journal_identity / jobs.JOURNAL_DIR).exists()

        # Supplied grants that are not the configured builder's trusted
        # grants: no dispatch, no journal.
        journal_grants = _journal_root(tmp_path, "journal-grants")
        with pytest.raises(cw.ContextWorkerError) as refused_grants:
            with _dispatch(journal_grants, plan1.plan_bytes, builder, generator,
                           rev_a=rev_a, registry=registry, blocks=blocks, target=target1,
                           grants=GRANTS_NARROW):
                pass
        assert refused_grants.value.code == "identity"
        assert not (journal_grants / jobs.JOURNAL_DIR).exists()

        # A required specific model revision the adapter identity cannot
        # attest: no dispatch, no journal.
        builder_rev = make_builder(registry, model=MODEL)
        built_rev, plan_rev = _plan_for(builder_rev, rev_a, extraction_id, blocks, target1)
        journal_revision = _journal_root(tmp_path, "journal-revision")
        with pytest.raises(cw.ContextWorkerError) as refused_rev:
            with _dispatch(journal_revision, plan_rev.plan_bytes, builder_rev, generator,
                           rev_a=rev_a, registry=registry, blocks=blocks, target=target1):
                pass
        assert refused_rev.value.code == "identity"
        assert not (journal_revision / jobs.JOURNAL_DIR).exists()

        # An unrelated genuine owned original from the same fixture:
        # the exact original is not the built target parent, so no
        # dispatch, no journal, no attempt.
        journal_scope = _journal_root(tmp_path, "journal-scope")
        with pytest.raises(cw.ContextWorkerError) as refused_scope:
            with _dispatch(journal_scope, plan1.plan_bytes, builder, generator,
                           rev_a=rev_b, registry=registry, blocks=blocks, target=target1):
                pass
        assert refused_scope.value.code == "scope"
        assert not (journal_scope / jobs.JOURNAL_DIR).exists()

        # A nominal original: the same revision ID but a disagreeing
        # source catalogue. The existing provenance catalogue refuses
        # it, so no dispatch, no journal, no attempt.
        nominal_source = rev_a.source.model_copy(
            update={"access_labels": ["internal", "restricted"]}
        )
        nominal_original = rev_a.model_copy(update={"source": nominal_source})
        with pytest.raises(p.ProvenanceError):
            p.catalog((nominal_original,))
        journal_catalog = _journal_root(tmp_path, "journal-catalog")
        dispatch_catalog = _dispatch(
            journal_catalog, plan1.plan_bytes, builder, generator,
            rev_a=nominal_original, registry=registry, blocks=blocks, target=target1,
        )
        with pytest.raises(cw.ContextWorkerError) as refused_catalog:
            with dispatch_catalog:
                pass
        assert refused_catalog.value.code == "scope"
        assert not (journal_catalog / jobs.JOURNAL_DIR).exists()

        # A changed original-fragment digest in nominally admitted plan
        # bytes: a different JobSpec with the equal generation; the
        # gated translation's complete admission plan does not match, so
        # no dispatch, no journal.
        altered = _altered_fragment_plan(plan1.plan_bytes)
        assert altered != plan1.plan_bytes
        assert jobs.make_spec(altered).job_id != plan1.job_id
        assert jobs.plan_generation_fingerprints(json.loads(altered.decode("utf-8"))) == (
            plan1.generation_fingerprint,
        )
        journal_fragment = _journal_root(tmp_path, "journal-fragment")
        with pytest.raises(cw.ContextWorkerError) as refused_frag:
            with _dispatch(journal_fragment, altered, builder, generator,
                           rev_a=rev_a, registry=registry, blocks=blocks, target=target1):
                pass
        assert refused_frag.value.code == "plan"
        assert not (journal_fragment / jobs.JOURNAL_DIR).exists()

        # A mismatched admitted plan: the plan binds target2 but the
        # exact target passed is target1. No dispatch, no journal.
        built2, plan2 = _plan_for(builder, rev_a, extraction_id, blocks, target2)
        journal_plan = _journal_root(tmp_path, "journal-plan")
        with pytest.raises(cw.ContextWorkerError) as refused_plan:
            with _dispatch(journal_plan, plan2.plan_bytes, builder, generator,
                           rev_a=rev_a, registry=registry, blocks=blocks, target=target1):
                pass
        assert refused_plan.value.code == "plan"
        assert not (journal_plan / jobs.JOURNAL_DIR).exists()

        assert srv.paths == []
    finally:
        store.close()
