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

The normal connected path adds the bounded readiness decision at
the pre-slot boundary over the retained admitted policy
publication epoch, the trusted expected search snapshot identity
and the separately trusted serving observations, projected
through the existing combined readiness projection with no
additional policy capture or reread at this boundary: the
decision is required even when a trusted observation is absent,
the refused or unavailable readiness keeps the exact fixed
profile-unavailable application response with zero slot or query
work, the malformed already-bound retained selection keeps the
existing input refusal, and the definite crossing of the same
original end after the readiness evaluation is fully complete
keeps the owner's definite deadline projection for every
outcome.  The exact current exported function and its signature
are preserved for direct trusted search calls, the private
connected entry shares this entry's existing body and always
evaluates the readiness decision before the slot, and the
trusted observation references clear from the connected entry's
own frame on all exits with a non-Exception interruption
propagating by identity.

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

The private connected entry admits one further optional paired
caller-held custody form at the same leaf: the exact redacted
caller-retained custody owner and the exact nominal typed
serving-store roots role block, admitted together at the input
boundary, where the trusted snapshot root must equal the
declaration's exact snapshots string and no legacy mode member may
be present - a foreign or partial form, a mismatched snapshot root
or a mixed new and legacy mode keeps the existing fixed generic
route result before any slot, runtime or store work.  A ready
custody operation reserves the custodian after the readiness
decision and the validated mode, before the existing slot: a
retained pending custody, an active competing call or a reentrant
claim keeps the same fixed result with no wait, no second
attachment and no slot or store work, and a bounded slot-limit
refusal releases the reservation without creating a pair.  Only
after the actual slot, the original-end and live-binding checks and
any existing per-request rerank binding does the leaf construct one
fresh empty pair under the exact captured operation end and attach
it to the custodian before the first typed open; the attached pair
supplies both genuine typed existing-store opens from the typed
declaration's approved roots, and the normal freshness, pin,
reranked query and evidence, staging and terminal observation run
unchanged.  Across each exit the existing pair cleanup runs once
when acquired, before the independent slot cleanup, the acquisition
owner keeps its own partial-open rollback, the original cutoff
still gates any released result, and the finalizer reconciles the
exact attached pair from the actual attached-store states, detaches
a confirmed clean pair, releases the reservation and clears the
owning frame's trusted references through interruption while the
earliest actual interruption keeps its identity.  A confirmed
clean pair clears the custody slot, and a known-open or uncertain
attached pair stays reachable from the original caller object for
the one explicit quiescent caller retry, which frees only the same
held pair on a confirmed clean result.  The existing borrowed and
explicit-pair inputs and their behavior stay unchanged, and the
public entry's signature stays unchanged.
"""

from __future__ import annotations

import math
import time

from . import config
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
from . import private_online_serving_status as pss
from . import private_online_serving_stores as stores
from . import private_policy_request as ppr
from . import raw_snapshot_publication as publication
from . import raw_snapshot_query as query
from .citation_registry import MAX_REQUEST_ID
from .policy_selection import PolicySelection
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


def _connected_search_readiness_gate(record, request_id, end,
                                     expected_snapshot_id,
                                     selection, snapshot, gateway,
                                     profile, fallback):
    # The combined readiness decision of the connected search
    # arm at the owner's pre-slot boundary, over the retained
    # admitted policy publication epoch, the trusted expected
    # search snapshot identity and the separately trusted
    # serving observations.  The bound policy record's retained
    # selected policy selection is re-admitted with the exact
    # nominal type and the exact nominal
    # selected-publication generation shape before the
    # publication epoch is read: a malformed already-bound
    # retained selection keeps the existing input refusal.  The
    # server's ordinary online selection, the exact expected
    # search snapshot identity and the combined readiness
    # projection over the one fixed-end policy observation
    # decide the release: the exact nominal readiness result
    # type is checked before any status observation - a foreign
    # readiness-shaped result keeps the fixed unavailable
    # response without a property read - and the exact built-in
    # string equal in value to the reviewed ready constant is
    # required before release.  The refused or unavailable
    # readiness - the well-formed unavailable projection, the
    # missing or malformed trusted readiness, the partially
    # initialized trusted observation, the mode outside the
    # ordinary online mode and the incomplete nominal readiness
    # result - keeps the exact fixed profile-unavailable
    # application response with zero slot or query work, and the
    # definite crossing of the same original end after the
    # readiness evaluation is fully complete keeps the owner's
    # definite deadline projection for every outcome, with no
    # cause, context or diagnostic escaping the gate.
    selection_record = None
    generation = None
    outcome = None
    result = None
    status = None
    try:
        try:
            selection_record = getattr(record, "selection", None)
            if type(selection_record) is not PolicySelection:
                raise pra.OnlineRouteRefused(pra._REFUSED)
            generation = getattr(selection_record, "generation", None)
            if type(generation) is not int or generation < 1:
                raise pra.OnlineRouteRefused(pra._REFUSED)
        except AttributeError:
            # An unobserved bound-record member keeps the existing
            # input refusal.
            raise pra.OnlineRouteRefused(pra._REFUSED)
        ready = False
        try:
            if (type(selection) is pss.ServingStatusSelection
                    and type(selection.serving_mode) is str
                    and selection.serving_mode == pss.SERVING_MODE_ONLINE
                    and type(expected_snapshot_id) is str
                    and type(selection.snapshot_id) is str
                    and expected_snapshot_id ==
                    selection.snapshot_id):
                outcome = pss.project_readiness(
                    selection, snapshot=snapshot,
                    policy=pss.PolicyObservation(generation, True),
                    gateway=gateway, profile=profile,
                    fallback=fallback)
                # The exact nominal readiness result before
                # any member is observed: a foreign
                # readiness-shaped result keeps the fixed
                # unavailable response without a property
                # read.  The status is captured once after the
                # exact nominal outcome check and compared
                # against the reviewed ready constant.
                if type(outcome) is pss.ReadinessOutcome:
                    status = outcome.status
                    ready = type(status) is str \
                        and status == pss.READINESS_READY
        except Exception:
            # A missing or malformed trusted readiness
            # observation, a partially initialized trusted
            # observation, or an incomplete projection: the
            # fixed unavailable application response, no
            # observation detail.
            ready = False
        # The same original end, checked immediately before
        # the release, after the readiness evaluation is fully
        # complete: the definite crossing keeps the owner's
        # definite deadline projection for every outcome.
        if time.monotonic() >= end:
            raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
        if not ready:
            result = prw.make_profile_unavailable_refusal(request_id)
        return result
    finally:
        # The gate's own trusted observation references keep
        # their bounded lifetime inside this frame: every held
        # reference, including the extracted status member,
        # clears on every exit, whether the non-Exception
        # interruption survives in the traceback from the
        # projection or from the cutoff observation, with zero
        # later slot or query work.
        selection = None
        snapshot = None
        gateway = None
        profile = None
        fallback = None
        record = None
        expected_snapshot_id = None
        selection_record = None
        generation = None
        outcome = None
        result = None
        status = None
        request_id = None
        end = None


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
    try:
        return _execute_search_operation_body(
            handoff, request_id, end=end, slots=slots,
            originals=originals, derived=derived,
            store_root=store_root, encoder=encoder,
            composition=composition,
            expected_snapshot_id=expected_snapshot_id,
            expected_generation=expected_generation,
            owners=owners, grants=grants,
            restrictions=restrictions, template_id=template_id,
            policy=policy,
            policy_observation=policy_observation,
            default_result_count=default_result_count,
            max_result_count=max_result_count,
            byte_ceiling=byte_ceiling)
    finally:
        # The exported entry's own frame can survive in an
        # interruption traceback like the body's: its trusted
        # parameter aliases are cleared on every exit, so no
        # request content, policy material, identity or slot
        # state remains in this frame's locals.
        handoff = None
        request_id = None
        end = None
        slots = None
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


def _execute_search_operation_body(
    handoff, request_id, *, end, slots,
    originals, derived, store_root, encoder,
    composition, expected_snapshot_id, expected_generation,
    owners, grants, restrictions, template_id, policy,
    policy_observation, default_result_count, max_result_count,
    byte_ceiling,
    readiness_gate=None,
    store_pair=None, original_root=None, derived_root=None,
    store_custody=None, store_roots=None,
):
    """The shared private serving search operation body.

    The exact current composed behavior of the exported entry
    over the trusted serving inputs: the input boundary
    precedes the slot cut, the original binding is captured
    before acquisition, the reviewed slot admission decides
    under the same original end, the already admitted search
    entry runs the very same nominal OnlineRouteAdmission and
    typed request through the normal owned search, the one
    existing strict staging and the ordinary terminal
    current-policy observation, and the final strict clock check
    after the actual owned cleanup withholds the successful
    bytes on an expiry during the cleanup.  The bounded
    readiness decision, supplied only by the private connected
    entry, is evaluated after the input boundary and the
    original binding capture and before the slot cut: its exact
    profile-unavailable wire refusal skips the slot and the
    owned search with no second stage at this boundary, and its
    definite deadline refusal and input refusal project through
    the existing shared mapper with the same fixed wire values.
    A ready connected operation binds a prepared retained rerank
    runtime under the owned slot and the same original end. The
    direct trusted caller and connected callers supplying an
    existing request composition pass it through unchanged.
    A connected caller may supply an unused store pair under the
    same original end and two approved roots. The search borrows
    the opened handles through route cleanup and releases the
    pair before releasing its slot.  A connected caller may
    instead supply the paired caller-held custody form: the exact
    redacted caller-retained custody owner and the exact nominal
    typed serving-store roots role block, whose snapshots string
    must equal the trusted snapshot root and whose approved
    originals and derived roots feed the typed pair opens.  The
    custody input is admitted after the established readiness
    decision, the custodian is reserved after the validated mode,
    before the existing slot, and one fresh empty pair under
    the exact captured operation end is attached to the custodian
    before the first typed open.  Across each exit the existing
    pair cleanup runs once when acquired, before the independent
    slot cleanup, and the finalizer reconciles the exact attached
    pair from the actual attached-store states, detaches a
    confirmed clean pair and releases the reservation, with a
    pending or uncertain pair left reachable from the caller-held
    object for the one explicit quiescent retry.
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
    gate_refusal = None
    use_owned_stores = (
        store_pair is not None or original_root is not None
        or derived_root is not None or store_custody is not None
    )
    pair_acquired = False
    custody_reserved = False
    primary = pair_fault = slot_fault = custody_fault = None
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
            # The bounded connected readiness decision at the
            # pre-slot boundary: the exact profile-unavailable
            # wire refusal skips the slot and the owned search,
            # and the foreign or changed gate release keeps the
            # existing fixed safe refusal.
            if readiness_gate is not None:
                gate_refusal = readiness_gate(
                    bound_record, request_identity, bound_end,
                    expected_snapshot_id)
                if type(gate_refusal) is prw.RouteRefusalWire:
                    result = gate_refusal
                elif gate_refusal is not None:
                    raise pra.OnlineRouteRefused(pra._REFUSED)
            if result is None:
                # The paired optional caller-held custody form,
                # admitted after the established readiness decision
                # and before the reservation: the exact redacted
                # caller-retained custody owner and the exact nominal
                # typed serving-store roots role block, with the
                # trusted snapshot root equal to the declaration's
                # exact snapshots string and no legacy mode member
                # present.  A foreign or partial form, a mismatched
                # snapshot root or a mixed new and legacy mode keeps
                # the existing fixed generic route result before any
                # reservation, slot, runtime or store work.
                if store_custody is not None or store_roots is not None:
                    if (store_custody is None or store_roots is None
                            or type(store_custody) is not stores.SearchStoreCustody
                            or type(store_roots) is not config.ServingStoreRootsConfig
                            or store_root != store_roots.snapshots
                            or store_pair is not None
                            or original_root is not None
                            or derived_root is not None
                            or originals is not None
                            or derived is not None):
                        raise pra.OnlineRouteRefused("route")
                # The paired custody form reserves the caller-held
                # custodian after the readiness decision and the
                # validated mode, before the existing slot: a
                # retained pending custody, an active competing call
                # or a reentrant claim keeps the existing fixed
                # generic route result, with no wait, no second
                # attachment and no slot or store work.
                if store_custody is not None:
                    try:
                        store_custody.reserve()
                    except stores.StorePairError:
                        raise pra.OnlineRouteRefused("route")
                    custody_reserved = True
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
                    if (readiness_gate is not None
                            and type(composition) is query.RetainedRerankRuntime):
                        try:
                            composition = query._bind_retained_rerank_composition(
                                composition, request_identity, bound_end)
                        except query.PinnedQueryError:
                            composition = None
                        if not time.monotonic() < bound_end:
                            raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
                        if type(composition) is not query.RetainedRerankComposition:
                            raise pra.OnlineRouteRefused("route")
                        if not _live_binding_held(
                                admission, bound_route, bound_request,
                                bound_operation, bound_record,
                                request_identity, bound_end):
                            raise pra.OnlineRouteRefused(pra._REFUSED)
                    if use_owned_stores:
                        if store_custody is not None:
                            # The paired custody form constructs one
                            # fresh empty pair under the exact
                            # captured operation end and attaches it
                            # to the caller-held custodian before the
                            # first typed open; the typed declaration
                            # supplies the two approved roots, and
                            # its spelling admission belongs to the
                            # existing config model, so no second raw
                            # path check occurs at this leaf.
                            store_pair = stores.ExistingStorePair(bound_end)
                            store_custody.attach(store_pair)
                            try:
                                store_pair.acquire(
                                    store_roots.originals,
                                    store_roots.derived)
                            except stores.StorePairError:
                                # The pair owns its partial-open
                                # rollback and retains any known
                                # pending handle for its caller.
                                pass
                            else:
                                pair_acquired = True
                        else:
                            if (originals is not None or derived is not None
                                    or type(store_pair) is not stores.ExistingStorePair
                                    or store_pair.end is not bound_end
                                    or store_pair._claimed is not False
                                    or store_pair.original is not None
                                    or store_pair.derived is not None):
                                raise pra.OnlineRouteRefused("route")
                            publication._path_check(original_root)
                            publication._path_check(derived_root)
                            if original_root.count("/") > 64 or derived_root.count("/") > 64:
                                raise pra.OnlineRouteRefused("route")
                            try:
                                store_pair.acquire(original_root, derived_root)
                            except stores.StorePairError:
                                # The pair owns its partial-open rollback
                                # and retains any known pending handle
                                # for its caller.
                                pass
                            else:
                                pair_acquired = True
                        if not time.monotonic() < bound_end:
                            raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
                        if not pair_acquired:
                            raise pra.OnlineRouteRefused("route")
                        if not psl._live_binding_held(
                                admission, bound_route, bound_request,
                                bound_operation, bound_record,
                                request_identity, bound_end):
                            raise pra.OnlineRouteRefused(pra._REFUSED)
                        originals = store_pair.original
                        derived = store_pair.derived
                    # The already admitted search entry with the very
                    # same nominal OnlineRouteAdmission and typed
                    # request: the normal owned search, the one
                    # existing strict staging and the ordinary terminal
                    # current-policy observation.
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
        # established shared mapper.
        if refusal is not None:
            result = prw.project_route_refusal(refusal, request_id)
            refusal = None
    except BaseException as exc:
        if not use_owned_stores:
            raise
        primary = exc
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
        if pair_acquired:
            try:
                store_pair.release()
            except BaseException as exc:
                pair_fault = exc
        try:
            if slot is not None:
                slot.release()
        except BaseException as exc:
            if not use_owned_stores:
                raise
            slot_fault = exc
        finally:
            # The paired custody form reconciles the exact attached
            # pair from the actual attached-store states after the
            # attempted pair cleanup and the independent slot
            # cleanup: a confirmed clean pair detaches and clears
            # the custody slot, a pending or uncertain pair stays
            # reachable from the caller-held object, and the
            # reservation releases on every exit.
            if custody_reserved:
                try:
                    store_custody.settle()
                except BaseException as exc:
                    custody_fault = exc
            handoff = None
            envelope = None
            admission = None
            record = None
            consumed = None
            unconsumed = None
            slot = None
            token = None
            request_identity = None
            bound_end = None
            bound_route = None
            bound_request = None
            bound_operation = None
            bound_record = None
            gate_refusal = None
            readiness_gate = None
            originals = None
            derived = None
            store_pair = None
            store_custody = None
            store_roots = None
            custody_reserved = None
            original_root = None
            derived_root = None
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
    # The scoped pair's first interruption takes precedence over
    # ordinary faults from the work, the independent cleanup and the
    # custody reconciliation.
    fault = (stores._first_fault(primary, pair_fault, slot_fault, custody_fault)
             if use_owned_stores else None)
    if fault is not None:
        result = None
        if not isinstance(fault, Exception):
            raise fault
        cause = "route" if time.monotonic() < end else pooa._DEADLINE_EXPIRED
        return prw.project_route_refusal(pra.OnlineRouteRefused(cause), request_id)
    # The final strict clock check after the actual owned cleanup:
    # a definite observed expiry during the cleanup withholds the
    # successful bytes and keeps the existing 504.
    if (type(result) is psrt.OnlineSearchRouteResult
            and not time.monotonic() < end):
        return prw.project_route_refusal(
            pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED), request_id)
    return result


def _execute_connected_serving_search_operation(
    handoff, request_id, *, end, slots,
    originals=None, derived=None, store_root, encoder,
    composition, expected_snapshot_id, expected_generation,
    owners, grants, restrictions, template_id, policy,
    policy_observation, default_result_count, max_result_count,
    byte_ceiling, selection, snapshot, gateway, profile,
    fallback, store_pair=None, original_root=None, derived_root=None,
    store_custody=None, store_roots=None,
):
    """The private connected serving search operation entry.

    The exact current exported behavior with the bounded
    readiness decision bound at the owner's pre-slot boundary:
    the connection's existing trusted serving observations -
    the server's ordinary online selection, the snapshot,
    gateway and profile observations and the configured
    fallback - decide the combined readiness over the retained
    admitted policy publication epoch, the trusted expected
    search snapshot identity and the one fixed-end policy
    observation through the shared body before the slot cut,
    with the exact fixed profile-unavailable application
    response on the refused or unavailable readiness and zero
    slot or query work.  The trusted observation references
    clear from this entry's own frame and the bounded gate
    callback's own bound observation arguments clear from the
    callback's own frame on all exits, and a non-Exception
    interruption propagates by identity. The optional caller-held
    store pair and its two approved roots supply the operation
    handles. The publication root remains the trusted snapshot root.
    The optional paired caller-held custody form supplies the
    operation handles instead: the exact redacted caller-retained
    custody owner and the exact nominal typed serving-store roots
    role block, whose snapshots string must equal the trusted
    snapshot root; the custodian is reserved before the existing
    slot, one fresh empty pair under the exact captured operation
    end is attached to it before the first typed open, and the
    finalizer reconciles, detaches a confirmed clean pair, releases
    the reservation and clears the trusted custody references from
    this entry's own frame on all exits.  The existing borrowed and
    explicit-pair inputs and their behavior stay unchanged.
    """
    result = None
    gate = None
    try:
        def gate(record, request_identity, bound_end,
                 expected_snapshot_id):
            try:
                return _connected_search_readiness_gate(
                    record, request_identity, bound_end,
                    expected_snapshot_id, selection, snapshot,
                    gateway, profile, fallback)
            finally:
                # The bounded gate callback's own bound
                # observation arguments keep their bounded
                # lifetime inside this frame: every held
                # argument clears on every exit, including the
                # non-Exception interruption that survives in
                # the traceback with zero later slot or query
                # work.
                record = None
                request_identity = None
                bound_end = None
                expected_snapshot_id = None

        result = _execute_search_operation_body(
            handoff, request_id, end=end, slots=slots,
            originals=originals, derived=derived,
            store_root=store_root, encoder=encoder,
            composition=composition,
            expected_snapshot_id=expected_snapshot_id,
            expected_generation=expected_generation,
            owners=owners, grants=grants,
            restrictions=restrictions, template_id=template_id,
            policy=policy,
            policy_observation=policy_observation,
            default_result_count=default_result_count,
            max_result_count=max_result_count,
            byte_ceiling=byte_ceiling,
            readiness_gate=gate, store_pair=store_pair,
            original_root=original_root, derived_root=derived_root,
            store_custody=store_custody, store_roots=store_roots)
    finally:
        gate = None
        handoff = None
        selection = None
        snapshot = None
        gateway = None
        profile = None
        fallback = None
        expected_snapshot_id = None
        expected_generation = None
        originals = None
        derived = None
        store_pair = None
        store_custody = None
        store_roots = None
        original_root = None
        derived_root = None
        store_root = None
        encoder = None
        composition = None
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
    return result
