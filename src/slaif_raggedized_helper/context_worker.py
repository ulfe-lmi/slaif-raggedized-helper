"""One fresh owned annotation attempt through the durable annotation journal.

The 010 worker composition: the actual configured parent request
builder, the parity-gated job plan, the normal generator adapter and
the receiving result validator are each used exactly once over one
durable journal, and the caller's exact owned journal handle is kept
alive - inside the caller's own context - for the separately ordered
publish and completed-reuse operations.

Lifetime. ``owned_annotation_attempt`` is a context manager: the
journal's existing ownership context manager (``__enter__``/
``__exit__``) owns the whole lifetime, the caller owns the context.
Every pre-dispatch failure path and every interruption flows through
the journal's own exit with the actual exception information, so the
first interruption and the cleanup ownership are preserved by the
journal itself; the worker never swallows an exit failure. The
returned outcome carries the caller's exact owned journal handle,
alive until the caller's context ends.

Identity convergence. The trusted configured
:class:`.context_generation.ParentRequestBuilder` is the sole V1
generation and parent identity implementation, and the single gated
builder-to-job translation is the sole plan translation: the worker
calls the builder's public ``build_request`` once as the pure
pre-admission reconstruction on the exact original/target binding
(registry binding, all-labels scope gate, complete approved view),
then reuses ``context_job_plan.build_job_plan`` for the actual bound
request/target and the exact trusted template/policy/runtime
declarations. It copies no fingerprint and re-parses no plan schema:
the supplied plan bytes must be the complete admission plan of that
gated translation with the exact job identity, before the journal is
opened or any attempt starts. The supplied Registry, Grants and
Restrictions must be the same trusted objects the configured builder
carries, so the producer-entry scope gate and the receiving
validation gate are one gate; the nominal generator identity must be
the route serving the construction's model (same name and adapter),
and a missing adapter revision cannot attest a required specific
model revision. The supplied original must be the exact approved
structured-text original of the built target parent: the existing
provenance catalogue authenticates the supplied original itself, and
its scope must equal the built parent scope exactly (same revision,
structured-text media, processing approved). The receiving validator
then receives the same
configured builder and the exact input records, so the full nominal
request, the identities and the support are re-checked against the
same trusted construction. This module defines no second digest
formula, scope rule or output parser; external current-policy
qualification remains a separate installed gate, not a worker
re-check.

Journal discipline (ARCHITECTURE 8.4). The durable
:class:`.jobs.AnnotationJournal` is the only state. The worker opens
the caller's owned handle on the exact admitted plan bytes and
requires, before any claim, that the journal hold exactly the fresh
PENDING state (one event, no attempt): an existing active or terminal
attempt has no dispatch. It persists CLAIMED, then RUNNING with the
exact owned attempt identity (a fresh attempt bound to the live
owner), and only then performs the one actual owned adapter
invocation. A typed result is classified by the validator and the
terminal transition is persisted with the typed attempt record: the
exact safe request/attempt identity, the genuinely available usage
counters (missing counters stay null and are never invented as zero),
a fixed input-free diagnostic code and no raw model data. An accepted
result stores no output: the journal retains the exact RUNNING
identity for future artifact publication, and this slice neither
marks accepted work COMPLETE nor claims a durable accepted
annotation.

Fixed terminal mapping of the validator's closed status set:
``refused`` -> REJECTED/CONTEXT_REFUSAL, ``needs_review`` ->
REJECTED/CONTEXT_NEEDS_REVIEW, ``rejected`` ->
REJECTED/CONTEXT_REJECT_<reason>, ``failed`` -> FAILED/CONTEXT_FAILED,
``unknown_completion`` ->
UNKNOWN_COMPLETION/CONTEXT_UNKNOWN_COMPLETION, ``incomplete`` ->
REJECTED/CONTEXT_INCOMPLETE.

Interruption discipline (ARCHITECTURE 21.1). A post-submission
interruption with no verified result records the last verified
durable state - the journal state verified by the last committed CAS,
which after an ambiguous commit error is the last verified, not
necessarily the current state - and the outcome attached to the
propagating first interruption never promises a retry. A read
interruption after the journal is opened propagates through the owner
context unchanged (only the ordinary safe journal error is mapped),
preserving the exact first interruption. There is no silent
re-dispatch: a later dispatch on the same journal is refused while the
state is not fresh PENDING.
Pre-dispatch refusals are fixed input-free codes, occur before the
journal is opened (except the fresh-state check, which needs the
journal), and write no attempt state. There is no automatic retry
anywhere in this module.
"""

from __future__ import annotations

import contextlib
import json
import secrets
import time
from dataclasses import dataclass
from typing import Literal

from . import context_job_plan
from . import context_validation as cv
from . import jobs
from . import provenance_records as p
from .context_generation import (
    ContextualizationError,
    ParentAnnotationRequest,
    ParentRequestBuilder,
)
from .model_clients.base import GeneratorClient
from .schema import ModelIdentity, UsageMetrics
from .source_admission import Revision

__all__ = ["ContextWorkerError", "OwnedDispatchOutcome", "owned_annotation_attempt"]

#: Fixed input-free pre-dispatch refusal codes (the exact set is closed).
_REFUSAL_CODES = (
    "plan",       # the admitted plan/declarations do not bind the exact target
    "journal",    # journal admission/open/read failed or state is not fresh
    "identity",   # wrong nominal generator identity or builder configuration
    "scope",      # the supplied original is not the exact approved structured-text original
    "request",    # the trusted builder refused the exact request
    "record",     # bounded record serialization/refusal at the worker
)

#: Closed mapping of the validator's non-accepted statuses to the fixed
#: (terminal state, fixed diagnostic code) pair persisted with the
#: typed attempt record.
_TERMINALS = {
    "refused": ("REJECTED", "CONTEXT_REFUSAL"),
    "needs_review": ("REJECTED", "CONTEXT_NEEDS_REVIEW"),
    "failed": ("FAILED", "CONTEXT_FAILED"),
    "unknown_completion": ("UNKNOWN_COMPLETION", "CONTEXT_UNKNOWN_COMPLETION"),
    "incomplete": ("REJECTED", "CONTEXT_INCOMPLETE"),
}
_REJECT_PREFIX = "CONTEXT_REJECT_"


class ContextWorkerError(RuntimeError):
    """A fixed input-free refusal at the owned dispatch boundary.

    ``code`` is one of the closed fixed codes of this module; the
    message carries no input data.
    """

    def __init__(self, code: str) -> None:
        super().__init__(f"owned annotation dispatch refused: {code}")
        self.code = code


@dataclass(frozen=True, slots=True)
class OwnedDispatchOutcome:
    """The bounded outcome of one owned annotation attempt.

    ``journal`` is the caller's exact owned journal handle, alive
    until the caller's context ends (the separately ordered publish
    operation runs inside that context). ``status`` is the journal
    state verified by the last committed CAS at the end of the
    operation (a retained RUNNING or the persisted terminal); after a
    submitted ambiguous fault it is the last verified state - the last
    verified, not necessarily the current state after an ambiguous
    commit error, where only a fresh read establishes the current
    state - and no retry is promised. ``interrupted`` marks a post-submission
    interruption with no verified result; the original exception
    carries this outcome on the ``context_worker_outcome`` attribute.
    """

    job_id: str
    attempt_id: str
    owner_id: str
    status: Literal["PENDING", "CLAIMED", "RUNNING", "REJECTED", "FAILED", "UNKNOWN_COMPLETION"]
    interrupted: bool
    request_id: str | None
    usage: UsageMetrics | None
    validation: cv.ContextValidationOutcome | None
    accepted: cv.AcceptedContext | None
    revision: str | None
    journal: object


def _wire(value: dict) -> bytes:
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).encode("utf-8")


def _now(previous_ms: int) -> int:
    value = time.time_ns() // 1_000_000
    if type(value) is not int or value < previous_ms or value > 2**63 - 1:
        raise ValueError
    return value


def _state_bytes(
    job_id: str, status: str, attempt_id: str, owner_id: str | None, updated_ms: int
) -> bytes:
    return _wire(
        {
            "version": 1,
            "job_id": job_id,
            "status": status,
            "attempt_id": attempt_id,
            "owner_id": owner_id,
            "updated_ms": updated_ms,
            "output": None,
        }
    )


def _terminal_for(status: str, reason: str | None) -> tuple[str, str]:
    """The fixed (terminal state, diagnostic code) for a non-accepted status."""
    if status == "rejected":
        if reason is None:
            raise ContextWorkerError("record")
        return "REJECTED", _REJECT_PREFIX + reason.upper()
    try:
        return _TERMINALS[status]
    except KeyError:
        raise ContextWorkerError("record") from None


@contextlib.contextmanager
def owned_annotation_attempt(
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
):
    """Run one fresh owned annotation attempt on one durable journal.

    Context manager; the caller owns the context and the journal's
    existing ownership context manager owns the handle lifetime.
    Before the journal is opened: the exact trusted boundary types,
    the same-trusted-configuration correlation of the supplied
    Registry/Grants/Restrictions with the configured builder, the
    builder's exact pre-admission reconstruction on the exact
    original/target binding, the single gated builder-to-job
    translation for the actual bound request/target and the exact
    trusted template/policy/runtime declarations (the supplied plan
    must be its complete admission plan with the exact job identity),
    the supplied original being the exact approved structured-text
    original of the built target parent (the existing provenance
    catalogue authenticates the supplied original itself; its scope
    equals the built parent scope exactly), and the matching nominal
    generator identity. Before any claim: the fresh
    PENDING journal state (no existing active or terminal attempt).
    A read interruption after the journal is opened propagates
    through the owner context unchanged; only the ordinary safe
    journal error is mapped to a fixed refusal. Then: CLAIMED,
    RUNNING with the exact owned attempt
    identity, and the one actual adapter invocation. The returned
    nominal result is validated with the same configured builder and
    the exact input records; the accepted result yields the exact
    typed accepted context with the journal retained RUNNING (no
    artifact, no COMPLETE), and every non-accepted result persists
    its fixed terminal raw-only state. A post-submission
    interruption records the last verified state (the last committed
    CAS; the last verified, not necessarily the current state after
    an ambiguous commit error), propagates the first interruption
    with this outcome attached, and never re-dispatches; no retry is
    promised.
    """
    # Fixed boundary: exact trusted types before any I/O or dispatch.
    if (
        type(plan_bytes) is not bytes
        or type(builder) is not ParentRequestBuilder
        or not isinstance(generator, GeneratorClient)
        or type(original) is not Revision
        or type(registry) is not p.Registry
        or type(approved_blocks) is not tuple
        or type(target) is not p.Chunk
        or type(grants) is not p.Grants
        or (restrictions is not None and type(restrictions) is not p.Restrictions)
    ):
        raise ContextWorkerError("identity")

    # The supplied original-bound records must be the same trusted
    # configuration the configured builder carries: one scope gate.
    if not (
        getattr(builder, "_registry", None) is registry
        and getattr(builder, "_grants", None) is grants
        and getattr(builder, "_restrictions", None) is restrictions
    ):
        raise ContextWorkerError("identity")

    # The trusted builder's exact pre-admission reconstruction on the
    # explicit original/target binding (its fixed refusals are the
    # producer-entry scope/binding/view gates).
    try:
        built: ParentAnnotationRequest = builder.build_request(
            target.revision_id, target.extraction_id, approved_blocks, target
        )
    except ContextualizationError:
        raise ContextWorkerError("request") from None

    # The single gated builder-to-job translation for the actual bound
    # request/target and the exact trusted declarations; the supplied
    # plan must be its complete admission plan with the exact job
    # identity. No fingerprint is copied and no plan schema is
    # re-parsed here.
    try:
        admitted = context_job_plan.build_job_plan(
            built, target, template_id=template_id, policy=policy, runtime=runtime
        )
        supplied_spec = jobs.make_spec(plan_bytes)
    except (context_job_plan.JobPlanError, jobs.JobError):
        raise ContextWorkerError("plan") from None
    if admitted.plan_bytes != plan_bytes or admitted.job_id != supplied_spec.job_id:
        raise ContextWorkerError("plan")

    # The supplied original is the exact approved structured-text
    # original of the built target parent: the existing provenance
    # catalogue authenticates the supplied original itself, and its
    # scope must equal the built parent scope exactly (same revision,
    # structured-text media, processing approved).
    if original.revision_id != target.revision_id:
        raise ContextWorkerError("scope")
    try:
        (original_scope,) = p.catalog((original,))
    except p.ProvenanceError:
        raise ContextWorkerError("scope") from None
    if (
        original.source.media_type not in ("text/plain", "text/markdown")
        or original.source.processing_approved is not True
        or original_scope != built.parent.scope
    ):
        raise ContextWorkerError("scope")

    # The nominal generator identity is the route serving the
    # construction's model: same name and adapter, and a required
    # specific model revision can only be attested by an identity that
    # carries exactly that revision (a missing adapter revision cannot
    # attest it).
    identity = getattr(generator, "identity", None)
    model = built.request.model
    if (
        type(identity) is not ModelIdentity
        or identity.name != model.name
        or identity.adapter != model.adapter
        or (model.revision is not None and identity.revision != model.revision)
    ):
        raise ContextWorkerError("identity")

    try:
        handle = jobs.AnnotationJournal(journal_root).own(plan_bytes)
    except jobs.JobError:
        raise ContextWorkerError("plan") from None

    # The journal's existing ownership context manager owns the whole
    # lifetime: every failure path and the interruption flow through
    # its exit with the actual exception information (first
    # interruption and cleanup ownership preserved by the journal).
    with handle:
        try:
            envelope, revision = handle.read()
        except jobs.JobError as error:
            # Only the ordinary safe journal error is mapped; any other
            # fault (including a BaseException) propagates through the
            # owner context unchanged, preserving the first
            # interruption exactly.
            raise ContextWorkerError("journal") from error
        events = envelope["events"]
        current = events[-1]["state"]
        job_id = current["job_id"]
        # Fresh PENDING: one event, no attempt. An existing active or
        # terminal attempt has no dispatch.
        if len(events) != 1 or current["status"] != "PENDING" or current["attempt_id"] is not None:
            raise ContextWorkerError("journal")

        attempt_id = secrets.token_hex(24)
        owner_id = handle.owner_id
        try:
            started = _now(current["updated_ms"])
        except ValueError:
            raise ContextWorkerError("record") from None

        last_status = "PENDING"
        dispatched = False
        validation: cv.ContextValidationOutcome | None = None
        usage: UsageMetrics | None = None
        try:
            # Persist CLAIMED, then RUNNING with the exact owned attempt
            # identity, before the one actual owned adapter invocation.
            _, revision = handle.append(
                _state_bytes(job_id, "CLAIMED", attempt_id, owner_id, started), None, revision
            )
            last_status = "CLAIMED"
            _, revision = handle.append(
                _state_bytes(job_id, "RUNNING", attempt_id, owner_id, _now(started)), None, revision
            )
            last_status = "RUNNING"
            dispatched = True
            result = generator.generate(built.request)
            usage = result.usage
            validation = cv.validate_result(
                builder=builder,
                expected=built.request,
                result=result,
                original=original,
                registry=registry,
                approved_blocks=approved_blocks,
                target=target,
                grants=grants,
                restrictions=restrictions,
                original_view_fingerprint=built.parent.fingerprint,
                generation_fingerprint=built.generation_fingerprint,
            )
            request_id = built.request.request_id
            if validation.status == "accepted":
                outcome = OwnedDispatchOutcome(
                    job_id=job_id,
                    attempt_id=attempt_id,
                    owner_id=owner_id,
                    status="RUNNING",
                    interrupted=False,
                    request_id=request_id,
                    usage=usage,
                    validation=validation,
                    accepted=validation.accepted,
                    revision=revision,
                    journal=handle,
                )
            else:
                # Terminal raw-only state with the typed attempt record:
                # exact safe request/attempt identity, genuinely
                # available usage, fixed distinct diagnostic, no raw
                # model data.
                status, code = _terminal_for(validation.status, validation.reason)
                previous_ms = handle.read()[0]["events"][-1]["state"]["updated_ms"]
                ended = _now(previous_ms)
                attempt = _wire(
                    {
                        "version": 1,
                        "job_id": job_id,
                        "attempt_id": attempt_id,
                        "request_id": request_id,
                        "outcome": status,
                        "started_ms": started,
                        "ended_ms": ended,
                        "input_tokens": None if usage is None else usage.input_tokens,
                        "output_tokens": None if usage is None else usage.output_tokens,
                        "diagnostic_code": code,
                        "output": None,
                    }
                )
                _, revision = handle.append(
                    _state_bytes(job_id, status, attempt_id, None, ended), attempt, revision
                )
                outcome = OwnedDispatchOutcome(
                    job_id=job_id,
                    attempt_id=attempt_id,
                    owner_id=owner_id,
                    status=status,
                    interrupted=False,
                    request_id=request_id,
                    usage=usage,
                    validation=validation,
                    accepted=None,
                    revision=revision,
                    journal=handle,
                )
        except BaseException as error:
            # Record the last verified journal state (the last committed
            # CAS): after an ambiguous commit error it is the last
            # verified, not necessarily the current state - a fresh
            # read establishes the current state. The first
            # interruption propagates with the retained outcome; no
            # retry is promised.
            outcome = OwnedDispatchOutcome(
                job_id=job_id,
                attempt_id=attempt_id,
                owner_id=owner_id,
                status=last_status,
                interrupted=dispatched,
                request_id=built.request.request_id,
                usage=None,
                validation=validation,
                accepted=None,
                revision=revision,
                journal=handle,
            )
            try:
                error.context_worker_outcome = outcome  # type: ignore[attr-defined]
            except Exception:
                pass
            raise
        yield outcome
