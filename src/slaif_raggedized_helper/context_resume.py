"""One trusted whole-parent resume across the owned annotation job.

The 010 resume composition (ARCHITECTURE 10.1-10.3, 20.2, 21.1): the
shipped owned worker's exact pure pre-journal admission, the existing
durable journal owner, the worker's lower owner-side state checks, the
dispatch's bounded publish closure and the fresh-owner reuse/repair
entry are composed into one trusted whole-parent resume/reconcile
operation over one admitted plan.  This module adds no new digest
formula, scope rule, plan schema, journal state, route, CLI or profile
loader; it only composes the existing owned entries under the caller's
explicit bounded call allowance and the caller's single outer end.

Explicit section entry.  ``owned_section_annotation_resume`` is the
explicit one-target v3 section composition over this same shared
bounded orchestration and the exact owned section worker.  The
caller's explicit selection parses only the admitted v3 section wire
plan, and the existing whole-parent default parses only the v2 wire
plan and retains the v2 durable behavior, including refusing a v3
plan by default: there is no implicit mode selection inside one
entry.  A mismatched mode, plan, target or current scope,
policy/runtime declaration or nominal generator identity for the
section invocation is refused by the reused admissions before any
journal state is created or any generator is invoked: the nominal
generator identity is the dispatch entry's own gate, run at the
pre-journal admission position at either budget; the state
routing, the dispatch's bounded publication, the fresh-owner
reuse/repair entry, the single outer end, the fixed content-free
receipt and the interruption disciplines are exactly the shared ones.

Boundary.  Before any journal state is created or any generator is
invoked, the explicit call budget is validated (a non-integer, boolean,
negative or above-one allowance is the fixed ``budget`` refusal: the
composed operation performs at most one adapter invocation, so the
valid budgets are exactly zero and one), the caller's single outer end
is validated (a non-float, non-finite or non-positive monotonic
absolute float boundary is the fixed ``deadline`` refusal: the same
caller end the existing verified input/transport owners use, never an
epoch derived from adjustable wall time), and the caller's exact
current policy and runtime declarations are gated against the bound
plan with the existing typed no-retry refusal - including the
inspect-only path.  The resume then reuses
the shipped worker's exact pure pre-journal admission over the actual
plan, the configured builder and the currently supplied typed original
and scope, under the durable plan's own declarations (the lower reuse
entry's exact discipline), so the fixed worker identity/request/plan/
scope refusals run before the journal is opened.

Outer end.  The caller's single outer end (one monotonic absolute
float boundary) is observed - not extended, not refreshed - before
each local phase: the admission, the state
inspection, the attempt entry, the publication, the reuse/repair entry
and the final durable read.  When the expiry is observed, the fixed
``deadline`` refusal propagates with the last verified facts attached
as the partial receipt; no later phase starts, no generic fallback
replaces the stop, and nothing is retried.

State routing.  The caller's current declarations gate the bound
plan before the journal is opened (a changed current policy or
runtime keeps the lower worker's no-retry refusal: no dispatch, no
inspect, no journal state).  The resume then observes the exact
durable state through the existing journal owner (a fresh owner of
its own, closed before any lower entry runs) and routes on the
worker's own state shapes: a fresh
PENDING (one event, no attempt) with a one-call allowance reaches one
existing owned attempt through the worker's dispatch entry - whose
owner-side fresh-state check is the gate, so the resume's own
inspection never claims a dispatch - and a zero allowance is a valid
no-dispatch inspection.  A fresh PENDING with a zero allowance, a
non-fresh PENDING, a CLAIMED state, a RUNNING without a verified
locator, and every terminal non-accepted state (rejected, failed,
unknown completion) stay retained: the resume inspects and reports the
exact durable state with no attempt and no transport invocation.  A
COMPLETE state and a RUNNING state with exactly one verified locator
for the current attempt use the existing fresh-owner reuse and typed
repair entry, with the caller's current policy observation passed
through where the lower worker needs it; a changed current policy or
runtime declaration keeps the lower worker's no-retry refusal.  A
reuse, artifact or integrity refusal from the lower entry propagates
unchanged: there is no generic fallback to a dispatch, a different
artifact or an invented state.

Dispatch and publication.  On the dispatch branch the resume observes
the actual adapter invocations with a pass-through adapter that counts
nothing but the ``generate`` calls and changes nothing else (model
requests and transport/template traffic remain separate quantities
whose counts are not observed or claimed here).  An accepted result
publishes only through the dispatch's own bounded publish closure with
the caller's separate already-owned writable output store, preserving
the existing typed artifact and journal completion gates exactly, and
the verified locator identity the resume carries is the canonical
journal output ref form.

Current policy.  For a fresh PENDING job with allowance one, a supplied
``policy_observation`` is called immediately before entering the owned
attempt and again immediately before publishing an accepted result.
Each observation runs within the caller's single outer end and must
return an exact ``str`` matching the admitted policy.  A changed,
invalid or failed observation keeps the existing ``retry`` refusal.
An online caller also needs to bind current policy to the existing Gateway
adapter's ``generate_guarded`` dispatch check, which runs after rendered
token counting at the generation dispatch boundary.

Receipt.  The yielded outcome is machine-readable, fixed and
content-free: the job identity, the local phase path (inspect,
dispatch, reuse or repair), the exact durable state after the
operation (or the fixed UNREADABLE marker when the durable evidence
cannot be read, an honest uncertain/unreadable state rather than an
invented one), the actual observed adapter invocations (only when
observed; zero otherwise), the observed optional usage counters
(genuinely missing counters stay null and are never invented as zero),
the canonical verified durable locator after the final durable read
(a failed final durable read is the honest UNREADABLE evidence,
distinguished from an observed locator: no locator is claimed then),
and whether the caller's outer end was observed expired.  No accepted
payload, context or support content field enters the receipt; the
caller recovers the exact accepted record through the existing reuse
entry's own gates when it wants the record itself.

Interruption discipline (ARCHITECTURE 21.1).  The lower entries keep
their own interruption and first-fault preservation; the resume lets
the actual first non-ordinary interruption propagate through them
unchanged and maps only the ordinary safe journal error to the worker's
fixed classifications.  An expired outer end is an ordinary fixed
refusal, never a retry, and a job left by an expired end (a retained
RUNNING without a locator) is inspected, not re-dispatched: no
exactly-once claim, no automatic retry anywhere in this module.
"""

from __future__ import annotations

import contextlib
import math
import time
from dataclasses import dataclass
from typing import Literal

from . import context_worker as cw
from . import derived_store
from . import job_records as records
from . import jobs
from .jobs import AnnotationJournal
from .model_clients.base import GeneratorClient
from .schema import ModelIdentity, UsageMetrics

__all__ = [
    "ContextResumeError",
    "OwnedResumeOutcome",
    "owned_annotation_resume",
    "owned_section_annotation_resume",
]

#: Fixed input-free resume-boundary refusal codes (the exact set is
#: closed).  The lower worker's closed fixed codes propagate unchanged
#: as the worker's own error; this set names only the resume's own
#: boundary: the explicit call budget and the single outer end.
_RESUME_REFUSAL_CODES = (
    "budget",    # an invalid or mismatched explicit call budget
    "deadline",  # the single caller outer end is invalid or expired
)


class ContextResumeError(RuntimeError):
    """A fixed input-free refusal at the owned resume boundary.

    ``code`` is one of the closed fixed codes of this module; the
    message carries no input data.  When the fixed ``deadline`` refusal
    stops an operation between phases, the last verified facts are
    attached on the ``context_resume_outcome`` attribute as the partial
    receipt.
    """

    def __init__(self, code: str) -> None:
        super().__init__(f"owned annotation resume refused: {code}")
        self.code = code


@dataclass(frozen=True, slots=True)
class OwnedResumeOutcome:
    """The bounded, content-free resume receipt.

    ``path`` is the local phase the operation completed: inspect (no
    dispatch taken: a zero allowance, a retained or non-fresh state, or
    unreadable durable evidence), dispatch (one existing owned attempt
    reached, with the bounded publication on an accepted result), reuse
    (a completed job verified through the existing fresh-owner reuse
    entry) or repair (a retained RUNNING with a verified locator
    completed through the existing typed repair path).
    ``durable_status`` is the exact durable state after the operation -
    the state verified by the final durable read - or the fixed
    UNREADABLE marker when the durable evidence cannot be read.
    ``adapter_invocations`` reports the actual adapter invocations, and
    only when observed (zero or one; model requests and transport or
    template traffic are separate quantities that remain unavailable
    here).  ``usage`` preserves the observed optional usage counters of
    the dispatch branch (genuinely missing counters stay null and are
    never invented as zero); the reuse and inspect phases make no new
    invocation and observe none.  ``container_id`` is the canonical
    verified durable locator (the journal output ref form) established
    by the final durable read; a failed final read reports UNREADABLE
    durable status and no locator.  No accepted payload or content
    field enters this receipt.
    """

    job_id: str | None
    path: Literal["inspect", "dispatch", "reuse", "repair"]
    durable_status: str
    adapter_invocations: int
    usage: UsageMetrics | None
    container_id: str | None
    outer_end_expired: bool


class _ObservedGenerator:
    """The resume's pass-through adapter observation.

    Counts the actual adapter invocations of the one bounded dispatch
    and passes every request and result through unchanged.  Model
    requests and transport/template traffic remain separate quantities
    that this observation does not count or claim.
    """

    def __init__(self, inner) -> None:
        self._inner = inner
        self.identity = getattr(inner, "identity", None)
        self.invocations = 0

    def generate(self, request):
        self.invocations += 1
        return self._inner.generate(request)


def _now() -> float:
    return time.monotonic()


def _outer_expired(outer_end: float) -> bool:
    """The single caller outer end, observed: expired or not."""
    return _now() >= outer_end


def _deadline_receipt(
    job_id: str | None,
    path: Literal["inspect", "dispatch", "reuse", "repair"],
    last_status: str,
    invocations: int,
    usage: UsageMetrics | None,
    container_id: str | None,
) -> ContextResumeError:
    """The fixed deadline refusal with the last verified partial facts."""
    error = ContextResumeError("deadline")
    error.context_resume_outcome = OwnedResumeOutcome(  # type: ignore[attr-defined]
        job_id=job_id,
        path=path,
        durable_status=last_status,
        adapter_invocations=invocations,
        usage=usage,
        container_id=container_id,
        outer_end_expired=True,
    )
    return error


def _observe_final(journal_root, plan_bytes) -> tuple[str | None, str | None]:
    """The exact durable state and canonical verified locator.

    A fresh existing journal owner; (None, None) - the honest
    UNREADABLE evidence, no locator claimed - when the durable state
    cannot be read.
    """
    try:
        handle = AnnotationJournal(journal_root).own(plan_bytes)
    except jobs.JobError:
        return None, None
    try:
        with handle:
            try:
                envelope, _ = handle.read()
            except jobs.JobError:
                return None, None
    except jobs.JobError:
        return None, None
    state = envelope["events"][-1]["state"]
    container = None
    for entry in envelope["outputs"]:
        if entry["attempt_id"] == state["attempt_id"]:
            container = records.admit(records.OutputRef, entry["output"]).ref
            break
    return state["status"], container


def _owned_resume(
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
    runtime: object = None,
    call_allowance: object,
    outer_end: object,
    store: object,
    policy_observation: object = None,
    spec_parse: object,
    identity_gate: object = None,
):
    """The shared bounded resume orchestration over one admitted plan.

    Generator; the public resume entries wrap it as the context
    manager.  The caller owns the context, the configuration,
    the existing source inputs and the output store.  Before any
    journal state is created or any generator is invoked: the explicit
    call budget (exactly zero or one), the caller's single outer end,
    the normal generator adapter boundary, the durable plan's own
    declarations, and the shipped worker's exact pure pre-journal
    admission over the actual plan, configured builder and currently
    supplied typed original and scope (the fixed worker
    identity/request/plan/scope refusals).  The caller's current
    policy and runtime declarations then gate the bound plan through
    the lower entries' own no-retry checks.

    The resume observes the exact durable state through the existing
    journal owner and routes: a fresh PENDING with a one-call
    allowance reaches one existing owned attempt through the worker's
    dispatch entry (whose owner-side fresh-state check is the gate),
    publishing an accepted result only through the dispatch's bounded
    publish closure with the caller's separate already-owned writable
    output store; a COMPLETE state and a RUNNING state with exactly one
    verified locator use the existing fresh-owner reuse and typed
    repair entry with the current policy observation passed through;
    a fresh PENDING with a zero allowance, a non-fresh or retained
    state, and every terminal non-accepted state stay retained under
    the inspect path with no attempt and no transport invocation.  A
    reuse, artifact or integrity refusal propagates unchanged - no
    generic fallback.  The single outer end is observed before each
    local phase, and its expiry stops the operation with the fixed
    deadline refusal and the last verified partial facts.  The actual
    first non-ordinary interruption propagates unchanged; the yielded
    receipt is machine-readable, fixed and content-free.
    """
    # The explicit bounded call budget: the composed operation performs
    # at most one adapter invocation, so the valid budgets are exactly
    # zero and one.  Rejected before any journal state or invocation.
    if (
        type(call_allowance) is not int
        or isinstance(call_allowance, bool)
        or not 0 <= call_allowance <= 1
    ):
        raise ContextResumeError("budget")
    # The caller's single outer end: one finite positive monotonic
    # absolute float boundary (the existing verified input/transport
    # owners' exact caller end), observed - never extended - before
    # each local phase.
    if type(outer_end) is not float or not math.isfinite(outer_end) or outer_end <= 0:
        raise ContextResumeError("deadline")
    if not isinstance(generator, GeneratorClient):
        raise cw.ContextWorkerError("identity")
    if type(store) is not derived_store.Store:
        raise cw.ContextWorkerError("artifact")
    if policy_observation is not None and not callable(policy_observation):
        raise cw.ContextWorkerError("identity")

    # The durable plan's own declarations are the admission identity
    # (the lower reuse entry's exact discipline); the caller's current
    # declarations gate the bound plan through the lower entries.
    try:
        spec = spec_parse(plan_bytes)
    except jobs.JobError:
        raise cw.ContextWorkerError("plan") from None

    if _outer_expired(outer_end):
        raise _deadline_receipt(None, "inspect", "UNREADABLE", 0, None, None)

    # The shipped worker's exact pure pre-journal admission over the
    # actual plan, configured builder and currently supplied scope.
    built = cw._admit(
        plan_bytes,
        builder,
        original,
        registry,
        approved_blocks,
        target,
        grants,
        restrictions,
        template_id,
        spec.configuration.policy,
        spec.configuration.runtime,
    )
    # The entry's exact nominal generator identity gate (supplied by
    # the section entry): the dispatch entry's own gate, run before
    # any journal state is created, so a mismatched identity is the
    # worker's fixed refusal at either budget.
    if identity_gate is not None:
        identity_gate(built, generator)
    del built

    # The caller's exact current declarations gate the bound plan with
    # the existing typed no-retry refusal (the lower reuse entry's own
    # discipline) before any journal state is created, including the
    # inspect-only path.
    if spec.configuration.policy != policy or spec.configuration.runtime != runtime:
        raise cw.ContextWorkerError("retry")

    observed = _ObservedGenerator(generator)
    job_id: str | None = None
    path: Literal["inspect", "dispatch", "reuse", "repair"] = "inspect"
    last_status = "UNREADABLE"
    usage: UsageMetrics | None = None
    container_id: str | None = None

    def check_fresh_policy() -> None:
        if policy_observation is None:
            return
        try:
            current_policy = policy_observation()
        except Exception:
            current_policy = None
        if _outer_expired(outer_end):
            raise _deadline_receipt(
                job_id, path, last_status, observed.invocations, usage, container_id
            )
        if type(current_policy) is not str or current_policy != spec.configuration.policy:
            raise cw.ContextWorkerError("retry")

    # Local phase: observe the exact durable state through the existing
    # journal owner (closed before any lower entry runs).
    if _outer_expired(outer_end):
        raise _deadline_receipt(None, "inspect", "UNREADABLE", 0, None, None)
    try:
        inspector = AnnotationJournal(journal_root).own(plan_bytes)
    except jobs.JobError:
        raise cw.ContextWorkerError("plan") from None
    try:
        with inspector:
            try:
                envelope, _ = inspector.read()
            except jobs.JobError:
                # Honest unreadable evidence: inspect only, no dispatch,
                # no fallback, no invented state.
                yield OwnedResumeOutcome(
                    job_id=None,
                    path="inspect",
                    durable_status="UNREADABLE",
                    adapter_invocations=0,
                    usage=None,
                    container_id=None,
                    outer_end_expired=_outer_expired(outer_end),
                )
                return
            events = envelope["events"]
            current = events[-1]["state"]
            job_id = current["job_id"]
            state = current["status"]
            last_status = state
            attempt_id = current["attempt_id"]
            fresh_pending = (
                len(events) == 1 and state == "PENDING" and attempt_id is None
            )
            locator_entries = [
                entry
                for entry in envelope["outputs"]
                if entry["attempt_id"] == attempt_id
            ]
    except jobs.JobError:
        raise cw.ContextWorkerError("journal") from None

    # Local phase routing on the worker's own state shapes.
    if fresh_pending and call_allowance == 1:
        if _outer_expired(outer_end):
            raise _deadline_receipt(job_id, "inspect", last_status, 0, None, None)
        check_fresh_policy()
        path = "dispatch"
        with cw.owned_annotation_attempt(
            journal_root,
            plan_bytes,
            builder,
            observed,
            original=original,
            registry=registry,
            approved_blocks=approved_blocks,
            target=target,
            grants=grants,
            restrictions=restrictions,
            template_id=template_id,
            policy=policy,
            runtime=runtime,
        ) as dispatch_outcome:
            usage = dispatch_outcome.usage
            last_status = dispatch_outcome.status
            if dispatch_outcome.accepted is not None:
                # Only the dispatch's own bounded publish closure, with
                # the caller's separate already-owned writable output
                # store, preserving the existing typed artifact and
                # journal completion gates.
                if _outer_expired(outer_end):
                    raise _deadline_receipt(
                        job_id,
                        path,
                        last_status,
                        observed.invocations,
                        usage,
                        None,
                    )
                check_fresh_policy()
                with dispatch_outcome.publish(store) as published:
                    # The canonical verified locator identity (the
                    # journal's verified output ref form).
                    container_id = "sha256:" + published.container_id
    elif state == "COMPLETE" or (state == "RUNNING" and len(locator_entries) == 1):
        if _outer_expired(outer_end):
            raise _deadline_receipt(job_id, "inspect", state, 0, None, None)
        path = "reuse" if state == "COMPLETE" else "repair"
        with cw.owned_annotation_reuse(
            journal_root,
            plan_bytes,
            builder,
            original=original,
            registry=registry,
            approved_blocks=approved_blocks,
            target=target,
            grants=grants,
            restrictions=restrictions,
            template_id=template_id,
            policy=policy,
            runtime=runtime,
            policy_observation=policy_observation,
            store=store,
        ):
            # The lower entry's own gates (verified record, typed member
            # review, current policy observation, no-retry refusals) run
            # unchanged; it yields only on a completed job, and the exact
            # accepted record stays out of this content-free receipt.
            last_status = "COMPLETE"

    # Local phase: the exact durable state after the operation.
    if _outer_expired(outer_end):
        raise _deadline_receipt(
            job_id, path, last_status, observed.invocations, usage, container_id
        )
    final_status, final_container = _observe_final(journal_root, plan_bytes)
    yield OwnedResumeOutcome(
        job_id=job_id,
        path=path,
        durable_status=final_status if final_status is not None else "UNREADABLE",
        adapter_invocations=observed.invocations,
        usage=usage,
        # The verified durable locator is established by the final
        # durable read; a failed final read is the honest UNREADABLE
        # evidence, distinguished from an observed locator.
        container_id=final_container,
        outer_end_expired=_outer_expired(outer_end),
    )


def _section_identity_gate(built, generator) -> None:
    """The section entry's pre-journal nominal generator identity.

    The dispatch entry's exact gate, run before any journal state is
    created: the route must serve the construction's model - same
    name and adapter, and a required specific model revision can only
    be attested by an identity that carries exactly that revision (a
    missing adapter revision cannot attest it).
    """
    identity = getattr(generator, "identity", None)
    model = built.request.model
    if (
        type(identity) is not ModelIdentity
        or identity.name != model.name
        or identity.adapter != model.adapter
        or (model.revision is not None and identity.revision != model.revision)
    ):
        raise cw.ContextWorkerError("identity")


@contextlib.contextmanager
def owned_annotation_resume(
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
    runtime: object = None,
    call_allowance: object,
    outer_end: object,
    store: object,
    policy_observation: object = None,
):
    """Resume one trusted whole-parent annotation job.

    Context manager; the caller owns the context, the configuration,
    the existing source inputs and the output store.  Before any
    journal state is created or any generator is invoked: the explicit
    call budget (exactly zero or one), the caller's single outer end,
    the normal generator adapter boundary, the durable plan's own
    declarations, and the shipped worker's exact pure pre-journal
    admission over the actual plan, configured builder and currently
    supplied typed original and scope (the fixed worker
    identity/request/plan/scope refusals).  The caller's current
    policy and runtime declarations then gate the bound plan through
    the lower entries' own no-retry checks.

    The resume observes the exact durable state through the existing
    journal owner and routes: a fresh PENDING with a one-call
    allowance reaches one existing owned attempt through the worker's
    dispatch entry (whose owner-side fresh-state check is the gate),
    publishing an accepted result only through the dispatch's bounded
    publish closure with the caller's separate already-owned writable
    output store; a COMPLETE state and a RUNNING state with exactly one
    verified locator use the existing fresh-owner reuse and typed
    repair entry with the current policy observation passed through;
    a fresh PENDING with a zero allowance, a non-fresh or retained
    state, and every terminal non-accepted state stay retained under
    the inspect path with no attempt and no transport invocation.  A
    reuse, artifact or integrity refusal propagates unchanged - no
    generic fallback.  The single outer end is observed before each
    local phase, and its expiry stops the operation with the fixed
    deadline refusal and the last verified partial facts.  The actual
    first non-ordinary interruption propagates unchanged; the yielded
    receipt is machine-readable, fixed and content-free.

    The established v2 whole-parent default: the exact durable plan is
    admitted only in the v2 whole-parent wire format, so an exact v3
    section plan is refused by default before any journal state or
    invocation.
    """
    yield from _owned_resume(
        journal_root,
        plan_bytes,
        builder,
        generator,
        original=original,
        registry=registry,
        approved_blocks=approved_blocks,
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
        spec_parse=jobs.make_spec,
    )


@contextlib.contextmanager
def owned_section_annotation_resume(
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
    runtime: object = None,
    call_allowance: object,
    outer_end: object,
    store: object,
    policy_observation: object = None,
):
    """Resume one trusted one-target v3 section annotation job.

    Context manager; the caller owns the context, the configuration,
    the existing source inputs and the output store.  The caller's
    explicit selection is the section entry: the exact durable plan is
    admitted only in the v3 section wire format, so a v2 whole-parent
    plan is refused before any journal state or invocation, and the
    established whole-parent default is left unchanged.  The shared
    bounded orchestration runs exactly as in the whole-parent entry -
    the explicit call budget (exactly zero or one), the caller's
    single outer end, the normal generator adapter boundary, the
    durable plan's own declarations, the shipped worker's exact pure
    pre-journal admission on the admitted v3 section entry (the fixed
    worker identity/request/plan/scope refusals; a data-only section
    plan grants no source authority), the dispatch entry's exact
    nominal generator identity gate (a mismatched identity is refused
    before any journal state, at either budget) and the caller's
    current policy/runtime no-retry gate - and routes on the exact
    durable
    state: a fresh PENDING with a one-call allowance reaches one
    existing owned attempt through the exact owned section worker,
    publishing an accepted result only through the dispatch's bounded
    publish closure with the caller's separate already-owned writable
    output store; a COMPLETE state and a RUNNING state with exactly
    one verified locator use the existing fresh-owner reuse and typed
    repair entry with the current policy observation passed through;
    a fresh PENDING with a zero allowance, a non-fresh or retained
    state, and every terminal non-accepted state stay retained under
    the inspect path with no attempt and no transport invocation.  A
    reuse, artifact or integrity refusal propagates unchanged - no
    generic fallback.  The single outer end is observed before each
    local phase, and its expiry stops the operation with the fixed
    deadline refusal and the last verified partial facts.  The actual
    first non-ordinary interruption propagates unchanged; the yielded
    receipt is machine-readable, fixed and content-free.
    """
    yield from _owned_resume(
        journal_root,
        plan_bytes,
        builder,
        generator,
        original=original,
        registry=registry,
        approved_blocks=approved_blocks,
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
        spec_parse=jobs.make_section_spec,
        identity_gate=_section_identity_gate,
    )
