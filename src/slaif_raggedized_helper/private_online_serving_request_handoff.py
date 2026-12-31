"""Private bounded serving request handoff (objective 014,
PAR-014-SERVING-ACCEPTED-REQUEST-HANDOFF-A).

Composes one private handoff from the serving owner's already
accepted method, target and fixed body-length observations (the
admitted envelope), the connected input and the retained prefix.  The
existing HTTP envelope owner keeps transport admission and the
selected byte ceiling, and the reviewed fixed-body read uses that
exact envelope and original end.  A successful body route then calls
the reviewed fixed-end application admission once with the exact
ready raw body, the trusted server request identity, the trusted
supplied authorization and the selected request limits, binds the
exact admitted search or answer route to the trusted envelope and
retains the same original end.  The existing application operation
tuple and policy owner stay unchanged.  Body-free routes return their
admitted envelope under the same end with zero body work and zero
search/answer admission.  The serving caller keeps the unconsumed
prefix suffix and the following stream bytes, and the private
handoff records the bounded consumed prefix count only after
complete input.

The helper returns a narrow typed handoff for a complete admitted
request or the established finite attributable failure: the
composed read phase's fixed content-free refusal is re-issued by
this entry as the established fixed-body-read refusal under the
handoff's own fixed safe message, the reviewed fixed-end
application admission's typed refusal propagates unchanged, and a
foreign handoff input, an expired original end, a malformed private
result, or an admitted result whose route, request identity or end
differs from the trusted envelope and original end each keep one
fixed safe cause.  The final original-end check applies after
each owner and immediately before the usable result is released, so
a completion observed at the handoff value's creation or past that
end releases no usable handoff.  No listener is
created, no header line is parsed, no real corpus is loaded, no
model work is performed and no destination is chosen, and no
request text or supplied bytes appear in public status or exception
context.  Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import math
import time
import types
from dataclasses import dataclass

from .citation_registry import MAX_REQUEST_ID
from .private_online_http_body_read import (
    FIXED_BODY_READ_REASONS,
    FixedBodyReadRefused,
    _admit_envelope,
    read_fixed_online_body,
)
from .private_online_http_envelope import (
    AdmittedHTTPEnvelope,
    BODY_ROUTES,
    HTTPRouteKind,
)
from .private_online_operation_admission import (
    OnlineOperationAdmission,
    _DEADLINE_EXPIRED,
)
from .private_online_request import (
    OnlineAnswerRequest,
    OnlineSearchRequest,
)
from .private_online_request_body import (
    OnlineRoute,
)
from .private_online_route_admission import (
    OnlineRouteAdmission,
    _admit_online_route_request_fixed_end,
)
from .private_policy_request import _MAX_DEADLINE_MS

__all__ = [
    "ServingRequestHandoff",
    "ServingRequestHandoffRefused",
    "HANDOFF_REFUSAL_REASONS",
    "handoff_accepted_request",
]

# The owner-chosen trusted route binding per body route kind: the
# already reviewed search and answer bindings, never a
# caller-supplied choice.  Read-only: no caller can replace the
# fixed route binding.
_ROUTE_BY_KIND = types.MappingProxyType(
    {
        HTTPRouteKind.SEARCH: OnlineRoute.SEARCH,
        HTTPRouteKind.ANSWER: OnlineRoute.ANSWER,
    }
)

# The nominal typed request per admitted route: the already reviewed
# search and answer request types, never a caller-supplied choice.
# Read-only: no caller can replace the fixed request binding.
_REQUEST_TYPE_BY_ROUTE = types.MappingProxyType(
    {
        OnlineRoute.SEARCH: OnlineSearchRequest,
        OnlineRoute.ANSWER: OnlineAnswerRequest,
    }
)

# The one fixed generic cause for a malformed end, matching the
# composed owners' generic cause.
_REFUSED = "refused"

# The fixed content-free cause vocabulary: the handoff's own input
# causes, the definite expiry (the established deadline cause of the
# composed owners) and the private result binding causes.
HANDOFF_REFUSAL_REASONS = (
    "envelope",
    "request-id",
    _REFUSED,
    _DEADLINE_EXPIRED,
    "result",
    "route-mismatch",
    "identity-mismatch",
    "end-mismatch",
)


class ServingRequestHandoffRefused(ValueError):
    """A content-free bounded refusal of the private serving request
    handoff.

    The outward value is the fixed safe message and the stable cause
    is the fixed vocabulary in ``reason``.  No raw request content,
    envelope fragment, identity, policy material or original
    exception leaves the refusal, and no caught cause or context is
    retained on a refusal raised from this entry.
    """

    def __init__(self, reason):
        if reason not in HANDOFF_REFUSAL_REASONS:
            raise ValueError("serving request handoff refused")
        super().__init__("serving request handoff refused")
        self.reason = reason


class _ServingBodyReadRefused(FixedBodyReadRefused):
    """The composed fixed-body read phase's established finite
    attributable failure, issued by this entry under the handoff's
    fixed safe message.

    The stable cause is the read owner's exact fixed vocabulary and
    the outward value is this entry's safe message: the established
    fixed-body-read refusal type is preserved while no request
    text, supplied byte, partial fragment, caught cause or context
    ever leaves the entry.
    """

    def __init__(self, reason):
        if reason not in FIXED_BODY_READ_REASONS:
            raise ValueError("serving request handoff refused")
        # Bypass the parent's own outward value: this entry's fixed
        # safe message is the only outward value.
        ValueError.__init__(self, "serving request handoff refused")
        self.reason = reason


@dataclass(frozen=True, slots=True, repr=False)
class ServingRequestHandoff:
    """Bounded redacted success return: the trusted admitted
    envelope, the same original end, the exact admitted route
    outcome (the reviewed fixed-end application admission) on the
    body routes and no route outcome on the body-free routes, and
    the bounded consumed prefix count recorded only after complete
    input.  The later response owner performs wire projection and
    selected execution over this handoff.  The representation is
    redacted: no request, policy, envelope or identity material is
    ever rendered.
    """

    envelope: AdmittedHTTPEnvelope
    end: float
    route_admission: OnlineRouteAdmission | None
    consumed_prefix_bytes: int

    def __repr__(self) -> str:
        return "ServingRequestHandoff(<redacted>)"


class _EndCrossed(Exception):
    """Internal marker: a completion was observed past the one
    original end.  Never escapes the entry; it maps to the definite
    deadline refusal."""

    def __init__(self) -> None:
        super().__init__()


def _still_within(end):
    # A completion observed past the one original end releases no
    # usable handoff.
    if time.monotonic() >= end:
        raise _EndCrossed()


def _admit_handoff_envelope(envelope):
    # The serving owner's already accepted observations, re-admitted
    # field for field by the composed read owner before any lookup:
    # the exact private envelope type, the canonical route kind, the
    # exact admitted transport method, the exact route-consistent
    # address and body fields and the route's one allowed method, so
    # a changed, inconsistent or foreign typed value releases no
    # usable result and no ordinary exception.  One fixed
    # content-free cause.
    cause = None
    try:
        _admit_envelope(envelope)
    except FixedBodyReadRefused as refused:
        # Emitted after the handler exits: no caught cause or
        # context is retained.
        cause = refused.reason
    except AttributeError:
        # A nominal envelope whose owned fields are not observable
        # yet: the fixed envelope cause, emitted after the handler
        # exits: no caught cause or context is retained.
        cause = "envelope"
    if cause is not None:
        raise ServingRequestHandoffRefused(cause)


def _admit_handoff_request_id(request_id):
    # The trusted server request identity under the existing bounded
    # ID shape: exact str within the retained 1..128 bound, strictly
    # UTF-8 encodable.  One fixed content-free cause.
    if type(request_id) is not str or not 1 <= len(request_id) <= MAX_REQUEST_ID:
        raise ServingRequestHandoffRefused("request-id")
    encodable = True
    try:
        request_id.encode("utf-8", "strict")
    except UnicodeEncodeError:
        encodable = False
    if not encodable:
        # Emitted after the handler exits: no original exception is
        # retained.
        raise ServingRequestHandoffRefused("request-id")


def _admit_handoff_end(end):
    # The trusted exact finite float end and the remaining
    # whole-request ceiling, admitted before any read or admission
    # work: one fixed generic cause for a malformed or over-ceiling
    # end, and the definite deadline for an end already at or past
    # the current monotonic time.
    if type(end) is not float or not math.isfinite(end):
        raise ServingRequestHandoffRefused(_REFUSED)
    if end - time.monotonic() > _MAX_DEADLINE_MS / 1000.0:
        raise ServingRequestHandoffRefused(_REFUSED)
    if end - time.monotonic() <= 0.0:
        raise _EndCrossed()


def _bind_admitted_result(result, route, request_id, end):
    # The private result is the exact admitted route outcome with
    # the exact admitted search or answer route bound to the trusted
    # envelope, the same trusted request identity and the same
    # original end: a malformed private result, a nominal result
    # whose owned fields are not observable, an admitted result with
    # a non-primitive identity or end, a wrong route, identity or
    # end, and an admitted result without the exact nominal typed
    # request for the admitted route or the exact nominal typed
    # operation admission each keep the fixed safe failure.  The
    # exact trusted identity and end primitives are required before
    # their comparisons, and the nested policy verification stays
    # with its existing owner.
    if type(result) is not OnlineRouteAdmission:
        raise ServingRequestHandoffRefused("result")
    bound = None
    try:
        bound = (
            result.route,
            result.request_id,
            result.request,
            result.operation,
            result.end,
        )
    except AttributeError:
        bound = None
    if bound is None:
        # Emitted after the handler exits: no caught cause or
        # context is retained.
        raise ServingRequestHandoffRefused("result")
    route_field, id_field, request_field, operation_field, end_field = (
        bound
    )
    if route_field is not route:
        raise ServingRequestHandoffRefused("route-mismatch")
    if type(id_field) is not str:
        # The exact trusted identity primitive before any
        # comparison: a non-primitive identity keeps the fixed
        # identity mismatch.
        raise ServingRequestHandoffRefused("identity-mismatch")
    if id_field != request_id:
        raise ServingRequestHandoffRefused("identity-mismatch")
    if type(end_field) is not float:
        # The exact trusted end primitive before any comparison: a
        # non-primitive end keeps the fixed end mismatch.
        raise ServingRequestHandoffRefused("end-mismatch")
    if end_field != end:
        raise ServingRequestHandoffRefused("end-mismatch")
    if type(request_field) is not _REQUEST_TYPE_BY_ROUTE[route]:
        # The exact nominal typed request for the admitted route
        # before success: a missing or foreign request object keeps
        # the fixed result cause.
        raise ServingRequestHandoffRefused("result")
    if type(operation_field) is not OnlineOperationAdmission:
        # The exact nominal typed operation admission before
        # success: a missing or foreign operation object keeps the
        # fixed result cause.  The nested policy verification stays
        # with its existing owner.
        raise ServingRequestHandoffRefused("result")


def handoff_accepted_request(
    envelope, stream, retained_prefix=b"", *, end, body_ceiling_bytes,
    request_id, reader, supplied_bytes, max_result_count,
    supported_retrieval_modes, supported_response_languages,
):
    """Compose one private serving request handoff under one exact
    absolute caller-owned end.

    The trusted serving owner supplies the already accepted
    envelope with its exact method, target and fixed body-length
    observations, the connected input, the exact bounded prefix its
    input owner already retains, the trusted server request
    identity, the operator-owned reader, the trusted supplied
    authorization, the selected request limits and the selected byte
    ceiling, and the original absolute monotonic end.  The admission
    runs the fixed phase order: the exact private envelope, the
    trusted request identity, the exact finite end, and only then
    the route branch.  The body-free routes return their admitted
    envelope under the same end with zero body work and zero
    search/answer admission.  The body routes perform the reviewed
    fixed-body read with that exact envelope and original end, then
    call the reviewed fixed-end application admission once with the
    exact ready raw body, the trusted server request identity, the
    trusted supplied authorization and the selected request limits,
    bind the exact admitted search or answer route to the trusted
    envelope and retain the same original end.  The final
    original-end check applies after each owner and immediately
    before the usable result is released, so a completion observed
    at the handoff value's creation or past that end releases no
    usable result.  The serving caller keeps the unconsumed prefix
    suffix and the following stream bytes, and the bounded consumed
    prefix count is recorded only after complete input.  Every
    ordinary failure is one established finite attributable
    failure: the composed read phase's fixed content-free
    refusal is re-issued by this entry as the established
    fixed-body-read refusal under the handoff's fixed safe
    message, the reviewed application admission's typed refusal
    propagates unchanged, and a foreign handoff input, an expired
    original end, a malformed private result or an admitted result
    with a wrong route, identity or end keeps the fixed safe
    cause.  No request text or supplied bytes appear in public
    status or exception context.
    """
    body = None
    result = None
    route_admission = None
    read_refusal = None
    end_crossed = False
    try:
        _admit_handoff_envelope(envelope)
        _admit_handoff_request_id(request_id)
        _admit_handoff_end(end)
        if envelope.route not in BODY_ROUTES:
            # The body-free routes: the admitted envelope under the
            # same end with zero body work and zero search/answer
            # admission, after the final original-end check.
            result = ServingRequestHandoff(
                envelope, end, None, 0
            )
            # The final original-end check immediately before the
            # usable result is released: a completion observed at
            # the handoff value's creation releases nothing.
            _still_within(end)
            return result
        route = _ROUTE_BY_KIND[envelope.route]
        # The reviewed fixed-body read with that exact envelope and
        # original end: the exact declared bytes in finite chunks
        # under the selected ceiling, or one fixed content-free
        # refusal with no partially usable bytes.
        try:
            body = read_fixed_online_body(
                stream,
                envelope,
                end=end,
                body_ceiling_bytes=body_ceiling_bytes,
                retained_prefix=retained_prefix,
            )
        except FixedBodyReadRefused as refused:
            # The composed read phase's one fixed content-free
            # cause, recorded and re-issued only after the entry's
            # cleanup: no caught cause or context is retained.
            read_refusal = refused.reason
        if read_refusal is None:
            # The body owner completion against the one original
            # end.
            _still_within(end)
            # The reviewed fixed-end application admission once,
            # with the exact ready raw body, the trusted server
            # request identity, the trusted supplied authorization
            # and the selected request limits, under the same
            # original end; the existing application operation
            # tuple and policy owner are unchanged, and its typed
            # refusal propagates unchanged.
            route_admission = _admit_online_route_request_fixed_end(
                body,
                request_id,
                route=route,
                end=end,
                reader=reader,
                supplied_bytes=supplied_bytes,
                body_ceiling_bytes=body_ceiling_bytes,
                max_result_count=max_result_count,
                supported_retrieval_modes=supported_retrieval_modes,
                supported_response_languages=supported_response_languages,
            )
            # The application admission owner completion against
            # the one original end.
            _still_within(end)
            # The exact admitted search or answer route bound to
            # the trusted envelope, the same trusted request
            # identity and the same original end.
            _bind_admitted_result(route_admission, route, request_id, end)
            # The bounded consumed prefix count, recorded only
            # after complete input: the declared part of the
            # retained prefix; the unconsumed suffix and the
            # following bytes stay owned by the serving caller.
            consumed = min(len(retained_prefix), envelope.body_length)
            result = ServingRequestHandoff(
                envelope, end, route_admission, consumed
            )
            # The final original-end check immediately before the
            # usable result is released: a completion observed at
            # the handoff value's creation releases nothing.
            _still_within(end)
            return result
    except _EndCrossed:
        # A definite expiry at one of the original-end checkpoints:
        # before any work on the body-free routes, after an owner
        # completion, or before the usable result.  Mapped after
        # the entry's cleanup: no caught cause or context is
        # retained.
        end_crossed = True
    finally:
        # The application supplied bytes, the private result, the
        # supplied retained prefix reference and the supplied_bytes
        # reference are cleared from this entry's own retained frame
        # on success and on every failure, without changing the
        # established finite attributable failures or the identity
        # propagation of a non-Exception BaseException.
        body = None
        result = None
        route_admission = None
        del retained_prefix
        del supplied_bytes
    if read_refusal is not None:
        # The composed read phase's established finite
        # attributable failure, re-issued after the handler exits
        # and the frame is cleaned: no caught cause or context is
        # retained on the refusal that escapes the entry.
        raise _ServingBodyReadRefused(read_refusal)
    if end_crossed:
        # A definite expiry at one of the original-end checkpoints,
        # issued after the cleanup: no caught cause or context is
        # retained on the refusal that escapes the entry.
        raise ServingRequestHandoffRefused(_DEADLINE_EXPIRED)
