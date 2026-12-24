"""Private search and answer route request admission under one fixed end
(objective 014).

Composes the reviewed private components for one private search/answer
entry (ARCH 13.1-13.3/16.1-16.4 boundary, provenance A/I) under one
absolute caller-owned monotonic end pre-established by the trusted
caller before any parse or policy work: the exact transport-neutral
body parser (``admit_online_request_body``), the bounded typed request
validator (``admit_online_request``) and the fixed-end typed online
operation admission (``_admit_online_operation_fixed_end``) with its
existing trusted ``PolicyCaptureReader``.  The trusted caller
establishes the server request ID, the original absolute monotonic end
and the exact ``OnlineRoute``; the owner chooses the fixed operation
tuple for that route from the already witnessed ``("search",
"sources:read")`` and ``("answer", "sources:read")`` bindings, so the
request cannot supply authority or substitute a route.

Parsing and typed validation precede any current policy read: the byte
ceiling and every body cause stay in the parser, every field cause and
its allowlisted field stay in the typed owner, and the exact nominal
reader and the trusted route's exact required operations are admitted
by the policy owner before any reader call.  The composed entry itself
observes the one original end: the trusted exact finite float end and
the remaining budget within the existing whole-request ceiling are
 admitted before any decode, a definitely expired end refuses before
 any parse or policy work, and the original end is rechecked upon each
 phase completion and, after constructing the final route outcome (the
 success envelope or the definite denial), before it can escape, so a
 completion observed past that end releases no usable success and no
 late authorization denial.  The end is preserved through every phase
with no relative reset: the exact same end is stored on the yielded
policy admission.  The owner-chosen route operation binding is a
read-only mapping of immutable tuples: no caller can replace the fixed
route binding.

Success yields one small frozen redacted envelope preserving the
trusted server request ID, the chosen route, the admitted immutable
request fields, the exact bounded policy operation admission (the exact
legacy ``PolicyRequestAdmission`` record alongside the immutable
owner-binding to the route's exact required operations at the same end)
and the original end; no request, policy or identity material is ever
rendered by its representation.  Every ordinary failure is one small
transport-neutral bounded ``OnlineRouteRefused`` with a fixed cause
and, only when the typed validation established one, one allowlisted
validation field: the parser's definite body ceiling stays distinct
from typed validation, the policy owner's definite operation denial,
its one fixed private authentication result and the deadline expiry
keep their specific bounded causes, and every other
policy refusal stays one fixed generic refused cause.  No HTTP status
is assigned, no more specific policy cause is asserted, and no supplied
bytes, request content, exception, policy internal or collaborator is
retained on a refusal; the application supplied bytes and the
supplied_bytes reference are cleared from this new owner's own retained
frame on success and on every failure.  A non-Exception BaseException
propagates by identity, preserving the owned reader's system
interruption and cleanup semantics.  No extra read or retry is made:
the composed owners' exact phase order and single observation
discipline are unchanged, and the existing body, typed and policy
owners stay byte-identical.

Boundaries: fresh source-only admission, scope intersection, pin
selection or attachment, queue, retrieval, model dispatch, network
transport and production remain outside this scope.  The entry adds no
public callable: the exact trusted route, the trusted server request
ID, the pre-established end, the exact admitted reader and the
configured serving inputs are the only admission surface, and no root
path, arbitrary selector, caller callback, view bytes, match DTO, HTTP
status or dispatch is accepted.  Synthetic tests only: no write, no
supplied_bytes provisioning, no current authority invocation, no dispatch.
"""

from __future__ import annotations

import math
import time
import types
from dataclasses import dataclass

from .citation_registry import MAX_REQUEST_ID
from .private_online_operation_admission import (
    _DEADLINE_EXPIRED,
    _OPERATION_DENIED,
    _UNAUTHENTICATED,
    OnlineOperationAdmission,
    OnlineOperationOutcome,
    _admit_online_operation_fixed_end,
)
from .private_online_request import (
    FIELD_NAMES,
    OnlineAnswerRequest,
    OnlineRequestShapeRefused,
    OnlineSearchRequest,
    REQUEST_SHAPE_REASONS,
    admit_online_request,
)
from .private_online_request_body import (
    OnlineRequestRefused,
    OnlineRoute,
    REQUEST_BODY_REASONS,
    admit_online_request_body,
)
from .private_policy_request import _MAX_DEADLINE_MS, PolicyRequestError

__all__ = [
    "OnlineRouteAdmission",
    "OnlineRouteRefused",
    "ROUTE_OPERATIONS",
    "ROUTE_REFUSAL_REASONS",
]

# The owner-chosen fixed operation tuple per trusted route: the already
# witnessed search and answer bindings, never a caller-supplied choice.
# Read-only: no caller can replace the fixed route binding.
ROUTE_OPERATIONS = types.MappingProxyType(
    {
        OnlineRoute.SEARCH: ("search", "sources:read"),
        OnlineRoute.ANSWER: ("answer", "sources:read"),
    }
)

# The one fixed generic policy cause: an ambiguous or ordinary policy
# refusal never asserts a more specific cause.
_REFUSED = "refused"

# The fixed content-free cause vocabulary: the parser's causes (its
# definite body ceiling included, distinct from validation), the typed
# validator's causes, this entry's own request-ID cause and the policy
# owner's specific denial, one fixed private authentication result,
# definite expiry and generic refused causes.
ROUTE_REFUSAL_REASONS = (
    REQUEST_BODY_REASONS
    + REQUEST_SHAPE_REASONS
    + ("request-id", _UNAUTHENTICATED, _OPERATION_DENIED,
       _DEADLINE_EXPIRED, _REFUSED)
)


class OnlineRouteRefused(ValueError):
    """A content-free bounded refusal of the private route request.

    The outward value is the fixed safe message; the stable cause is
    the fixed vocabulary in ``reason`` and ``field`` is at most one
    allowlisted validation field name, only when the typed validation
    established it.  No raw request content, caller label, policy
    material or original exception leaves the refusal.
    """

    def __init__(self, reason, field=None):
        if reason not in ROUTE_REFUSAL_REASONS:
            raise ValueError("online route request refused")
        if field is not None and field not in FIELD_NAMES:
            raise ValueError("online route request refused")
        super().__init__("online route request refused")
        self.reason = reason
        self.field = field


@dataclass(frozen=True, slots=True, repr=False)
class OnlineRouteAdmission:
    """Bounded redacted success return: the trusted server request ID,
    the chosen route and its admitted immutable request fields, the
    exact bounded policy operation admission (the exact legacy
    ``PolicyRequestAdmission`` record alongside the immutable
    owner-binding to the route's exact required operations at the same
    end) and the original absolute monotonic end, preserved through
    every phase.  The representation is redacted: no request, policy
    or identity material is ever rendered.
    """

    request_id: str
    route: OnlineRoute
    request: OnlineSearchRequest | OnlineAnswerRequest
    operation: OnlineOperationAdmission
    end: float

    def __repr__(self) -> str:
        return "OnlineRouteAdmission(<redacted>)"


def _admit_request_id(request_id):
    # The trusted server request identity under the existing bounded ID
    # shape: exact str within the retained 1..128 bound, strictly
    # UTF-8 encodable.  One fixed content-free cause.
    if type(request_id) is not str or not 1 <= len(request_id) <= MAX_REQUEST_ID:
        raise OnlineRouteRefused("request-id")
    encodable = True
    try:
        request_id.encode("utf-8", "strict")
    except UnicodeEncodeError:
        encodable = False
    if not encodable:
        # Emitted after the handler exits: no original exception is
        # retained.
        raise OnlineRouteRefused("request-id")


class _EndCrossed(Exception):
    """Internal marker: a completion was observed past the one
    original end.  Never escapes the entry; it maps to the definite
    deadline refusal."""

    def __init__(self) -> None:
        super().__init__()


def _still_within(end):
    # A completion observed past the one original end releases no
    # usable success and no late authorization denial.
    if time.monotonic() >= end:
        raise _EndCrossed()


def _admit_end_fixed(end):
    # The trusted exact finite float end and the remaining
    # whole-request ceiling, admitted before any decode: one fixed
    # generic refused cause for a malformed or over-ceiling end, and
    # the definite expiry refusal before any parse or policy work for
    # an end already at or past the current monotonic time.
    if type(end) is not float or not math.isfinite(end):
        raise OnlineRouteRefused(_REFUSED)
    if end - time.monotonic() > _MAX_DEADLINE_MS / 1000.0:
        raise OnlineRouteRefused(_REFUSED)
    if end - time.monotonic() <= 0.0:
        raise _EndCrossed()


def _admit_online_route_request_fixed_end(
    raw, request_id, *, route, end, reader, supplied_bytes,
    body_ceiling_bytes, max_result_count,
    supported_retrieval_modes, supported_response_languages,
):
    """One private search/answer entry under one exact absolute
    caller-owned end: the trusted caller establishes the server
    request ID, the original end and the exact trusted route, and the
    owner admits them in the fixed phase order -- the trusted request
    identity, the exact finite float end under the remaining
    whole-request ceiling, the exact reviewed body parse, the bounded
    typed validation, and only then the current policy read through
    the fixed-end typed online operation admission with the
 owner-chosen fixed operation tuple for the trusted route.  The
 original end is rechecked upon each phase completion and, after
 constructing the final route outcome -- the success envelope or the
 definite denial -- before it can escape, so a completion observed
 past that end releases no usable success and no late authorization
 denial.  Every ordinary
    failure is one fixed content-free cause (the parser's definite
    body ceiling distinct from typed validation, the policy owner's
    definite operation denial and deadline expiry, and its one generic
    refused cause for every ambiguous or ordinary policy refusal), and
    no HTTP status, more specific policy cause, supplied bytes,
    request content, exception, policy internal or collaborator is
    retained on a refusal.  The application supplied bytes and the
    supplied_bytes reference are cleared from this entry's own retained
    frame on success and on every failure, without changing the fixed
    content-free refusals or the identity propagation of a
    non-Exception BaseException.  The entry makes no extra read or
    retry: the composed owners' exact phase order, single
    observation discipline and fixed-end budget are unchanged.
    """
    refusal = None
    result = None
    try:
        try:
            _admit_request_id(request_id)
            _admit_end_fixed(end)
            body = admit_online_request_body(
                raw, route=route, body_ceiling_bytes=body_ceiling_bytes)
            _still_within(end)
            request = admit_online_request(
                body,
                max_result_count=max_result_count,
                supported_retrieval_modes=supported_retrieval_modes,
                supported_response_languages=supported_response_languages,
            )
            _still_within(end)
            # The owner chooses the fixed operation tuple for the
            # trusted route; the request cannot supply authority or
            # substitute a route.  Parsing and typed validation have
            # already preceded this current policy read.
            operations = ROUTE_OPERATIONS[body.route]
            operation = _admit_online_operation_fixed_end(
                reader, supplied_bytes, end=end, operations=operations)
            # The policy phase completion against the one original
            # end: a late completion releases neither a usable
            # success nor a late authorization denial.
            _still_within(end)
            if type(operation) is OnlineOperationOutcome:
                # The policy owner's one specific bounded denial, its
                # one fixed private authentication result or the
                # definite expiry against the one original end: one
                # fixed cause each, never a usable success.
                refusal = OnlineRouteRefused(operation.kind)
            else:
                # The exact bounded success envelope: the admitted
                # immutable fields, the chosen route, the exact policy
                # operation admission and the original end, with no
                # relative reset.
                result = OnlineRouteAdmission(
                    request_id=request_id, route=body.route,
                    request=request, operation=operation, end=end)
            # The final owner-end check after constructing either the
            # success or the definite denial, before either can
            # escape: a completion observed past the one original end
            # releases no usable success and no late authorization
            # denial.
            _still_within(end)
        except _EndCrossed:
            # A definite expiry at one of the fixed-end checkpoints:
            # before any decode, upon a phase completion, or upon the
            # final route outcome after constructing the success or
            # the definite denial.
            refusal = OnlineRouteRefused(_DEADLINE_EXPIRED)
        except OnlineRequestRefused as exc:
            # The parser's fixed content-free cause: its definite
            # body ceiling stays distinct from typed validation, and
            # no parser detail or raw fragment is retained.
            refusal = OnlineRouteRefused(exc.reason)
        except OnlineRequestShapeRefused as exc:
            # The typed owner's fixed cause with its allowlisted
            # validation field when established; no raw value or
            # parser detail leaves the refusal.
            refusal = OnlineRouteRefused(exc.reason, exc.field)
        except PolicyRequestError:
            # The policy owner's ambiguous or ordinary phase failure:
            # one fixed generic refused cause, no more specific policy
            # cause and no original exception retained.
            refusal = OnlineRouteRefused(_REFUSED)
        # Raised after the handler exits: no caught cause or context
        # is retained; a non-Exception BaseException already
        # propagated by identity through the outer span.
        if refusal is not None:
            raise refusal
        return result
    finally:
        # The application supplied bytes and the supplied_bytes reference
        # are cleared from this new owner's own retained frame on
        # success and on every failure, without changing the fixed
        # content-free refusals or the identity propagation of a
        # non-Exception BaseException.
        raw = None
        supplied_bytes = None
