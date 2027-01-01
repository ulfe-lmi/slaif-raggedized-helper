"""Private bounded search-owner composition over the already admitted
trusted online search request (objective 014).

One private bounded handoff from the factory-produced search route
admission (``private_online_route_admission.OnlineRouteAdmission``) to
the private search result DTO (``private_online_search_result.
SearchResponse``): it composes, under the real already admitted SEARCH
envelope, one guarded enriched pin owned by this owner, the reviewed
admitted retained query
(``private_online_query_request._execute_admitted_online_query_route``),
the search-only current evidence authority provider
(``private_online_evidence_authority.prepare_online_evidence_authority``),
the actual ranked original groups
(``private_ranked_originals.project_ranked_originals``) and the
existing search response projector
(``private_online_search_result.project_search_response``).  The
route's exact request ID, question, typed narrowing, selected operation
and original absolute end bind the whole operation: the exact factory
envelope with the exact search request shape bound to the search
route, the exact bounded policy operation admission holding the exact
legacy request admission record created in this process and not latched
invalid, the exact trusted search route operation pair including
sources:read, the creator and record state, and the admission's own
end within the existing whole-request ceiling are admitted before any
work.  Only the trusted serving owner supplies the approved loaded
original and derived stores and root, the expected selected pointer
identity and generation, the exact opened resident encoder and the
prepared bound state of the normal retained rerank path (the trusted
profile whose request data selects or supplies no collaborator), the
exact configured default and ceiling for result count, and the
established bounded admitted resource declarations for the guarded pin
start; the request supplies none of these, and the route may narrow
the hit count only through its existing typed limit, already admitted
against the configured ceiling.  The existing normal hybrid path and
the actual eligible configured RRF-only fallback are the prepared
bound state's own, with the authorized fixed degradation label
preserved on the projected response.

The same effective typed narrowing is composed exactly as the reviewed
retained query composes it, through the reviewed query restriction
composition from the exact policy admission, so the search-only
current evidence provider carries the retained query's admitted
authority as its nominal restriction: the projected source scope
matches the retained query's admitted authority under the original
end, including the ordinary no-filter identity and its separate
product filter, while the product itself stays the reviewed private
product hybrid path's own selection over the same held catalog.  The
exact held snapshot and the same original absolute end are carried
into the original projection with no relative reset, and the actual
ranked original groups release only under the provider's own reviewed
boundaries.  The genuine successful empty query returns the existing
empty search response without an original read: no evidence provider
is prepared and no ranked-original projection runs for the distinct
empty interaction.  The actual observed worker timings and the fixed
degradation label pass through the existing projector unchanged, with
no new telemetry claim and no extra retrieval or generation: the
operation performs exactly one guarded pin start, one retained query,
one evidence-provider preparation (only for a nonempty stage), one
ranked-original projection (only for a nonempty stage) and one
response projection.

The owner owns the pin and closes it exactly once with the existing
context-managed interrupt semantics: the guarded pin start itself
runs under the same context, so the start's own failure cleanup is
the idempotent close's no-op case and a pending start cleanup is
retried by the same close, and the complete projected response is
staged while the pin is still active, released only after the owned
closure, a genuine terminal current policy - the admission record's
one genuine recheck under the remaining original end - and the
original deadline, with the exact bound admission still carrying the
original end captured before the acquisition, checked before that
recheck and again at the final decision.  An attributable local worker
connect refusal survives successful owned closure.  Other failures at
any phase - a refused envelope, a refused guarded pin start, the
retained entry's
refusal or scope-unavailable outcome, a refused evidence provider or
ranked-original projection, a projector refusal, a failed owned
closure, a changed or unavailable terminal policy or a crossed
original deadline - is one fixed content-free
:class:`OnlineSearchOwnerError` carrying no caught cause or context
and no released partial public value; a non-Exception BaseException
propagates by identity, preserving interruption and cleanup semantics.
This lane stops at the private search result DTO: response
serialization, answer generation, public transport, representative
qualification and operations are separate.  No public API, API
response projection beyond the existing projector, scope widening,
live service or gateway generation is added.  All synthetic and
offline; the focused integration witnesses are the only execution.
Baseline NOT_RUN.  DHA NONE.
"""

from __future__ import annotations

import math
import os
import time

from . import derived_store, query_embedding
from . import private_online_evidence_authority as evidence_authority
from . import private_online_operation_admission as operation_admission
from . import private_online_query_request as query_request
from . import private_online_query_restrictions as query_restrictions
from . import private_online_request as online_request
from . import private_online_request_body as request_body
from . import private_online_route_admission as route_admission_module
from . import private_online_search_result as search_result
from . import private_policy_request as policy_request
from . import private_ranked_originals as ranked_originals
from . import raw_snapshot_pin as pin
from . import raw_snapshot_query as query
from . import source_admission

_ERROR_MESSAGE = "private online search owner refused"
_SCOPE_UNAVAILABLE = object()


class OnlineSearchOwnerError(ValueError):
    """Fixed, input-free private online-search-owner refusal."""

    def __init__(self):
        super().__init__(_ERROR_MESSAGE)


class _OnlineSearchWorkerUnavailable(OnlineSearchOwnerError):
    """The admitted query observed local worker loss and released its pin."""


def _check(value):
    if not value:
        raise ValueError


def _execute_admitted_online_search_owner(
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
    default_result_count,
    max_result_count,
):
    """One private bounded search owner for the already admitted
    trusted online search request.

    Takes the factory-produced search route admission of
    ``private_online_route_admission._admit_online_route_request_fixed_end``
    and the trusted serving owner's exact approved loaded stores and
    root, the expected selected pointer identity and generation, the
    exact opened resident encoder, the prepared bound state of the
    normal retained rerank path, the exact configured default and
    ceiling for result count and the established bounded admitted
    resource declarations; the admission supplies the one original
    absolute monotonic end and the request supplies none of the stores,
    encoder, profile, collaborator, pointer, generation, end, loader
    context or count.  The exact search envelope, request shape,
    operation admission and legacy record types, the exact trusted
    search route operation pair, the creator and record state, the
    admission's end equal to the retained record's own end within the
    existing whole-request ceiling, the prepared bound state's exact
    request ID bound to the trusted route request ID, and the result
    count bounds are admitted before any work, and the route's existing
    typed limit - already admitted against the configured ceiling -
    narrows the hit count, the configured default applying when the
    limit is omitted.  The one guarded enriched pin start then owns the
    pin under the same original end, the reviewed admitted retained
    query runs over it, the search-only current evidence provider is
    prepared from the exact policy operation admission and the held pin
    with the same effective typed narrowing as the retained query's
    admitted authority, the actual ranked original groups are released
    under the same held snapshot and original end, and the existing
    search response projector stages the complete projected response
    over the trusted request ID. Exact query scope unavailability
    yields a dedicated outcome after confirmed pin closure and proceeds
    to the route's terminal authorization check.  The guarded pin start and the owned
    work run under the pin's own context, which closes the pin
    exactly once on every exit with the existing context-managed
    interrupt semantics, the idempotent close being a no-op after the
    start's own failure cleanup and retrying a pending start cleanup,
    and the staged response is released only after the owned closure,
    the exact bound admission still carrying the original end
    captured before the acquisition (checked before the recheck and
    again at the final decision), the admission record's one genuine
    terminal current-policy recheck under the remaining original end
    and the original deadline.  Other ordinary failures use the fixed
    content-free refusal carrying no caught cause or context and no
    released partial public value; a non-Exception BaseException
    propagates by identity. A successful search returns the private
    search result DTO. The scope unavailable outcome and an attributable
    local worker connect refusal require confirmed pin closure.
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
            default_result_count,
            max_result_count,
        )
    except _OnlineSearchWorkerUnavailable:
        refusal = _OnlineSearchWorkerUnavailable()
    except Exception:
        # Other ordinary failures is the fixed content-free refusal,
        # carrying no caught cause or context and no released partial
        # public value; a non-Exception BaseException has already
        # propagated by identity.
        refusal = OnlineSearchOwnerError()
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
    default_result_count,
    max_result_count,
):
    # The exact factory-produced search envelope, before any work:
    # the exact route envelope with the exact search request shape
    # bound to the search route, its exact bounded policy operation
    # admission holding the exact legacy request admission record,
    # created in this process and not latched invalid, whose exact
    # trusted search route operation pair - the owner binding for the
    # search route, including sources:read - is the fixed binding for
    # that route, under the admission's one original absolute
    # monotonic end.
    _check(type(route_admission) is route_admission_module.OnlineRouteAdmission)
    _check(type(route_admission.route) is request_body.OnlineRoute)
    _check(route_admission.route is request_body.OnlineRoute.SEARCH)
    request = route_admission.request
    _check(type(request) is online_request.OnlineSearchRequest)
    _check(request.route == route_admission.route)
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
    # through the kernel, the original projection and the projector.
    route_admission_module._admit_request_id(route_admission.request_id)
    _check(route_admission.request_id == controls.request_id)
    # The exact configured default and ceiling for result count, and
    # the route's existing typed limit admitted against the same
    # ceiling: the limit narrows the hit count, the configured
    # default applies when the limit is omitted.
    _check(
        type(default_result_count) is int
        and type(default_result_count) is not bool
        and default_result_count >= 1
    )
    _check(
        type(max_result_count) is int
        and type(max_result_count) is not bool
        and max_result_count >= 1
    )
    _check(default_result_count <= max_result_count)
    limit = request.limit
    if limit is not None:
        _check(
            type(limit) is int
            and type(limit) is not bool
            and 1 <= limit <= max_result_count
        )
    count = default_result_count if limit is None else limit
    # The established bounded admitted resource declarations for the
    # guarded pin start, passed unchanged to its existing bounded
    # admission.
    _check(callable(policy_observation))
    # The same effective typed narrowing the reviewed retained query
    # composes from the exact policy admission: one owned restriction
    # snapshot through the reviewed composition, an omitted
    # narrowing retaining the existing permission semantics, carried
    # into the search-only evidence provider so the projected source
    # scope keeps the retained query's admitted authority under the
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
    # ordinarily: the retained query, the search-only evidence
    # provider, the actual ranked original groups and the existing
    # response projector run while the pin is active, and the staged
    # response is released only after the owned closure.
    owner = pin.PinOwner()
    staged = None
    worker_unavailable = False
    scope_unavailable = False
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
        except query._RetainedRerankWorkerUnavailable:
            # Normal context exit lets a close failure keep the generic outcome.
            worker_unavailable = True
        except query.ScopeUnavailableError as exc:
            if type(exc) is not query.ScopeUnavailableError:
                raise
            # A normal exit confirms pin closure before the route can observe this outcome.
            scope_unavailable = True
        else:
            # The search-only current evidence provider and the actual
            # ranked original groups under the exact held snapshot and
            # the same original end; the genuine successful empty query
            # releases the distinct empty result without an original
            # read, no provider preparation and no ranked-original
            # projection.
            if result.stage is None:
                released = ranked_originals.RankedOriginalEmpty(
                    ranked_originals.KIND_EMPTY
                )
            else:
                provider = (
                    evidence_authority.prepare_online_evidence_authority(
                        operation,
                        owner,
                        restrictions=evidence_restrictions,
                    )
                )
                released = ranked_originals.project_ranked_originals(
                    result,
                    originals,
                    derived,
                    store_root,
                    owner,
                    provider,
                    count=count,
                    end=end,
                )
            # The existing search response projector over the trusted
            # request ID stages the complete projected response.
            staged = search_result.project_search_response(
                route_admission.request_id, result, released
            )
    if worker_unavailable:
        raise _OnlineSearchWorkerUnavailable()
    if scope_unavailable:
        # The shared route performs the terminal binding, policy and deadline checks.
        return _SCOPE_UNAVAILABLE
    # Release only after the owned closure: the exact bound admission
    # still carries the original end captured before the acquisition
    # - checked before the real terminal recheck and again at the
    # final decision, so a changed bound record end releases no
    # staged response - and the original deadline holds while the
    # genuine terminal current policy, the admission record's one
    # genuine recheck under the remaining original end, still matches
    # the captured selected publication.
    _check(type(end) is float and math.isfinite(end))
    _check(record._end == end)
    _check(time.monotonic() < end)
    remaining_ms = int((end - time.monotonic()) * 1000)
    _check(1 <= remaining_ms <= 120000)
    terminal = record.recheck(deadline_ms=remaining_ms)
    _check(terminal is True)
    _check(time.monotonic() < end)
    _check(record._invalid is False)
    _check(record._end == end)
    # The staged value is the complete projected response itself: a
    # projector refusal carries no released public value.
    _check(type(staged) is search_result.SearchResponse)
    return staged
