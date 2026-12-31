"""Private bounded serving search operation over the accepted
serving input (objective 014,
PAR-014-SERVING-SEARCH-INPUT-CONSUMER-A).

Composes one private search operation from the exact accepted
serving input - the exact successful serving request handoff (the
reviewed ``private_online_serving_request_handoff.
handoff_accepted_request`` outcome) or the new input owner's exact
accepted serving input handoff (the reviewed
``private_online_serving_input.read_online_serving_input``
outcome), the matching trusted server request identity and the
original fixed end, the reviewed operator-configured serving
operation slots and the trusted existing search resources.  The
already admitted search entry
(``private_online_search_route.
_execute_admitted_online_search_route_admitted``) is the only
execution after the ownership cut: it receives the very same nominal
``OnlineRouteAdmission`` and typed request the handoff carries, so no
second application admission, no additional policy capture and no
extra result stage occur at this boundary - the ordinary owned
search, the one existing strict staging and the ordinary terminal
current-policy observation are the only work.

The input boundary precedes the slot cut: the exact accepted input
form (the exact successful serving request handoff type or the exact
accepted serving input handoff type, both carrying the genuine
envelope, typed route admission, original absolute end, request
identity and consumed prefix the existing search and slot owners
observe), the exact search envelope (the canonical search route kind
with its one admitted method) and the nominal ownership (the exact
admitted route outcome with the trusted search route, the exact
nominal typed search request, the exact nominal typed operation
admission and its exact bound policy record) are required before any
comparison, and on the input owner's form the exact body-route shape
is admitted before any slot or query work: the search route's
declared body length under its exact bounded integer shape, the exact
consumed prefix count bounded by that declared body, the exact
retained unconsumed suffix (the exact redacted bytes still owned by
the enclosing owner) and the implied body binding that a retained
nonempty suffix means the complete declared body was consumed from
the prefix.  The matching
trusted server request identity (exact str within the retained 1..128
bound, strictly UTF-8 encodable) and the exact original absolute
monotonic end (exact finite float within the remaining whole-request
ceiling, a definite observed expiry keeping the existing 504, a
malformed or over-ceiling end keeping the established generic
refusal) are checked against the bound values with the exact trusted
identity and end primitives required before their comparisons.  The
original binding - the exact route, the admitted typed request
reference, the bound operation and its bound policy record, the
request identity and the one original end the record still carries -
is captured before acquisition, and a foreign, incomplete or changed
binding fails without calling the search owner.

The ownership cut is the reviewed slot admission
(``private_online_serving_slots.admit_serving_operation``) over the
captured envelope and the operator-configured pool: the acquisition
and the execution share the one original monotonic end, the actual
owned slot is held through the synchronous work and the actual owned
cleanup - including an exceptional exit - and the exact slot is
released exactly once after cleanup, with the capacity recovered and
independent slots untouched.  The slot cut's own bounded recheck,
strict end and live-binding reconfirmation stay with the slot owner,
and the strict end plus the captured live bindings are reconfirmed
across the slot cut before the owned search and again before the
usable return, so a binding that drifted across the slot cut or
before the usable return keeps the existing fixed safe refusal and
withholds the successful bytes.  The actual slot refusal is projected
by the existing refusal mapper: a full pool produces the existing
429 admission/queue limit, a definite observed expiry the existing
504, and a wrong, incomplete or drifting binding the existing fixed
safe refusal, and the full-slot, invalid-input and expired cases do
not enter query work.

The final strict clock check runs after the actual owned cleanup: an
expiry during the cleanup withholds the successful bytes and keeps
the existing 504, while the released success is the existing complete
private search result with the correct server request identity, the
fixed safe status and the complete staged response bytes within the
trusted response byte ceiling.  The admitted search owner's genuine
terminal authority observation is preserved unchanged.  No HTTP
response, transport delivery, listener, answer or source dispatch or
service change is materialized here, and the trusted resource
ownership stays with the existing interfaces.  A non-Exception
BaseException propagates by identity with the scoped aliases cleared
from this entry's own frame on all exits, and no request content,
policy material, identity or slot state appears in any outward
value.  All synthetic and offline; the focused integration
witnesses are the only execution.  Baseline NOT_RUN.  DHA NONE.
"""

from __future__ import annotations

import math
import time

from . import private_online_http_envelope as hpe
from . import private_online_operation_admission as pooa
from . import private_online_refusal_wire as prw
from . import private_online_request as por
from . import private_online_request_body as rob
from . import private_online_route_admission as pra
from . import private_online_search_owner as poso
from . import private_online_search_route as psrt
from . import private_online_serving_input as psi
from . import private_online_serving_request_handoff as hsrf
from . import private_online_serving_slots as psl
from . import private_policy_request as ppr
from .citation_registry import MAX_REQUEST_ID
from .private_policy_request import _MAX_DEADLINE_MS

__all__ = [
    "execute_serving_search_operation",
]


def _live_binding_held(admission, route, request, operation, record,
                       request_id, end):
    # The captured live admission bindings: the exact original route,
    # the admitted typed request reference, the bound operation with
    # its bound policy record, the bounded server request identity
    # and the one original end the record still carries.  Read-only;
    # no policy observation.
    return (
        admission.route is route
        and admission.request is request
        and admission.operation is operation
        and operation.admission is record
        and admission.request_id == request_id
        and admission.end == end
        and record._end == end
    )


def execute_serving_search_operation(
    handoff, request_id, *, end, slots,
    originals, derived, store_root, encoder,
    composition, expected_snapshot_id, expected_generation,
    owners, grants, restrictions, template_id, policy,
    policy_observation, default_result_count, max_result_count,
    byte_ceiling,
):
    """Compose one private bounded serving search operation.

    The trusted serving owner supplies the exact accepted serving
    input over the search route - the exact successful serving
    request handoff or the exact accepted serving input handoff from
    the reviewed input owner - the matching trusted server request
    identity, the exact original absolute monotonic end, the
    operator-configured serving operation slots and the trusted
    existing search resources (the approved loaded original and
    derived stores and root, the expected selected pointer identity
    and generation, the exact opened resident encoder, the prepared
    bound composition, the count bounds and the trusted response
    byte ceiling).  The input boundary precedes the slot cut: the
    exact accepted input form, the exact search envelope and nominal
    ownership, the exact body-route shape on the input owner's form
    and the matching trusted identity and the exact original end are
    checked against the bound values before any expensive work, and
    the original binding is captured before acquisition.  The
    reviewed slot admission then decides whether the operation may
    hold one owned process-local slot under the same original end,
    and the already admitted search entry runs the very same nominal
    ``OnlineRouteAdmission`` and typed request through the normal
    owned search, the one existing strict staging and the ordinary
    terminal current-policy observation - no second application
    admission, no additional policy capture and no extra result
    stage.  The actual owned slot is held through the synchronous
    work and the actual owned cleanup, including an exceptional
    exit, and the exact slot is released exactly once after cleanup.
    The final strict clock check after the actual owned cleanup
    treats an expiry during the cleanup as the existing 504 and
    withholds the successful bytes.  The result is the existing
    complete private search result or the existing finite refusal
    value: the slot cut's full pool, definite expiry and generic
    refusal project through the existing refusal mapper to the
    existing 429, 504 and fixed safe refusal, a wrong, incomplete
    or drifting binding keeps the existing fixed safe refusal
    without calling the search owner, a definite observed expiry
    keeps the existing 504, and a non-Exception BaseException
    propagates by identity.  The handoff, the captured binding, the
    slot handle and every trusted input are cleared from this entry
    owner's own frame on all exits, and no request content, policy
    material, identity or slot state appears in any outward value.
    """
    result = None
    refusal = None
    slot = None
    envelope = None
    admission = None
    record = None
    consumed = None
    unconsumed = None
    request_identity = None
    bound_end = None
    bound_route = None
    bound_request = None
    bound_operation = None
    bound_record = None
    try:
        try:
            # The input boundary precedes the slot cut: the exact
            # accepted input form - the exact successful serving
            # request handoff type or the exact accepted serving
            # input handoff type - the exact search envelope and the
            # nominal ownership, with no comparison before the
            # exact types are admitted.
            if type(handoff) is not hsrf.ServingRequestHandoff \
                    and type(handoff) is not psi.ServingInputHandoff:
                raise pra.OnlineRouteRefused(pra._REFUSED)
            envelope = getattr(handoff, "envelope", None)
            if (type(envelope) is not hpe.AdmittedHTTPEnvelope
                    or envelope.route is not hpe.HTTPRouteKind.SEARCH
                    or type(envelope.method) is not str
                    or envelope.method !=
                    hpe.ROUTE_METHODS[hpe.HTTPRouteKind.SEARCH]):
                # The exact search envelope: the exact primitive
                # method carrying the route's one admitted value,
                # and a foreign envelope or another route kind
                # keeps the existing fixed safe refusal without
                # any downstream work.
                raise pra.OnlineRouteRefused(pra._REFUSED)
            admission = getattr(handoff, "route_admission", None)
            if type(admission) is not pra.OnlineRouteAdmission:
                # The nominal ownership: the body-free and foreign
                # outcomes carry no usable admitted route outcome.
                raise pra.OnlineRouteRefused(pra._REFUSED)
            # The trusted server request identity under the
            # existing bounded ID shape, verified before the match
            # against the bound value.
            if (type(request_id) is not str
                    or not 1 <= len(request_id) <= MAX_REQUEST_ID):
                raise pra.OnlineRouteRefused("request-id")
            encodable = True
            try:
                request_id.encode("utf-8", "strict")
            except UnicodeEncodeError:
                encodable = False
            if not encodable:
                # Emitted after the handler exits: no original
                # exception is retained.
                raise pra.OnlineRouteRefused("request-id")
            # The trusted exact finite float end and the remaining
            # whole-request ceiling, verified before any work: a
            # malformed or over-ceiling end keeps the established
            # generic refusal, and a definite observed expiry
            # keeps the existing 504.
            if type(end) is not float or not math.isfinite(end):
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if end - time.monotonic() > _MAX_DEADLINE_MS / 1000.0:
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if end - time.monotonic() <= 0.0:
                # A definite observed expiry before any work.
                raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
            # The bound route, server ID and original end: the
            # trusted search route only, the exact nominal typed
            # request and operation, and the exact supplied values
            # carried by the bound envelope and the recorded policy
            # end, with the exact trusted identity and end
            # primitives required before their comparisons.
            if admission.route is not rob.OnlineRoute.SEARCH:
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if type(getattr(admission, "request", None)) is not \
                    por.OnlineSearchRequest:
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if type(getattr(admission, "operation", None)) is not \
                    pooa.OnlineOperationAdmission:
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if type(admission.request_id) is not str:
                # The exact trusted identity primitive before any
                # comparison: a non-primitive identity keeps the
                # existing fixed safe refusal.
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if admission.request_id != request_id:
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if type(getattr(handoff, "end", None)) is not float:
                # The exact trusted end primitive before any
                # comparison: a non-primitive handoff end keeps the
                # existing fixed safe refusal.
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if handoff.end != end:
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if type(admission.end) is not float:
                # The exact trusted end primitive before any
                # comparison: a non-primitive bound end keeps the
                # existing fixed safe refusal.
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if admission.end != end:
                raise pra.OnlineRouteRefused(pra._REFUSED)
            record = admission.operation.admission
            if type(record) is not ppr.PolicyRequestAdmission:
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if type(record._end) is not float:
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if record._end != end:
                raise pra.OnlineRouteRefused(pra._REFUSED)
            # The exact input form and body-route shape on the
            # input owner's form, admitted before any slot or query
            # work: the search route's declared body length under
            # its exact bounded integer shape, the exact consumed
            # prefix count bounded by that declared body, the exact
            # retained unconsumed suffix bytes still owned by the
            # enclosing owner, and the implied body binding - a
            # retained nonempty suffix means the complete declared
            # body was consumed from the prefix.
            if type(handoff) is psi.ServingInputHandoff:
                declared = getattr(
                    envelope, "body_length", None)
                if type(declared) is not int or declared < 0:
                    # The declared body length under its exact
                    # bounded integer shape before any comparison.
                    raise pra.OnlineRouteRefused(pra._REFUSED)
                consumed = getattr(
                    handoff, "consumed_prefix_bytes", None)
                if type(consumed) is not int \
                        or not 0 <= consumed <= declared:
                    raise pra.OnlineRouteRefused(pra._REFUSED)
                unconsumed = getattr(
                    handoff, "unconsumed_suffix", None)
                if type(unconsumed) is not bytes:
                    raise pra.OnlineRouteRefused(pra._REFUSED)
                if unconsumed and consumed != declared:
                    # A retained nonempty suffix implies the
                    # complete declared body was consumed from the
                    # prefix: a shorter prefix with bytes retained
                    # is an inconsistent body observation.
                    raise pra.OnlineRouteRefused(pra._REFUSED)
            # The original binding captured before acquisition: the
            # exact route, the admitted typed request reference, the
            # bound operation and its bound policy record, the
            # request identity and the one original end, which the
            # slot cut and the terminal release must still hold.
            bound_route = admission.route
            bound_request = admission.request
            bound_operation = admission.operation
            bound_record = record
            request_identity = request_id
            bound_end = end
            # The reviewed slot cut over the captured envelope and
            # the operator-configured pool under the same original
            # end: the actual owned slot, or the fixed
            # content-free slot outcome.
            token = psl.admit_serving_operation(admission, slots)
            if type(token) is not psl.ServingOperationSlot:
                # The actual slot refusal: projected by the existing
                # refusal mapper to the existing 429, 504 or fixed
                # safe refusal, with no query work.
                refusal = token
            else:
                slot = token
                # The acquisition and the execution share the one
                # original monotonic end: the strict end and the
                # captured live bindings reconfirmed across the
                # slot cut, so a definite observed expiry or a
                # changed binding fails before the owned search.
                if not time.monotonic() < end:
                    raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
                if not _live_binding_held(
                        admission, bound_route, bound_request,
                        bound_operation, bound_record,
                        request_identity, bound_end):
                    # A binding that drifted across the slot cut:
                    # the existing fixed safe refusal, never the
                    # replacement value.
                    raise pra.OnlineRouteRefused(pra._REFUSED)
                # The already admitted search entry with the very
                # same nominal OnlineRouteAdmission and typed
                # request: the normal owned search, the one
                # existing strict staging and the ordinary terminal
                # current-policy observation, the only work after
                # the ownership cut.
                result = psrt._execute_admitted_online_search_route_admitted(
                    admission, request_id, end=end,
                    max_result_count=max_result_count,
                    originals=originals,
                    derived=derived,
                    store_root=store_root,
                    encoder=encoder,
                    composition=composition,
                    expected_snapshot_id=expected_snapshot_id,
                    expected_generation=expected_generation,
                    owners=owners,
                    grants=grants,
                    restrictions=restrictions,
                    template_id=template_id,
                    policy=policy,
                    policy_observation=policy_observation,
                    default_result_count=default_result_count,
                    byte_ceiling=byte_ceiling,
                )
                # The captured live bindings reconfirmed before the
                # usable return: a changed live binding keeps the
                # existing fixed safe refusal and withholds the
                # successful bytes.
                if not _live_binding_held(
                        admission, bound_route, bound_request,
                        bound_operation, bound_record,
                        request_identity, bound_end):
                    raise pra.OnlineRouteRefused(pra._REFUSED)
        except pra.OnlineRouteRefused as exc:
            # The existing attributable route refusal with its
            # fixed cause: the shared mapper projects it to its
            # fixed wire value, the definite deadline expiry
            # keeping 504.
            refusal = exc
        except poso.OnlineSearchOwnerError:
            # An ambiguous owner refusal: the existing safe generic
            # route failure, no inferred cause and no released
            # partial public value.
            refusal = pra.OnlineRouteRefused("route")
        except Exception:
            # Any other ordinary phase failure: the existing safe
            # generic route failure, no original exception
            # retained.
            refusal = pra.OnlineRouteRefused("route")
        # Project the attributable refusal through the already
        # established shared mapper; a non-Exception BaseException
        # has already propagated by identity through the outer span.
        if refusal is not None:
            result = prw.project_route_refusal(refusal, request_id)
            refusal = None
    finally:
        # The actual owned cleanup: the exact slot is released
        # exactly once after cleanup, including an exceptional exit,
        # with the capacity recovered and independent slots
        # untouched, and the handoff, the captured binding, the slot
        # handle and every trusted input are cleared from this entry
        # owner's own frame on success and on every failure, without
        # changing the fixed content-free wire values or the identity
        # propagation of a non-Exception BaseException, where this
        # frame can survive in the traceback.
        if slot is not None:
            slot.release()
        handoff = None
        envelope = None
        admission = None
        record = None
        consumed = None
        unconsumed = None
        slot = None
        request_identity = None
        bound_end = None
        bound_route = None
        bound_request = None
        bound_operation = None
        bound_record = None
        originals = None
        derived = None
        store_root = None
        encoder = None
        composition = None
        expected_snapshot_id = None
        expected_generation = None
        owners = None
        grants = None
        restrictions = None
        template_id = None
        policy = None
        policy_observation = None
        default_result_count = None
        max_result_count = None
        byte_ceiling = None
        slots = None
    # The final strict clock check after the actual owned cleanup:
    # a definite observed expiry during the cleanup withholds the
    # successful bytes and keeps the existing 504.
    if (type(result) is psrt.OnlineSearchRouteResult
            and not time.monotonic() < end):
        return prw.project_route_refusal(
            pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED), request_id)
    return result
