"""Private trusted search request route composition (objective 014).

One private bounded composition of the existing typed body/operation
admission (``private_online_route_admission.
_admit_online_route_request_fixed_end``) and the normal owned search
(``private_online_search_owner.
_execute_admitted_online_search_owner``) into one trusted search
request route (ARCH 13.3, 14.4 and 16.1-16.4 boundary, provenance A/I),
stopping at one transport-neutral private route result.  The trusted
server supplies the bounded request ID, the exact original absolute
monotonic end, the allowed body and result limits (the exact body
ceiling, the configured result ceiling, the supported retrieval modes
and response languages), the existing ready serving resources (the
approved loaded original and derived stores and root, the expected
selected pointer identity and generation, the exact opened resident
encoder, the prepared bound composition, the count bounds and the
established loader declarations) and the trusted response byte
ceiling; the request supplies none of those.  The route preserves the
request's effective narrowing, the exact guarded snapshot and the
existing original-backed search witnesses: the admitted envelope's one
original end binds every phase with no relative reset, the guarded
enriched pin is still owned by the search owner, and the complete
projected response is staged only after the owned closure.

The complete result is staged through the existing strict search wire
(``private_online_search_wire.stage_search_response_wire``) under the
trusted positive transport byte ceiling, or refused there with its
fixed content-free cause before any response bytes are released.
The exact server request identity and the exact original end
supplied by the trusted server are the original expected values,
bound to the trusted caller arguments as ordered: the factory
envelope and the exact factory-produced admission, operation and
policy record are checked against those exact supplied values
before the owned search or staging, and the terminal release is
bound to the original expected values.  After the staged bytes are
complete, immediately before the usable return, the complete result
is staged and validated - the complete bytes within the ceiling and
the matching original server request identity - before the route
observes the same current admitted authority and original end one
last time: the one fresh remaining-duration sample immediately
before the actual final recheck attributes the expiry and the
whole-millisecond reader budget from the same observation, the
exact original admission providing the one final genuine recheck
under it, the final strict clock check running after the real
recheck.  The
terminal observation is bound to the exact original deadline before
and after it: the exact bound admission still carries the captured
original end and identity, the live envelope still binds the exact
factory-produced operation and record with its own end unchanged,
the deadline holds, the fresh remaining budget stays within the
reader's floor and the existing whole-request ceiling, and the same
live references, the unchanged bound end and identity and the valid
record hold again immediately after the actual terminal
observation, so the released route result carries the correct
server request identity, the fixed safe status and the complete
staged response bytes and nothing else.  A definite observed
crossing of the original end uses the existing definite deadline
cause - observed at the terminal observation, or during the
complete result construction, in which case it refuses without the
terminal read - a positive remaining duration below the reader's
one millisecond floor or over the existing whole-request ceiling
remains the established generic refusal, a genuinely observed
changed selection refuses with the existing safe generic route
refusal while preserving the original read effects and latch, and a
changed bound input or a changed live envelope binding after entry
receives the existing safe generic refusal before another policy
observation, never the replacement value.

Every ordinary failure is projected through the already established
refusal mapper (``private_online_refusal_wire.
project_route_refusal``) into its fixed content-free wire value: the
existing attributable route refusals keep their exact causes and fixed
wire rows, the definite observed expiry - before any work or at the
terminal observation - uses the existing 504, and an ambiguous policy,
owner or staging refusal uses the existing safe generic route failure
without inferring an authentication, scope or backend cause.  No raw
exception text, no request content, no policy material and no partial
public value enter the wire value; the raw body and every supplied
input are cleared from this route owner frame on all exits, and a
non-Exception BaseException propagates by identity, preserving
interruption and cleanup semantics.  The deliverable is the
transport-neutral route result: no public listener, installed service
activity or operational qualification is added.  All synthetic and
offline; the focused integration witnesses are the only execution.
Baseline NOT_RUN.  DHA NONE.
"""

from __future__ import annotations

import json
import math
import time
from dataclasses import dataclass

from . import private_online_operation_admission as pooa
from . import private_online_refusal_wire as prw
from . import private_online_route_admission as pra
from . import private_online_search_owner as poso
from . import private_online_search_wire as psw
from .private_policy_request import _MAX_DEADLINE_MS

# The one fixed safe status of the released route result: a fixed
# content-free value, never request, policy or identity material.
STATUS_SUCCESS = "success"

# The existing safe generic route failure cause for an ambiguous
# owner or staging refusal and a final-decision inconsistency: the
# mapper's one bounded generic 500 route row, never inferring an
# authentication, scope or backend cause.
_GENERIC_ROUTE = "route"


@dataclass(frozen=True, slots=True, repr=False)
class OnlineSearchRouteResult:
    """The transport-neutral private route result: the correct server
    request identity, the fixed safe status and the complete staged
    response bytes within the trusted response byte ceiling.  The
    representation is redacted: no payload, request or identity
    material is ever rendered."""

    request_id: str
    status: str
    payload: bytes

    def __repr__(self) -> str:
        return "OnlineSearchRouteResult(<redacted>)"


def _terminal_release(admission, staged, byte_ceiling,
                      request_identity, end, bound_operation,
                      bound_record):
    """The terminal release after the staged bytes are complete,
    immediately before the usable return: the same current admitted
    authority and original end are observed one last time.  The
    exact server request identity, the exact original end and the
    exact factory-produced admission, operation and policy record
    captured at entry, before the owned search or staging, bind the
    terminal observation to the original expected values supplied
    by the trusted caller, and the live envelope must still bind
    the
    exact captured operation and record with the unchanged original
    end and identity immediately before the actual terminal
    observation and at the final decision immediately after it, so
    a changed bound input or a changed live envelope binding after
    entry receives the existing safe generic refusal before another
    policy observation, never the replacement value.  The complete
    result is staged and validated - the complete bytes within the
    trusted ceiling and the matching server request identity -
    before the one final genuine recheck of the same current
    admitted authority: the one fresh remaining-duration sample
    immediately before the actual final recheck attributes the
    expiry and the whole-millisecond reader budget from the same
    observation, the definite observed crossing of the original end
    during the construction refusing with the existing definite
    deadline cause without the terminal read, a positive duration
    below the reader floor or over the existing whole-request
    ceiling remaining the established generic refusal, the final
    strict clock check running after the real recheck, a genuinely
    observed changed selection refusing with the existing safe
    generic route refusal while preserving the original read
    effects and latch, and no second terminal observation is
    taken.  The released result carries the correct
    identity, the fixed safe status and the complete staged bytes
    and nothing beyond the complete document."""
    # Bound to the exact original deadline before the recheck: the
    # exact bound admission still carries the captured original end
    # and the exact server request identity, the live envelope still
    # binds the exact factory-produced operation and policy record
    # captured before the owned search with its own end unchanged,
    # and the original deadline holds.
    if (type(end) is not float or not math.isfinite(end)
            or admission.operation is not bound_operation
            or admission.operation.admission is not bound_record
            or admission.end != end
            or bound_record._end != end
            or admission.request_id != request_identity):
        # A changed bound input after entry: the existing safe
        # generic refusal, never the replacement value.
        raise pra.OnlineRouteRefused(pra._REFUSED)
    if not time.monotonic() < end:
        # A definite observed expiry at the terminal observation.
        raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
    # The complete result is staged and validated before the final
    # release observation: the complete bytes within the trusted
    # ceiling and the matching server request identity, so the
    # released result carries the correct identity and nothing
    # beyond the complete document.
    if (type(staged) is not psw.SearchWireStaged
            or type(staged.kind) is not str
            or staged.kind != psw.KIND_STAGED
            or type(staged.payload) is not bytes
            or not 1 <= len(staged.payload) <= byte_ceiling):
        raise pra.OnlineRouteRefused(_GENERIC_ROUTE)
    try:
        document = json.loads(staged.payload)
    except ValueError:
        document = None
    if (type(document) is not dict
            or type(document.get("request_id")) is not str
            or document["request_id"] != request_identity):
        raise pra.OnlineRouteRefused(_GENERIC_ROUTE)
    result = OnlineSearchRouteResult(
        request_id=request_identity,
        status=STATUS_SUCCESS,
        payload=staged.payload,
    )
    # Immediately before the actual terminal observation, after the
    # complete result is staged: the live envelope must still bind
    # the exact captured operation and record with the unchanged
    # original end and the exact server request identity, a changed
    # live envelope binding refusing with the existing safe generic
    # refusal before another policy observation, never the
    # replacement value.
    if (admission.operation is not bound_operation
            or admission.operation.admission is not bound_record
            or admission.end != end
            or bound_record._end != end
            or admission.request_id != request_identity):
        raise pra.OnlineRouteRefused(pra._REFUSED)
    # The one fresh remaining-duration sample, immediately before
    # the actual final recheck, after the complete result is
    # staged: it attributes the expiry and the whole-millisecond
    # reader budget from the same observation, a nonpositive
    # duration - the definite observed crossing of the original end
    # during the result construction - refusing with the existing
    # definite deadline cause without the terminal read.
    now = time.monotonic()
    if not now < end:
        raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
    remaining_ms = int((end - now) * 1000)
    if not 1 <= remaining_ms <= _MAX_DEADLINE_MS:
        # A positive duration below the reader's one millisecond
        # floor, or over the existing whole-request ceiling: the
        # established ambiguous observation refusal, never a
        # definite expiry, since the original end itself has not
        # crossed.
        raise pra.OnlineRouteRefused(pra._REFUSED)
    # The one final genuine recheck of the same current admitted
    # authority under the fresh remaining original end.
    rechecked = bound_record.recheck(deadline_ms=remaining_ms) is True
    # The final strict clock check after the complete result is
    # staged and validated and the final recheck has run: a definite
    # observed crossing of the original end uses the existing
    # definite deadline cause.
    if not time.monotonic() < end:
        raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
    if not rechecked:
        # An observed withdrawal, a latched record or an exhausted
        # observation end: the policy owner's one generic policy
        # refusal, no more specific cause inferred, with the
        # original read effects and latch preserved.
        raise pra.OnlineRouteRefused(pra._REFUSED)
    # The final decision immediately after the actual terminal
    # observation: the live envelope must still bind the same exact
    # captured operation and record with the unchanged original end
    # and the exact server request identity, and the record is not
    # latched.
    if (admission.operation is not bound_operation
            or admission.operation.admission is not bound_record
            or bound_record._invalid is not False
            or bound_record._end != end
            or admission.end != end
            or admission.request_id != request_identity):
        raise pra.OnlineRouteRefused(pra._REFUSED)
    return result


def _execute_admitted_online_search_route(
    raw, request_id, *, route, end, reader, supplied_bytes,
    body_ceiling_bytes, max_result_count,
    supported_retrieval_modes, supported_response_languages,
    originals, derived, store_root, encoder,
    composition, expected_snapshot_id, expected_generation,
    owners, grants, restrictions, template_id, policy,
    policy_observation, default_result_count, byte_ceiling,
):
    """One trusted search request route: the existing typed
    body/operation admission and the normal owned search, staged
    through the existing strict search wire and observed at the
    terminal release, releasing one transport-neutral private route
    result or one fixed content-free wire value through the already
    established refusal mapper.

    The trusted server supplies the bounded request ID, the exact
    original absolute monotonic end, the allowed body and result
    limits, the existing ready serving resources and the trusted
    response byte ceiling; the request supplies none of the stores,
    encoder, composition, pointer, generation, end, loader context,
    count or ceiling.  The exact factory-produced search envelope
    binds the route's exact request ID, question, typed narrowing,
    selected operation and original end through every phase, and the
    complete projected response is staged only after the search
    owner's owned closure.  The exact server request identity and
    the exact original end supplied by the trusted server are the
    original expected values, bound to the trusted caller arguments
    as ordered: the factory envelope and the exact factory-produced
    admission, operation and policy record are checked against
    those exact supplied values before the owned search or staging,
    and the terminal release is bound to the original expected
    values.  After the staged bytes are complete, the complete
    result is staged and validated before the same current admitted
    authority and original end are observed immediately before the
    usable return: the one fresh remaining-duration sample
    immediately before the actual final recheck attributes the
    expiry and the whole-millisecond reader budget from the same
    observation - a definite observed crossing of the original end
    during the construction refusing with the existing definite
    deadline cause without the terminal read, a positive duration
    below the reader floor remaining the established generic
    refusal, and a changed live envelope binding refusing with the
    existing safe generic route refusal before another policy
    observation - the exact original admission providing the one
    final genuine recheck under it and the final strict clock check
    running after it, the same live references, identity and bound
    end rechecked immediately after the actual terminal observation,
    and the final decision requiring the unchanged bound input, the
    complete bytes and the matching server request identity.  Every
    ordinary failure
    is one fixed
    content-free wire value: the existing attributable route
    refusals keep their exact causes, a definite observed expiry uses
    the existing 504, and an ambiguous policy, owner or staging
    refusal uses the existing safe generic route failure without
    inferring an authentication, scope or backend cause; a
    non-Exception BaseException propagates by identity.  The raw body
    and every supplied input are cleared from this route owner frame
    on all exits.  The result is the transport-neutral route result
    and nothing beyond it.
    """
    result = None
    refusal = None
    request_identity = None
    bound_end = None
    bound_operation = None
    bound_record = None
    try:
        try:
            admission = pra._admit_online_route_request_fixed_end(
                raw, request_id, route=route, end=end,
                reader=reader, supplied_bytes=supplied_bytes,
                body_ceiling_bytes=body_ceiling_bytes,
                max_result_count=max_result_count,
                supported_retrieval_modes=supported_retrieval_modes,
                supported_response_languages=supported_response_languages,
            )
            # The exact server request identity and the exact
            # original end supplied by the trusted server are the
            # original expected values, bound to the trusted
            # caller arguments as ordered: the factory envelope and
            # the exact factory-produced policy record are checked
            # against those exact supplied values before the owned
            # search or staging, and the terminal release is bound
            # to the original expected values and never a
            # replacement.
            if (admission.request_id != request_id
                    or admission.end != end
                    or admission.operation.admission._end != end):
                # The factory envelope not carrying the exact
                # supplied identity and end: the existing safe
                # generic refusal, no downstream work.
                raise pra.OnlineRouteRefused(pra._REFUSED)
            request_identity = request_id
            bound_end = end
            bound_operation = admission.operation
            bound_record = admission.operation.admission
            response = poso._execute_admitted_online_search_owner(
                admission,
                originals,
                derived,
                store_root,
                encoder,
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
                max_result_count=max_result_count,
            )
            # Stage the complete result through the existing strict
            # search wire under the trusted response byte ceiling.
            staged = psw.stage_search_response_wire(response, byte_ceiling)
            if type(staged) is not psw.SearchWireStaged:
                # An ambiguous staging refusal: the existing safe
                # generic route failure, no inferred cause and no
                # staged bytes.
                refusal = pra.OnlineRouteRefused(_GENERIC_ROUTE)
            else:
                # The terminal release immediately before the usable
                # return, over the same current admitted authority
                # and the original end, bound to the exact bound
                # input captured at entry.
                result = _terminal_release(
                    admission, staged, byte_ceiling,
                    request_identity, bound_end, bound_operation,
                    bound_record)
        except pra.OnlineRouteRefused as exc:
            # The existing attributable route refusal with its fixed
            # cause: the shared mapper projects it to its fixed wire
            # value, the definite deadline expiry keeping 504.
            refusal = exc
        except poso.OnlineSearchOwnerError:
            # An ambiguous owner refusal: the existing safe generic
            # route failure, no inferred cause and no released
            # partial public value.
            refusal = pra.OnlineRouteRefused(_GENERIC_ROUTE)
        except Exception:
            # Any other ordinary phase failure: the existing safe
            # generic route failure, no original exception retained.
            refusal = pra.OnlineRouteRefused(_GENERIC_ROUTE)
        # Project the attributable refusal through the already
        # established shared mapper; a non-Exception BaseException
        # has already propagated by identity through the outer span.
        if refusal is not None:
            return prw.project_route_refusal(refusal, request_id)
        return result
    finally:
        # The raw body and every supplied input are cleared from this
        # route owner frame on success and on every failure, without
        # changing the fixed content-free wire values or the identity
        # propagation of a non-Exception BaseException, where this
        # frame can survive in the traceback.
        raw = None
        supplied_bytes = None
        reader = None
        request_identity = None
        bound_end = None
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
        body_ceiling_bytes = None
        max_result_count = None
        default_result_count = None
        supported_retrieval_modes = None
        supported_response_languages = None
        byte_ceiling = None
