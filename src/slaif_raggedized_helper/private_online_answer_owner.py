"""Private bounded answer-owner composition over the already admitted
trusted online answer request (objective 014).

One private bounded handoff from the factory-produced answer route
admission (``private_online_route_admission.OnlineRouteAdmission``) to
the private bounded answer result candidate
(``private_online_answer_result.project_answer_result``): it composes,
under the real already admitted ANSWER envelope, one guarded enriched
pin owned by this owner, the reviewed admitted retained query
(``private_online_query_request._execute_admitted_online_query_route``),
the reviewed answer-support preparation
(``private_online_evidence_authority._prepare_answer_support_scope``)
and the genuine normal retained evidence answer
(``private_evidence_answer.compose_normal_evidence_answer``).  The
route's exact request ID, question, typed history, bounded response
language, typed narrowing and one original absolute end bind the whole
operation: the exact factory envelope with the exact answer request
shape bound to the answer route, the exact bounded policy operation
admission holding the exact legacy request admission record created in
this process and not latched invalid, the exact trusted answer route
operation pair including sources:read, the creator and record state,
and the admission's own end within the existing whole-request ceiling
are admitted before any work.  Only the trusted serving owner supplies
the approved loaded original and derived stores and root, the expected
selected pointer identity and generation, the exact opened resident
encoder, the prepared bound state of the normal retained rerank path
(the trusted profile whose request data selects or supplies no
collaborator), the evidence budgets, the verified gateway consumer and
its bounded deadline and output reserve, the established bounded
admitted resource declarations for the guarded pin start and the
reviewed contextual builder's exact checked support references; the
request supplies none of these.  The reviewed answer-support
preparation binds the same provider scope for the same original end,
and the genuine normal pack and release guard own the source evidence
from the held snapshot, so only an admitted, nonempty, coherent pack
reaches the trusted configured gateway and a successful empty or
insufficient case remains distinct and starts no generation when no
admitted pack reaches the guard.  The approved exact pack and the
validated result are released together with the projected candidate
in the private answer handoff, bound to the exact trusted request
and held snapshot and to the live already admitted envelope verified
through the terminal re-check, keeping the original citation
association private for the later bounded address transaction.

The same effective typed narrowing is composed exactly as the reviewed
retained query composes it, through the reviewed query restriction
composition from the exact policy admission, so the answer-support
scope carries the retained query's admitted authority as its nominal
restriction under the original end, including the ordinary no-filter
identity and its separate product filter.  The one guarded enriched pin
start and the owned work run under the pin's own context, which closes
the pin exactly once on every exit with the existing context-managed
interrupt semantics, the idempotent close being a no-op after the start's
own failure cleanup and retrying a pending start cleanup, and the
complete private candidate - the projected released candidate
completed into the private answer handoff with the exact validated
normal answer and the approved exact pack for the answered case - is
staged before the terminal observation and released only after the
owned closure, the live envelope verified against the originals
captured on entry (the bound request object and request ID, the
operation, the record and its end) and the original clock boundary
checked before the recheck and again at the final decision, with one
genuine terminal current-policy recheck under the remaining original
end sampled once before the observation.  A withheld result is
covered if either binding changes or the original end is crossed at
the final cut. Exact required-worker absence and exact scope unavailability from the
admitted query leave the pin normally and preserve distinct private
outcomes after clean pin closure and binding validation. The owner rechecks current
policy when the original end is live. A definite expiry can proceed to
route disposition after cleanup. Other ordinary failures use one fixed
content-free :class:`OnlineAnswerOwnerError` without a caught cause or
context or a released partial public value. These include a refused
envelope or guarded pin start, another query refusal, a refused
answer-support scope or composition, a failed closure,
a changed or unavailable terminal policy, and a crossed deadline during
ordinary answer work. A non-Exception BaseException
propagates by identity, preserving interruption and cleanup semantics.
This lane stops at the private bounded answer result candidate: address
publication, representative qualification and operations are later
bounded operations.  No public API, API response projection beyond the
existing projector, scope widening, live service, public wire, source
address registration, real gateway or installed qualification is added.
All synthetic and offline; the focused integration witnesses are the only
execution.  Baseline NOT_RUN.  DHA NONE.
"""

from __future__ import annotations

import math
import os
import time
from dataclasses import dataclass, field

from . import derived_store, evidence_citation_pack, query_embedding
from . import private_evidence_answer as normal_answer
from . import private_online_answer_result as answer_result
from . import private_online_evidence_authority as evidence_authority
from . import private_online_operation_admission as operation_admission
from . import private_online_query_request as query_request
from . import private_online_query_restrictions as query_restrictions
from . import private_online_request as online_request
from . import private_online_request_body as request_body
from . import private_online_route_admission as route_admission_module
from . import private_policy_request as policy_request
from . import raw_snapshot_pin as pin
from . import raw_snapshot_query as query
from . import source_admission
from .private_online_serving_owner_inventory import ServingOwnerInventory

_ERROR_MESSAGE = "private online answer owner refused"


class OnlineAnswerOwnerError(ValueError):
    """Fixed, input-free private online-answer-owner refusal."""

    def __init__(self):
        super().__init__(_ERROR_MESSAGE)


class _AnswerRerankWorkerUnavailable:
    """Private required-worker absence after the pin and policy checks."""

    __slots__ = ()


@dataclass(frozen=True, slots=True, repr=False)
class _AnswerScopeUnavailable:
    """Private query refusal bound to the originally admitted request."""

    request_id: str


def _check(value):
    if not value:
        raise ValueError


def _check_query_refusal_binding_shape(route_admission, record):
    _check(
        route_admission.route is request_body.OnlineRoute.ANSWER
        and type(route_admission.request_id) is str
        and type(route_admission.end) is float
        and type(record._end) is float
    )


@dataclass(frozen=True, slots=True, repr=False)
class AnswerOwnerHandoff:
    """The private bounded answer handoff: the projected released
    answer candidate held together with the exact validated normal
    evidence answer and its approved exact citation pack, bound to
    the live already admitted answer route admission, its trusted
    operation and the exact legacy record verified through the
    terminal re-check, kept for the later bounded server-owned
    address transaction with the original citation association
    private. The original query timing stays with the handoff so the
    guard can check its identity independently of the projection.
    The representation stays redacted: no request, policy
    or identity material is ever rendered."""

    candidate: answer_result.AnswerResultCandidate
    answer: normal_answer.NormalEvidenceAnswer
    pack: evidence_citation_pack.EvidenceCitationPack
    route_admission: route_admission_module.OnlineRouteAdmission
    operation: operation_admission.OnlineOperationAdmission
    record: policy_request.PolicyRequestAdmission
    query_timing: query.RetainedQueryTiming | None = field(
        default=None, repr=False, compare=False)


def _execute_admitted_online_answer_owner(
    route_admission,
    originals,
    derived,
    store_root,
    encoder,
    *,
    composition,
    expected_snapshot_id,
    expected_generation,
    owners,
    grants,
    restrictions,
    template_id,
    policy,
    policy_observation,
    count,
    budget,
    count_sequence,
    generator,
    output_reserve,
    deadline_seconds,
    support_plan,
    annotation_owner,
):
    """One private bounded answer owner for the already admitted
    trusted online answer request.

    Takes the factory-produced answer route admission of
    ``private_online_route_admission._admit_online_route_request_fixed_end``
    and the trusted serving owner's exact approved loaded stores and
    root, the expected selected pointer identity and generation, the
    exact opened resident encoder, the prepared bound state of the normal
    retained rerank path, the evidence budgets, the verified gateway
    consumer with its bounded deadline and output reserve, the
    established bounded admitted resource declarations for the guarded
    pin start and the reviewed contextual builder's exact checked support
    references; the admission supplies the one original absolute monotonic
    end and the request supplies none of the stores, encoder, profile,
    collaborator, pointer, generation, end, loader context, budget or
    consumer.  The exact answer envelope, request shape, operation
    admission and legacy record types, the exact trusted answer route
    operation pair, the creator and record state, the admission's end
    equal to the retained record's own end within the existing
    whole-request ceiling, and the prepared bound state's exact request
    ID bound to the trusted route request ID are admitted before any
    work.  The one guarded enriched pin start then owns the pin under the
    same original end, the reviewed admitted retained query runs over it,
    the reviewed answer-support scope is prepared for the same provider
    scope and the genuine normal retained evidence answer composes over
    the held snapshot, and the approved exact pack and the validated
    result are released together with the projected candidate in the
    private answer handoff over the trusted request and held
    snapshot.  The guarded pin start and the owned work run under the pin's
    own context, which closes the pin exactly once on every exit with the
    existing context-managed interrupt semantics, the idempotent close
    being a no-op after the start's own failure cleanup and retrying a
    pending start cleanup, and the complete private candidate is staged
    and validated before the terminal observation under the original
    end and released only after the owned closure: the live envelope is
    verified against the originals captured on entry (the bound request
    object and request ID, the operation, the record and its end) and
    the original clock boundary checked before the recheck and again at
    the final decision, the remaining original end sampled once before
    the observation, the admission record's one genuine terminal
    current-policy recheck under that remaining end still matching the
    captured selected publication, and the final clock boundary holding
    immediately before the successful return with the complete value
    already staged.  A withheld result is covered if either binding
    changes or the original end is crossed at the final cut.
    Exact required-worker absence and exact query scope unavailability return
    distinct private outcomes after clean pin closure and binding validation,
    with the current-policy recheck required while the original end is live.
    Other ordinary failures use the fixed content-free refusal carrying no
    caught cause or context and no released partial public value; a
    non-Exception BaseException propagates by identity.  The answered
    result is the private bounded answer handoff - the candidate held
    together with the exact validated answer, the approved pack and
    the live verified admission - and the non-answered results are
    the private bounded answer result candidates, and nothing beyond
    them.
    """
    result = None
    refusal = None
    try:
        result = _execute(
            route_admission,
            originals,
            derived,
            store_root,
            encoder,
            composition,
            expected_snapshot_id,
            expected_generation,
            owners,
            grants,
            restrictions,
            template_id,
            policy,
            policy_observation,
            count,
            budget,
            count_sequence,
            generator,
            output_reserve,
            deadline_seconds,
            support_plan,
            annotation_owner,
        )
    except Exception:
        # Every ordinary failure is the fixed content-free refusal,
        # carrying no caught cause or context and no released partial
        # public value; a non-Exception BaseException has already
        # propagated by identity.
        refusal = OnlineAnswerOwnerError()
    if refusal is not None:
        raise refusal
    return result


def _execute(
    route_admission,
    originals,
    derived,
    store_root,
    encoder,
    composition,
    expected_snapshot_id,
    expected_generation,
    owners,
    grants,
    restrictions,
    template_id,
    policy,
    policy_observation,
    count,
    budget,
    count_sequence,
    generator,
    output_reserve,
    deadline_seconds,
    support_plan,
    annotation_owner,
):
    # The exact factory-produced answer envelope, before any work:
    # the exact route envelope with the exact answer request shape
    # bound to the answer route, its exact bounded policy operation
    # admission holding the exact legacy request admission record,
    # created in this process and not latched invalid, whose exact
    # trusted answer route operation pair - the owner binding for the
    # answer route, including sources:read - is the fixed binding for
    # that route, under the admission's one original absolute
    # monotonic end.
    _check(type(route_admission) is route_admission_module.OnlineRouteAdmission)
    _check(type(route_admission.route) is request_body.OnlineRoute)
    _check(route_admission.route is request_body.OnlineRoute.ANSWER)
    request = route_admission.request
    _check(type(request) is online_request.OnlineAnswerRequest)
    _check(request.route == route_admission.route)
    # The typed request and its request ID are captured on entry and
    # the originals are used at compose and projection.
    request_id = route_admission.request_id
    operation = route_admission.operation
    _check(type(operation) is operation_admission.OnlineOperationAdmission)
    record = operation.admission
    _check(type(record) is policy_request.PolicyRequestAdmission)
    _check(
        operation.required_operations
        == route_admission_module.ROUTE_OPERATIONS[route_admission.route]
    )
    # The creator, the record state and the one original absolute
    # monotonic end are admitted before any work: the exact legacy
    # record created in this process, not latched invalid, whose own
    # end the envelope carries unchanged within the existing
    # whole-request ceiling; no separate end is taken.
    _check(os.getpid() == record._owner_pid)
    _check(record._invalid is False)
    end = route_admission.end
    _check(type(end) is float and math.isfinite(end))
    _check(end == record._end)
    _check(0 < end - time.monotonic() <= 120000 / 1000.0)
    # The trusted serving owner's exact inputs: the approved loaded
    # stores and root, the exact opened resident encoder and the
    # prepared bound state of the normal retained rerank path, whose
    # request data selects or supplies no collaborator; the request
    # supplies none of these.
    _check(type(originals) is source_admission.OriginalStore)
    _check(type(derived) is derived_store.Store)
    _check(type(store_root) is str and store_root)
    _check(type(encoder) is query_embedding.ResidentQueryEncoder)
    _check(encoder._state == "open")
    controls = query._normal_rerank_controls(composition)
    # The trusted route request ID is bound to the prepared rerank
    # composition's exact request ID under the existing trusted
    # request-ID admission: the one admitted identity carries
    # through the kernel, the answer-support scope and the answer
    # composition.
    route_admission_module._admit_request_id(request_id)
    _check(route_admission.request_id == request_id)
    _check(request_id == controls.request_id)
    # The trusted serving owner's evidence budgets and the verified
    # gateway consumer with its bounded deadline and output reserve:
    # the request supplies no budget or consumer of its own.
    _check(
        type(count) is int
        and type(count) is not bool
        and count >= 1
    )
    _check(
        type(budget) is int
        and type(budget) is not bool
        and budget >= 0
    )
    _check(callable(count_sequence))
    _check(callable(policy_observation))
    # The same effective typed narrowing the reviewed retained query
    # composes from the exact policy admission: one owned restriction
    # snapshot through the reviewed composition, an omitted
    # narrowing retaining the existing permission semantics, carried
    # into the answer-support scope so the projected source scope
    # keeps the retained query's admitted authority under the
    # original end.
    corpora = (
        tuple(sorted(set(request.corpus_ids)))
        if request.corpus_ids is not None
        else None
    )
    versions = (
        (request.product_version,)
        if request.product_version is not None
        else None
    )
    snapshot = None
    if corpora is not None or versions is not None:
        snapshot = query_restrictions.compose_query_restrictions(
            record, None,
            query_restrictions.QueryRestrictionNarrowing(corpora, versions)
        )
    evidence_restrictions = (
        snapshot.restrictions if snapshot is not None else None
    )
    # The same original end is checked again before the guarded pin
    # start.
    _check(type(end) is float and math.isfinite(end))
    _check(end == record._end)
    _check(0 < end - time.monotonic() <= 120000 / 1000.0)

    if type(support_plan) is ServingOwnerInventory:
        # The same approved tuple feeds the pin and the support pack.
        _check(
            type(support_plan.owners) is tuple
            and support_plan.owners is owners
            and type(support_plan.snapshot_id) is str
            and support_plan.snapshot_id == expected_snapshot_id
            and type(support_plan.generation) is int
            and support_plan.generation == expected_generation
            and type(support_plan.end) is float
            and math.isfinite(support_plan.end)
            and annotation_owner is None
        )

    # The one guarded enriched pin start, owned by this owner and
    # covered by its own context from the start: the exact selected
    # identity and generation, the stores and the established
    # declarations under the same original end; the request supplies
    # none of those, and the pin start performs no query, model,
    # scoring, reranker or source release.
    #
    # The context-managed owned pin is closed exactly once on every
    # exit, the idempotent close being a no-op after the pin start's
    # own failure cleanup and retrying the start's pending cleanup
    # where that failure left it, with a non-Exception interruption
    # propagating by identity even when that close also faults
    # ordinarily: the retained query, the answer-support scope, the
    # genuine normal retained evidence answer and the existing answer
    # result projector run while the pin is active, and the staged
    # private candidate is released only after the owned closure.
    owner = pin.PinOwner()
    staged = None
    with owner:
        owner._acquire_admitted_online_route(
            route_admission,
            originals,
            derived,
            store_root,
            expected_snapshot_id=expected_snapshot_id,
            expected_generation=expected_generation,
            owners=owners,
            grants=grants,
            restrictions=restrictions,
            template_id=template_id,
            policy=policy,
            policy_observation=policy_observation,
        )
        # The reviewed admitted retained query over the owned pin:
        # the existing normal hybrid path and the actual eligible
        # configured RRF-only fallback under the same original end.
        try:
            result = query_request._execute_admitted_online_query_route(
                route_admission,
                owner,
                originals,
                derived,
                store_root,
                encoder,
                composition=composition,
            )
        except query._RetainedRerankWorkerUnavailable as exc:
            if type(exc) is not query._RetainedRerankWorkerUnavailable:
                raise
            # A normal pin exit gives any close failure its ordinary precedence.
            staged = _AnswerRerankWorkerUnavailable()
        except query.ScopeUnavailableError as exc:
            if type(exc) is not query.ScopeUnavailableError:
                raise
            # Close the pin normally so a cleanup fault still owns the result.
            staged = _AnswerScopeUnavailable(request_id)
        else:
            # The reviewed answer-support preparation for the same
            # provider scope, binding the existing verified contextual
            # builder to its exact checked references under the same
            # original end and the retained query's admitted authority.
            scope = evidence_authority._prepare_answer_support_scope(
                operation,
                owner,
                restrictions=evidence_restrictions,
            )
            # The genuine normal pack and release guard own the source
            # evidence from the held snapshot: only an admitted,
            # nonempty, coherent pack reaches the trusted configured
            # gateway, and a successful empty or insufficient case
            # remains distinct and starts no generation when no admitted
            # pack reaches the guard.
            answer = normal_answer.compose_normal_evidence_answer(
                result,
                originals,
                derived,
                store_root,
                owner,
                scope.provider,
                count=count,
                end=end,
                request_id=request_id,
                budget=budget,
                count_sequence=count_sequence,
                question=request.question,
                history=request.history,
                generator=generator,
                output_reserve=output_reserve,
                deadline_seconds=deadline_seconds,
                response_language=request.response_language,
                support_plan=support_plan,
                annotation_owner=annotation_owner,
                template_id=template_id,
                policy=policy,
                policy_observation=policy_observation,
                require_dispatch_check=True,
            )
            # The complete private candidate is staged and validated
            # before the terminal observation, under the original end:
            # the original end holds across the staging, the existing
            # answer result projector over the trusted original request
            # ID and the held snapshot stages the released candidate, and
            # the answered candidate is completed into the private answer
            # handoff holding the approved exact pack and the validated
            # normal answer together, keeping the original citation
            # association private.
            _check(time.monotonic() < end)
            snapshot_id = result.query.snapshot_id
            query_timing = result.query_timing
            staged = answer_result.project_answer_result(
                answer, request_id, snapshot_id, query_timing=query_timing,
            )
            if type(staged) is answer_result.AnswerResultCandidate:
                _check(type(answer) is normal_answer.NormalEvidenceAnswer)
                _check(answer.request_id == request_id)
                _check(answer.snapshot_id == staged.snapshot_id)
                _check(answer.pack.snapshot_id == staged.snapshot_id)
                staged = AnswerOwnerHandoff(
                    candidate=staged,
                    answer=answer,
                    pack=answer.pack,
                    route_admission=route_admission,
                    operation=operation,
                    record=record,
                    query_timing=query_timing,
                )
    # Release only after the owned closure: the live envelope is
    # verified against the originals captured on entry - the exact
    # bound request object and request ID, the operation, the record
    # and its end - and the original clock boundary is checked
    # before the real terminal recheck and again at the final
    # decision, so a changed binding releases no staged candidate;
    # the remaining original end is sampled once before the
    # observation, the admission record's one genuine terminal
    # current-policy recheck under that remaining end still matches
    # the captured selected publication, and the final clock
    # boundary holds immediately before the successful return with
    # the complete value already staged.  A withheld result is
    # covered if either binding changes or the original end is
    # crossed at the final cut.
    query_refused = type(staged) in (_AnswerRerankWorkerUnavailable, _AnswerScopeUnavailable)
    if query_refused:
        _check_query_refusal_binding_shape(route_admission, record)
    _check(route_admission.request is request)
    _check(route_admission.request_id == request_id)
    _check(route_admission.operation is operation)
    _check(operation.admission is record)
    _check(route_admission.end == end)
    _check(record._invalid is False)
    _check(record._end == end)
    _check(type(end) is float and math.isfinite(end))
    live = time.monotonic() < end
    if query_refused and not live:
        return staged
    _check(live)
    remaining = end - time.monotonic()
    if query_refused and remaining <= 0:
        return staged
    remaining_ms = int(remaining * 1000)
    _check(1 <= remaining_ms <= 120000)
    terminal = record.recheck(deadline_ms=remaining_ms)
    _check(terminal is True)
    if query_refused:
        _check_query_refusal_binding_shape(route_admission, record)
    _check(route_admission.request is request)
    _check(route_admission.request_id == request_id)
    _check(route_admission.operation is operation)
    _check(operation.admission is record)
    _check(route_admission.end == end)
    _check(record._invalid is False)
    _check(record._end == end)
    if query_refused:
        # The route observes the final cutoff after any owned store release.
        return staged
    # The staged value is the complete private candidate itself: a
    # projector refusal carries no released public value.
    _check(
        type(staged)
        in (
            AnswerOwnerHandoff,
            answer_result.InsufficientResultCandidate,
            answer_result.ProviderFailureCandidate,
            answer_result.AnswerResultRefused,
        )
    )
    _check(time.monotonic() < end)
    return staged
