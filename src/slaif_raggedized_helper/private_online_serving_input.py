"""Bounded private serving input owner (objective 014,
PAR-014-SERVING-INPUT-OWNER-A).

Joins the reviewed private HTTP/1.1 request-head reader and the
existing accepted-request handoff over the serving owner's one
already accepted owned socket under one absolute caller-owned
monotonic end (ARCH 16.1-16.4 transport boundary and 19.5 fixed
deadline discipline, provenance A/I).  The trusted caller supplies
the original absolute monotonic end, the server request identity,
the finite head bound, the finite read bound, the trusted body
ceiling and the existing serving inputs (the operator-owned reader
and the selected request limits), and the input owner performs the
two existing phases once: the reviewed bounded head read admits
the stream, the bounds, the ceiling and the end in its fixed
pre-io phase order and returns the nominal admitted envelope with
the exact admitted request input form, the admitted or absent
authorization value, the exact buffered suffix that follows the
head terminator and the same original end, and the
accepted-request handoff performs its existing body work and its
one reviewed fixed-end application admission with that exact
envelope, stream, buffered suffix, end, ceiling, identity, reader
and limits, keeping its existing fixed refusal mapping.  No route,
dispatch, listener, frame delivery or response is added here.

The narrow conversion between the two phases maps the admitted
``Authorization`` field value to the exact supplied-byte input the
existing application owner expects, and its strict accepted field
form is documented here: the absent field forwards as absent, and
the present value must be exactly one bounded scheme, one single
space separator and one bounded value, the scheme admitted by its
ASCII case-insensitive value against the single admitted scheme
``Bearer``, and the value the exact supplied bytes after the
single separator within the established supplied-byte length
bound and alphabet.  The established application policy owner
remains responsible for verifying and classifying the input under
the existing application admission order, and no separate policy
capture is added by this entry.

The prospective return is the bounded redacted typed handoff
carrying the exact admitted envelope, the same original end, the
exact admitted route outcome on the body routes and no route
outcome on the body-free routes, the bounded consumed prefix count
recorded only after complete input and required to equal the
exact lesser of the admitted declared body size and the buffered
suffix size on a body route and zero on a body-free route before
any slice of the buffered bytes, the exact remaining buffered
bytes beyond that admitted prefix retained for the enclosing
owner, and the exact converted supplied form (or its absence)
carried on every route so the
body-free source handoff leaves the exact usable supplied form
for the later source owner, whose current source-policy cut
remains separately owned.  Both phases and the prospective return
are bound to the same original time boundary, and the phase
handoffs are verified before creating outward state: the head
handoff's nominal form and the returned handoff's exact type,
envelope and end keep the fixed safe cause otherwise.  Every
ordinary failure keeps the established fixed refusal mapping: the
head reader's and the composed read phase's fixed content-free
refusals and the accepted-request handoff's fixed refusals are
re-issued by this entry under the entry's own fixed safe message,
and the application admission's typed refusal propagates
unchanged.  No collected head byte, parsed field, supplied byte,
request data, stream detail or original exception escapes or is
retained on a refusal or in its outward frame, and the head
handoff, the converted supplied form, the phase handoff and the
prospective return are cleared from this entry's own frame on
every path while the accepted stream is never closed and a
non-Exception BaseException propagates by identity after that
local cleanup.  The liveness, source, answer and search routes
and every downstream owner stay in their already reviewed owners.

Boundaries: this scope accepts no destination, performs no
dispatch, listener setup or direct connection, applies no
application authorization, performs no model work and makes no
extra read or retry; the composed owners stay byte-identical.
Synthetic tests only, over an actual test-owned connected stream.
Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

from .private_online_http_body_read import (
    FIXED_BODY_READ_REASONS,
    FixedBodyReadRefused,
)
from .private_online_http_envelope import AdmittedHTTPEnvelope
from .private_online_http_request_head import (
    HTTPRequestHeadHandoff,
    HTTPRequestHeadRefused,
    HTTP_REQUEST_HEAD_REASONS,
    read_online_http_request_head,
)
from .private_online_operation_admission import _DEADLINE_EXPIRED
from .private_online_route_admission import OnlineRouteAdmission
from .private_online_serving_request_handoff import (
    HANDOFF_REFUSAL_REASONS,
    ServingRequestHandoff,
    ServingRequestHandoffRefused,
    handoff_accepted_request,
)
from .supplied_policy import (
    _SUPPLIED_BYTES_ALPHABET,
    _SUPPLIED_BYTES_MAX_BYTES,
    _SUPPLIED_BYTES_MIN_BYTES,
)

__all__ = [
    "ServingInputHandoff",
    "ServingInputRefused",
    "SERVING_INPUT_REASONS",
    "read_online_serving_input",
]

# The one fixed generic configured-input cause, the same convention
# as the reviewed fixed-end entries: a perturbed phase handoff or
# result never asserts a more specific cause.
_REFUSED = "refused"

# The fixed content-free cause vocabulary: the reviewed head
# reader's causes, the reviewed fixed-body read owner's causes
# (re-issued through the composed handoff), the accepted-request
# handoff's causes, and this entry's own two conversion causes.
# No collected head byte, parsed field, supplied byte or
# configured value ever names a cause.
SERVING_INPUT_REASONS = tuple(
    dict.fromkeys(
        HTTP_REQUEST_HEAD_REASONS
        + FIXED_BODY_READ_REASONS
        + HANDOFF_REFUSAL_REASONS
        + ("scheme", "supplied-value")
    )
)


class ServingInputRefused(ValueError):
    """A content-free bounded refusal of the private serving input.

    The outward value is the fixed safe message; the stable cause
    is the fixed vocabulary in ``reason``.  No collected head byte,
    parsed field, supplied byte, request data, stream detail or
    original exception leaves the refusal, and no caught cause or
    context is retained on a refusal raised from this entry.
    """

    def __init__(self, reason):
        if reason not in SERVING_INPUT_REASONS:
            raise ValueError("serving input refused")
        super().__init__("serving input refused")
        self.reason = reason


class _EndCrossed(Exception):
    """Internal marker: a completion was observed past the one
    original end.  Never escapes the entry; it maps to the definite
    deadline refusal."""


class _SchemeRefused(Exception):
    """Internal marker: the admitted authorization field value is
    not the strict ``Bearer`` single-space field form."""


class _SuppliedValueRefused(Exception):
    """Internal marker: the exact bytes after the single
    separator are not within the established supplied-byte
    bound and alphabet."""


@dataclass(frozen=True, slots=True, repr=False)
class ServingInputHandoff:
    """Bounded redacted success return: the trusted admitted
    envelope, the same original end, the exact admitted route
    outcome (the reviewed fixed-end application admission) on the
    body routes and no route outcome on the body-free routes, the
    bounded consumed prefix count recorded only after complete
    input, the exact remaining buffered bytes beyond that admitted
    prefix retained for the enclosing owner, and the exact
    converted supplied form (or its absence) carried on every
    route so the body-free source handoff leaves the exact usable
    supplied form for the later source owner.  The representation
    is redacted: no request, policy, envelope, identity or
    supplied material is ever rendered.
    """

    envelope: AdmittedHTTPEnvelope
    end: float
    route_admission: OnlineRouteAdmission | None
    consumed_prefix_bytes: int
    supplied_form: bytes | None
    unconsumed_suffix: bytes

    def __repr__(self) -> str:
        return "ServingInputHandoff(<redacted>)"


def _still_within(end):
    # A completion observed past the one original end releases no
    # usable input handoff.
    if time.monotonic() >= end:
        raise _EndCrossed()


def _convert_supplied_form(authorization):
    # The narrow conversion of the admitted ``Authorization`` field
    # value to the exact supplied-byte input the existing
    # application owner expects, or its absence: the strict
    # accepted field form is exactly one bounded scheme, one
    # single space separator and one bounded value, the scheme
    # admitted by its ASCII case-insensitive value against the
    # single admitted scheme ``Bearer``, and the value the exact
    # supplied bytes after the single separator within the
    # established supplied-byte length bound and alphabet.  The
    # policy owner still verifies and classifies the input; this
    # conversion adds no policy capture.
    if authorization is None:
        return None
    index = authorization.find(b" ")
    if index <= 0:
        raise _SchemeRefused()
    scheme = authorization[:index]
    if scheme.lower() != b"bearer":
        raise _SchemeRefused()
    token = authorization[index + 1 :]
    if not _SUPPLIED_BYTES_MIN_BYTES <= len(token) <= _SUPPLIED_BYTES_MAX_BYTES:
        raise _SuppliedValueRefused()
    if any(byte not in _SUPPLIED_BYTES_ALPHABET for byte in token):
        raise _SuppliedValueRefused()
    return token


def _bind_head_handoff(head, end):
    # The reviewed head reader's returned handoff is the exact
    # nominal typed form with the same original end: a malformed
    # or foreign head handoff, or one whose owned fields are not
    # observable or whose end differs from the trusted end,
    # releases no usable phase input.  One fixed generic cause.
    envelope = _request_input = authorization = suffix = None
    bound = None
    end_field = None
    try:
        if type(head) is not HTTPRequestHeadHandoff:
            raise ServingInputRefused(_REFUSED)
        try:
            bound = (
                head.envelope,
                head.request_input,
                head.authorization,
                head.buffered_suffix,
                head.end,
            )
        except AttributeError:
            bound = None
        if bound is None:
            raise ServingInputRefused(_REFUSED)
        envelope, _request_input, authorization, suffix, end_field = bound
        if type(end_field) is not float:
            raise ServingInputRefused(_REFUSED)
        if end_field != end:
            raise ServingInputRefused(_REFUSED)
        return envelope, authorization, suffix
    finally:
        # The admitted head handoff and its observed owned fields
        # are cleared from this helper's retained frame on every
        # path, including its fixed refusal exits.
        head = None
        bound = None
        envelope = None
        _request_input = None
        authorization = None
        suffix = None
        end_field = None


def _bind_handoff_result(handoff, envelope, end, suffix_length):
    # The composed handoff's returned result is the exact nominal
    # typed form with the exact admitted envelope and the same
    # original end: a malformed private result, a nominal result
    # whose owned fields are not observable, or an admitted result
    # with a non-primitive end, a different envelope, a different
    # end or a consumed prefix count that is not the exact
    # admitted count keeps the fixed safe cause.
    bound = None
    envelope_field = end_field = route_admission = None
    consumed = None
    try:
        if type(handoff) is not ServingRequestHandoff:
            raise ServingInputRefused(_REFUSED)
        try:
            bound = (
                handoff.envelope,
                handoff.end,
                handoff.route_admission,
                handoff.consumed_prefix_bytes,
            )
        except AttributeError:
            bound = None
        if bound is None:
            raise ServingInputRefused(_REFUSED)
        envelope_field, end_field, route_admission, consumed = bound
        if envelope_field is not envelope:
            raise ServingInputRefused(_REFUSED)
        if type(end_field) is not float:
            raise ServingInputRefused(_REFUSED)
        if end_field != end:
            raise ServingInputRefused(_REFUSED)
        # The consumed prefix count is the exact integer equal to
        # the lesser of the admitted declared body size and the
        # buffered suffix size on a body route, and zero on a
        # body-free route, before any slice of the buffered bytes.
        if envelope.body_length is None:
            expected_consumed = 0
        else:
            expected_consumed = min(envelope.body_length, suffix_length)
        if type(consumed) is not int or consumed != expected_consumed:
            raise ServingInputRefused(_REFUSED)
        return route_admission, consumed
    finally:
        # The phase handoff result and its observed owned fields
        # are cleared from this helper's retained frame on every
        # path, including its fixed refusal exits.
        handoff = None
        bound = None
        envelope_field = None
        end_field = None
        route_admission = None
        consumed = None


def read_online_serving_input(
    stream, *, end, head_bound_bytes, read_bound_bytes,
    body_ceiling_bytes, request_id, reader, max_result_count,
    supported_retrieval_modes, supported_response_languages,
):
    """Compose one private serving input handoff under one exact
    absolute caller-owned end.

    The trusted serving owner supplies the already accepted input
    stream, the trusted configuration supplies the finite head
    bound, the finite read bound and the already selected byte
    ceiling, and the trusted caller supplies the original absolute
    monotonic end, the server request identity, the operator-owned
    reader and the selected request limits.  The admission runs
    the two existing phases once over that one accepted socket:
    the reviewed bounded head read in its fixed pre-io phase
    order, the narrow Bearer conversion of the admitted
    authorization field value to the exact supplied-byte input,
    and the existing accepted-request handoff with that exact
    envelope, stream, buffered suffix, end, ceiling, identity,
    reader, converted supplied form and limits.  The body-free
    routes return their admitted envelope under the same end with
    zero body work and zero search/answer admission, and the exact
    converted supplied form (or its absence) is carried on every
    route so the body-free source handoff leaves the exact usable
    supplied form for the later source owner.  The remaining
    buffered bytes beyond the admitted consumed prefix are
    preserved in the return's exact redacted bytes field for the
    enclosing owner, with the consumed-prefix count required to
    equal the exact lesser of the admitted declared body size and
    the buffered suffix size on a body route and zero on a
    body-free route before slicing.  Both
    phases and the
    prospective return are bound to the same original time
    boundary, and the phase handoffs are verified before creating
    outward state.  Every ordinary failure keeps the established
    fixed refusal mapping: the head reader's and the composed read
    phase's fixed content-free refusals and the accepted-request
    handoff's fixed refusals are re-issued by this entry under
    the entry's own fixed safe message, and the application
    admission's typed refusal propagates unchanged.  The head
    handoff, the converted supplied form, the phase handoff and
    the prospective return are cleared from this entry's own
    retained frame on success and on every failure, without
    changing the fixed content-free refusals or the identity
    propagation of a non-Exception BaseException, while the
    accepted stream is never closed.  No request text or supplied
    bytes appear in public status or exception context.
    """
    head = None
    envelope = authorization = suffix = None
    form = None
    unconsumed = None
    handoff = None
    result = None
    head_refusal = None
    handoff_refusal = None
    read_refusal = None
    conversion_refusal = None
    end_crossed = False
    try:
        # Phase one: the reviewed bounded head read over the one
        # already accepted owned socket, under the same original
        # end, in its fixed pre-io phase order.
        head = read_online_http_request_head(
            stream,
            end=end,
            head_bound_bytes=head_bound_bytes,
            read_bound_bytes=read_bound_bytes,
            body_ceiling_bytes=body_ceiling_bytes,
        )
        # The phase handoff is verified before creating outward
        # state: the nominal form, the observable owned fields and
        # the same original end.
        envelope, authorization, suffix = _bind_head_handoff(head, end)
        # The narrow conversion of the admitted authorization
        # field value to the exact supplied-byte input, between
        # the two phases; the policy owner still verifies and
        # classifies it.
        form = _convert_supplied_form(authorization)
        # Phase two: the existing accepted-request handoff with
        # that exact envelope, stream, buffered suffix, end,
        # ceiling, identity, reader, converted supplied form and
        # limits, keeping its existing fixed refusal mapping.
        handoff = handoff_accepted_request(
            envelope,
            stream,
            suffix,
            end=end,
            body_ceiling_bytes=body_ceiling_bytes,
            request_id=request_id,
            reader=reader,
            supplied_bytes=form,
            max_result_count=max_result_count,
            supported_retrieval_modes=supported_retrieval_modes,
            supported_response_languages=supported_response_languages,
        )
        # The phase handoff is verified before creating outward
        # state: the exact nominal type, the exact admitted
        # envelope and the same original end.
        route_admission, consumed = _bind_handoff_result(
            handoff, envelope, end, len(suffix)
        )
        # The remaining buffered bytes beyond the admitted
        # consumed prefix stay with the enclosing owner.
        unconsumed = suffix[consumed:]
        result = ServingInputHandoff(
            envelope=envelope,
            end=end,
            route_admission=route_admission,
            consumed_prefix_bytes=consumed,
            supplied_form=form,
            unconsumed_suffix=unconsumed,
        )
        # The final original-end observation belongs immediately
        # before the prospective return is released: a completion
        # observed at its creation releases nothing.
        _still_within(end)
        return result
    except _EndCrossed:
        end_crossed = True
    except _SchemeRefused:
        conversion_refusal = "scheme"
    except _SuppliedValueRefused:
        conversion_refusal = "supplied-value"
    except HTTPRequestHeadRefused as refused:
        head_refusal = refused.reason
    except ServingRequestHandoffRefused as refused:
        handoff_refusal = refused.reason
    except FixedBodyReadRefused as refused:
        read_refusal = refused.reason
    finally:
        # The head handoff (with its admitted authorization and
        # buffered suffix), the converted supplied form, the phase
        # handoff and the prospective return are cleared from this
        # entry's own retained frame on success and on every
        # failure, without changing the fixed content-free
        # refusals or the identity propagation of a non-Exception
        # BaseException.
        head = None
        envelope = None
        authorization = None
        suffix = None
        form = None
        unconsumed = None
        handoff = None
        result = None
    if head_refusal is not None:
        # The reviewed head reader's established finite
        # attributable failure, re-issued after the handler exits
        # and the frame is cleaned: no caught cause or context is
        # retained on the refusal that escapes the entry.
        raise ServingInputRefused(head_refusal)
    if handoff_refusal is not None:
        # The accepted-request handoff's fixed refusal, re-issued
        # the same way under this entry's own fixed safe message.
        raise ServingInputRefused(handoff_refusal)
    if read_refusal is not None:
        # The composed read phase's established finite
        # attributable failure (re-issued by the handoff),
        # re-issued the same way.
        raise ServingInputRefused(read_refusal)
    if conversion_refusal is not None:
        # The narrow conversion's fixed content-free cause, issued
        # after the handler exits: no caught cause or context is
        # retained.
        raise ServingInputRefused(conversion_refusal)
    if end_crossed:
        # A definite expiry at the original-end checkpoint before
        # the prospective return is released, issued after the
        # cleanup: no caught cause or context is retained.
        raise ServingInputRefused(_DEADLINE_EXPIRED)
