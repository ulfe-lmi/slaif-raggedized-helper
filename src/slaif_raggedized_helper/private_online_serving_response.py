"""Private bounded serving route response composition (objective 014).

One private bounded composition of the existing transport-neutral
results of the reviewed search, answer and retained source route
owners, and the existing typed refusals of those owners, the serving
input and the serving slot admission, into one complete bounded HTTP
stage (ARCH 15.4, 16.1-16.4 and 19.5 boundary, provenance A/I),
stopping at the exact result of the existing stage.  The trusted
serving caller supplies the same bounded server request identity,
the original absolute end and the body byte ceiling; the result
owner supplies the already authorized payload; the existing refusal
projection and document renderer supply the finite refusal row; and
the existing HTTP stage owns all framing and stays the authority
for its result and final cutoff.

The successful owner payloads - the complete search, answered,
insufficient and retained span documents - are staged without a
byte change: the exact trusted request identity, the fixed safe
success status of the exact owner and the non-empty exact bytes
payload of the existing transport-neutral result are re-admitted
before any comparison, and the complete body value is passed by
identity to the existing stage, whose exact head bytes, JSON kind,
byte-count length, ceiling and original end stay the existing stage
contract.  The existing typed route refusal is mapped through the
already established shared projection to its fixed content-free
wire row, and the non-success retained source results keep their
safe fixed mapping to the established wire row of the same
architecture condition; the already projected route refusal wire,
the fixed inability-to-project result, the serving input refusal
and the serving slot outcome pass through the reviewed document
renderer, so no new outgoing response schema, status or message
enters the stage.

The entry returns the exact existing stage result: the exact
``HTTPResponseStaged`` of the existing stage - the exact head bytes
and the complete body value, the owner document passed by identity
or the rendered refusal document, within the ceiling and before the
original end - or the existing fixed stage refusal of the exact
``HTTPResponseStagingRefused`` shape, the composition's own fixed
content-free reasons issued in that same existing shape and the
stage's own reasons kept unchanged, so the stage owner's actual
nominal output and final cut stay the authority.  A non-success
retained source result, an incomplete nominal result field (a
missing nominal slot) and an unrecognized outcome stay inside the
fixed outward refusal with no ordinary exception.

Safety structure:

1. the trusted body byte ceiling is an ``int`` of at least one,
   received explicitly, and it is the first admission, before any
   identity, end or outcome work;
2. the trusted bounded server request identity is admitted exactly
   as the reviewed refusal wire admits it, before any outcome work;
3. the outcome is admitted by exact type with no coercion of
   unrecognized values: the three existing transport-neutral route
   results, the existing typed route refusal, the already projected
   route refusal wire, the fixed inability-to-project result, the
   serving input refusal and the serving slot outcome are the only
   owned values;
4. each owner result is re-admitted field for field - the exact
   trusted request identity, the fixed safe success status of the
   exact owner and the non-empty exact bytes payload (the exact
   empty payload on the three non-success retained source results)
   - with a missing nominal slot mapped to the fixed outward
   refusal, so an incomplete or foreign result, a changed identity
   or a changed status shape releases no document and no ordinary
   exception;
5. the refusal row is admitted only by the existing projection and
   the reviewed renderer: the nominal value's bounded fields are
   re-admitted there before any comparison or lookup, the exact
   complete document row and field association are the sole
   admission source, and a mismatched row, field or identity, an
   over-cap document or an inability-to-project value releases no
   bytes;
6. the byte ceiling applies to both kinds of complete result: the
   successful owner document and the rendered refusal document, the
   existing stage checking the exact byte count before any head is
   built and the renderer checking the exact encoded document count
   before its bytes release;
7. the original absolute end stays the existing stage contract: the
   exact finite float end, the remaining whole-request ceiling and
   the final clock observation after the complete staged value is
   constructed and immediately before release are all admitted by
   the existing stage, so a malformed end keeps the existing stage
   reason and a definite crossing of the original end before stage
   release keeps the existing definite stage refusal with no usable
   HTTP bytes.

Every failure is one fixed content-free typed refusal: a foreign
ceiling, identity, outcome, result or row never releases head or
body bytes, and no input value, owner diagnostic, supplied text,
key, path or lower-level exception context escapes.  The
composition performs no input read, route execution, new
authorization, socket delivery or listener operation, and the
read-only liveness and readiness staging stays in its existing
owner.  All synthetic and offline; no representative measurement,
deployed service, GPU, precision or installed-service
qualification is established.  Baseline NOT_RUN. DHA NONE.
"""
from __future__ import annotations

from . import private_online_answer_route as par
from . import private_online_http_response as phr
from . import private_online_refusal_wire as prw
from . import private_online_route_admission as pra
from . import private_online_search_route as psr
from . import private_online_serving_input as psin
from . import private_online_serving_slots as psl
from . import private_online_source_route as psrs

__all__ = (
    "SERVING_ROUTE_RESPONSE_REASONS",
    "stage_serving_route_response",
)

# The existing stage's one explicit success status and JSON kind:
# the successful owner payload is the already produced complete
# JSON document, staged without a byte change.
_STATUS_OK = 200

# The fixed content-free composition reasons: no owner diagnostic,
# result field, supplied text or identity detail can supply one.
REASON_CEILING = "route ceiling refused"
REASON_REQUEST_ID = "route request identity refused"
REASON_RESULT = "route result refused"
REASON_ROW = "route refusal row refused"
REASON_OUTCOME = "route outcome refused"

# The finite owned refusal vocabulary: the five fixed composition
# reasons plus the exact existing stage reasons, the definite
# original-end crossing keeping the existing definite stage reason.
SERVING_ROUTE_RESPONSE_REASONS = (
    REASON_CEILING,
    REASON_REQUEST_ID,
    REASON_RESULT,
    REASON_ROW,
    REASON_OUTCOME,
) + phr.RESPONSE_STAGING_REASONS

# The safe fixed wire row per distinct non-success retained source
# result: the established wire value of the same architecture
# condition - the one non-disclosing 404 source row, the
# established 504 deadline row and the bounded generic 500 route
# row - so the stage never infers a cause the source owner did not
# release.
_SOURCE_ROW_BY_STATUS = {
    psrs.STATUS_SOURCE_UNAVAILABLE: (
        404, "source-unavailable", "resource unavailable"),
    psrs.STATUS_DEADLINE_EXPIRED: (
        504, "deadline-exceeded", "deadline exceeded"),
    psrs.STATUS_ROUTE_FAILED: (
        500, "route-internal", "internal route failure"),
}


def _refused(reason):
    # The fixed content-free refusal in the exact existing stage
    # refusal shape: no staged head or body bytes and no owner
    # diagnostic, supplied text or lower-level exception.
    return phr.HTTPResponseStagingRefused(phr.KIND_REFUSED, reason)


def _bound_result_fields(outcome):
    # The exact three nominal result fields, one fixed refusal for
    # an incomplete nominal result: a missing nominal slot releases
    # no ordinary exception.
    try:
        return outcome.request_id, outcome.status, outcome.payload
    except AttributeError:
        return None


def _stage_success(payload, end, body_ceiling_bytes):
    # The already authorized owner document through the existing
    # stage: the fixed success status and the JSON kind, the
    # complete body value passed by identity, the exact byte count
    # within the ceiling and the original end, all before any head
    # or body bytes release.  The existing stage result - its
    # nominal output and final cutoff - is returned directly.
    return phr.stage_http_response(
        _STATUS_OK, phr.CONTENT_JSON, payload,
        end=end, body_cap_bytes=body_ceiling_bytes)


def _stage_refusal_row(value, request_id, end, body_ceiling_bytes):
    # One finite refusal row through the reviewed document renderer
    # and the existing stage: the projected status, the exact
    # complete bounded document bytes within the ceiling and the
    # original end, all before any stage bytes release; a mismatched
    # row, field or identity, an over-cap document or a synthetic
    # projection failure releases nothing.
    document = prw.render_refusal_document(
        value, request_id, body_ceiling_bytes)
    if type(document) is not prw.RefusalDocument:
        return _refused(REASON_ROW)
    return phr.stage_http_response(
        document.status, phr.CONTENT_JSON, document.body,
        end=end, body_cap_bytes=body_ceiling_bytes)


def _project_and_stage(outcome, request_id, end, body_ceiling_bytes):
    # The existing typed refusal outcome through the already
    # established shared projection and the reviewed renderer: one
    # finite refusal row per established cause, or the fixed refusal
    # row where the projection releases no finite value.
    projected = prw.project_route_refusal(outcome, request_id)
    if type(projected) is not prw.RouteRefusalWire:
        return _refused(REASON_ROW)
    return _stage_refusal_row(
        projected, request_id, end, body_ceiling_bytes)


def stage_serving_route_response(request_id, outcome, *, end,
                                 body_ceiling_bytes):
    """Compose one existing transport-neutral route result or
    existing typed refusal into the one complete bounded HTTP stage,
    or return the one fixed content-free refusal with no staged
    bytes.

    ``request_id`` is the trusted bounded server request identity,
    ``outcome`` the result owner's already authorized transport-
    neutral route result (the existing search, answer or retained
    source route result) or the existing typed refusal of those
    owners, the serving input and the serving slot admission (the
    existing typed route refusal, the already projected route
    refusal wire, the fixed inability-to-project result, the
    serving input refusal and the serving slot outcome), ``end`` the
    original absolute end and ``body_ceiling_bytes`` the body byte
    ceiling, both received explicitly.  Returns the exact existing
    stage result: the exact ``HTTPResponseStaged`` - the exact head
    bytes and the complete body value, the owner document passed by
    identity without a byte change or the rendered refusal document,
    within the ceiling and before the original end - or the existing
    fixed ``HTTPResponseStagingRefused`` for a foreign ceiling,
    identity, outcome, result or row, all before any response bytes
    are released; the malformed end and the definite original-end
    crossing before stage release keep the existing stage reasons
    with no usable HTTP bytes.
    """
    if type(body_ceiling_bytes) is not int or body_ceiling_bytes < 1:
        return _refused(REASON_CEILING)
    if not prw._admit_request_id(request_id):
        return _refused(REASON_REQUEST_ID)
    if type(outcome) is psr.OnlineSearchRouteResult:
        fields = _bound_result_fields(outcome)
        if fields is None:
            return _refused(REASON_RESULT)
        result_id, status, payload = fields
        if (type(result_id) is not str or result_id != request_id
                or type(status) is not str
                or status != psr.STATUS_SUCCESS
                or type(payload) is not bytes or not payload):
            return _refused(REASON_RESULT)
        return _stage_success(payload, end, body_ceiling_bytes)
    if type(outcome) is par.OnlineAnswerRouteResult:
        fields = _bound_result_fields(outcome)
        if fields is None:
            return _refused(REASON_RESULT)
        result_id, status, payload = fields
        if (type(result_id) is not str or result_id != request_id
                or type(status) is not str
                or status != par.STATUS_SUCCESS
                or type(payload) is not bytes or not payload):
            return _refused(REASON_RESULT)
        return _stage_success(payload, end, body_ceiling_bytes)
    if type(outcome) is psrs.OnlineSourceRouteResult:
        fields = _bound_result_fields(outcome)
        if fields is None:
            return _refused(REASON_RESULT)
        result_id, status, payload = fields
        if (type(result_id) is not str or result_id != request_id
                or type(status) is not str):
            return _refused(REASON_RESULT)
        if status == psrs.STATUS_SUCCESS:
            if type(payload) is not bytes or not payload:
                return _refused(REASON_RESULT)
            return _stage_success(payload, end, body_ceiling_bytes)
        if type(payload) is not bytes or payload:
            return _refused(REASON_RESULT)
        row = _SOURCE_ROW_BY_STATUS.get(status)
        if row is None:
            return _refused(REASON_RESULT)
        return _stage_refusal_row(
            prw.RouteRefusalWire(*row, request_id, None),
            request_id, end, body_ceiling_bytes)
    if type(outcome) is pra.OnlineRouteRefused:
        return _project_and_stage(
            outcome, request_id, end, body_ceiling_bytes)
    if type(outcome) is prw.RouteRefusalWire:
        return _stage_refusal_row(
            outcome, request_id, end, body_ceiling_bytes)
    if type(outcome) is prw.RefusalToProject:
        # The existing fixed inability-to-project result: no finite
        # row was released, so no usable stage bytes.
        return _refused(REASON_ROW)
    if type(outcome) is psin.ServingInputRefused:
        return _project_and_stage(
            outcome, request_id, end, body_ceiling_bytes)
    if type(outcome) is psl.ServingSlotOutcome:
        return _project_and_stage(
            outcome, request_id, end, body_ceiling_bytes)
    return _refused(REASON_OUTCOME)
