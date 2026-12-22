"""Owned bounded original-preserving enriched overflow recovery witness.

One bounded, original-preserving replacement attempt composed after a
fresh genuine token-overflow observation from the actual accepted
owner (order PAR-011-ENRICHED-OVERFLOW-RECOVERY-A), extended from the
owned dispatch witness: owned manifest -> OriginalStore -> real
structured text extraction -> provenance.Registry -> deterministic
chunk-counter fixture chunks -> ParentRequestBuilder -> the
parity-gated annotation job plan -> the real AnnotationJournal (the
caller's owned context) -> the pinned gateway envelope on owned
127.0.0.1 loopback HTTP -> the exact context result validator -> the
accepted codec's canonical typed member on the job-specific immutable
derived store -> the durable locator attach -> the terminal COMPLETE ->
the fixed owner-counted render on the same accepted owner.

Acceptance coverage:

- the entry starts with the actual fixed owner-counted render on the
  exact accepted target, authoritative original and trusted builder;
  ordinary success keeps its established result (no replacement
  journal, no new dispatch), and only the private typed over-budget
  refusal from that live path selects recovery: a count that does not
  exceed the applicable budget and a current owner failure (a builder
  whose configured generation dependencies do not match the admitted
  plan) both retain their own behavior with no replacement dispatch,
  no replacement journal and no new transport;
- the replacement is rebuilt through the existing trusted builder and
  the actual job-plan codec with one strictly smaller bounded trusted
  output cap (the fixed rule: exactly one half of the admitted cap,
  floored at the bounded minimum of 1) - the same source view,
  target, authorized support and scope, configured adapter/model,
  template, instruction, policy, declared runtime and preparation
  purpose - carrying a distinct exact plan and job identity in the
  same trusted journal root, and the rule closes with the recorded
  outcome retained when the admitted cap is already the minimum (no
  strictly smaller bounded cap exists, no rebuild, no dispatch);
- a brief established journal own/read/current-state check on the
  exact distinct job (the handle released cleanly before any
  dispatch) decides the fixed route: a proven fresh PENDING is handed
  to the one fresh dispatch through the actual owner lifecycle, which
  rechecks PENDING under its own lease; the bounded current-policy
  observation is fresh and matching immediately before the fresh
  dispatch and before publishing the replacement, plus the existing
  fitted reopen; a known REJECTED or retained RUNNING (in-flight or
  terminal non-accepted) state is not selected - after the check's
  clean close the recorded original typed refusal is retained, with
  no dispatch; a verified COMPLETE - proven existing or newly
  accepted by the one fresh dispatch - is handed to the fresh exact
  fitted render through the fixed existing-COMPLETE verification path
  (the same shared owner-components scope and the same count as the
  counted adapter), where the durable acceptance is verified and the
  exact native count taken inside one live owner scope;
- the actual owned synthetic witness: an accepted over-budget
  description, one real owned shorter accepted replacement, original
  and previous artifact byte parity (the original accepted member and
  the complete original bytes unchanged), the distinct complete
  plan/job/member of the replacement, and an independently verified
  native fit (the direct native count of the replacement's exact
  rendered text under the same applicable budget); a rejected
  replacement (a needs_review constrained generation), a still
  overflowing replacement (a constrained generation that is still
  over budget), a retained rejected job re-entered, an in-flight
  uncertain replacement (a retained RUNNING with no verified
  locator), and the minimum-cap close cannot be selected: the
  recorded original typed refusal is retained, the replacement job
  state stays unchanged, and the original evidence stays intact;
- the existing count-free read-side path remains available on the
  original job with its preserved evidence after the recovery.

Deferred section-specific evidence, reported precisely: the admitted
plan of this witness is the established whole-parent route, and the
module rebuilds through the exact wire-format-selected route of the
supplied plan (build_request/build_job_plan for the admitted v2
whole-parent plan; build_adapted_request/build_section_job_plan for
an admitted v3 section plan).  A section_plus_references admitted
plan rebuilt under a strictly smaller cap is not exercised by this
lane's witness and remains dependent work.

All synthetic and offline: owned 127.0.0.1 loopback, controlled
generator responses, approved cached native tokenizer fixture, no
external network, product services, real keys, model downloads,
original span trimming, first-member mutation or published
snapshot/pointer operation.  DHA NONE.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))
from test_native_tokenizers import make_native  # noqa: E402

import test_contextualization_owned_reuse as v2  # noqa: E402
from slaif_raggedized_helper import context_generation as cg  # noqa: E402
from slaif_raggedized_helper import context_job_plan as cjp  # noqa: E402
from slaif_raggedized_helper import context_worker as cw  # noqa: E402
from slaif_raggedized_helper import derived_store, jobs  # noqa: E402
from slaif_raggedized_helper import enriched_overflow_recovery as eor  # noqa: E402
from slaif_raggedized_helper import enriched_retrieval as er  # noqa: E402
from slaif_raggedized_helper import native_tokenizers as nt  # noqa: E402
from slaif_raggedized_helper import retrieval_representation as rr  # noqa: E402

# The fixed applicable bounded token budget of the witness: the
# journey's exact rendered text measures 301 native tokens with the
# twelve-word grounded context and 290 with the one-word replacement
# context on the approved cached fixture, so 295 admits the
# replacement and overflows the original.
BUDGET = rr.EnrichedPolicy(max_tokens=295)
# The default admitted output cap (context_generation default).
ORIGINAL_CAP = 160
# The fixed bounded rule applied to the default admitted cap.
REPLACEMENT_CAP = 80
# The declared runtime digest carried by the witness plans.
RUNTIME = "sha256:" + "cd" * 32


def _rendered(title, heading_path, description, chunk_text):
    """The exact Architecture 11.1 render order (donor seam formula)."""
    parts = [title, *heading_path, description, chunk_text]
    return "\n\n".join([x for x in parts[:-1] if x] + [parts[-1]])


def _journal_dirs(journal_root):
    root = Path(journal_root) / jobs.JOURNAL_DIR
    if not root.is_dir():
        return []
    return sorted(entry.name for entry in root.iterdir())


def _original_owned(tmp_path, server, item_prefix, *, builder=None,
                    sampling=None, original_uses_short=False,
                    repl_uses_long=False, needs_review_caps=frozenset(),
                    runtime_decl=RUNTIME):
    """The actual owned accepted original job plus its loopback wiring.

    The controlled generator response is bound to the request's exact
    ``max_output_tokens``: the admitted original job's cap receives
    the witness context for that cap, so the original accepted
    description and the bounded replacement's constrained generation
    are distinct controlled responses on the same owned server.
    """
    (store, rev_a, rev_b, struct_a, struct_b, registry, blocks,
     extraction_id, target1, target2, result_a, result_b) = v2._journey(tmp_path)
    support = v2._widest_source_fragment(target1)
    long_ctx = v2._grounded_context(support)
    short_ctx = " ".join(support.copied_text.split()[:1])
    if builder is None:
        if sampling is None:
            builder = v2.make_builder(registry, model=v2.MODEL_ROUTE)
        else:
            builder = v2.make_builder(registry, model=v2.MODEL_ROUTE,
                                      sampling=sampling)
    original_cap = builder._sampling.max_output_tokens

    def context_for(cap):
        if cap == original_cap:
            return short_ctx if original_uses_short else long_ctx
        return long_ctx if repl_uses_long else short_ctx

    def scenario(h, record):
        body = json.loads(record.body)
        cap = body["max_output_tokens"]
        annotation = v2._annotation_json(
            context_for(cap), [support.block_id],
            needs_review=cap in needs_review_caps)
        h._send_json(
            200,
            {
                "id": "resp_eor", "object": "response", "created_at": 123,
                "status": "completed", "model": v2.MODEL_NAME,
                "output": [v2._message_item(item_prefix, annotation)],
                "usage": {"input_tokens": 111, "output_tokens": 6},
            },
        )

    srv = server(scenario)
    generator, _ = v2.make_generator(srv.url)
    built1 = builder.build_request(
        rev_a.revision_id, extraction_id, blocks, target1)
    plan1 = cjp.build_job_plan(
        built1, target1, template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
        runtime=runtime_decl)
    journal_root = v2._journal_root(tmp_path, "journal-overflow-recovery")
    store_root = v2._store_root(tmp_path, "store-overflow-recovery")
    store_pub = derived_store.Store(store_root)
    try:
        with cw.owned_annotation_attempt(
                journal_root, plan1.plan_bytes, builder, generator,
                original=rev_a, registry=registry, approved_blocks=blocks,
                target=target1, grants=v2.GRANTS_OK, restrictions=None,
                template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
                runtime=runtime_decl) as outcome:
            assert outcome.status == "RUNNING"
            assert outcome.accepted is not None
            with outcome.publish(store_pub):
                pass
    finally:
        store_pub.close()
    assert srv.count("/v1/responses") == 1
    return dict(
        store=store, srv=srv, generator=generator, builder=builder,
        plan1=plan1, journal_root=journal_root, store_root=store_root,
        rev_a=rev_a, registry=registry, blocks=blocks,
        extraction_id=extraction_id, target1=target1, support=support,
        long_ctx=long_ctx, short_ctx=short_ctx, runtime_decl=runtime_decl,
    )


def _durable_evidence(journal_root, plan_bytes, store_root):
    """The verified COMPLETE journal envelope, output locator and member bytes."""
    store = derived_store.Store(store_root)
    try:
        handle = jobs.AnnotationJournal(journal_root).own(plan_bytes)
        with handle:
            envelope, _ = handle.read()
            output = handle.verified_output(store)
            data = store.load(output.ref[7:]).members[0].data
    finally:
        store.close()
    return envelope, output, data


def _read_envelope(journal_root, plan_bytes):
    """Reopen the durable journal and return its envelope (no publish)."""
    handle = jobs.AnnotationJournal(journal_root).own(plan_bytes)
    with handle:
        envelope, _ = handle.read()
    return envelope


def _replacement_plans(setup):
    """The test's independent reconstruction of the fixed-rule replacement."""
    sampling = cg.Sampling(temperature=0.2, top_p=0.9,
                           max_output_tokens=REPLACEMENT_CAP)
    builder80 = v2.make_builder(setup["registry"], model=v2.MODEL_ROUTE,
                                sampling=sampling)
    built2 = builder80.build_request(
        setup["rev_a"].revision_id, setup["extraction_id"], setup["blocks"],
        setup["target1"])
    plan2 = cjp.build_job_plan(
        built2, setup["target1"], template_id=v2.TEMPLATE_ID,
        policy=v2.POLICY, runtime=setup["runtime_decl"])
    return builder80, built2, plan2


def _recovery_entry(setup, *, definition, runtime,
                    enriched_policy=BUDGET, builder=None,
                    policy_observation=None):
    store = derived_store.Store(setup["store_root"])
    try:
        return eor.owned_enriched_overflow_recovery(
            setup["journal_root"], setup["plan1"].plan_bytes,
            builder if builder is not None else setup["builder"],
            setup["generator"],
            original=setup["rev_a"], registry=setup["registry"],
            approved_blocks=setup["blocks"], target=setup["target1"],
            grants=v2.GRANTS_OK, restrictions=None,
            template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
            store=store, definition=definition, native_runtime=runtime,
            enriched_policy=enriched_policy, runtime=setup["runtime_decl"],
            policy_observation=policy_observation,
        )
    finally:
        store.close()


def _wire_bodies(setup):
    return [json.loads(record.body)
            for record in setup["srv"].requests
            if record.path == "/v1/responses"]


def test_owned_overflow_recovery_replaces_with_bounded_fit(tmp_path, server):
    """One bounded original-preserving replacement with a verified fit."""
    setup = _original_owned(tmp_path, server, "m_eor_fit")
    store = setup["store"]
    try:
        builder80, _built2, plan2 = _replacement_plans(setup)
        assert plan2.plan_bytes != setup["plan1"].plan_bytes
        assert (jobs.make_spec(plan2.plan_bytes).job_id
                != jobs.make_spec(setup["plan1"].plan_bytes).job_id)

        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")

        # The direct native counts of the exact rendered texts (the
        # independent fit oracle, measured live on the cached fixture).
        rendered_orig = _rendered(
            setup["rev_a"].source.title, setup["target1"].heading_path,
            setup["long_ctx"], setup["target1"].text)
        rendered_repl = _rendered(
            setup["rev_a"].source.title, setup["target1"].heading_path,
            setup["short_ctx"], setup["target1"].text)
        direct_orig = nt.count(definition, runtime, rendered_orig)
        direct_repl = nt.count(definition, runtime, rendered_repl)
        assert direct_orig.count > BUDGET.max_tokens >= direct_repl.count

        before_envelope, before_output, before_bytes = _durable_evidence(
            setup["journal_root"], setup["plan1"].plan_bytes,
            setup["store_root"])

        observations = []

        def observe():
            observations.append(v2.POLICY)
            return v2.POLICY

        value = _recovery_entry(
            setup, definition=definition, runtime=runtime,
            policy_observation=observe)

        # The counted replacement under the same applicable budget:
        # the exact shorter rendered text, the independently verified
        # native fit and the preserved identity.
        assert value.policy == BUDGET
        assert value.text == rendered_repl
        assert value.rendered_sha256 == hashlib.sha256(
            rendered_repl.encode("utf-8")).hexdigest()
        assert value.count == direct_repl
        assert 0 < value.count.count <= BUDGET.max_tokens
        assert value.source == setup["rev_a"].source
        assert value.scope == setup["registry"].bind_chunk(setup["target1"])
        assert value.variant == "enriched"
        assert value.provenance == rr.ENRICHMENT_PROVENANCE
        assert value.revision_id == setup["rev_a"].revision_id
        assert value.extraction_id == setup["extraction_id"]
        assert value.chunk_id == setup["target1"].chunk_id

        # The distinct complete replacement job in the same trusted
        # root: the journal record the module created is the
        # independently rebuilt cap-80 plan's job, verified COMPLETE
        # with its own published member.
        after_envelope, after_output, data2 = _durable_evidence(
            setup["journal_root"], plan2.plan_bytes, setup["store_root"])
        assert (after_envelope["events"][-1]["state"]["status"]
                == "COMPLETE")
        assert after_output.ref != before_output.ref
        assert data2 != before_bytes
        assert value.annotation_digest == hashlib.sha256(data2).hexdigest()
        assert _journal_dirs(setup["journal_root"]) == sorted([
            jobs.make_spec(setup["plan1"].plan_bytes).job_id[7:],
            jobs.make_spec(plan2.plan_bytes).job_id[7:],
        ])

        # The one fresh dispatch: the original (160) then the
        # replacement (80), the configured identity preserved.
        assert setup["srv"].count("/v1/responses") == 2
        bodies = _wire_bodies(setup)
        assert [body["max_output_tokens"] for body in bodies] == [
            ORIGINAL_CAP, REPLACEMENT_CAP]
        for field in ("model", "input", "instructions", "temperature",
                      "top_p", "text"):
            assert bodies[0][field] == bodies[1][field]

        # Original durable evidence unchanged (byte parity and ref).
        after_orig_envelope, after_orig_output, after_orig_bytes = \
            _durable_evidence(
                setup["journal_root"], setup["plan1"].plan_bytes,
                setup["store_root"])
        assert ((after_orig_envelope, after_orig_output, after_orig_bytes)
                == (before_envelope, before_output, before_bytes))

        # The count-free read side remains available on the original
        # job with its preserved evidence (a distinct annotation
        # identity from the replacement's).
        store_read = derived_store.Store(setup["store_root"])
        try:
            text_evidence = er._owned_enriched_text(
                setup["journal_root"], setup["plan1"].plan_bytes,
                setup["builder"],
                original=setup["rev_a"], registry=setup["registry"],
                approved_blocks=setup["blocks"], target=setup["target1"],
                grants=v2.GRANTS_OK, restrictions=None,
                template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
                store=store_read, runtime=setup["runtime_decl"])
        finally:
            store_read.close()
        assert text_evidence.text == rendered_orig
        assert (text_evidence.annotation_digest
                == hashlib.sha256(before_bytes).hexdigest())
        assert text_evidence.annotation_digest != value.annotation_digest
        assert text_evidence.representation_id != value.representation_id

        # The bounded current-policy observation was fresh and
        # matching at the dispatch epochs and the fitted reopen.
        assert observations and all(
            observed == v2.POLICY for observed in observations)

        v2._assert_raw_available(store, setup["rev_a"], setup["blocks"])
    finally:
        store.close()


def test_owned_overflow_recovery_keeps_ordinary_success(tmp_path, server):
    """A count within the applicable budget keeps the established result."""
    setup = _original_owned(
        tmp_path, server, "m_eor_ok", original_uses_short=True)
    store = setup["store"]
    try:
        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")
        value = _recovery_entry(setup, definition=definition, runtime=runtime)

        rendered = _rendered(
            setup["rev_a"].source.title, setup["target1"].heading_path,
            setup["short_ctx"], setup["target1"].text)
        direct = nt.count(definition, runtime, rendered)
        assert value.policy == BUDGET
        assert value.text == rendered
        assert value.count == direct
        assert 0 < direct.count <= BUDGET.max_tokens

        # No replacement dispatch, no replacement journal, no new
        # transport: the ordinary success keeps its established result.
        assert setup["srv"].count("/v1/responses") == 1
        assert _journal_dirs(setup["journal_root"]) == [
            jobs.make_spec(setup["plan1"].plan_bytes).job_id[7:]]
        v2._assert_raw_available(store, setup["rev_a"], setup["blocks"])
    finally:
        store.close()


def test_owned_overflow_recovery_refuses_before_any_replacement(
        tmp_path, server):
    """A mismatched count or current owner failure does not start recovery."""
    setup = _original_owned(tmp_path, server, "m_eor_ref")
    store = setup["store"]
    try:
        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")
        rendered_orig = _rendered(
            setup["rev_a"].source.title, setup["target1"].heading_path,
            setup["long_ctx"], setup["target1"].text)
        direct_orig = nt.count(definition, runtime, rendered_orig)
        before_envelope, before_output, before_bytes = _durable_evidence(
            setup["journal_root"], setup["plan1"].plan_bytes,
            setup["store_root"])

        # (a) A count that does not exceed the applicable budget:
        # the declared default bounded policy admits the actual
        # fixture count, so the ordinary success keeps its
        # established result and no recovery is selected.
        value = _recovery_entry(
            setup, definition=definition, runtime=runtime,
            enriched_policy=rr.EnrichedPolicy())
        assert value.policy == rr.EnrichedPolicy()
        assert value.text == rendered_orig
        assert value.count == direct_orig
        assert setup["srv"].count("/v1/responses") == 1
        assert _journal_dirs(setup["journal_root"]) == [
            jobs.make_spec(setup["plan1"].plan_bytes).job_id[7:]]

        # (b) A current owner failure: a builder whose configured
        # generation dependencies do not match the admitted plan
        # refuses through the live owner path with its own refusal
        # before any recovery can be selected.
        mismatched = v2.make_builder(
            setup["registry"], model=v2.MODEL_ROUTE,
            sampling=cg.Sampling(temperature=0.2, top_p=0.9,
                                 max_output_tokens=128))
        with pytest.raises(cw.ContextWorkerError) as refused:
            _recovery_entry(
                setup, definition=definition, runtime=runtime,
                builder=mismatched)
        assert refused.value.code == "plan"
        assert setup["srv"].count("/v1/responses") == 1
        assert _journal_dirs(setup["journal_root"]) == [
            jobs.make_spec(setup["plan1"].plan_bytes).job_id[7:]]

        after_envelope, after_output, after_bytes = _durable_evidence(
            setup["journal_root"], setup["plan1"].plan_bytes,
            setup["store_root"])
        assert ((after_envelope, after_output, after_bytes)
                == (before_envelope, before_output, before_bytes))
        v2._assert_raw_available(store, setup["rev_a"], setup["blocks"])
    finally:
        store.close()


def test_owned_overflow_recovery_retains_rejected_replacement(
        tmp_path, server):
    """A needs_review replacement cannot be selected; the recorded outcome is retained."""
    setup = _original_owned(
        tmp_path, server, "m_eor_rej", needs_review_caps={REPLACEMENT_CAP})
    store = setup["store"]
    try:
        _builder80, _built2, plan2 = _replacement_plans(setup)
        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")
        rendered_orig = _rendered(
            setup["rev_a"].source.title, setup["target1"].heading_path,
            setup["long_ctx"], setup["target1"].text)
        direct_orig = nt.count(definition, runtime, rendered_orig)
        before_envelope, before_output, before_bytes = _durable_evidence(
            setup["journal_root"], setup["plan1"].plan_bytes,
            setup["store_root"])

        with pytest.raises(rr._EnrichedTokenOverflowError,
                           match="^enriched representation refused$") \
                as caught:
            _recovery_entry(setup, definition=definition, runtime=runtime)

        # The recorded outcome: the original typed overflow with its
        # bounded evidence.
        evidence = caught.value.evidence
        assert (evidence.count, evidence.limit) == (
            direct_orig.count, BUDGET.max_tokens)
        assert evidence.annotation_digest == hashlib.sha256(
            before_bytes).hexdigest()

        # The replacement journal: a terminal REJECTED with no output
        # and no selection.
        envelope = _read_envelope(setup["journal_root"], plan2.plan_bytes)
        assert (envelope["events"][-1]["state"]["status"] == "REJECTED")
        assert envelope["outputs"] == []
        assert setup["srv"].count("/v1/responses") == 2

        # Re-entering with the retained rejected job: the brief
        # durable state check already knows the state, so after its
        # clean close the recorded original typed refusal is
        # retained, with no redispatch and the job state unchanged.
        with pytest.raises(rr._EnrichedTokenOverflowError,
                           match="^enriched representation refused$") \
                as recaught:
            _recovery_entry(setup, definition=definition, runtime=runtime)
        assert (recaught.value.evidence.count,
                recaught.value.evidence.limit) == (
                    direct_orig.count, BUDGET.max_tokens)
        assert (recaught.value.evidence.annotation_digest
                == hashlib.sha256(before_bytes).hexdigest())
        assert setup["srv"].count("/v1/responses") == 2
        envelope_again = _read_envelope(
            setup["journal_root"], plan2.plan_bytes)
        assert envelope_again == envelope

        # Original durable evidence unchanged.
        after_envelope, after_output, after_bytes = _durable_evidence(
            setup["journal_root"], setup["plan1"].plan_bytes,
            setup["store_root"])
        assert ((after_envelope, after_output, after_bytes)
                == (before_envelope, before_output, before_bytes))
        v2._assert_raw_available(store, setup["rev_a"], setup["blocks"])
    finally:
        store.close()


def test_owned_overflow_recovery_retains_continuing_overflow(
        tmp_path, server):
    """A still-overflowing replacement is published but not selected."""
    setup = _original_owned(
        tmp_path, server, "m_eor_still", repl_uses_long=True)
    store = setup["store"]
    try:
        _builder80, _built2, plan2 = _replacement_plans(setup)
        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")
        rendered_orig = _rendered(
            setup["rev_a"].source.title, setup["target1"].heading_path,
            setup["long_ctx"], setup["target1"].text)
        direct_orig = nt.count(definition, runtime, rendered_orig)
        before_envelope, before_output, before_bytes = _durable_evidence(
            setup["journal_root"], setup["plan1"].plan_bytes,
            setup["store_root"])

        with pytest.raises(rr._EnrichedTokenOverflowError,
                           match="^enriched representation refused$") \
                as caught:
            _recovery_entry(setup, definition=definition, runtime=runtime)

        # The recorded outcome: the original typed overflow with its
        # bounded evidence, retained over the continuing overflow.
        evidence = caught.value.evidence
        assert (evidence.count, evidence.limit) == (
            direct_orig.count, BUDGET.max_tokens)
        assert evidence.annotation_digest == hashlib.sha256(
            before_bytes).hexdigest()

        # The replacement was accepted and published through its own
        # durable acceptance (COMPLETE with its own distinct member)
        # but cannot be selected.
        after_envelope, after_output, data2 = _durable_evidence(
            setup["journal_root"], plan2.plan_bytes, setup["store_root"])
        assert (after_envelope["events"][-1]["state"]["status"]
                == "COMPLETE")
        assert after_output.ref != before_output.ref
        assert data2 != before_bytes
        assert setup["srv"].count("/v1/responses") == 2

        # Original durable evidence unchanged.
        after_orig_envelope, after_orig_output, after_orig_bytes = \
            _durable_evidence(
                setup["journal_root"], setup["plan1"].plan_bytes,
                setup["store_root"])
        assert ((after_orig_envelope, after_orig_output, after_orig_bytes)
                == (before_envelope, before_output, before_bytes))
        v2._assert_raw_available(store, setup["rev_a"], setup["blocks"])
    finally:
        store.close()


def test_owned_overflow_recovery_retains_uncertain_replacement(
        tmp_path, server):
    """An in-flight uncertain replacement cannot be selected."""
    setup = _original_owned(tmp_path, server, "m_eor_unc")
    store = setup["store"]
    try:
        builder80, built2, plan2 = _replacement_plans(setup)
        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")

        # One dispatch on the distinct replacement job interrupted
        # after the RUNNING commit: a retained RUNNING with no
        # verified locator and no transport.
        direct_orig = nt.count(definition, runtime, _rendered(
            setup["rev_a"].source.title, setup["target1"].heading_path,
            setup["long_ctx"], setup["target1"].text))
        before_envelope, before_output, before_bytes = _durable_evidence(
            setup["journal_root"], setup["plan1"].plan_bytes,
            setup["store_root"])
        assert direct_orig.count > BUDGET.max_tokens
        interrupting = v2._InterruptingGenerator(built2.request.model)
        with pytest.raises(ConnectionError):
            with cw.owned_annotation_attempt(
                    setup["journal_root"], plan2.plan_bytes, builder80,
                    interrupting,
                    original=setup["rev_a"], registry=setup["registry"],
                    approved_blocks=setup["blocks"],
                    target=setup["target1"], grants=v2.GRANTS_OK,
                    restrictions=None, template_id=v2.TEMPLATE_ID,
                    policy=v2.POLICY, runtime=setup["runtime_decl"]):
                pass
        assert interrupting.calls == 1
        assert setup["srv"].count("/v1/responses") == 1
        envelope = _read_envelope(setup["journal_root"], plan2.plan_bytes)
        assert [event["state"]["status"] for event in envelope["events"]] == [
            "PENDING", "CLAIMED", "RUNNING"]
        assert envelope["outputs"] == []

        # Recovery on the over-budget original: the same distinct
        # plan is rebuilt, the retained uncertain job is not
        # selected - the brief durable state check already knows the
        # retained RUNNING state, so after its clean close the
        # recorded original typed refusal is retained, with no
        # redispatch and the job state unchanged.
        with pytest.raises(rr._EnrichedTokenOverflowError,
                           match="^enriched representation refused$") \
                as caught:
            _recovery_entry(setup, definition=definition, runtime=runtime)
        assert (caught.value.evidence.count,
                caught.value.evidence.limit) == (
                    direct_orig.count, BUDGET.max_tokens)
        assert (caught.value.evidence.annotation_digest
                == hashlib.sha256(before_bytes).hexdigest())
        assert setup["srv"].count("/v1/responses") == 1
        assert _read_envelope(
            setup["journal_root"], plan2.plan_bytes) == envelope
        v2._assert_raw_available(store, setup["rev_a"], setup["blocks"])
    finally:
        store.close()


def test_owned_overflow_recovery_closes_at_minimum_cap(tmp_path, server):
    """The fixed rule closes when no strictly smaller bounded cap exists."""
    min_sampling = cg.Sampling(temperature=0.2, top_p=0.9,
                               max_output_tokens=1)
    setup = _original_owned(
        tmp_path, server, "m_eor_min", sampling=min_sampling)
    store = setup["store"]
    try:
        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")
        rendered_orig = _rendered(
            setup["rev_a"].source.title, setup["target1"].heading_path,
            setup["long_ctx"], setup["target1"].text)
        direct_orig = nt.count(definition, runtime, rendered_orig)
        assert direct_orig.count > BUDGET.max_tokens

        with pytest.raises(rr._EnrichedTokenOverflowError,
                           match="^enriched representation refused$") \
                as caught:
            _recovery_entry(setup, definition=definition, runtime=runtime)

        # The recorded outcome is retained; the rule closed at the
        # bounded minimum: no rebuild, no probe, no dispatch.
        evidence = caught.value.evidence
        assert (evidence.count, evidence.limit) == (
            direct_orig.count, BUDGET.max_tokens)
        assert setup["srv"].count("/v1/responses") == 1
        assert _journal_dirs(setup["journal_root"]) == [
            jobs.make_spec(setup["plan1"].plan_bytes).job_id[7:]]
        v2._assert_raw_available(store, setup["rev_a"], setup["blocks"])
    finally:
        store.close()


def test_owned_overflow_recovery_reuses_complete_replacement(
        tmp_path, server):
    """An already COMPLETE replacement is verified and reused, never redispatched."""
    setup = _original_owned(tmp_path, server, "m_eor_reuse")
    store = setup["store"]
    try:
        _builder80, _built2, plan2 = _replacement_plans(setup)
        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")
        rendered_repl = _rendered(
            setup["rev_a"].source.title, setup["target1"].heading_path,
            setup["short_ctx"], setup["target1"].text)
        direct_repl = nt.count(definition, runtime, rendered_repl)

        first = _recovery_entry(setup, definition=definition, runtime=runtime)
        assert first.count == direct_repl
        assert setup["srv"].count("/v1/responses") == 2

        # Re-enter with the same store root: the live render still
        # overflows on the unchanged original, but the already
        # COMPLETE replacement is verified and reused through the
        # fixed existing-COMPLETE path with no second dispatch.
        second = _recovery_entry(setup, definition=definition, runtime=runtime)
        assert second == first
        assert setup["srv"].count("/v1/responses") == 2

        # The replacement journal is the distinct verified COMPLETE
        # job, unchanged by the reuse.
        handle = jobs.AnnotationJournal(
            setup["journal_root"]).verify_complete(plan2.plan_bytes)
        with handle:
            envelope, _ = handle.read()
        assert (envelope["events"][-1]["state"]["status"] == "COMPLETE")
        assert len(envelope["outputs"]) == 1
        v2._assert_raw_available(store, setup["rev_a"], setup["blocks"])
    finally:
        store.close()
