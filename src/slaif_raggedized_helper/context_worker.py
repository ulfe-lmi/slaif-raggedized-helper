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
calls the builder's public pre-admission entry once on the exact
original/target binding (registry binding, all-labels scope gate,
complete approved view) -- the legacy ``build_request`` for the
established v2 whole-parent plan, or ``build_adapted_request`` for an
admitted v3 section plan, which is admitted only on the genuine
supported section result of that builder -- then reuses the matching
``context_job_plan`` translation (``build_job_plan`` or
``build_section_job_plan``) for the actual bound request/target and
the exact trusted template/policy/runtime declarations. It copies no
fingerprint and re-parses no plan schema: the supplied plan bytes must
be the complete admission plan of that gated translation with the
exact job identity, before the journal is opened or any attempt
starts, and a data-only plan or digest grants no source authority
because the mode and the view are always read from the builder's
actual reconstruction, never from the supplied plan. The supplied
Registry, Grants and
Restrictions must be the same trusted objects the configured builder
carries, so the producer-entry scope gate and the receiving
validation gate are one gate; the nominal generator identity must be
the route serving the construction's model (same name and adapter),
and a missing adapter revision cannot attest a required specific
model revision. The supplied original must be the exact approved
structured-text original of the built target parent or the exact pinned
native PDF for the v2 whole-parent plan. The existing
provenance catalogue authenticates the supplied original itself, and
its scope must equal the built parent scope exactly (same revision,
processing approved). The receiving validator
then receives the same
configured builder and the exact input records, so the full nominal
request, the identities and the support are re-checked against the
same trusted construction. This module defines no second digest
formula, scope rule or output parser; external current-policy
qualification remains a separate installed gate, not a worker
re-check.

Publication and reuse (this slice).  The dispatch establishes its
own bounded publish closure (``outcome.publish``) at the actual
dispatch success: the exact accepted result, the actually available
usage of the observed result, the live handle, the attempt identity
and the dispatch revision are captured as lexical variables of that
closure, and the public callable takes only the store -- no
accepted or outcome value is accepted as proof of the dispatch
result, the callable has no replaceable record shape, and a
caller-substituted nominal witness cannot drive the publication.
Inside the caller's held owned dispatch context it publishes the
canonical typed representation (the accepted codec) through the
exact job-specific immutable store, attaches its durable locator
under the same RUNNING revision, and only then -- on a clean exit
of the publish context -- promotes the attempt to COMPLETE bound to
the retained verified locator, preserving the actually available
usage.  A controlled interruption after the durable attach leaves a
recoverable RUNNING; the first interruption propagates with the
retained publish outcome attached.

``owned_annotation_reuse`` is the fresh-owner recovery and reuse
entry: it shares the dispatch pre-journal admission through the same
trusted configuration, then reads the durable job state.  A completed
job yields the exact accepted record only after the verified durable
artifact, the bounded codec decode and the fresh typed re-verification
(the exact trusted builder and receiving validator over the decoded
context and supports, the whole record compared including the
original-view fingerprint).  A retained RUNNING with a verified
locator is repaired only under a typed member review that gates the
repair epoch, with the live current-policy observation as the last
caller observation of each epoch, near the CAS; a decodable payload
whose original-view identity differs leaves the retained RUNNING
uncompleted.  A RUNNING without a verified locator, a terminal
non-accepted state or a changed current policy or runtime
declaration has no automatic retry under this order.  Reuse performs no new transport
invocation and cannot widen current scope: the same trusted scope
gate re-runs on the fresh re-verification.

Owner-verified source handoff (this slice).  The verified
live-owner path issues one internal handoff for later rendering
consumption: the exact original target chunk of the admitted
construction paired with the durably verified accepted record.  The
private owner-scoped entry (``_owned_source_handoff``) invokes the
existing verified reuse context on the same authoritative source and
target and yields the bound data only inside that live context; the
carrier it yields (``_SourceHandoff``) holds the data, but its
construction or nominal type supplies no admission authority -- the
authority is the owner gate verified at the yield (the journal's
verified COMPLETE state, the verified durable artifact, the bounded
codec decode, the fresh typed re-verification and the final
current-policy observation, with no new gate, I/O, transport or
parallel verifier).  No entry accepts a detached decoded record or
an accepted value as the pairing's authority.  A later renderer
takes original text from the live target (the record binds the
target by ID) and re-checks the current reader gate on the record's
restrictive effective scope before any representation use; the
handoff is not authorization beyond that verified moment.

The fixed existing-COMPLETE verification path
(``owned_annotation_complete`` and ``_owned_source_handoff_complete``)
shares the dispatch pre-journal admission, the current-declarations
gate and the verified COMPLETE record logic with the current owner,
and reopens the durable journal read-only through the journal's
``verify_complete`` route: an absent journal directory or job record
refuses without initialization, and every state other than a verified
COMPLETE refuses before any repair, append, annotation transport or
output publication.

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
import hashlib
import json
import secrets
import time
from dataclasses import dataclass
from typing import Literal

from . import context_artifacts as ca
from . import context_job_plan
from . import context_validation as cv
from . import derived_store
from . import job_records as records
from . import jobs
from . import provenance_records as p
from .context_order_labels import encode_support_labels
from .context_generation import (
    ContextualizationError,
    ParentAnnotationRequest,
    ParentRequestBuilder,
    SectionAnnotationRequest,
)
from .model_clients.base import GeneratorClient
from .schema import CompletionOutcome, GeneratorResult, ModelIdentity, UsageMetrics
from .source_admission import Revision

__all__ = [
    "ContextWorkerError",
    "OwnedDispatchOutcome",
    "owned_annotation_attempt",
    "OwnedPublishOutcome",
    "OwnedReuseOutcome",
    "owned_annotation_reuse",
]

#: Fixed input-free pre-dispatch refusal codes (the exact set is closed).
_REFUSAL_CODES = (
    "plan",  # the admitted plan/declarations do not bind the exact target
    "journal",  # journal admission/open/read failed or state is not fresh
    "identity",  # wrong nominal generator identity or builder configuration
    "scope",  # the supplied original is not the exact approved structured-text original
    "request",  # the trusted builder refused the exact request
    "record",  # bounded record serialization/refusal at the worker
    "artifact",  # the bounded codec/store/artifact verification refused
    "retry",  # no automatic retry under this order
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

    ``publish`` is the bounded publish closure established by this
    dispatch at the actual dispatch success (None otherwise): the
    exact accepted record, the actually available usage, the live
    handle, the attempt identity and the dispatch revision are
    captured as its lexical variables; it takes only the store and
    has no replaceable record shape.  ``journal``
    is the caller's exact owned journal handle, alive until the
    caller's context ends (the publish operation runs inside that
    context). ``status`` is the journal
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
    publish: object | None = None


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


def _admit(
    plan_bytes,
    builder,
    original,
    registry,
    approved_blocks,
    target,
    grants,
    restrictions,
    template_id,
    policy,
    runtime,
):
    """The shared pre-journal admission; returns the trusted reconstruction.

    The exact trusted boundary types, the same-trusted-configuration
    correlation of the supplied Registry/Grants/Restrictions with the
    configured builder, the builder's exact pre-admission
    reconstruction on the explicit original/target binding, the single
    gated builder-to-job translation (the supplied plan must be its
    complete admission plan with the exact job identity) and the
    exact approved original of the built target parent. A verified
    native-page binding permits PDF only for the v2 whole-parent path.
    Fixed codes: identity,
    request, plan, scope.  The dispatch and reuse entries share this
    logic; the dispatch entry adds the nominal generator identity gate.

    The supplied plan's exact wire format selects the mode: the
    established v2 whole-parent reconstruction (the legacy
    ``build_request`` and ``build_job_plan``) or the admitted v3
    section reconstruction (``build_adapted_request``, admitted only
    on a genuine supported section result of the actual builder, and
    ``build_section_job_plan``).  A data-only section plan or digest
    cannot grant source authority: the mode and the view always come
    from the builder's actual reconstruction.
    """
    # Fixed boundary: exact trusted types before any I/O or dispatch.
    if (
        type(plan_bytes) is not bytes
        or type(builder) is not ParentRequestBuilder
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
    #
    # The exact plan wire format decides the admission path: the
    # established v2 whole-parent entry or the admitted v3 section
    # entry.  A plan that is not one of the two exact durable wire
    # shapes is refused before any reconstruction.
    try:
        supplied_spec = jobs.make_spec(plan_bytes)
        section_mode = False
    except jobs.JobError:
        try:
            supplied_spec = jobs.make_section_spec(plan_bytes)
            section_mode = True
        except jobs.JobError:
            raise ContextWorkerError("plan") from None

    native_page = (
        builder._native_page is not None or original.source.media_type == "application/pdf"
    )
    if native_page and (
        section_mode or not builder._matches_native_page(original, approved_blocks, target)
    ):
        raise ContextWorkerError("scope")

    if section_mode:
        # The v3 entry reconstructs through the actual adaptive
        # builder entry, which validates the original identity, the
        # target binding, the access boundary and the complete
        # registered sequence before choosing the smaller view, and
        # is admitted only on a genuine supported section result.
        try:
            built: ParentAnnotationRequest | SectionAnnotationRequest = (
                builder.build_adapted_request(
                    original,
                    target.revision_id,
                    target.extraction_id,
                    approved_blocks,
                    target,
                )
            )
        except ContextualizationError:
            raise ContextWorkerError("request") from None
        if type(built) is not SectionAnnotationRequest:
            # The authoritative reconstruction is the established
            # whole-parent entry: the supplied section plan is data
            # only and grants no source authority.
            raise ContextWorkerError("plan")
    else:
        try:
            built = builder.build_request(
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
        if section_mode:
            admitted = context_job_plan.build_section_job_plan(
                built, target, template_id=template_id, policy=policy, runtime=runtime
            )
        else:
            admitted = context_job_plan.build_job_plan(
                built, target, template_id=template_id, policy=policy, runtime=runtime
            )
    except context_job_plan.JobPlanError:
        raise ContextWorkerError("plan") from None
    if admitted.plan_bytes != plan_bytes or admitted.job_id != supplied_spec.job_id:
        raise ContextWorkerError("plan")

    # The supplied original is the exact approved original of the
    # built target parent: the existing provenance
    # catalogue authenticates the supplied original itself, and its
    # scope must equal the built construction scope exactly (same
    # revision and processing approval; the
    # admitted section view carries the same admitted original scope).
    if original.revision_id != target.revision_id:
        raise ContextWorkerError("scope")
    try:
        (original_scope,) = p.catalog((original,))
    except p.ProvenanceError:
        raise ContextWorkerError("scope") from None
    construction_scope = built.section.scope if section_mode else built.parent.scope
    if (
        (not native_page and original.source.media_type not in ("text/plain", "text/markdown"))
        or original.source.processing_approved is not True
        or original_scope != construction_scope
    ):
        raise ContextWorkerError("scope")
    return built


def _view_fingerprint(built) -> str:
    """The admitted construction's exact original-view identity.

    The established whole-parent view fingerprint, or the distinct
    admitted section view fingerprint for the
    section_plus_references construction; the mode and the view are
    read from the trusted reconstruction, never supplied.
    """
    if type(built) is SectionAnnotationRequest:
        return built.section.fingerprint
    return built.parent.fingerprint


def _state_raw(state: dict) -> bytes:
    """The canonical durable serialization of a validated journal state."""
    return records.serialize(records.admit(records.JobState, state))


class _PolicyChanged(ValueError):
    """Internal: the current-policy observation no longer matches the bound plan."""


def _fresh_accepted(
    builder, built, original, registry, approved_blocks, target, grants, restrictions, decoded
):
    """Re-run the receiving validator over the decoded record; fresh trusted or None.

    The same trusted configured builder and the exact input records; the
    decoded context and supports are fed as a controlled terminal result,
    so the full nominal request, the identities, the support and the
    scope are re-checked against the same trusted construction.  Only an
    accepted outcome with a trusted record returns one.
    """
    # Durable V2 supports are original IDs. Restore the wire labels from
    # the reconstructed view so the receiving validator checks them again.
    support_ids = decoded.support_block_ids
    if cv._uses_v2_support_labels(builder, built):
        try:
            support_ids = encode_support_labels(approved_blocks, support_ids)
        except ValueError:
            return None
    payload = json.dumps(
        {
            "context": decoded.context,
            "support_block_ids": list(support_ids),
            "needs_review": False,
        },
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    )
    try:
        result = GeneratorResult(
            request_id=decoded.request_id,
            outcome=CompletionOutcome.TERMINAL,
            text=payload,
        )
    except Exception:
        return None
    outcome = cv.validate_result(
        builder=builder,
        expected=built.request,
        result=result,
        original=original,
        registry=registry,
        approved_blocks=approved_blocks,
        target=target,
        grants=grants,
        restrictions=restrictions,
        original_view_fingerprint=_view_fingerprint(built),
        generation_fingerprint=built.generation_fingerprint,
    )
    if outcome.status != "accepted" or outcome.accepted is None:
        return None
    return outcome.accepted


def _review_epoch(
    builder, built, original, registry, approved_blocks, target, grants, restrictions, member
):
    """The typed member review; the epoch over the current observation.

    The bounded codec decode, then the fresh typed re-verification with
    the whole record compared against the fresh trusted accepted
    (including the original-view fingerprint).  Any refusal is a plain
    ValueError before the epoch is approved.
    """
    decoded = ca.decode_accepted(member)
    fresh = _fresh_accepted(
        builder, built, original, registry, approved_blocks, target, grants, restrictions, decoded
    )
    if fresh is None or decoded != fresh:
        raise ValueError
    observation = _wire(
        {
            "generation_fingerprint": fresh.generation_fingerprint,
            "original_view_fingerprint": fresh.original_view_fingerprint,
            "request_id": fresh.request_id,
            "target_chunk_id": fresh.target_chunk_id,
        }
    )
    return hashlib.sha256(observation).hexdigest()


def _owned_annotation_publish_impl(
    store: object,
    *,
    journal: object,
    attempt_id: str,
    owner_id: str,
    revision: str,
    accepted: cv.AcceptedContext,
    usage: UsageMetrics | None,
):
    """Private: the journal/store publication body of the dispatch's
    bounded publish closure.

    ``journal``, ``attempt_id``, ``owner_id``, ``revision``,
    ``accepted`` and ``usage`` are the exact values established by the
    actual dispatch success and are captured lexically by the closure;
    they are not a public replaceable record.  The public closure
    takes only ``store``.
    """

    if (
        type(journal) is not jobs._AnnotationOwned
        or not journal.active
        or type(store) is not derived_store.Store
    ):
        raise ContextWorkerError("artifact")
    try:
        envelope, read_revision = journal.read()
    except jobs.JobError as error:
        raise ContextWorkerError("journal") from error
    current = envelope["events"][-1]["state"]
    if (
        current["status"] != "RUNNING"
        or current["owner_id"] != owner_id
        or current["attempt_id"] != attempt_id
        or read_revision != revision
        or any(entry["attempt_id"] == attempt_id for entry in envelope["outputs"])
    ):
        raise ContextWorkerError("journal")
    plan = journal.plan
    if len(plan["targets"]) != 1:
        raise ContextWorkerError("plan")
    (target,) = plan["targets"]
    # The per-target generation fingerprint is derived from the
    # journal's exact durable plan wire format: the established v2
    # whole-parent entry or the admitted v3 section entry.
    if plan["format"] == jobs.SECTION_PLAN_FORMAT:
        (generation_fp,) = jobs.section_plan_generation_fingerprints(plan)
    else:
        (generation_fp,) = jobs.plan_generation_fingerprints(plan)
    if (
        accepted.target_chunk_id != target["chunk_id"]
        or accepted.generation_fingerprint != generation_fp
    ):
        raise ContextWorkerError("plan")
    try:
        member = ca.encode_accepted(accepted)
    except ValueError:
        raise ContextWorkerError("artifact") from None
    metadata_bytes = _wire(
        {
            "format": jobs.OUTPUT_FORMAT,
            "job_id": journal.spec.job_id,
            "results": [
                {
                    "chunk_id": target["chunk_id"],
                    "generation_fingerprint": generation_fp,
                    "accepted": True,
                    "payload_sha256": "sha256:" + hashlib.sha256(member).hexdigest(),
                }
            ],
        }
    )
    try:
        container_id = store.publish(metadata_bytes, (derived_store.Member("t0", member),))
    except derived_store.StoreError:
        raise ContextWorkerError("artifact") from None
    try:
        _, revision = journal.attach_running_locator(
            read_revision,
            _state_raw(current),
            store=store,
            metadata_bytes=metadata_bytes,
            container_id=container_id,
        )
    except (jobs.JobError, ValueError):
        raise ContextWorkerError("artifact") from None
    published = OwnedPublishOutcome(
        job_id=journal.spec.job_id,
        attempt_id=current["attempt_id"],
        owner_id=owner_id,
        container_id=container_id,
        revision=revision,
        journal=journal,
    )
    try:
        yield published
    except BaseException as error:
        # The durable locator remains recorded; the journal
        # retains the recoverable RUNNING.  The first
        # interruption propagates with the retained outcome
        # attached.
        try:
            error.owned_publish_outcome = published  # type: ignore[attr-defined]
        except Exception:
            pass
        raise
    # Only then promote to COMPLETE, bound to the retained
    # verified locator, preserving the actually available usage
    # of the observed result; genuinely missing counts stay
    # null, never invented.
    try:
        envelope, revision = journal.read()
        current = envelope["events"][-1]["state"]
        entries = [
            entry for entry in envelope["outputs"] if entry["attempt_id"] == current["attempt_id"]
        ]
        if current["status"] != "RUNNING" or len(entries) != 1:
            raise ContextWorkerError("journal")
        retained = records.admit(records.OutputRef, entries[0]["output"])
        claimed = [
            event["state"]["updated_ms"]
            for event in envelope["events"]
            if event["state"]["status"] == "CLAIMED"
            and event["state"]["attempt_id"] == current["attempt_id"]
        ]
        if len(claimed) != 1:
            raise ContextWorkerError("record")
        ended = _now(current["updated_ms"])
        terminal = _wire(
            {
                "version": 1,
                "job_id": current["job_id"],
                "status": "COMPLETE",
                "attempt_id": current["attempt_id"],
                "owner_id": None,
                "updated_ms": ended,
                "output": retained.model_dump(mode="json"),
            }
        )
        attempt = _wire(
            {
                "version": 1,
                "job_id": current["job_id"],
                "attempt_id": current["attempt_id"],
                "request_id": accepted.request_id,
                "outcome": "COMPLETE",
                "started_ms": claimed[0],
                "ended_ms": ended,
                "input_tokens": None if usage is None else usage.input_tokens,
                "output_tokens": None if usage is None else usage.output_tokens,
                "diagnostic_code": "CONTEXT_ACCEPTED",
                "output": retained.model_dump(mode="json"),
            }
        )
        journal.append(terminal, attempt, revision, store=store, metadata_bytes=metadata_bytes)
    except ContextWorkerError:
        raise
    except (jobs.JobError, ValueError):
        raise ContextWorkerError("journal") from None


@dataclass(frozen=True, slots=True)
class OwnedPublishOutcome:
    """The bounded outcome of the owned accepted-artifact publication.

    ``container_id`` is the exact job-specific immutable store container
    carrying the canonical typed member; ``revision`` is the journal
    revision after the durable locator attach -- the journal still holds
    the retained RUNNING, and the terminal COMPLETE commit happens only
    on a clean exit of the publish context.  ``journal`` is the
    caller's exact owned handle, alive until the caller's context ends.
    """

    job_id: str
    attempt_id: str
    owner_id: str
    container_id: str
    revision: str
    journal: object


@dataclass(frozen=True, slots=True)
class OwnedReuseOutcome:
    """The bounded outcome of the owned accepted-artifact reuse.

    ``status`` is the journal state after the operation (COMPLETE after an
    admitted reuse, including the repair of a retained RUNNING).
    ``accepted`` is the exact accepted record returned through the reuse
    path with no new transport invocation.  ``journal`` is the fresh
    owner's exact owned handle, alive until the caller's context ends.
    """

    job_id: str
    status: Literal["COMPLETE"]
    accepted: cv.AcceptedContext
    revision: str
    journal: object


def _verified_reuse_record(
    handle, store, builder, built, original, registry, approved_blocks, target, grants, restrictions
):
    """The exact accepted record from verified durable evidence; fixed refusal otherwise.

    The journal's verified output, the store member bytes, the bounded
    codec decode and the fresh typed re-verification (the whole record,
    including the original-view fingerprint, compared against the fresh
    trusted accepted).  A missing, mismatching or structurally
    unadmitted artifact is the fixed recovery refusal.
    """
    try:
        envelope, revision = handle.read()
    except jobs.JobError as error:
        raise ContextWorkerError("journal") from error
    if envelope["events"][-1]["state"]["status"] != "COMPLETE":
        raise ContextWorkerError("journal")
    try:
        output = handle.verified_output(store)
    except jobs.JobError:
        raise ContextWorkerError("artifact") from None
    try:
        snapshot = store.load(output.ref[7:])
        if len(snapshot.members) != 1:
            raise ValueError
        decoded = ca.decode_accepted(snapshot.members[0].data)
    except (derived_store.StoreError, ValueError):
        raise ContextWorkerError("artifact") from None
    fresh = _fresh_accepted(
        builder, built, original, registry, approved_blocks, target, grants, restrictions, decoded
    )
    if fresh is None or decoded != fresh:
        raise ContextWorkerError("artifact")
    return decoded, revision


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
    original/target binding (the supplied plan's exact wire format
    selects the established whole-parent entry or the admitted
    section entry), the single gated builder-to-job translation for
    the actual bound request/target and the exact trusted
    template/policy/runtime declarations (the supplied plan must be
    its complete admission plan with the exact job identity),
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
    artifact, no COMPLETE) and establishes the bounded publish
    closure on the outcome, capturing that exact accepted result and
    the actually available usage at the dispatch revision as its
    lexical variables; every
    non-accepted result persists its fixed terminal raw-only state
    and carries no publish operation. A post-submission
    interruption records the last verified state (the last committed
    CAS; the last verified, not necessarily the current state after
    an ambiguous commit error), propagates the first interruption
    with this outcome attached, and never re-dispatches; no retry is
    promised.
    """
    # Dispatch-specific boundary: the normal generator adapter.
    if not isinstance(generator, GeneratorClient):
        raise ContextWorkerError("identity")

    # The shared pre-journal admission (the dispatch and reuse entries
    # share this logic through the same trusted configuration).
    built = _admit(
        plan_bytes,
        builder,
        original,
        registry,
        approved_blocks,
        target,
        grants,
        restrictions,
        template_id,
        policy,
        runtime,
    )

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
                original_view_fingerprint=_view_fingerprint(built),
                generation_fingerprint=built.generation_fingerprint,
            )
            request_id = built.request.request_id
            if validation.status == "accepted":
                # The dispatch establishes its own bounded publish
                # closure at this actual success: the exact accepted
                # result, the actually available usage, the live
                # handle, the attempt identity and the dispatch
                # revision are captured as lexical variables; the
                # public callable takes only the store and has no
                # replaceable record shape.
                accepted = validation.accepted
                observed_usage = usage
                dispatch_handle = handle
                dispatch_attempt_id = attempt_id
                dispatch_owner_id = owner_id
                dispatch_revision = revision

                @contextlib.contextmanager
                def publish(store: object):
                    return _owned_annotation_publish_impl(
                        store,
                        journal=dispatch_handle,
                        attempt_id=dispatch_attempt_id,
                        owner_id=dispatch_owner_id,
                        revision=dispatch_revision,
                        accepted=accepted,
                        usage=observed_usage,
                    )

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
                    publish=publish,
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


@contextlib.contextmanager
def owned_annotation_reuse(
    journal_root: object,
    plan_bytes: object,
    builder: object,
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
    policy_observation: object = None,
    store: object,
):
    """Recover and reuse one owned annotation target as a fresh owner.

    Context manager; the journal's existing ownership context manager
    owns the fresh handle's lifetime and the caller owns the context.
    The shared pre-journal admission (the durable plan's exact wire
    format selects the established whole-parent entry or the admitted
    section entry) runs first under the durable plan's own
    declarations (the exact trusted configuration, reconstruction and
    admitted plan); the caller's exact current
    declarations -- the supplied current policy and the supplied
    current runtime, the plan's absent runtime normalizing to None --
    are then gated against the bound plan with no retry, and the
    durable job state decides the fixed path.  A bounded public
    current-policy observation callback (``policy_observation``, a
    zero-argument callable defaulting to the supplied current policy)
    is taken at each repair epoch and before any reusable data is
    returned; an observation that no longer matches the bound plan
    refuses with no COMPLETE commit:

    - COMPLETE with verified durable evidence: the store member bytes,
      the bounded codec decode and the fresh typed re-verification
      (the whole record, including the original-view fingerprint,
      compared against the fresh trusted accepted) return the exact
      accepted record with no new transport invocation;
    - RUNNING with a verified locator: the typed member review gates
      the repair epoch and the live current-policy observation is the
      last caller observation of each epoch, near the CAS, through
      the journal's existing repair path (the stored plan and the
      fresh observation); the admitted repair is then completed as
      the verified durable evidence; a decodable payload whose
      original-view identity differs leaves the retained RUNNING
      uncompleted;
    - RUNNING without a verified locator, a terminal non-accepted
      state, or a changed current declaration: no automatic retry
      under this order.

    A missing, mismatching or structurally unadmitted artifact is the
    fixed recovery refusal.  The store and journal keep their normal
    existing scope validation; reuse cannot widen current scope.
    """
    with _owned_annotation_lifecycle(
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
        complete_only=False,
    ) as outcome:
        yield outcome


@contextlib.contextmanager
def _owned_annotation_lifecycle(
    journal_root: object,
    plan_bytes: object,
    builder: object,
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
    policy_observation: object = None,
    store: object,
    complete_only: bool,
):
    """The shared private owner admission and lifecycle.

    The single actual owner admission the ordinary and the fixed
    COMPLETE-only entries share: the shared pre-journal admission
    (the durable plan's exact wire format selects the established
    whole-parent entry or the admitted section entry) runs under the
    durable plan's own declarations, the caller's exact current
    declarations gate the bound plan with no retry, and the durable
    job state decides the fixed path with the exact existing failure
    classifications and policy observation semantics.

    ``complete_only`` is the fixed existing-COMPLETE mode, selected
    only by the COMPLETE-only entry and never exposed: the journal
    is reopened read-only through the existing-only COMPLETE handle
    (``verify_complete``) -- never initialized or modified -- and
    every state other than a verified COMPLETE refuses before any
    repair, append, annotation transport or output publication.  The
    ordinary mode keeps the established behavior, including the
    allowed initialization and the repair of a retained RUNNING with
    a verified locator.
    """
    if type(store) is not derived_store.Store:
        raise ContextWorkerError("artifact")
    if policy_observation is not None and not callable(policy_observation):
        raise ContextWorkerError("identity")
    try:
        spec = jobs.make_spec(plan_bytes)
    except jobs.JobError:
        try:
            spec = jobs.make_section_spec(plan_bytes)
        except jobs.JobError:
            raise ContextWorkerError("plan") from None
    # Admission runs under the durable plan's own declarations (the
    # durable job identity); the caller's current declarations are a
    # separate no-retry gate against the bound plan, not plan identity
    # inputs.
    built = _admit(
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
    # The exact current declarations gate the bound plan: a changed
    # current policy or current runtime (the plan's absent runtime
    # normalizes to None) has no automatic retry under this order.
    if spec.configuration.policy != policy or spec.configuration.runtime != runtime:
        raise ContextWorkerError("retry")

    plan_policy = spec.configuration.policy

    def observe() -> str:
        # The bounded current-policy observation at the repair epochs
        # and before reusable data is returned.
        if policy_observation is None:
            return policy
        value = policy_observation()
        if type(value) is not str:
            raise ContextWorkerError("retry")
        return value

    journal = jobs.AnnotationJournal(journal_root)
    try:
        if complete_only:
            # The fixed existing-COMPLETE mode selects the
            # existing-only handle; the journal is never
            # initialized or modified.
            handle = journal.verify_complete(plan_bytes)
        else:
            handle = journal.own(plan_bytes)
    except jobs.JobError:
        raise ContextWorkerError("plan") from None
    with handle:
        try:
            envelope, revision = handle.read()
        except jobs.JobError as error:
            raise ContextWorkerError("journal") from error
        current = envelope["events"][-1]["state"]
        status = current["status"]
        if status == "COMPLETE":
            decoded, revision = _verified_reuse_record(
                handle,
                store,
                builder,
                built,
                original,
                registry,
                approved_blocks,
                target,
                grants,
                restrictions,
            )
            # Before reusable data is returned: the bounded
            # current-policy observation still matches the bound plan.
            if observe() != plan_policy:
                raise ContextWorkerError("retry")
            outcome = OwnedReuseOutcome(
                job_id=current["job_id"],
                status="COMPLETE",
                accepted=decoded,
                revision=revision,
                journal=handle,
            )
        elif status == "RUNNING":
            if complete_only:
                # COMPLETE only: the retained RUNNING refuses
                # before any repair, append, annotation transport
                # or output publication.
                raise ContextWorkerError("retry")
            entries = [
                entry
                for entry in envelope["outputs"]
                if entry["attempt_id"] == current["attempt_id"]
            ]
            if len(entries) != 1:
                # No verified locator: no automatic retry under this order.
                raise ContextWorkerError("retry")
            locator = records.admit(records.OutputRef, entries[0]["output"])

            def gate(plan_wire, stage):
                # The typed member review (the real reopened store
                # path) approves the repair epoch, and the live
                # current-policy observation is the last caller
                # observation, near the CAS.
                snapshot = store.load(locator.ref[7:])
                if len(snapshot.members) != 1:
                    raise ValueError
                epoch_value = _review_epoch(
                    builder,
                    built,
                    original,
                    registry,
                    approved_blocks,
                    target,
                    grants,
                    restrictions,
                    snapshot.members[0].data,
                )
                if observe() != json.loads(plan_wire)["policy"]:
                    error = _PolicyChanged()
                    # The journal boundary wraps the gate's refusal;
                    # the fixed classification is what it carries
                    # through.
                    error.classification = "current-policy"
                    raise error
                return epoch_value

            try:
                handle.repair_running_output(
                    revision,
                    _state_raw(current),
                    store=store,
                    validate_current=gate,
                )
            except jobs.JobError as error:
                if getattr(error, "classification", None) == "current-policy":
                    # The current-policy observation changed at the
                    # repair epoch: no retry, no commit.
                    raise ContextWorkerError("retry") from None
                raise ContextWorkerError("artifact") from None
            except ValueError:
                raise ContextWorkerError("artifact") from None
            decoded, revision = _verified_reuse_record(
                handle,
                store,
                builder,
                built,
                original,
                registry,
                approved_blocks,
                target,
                grants,
                restrictions,
            )
            # Before reusable data is returned: the bounded
            # current-policy observation still matches the bound plan.
            if observe() != plan_policy:
                raise ContextWorkerError("retry")
            outcome = OwnedReuseOutcome(
                job_id=current["job_id"],
                status="COMPLETE",
                accepted=decoded,
                revision=revision,
                journal=handle,
            )
        else:
            # PENDING/CLAIMED or a terminal non-accepted state: no
            # reusable accepted evidence under this order.
            raise ContextWorkerError("retry")
        yield outcome




@contextlib.contextmanager
def owned_annotation_complete(
    journal_root: object,
    plan_bytes: object,
    builder: object,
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
    policy_observation: object = None,
    store: object,
):
    """Verify one already COMPLETE owned annotation target, read-only.

    The fixed existing-COMPLETE verification path.  Selects the fixed
    existing-COMPLETE mode of the shared private owner admission and
    lifecycle (``_owned_annotation_lifecycle``) with the exact same
    signature and the exact same failure classifications and policy
    observation semantics as the current owner: the shared
    pre-journal admission runs under the durable plan's own
    declarations, the caller's exact current declarations gate the
    bound plan with no retry, and the journal's fixed
    existing-COMPLETE route (``verify_complete``) reopens the same
    durable journal through the existing ownership protocol without
    initializing or modifying it -- an absent journal directory or
    job record refuses without initialization, and every terminal or
    in-flight state other than a verified COMPLETE refuses before any
    repair, append, annotation transport or output publication.  The
    verified COMPLETE evidence is revalidated through the same shared
    logic as the current owner (the store member bytes, the bounded
    codec decode and the fresh typed re-verification against the
    fresh trusted accepted, with the bounded current-policy
    observation before reusable data is returned); the outcome
    carries the same exact accepted record with no new transport
    invocation.
    """
    with _owned_annotation_lifecycle(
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
        complete_only=True,
    ) as outcome:
        yield outcome


@dataclass(frozen=True, slots=True)
class _SourceHandoff:
    """The private carrier of the owner-verified record-to-chunk pairing.

    ``target`` is the exact original target chunk of the admitted
    construction (the admitted current source/target identity; a
    later renderer takes original text from this live chunk, never
    from the record).  ``accepted`` is the durably verified accepted
    record (target chunk ID, generation and original-view
    fingerprints, request identity, model, context text, support
    block IDs and the restrictive effective scope).  This carrier
    holds the data only: its construction or nominal type supplies no
    admission authority; authority is the owner gate verified inside
    the live context of ``_owned_source_handoff``.
    """

    job_id: str
    target: p.Chunk
    accepted: cv.AcceptedContext


@contextlib.contextmanager
def _owned_source_handoff(
    journal_root: object,
    plan_bytes: object,
    builder: object,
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
    policy_observation: object = None,
    store: object,
):
    """The private owner-scoped entry for the owner-verified handoff.

    Invokes the existing verified reuse context
    (``owned_annotation_reuse``) on the same authoritative source and
    target and yields the bound record-to-chunk data only inside that
    live context: the carrier is constructed from the outcome of the
    verified live-owner path at its yield, after the journal's
    verified COMPLETE state, the verified durable artifact, the
    bounded codec decode, the fresh typed re-verification and the
    final current-policy observation.  No parameter accepts a
    detached decoded record or an accepted value, the entry performs
    no new transport invocation and adds no parallel verifier; the
    existing verification and scope checks are the only ones that
    run.  The carrier's construction or nominal type supplies no
    admission authority, and the handoff is not authorization beyond
    the verified moment of the live context.  The fixed
    existing-COMPLETE counterpart (``_owned_source_handoff_complete``)
    shares this exact construction through the fixed existing-COMPLETE
    mode.
    """
    with _owned_source_handoff_lifecycle(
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
        complete_only=False,
    ) as handoff:
        yield handoff


@contextlib.contextmanager
def _owned_source_handoff_lifecycle(
    journal_root: object,
    plan_bytes: object,
    builder: object,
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
    policy_observation: object = None,
    store: object,
    complete_only: bool,
):
    """The shared private owner-scoped handoff construction.

    The single actual handoff the ordinary and the fixed COMPLETE-only
    entries share: the same verified live-owner context (the ordinary
    verified reuse or the fixed existing-COMPLETE verification) on the
    same authoritative source and target, yielding the bound
    record-to-chunk data only inside that live context.  The carrier
    is constructed from the outcome of the verified live-owner path at
    its yield, after the journal's verified COMPLETE state, the
    verified durable artifact, the bounded codec decode, the fresh
    typed re-verification and the final current-policy observation.
    No parameter accepts a detached decoded record or an accepted
    value, the entry performs no new transport invocation and adds no
    parallel verifier; the carrier's construction or nominal type
    supplies no admission authority, and the handoff is not
    authorization beyond the verified moment of the live context.
    """
    context = owned_annotation_complete if complete_only else owned_annotation_reuse
    with context(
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
    ) as outcome:
        yield _SourceHandoff(
            job_id=outcome.job_id,
            target=target,
            accepted=outcome.accepted,
        )


@contextlib.contextmanager
def _owned_source_handoff_complete(
    journal_root: object,
    plan_bytes: object,
    builder: object,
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
    policy_observation: object = None,
    store: object,
):
    """The private COMPLETE-only owner-scoped handoff.

    Invokes the fixed existing-COMPLETE verification context
    (``owned_annotation_complete``) on the same authoritative source
    and target and yields the same bound record-to-chunk data only
    inside that live context, through the shared private
    construction with the fixed existing-COMPLETE mode: the journal
    is neither initialized nor modified, the carrier is constructed
    from the outcome of the verified live-owner path at its yield,
    and no parameter accepts a detached decoded record or an accepted
    value.  The carrier's construction or nominal type supplies no
    admission authority, and the handoff is not authorization beyond
    the verified moment of the live context.
    """
    with _owned_source_handoff_lifecycle(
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
        complete_only=True,
    ) as handoff:
        yield handoff
