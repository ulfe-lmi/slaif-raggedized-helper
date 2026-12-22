"""Owned v3 section-bound bounded enriched overflow witness.

The separately named v3 section-bound overflow proof completed from
PAR-011-ENRICHED-OVERFLOW-PRODUCER-A (order PAR-011-ENRICHED-SECTION-
OVERFLOW-WITNESS-A), composed over the genuine oversized-parent
section fixture and the fixed overflow owner-request path: owned
manifest -> OriginalStore -> real structured text extraction -> the
genuine admitted oversized Markdown original (the actual whole-parent
structural overflow selects the section_plus_references construction
on the real unchanged navigator) -> the actual admitted section
request and job codec (the exact declared v3 mode, source
revision/extraction, validated view, generation, template, policy and
runtime) -> the real AnnotationJournal (the caller's owned context)
-> the pinned gateway envelope on owned 127.0.0.1 loopback HTTP ->
the exact context result validator -> the accepted codec's canonical
typed member on the job-specific immutable derived store -> the
durable locator attach -> the terminal COMPLETE -> the fixed
owner-counted render on the same accepted owner -> the fixed bounded
owner-request overflow route.

Acceptance coverage:

- the reused genuine oversized-parent section fixture and the actual
  admitted section request and job codec: the initial accepted output
  is genuinely v3 and belongs to the supported section_plus_references
  view (the exact declared mode, source revision/extraction, section
  view identity, section generation fingerprint and validated
  support), and the initial over-budget counted enriched
  representation is established from its durable original evidence on
  the approved cached native fixture (the exact verified count above
  the applicable budget, the budget limit, the rendered byte digest
  and the exact accepted-member digest);
- the fixed owner-request overflow route (the trusted
  enriched_embedding_batch_plan.OwnerRequest over the same admitted
  section owner) selects one successful admitted smaller output cap
  (the fixed bounded rule: exactly one half of the admitted cap,
  floored at the bounded minimum of 1), producing a distinct genuine
  section job in the same trusted journal root that retains the
  section view/input, source, target, template, current policy and
  runtime; the exact expected smaller-cap plan is independently
  re-derived through the existing build_section_job_plan codec and
  verified against the selected owner request and its COMPLETE
  durable output;
- the final representation fits the same measured budget (the exact
  independently rebuilt rendered text's direct native count under the
  applicable budget, re-read through the genuine section
  COMPLETE-only path with its bounded verified owner observation) and
  preserves exact original evidence (the original accepted envelope,
  accepted output and member bytes equal to the exact saved values
  and the original extraction/source bytes read back intact), with the
  bounded call accounting (the original cap-160 dispatch then the
  replacement cap-80 dispatch, the configured identity preserved) and
  the ordinary-fit reuse through the genuine section path (an
  already-fitting original keeps its established counted result and
  its same request with no replacement journal and no new transport,
  and the already COMPLETE replacement is verified and reused with no
  second dispatch).

All synthetic and offline: owned 127.0.0.1 loopback with controlled
generator responses, the approved cached native tokenizer fixture, no
external network, product services, real keys, GPU or model
downloads.  DHA NONE.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))
from test_native_tokenizers import make_native  # noqa: E402

import test_contextualization_section_owned_worker as sec  # noqa: E402
from test_contextualization_section_request import block_by_prefix  # noqa: E402
from test_parent_request_seam_composition import make_generator  # noqa: E402
from slaif_raggedized_helper import context_artifacts as ca  # noqa: E402
from slaif_raggedized_helper import context_generation as cg  # noqa: E402
from slaif_raggedized_helper import context_job_plan as cjp  # noqa: E402
from slaif_raggedized_helper import derived_store, jobs  # noqa: E402
from slaif_raggedized_helper import enriched_embedding_batch_plan as ebp  # noqa: E402
from slaif_raggedized_helper import enriched_overflow_recovery as eor  # noqa: E402
from slaif_raggedized_helper import enriched_retrieval as er  # noqa: E402
from slaif_raggedized_helper import native_tokenizers as nt  # noqa: E402
from slaif_raggedized_helper import retrieval_representation as rr  # noqa: E402

# The fixed applicable bounded token budget of the witness: the
# section world's exact rendered text measures 80 native tokens with
# the sixty-word grounded context and 21 with the one-word
# replacement context on the approved cached fixture, so 50 admits
# the replacement and overflows the original.
BUDGET = rr.EnrichedPolicy(max_tokens=50)
# The default admitted output cap (context_generation default).
ORIGINAL_CAP = 160
# The fixed bounded rule applied to the default admitted cap.
REPLACEMENT_CAP = 80


def _rendered(setup, ctx):
    """The exact Architecture 11.1 render order (donor seam formula)."""
    parts = [
        setup["rev_a"].source.title,
        *setup["target"].heading_path,
        ctx,
        setup["target"].text,
    ]
    return "\n\n".join([x for x in parts[:-1] if x] + [parts[-1]])


def _journal_dirs(journal_root):
    root = Path(journal_root) / jobs.JOURNAL_DIR
    if not root.is_dir():
        return []
    return sorted(entry.name for entry in root.iterdir())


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


def _section_owned(tmp_path, server, item_prefix, *, original_uses_short=False):
    """The genuine admitted v3 section world plus its loopback wiring.

    The controlled generator response is bound to the request's exact
    ``max_output_tokens``: the admitted original job's cap receives
    the witness context for that cap, and the bounded replacement's
    constrained generation receives the one-word context, so the
    original accepted description and the replacement's accepted
    description are distinct controlled responses on the same owned
    server.
    """
    (store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry) = sec._journey(tmp_path)
    blocks, note, target, builder, adapted = sec._section_request(registry, rev_a, struct_a)
    warm_decl = block_by_prefix(blocks, '<a id="warmup">')
    # The grounded controlled contexts: the first sixty words of the
    # admitted Calibration section's own sentence block (the exposed
    # section view) and its first word.
    calib = block_by_prefix(blocks, "calib0000")
    long_ctx = " ".join(calib.text.split()[:60])
    short_ctx = " ".join(calib.text.split()[:1])
    original_cap = builder._sampling.max_output_tokens
    assert original_cap == ORIGINAL_CAP

    def scenario(h, record):
        body = json.loads(record.body)
        cap = body["max_output_tokens"]
        if cap == original_cap:
            ctx = short_ctx if original_uses_short else long_ctx
        else:
            ctx = short_ctx
        annotation = sec._annotation_json(ctx, [note.block_id, warm_decl.block_id])
        h._send_json(
            200,
            {
                "id": "resp_sec_eor",
                "object": "response",
                "created_at": 123,
                "status": "completed",
                "model": sec.MODEL_ROUTE.name,
                "output": [sec._message_item(item_prefix, annotation)],
                "usage": {"input_tokens": 111, "output_tokens": 6},
            },
        )

    srv = server(scenario)
    generator, _ = make_generator(srv.url)
    plan = cjp.build_section_job_plan(
        adapted, target, template_id=sec.TEMPLATE_ID, policy=sec.POLICY
    )
    journal_root = sec._journal_root(tmp_path, "journal-section-overflow")
    store_root = sec._store_root(tmp_path, "store-section-overflow")
    store_pub = derived_store.Store(store_root)
    try:
        with sec._dispatch(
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
            accepted = outcome.accepted
            assert accepted is not None
            with outcome.publish(store_pub):
                pass
    finally:
        store_pub.close()
    assert srv.count("/v1/responses") == 1
    return dict(
        store_a=store_a,
        store_b=store_b,
        srv=srv,
        generator=generator,
        builder=builder,
        plan=plan,
        accepted=accepted,
        journal_root=journal_root,
        store_root=store_root,
        rev_a=rev_a,
        registry=registry,
        blocks=blocks,
        note=note,
        warm_decl=warm_decl,
        target=target,
        adapted=adapted,
        long_ctx=long_ctx,
        short_ctx=short_ctx,
    )


def _owner_request(setup, *, policy_observation=None):
    store = derived_store.Store(setup["store_root"])
    request = ebp.OwnerRequest(
        setup["journal_root"],
        setup["plan"].plan_bytes,
        setup["builder"],
        original=setup["rev_a"],
        registry=setup["registry"],
        approved_blocks=setup["blocks"],
        target=setup["target"],
        grants=sec.GRANTS_OK,
        restrictions=None,
        template_id=sec.TEMPLATE_ID,
        policy=sec.POLICY,
        runtime=None,
        policy_observation=policy_observation,
        store=store,
    )
    return request, store


def _entry(setup, request, store, *, definition, runtime):
    try:
        return eor._owned_enriched_overflow_recovery_owner_request(
            request, setup["generator"], definition, runtime, BUDGET
        )
    finally:
        store.close()


def _replacement_plan(setup):
    """The test's independent reconstruction of the fixed-rule replacement."""
    sampling = cg.Sampling(temperature=0.2, top_p=0.9, max_output_tokens=REPLACEMENT_CAP)
    builder80 = cg.ParentRequestBuilder(
        setup["registry"],
        grants=sec.GRANTS_OK,
        restrictions=None,
        model=sec.MODEL_ROUTE,
        template_id=sec.TEMPLATE_ID,
        instruction=sec.INSTRUCTION,
        sampling=sampling,
        deadline_seconds=30.0,
    )
    built2 = builder80.build_adapted_request(
        setup["rev_a"],
        setup["rev_a"].revision_id,
        setup["target"].extraction_id,
        setup["blocks"],
        setup["target"],
    )
    assert isinstance(built2, cg.SectionAnnotationRequest)
    plan2 = cjp.build_section_job_plan(
        built2,
        setup["target"],
        template_id=sec.TEMPLATE_ID,
        policy=sec.POLICY,
        runtime=None,
    )
    return builder80, built2, plan2


def test_section_overflow_owner_request_replaces_with_bounded_fit(tmp_path, server):
    """One bounded original-preserving section replacement with a verified fit."""
    setup = _section_owned(tmp_path, server, "m_sec_fit")
    store_a, store_b = setup["store_a"], setup["store_b"]
    rev_a, blocks, note, target = (
        setup["rev_a"],
        setup["blocks"],
        setup["note"],
        setup["target"],
    )
    plan, adapted = setup["plan"], setup["adapted"]
    try:
        # The initial accepted output is genuinely the admitted v3
        # section_plus_references construction.
        assert isinstance(adapted, cg.SectionAnnotationRequest)
        accepted = setup["accepted"]
        assert accepted.context == setup["long_ctx"]
        assert accepted.support_block_ids == (
            note.block_id,
            setup["warm_decl"].block_id,
        )
        assert accepted.request_id == adapted.request.request_id
        assert accepted.target_chunk_id == target.chunk_id
        assert accepted.generation_fingerprint == adapted.generation_fingerprint
        assert accepted.original_view_fingerprint == adapted.section.fingerprint
        persisted = sec._read_journal(setup["journal_root"], plan.plan_bytes)["plan"]
        assert persisted["format"] == jobs.SECTION_PLAN_FORMAT
        assert persisted["mode"] == jobs.SECTION_PLAN_MODE
        assert persisted["section_view_fingerprint"] == adapted.section.fingerprint
        assert persisted["revision_id"] == rev_a.revision_id
        assert persisted["extraction_id"] == target.extraction_id
        assert jobs.section_plan_generation_fingerprints(persisted) == (
            adapted.generation_fingerprint,
        )

        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")
        # The direct native counts of the exact rendered texts (the
        # independent fit oracle, measured live on the cached fixture).
        rendered_orig = _rendered(setup, setup["long_ctx"])
        rendered_repl = _rendered(setup, setup["short_ctx"])
        direct_orig = nt.count(definition, runtime, rendered_orig)
        direct_repl = nt.count(definition, runtime, rendered_repl)
        assert direct_orig.count > BUDGET.max_tokens >= direct_repl.count
        before_envelope, before_output, before_bytes = _durable_evidence(
            setup["journal_root"], plan.plan_bytes, setup["store_root"]
        )

        # The initial over-budget counted enriched representation from
        # its durable original evidence on the approved native fixture.
        store = derived_store.Store(setup["store_root"])
        try:
            with pytest.raises(
                rr._EnrichedTokenOverflowError,
                match="^enriched representation refused$",
            ) as initial:
                er._owned_enriched_render(
                    setup["journal_root"],
                    plan.plan_bytes,
                    setup["builder"],
                    original=rev_a,
                    registry=setup["registry"],
                    approved_blocks=blocks,
                    target=target,
                    grants=sec.GRANTS_OK,
                    restrictions=None,
                    template_id=sec.TEMPLATE_ID,
                    policy=sec.POLICY,
                    store=store,
                    definition=definition,
                    native_runtime=runtime,
                    runtime=None,
                    enriched_policy=BUDGET,
                )
        finally:
            store.close()
        evidence = initial.value.evidence
        assert (evidence.count, evidence.limit) == (
            direct_orig.count,
            BUDGET.max_tokens,
        )
        assert evidence.annotation_digest == hashlib.sha256(before_bytes).hexdigest()
        assert (
            evidence.revision_id,
            evidence.extraction_id,
            evidence.chunk_id,
        ) == (rev_a.revision_id, target.extraction_id, target.chunk_id)
        assert evidence.rendered_sha256 == hashlib.sha256(rendered_orig.encode("utf-8")).hexdigest()

        # The test's independent reconstruction of the fixed-rule
        # replacement: the distinct genuine section job.
        _builder80, built2, plan2 = _replacement_plan(setup)
        assert plan2.plan_bytes != plan.plan_bytes
        assert jobs.make_section_spec(plan2.plan_bytes).job_id != (
            jobs.make_section_spec(plan.plan_bytes).job_id
        )

        observations = []

        def observe():
            observations.append(sec.POLICY)
            return sec.POLICY

        request, store = _owner_request(setup, policy_observation=observe)
        selected = _entry(setup, request, store, definition=definition, runtime=runtime)

        # The selected owner request: the exact replacement builder
        # and plan, every other established field the same object.
        assert selected is not request
        assert selected.plan_bytes == plan2.plan_bytes
        assert jobs.make_section_spec(selected.plan_bytes).job_id == (
            jobs.make_section_spec(plan2.plan_bytes).job_id
        )
        assert selected.builder._sampling.max_output_tokens == REPLACEMENT_CAP
        assert selected.builder._sampling.temperature == 0.2
        assert selected.builder._sampling.top_p == 0.9
        assert selected.builder._model == sec.MODEL_ROUTE
        assert selected.builder._template_id == sec.TEMPLATE_ID
        assert selected.builder._instruction == sec.INSTRUCTION
        assert selected.builder._registry is setup["registry"]
        assert selected.builder._grants is sec.GRANTS_OK
        assert selected.builder._restrictions is None
        assert selected.builder._deadline_seconds == 30.0
        assert selected.original is rev_a
        assert selected.registry is setup["registry"]
        assert selected.approved_blocks is blocks
        assert selected.target is target
        assert selected.grants is sec.GRANTS_OK
        assert selected.restrictions is None
        assert selected.template_id == sec.TEMPLATE_ID
        assert selected.policy == sec.POLICY
        assert selected.runtime is None
        assert selected.store is request.store

        # The distinct complete replacement job in the same trusted
        # root: the journal record the module created is the
        # independently rebuilt cap-80 plan's job, verified COMPLETE
        # with its own published member.
        after_envelope, after_output, data2 = _durable_evidence(
            setup["journal_root"], plan2.plan_bytes, setup["store_root"]
        )
        assert after_envelope["events"][-1]["state"]["status"] == "COMPLETE"
        assert after_output.ref != before_output.ref
        assert data2 != before_bytes
        # The replacement's accepted record is the genuine section
        # view evidence: the same original view, support and target,
        # the shorter grounded context and the replacement
        # generation identity.
        accepted2 = ca.decode_accepted(data2)
        assert accepted2.original_view_fingerprint == adapted.section.fingerprint
        assert accepted2.support_block_ids == (
            note.block_id,
            setup["warm_decl"].block_id,
        )
        assert accepted2.context == setup["short_ctx"]
        assert accepted2.target_chunk_id == target.chunk_id
        assert accepted2.generation_fingerprint == built2.generation_fingerprint
        # The persisted replacement plan retains the section
        # view/input, source, target, template and current policy,
        # with the smaller cap and the absent runtime.
        persisted2 = sec._read_journal(setup["journal_root"], plan2.plan_bytes)["plan"]
        assert persisted2["section_view_fingerprint"] == adapted.section.fingerprint
        assert persisted2["revision_id"] == rev_a.revision_id
        assert persisted2["extraction_id"] == target.extraction_id
        assert persisted2["template_id"] == sec.TEMPLATE_ID
        assert persisted2["policy"] == sec.POLICY
        assert persisted2["max_output_tokens"] == REPLACEMENT_CAP
        assert persisted2["runtime"] is None
        assert (
            jobs.make_section_spec(plan2.plan_bytes).job_id
            == after_envelope["events"][-1]["state"]["job_id"]
        )
        assert _journal_dirs(setup["journal_root"]) == sorted(
            [
                jobs.make_section_spec(plan.plan_bytes).job_id[7:],
                jobs.make_section_spec(plan2.plan_bytes).job_id[7:],
            ]
        )

        # The bounded call accounting: the original (160) then the
        # replacement (80), the configured identity preserved.
        assert setup["srv"].count("/v1/responses") == 2
        bodies = [
            json.loads(record.body)
            for record in setup["srv"].requests
            if record.path == "/v1/responses"
        ]
        assert [body["max_output_tokens"] for body in bodies] == [
            ORIGINAL_CAP,
            REPLACEMENT_CAP,
        ]
        for field in (
            "model",
            "input",
            "instructions",
            "temperature",
            "top_p",
            "text",
        ):
            assert bodies[0][field] == bodies[1][field]

        # The final representation fits the same measured budget:
        # re-read through the genuine section COMPLETE-only path with
        # its bounded verified owner observation, and counted
        # independently on the exact rebuilt rendered text.
        store_read = derived_store.Store(setup["store_root"])
        try:
            fit, observation = er._owned_enriched_text_complete(
                setup["journal_root"],
                selected.plan_bytes,
                selected.builder,
                original=rev_a,
                registry=setup["registry"],
                approved_blocks=blocks,
                target=target,
                grants=sec.GRANTS_OK,
                restrictions=None,
                template_id=sec.TEMPLATE_ID,
                policy=sec.POLICY,
                store=store_read,
                runtime=None,
                enriched_policy=BUDGET,
            )
        finally:
            store_read.close()
        assert fit.text == rendered_repl
        assert fit.rendered_sha256 == hashlib.sha256(rendered_repl.encode("utf-8")).hexdigest()
        assert fit.annotation_digest == hashlib.sha256(data2).hexdigest()
        assert fit.representation_id is not None
        assert observation.job_id == jobs.make_section_spec(plan2.plan_bytes).job_id
        assert observation.plan_sha256 == hashlib.sha256(plan2.plan_bytes).hexdigest()
        assert 0 < direct_repl.count <= BUDGET.max_tokens

        # Original durable evidence unchanged (byte parity and ref).
        after_orig_envelope, after_orig_output, after_orig_bytes = _durable_evidence(
            setup["journal_root"], plan.plan_bytes, setup["store_root"]
        )
        assert (after_orig_envelope, after_orig_output, after_orig_bytes) == (
            before_envelope,
            before_output,
            before_bytes,
        )
        sec._assert_raw_available(store_a, rev_a, blocks)

        # The bounded current-policy observation was fresh and
        # matching at the four established dispatch epochs (original
        # COMPLETE reopen, bounded pre-dispatch, bounded pre-publish,
        # replacement COMPLETE-only counted gate).
        assert len(observations) == 4
        assert all(observed == sec.POLICY for observed in observations)

        # Ordinary-fit reuse through the genuine section path: the
        # live original render still overflows, but the already
        # COMPLETE replacement is verified and reused with no second
        # dispatch.
        request2, store2 = _owner_request(setup, policy_observation=observe)
        selected2 = _entry(setup, request2, store2, definition=definition, runtime=runtime)
        assert selected2 is not request2
        assert selected2.plan_bytes == selected.plan_bytes
        assert selected2.store is request2.store
        assert setup["srv"].count("/v1/responses") == 2
        # Two further fresh observations: the original COMPLETE
        # reopen and the replacement COMPLETE-only counted gate.
        assert len(observations) == 6
        sec._assert_raw_available(store_a, rev_a, blocks)
    finally:
        store_a.close()
        store_b.close()


def test_section_overflow_owner_request_keeps_ordinary_success(tmp_path, server):
    """A count within the applicable budget keeps the established section result."""
    setup = _section_owned(tmp_path, server, "m_sec_ok", original_uses_short=True)
    store_a, store_b = setup["store_a"], setup["store_b"]
    rev_a, blocks, target = setup["rev_a"], setup["blocks"], setup["target"]
    plan = setup["plan"]
    try:
        # The accepted v3 section evidence carries the fitting context.
        assert setup["accepted"].context == setup["short_ctx"]
        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")
        rendered = _rendered(setup, setup["short_ctx"])
        direct = nt.count(definition, runtime, rendered)

        observations = []

        def observe():
            observations.append(sec.POLICY)
            return sec.POLICY

        request, store = _owner_request(setup, policy_observation=observe)
        selected = _entry(setup, request, store, definition=definition, runtime=runtime)

        # The ordinary success keeps its established counted result
        # and its same request: no replacement journal, no new
        # transport, one fresh observation at the fitted reopen.
        assert selected is request
        assert setup["srv"].count("/v1/responses") == 1
        assert _journal_dirs(setup["journal_root"]) == [
            jobs.make_section_spec(plan.plan_bytes).job_id[7:]
        ]
        assert len(observations) == 1

        # The established counted result on the genuine section path:
        # the exact rendered text under the same measured budget.
        store_read = derived_store.Store(setup["store_root"])
        try:
            value = er._owned_enriched_render(
                setup["journal_root"],
                plan.plan_bytes,
                setup["builder"],
                original=rev_a,
                registry=setup["registry"],
                approved_blocks=blocks,
                target=target,
                grants=sec.GRANTS_OK,
                restrictions=None,
                template_id=sec.TEMPLATE_ID,
                policy=sec.POLICY,
                store=store_read,
                definition=definition,
                native_runtime=runtime,
                runtime=None,
                enriched_policy=BUDGET,
            )
        finally:
            store_read.close()
        assert value.policy == BUDGET
        assert value.text == rendered
        assert value.count == direct
        assert 0 < direct.count <= BUDGET.max_tokens
        assert value.variant == "enriched"
        assert value.provenance == rr.ENRICHMENT_PROVENANCE
        sec._assert_raw_available(store_a, rev_a, blocks)
    finally:
        store_a.close()
        store_b.close()
