"""Bounded original-preserving enriched token-overflow recovery.

Order PAR-011-ENRICHED-OVERFLOW-RECOVERY-A.  One bounded,
original-preserving replacement attempt composed after a fresh genuine
token-overflow observation from the actual accepted owner.

The entry starts with the actual fixed owner-counted render on the
exact accepted target, authoritative original and trusted builder
(``enriched_retrieval._owned_enriched_render``).  Ordinary success keeps
its established result, and every failure other than the private typed
over-budget refusal from that live path retains its own refusal
behavior: ordinary invalid, stale, unauthorized, count-worker, closure
and transport failures propagate unchanged.  No caller-supplied typed
evidence, detached accepted record, arbitrary replacement plan or
alternate source supplies authority; the only selection for recovery is
the live ``retrieval_representation._EnrichedTokenOverflowError`` from
that render, and the typed value itself carries no authority - every
step below re-derives its evidence through the actual owner, builder,
codec and count paths.

When that typed refusal is observed, the fixed bounded rule over the
trusted builder's admitted sampling cap selects one strictly smaller
bounded trusted output cap (exactly one half, floored at the bounded
minimum of 1; it closes when no strictly smaller bounded cap exists)
and the replacement is rebuilt through the existing trusted builder and
the actual job-plan codec - the supplied plan's exact wire format
selecting the established whole-parent or admitted section route -
keeping the original revision, extraction, target and bytes, source
view, authorized support and scope, configured adapter/model, template,
instruction, policy, runtime and preparation purpose.  The cap is
bound in the generation identity, so the replacement carries a distinct
exact plan and job identity in the same trusted journal root, verified
before any dispatch.

A brief established journal own/read/current-state check on the
exact distinct job (through the normal ownership context, with the
ordinary safe journal errors keeping their existing classifications
and the handle released cleanly on every path) decides the fixed
route: a proven fresh PENDING is handed to the one fresh dispatch on
that distinct job through the actual owner lifecycle
(``context_worker.owned_annotation_attempt``), which rechecks PENDING
under its own lease, retaining the caller's current runtime
declaration; the bounded current-policy observation is fresh and
matching immediately before the fresh dispatch and before publishing
the replacement.  A known REJECTED or retained RUNNING (in-flight or
terminal non-accepted) state is not selected: after the check's clean
close the recorded original typed refusal is retained, with no
dispatch.  A verified COMPLETE - proven existing, or newly accepted
by the one fresh dispatch - proceeds without any further dispatch to
the fresh exact fitted render under the same applicable budget
through the fixed existing-COMPLETE verification path
(``context_worker._owned_source_handoff_complete`` composed with the
shared ``enriched_retrieval._owned_enriched_components`` scope and
the same ``retrieval_representation._build_enriched`` count as the
counted adapter): the journal is never initialized or modified, the
durable acceptance is verified inside one live owner scope before
the exact native count and the enriched selection; every other fault
keeps its ordinary boundary.  The replacement needs its own
successful durable acceptance (published only through its actual
owner's bounded publish closure) and then that fitted render.  A bounded rejection or a continuing
overflow retains the recorded outcome (the original typed refusal
with its bounded evidence); an ambiguous or failed attempt follows
the existing failure/recovery boundaries with no automatic redispatch
and no selection of unverified output.  There is no original span
trimming, no mutation of the first accepted member and no published
snapshot/pointer operation: the original accepted artifact and the
original source bytes remain intact and readable on every branch.

A second private entry
(``_owned_enriched_overflow_recovery_owner_request``) takes one exact
existing ``enriched_embedding_batch_plan.OwnerRequest`` - the
admitted source's trusted owner declaration - plus the generator
adapter, tokenizer definition, native runtime and enriched policy,
runs the same bounded overflow operation on the request's established
fields (the same actual fixed owner-counted render, the same fixed
rule, dispatch and COMPLETE-only counted gate, the same established
refusals) and returns the selected source's request: the ordinary
fitted input returns that same request, and a successful replacement
uses the established ``dataclasses.replace`` to change just
``plan_bytes`` and ``builder`` to the exact replacement builder and
plan selected by that single owned operation, with original, target,
reader, current policy, runtime, provenance and store intact.  The
request confers no authority: a consuming planner re-opens the
selected owner on the existing current-owner route, where the current
policy and runtime verification stay.

All evidence in this lane is synthetic and offline: owned 127.0.0.1
loopback with a controlled generator response, approved cached native
tokenizer fixture, no external model, real corpus, app entry,
canonical change, hardware qualification or representative claim.
DHA NONE.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, replace

from . import context_generation as cg
from . import context_job_plan
from . import context_worker as cw
from . import enriched_embedding_batch_plan as ebp
from . import enriched_retrieval as er
from . import jobs
from . import retrieval_representation as rr

__all__ = ["owned_enriched_overflow_recovery"]

# The bounded minimum sampling cap (context_generation.Sampling and
# jobs' plan validation both bound the cap at 1..ANNOTATION_OUTPUT_CAP_TOKENS).
_MIN_BOUNDED_CAP = 1


@dataclass(frozen=True)
class _ReplacementOwner:
    """The exact replacement owner of one successful replacement.

    The exact admitted replacement plan bytes and the exact
    replacement builder selected by the single owned operation in
    the same trusted journal root.  A private in-process carrier
    only: the owner route that selected it is the only annotation
    authority, and a consumer re-verifies it through the live owner
    path.
    """

    plan_bytes: bytes
    builder: cg.ParentRequestBuilder


def _replacement_cap(admitted_cap: int):
    """The fixed bounded rule for one strictly smaller trusted cap.

    Exactly one half of the admitted cap, floored at the bounded
    minimum of 1.  When the admitted cap is already the minimum, no
    strictly smaller bounded cap exists and the rule closes (None).
    """
    if admitted_cap <= _MIN_BOUNDED_CAP:
        return None
    return max(_MIN_BOUNDED_CAP, admitted_cap // 2)


def _observe_policy(policy: str, policy_observation: object) -> None:
    """The bounded current-policy observation at a dispatch epoch.

    The caller's current-policy observation (or the declared policy
    when no observation is supplied) must return a fresh value that
    still matches the bound plan's declared policy; a changed current
    policy follows the existing no-retry refusal classification.
    """
    value = policy if policy_observation is None else policy_observation()
    if type(value) is not str or value != policy:
        raise cw.ContextWorkerError("retry")


def _rebuild_replacement(
    plan_bytes: bytes, builder: cg.ParentRequestBuilder, *,
    original, approved_blocks, target, replacement_cap: int,
    template_id: str, policy: str, runtime, purpose: str,
) -> tuple:
    """Rebuild one distinct bounded replacement plan through the
    existing trusted builder and the actual job-plan codec.

    The supplied plan's exact wire format selects the established
    whole-parent or admitted section route; everything the configured
    builder carries (registry, grants, restrictions, model/adapter,
    template, instruction, deadline, view budgets) is preserved, the
    admitted plan's preparation purpose and the caller's current
    runtime declaration are retained, and the only changed generation
    dependency is the strictly smaller bounded trusted output cap,
    which the generation identity - and therefore the plan and job
    identity - binds.  Returns the replacement builder and its
    distinct admitted plan.
    """
    replacement_builder = cg.ParentRequestBuilder(
        builder._registry,
        grants=builder._grants,
        restrictions=builder._restrictions,
        model=builder._model,
        template_id=builder._template_id,
        instruction=builder._instruction,
        sampling=replace(builder._sampling, max_output_tokens=replacement_cap),
        deadline_seconds=builder._deadline_seconds,
        max_parent_bytes=builder._max_parent_bytes,
        max_section_bytes=builder._max_section_bytes,
    )
    document = json.loads(plan_bytes)
    if document.get("format") == jobs.SECTION_PLAN_FORMAT:
        built = replacement_builder.build_adapted_request(
            original, original.revision_id, target.extraction_id,
            approved_blocks, target)
        plan = context_job_plan.build_section_job_plan(
            built, target, template_id=template_id, policy=policy,
            runtime=runtime, purpose=purpose)
    else:
        built = replacement_builder.build_request(
            original.revision_id, target.extraction_id,
            approved_blocks, target)
        plan = context_job_plan.build_job_plan(
            built, target, template_id=template_id, policy=policy,
            runtime=runtime, purpose=purpose)
    return replacement_builder, plan


def _owned_enriched_render_complete(
    journal_root, plan_bytes, builder, *,
    original, registry, approved_blocks, target,
    grants, restrictions, template_id, policy,
    store, definition, native_runtime,
    runtime=None, policy_observation=None, enriched_policy=None,
):
    """Count one owner-verified enriched representation, COMPLETE only.

    The fixed existing-COMPLETE verification path
    (``context_worker._owned_source_handoff_complete``) composed with
    the same shared original-owner context
    (``enriched_retrieval._owned_enriched_components``) and the same
    ``retrieval_representation._build_enriched`` count the counted
    adapter uses: the journal is never initialized or modified, the
    durable acceptance is verified inside one live owner scope
    before the exact native count and the enriched selection, and
    every state other than a verified COMPLETE refuses through the
    existing boundary before any render evidence is handed back.
    """
    handoff = cw._owned_source_handoff_complete(
        journal_root, plan_bytes, builder,
        original=original, registry=registry,
        approved_blocks=approved_blocks, target=target,
        grants=grants, restrictions=restrictions,
        template_id=template_id, policy=policy,
        runtime=runtime, policy_observation=policy_observation,
        store=store,
    )
    with er._owned_enriched_components(
        handoff, original=original,
        grants=grants, restrictions=restrictions
    ) as (components, _job_id):
        return rr._build_enriched(components, definition, native_runtime,
                                  enriched_policy)


def _owned_enriched_overflow_recovery_core(
    journal_root: object,
    plan_bytes: object,
    builder: object,
    generator: object,
    *,
    original: object,
    registry: object,
    approved_blocks: object,
    target: object,
    grants: object,
    restrictions: object,
    template_id: object,
    policy: object,
    store: object,
    definition: object,
    native_runtime: object,
    enriched_policy: object,
    runtime: object = None,
    policy_observation: object = None,
) -> tuple:
    """The fixed bounded overflow operation shared by the lane entries.

    The entry arguments are the actual fixed owner-counted render's
    (``enriched_retrieval._owned_enriched_render``) arguments -
    including the current runtime declaration and the bounded
    current-policy observation, retained at the bounded dispatch and
    the exact fitted re-open - plus the normal generator adapter the
    bounded dispatch needs.  Ordinary success keeps its established
    counted result; only the private typed over-budget refusal
    observed on that live path selects one bounded replacement attempt,
    and the counted replacement is returned only after its own current
    owner and exact fit are proven under the same applicable budget.
    The recorded outcome (the original typed refusal with its bounded
    evidence) is retained when the fixed rule closes, the replacement
    is rejected or still overflows, or the distinct job is already
    retained in a known non-accepted state (a known REJECTED or
    retained RUNNING state, decided by the brief durable state
    check); every other failure follows its existing refusal or
    failure boundary.  The replacement job keeps
    its own distinct journal identity in the same trusted root.  The
    original source bytes and the first accepted member are never
    trimmed, mutated or re-published on any branch.

    Returns the counted representation and, only for a successful
    replacement, the exact replacement owner
    (``_ReplacementOwner``): None on ordinary fit, where the
    established counted result is returned with its original owner,
    and the exact replacement builder and plan selected by that
    single owned operation otherwise.
    """
    # The actual fixed owner-counted render on the exact accepted
    # target, authoritative original and trusted builder.  Ordinary
    # success keeps its established result; only the private typed
    # over-budget refusal from that live path may select recovery, and
    # every other failure retains its own refusal behavior.  Python
    # clears the except target at the end of the clause, so the
    # recorded refusal is kept in a separate local for the bounded
    # outcome-retention branches below.
    recorded = None
    try:
        representation = er._owned_enriched_render(
            journal_root, plan_bytes, builder,
            original=original, registry=registry,
            approved_blocks=approved_blocks, target=target,
            grants=grants, restrictions=restrictions,
            template_id=template_id, policy=policy, store=store,
            definition=definition, native_runtime=native_runtime,
            enriched_policy=enriched_policy, runtime=runtime,
            policy_observation=policy_observation,
        )
    except rr._EnrichedTokenOverflowError as overflow:
        recorded = overflow
    if recorded is None:
        # Ordinary fitted input: the established counted result is
        # returned with no replacement selected.
        return representation, None

    # The fixed bounded rule over the trusted builder's admitted cap:
    # one strictly smaller bounded trusted output cap, or the rule
    # closes and the recorded outcome is retained.
    replacement_cap = _replacement_cap(builder._sampling.max_output_tokens)
    if replacement_cap is None:
        raise recorded

    # Rebuild through the existing trusted builder and the actual
    # job-plan codec: the same everything, the admitted plan's
    # preparation purpose and the caller's current runtime retained,
    # one strictly smaller bounded trusted output cap (a distinct
    # exact plan and job identity in the same trusted root).
    document = json.loads(plan_bytes)
    replacement_builder, plan = _rebuild_replacement(
        plan_bytes, builder,
        original=original, approved_blocks=approved_blocks,
        target=target, replacement_cap=replacement_cap,
        template_id=template_id, policy=policy, runtime=runtime,
        purpose=document.get("purpose", "prepare"),
    )
    if plan.plan_bytes == plan_bytes:
        # No distinct replacement identity can be established: the
        # recorded outcome is retained.
        raise recorded

    # The brief established journal own/read/current-state check on
    # the exact distinct replacement job, through the normal
    # ownership context: the ordinary safe journal errors keep their
    # existing classifications and the handle releases cleanly on
    # every path.  A verified COMPLETE proceeds directly to the
    # actual counted owner reopen with no dispatch; a proven fresh
    # PENDING is handed to the one fresh dispatch, which rechecks
    # PENDING under its own lease; every other or uncertain state
    # refuses.
    try:
        handle = jobs.AnnotationJournal(journal_root).own(plan.plan_bytes)
    except jobs.JobError:
        raise cw.ContextWorkerError("plan") from None
    with handle:
        try:
            envelope, _revision = handle.read()
        except jobs.JobError as error:
            raise cw.ContextWorkerError("journal") from error
        current = envelope["events"][-1]["state"]
        if (
            len(envelope["events"]) == 1
            and current["status"] == "PENDING"
            and current["attempt_id"] is None
        ):
            state = "fresh-pending"
        elif current["status"] == "COMPLETE":
            state = "complete"
        else:
            # A known in-flight (retained RUNNING) or terminal
            # non-accepted (REJECTED) state.
            state = "retained"
    if state == "retained":
        # The brief durable state check already knows the state: a
        # known REJECTED or retained RUNNING replacement cannot be
        # selected.  After the handle's clean close the recorded
        # original typed refusal is retained, with no dispatch and no
        # automatic redispatch and no selection of unverified output.
        raise recorded
    if state == "fresh-pending":
        # The bounded current-policy observation, fresh and matching,
        # immediately before the one fresh dispatch: the declared
        # policy must still be current (the existing no-retry
        # classification).
        _observe_policy(policy, policy_observation)
        # The one fresh dispatch on the distinct job through the
        # actual owner lifecycle, retaining the current runtime
        # declaration; the worker rechecks PENDING under its own
        # lease before any claim.
        with cw.owned_annotation_attempt(
            journal_root, plan.plan_bytes, replacement_builder,
            generator,
            original=original, registry=registry,
            approved_blocks=approved_blocks, target=target,
            grants=grants, restrictions=restrictions,
            template_id=template_id, policy=policy, runtime=runtime,
        ) as outcome:
            if outcome.status == "RUNNING" and outcome.accepted is not None:
                # The bounded current-policy observation, fresh and
                # matching, immediately before publishing the
                # replacement; the accepted output is published only
                # through its actual owner's bounded publish closure.
                _observe_policy(policy, policy_observation)
                with outcome.publish(store):
                    pass
            else:
                # A rejected, failed or ambiguous replacement cannot be
                # selected: the recorded outcome is retained, with no
                # automatic redispatch and no selection of unverified
                # output.
                raise recorded

    # The final counted COMPLETE-only gate under the same applicable
    # budget, for the proven existing COMPLETE or the newly accepted
    # COMPLETE from the fresh dispatch just above: the fixed
    # existing-COMPLETE verification path verifies the durable
    # acceptance inside one live owner scope before the exact native
    # count and the enriched selection, with no dispatch.
    try:
        representation = _owned_enriched_render_complete(
            journal_root, plan.plan_bytes, replacement_builder,
            original=original, registry=registry,
            approved_blocks=approved_blocks, target=target,
            grants=grants, restrictions=restrictions,
            template_id=template_id, policy=policy, store=store,
            definition=definition, native_runtime=native_runtime,
            enriched_policy=enriched_policy, runtime=runtime,
            policy_observation=policy_observation,
        )
    except rr._EnrichedTokenOverflowError:
        # A continuing overflow retains the recorded outcome and the
        # original-only or explicit re-chunk disposition.
        raise recorded
    # The successful replacement: the counted representation with the
    # exact replacement owner selected by that single owned operation.
    return representation, _ReplacementOwner(
        plan.plan_bytes, replacement_builder)


def owned_enriched_overflow_recovery(
    journal_root: object,
    plan_bytes: object,
    builder: object,
    generator: object,
    *,
    original: object,
    registry: object,
    approved_blocks: object,
    target: object,
    grants: object,
    restrictions: object,
    template_id: object,
    policy: object,
    store: object,
    definition: object,
    native_runtime: object,
    enriched_policy: object,
    runtime: object = None,
    policy_observation: object = None,
):
    """One bounded, original-preserving replacement attempt.

    The entry arguments are the actual fixed owner-counted render's
    (``enriched_retrieval._owned_enriched_render``) arguments -
    including the current runtime declaration and the bounded
    current-policy observation, retained at the bounded dispatch and
    the exact fitted re-open - plus the normal generator adapter the
    bounded dispatch needs.  Ordinary success returns the established
    counted result; only the private typed over-budget refusal
    observed on that live path selects one bounded replacement attempt,
    and the counted replacement is returned only after its own current
    owner and exact fit are proven under the same applicable budget.
    The recorded outcome (the original typed refusal with its bounded
    evidence) is retained when the fixed rule closes, the replacement
    is rejected or still overflows, or the distinct job is already
    retained in a known non-accepted state (a known REJECTED or
    retained RUNNING state, decided by the brief durable state
    check); every other failure follows its existing refusal or
    failure boundary.  The replacement job keeps
    its own distinct journal identity in the same trusted root.  The
    original source bytes and the first accepted member are never
    trimmed, mutated or re-published on any branch.
    """
    representation, _ = _owned_enriched_overflow_recovery_core(
        journal_root, plan_bytes, builder, generator,
        original=original, registry=registry,
        approved_blocks=approved_blocks, target=target,
        grants=grants, restrictions=restrictions,
        template_id=template_id, policy=policy, store=store,
        definition=definition, native_runtime=native_runtime,
        enriched_policy=enriched_policy, runtime=runtime,
        policy_observation=policy_observation,
    )
    return representation


def _owned_enriched_overflow_recovery_owner_request(
    request: ebp.OwnerRequest,
    generator: object,
    definition: object,
    native_runtime: object,
    enriched_policy: object,
) -> ebp.OwnerRequest:
    """The trusted owner request after the same bounded overflow operation.

    Takes one exact existing
    ``enriched_embedding_batch_plan.OwnerRequest`` - the admitted
    source's trusted owner declaration - plus the normal generator
    adapter, the tokenizer definition, the native runtime and the
    applicable enriched policy, and runs the shared bounded overflow
    operation (``_owned_enriched_overflow_recovery_core``: the same
    actual fixed owner-counted render, the same fixed rule, dispatch
    and COMPLETE-only counted gate, and the same established
    refusals) on the request's established fields.  The ordinary
    fitted input returns that same request; a successful replacement
    uses the established ``dataclasses.replace`` to change just
    ``plan_bytes`` and ``builder`` to the exact replacement builder
    and plan selected by that single owned operation, with original,
    target, reader, current policy, runtime, provenance and store
    intact.  The returned request confers no authority of its own:
    the planner that consumes it independently re-opens the selected
    accepted owner on the existing current-owner route, where the
    current policy and runtime verification stay.  The exact
    existing OwnerRequest boundary is checked before any field is
    read: a nominal or wrong carrier is refused with the fixed
    content-free refusal before any attribute access or owner work.
    """
    if type(request) is not ebp.OwnerRequest:
        # The exact existing OwnerRequest boundary: a nominal or
        # wrong carrier supplies no admission authority and is
        # refused before any field is read or owner work begins.
        raise rr.RepresentationError("enriched representation refused")
    _representation, replacement = _owned_enriched_overflow_recovery_core(
        request.journal_root, request.plan_bytes, request.builder,
        generator,
        original=request.original, registry=request.registry,
        approved_blocks=request.approved_blocks, target=request.target,
        grants=request.grants, restrictions=request.restrictions,
        template_id=request.template_id, policy=request.policy,
        store=request.store, definition=definition,
        native_runtime=native_runtime, enriched_policy=enriched_policy,
        runtime=request.runtime,
        policy_observation=request.policy_observation,
    )
    if replacement is None:
        return request
    return replace(request, plan_bytes=replacement.plan_bytes,
                   builder=replacement.builder)
