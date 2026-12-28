"""Bounded status-route connection for the body-free health and
readiness routes (objective 014, PAR-014-SERVING-STATUS-ROUTE-A,
extended by PAR-014-SERVING-STATUS-INPUT-CONSUMER-A and
PAR-014-SERVING-CURRENT-READINESS-A).

One private bounded connection between the reviewed serving input
owners and the reviewed serving status projection and fixed HTTP
response stage: it consumes the exact accepted request input of an
already accepted body-free request - the original serving handoff or
the exact accepted input handoff of the reviewed serving input
owner - the same trusted absolute monotonic end, the configured body
cap and the existing trusted readiness observations, and returns the
complete nominal staged response of the existing exact stage - the
exact head bytes and the complete bounded status body - or the
established fixed content-free staging refusal.  The existing exact
stage keeps ownership of the owned status-to-body combination, the
owned content kind, the exact content length in bytes and the fixed
Connection: close policy line, and the enclosing serving caller
keeps the accepted stream, which this owner never receives: the
handoff value is the only request input, and the supplied form and
the retained buffered suffix that travel with the exact accepted
input handoff stay with the enclosing input owner, outside the
projected body and the staged result.

The two owned status routes keep their exact route contract: the
health route consumes the real body-free handoff to the live-process
observation and stages the exact bounded OK liveness response, with
zero readiness projection, zero model work, zero source access and
zero application admission; the readiness route consumes the
existing trusted observations and stages the exact ready or
unavailable token under the existing 200 and 503 mappings, so a
bounded stale or absent observation control keeps the explicit stable
unavailable result.  The readiness route's trusted status-policy slot
carries either the exact trusted policy observation, which reaches
the projection unchanged, or the serving owners' trusted policy
capture reader: on the reader the reviewed current policy
observation owner observes the actual selected policy once under the
same admitted original end, the exact observed policy is the sole
policy input of the projection, the fixed observation refusal keeps
the policy input absent, and the direct projection interface of the
exact trusted policy observation is retained.  The outward body and
head contain only the existing bounded status and wire fields; the
operator-side reasons stay private on the readiness observation, and
every setup fault stays content-free.

Safety structure:

1. the handoff is the exact private serving handoff type or the
   exact accepted input handoff type of the reviewed serving input
   owner, with every owned field observable, bound field for field
   before anything else: a partial or unobservable field keeps the
   fixed combination cause, and on the exact accepted input handoff
   the exact converted supplied form (or its absence) and the exact
   remaining buffered bytes beyond the admitted prefix are bound by
   their exact primitive types and never used afterwards, staying
   outside the projected body and the staged result;
2. the accepted envelope is re-admitted field for field by the
   reviewed fixed-body read owner - exact envelope type, canonical
   route kind, exact admitted transport method, the
   route-consistent address fields and the body-free shape (no body
   expectation on the two owned status routes) and the route's one
   allowed method;
3. the route is one of the two owned status routes, the absence of an
   application admission is bound (the body-free handoff carries no
   route outcome) and the body-free consumed prefix count is exactly
   zero with the exact integer type;
4. the trusted end is bound exactly as the reviewed fixed stage
   admits it - exact finite float within the accepted whole-request
   deadline cap and not already at or past the current monotonic
   time - and it must match the handoff's original end before any
   projection: the stored original end is admitted as an exact
   finite float before any equality comparison, so a foreign stored
   end keeps the fixed end refusal without a value comparison, and a
   foreign, over-ceiling or mismatched supplied end releases no
   projection;
5. only then the projection: the health route takes the live-process
   observation with no serving input and never touches the
   readiness observations, and the readiness route first resolves the
   trusted status-policy slot - the exact trusted policy observation
   passes through unchanged for the direct projection interface, and
   the serving owners' trusted policy capture reader is observed once
   by the reviewed current policy observation owner under the same
   admitted original end, whose exact observed policy is the sole
   policy input of the projection, whose fixed observation refusal
   keeps the policy input absent, and whose missing or foreign
   observation result keeps the fixed combination refusal before any
   projection - on the distinct private connected entry of the
   normal serving connection the exactly absent startup pair, the
   trusted startup selection and the snapshot both absent as
   forwarded by the configured entry after a crossed or spent
   startup end, keeps the existing plain status 503 with the
   existing unavailable status body after that observation step,
   with zero readiness projection, while the direct status entry
   keeps the direct setup fault for an absent selection - and only
   then projects the existing trusted observations through the
   reviewed projection; each owned status route requires its own
   exact projection outcome kind and its observable bounded status
   field before staging, and every malformed observation or outcome,
   and the liveness projector's typed setup error, keep one fixed
   content-free setup refusal before any stage work;
6. the one nominal status-to-body pair (200 with the alive or ready
   token, 503 with the unavailable token) is handed to the existing
   exact stage, which owns the cap, the body admission, the head
   bytes and the one final clock observation after construction and
   immediately before release, and the stage's staged value or fixed
   refusal is returned unchanged, so a final cutoff crossing the
   same original end withholds the staged value here as well.

The stage's closed fixed content-free refusal vocabulary is the
outward cause vocabulary of this owner: a foreign or partial
handoff of either accepted kind, envelope, status route or present
application admission, a nonzero or foreign consumed prefix count, a
foreign retained byte field on the exact accepted input handoff, and
a malformed readiness observation, outcome or outcome kind, keep the
fixed combination cause; a foreign, over-ceiling or mismatched end, and a foreign
stored end, keep the fixed end cause; a partially initialized nominal
outcome keeps the same fixed combination refusal; and a crossing
observed at the end binding, at the projection or at the stage's
final cutoff keeps the fixed definite deadline cause.  No input value, supplied text,
key, path, hash or lower-level exception context escapes.  The owner
performs no model work, no header parsing, no source read and no
listener operation, it reads no policy wire byte itself and retains
no policy material outside the reviewed observation owner, and it
mutates no returned evidence; delivery and normal cleanup remain
separate owners.  All synthetic and offline; no representative
measurement, deployed service, GPU, precision or installed-service
qualification is established.  Baseline NOT_RUN. DHA NONE.
"""
from __future__ import annotations

import math
import time

from . import private_online_http_envelope as hpe
from . import private_online_http_response as hpr
from . import private_online_serving_policy_observation as psop
from . import private_online_serving_status as ss
from . import private_policy_capture as ppc
from .private_online_http_body_read import (
    FixedBodyReadRefused,
    _admit_envelope,
)
from .private_online_operation_admission import _DEADLINE_EXPIRED
from .private_online_serving_input import ServingInputHandoff
from .private_online_serving_request_handoff import ServingRequestHandoff
from .private_policy_request import _MAX_DEADLINE_MS

__all__ = [
    "STATUS_ROUTE_KINDS",
    "serve_status_route",
]

# The two owned body-free status routes of the future normal serving
# entry; nothing else is a status route.
STATUS_ROUTE_KINDS = frozenset(
    {hpe.HTTPRouteKind.HEALTH, hpe.HTTPRouteKind.READINESS})

_STATUS_OK = 200
_STATUS_SERVICE_UNAVAILABLE = 503

# Attribute presence is checked before any use: an incompletely
# constructed nominal outcome maps to the fixed content-free
# refusal before any unsupported attribute is used.
_MISSING = object()


def _refused(reason):
    return hpr.HTTPResponseStagingRefused(hpr.KIND_REFUSED, reason)


def _admit_status_handoff(handoff):
    # The exact accepted request input, bound field for field before
    # any projection: the original serving handoff or the exact
    # accepted input handoff of the reviewed serving input owner,
    # each with every owned field observable, the accepted envelope
    # re-admitted field for field by the reviewed fixed-body read
    # owner (which also binds the body-free shape on the two owned
    # status routes), one of the two owned status routes, the
    # absence of an application admission and the exactly zero
    # consumed prefix count with the exact integer type.  On the
    # exact accepted input handoff the exact converted supplied form
    # (or its absence) and the exact remaining buffered bytes beyond
    # the admitted prefix are bound by their exact primitive types
    # and never used afterwards: they stay with the enclosing input
    # owner, outside the projected body and the staged result.  One
    # fixed content-free cause, emitted after the handler exits: no
    # caught cause or context is retained.
    input_handoff = type(handoff) is ServingInputHandoff
    if type(handoff) is not ServingRequestHandoff and not input_handoff:
        return _refused(hpr.REASON_COMBINATION)
    supplied_form = unconsumed_suffix = None
    try:
        envelope = handoff.envelope
        handoff.end
        route_admission = handoff.route_admission
        consumed = handoff.consumed_prefix_bytes
        if input_handoff:
            supplied_form = handoff.supplied_form
            unconsumed_suffix = handoff.unconsumed_suffix
    except AttributeError:
        # A nominal handoff whose owned fields are not all
        # observable yet: the fixed cause, emitted after the handler
        # exits.
        return _refused(hpr.REASON_COMBINATION)
    try:
        _admit_envelope(envelope)
    except FixedBodyReadRefused:
        return _refused(hpr.REASON_COMBINATION)
    except AttributeError:
        # A nominal envelope whose owned fields are not observable
        # yet: the fixed cause, emitted after the handler exits.
        return _refused(hpr.REASON_COMBINATION)
    if envelope.route not in STATUS_ROUTE_KINDS:
        return _refused(hpr.REASON_COMBINATION)
    if route_admission is not None:
        return _refused(hpr.REASON_COMBINATION)
    if type(consumed) is not int or consumed != 0:
        return _refused(hpr.REASON_COMBINATION)
    if input_handoff:
        if (type(supplied_form) is not bytes
                and supplied_form is not None
                or type(unconsumed_suffix) is not bytes):
            # A nominal accepted input handoff whose retained byte
            # fields are not the exact primitive form: the fixed
            # cause, emitted after the handler exits.
            return _refused(hpr.REASON_COMBINATION)
    return None


def _admit_status_end(handoff, end):
    # The same trusted absolute monotonic end, bound before any
    # projection: the exact finite float, matching the handoff's
    # original end, within the accepted whole-request deadline cap
    # and not already at or past the current monotonic time, exactly
    # as the reviewed fixed stage admits it.  The stored original end
    # is admitted as an exact finite float before any equality
    # comparison, so a foreign stored end keeps the fixed end refusal
    # without a value comparison.
    if type(end) is not float or not math.isfinite(end):
        return _refused(hpr.REASON_END)
    if type(handoff.end) is not float or not math.isfinite(handoff.end):
        return _refused(hpr.REASON_END)
    if end != handoff.end:
        return _refused(hpr.REASON_END)
    if end - time.monotonic() > _MAX_DEADLINE_MS / 1000.0:
        return _refused(hpr.REASON_END)
    if end - time.monotonic() <= 0.0:
        return _refused(_DEADLINE_EXPIRED)
    return None


def _project(handoff, end, selection, snapshot, policy, gateway, profile,
             fallback, *, connected):
    # The one bounded projection shared by the direct status entry
    # and the private connected status entry, only after every
    # binding above: the health route takes the live-process
    # observation with no serving input and zero readiness work, and
    # the readiness route first resolves the trusted status-policy
    # slot: the exact trusted policy observation passes through
    # unchanged for the direct projection interface, and the serving
    # owners' trusted policy capture reader is observed once by the
    # reviewed current policy observation owner under the same
    # admitted original end, whose exact observed policy is the sole
    # policy input of the projection, whose fixed observation
    # refusal keeps the policy input absent, and whose missing or
    # foreign observation result keeps the fixed combination refusal
    # before any projection.  On the connected entry the exactly
    # absent startup pair - the trusted startup selection and the
    # snapshot both absent - keeps the existing plain status 503
    # with the existing unavailable status body after that
    # observation step, with zero readiness projection, while the
    # direct entry keeps the direct setup fault for an absent
    # selection.  Only then the readiness route projects the
    # existing trusted observations through the reviewed projection.
    # Each owned status route requires its own exact projection
    # outcome kind and its observable bounded status field before
    # staging, and every malformed observation or outcome, and the
    # liveness projector's typed setup error, keep one fixed
    # content-free setup refusal before any stage work.
    if handoff.envelope.route is hpe.HTTPRouteKind.HEALTH:
        try:
            outcome = ss.project_liveness()
        except ss.ServingStatusError:
            return _refused(hpr.REASON_COMBINATION)
        if type(outcome) is not ss.LivenessOutcome:
            return _refused(hpr.REASON_COMBINATION)
        if getattr(outcome, "status", _MISSING) is _MISSING:
            return _refused(hpr.REASON_COMBINATION)
        try:
            return _STATUS_OK, ss.status_body(outcome)
        except ss.ServingStatusError:
            return _refused(hpr.REASON_COMBINATION)
    if type(policy) is ppc.PolicyCaptureReader:
        # The reviewed current policy observation owner over the
        # trusted reader, once per readiness operation under the
        # same admitted original end: the exact observed policy is
        # the sole policy input of the projection, and the fixed
        # observation refusal keeps the policy input absent.
        observed = psop.observe_current_serving_policy(policy, end=end)
        if type(observed) is ss.PolicyObservation:
            policy = observed
        elif type(observed) is psop.PrivatePolicyObservationRefusal:
            policy = None
        else:
            # A missing or foreign observation result: one fixed
            # content-free setup refusal before any projection.
            return _refused(hpr.REASON_COMBINATION)
    if connected and selection is None and snapshot is None:
        # The exactly absent startup pair forwarded by the
        # configured entry after a crossed or spent startup end,
        # after the observation step above: the existing plain
        # status 503 with the existing unavailable status body,
        # with zero readiness projection.
        return _STATUS_SERVICE_UNAVAILABLE, ss.READINESS_UNAVAILABLE
    try:
        outcome = ss.project_readiness(selection, snapshot=snapshot,
                                       policy=policy, gateway=gateway,
                                       profile=profile, fallback=fallback)
    except ss.ServingStatusError:
        return _refused(hpr.REASON_COMBINATION)
    if type(outcome) is not ss.ReadinessOutcome:
        return _refused(hpr.REASON_COMBINATION)
    if getattr(outcome, "status", _MISSING) is _MISSING:
        return _refused(hpr.REASON_COMBINATION)
    try:
        body = ss.status_body(outcome)
    except ss.ServingStatusError:
        return _refused(hpr.REASON_COMBINATION)
    status = (_STATUS_OK if body == ss.READINESS_READY
              else _STATUS_SERVICE_UNAVAILABLE)
    return status, body


def serve_status_route(handoff, *, end, body_cap_bytes,
                       selection=None, snapshot=None, policy=None,
                       gateway=None, profile=None, fallback=None):
    """Connect one accepted body-free status request to the reviewed
    status projection and the existing exact HTTP stage.

    ``handoff`` is the exact accepted request input of the already
    accepted request - the original serving handoff or the exact
    accepted input handoff of the reviewed serving input owner -
    ``end`` the same trusted absolute monotonic end and
    ``body_cap_bytes`` the configured body cap, both received
    explicitly; the readiness observations (``selection`` and the
    optional ``snapshot``, ``policy``, ``gateway``, ``profile`` and
    ``fallback`` observations) are the existing trusted observations
    of the serving owners and are consumed only by the readiness
    route.  The ``policy`` slot carries either the exact trusted
    policy observation, which reaches the projection unchanged, or
    the serving owners' trusted policy capture reader, which the
    reviewed current policy observation owner observes once under
    the admitted original end before the projection.  The handoff
    fields, the accepted envelope, the body-free shape, the absence
    of an application admission and the matching original deadline
    are bound before any projection.  Returns the complete nominal
    staged response - the exact head bytes and the complete bounded
    status body within the cap - or the established fixed
    content-free staging refusal, with no partial staged result.
    """
    return _serve_status(handoff, end=end, body_cap_bytes=body_cap_bytes,
                         selection=selection, snapshot=snapshot,
                         policy=policy, gateway=gateway,
                         profile=profile, fallback=fallback,
                         connected=False)


def _serve_status(handoff, *, end, body_cap_bytes, selection, snapshot,
                  policy, gateway, profile, fallback, connected):
    # The one admitted status body shared by the two entries: the
    # handoff and the matching original end are bound before any
    # projection, the shared projection runs, and the complete
    # nominal staged response or the fixed content-free staging
    # refusal is returned unchanged.
    refused = _admit_status_handoff(handoff)
    if refused is not None:
        return refused
    refused = _admit_status_end(handoff, end)
    if refused is not None:
        return refused
    projected = _project(handoff, end, selection, snapshot, policy,
                         gateway, profile, fallback, connected=connected)
    if type(projected) is not tuple:
        return projected
    status, body = projected
    return hpr.stage_http_response(status, hpr.CONTENT_STATUS, body,
                                   end=end, body_cap_bytes=body_cap_bytes)


def serve_connected_status_route(handoff, *, end, body_cap_bytes,
                                 selection=None, snapshot=None,
                                 policy=None, gateway=None,
                                 profile=None, fallback=None):
    """The distinct private connected entry of the normal serving
    connection over the same admitted status body as the direct
    status entry: the same handoff, end and body-cap admission, the
    same health route and the same trusted status-policy
    observation step under the admitted original end.  The normal
    serving connection reserves this entry for the exact readiness
    request with the exactly absent startup pair, while the health
    route and every supplied readiness request keep the direct
    status entry.  On the readiness route the exactly absent
    startup pair - the trusted startup selection and the snapshot
    both absent, as forwarded by the configured entry after a
    crossed or spent startup end - stages the existing plain status
    503 with the existing unavailable status body after that
    observation step, with zero readiness projection.  Returns the
    complete nominal staged response or the established fixed
    content-free staging refusal, with no partial staged result.
    """
    return _serve_status(handoff, end=end, body_cap_bytes=body_cap_bytes,
                         selection=selection, snapshot=snapshot,
                         policy=policy, gateway=gateway,
                         profile=profile, fallback=fallback,
                         connected=True)
