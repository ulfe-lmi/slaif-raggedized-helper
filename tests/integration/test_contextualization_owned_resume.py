"""Owned loopback witness for the trusted whole-parent resume (010).

ONE composition over the nearest owned witnesses: the exact qualified
owned dispatch/publication witness and the accepted-artifact reuse
witness compose the shipped owned worker's pre-journal admission, the
durable journal owner, the dispatch's bounded publish closure and the
fresh-owner reuse/repair entry into the resume's single trusted
whole-parent operation over one admitted plan.

Acceptance coverage (order PAR-010-OWNED-RESUME-A):

- with a one-call allowance the fresh PENDING reaches one existing
  owned attempt, publishes the accepted result through the dispatch's
  own bounded publish closure on the caller's separate already-owned
  writable output store (the typed artifact and journal completion
  gates preserved), and the completed job then resumes through the
  fresh-owner reuse entry with no dispatch and no new transport
  invocation; the yielded receipt is the exact fixed content-free
  field set;
- the zero allowance inspects the fresh PENDING with no attempt and no
  transport invocation, and the same fresh job then dispatches exactly
  once under the one allowance;
- the invalid or mismatched explicit call budget and the invalid or
  expired single outer end are refused before any journal state is
  created or any generator is invoked, the expired end carrying the
  last verified partial facts;
- the changed supplied original, the supplied grants that are not the
  configured builder's trusted grants, and the changed original-
  fragment digest in nominally admitted plan bytes are the worker's
  fixed pre-journal refusals with no journal state;
- a refusal result and an uncertain result persist their fixed
  terminal raw-only states with the observed usage (or the genuinely
  unavailable counters, never invented) and stay retained on the next
  resume: no replay, no new call;
- the bounded fault between the state inspection and the attempt entry
  propagates with the ledger still exactly fresh PENDING and zero
  calls, and the next resume over the same fresh state dispatches
  exactly once: the lower owner-side state check is the gate on the
  attempt, not the resume's own inspection;
- the expired outer end observed between the state inspection and the
  attempt entry stops the operation with the fixed deadline refusal
  and the last verified partial facts, and the later resume within a
  valid end reaches the fresh job exactly once;
- the changed current policy keeps the lower worker's no-retry refusal
  after a completed job: no reuse, no dispatch fallback, no new call;
- the in-flight job without a verified locator stays retained: the
  first non-ordinary interruption propagates with the worker's
  retained outcome, and the healthy generator over the same state
  inspects with no duplicate attempt and no transport invocation.

All synthetic and offline: owned 127.0.0.1 loopback, unique synthetic
canary key, no external network, product services, real keys, GPU or
model downloads.  Whole 010 PARTIAL, representative baseline
NOT_RUN.  DHA NONE.
"""

from __future__ import annotations

import dataclasses
import re
import time

import pytest

from slaif_raggedized_helper import context_resume as cr
from slaif_raggedized_helper import context_worker as cw
from slaif_raggedized_helper import derived_store, jobs

from test_contextualization_owned_dispatch import (
    _InterruptingGenerator,
    _altered_fragment_plan,
    _refusal_item,
)
from test_contextualization_owned_reuse import (
    MODEL_ROUTE,
    POLICY,
    POLICY_OTHER,
    _annotation_json,
    _completed_scenario,
    _grounded_context,
    _journey,
    _journal_root,
    _message_item,
    _plan_for,
    _read_journal,
    _store_root,
    _widest_source_fragment,
)
from test_parent_request_seam_composition import (
    GRANTS_NARROW,
    GRANTS_OK,
    TEMPLATE_ID,
    make_builder,
    make_generator,
)


def _now() -> float:
    return time.monotonic()


def _live_end(seconds: float = 10.0) -> float:
    return _now() + seconds


def _resume(root, plan_bytes, builder, generator, *, rev_a, registry, blocks, target,
            grants=GRANTS_OK, restrictions=None, template_id=TEMPLATE_ID,
            policy=POLICY, runtime=None, call_allowance=1, outer_end=None, store,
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


def _statuses(envelope):
    return [event["state"]["status"] for event in envelope["events"]]


def _attempt_ids(envelope):
    return {
        event["state"]["attempt_id"]
        for event in envelope["events"]
        if event["state"]["attempt_id"] is not None
    }


def test_resume_fresh_dispatch_publish_then_no_call_reuse(tmp_path, server):
    (
        store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
        extraction_id, target1, target2, result_a, result_b,
    ) = _journey(tmp_path)
    try:
        support = _widest_source_fragment(target1)
        ctx1 = _grounded_context(support)
        srv = server(_completed_scenario([
            _message_item("m_acc", _annotation_json(ctx1, [support.block_id]))]))
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = _journal_root(tmp_path, "journal-resume-dispatch")
        store_root = _store_root(tmp_path, "store-resume-dispatch")
        store_pub = derived_store.Store(store_root)
        try:
            with _resume(journal_root, plan1.plan_bytes, builder, generator,
                         rev_a=rev_a, registry=registry, blocks=blocks, target=target1,
                         call_allowance=1, store=store_pub) as outcome:
                # One owned loopback call through the actual dispatch;
                # the completion gate is the dispatch's own terminal.
                assert srv.count("/v1/responses") == 1
                assert outcome.job_id == plan1.job_id
                assert outcome.path == "dispatch"
                assert outcome.durable_status == "COMPLETE"
                assert outcome.adapter_invocations == 1
                assert outcome.usage is not None
                assert outcome.usage.input_tokens == 111
                assert outcome.usage.output_tokens == 6
                assert re.fullmatch(r"sha256:[0-9a-f]{64}", outcome.container_id)
                assert outcome.outer_end_expired is False
                envelope = _read_journal(journal_root, plan1.plan_bytes)
                last = envelope["events"][-1]
                assert last["state"]["status"] == "COMPLETE"
                assert last["attempt"]["diagnostic_code"] == "CONTEXT_ACCEPTED"
                assert last["state"]["output"]["ref"] == outcome.container_id
        finally:
            store_pub.close()

        # The resume receipt is the exact fixed content-free field set.
        fields = {f.name for f in dataclasses.fields(cr.OwnedResumeOutcome)}
        assert fields == {
            "job_id", "path", "durable_status", "adapter_invocations",
            "usage", "container_id", "outer_end_expired",
        }

        # The completed job resumes through the fresh-owner reuse entry:
        # no dispatch, no new transport invocation.
        store_reuse = derived_store.Store(store_root)
        try:
            with _resume(journal_root, plan1.plan_bytes, builder, generator,
                         rev_a=rev_a, registry=registry, blocks=blocks, target=target1,
                         call_allowance=0, store=store_reuse) as resumed:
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
    finally:
        store.close()


def test_resume_zero_allowance_inspects_fresh_pending(tmp_path, server):
    (
        store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
        extraction_id, target1, target2, result_a, result_b,
    ) = _journey(tmp_path)
    try:
        support = _widest_source_fragment(target1)
        ctx1 = _grounded_context(support)
        srv = server(_completed_scenario([
            _message_item("m_acc", _annotation_json(ctx1, [support.block_id]))]))
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = _journal_root(tmp_path, "journal-resume-zero")
        store_root = _store_root(tmp_path, "store-resume-zero")
        store_pub = derived_store.Store(store_root)
        try:
            # The zero allowance is a valid no-dispatch inspection of the
            # fresh PENDING: no attempt, no transport invocation.
            with _resume(journal_root, plan1.plan_bytes, builder, generator,
                         rev_a=rev_a, registry=registry, blocks=blocks, target=target1,
                         call_allowance=0, store=store_pub) as outcome:
                assert outcome.job_id == plan1.job_id
                assert outcome.path == "inspect"
                assert outcome.durable_status == "PENDING"
                assert outcome.adapter_invocations == 0
                assert outcome.usage is None
                assert outcome.container_id is None
                assert outcome.outer_end_expired is False
            assert srv.paths == []
            envelope = _read_journal(journal_root, plan1.plan_bytes)
            assert _statuses(envelope) == ["PENDING"]
            # The one allowance then reaches the same fresh job exactly once.
            with _resume(journal_root, plan1.plan_bytes, builder, generator,
                         rev_a=rev_a, registry=registry, blocks=blocks, target=target1,
                         call_allowance=1, store=store_pub) as dispatched:
                assert dispatched.path == "dispatch"
                assert dispatched.durable_status == "COMPLETE"
                assert dispatched.adapter_invocations == 1
        finally:
            store_pub.close()
        assert srv.count("/v1/responses") == 1
    finally:
        store.close()


def test_resume_invalid_budget_and_end_before_journal(tmp_path, server):
    (
        store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
        extraction_id, target1, target2, result_a, result_b,
    ) = _journey(tmp_path)
    try:
        srv = server(_completed_scenario([_message_item("m_unused", "never sent")]))
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        store_root = _store_root(tmp_path, "store-resume-invalid")
        store_pub = derived_store.Store(store_root)
        try:
            # The invalid or mismatched explicit call budget: refused
            # before any journal state or invocation.
            for i, budget in enumerate((True, -1, 2, 1.0, "1")):
                root = _journal_root(tmp_path, f"journal-resume-budget-{i}")
                with pytest.raises(cr.ContextResumeError) as refused:
                    with _resume(root, plan1.plan_bytes, builder, generator,
                                 rev_a=rev_a, registry=registry, blocks=blocks,
                                 target=target1, call_allowance=budget, store=store_pub):
                        pass
                assert refused.value.code == "budget"
                assert not (root / jobs.JOURNAL_DIR).exists()
            # The invalid single outer end: refused before any journal
            # state or invocation.
            for i, end in enumerate((0.0, -5.0, True, "x")):
                root = _journal_root(tmp_path, f"journal-resume-end-{i}")
                with pytest.raises(cr.ContextResumeError) as refused:
                    with _resume(root, plan1.plan_bytes, builder, generator,
                                 rev_a=rev_a, registry=registry, blocks=blocks,
                                 target=target1, outer_end=end, store=store_pub):
                        pass
                assert refused.value.code == "deadline"
                assert not (root / jobs.JOURNAL_DIR).exists()
            # The already-expired outer end: the fixed deadline refusal
            # with the last verified partial facts, still before any
            # journal state.
            root = _journal_root(tmp_path, "journal-resume-end-expired")
            with pytest.raises(cr.ContextResumeError) as refused:
                with _resume(root, plan1.plan_bytes, builder, generator,
                             rev_a=rev_a, registry=registry, blocks=blocks,
                             target=target1, outer_end=_now() - 1.0, store=store_pub):
                    pass
            assert refused.value.code == "deadline"
            partial = refused.value.context_resume_outcome
            assert partial.path == "inspect"
            assert partial.durable_status == "UNREADABLE"
            assert partial.job_id is None
            assert partial.adapter_invocations == 0
            assert partial.outer_end_expired is True
            assert not (root / jobs.JOURNAL_DIR).exists()
            assert srv.paths == []
        finally:
            store_pub.close()
    finally:
        store.close()


def test_resume_changed_scope_config_and_plan_before_journal(tmp_path, server):
    (
        store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
        extraction_id, target1, target2, result_a, result_b,
    ) = _journey(tmp_path)
    try:
        srv = server(_completed_scenario([_message_item("m_unused", "never sent")]))
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        store_root = _store_root(tmp_path, "store-resume-scope")
        store_pub = derived_store.Store(store_root)
        try:
            # A changed supplied original: not the exact approved
            # structured-text original of the built target parent.
            root_scope = _journal_root(tmp_path, "journal-resume-scope")
            with pytest.raises(cw.ContextWorkerError) as refused_scope:
                with _resume(root_scope, plan1.plan_bytes, builder, generator,
                             rev_a=rev_b, registry=registry, blocks=blocks,
                             target=target1, store=store_pub):
                    pass
            assert refused_scope.value.code == "scope"
            assert not (root_scope / jobs.JOURNAL_DIR).exists()

            # Supplied grants that are not the configured builder's
            # trusted grants.
            root_identity = _journal_root(tmp_path, "journal-resume-identity")
            with pytest.raises(cw.ContextWorkerError) as refused_identity:
                with _resume(root_identity, plan1.plan_bytes, builder, generator,
                             rev_a=rev_a, registry=registry, blocks=blocks,
                             target=target1, grants=GRANTS_NARROW, store=store_pub):
                    pass
            assert refused_identity.value.code == "identity"
            assert not (root_identity / jobs.JOURNAL_DIR).exists()

            # A changed original-fragment digest in nominally admitted
            # plan bytes: a different JobSpec with the equal generation;
            # the gated translation's complete admission plan does not
            # match, so no journal state.
            altered = _altered_fragment_plan(plan1.plan_bytes)
            assert altered != plan1.plan_bytes
            assert jobs.make_spec(altered).job_id != plan1.job_id
            root_plan = _journal_root(tmp_path, "journal-resume-plan")
            with pytest.raises(cw.ContextWorkerError) as refused_plan:
                with _resume(root_plan, altered, builder, generator,
                             rev_a=rev_a, registry=registry, blocks=blocks,
                             target=target1, store=store_pub):
                    pass
            assert refused_plan.value.code == "plan"
            assert not (root_plan / jobs.JOURNAL_DIR).exists()

            # A mismatching current policy on a fresh plan: the
            # existing typed no-retry refusal before any journal state,
            # at both budgets (the inspect-only path included).
            for i, allowance in enumerate((0, 1)):
                root_policy = _journal_root(tmp_path, f"journal-resume-policy-{i}")
                with pytest.raises(cw.ContextWorkerError) as refused_policy:
                    with _resume(root_policy, plan1.plan_bytes, builder, generator,
                                 rev_a=rev_a, registry=registry, blocks=blocks,
                                 target=target1, call_allowance=allowance,
                                 policy=POLICY_OTHER, store=store_pub):
                        pass
                assert refused_policy.value.code == "retry"
                assert not (root_policy / jobs.JOURNAL_DIR).exists()

            assert srv.paths == []
        finally:
            store_pub.close()
    finally:
        store.close()


def test_resume_refusal_result_retained_no_replay(tmp_path, server):
    (
        store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
        extraction_id, target1, target2, result_a, result_b,
    ) = _journey(tmp_path)
    try:
        srv = server(_completed_scenario([_refusal_item("m_refusal")], usage=(100, 2)))
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = _journal_root(tmp_path, "journal-resume-refusal")
        store_root = _store_root(tmp_path, "store-resume-refusal")
        store_pub = derived_store.Store(store_root)
        try:
            with _resume(journal_root, plan1.plan_bytes, builder, generator,
                         rev_a=rev_a, registry=registry, blocks=blocks, target=target1,
                         call_allowance=1, store=store_pub) as outcome:
                # Exactly one owned loopback call; the terminal raw-only
                # state with the observed usage.
                assert srv.paths == ["/v1/responses"]
                assert outcome.path == "dispatch"
                assert outcome.durable_status == "REJECTED"
                assert outcome.adapter_invocations == 1
                assert outcome.usage is not None
                assert outcome.usage.input_tokens == 100
                assert outcome.usage.output_tokens == 2
                assert outcome.container_id is None
                envelope = _read_journal(journal_root, plan1.plan_bytes)
                assert _statuses(envelope) == ["PENDING", "CLAIMED", "RUNNING", "REJECTED"]
                assert envelope["outputs"] == []
            # The terminal rejected job stays retained: no replay, no
            # new call.
            with _resume(journal_root, plan1.plan_bytes, builder, generator,
                         rev_a=rev_a, registry=registry, blocks=blocks, target=target1,
                         call_allowance=1, store=store_pub) as retained:
                assert retained.path == "inspect"
                assert retained.durable_status == "REJECTED"
                assert retained.adapter_invocations == 0
                assert retained.usage is None
                assert retained.container_id is None
            assert srv.count("/v1/responses") == 1
        finally:
            store_pub.close()
    finally:
        store.close()


def test_resume_uncertain_result_retained_no_replay(tmp_path, server):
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
        journal_root = _journal_root(tmp_path, "journal-resume-unknown")
        store_root = _store_root(tmp_path, "store-resume-unknown")
        store_pub = derived_store.Store(store_root)
        try:
            with _resume(journal_root, plan1.plan_bytes, builder, generator,
                         rev_a=rev_a, registry=registry, blocks=blocks, target=target1,
                         call_allowance=1, store=store_pub) as outcome:
                assert srv.paths == ["/v1/responses"]
                assert outcome.path == "dispatch"
                assert outcome.durable_status == "UNKNOWN_COMPLETION"
                assert outcome.adapter_invocations == 1
                # The genuinely unavailable counters stay null, never
                # invented as zero.
                assert outcome.usage is None
                assert outcome.container_id is None
                envelope = _read_journal(journal_root, plan1.plan_bytes)
                event = envelope["events"][-1]
                assert event["state"]["status"] == "UNKNOWN_COMPLETION"
                assert event["attempt"]["diagnostic_code"] == "CONTEXT_UNKNOWN_COMPLETION"
                assert event["attempt"]["input_tokens"] is None
                assert event["attempt"]["output_tokens"] is None
                assert envelope["outputs"] == []
            # The uncertain job stays retained: no replay, no new call.
            with _resume(journal_root, plan1.plan_bytes, builder, generator,
                         rev_a=rev_a, registry=registry, blocks=blocks, target=target1,
                         call_allowance=1, store=store_pub) as retained:
                assert retained.path == "inspect"
                assert retained.durable_status == "UNKNOWN_COMPLETION"
                assert retained.adapter_invocations == 0
                assert retained.usage is None
            assert srv.count("/v1/responses") == 1
        finally:
            store_pub.close()
    finally:
        store.close()


def test_resume_competing_owner_between_inspection_and_attempt_entry(
    tmp_path, server, monkeypatch):
    (
        store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
        extraction_id, target1, target2, result_a, result_b,
    ) = _journey(tmp_path)
    try:
        support = _widest_source_fragment(target1)
        ctx1 = _grounded_context(support)
        srv_resume = server(_completed_scenario([
            _message_item("m_acc", _annotation_json(ctx1, [support.block_id]))]))
        srv_competitor = server(_completed_scenario([
            _message_item("m_acc", _annotation_json(ctx1, [support.block_id]))]))
        generator, _ = make_generator(srv_resume.url)
        competitor, _ = make_generator(srv_competitor.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = _journal_root(tmp_path, "journal-resume-compete")
        store_root = _store_root(tmp_path, "store-resume-compete")
        store_pub = derived_store.Store(store_root)

        # The real competing owner: between the resumed inspection and
        # the lower attempt entry, one actual owned attempt entry on
        # the same fresh plan (a second generator, a second loopback
        # server) claims and advances the job.
        real_attempt = cw.owned_annotation_attempt

        def competing(*args, **kwargs):
            with real_attempt(
                journal_root, plan1.plan_bytes, builder, competitor,
                original=rev_a, registry=registry, approved_blocks=blocks,
                target=target1, grants=GRANTS_OK, restrictions=None,
                template_id=TEMPLATE_ID, policy=POLICY,
            ) as competitor_outcome:
                assert competitor_outcome.status == "RUNNING"
            return real_attempt(*args, **kwargs)

        monkeypatch.setattr(cw, "owned_annotation_attempt", competing)
        try:
            with pytest.raises(cw.ContextWorkerError) as refused:
                with _resume(journal_root, plan1.plan_bytes, builder, generator,
                             rev_a=rev_a, registry=registry, blocks=blocks,
                             target=target1, call_allowance=1, store=store_pub):
                    pass
            # The lower fresh-state check refused the non-fresh state;
            # the refusal propagates unchanged.
            assert refused.value.code == "journal"
            # The resumed adapter call count remains zero: only the
            # competitor's single loopback call exists.
            assert srv_resume.paths == []
            assert srv_competitor.count("/v1/responses") == 1
            envelope = _read_journal(journal_root, plan1.plan_bytes)
            assert _statuses(envelope) == ["PENDING", "CLAIMED", "RUNNING"]
            assert envelope["outputs"] == []
            # The next resume over the same in-flight state without a
            # verified locator stays retained: no duplicate attempt,
            # no transport invocation.
            with _resume(journal_root, plan1.plan_bytes, builder, generator,
                         rev_a=rev_a, registry=registry, blocks=blocks, target=target1,
                         call_allowance=1, store=store_pub) as retained:
                assert retained.path == "inspect"
                assert retained.durable_status == "RUNNING"
                assert retained.adapter_invocations == 0
            assert srv_resume.paths == []
            assert srv_competitor.count("/v1/responses") == 1
        finally:
            store_pub.close()
    finally:
        store.close()


def test_resume_outer_end_stops_between_phases(tmp_path, server, monkeypatch):
    (
        store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
        extraction_id, target1, target2, result_a, result_b,
    ) = _journey(tmp_path)
    try:
        support = _widest_source_fragment(target1)
        ctx1 = _grounded_context(support)
        srv = server(_completed_scenario([
            _message_item("m_acc", _annotation_json(ctx1, [support.block_id]))]))
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = _journal_root(tmp_path, "journal-resume-deadline")
        store_root = _store_root(tmp_path, "store-resume-deadline")
        store_pub = derived_store.Store(store_root)

        class _FakeClock:
            def __init__(self) -> None:
                self.value = _now()

            def now(self) -> float:
                return self.value

            def advance(self, seconds: float) -> None:
                self.value += seconds

        clock = _FakeClock()
        monkeypatch.setattr(cr, "_now", clock.now)

        class _AdvancingJournal(jobs.AnnotationJournal):
            def own(self, plan_bytes):
                handle = super().own(plan_bytes)
                clock.advance(0.1)
                return handle

        monkeypatch.setattr(cr, "AnnotationJournal", _AdvancingJournal)
        try:
            # The outer end is observed expired between the state
            # inspection and the attempt entry: the fixed deadline
            # refusal with the last verified partial facts.
            outer_end = clock.now() + 0.05
            with pytest.raises(cr.ContextResumeError) as refused:
                with _resume(journal_root, plan1.plan_bytes, builder, generator,
                             rev_a=rev_a, registry=registry, blocks=blocks,
                             target=target1, call_allowance=1, outer_end=outer_end,
                             store=store_pub):
                    pass
            assert refused.value.code == "deadline"
            partial = refused.value.context_resume_outcome
            assert partial.path == "inspect"
            assert partial.durable_status == "PENDING"
            assert partial.job_id == plan1.job_id
            assert partial.adapter_invocations == 0
            assert partial.outer_end_expired is True
            # No later phase started: zero calls, ledger still fresh
            # PENDING.
            assert srv.paths == []
            envelope = _read_journal(journal_root, plan1.plan_bytes)
            assert _statuses(envelope) == ["PENDING"]
            # A later resume within a valid end reaches the fresh job
            # exactly once.
            with _resume(journal_root, plan1.plan_bytes, builder, generator,
                         rev_a=rev_a, registry=registry, blocks=blocks, target=target1,
                         call_allowance=1, outer_end=clock.now() + 10.0,
                         store=store_pub) as outcome:
                assert outcome.path == "dispatch"
                assert outcome.durable_status == "COMPLETE"
                assert outcome.adapter_invocations == 1
                assert outcome.outer_end_expired is False
            assert srv.count("/v1/responses") == 1
        finally:
            store_pub.close()
    finally:
        store.close()


def test_resume_changed_current_policy_no_reuse_no_fallback(tmp_path, server):
    (
        store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
        extraction_id, target1, target2, result_a, result_b,
    ) = _journey(tmp_path)
    try:
        support = _widest_source_fragment(target1)
        ctx1 = _grounded_context(support)
        srv = server(_completed_scenario([
            _message_item("m_acc", _annotation_json(ctx1, [support.block_id]))]))
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = _journal_root(tmp_path, "journal-resume-policy")
        store_root = _store_root(tmp_path, "store-resume-policy")
        store_pub = derived_store.Store(store_root)
        try:
            with _resume(journal_root, plan1.plan_bytes, builder, generator,
                         rev_a=rev_a, registry=registry, blocks=blocks, target=target1,
                         call_allowance=1, store=store_pub) as outcome:
                assert outcome.path == "dispatch"
                assert outcome.durable_status == "COMPLETE"
            # A changed current policy keeps the lower worker's
            # no-retry refusal: no reuse, no dispatch fallback, no
            # new call, state unchanged.
            with pytest.raises(cw.ContextWorkerError) as refused:
                with _resume(journal_root, plan1.plan_bytes, builder, generator,
                             rev_a=rev_a, registry=registry, blocks=blocks,
                             target=target1, call_allowance=1, policy=POLICY_OTHER,
                             store=store_pub):
                    pass
            assert refused.value.code == "retry"
            assert srv.count("/v1/responses") == 1
            envelope = _read_journal(journal_root, plan1.plan_bytes)
            assert envelope["events"][-1]["state"]["status"] == "COMPLETE"
        finally:
            store_pub.close()
    finally:
        store.close()


def test_resume_running_without_locator_retained(tmp_path, server):
    (
        store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
        extraction_id, target1, target2, result_a, result_b,
    ) = _journey(tmp_path)
    try:
        srv = server(_completed_scenario([_message_item("m_unused", "never sent")]))
        builder = make_builder(registry, model=MODEL_ROUTE)
        built1, plan1 = _plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = _journal_root(tmp_path, "journal-resume-nolocator")
        store_root = _store_root(tmp_path, "store-resume-nolocator")
        store_pub = derived_store.Store(store_root)
        interrupting = _InterruptingGenerator(built1.request.model)
        try:
            # The first non-ordinary interruption propagates with the
            # worker's retained outcome: the last verified state,
            # interrupted.
            with pytest.raises(ConnectionError) as excinfo:
                with _resume(journal_root, plan1.plan_bytes, builder, interrupting,
                             rev_a=rev_a, registry=registry, blocks=blocks,
                             target=target1, call_allowance=1, store=store_pub):
                    pass
            retained_outcome = excinfo.value.context_worker_outcome
            assert retained_outcome.interrupted is True
            assert retained_outcome.status == "RUNNING"
            assert interrupting.calls == 1
            assert srv.paths == []
            envelope = _read_journal(journal_root, plan1.plan_bytes)
            assert _statuses(envelope) == ["PENDING", "CLAIMED", "RUNNING"]
            assert envelope["outputs"] == []
            # The healthy generator over the same in-flight state
            # without a verified locator stays retained: no duplicate
            # attempt, no transport invocation.
            healthy, _ = make_generator(srv.url)
            with _resume(journal_root, plan1.plan_bytes, builder, healthy,
                         rev_a=rev_a, registry=registry, blocks=blocks, target=target1,
                         call_allowance=1, store=store_pub) as resumed:
                assert resumed.path == "inspect"
                assert resumed.durable_status == "RUNNING"
                assert resumed.adapter_invocations == 0
                assert resumed.usage is None
                assert resumed.container_id is None
                assert resumed.outer_end_expired is False
            assert srv.count("/v1/responses") == 0
            assert srv.paths == []
            envelope = _read_journal(journal_root, plan1.plan_bytes)
            assert _statuses(envelope) == ["PENDING", "CLAIMED", "RUNNING"]
            assert len(_attempt_ids(envelope)) == 1
        finally:
            store_pub.close()
    finally:
        store.close()
