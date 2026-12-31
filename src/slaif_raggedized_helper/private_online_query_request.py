"""Private bounded retained query composition for the already admitted
trusted online search or answer request over an active borrowed enriched
pin (objective 014).

One private composition between the factory-produced route admission
(``private_online_route_admission.OnlineRouteAdmission``) and the
existing bounded fixed-end retained query entry
(``raw_snapshot_query._search_retained_rerank_data_fixed_end``) for the
already admitted trusted online search or answer request and the active
borrowed enriched pin owned by its caller.  The actual typed question,
the owning route operation, the effective narrowing and the optional
product of the admitted request drive the one retained query: the exact
trusted route operation pair for the admitted route, the typed corpus
and product-version narrowing composed into one owned restriction
snapshot through the reviewed query restriction composition, the
reviewed current query provider prepared from the exact policy
admission, the narrowed scope and the held source, and the exact strict
UTF-8 optional product carried unchanged into the reviewed private
product hybrid path when present.  The request limits and the retrieval
controls are derived from the trusted serving profile: the prepared
bound state of the normal retained rerank path (the fixed trusted
setup's profile readiness report, warmed observation, native identity
block, bound client and approved dispatch), whose request data selects
or supplies no collaborator.  The request cannot supply a collaborator,
grants, store, model identity, worker transport or a replacement
absolute end: the one original absolute monotonic end is the
admission's own, carried unchanged across the existing fixed-end
retained query and its bound rerank result.

The envelope coherence completes before any work: the exact factory
envelope with the exact typed request shape bound to its route, the
exact bounded policy operation admission holding the exact legacy
request admission record created in this process and not latched
invalid, the exact trusted route operation pair for the admitted
route, the active borrowed enriched pin, the exact opened resident
encoder and the exact opened stores, the trusted serving profile with
the trusted route request ID bound to its prepared rerank
composition's exact request ID, and the admission's unchanged owned
end - equal to the retained record's own end - within the existing
whole-request ceiling are admitted before any policy work, and the
record's detached granted operations are bound to the matched
principal's admitted operations in the verified selected policy as
the last pre-provider step, with the same original end re-checked
after that re-admission.  The composition
performs one retained query under the existing conservative
affected-partition check, keeps the validated current authority through
embedding, ranking, native pair exposure, actual dispatch and result
release, preserves the ordinary no-product path and the honest empty
outcome, and the result remains a bounded internal composition: the
caller retains pin ownership for its next original-evidence boundary,
and the composition closes no owner and performs no source release.
The retained entry's typed scope-unavailable outcome stays distinct;
every other ordinary failure is the retained entry's fixed content-free
refusal carrying no caught cause or context.  No public API, API
response projection, scope widening, live service or gateway
generation is added.  All synthetic and offline; the focused
integration witnesses are the only execution.  Baseline NOT_RUN.
DHA NONE.
"""

from __future__ import annotations

import math
import os
import time

from . import derived_store, query_embedding
from . import private_online_operation_admission as operation_admission
from . import private_online_query_authority as query_authority
from . import private_online_query_restrictions as query_restrictions
from . import private_online_request as online_request
from . import private_online_request_body as request_body
from . import private_online_route_admission as route_admission_module
from . import private_policy_pin_eligibility as pin_eligibility
from . import private_policy_request as policy_request
from . import raw_snapshot_pin as pin
from . import raw_snapshot_query as query
from . import source_admission


def _check(value):
    if not value:
        raise ValueError


def _execute_admitted_online_query_route(
    route_admission,
    owner,
    originals,
    derived,
    store_root,
    encoder,
    *,
    composition,
):
    """One private retained query for the already admitted trusted
    online search or answer request over the active borrowed enriched
    pin owned by the caller.

    Takes the factory-produced route admission of
    ``private_online_route_admission._admit_online_route_request_fixed_end``,
    the borrowed active pin, the exact opened original and derived
    stores and root, the exact opened resident encoder and the prepared
    bound state of the normal retained rerank path, all supplied by the
    operator-owned profile; the admission supplies the one original
    absolute monotonic end, and the request supplies none of the
    stores, encoder, profile, collaborator, grants, model identity,
    worker transport or end.  The exact envelope, request shape,
    operation admission and legacy record types, the exact trusted
    route operation pair for the admitted route, the creator and
    record state, and the admission's end equal to the retained
    record's own end within the existing whole-request ceiling are
    admitted before any policy work; the request limits and
    retrieval controls are then derived from the trusted serving
    profile, the trusted route request ID is bound to the prepared
    rerank composition's exact request ID under the existing trusted
    request-ID admission, and the record's detached granted
    operations are bound to the matched principal's admitted
    operations in the verified selected policy through the reviewed
    isolated policy snapshot, with the fixed route pair covered by
    that principal, as the last pre-provider step; the same original
    end is checked again after that re-admission, before provider
    preparation, and the present effective typed narrowing is
    composed into one owned
    restriction snapshot (an omitted narrowing retains the existing
    permission semantics and introduces no restriction), and the
    reviewed current query provider is prepared from the
    exact policy admission, the narrowed scope and the held source, and
    the one retained query runs under the existing conservative
    affected-partition check with the same original end across the
    existing fixed-end retained query and its bound rerank result.
    The retained entry's typed scope-unavailable and local rerank
    connect outcomes survive this admission boundary. Other ordinary
    failures use the fixed content-free refusal. The local connect
    outcome carries no caught cause or context.
    The caller retains exclusive pin ownership; this grants no query
    authority beyond the admission's own.
    """
    result = None
    refusal = None
    try:
        result = _execute(
            route_admission,
            owner,
            originals,
            derived,
            store_root,
            encoder,
            composition,
        )
    except query._RetainedRerankWorkerUnavailable:
        refusal = query._RetainedRerankWorkerUnavailable()
    except query.ScopeUnavailableError as exc:
        # The retained entry's typed scope-unavailable outcome,
        # preserved unchanged, carried across this composition with
        # no caught cause or context.
        exc.__context__ = None
        refusal = exc
    except Exception:
        # Every other ordinary failure is the fixed content-free
        # refusal, carrying no caught cause or context.
        refusal = query.PinnedQueryError("pinned query refused")
    if refusal is not None:
        raise refusal
    return result


def _execute(
    route_admission,
    owner,
    originals,
    derived,
    store_root,
    encoder,
    composition,
):
    # The exact factory-produced envelope, before any work: the
    # exact route envelope with the exact typed request shape bound
    # to the admitted route, its exact bounded policy operation
    # admission holding the exact legacy request admission record,
    # created in this process and not latched invalid, whose exact
    # trusted route operation pair - the owner binding for the
    # admitted route, including sources:read - is the fixed binding
    # for that route, under the admission's one original absolute
    # monotonic end.
    _check(type(route_admission) is route_admission_module.OnlineRouteAdmission)
    _check(type(route_admission.route) is request_body.OnlineRoute)
    request = route_admission.request
    if route_admission.route is request_body.OnlineRoute.SEARCH:
        _check(type(request) is online_request.OnlineSearchRequest)
    else:
        _check(type(request) is online_request.OnlineAnswerRequest)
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
    # monotonic end are admitted before any policy work: the exact
    # legacy record created in this process, not latched invalid,
    # whose own end the envelope carries unchanged within the
    # existing whole-request ceiling; no separate end is taken.
    _check(os.getpid() == record._owner_pid)
    _check(record._invalid is False)
    end = route_admission.end
    _check(type(end) is float and math.isfinite(end))
    _check(end == record._end)
    _check(0 < end - time.monotonic() <= 120000 / 1000.0)
    # The active borrowed enriched pin owned by the caller, the
    # exact opened resident encoder and the exact opened stores:
    # the request supplies none of these.
    _check(type(owner) is pin.PinOwner)
    _check(owner.state == "ACTIVE")
    _check(type(encoder) is query_embedding.ResidentQueryEncoder)
    _check(encoder._state == "open")
    _check(type(originals) is source_admission.OriginalStore)
    _check(type(derived) is derived_store.Store)
    _check(type(store_root) is str and store_root)
    # The request limits and retrieval controls are derived from the
    # trusted serving profile: the prepared bound state validates the
    # fixed trusted setup's profile readiness report, warmed
    # observation, native identity block and bound client before any
    # query work, and the request supplies no limit, collaborator or
    # control of its own.
    controls = query._normal_rerank_controls(composition)
    # The trusted route request ID is bound to the prepared rerank
    # composition's exact request ID under the existing trusted
    # request-ID admission: the one admitted identity carries
    # through the kernel and the private dispatch, and a
    # disagreeing bound context refuses before any provider or
    # kernel work.
    route_admission_module._admit_request_id(route_admission.request_id)
    _check(route_admission.request_id == controls.request_id)
    # The last pre-provider step: the detached granted operations
    # are bound to the matched principal of the verified selected
    # policy: the reviewed isolated snapshot re-admits the
    # admission's retained policy and verifies its exact semantic
    # identity, and the matched principal's admitted operations are
    # the anchor the record's detached tuple must equal, covering
    # the fixed route pair.
    try:
        policy_snapshot = pin_eligibility._isolated_policy_snapshot(record)
    except Exception:
        policy_snapshot = None
    _check(policy_snapshot is not None)
    matched = next(
        (principal for principal in policy_snapshot.principals
         if principal.principal_id == record.principal_id),
        None,
    )
    _check(matched is not None)
    _check(record.operations == matched.operations)
    _check(
        set(operation.required_operations) <= set(matched.operations))
    # The same original end is checked again after the selected
    # policy re-admission, before provider preparation: the
    # re-admission may consume remaining budget, and a crossed end
    # refuses before any provider or kernel work.
    _check(type(end) is float and math.isfinite(end))
    _check(end == record._end)
    _check(0 < end - time.monotonic() <= 120000 / 1000.0)
    # The effective narrowing: the typed corpus filter and the
    # product-version singleton, canonicalized for the restriction
    # consumer; an omitted field retains the existing permission
    # semantics.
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
    # One owned restriction snapshot from the exact policy admission
    # and the present effective narrowing: a present narrowing is
    # composed through the reviewed composition, an omitted narrowing
    # retains the existing permission semantics and introduces no
    # restriction, and the existing trusted restrictions are omitted.
    snapshot = None
    if corpora is not None or versions is not None:
        snapshot = query_restrictions.compose_query_restrictions(
            record, None,
            query_restrictions.QueryRestrictionNarrowing(corpora, versions)
        )
    # The reviewed current query provider from the exact policy
    # admission, the narrowed scope and the held source: no deadline,
    # caller callback, selector or grants; the one original end is
    # never reset or extended.
    provider = query_authority.prepare_online_query_authority(
        record,
        owner,
        question=request.question,
        restrictions=snapshot.restrictions if snapshot is not None else None,
    )
    # One retained query under the existing conservative
    # affected-partition check: the same original end is carried
    # unchanged across the existing fixed-end retained query and its
    # bound rerank result, and the ordinary no-product path and the
    # honest empty outcome are preserved.
    return query._search_retained_rerank_data_fixed_end(
        originals,
        derived,
        store_root,
        owner,
        encoder,
        request.question,
        provider,
        end=end,
        composition=composition,
        product=request.product,
        policy_admission=record,
    )
