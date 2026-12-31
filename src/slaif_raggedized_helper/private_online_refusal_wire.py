"""Private content-free route refusal wire projection (objective 014).

One private bounded projection of the existing owned typed online
route, source span and provider failure outcomes into the wire
refusal value of the fixed external error contract (ARCH 13.3 and
16.1-16.4 boundary, provenance A/I).  The trusted request owner
supplies the exact validated request ID, and the mapper emits one
finite HTTP status, one stable code and one fixed safe message,
optionally carrying the exact typed validation field from the
established field vocabulary.  The established cause observations
map to their fixed wire values: the parser's definite request-body
ceiling to 413 before any model work, the parser's malformed body
causes to 400, the typed validator's caller-field shape causes to
422 with the exact allowlisted field the cause establishes, the
policy owner's concrete operation denial to 403 without disclosing
private resource existence, the policy owner's one fixed private
authentication result (a definite invalid supplied shape or an
unambiguous absence of a verified match under the current
selected-policy equality) to the one fixed content-free 401 without
disclosing supplied_bytes, policy or identity detail, the definite deadline
expiry against the one original end to 504, the exact source span
refusal to the one private-resource unavailable 404, and the
established typed provider failure to 502, only from its existing
bounded outcome.
The reviewed envelope refusal maps its definite
configured body limit to the same 413 before any model work, its body
framing causes and its transport method or target shape causes to the
fixed 400 values, its unknown target to the same non-disclosing 404
value the exact source span refusal carries -- so an unavailable
source target stays indistinguishable from an unauthorized one -- and
its trusted configuration failure to the fixed server-side result.
The reviewed serving slot outcome maps the full pool limit to the one
fixed 429 admission/queue limit, the definite expiry against the one
original end to the same 504 value, and its one generic refused cause
to the bounded generic server-side result.
The reviewed fixed body read refusal maps its declared body
excess over the configured ceiling to the same 413 value before
any read, its definite short read of the admitted declaration
to the distinct finite 400 body-incomplete value, its definite
expiry against the one original end to the same 504 value, its
trusted configured-input failure to the fixed server-side
result, and its stream, envelope and generic refused causes to
the bounded generic server-side result, without disclosing any
declared or configured value, collected byte or stream detail.
The reviewed serving input refusal maps its finite
content-free causes to the established wire values: the shared
envelope and body-read causes reuse the canonical rows,
including the configured body cap to the fixed server-side
result, the declared body excess to the same 413 value, the
definite short read of the admitted declaration to the distinct
finite 400 body-incomplete value, the unmatched route to the one
non-disclosing 404 value and the definite expiry against the
one original end to the same 504 value; the bounded
authentication-field and supplied-byte conversion refusals use
the existing generic 401 row without disclosing supplied byte,
policy or identity detail; the fixed malformed, incomplete or
over-cap request-head observations share one owned 400 row with
the stable request-invalid message; the trusted configuration
faults keep the fixed server-side result and the trusted request
identity fault keeps the existing request-identity row; and the
stream, read and inconsistent phase ownership faults, including
the mismatched trusted body-handoff result, keep the bounded
generic server-side result, without disclosing any collected
head byte, parsed field, supplied byte or stream detail.
The other ordinary route failures emit the bounded generic 500
result: the policy owner's one generic policy refusal stays a
fixed generic server-side response, and the trusted
configured-input failure, which the request cannot correct, is a
fixed server-side response.  Every outcome that is not an
attributable owned failure emits the one fixed content-free
refusal to project: the explicit insufficient-evidence outcome
stays a distinct success for its existing owner and is never
projected as a failure, the route success envelope releases no
wire value, and a foreign, ambiguous or unbounded value releases
nothing.  A nominal owned outcome is re-admitted field for field
before any comparison or lookup, so an incomplete, changed,
inconsistent or malformed typed value releases no private value and
no ordinary exception: the 422 wire carries a field only when the
exact
allowlisted field matches its established reason.  No raw
exception text, no private source identity, no caller field name
and no backend detail enter the wire value, and the request ID is
bounded exactly as the trusted owners bound it.
This slice extends the projection through the reviewed HTTP envelope
refusal, serving slot outcome, fixed body read refusal and serving
input owners, and connects the reviewed finite refusal wire value
to the exact complete JSON document bytes for the normal serving
owner.  The new
bounded document operation consumes the exact projected refusal
value or its existing fixed inability-to-project result, the
matching server request identity and the trusted byte cap, and
produces only the exact complete bounded JSON bytes with the
existing HTTP status, or a fixed content-free refusal.  The complete
ordered document carries code, message and request_id, with the
established field only when the exact finite row defines it; the
HTTP status stays the projected status and has no separate body
field.  The projection's complete finite status, code, message and
field associations are the sole admission source, the nominal
value's observable primitive fields and the matching bounded server
identity are bound before serialization, and the exact encoded byte
count, including multibyte request identifiers, is checked against
the trusted cap before the bytes release.  The normal serving owner
stages those bytes under the existing original cutoff.  The step
reuses the bounded standard JSON serialization, introduces no new
outgoing response schema, no dispatcher consumption, no queue
management, no response bodies for successful routes, no service
startup and no external exposure.  Baseline NOT_RUN.
DHA NONE.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

from . import citation_registry as cr
from . import private_evidence_generation as pegen
from . import private_online_http_body_read as pbod
from . import private_online_http_envelope as phe
from . import private_online_operation_admission as pooa
from . import private_online_request as por
from . import private_online_route_admission as pra
from . import private_online_serving_input as psin
from . import private_online_serving_slots as psl
from . import private_online_source_read as psr

# The finite wire statuses this projection can emit: the fixed rows
# of the external error contract for the attributable causes,
# including the one fixed 429 admission/queue limit of the reviewed
# serving slot outcome and the one owned serving-profile
# unavailable 503.
WIRE_STATUSES = frozenset(
    {400, 401, 403, 404, 413, 422, 429, 500, 502, 503, 504})

# The fixed content-free refusal-to-project kind and reasons: the
# bound request identity failed admission, the outcome is a distinct
# success for its existing owner, or the outcome is not an
# attributable owned failure.
KIND_REFUSED = "REFUSED"
REASON_REQUEST_ID = "request identity refused"
REASON_SUCCESS = "success outcome refused"
REASON_UNKNOWN = "unknown outcome refused"

# The fixed content-free wire per established route cause: one
# finite HTTP status, one stable code and one fixed safe message.
# The parser's definite body ceiling stays distinct from its
# malformed body causes, the typed caller-field shape causes keep
# the exact allowlisted field their cause establishes, the concrete
# operation denial stays without private resource disclosure, and
# the other ordinary route failures share the bounded generic
# server-side result.
_ROUTE_WIRES = {
    "body-too-large": (413, "body-too-large", "request body too large"),
    "raw": (400, "body-raw", "request body invalid"),
    "utf-8": (400, "body-utf8", "request body invalid"),
    "malformed": (400, "body-malformed", "request body invalid"),
    "not-object": (400, "body-not-object", "request body invalid"),
    "duplicate-key": (400, "body-duplicate-key", "request body invalid"),
    "authority-field": (400, "body-authority-field",
                        "request body invalid"),
    "unknown-field": (400, "body-unknown-field",
                      "request body invalid"),
    "body": (422, "request-body", "request field invalid"),
    "question": (422, "request-question", "request field invalid"),
    "corpus_ids": (422, "request-corpus-ids", "request field invalid"),
    "product": (422, "request-product", "request field invalid"),
    "product_version": (422, "request-product-version",
                        "request field invalid"),
    "limit": (422, "request-limit", "request field invalid"),
    "retrieval_mode": (422, "request-retrieval-mode",
                       "request field invalid"),
    "history": (422, "request-history", "request field invalid"),
    "response_language": (422, "request-response-language",
                          "request field invalid"),
    # The one fixed content-free authentication refusal: the private
    # authentication outcome under the current selected-policy
    # equality, without disclosing supplied_bytes, policy or identity
    # detail.
    pooa._UNAUTHENTICATED: (401, "unauthenticated",
                             "request unauthenticated"),
    pooa._OPERATION_DENIED: (403, "operation-denied", "request refused"),
    pooa._DEADLINE_EXPIRED: (504, "deadline-exceeded",
                             "deadline exceeded"),
    "route": (500, "route-internal", "internal route failure"),
    "ceiling": (500, "route-internal", "internal route failure"),
    "request-id": (500, "request-identity", "internal route failure"),
    # The one generic policy refusal: a fixed generic server-side
    # response; 403 stays reserved for the established operation
    # denial.
    "refused": (500, "route-internal", "internal route failure"),
    # The trusted configured-input failure: a fixed server-side
    # response, which the request cannot correct.
    "config": (500, "config-invalid", "internal route failure"),
}

# The exact allowlisted field each typed shape cause establishes:
# the field-bearing caller causes, and the closed body-shape cause
# with no field.  The trusted configured-input cause is a
# server-side failure and no longer a 422 cause.
_SHAPE_FIELDS = {
    "body": None,
    "question": "question",
    "corpus_ids": "corpus_ids",
    "product": "product",
    "product_version": "product_version",
    "limit": "limit",
    "retrieval_mode": "retrieval_mode",
    "history": "history",
    "response_language": "response_language",
}

# The fixed content-free wire per reviewed envelope refusal cause:
# one finite HTTP status, one stable code and one fixed safe
# message, reusing the established route wire value where the cause
# is the same architecture condition.  The definite configured body
# limit keeps the route 413 value, the trusted configuration failure
# keeps the fixed server-side result, the body framing causes keep
# the fixed 400 body values, the transport method and target shape
# causes keep the fixed 400 request values, and the unknown target
# keeps the one non-disclosing 404 value the exact source span
# refusal carries, so an unavailable source target stays
# indistinguishable from an unauthorized one.
_ENVELOPE_WIRES = {
    "body-length-exceeds-cap": _ROUTE_WIRES["body-too-large"],
    "body-ceiling": _ROUTE_WIRES["config"],
    "body-framing-missing": (400, "body-framing-missing",
                             "request body invalid"),
    "body-framing-ambiguous": (400, "body-framing-ambiguous",
                               "request body invalid"),
    "unexpected-body": (400, "body-unexpected", "request body invalid"),
    "unknown-method": (400, "method-unknown", "request invalid"),
    "method-not-allowed": (400, "method-not-allowed", "request invalid"),
    "malformed-target": (400, "target-malformed", "request invalid"),
    "unknown-route": (404, "source-unavailable", "resource unavailable"),
}

# The fixed content-free wire per reviewed serving slot outcome:
# the full pool limit is the one fixed 429 admission/queue limit, the
# definite expiry against the one original end keeps the route 504
# value, and the one generic refused cause keeps the bounded generic
# server-side result.
_SLOT_WIRES = {
    psl._SLOT_LIMIT: (429, "capacity-exhausted", "capacity unavailable"),
    psl._SLOT_DEADLINE_EXPIRED: _ROUTE_WIRES[pooa._DEADLINE_EXPIRED],
    psl._SLOT_REFUSED: _ROUTE_WIRES["route"],
}


# The fixed content-free wire per reviewed fixed body read
# refusal cause: one finite HTTP status, one stable code and one
# fixed safe message, reusing the established wire values where
# the cause is the same architecture condition.  The declared body
# excess over the configured ceiling keeps the route 413 value,
# the definite short read of the admitted declaration keeps the
# distinct finite 400 body-incomplete value with the fixed
# body-invalid message, the definite expiry against the one
# original end keeps the route 504 value, the trusted
# configured-input failure keeps the fixed server-side result, and
# the stream, envelope and generic refused causes keep the bounded
# generic server-side result.
_BODY_READ_WIRES = {
    "body-length-exceeds-cap": _ROUTE_WIRES["body-too-large"],
    # The declared-body short read: the declaration was admitted,
    # so the missing-declaration framing value stays distinct.
    "short-read": (400, "body-incomplete", "request body invalid"),
    "read-refused": _ROUTE_WIRES["route"],
    "envelope": _ROUTE_WIRES["route"],
    "stream": _ROUTE_WIRES["route"],
    "ceiling": _ROUTE_WIRES["config"],
    pooa._DEADLINE_EXPIRED: _ROUTE_WIRES[pooa._DEADLINE_EXPIRED],
    "refused": _ROUTE_WIRES["route"],
}


# The sentinel for an absent nominal owner field: an incomplete
# nominal outcome (the exact type with its nominal field never
# initialized) releases the fixed refusal to project without an
# ordinary exception.
_MISSING_FIELD = object()


# The one fixed 400 request-invalid row shared by the fixed
# malformed, incomplete or over-cap request-head observations
# of the reviewed serving input owner: one finite HTTP status,
# one stable code and one fixed safe message.
_HEAD_INVALID_WIRE = (400, "request-invalid", "request invalid")


# The fixed content-free wire per reviewed serving input
# refusal cause: one finite HTTP status, one stable code and one
# fixed safe message, reusing the established wire values where
# the cause is the same architecture condition.  The canonical
# envelope and body-read rows serve the shared causes (the
# configured body cap, the declared body excess, the definite
# short read, the definite original deadline, the body framing
# and transport method or target shape causes, and the stream,
# read, envelope and generic faults), the bounded
# authentication-field and supplied-byte conversion refusals
# keep the existing generic 401 row, the fixed malformed,
# incomplete or over-cap request-head observations share the
# one owned 400 row, the trusted configuration faults keep the
# fixed server-side result, the trusted request identity fault
# keeps the existing request-identity row, and the inconsistent
# phase ownership faults, including the mismatched trusted
# body-handoff result, keep the bounded generic server-side
# result.
_INPUT_WIRES = {
    # The canonical envelope rows for the shared causes:
    "body-length-exceeds-cap": _ENVELOPE_WIRES["body-length-exceeds-cap"],
    "body-ceiling": _ENVELOPE_WIRES["body-ceiling"],
    "body-framing-missing": _ENVELOPE_WIRES["body-framing-missing"],
    "body-framing-ambiguous": _ENVELOPE_WIRES["body-framing-ambiguous"],
    "unexpected-body": _ENVELOPE_WIRES["unexpected-body"],
    "unknown-method": _ENVELOPE_WIRES["unknown-method"],
    "method-not-allowed": _ENVELOPE_WIRES["method-not-allowed"],
    "malformed-target": _ENVELOPE_WIRES["malformed-target"],
    "unknown-route": _ENVELOPE_WIRES["unknown-route"],
    # The canonical body-read rows for the shared causes:
    "short-read": _BODY_READ_WIRES["short-read"],
    "stream": _BODY_READ_WIRES["stream"],
    "ceiling": _BODY_READ_WIRES["ceiling"],
    "read-refused": _BODY_READ_WIRES["read-refused"],
    "refused": _BODY_READ_WIRES["refused"],
    "envelope": _BODY_READ_WIRES["envelope"],
    # The definite expiry against the one original end:
    pooa._DEADLINE_EXPIRED: _ROUTE_WIRES[pooa._DEADLINE_EXPIRED],
    # The bounded authentication-field and supplied-byte
    # conversion refusals: the existing generic 401 row, without
    # disclosing supplied byte, policy or identity detail.
    "scheme": _ROUTE_WIRES[pooa._UNAUTHENTICATED],
    "supplied-value": _ROUTE_WIRES[pooa._UNAUTHENTICATED],
    # The fixed malformed, incomplete or over-cap
    # request-head observations share the one owned 400 row with
    # the stable request-invalid message:
    "head-incomplete": _HEAD_INVALID_WIRE,
    "head-oversized": _HEAD_INVALID_WIRE,
    "request-line": _HEAD_INVALID_WIRE,
    "field-syntax": _HEAD_INVALID_WIRE,
    "transfer-framing": _HEAD_INVALID_WIRE,
    "continuation": _HEAD_INVALID_WIRE,
    "authorization": _HEAD_INVALID_WIRE,
    # The trusted configured-input failure: a fixed server-side
    # response, which the request cannot correct.
    "bound": _ROUTE_WIRES["config"],
    # The trusted request identity fault: the existing
    # request-identity row.
    "request-id": _ROUTE_WIRES["request-id"],
    # The inconsistent phase ownership faults, including the
    # mismatched trusted body-handoff result: the bounded
    # generic server-side result.
    "result": _ROUTE_WIRES["route"],
    "identity-mismatch": _ROUTE_WIRES["route"],
    "end-mismatch": _ROUTE_WIRES["route"],
    "route-mismatch": _ROUTE_WIRES["route"],
}


@dataclass(frozen=True, slots=True)
class RouteRefusalWire:
    """The finite content-free wire refusal value: one finite HTTP
    status, one stable code and one fixed safe message, the exact
    trusted request ID, and at most one allowlisted validation field
    (the typed shape causes only).  No raw exception text, private
    source identity, caller field name or backend detail enters the
    value."""

    status: int
    code: str
    message: str
    request_id: str
    field: str | None


@dataclass(frozen=True, slots=True)
class RefusalToProject:
    """The one fixed content-free refusal to project: the bound
    request identity failed admission, or the supplied outcome is
    not an attributable owned failure.  No payload crosses the
    projection boundary."""

    kind: str
    reason: str


@dataclass(frozen=True, slots=True)
class RefusalDocument:
    """The exact complete bounded JSON document bytes with the
    existing projected HTTP status.  The complete ordered document
    carries code, message and request_id, with the established field
    only when the exact finite row defines it; the HTTP status stays
    the projected status and has no separate body field.  No raw
    exception text, private source identity, caller field name or
    backend detail enters the bytes."""

    status: int
    body: bytes


# The exact complete document row per finite wire value: the
# (status, code, message) triple to its established field
# association, built once from the current projection tables and the
# special exact rows.  The projection's complete finite status, code,
# message and field associations are the sole admission source for
# the document step: the 422 shape rows keep the exact allowlisted
# field their cause establishes (the closed body-shape row keeps
# none), and every other row carries no field.
_DOCUMENT_ROWS = {}

for _reason, _entry in _ROUTE_WIRES.items():
    _DOCUMENT_ROWS[_entry] = _SHAPE_FIELDS.get(_reason)
for _table in (_ENVELOPE_WIRES, _SLOT_WIRES, _BODY_READ_WIRES,
               _INPUT_WIRES):
    for _entry in _table.values():
        _DOCUMENT_ROWS[_entry] = None
# The special exact rows: the one private-resource unavailable 404
# (the envelope unknown-route value), the established typed
# provider failure 502 and the one owned serving-profile
# unavailable 503, all field-free.
_DOCUMENT_ROWS[(404, "source-unavailable", "resource unavailable")] = (
    None)
_DOCUMENT_ROWS[(502, "provider-failure",
                "downstream service unavailable")] = None
# The one owned serving-profile unavailable row: one finite HTTP
# status, one stable code and one fixed safe message.
_PROFILE_UNAVAILABLE_WIRE = (503, "profile-unavailable",
                             "serving profile unavailable")
_DOCUMENT_ROWS[_PROFILE_UNAVAILABLE_WIRE] = None
# The finite pre-decode byte bound of the owned row: the exact
# serialized row with an empty request identity, plus the
# established request-ID length limit counted at up to six
# serialized bytes per character for JSON escaping.  The verifier
# rejects a longer body before any Unicode decoding or JSON
# parsing, so the longest escaped canonical identity stays
# admissible and an oversized foreign body reaches no decoder.
_PROFILE_UNAVAILABLE_DOCUMENT_MAX_BYTES = (
    len(json.dumps(
        {"code": _PROFILE_UNAVAILABLE_WIRE[1],
         "message": _PROFILE_UNAVAILABLE_WIRE[2], "request_id": ""},
        ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8", errors="strict"))
    + 6 * cr.MAX_REQUEST_ID)


def _admit_request_id(request_id):
    """The bounded UTF-8 trusted request identity."""
    if (type(request_id) is not str
            or not 1 <= len(request_id) <= cr.MAX_REQUEST_ID):
        return False
    try:
        request_id.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        return False
    return True


def _project_route(outcome, request_id):
    """One fixed content-free wire value per established route
    cause.  The nominal outcome's exact bounded primitive fields
    are re-admitted before any comparison or lookup, so a changed,
    inconsistent or malformed typed value releases no private value
    and no ordinary exception; the 422 wire carries the exact
    allowlisted field its established reason admits, and no other
    wire value carries a field."""
    reason = outcome.reason
    if type(reason) is not str:
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    wire = _ROUTE_WIRES.get(reason)
    if wire is None:
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    status, code, message = wire
    field = outcome.field
    if field is not None and not (
            type(field) is str and field in por.FIELD_NAMES):
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    if status == 422:
        if reason not in _SHAPE_FIELDS or field != _SHAPE_FIELDS[reason]:
            return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    elif field is not None:
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    return RouteRefusalWire(status, code, message, request_id, field)


def _project_envelope(outcome, request_id):
    """One fixed content-free wire value per reviewed envelope
    refusal cause.  The nominal outcome's bounded cause is checked
    for presence, then re-admitted by exact type and owner-vocabulary
    membership before any comparison or lookup, so an incomplete,
    changed, inconsistent or malformed typed value releases no
    private value and no ordinary exception; no envelope wire value
    carries a field."""
    reason = getattr(outcome, "reason", _MISSING_FIELD)
    if (reason is _MISSING_FIELD or type(reason) is not str
            or reason not in phe.ENVELOPE_REFUSAL_REASONS):
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    status, code, message = _ENVELOPE_WIRES[reason]
    return RouteRefusalWire(status, code, message, request_id, None)


def _project_slot(outcome, request_id):
    """One fixed content-free wire value per reviewed serving slot
    outcome.  The nominal outcome's bounded kind is checked for
    presence, then re-admitted by exact type and owner-vocabulary
    membership before any comparison or lookup, so an incomplete,
    changed, inconsistent or malformed typed value releases no
    private value and no ordinary exception; no slot wire value
    carries a field."""
    kind = getattr(outcome, "kind", _MISSING_FIELD)
    if (kind is _MISSING_FIELD or type(kind) is not str
            or kind not in psl.SLOT_OUTCOME_REASONS):
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    status, code, message = _SLOT_WIRES[kind]
    return RouteRefusalWire(status, code, message, request_id, None)


def _project_body_read(outcome, request_id):
    """One fixed content-free wire value per reviewed fixed body
    read refusal cause.  The nominal outcome's bounded cause is
    checked for presence, then re-admitted by exact type and
    owner-vocabulary membership before any comparison or lookup, so
    an incomplete, changed, inconsistent or malformed typed value
    releases no private value and no ordinary exception; no body
    read wire value carries a field."""
    reason = getattr(outcome, "reason", _MISSING_FIELD)
    if (reason is _MISSING_FIELD or type(reason) is not str
            or reason not in pbod.FIXED_BODY_READ_REASONS):
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    status, code, message = _BODY_READ_WIRES[reason]
    return RouteRefusalWire(status, code, message, request_id, None)


def _project_serving_input(outcome, request_id):
    """One fixed content-free wire value per reviewed serving
    input refusal cause.  The nominal outcome's bounded cause is
    checked for presence, then re-admitted by exact type and
    owner-vocabulary membership before any comparison or lookup,
    so an incomplete, changed, inconsistent or malformed typed
    value releases no private value and no ordinary exception; no
    serving input wire value carries a field."""
    reason = getattr(outcome, "reason", _MISSING_FIELD)
    if (reason is _MISSING_FIELD or type(reason) is not str
            or reason not in psin.SERVING_INPUT_REASONS):
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    status, code, message = _INPUT_WIRES[reason]
    return RouteRefusalWire(status, code, message, request_id, None)


def project_route_refusal(outcome, request_id):
    """Project one owned typed failure outcome into the private
    content-free route refusal wire value for the exact trusted
    request identity.

    Returns the bounded wire value, or the fixed content-free
    refusal to project: the explicit insufficient-evidence outcome
    stays a distinct success for its existing owner and is never
    projected as a failure, the route success envelope releases no
    wire value, and a foreign, ambiguous or unbounded value
    releases nothing.  The reviewed envelope refusal,
    serving slot outcome, fixed body read refusal and serving
    input owners are re-admitted field for field before any
    comparison or lookup, exactly as the existing route, source
    span and provider outcomes are.
    """
    if not _admit_request_id(request_id):
        return RefusalToProject(KIND_REFUSED, REASON_REQUEST_ID)
    if type(outcome) is pra.OnlineRouteRefused:
        return _project_route(outcome, request_id)
    if type(outcome) is psr.SourceSpanRefused:
        # The exact source span refusal: the one private-resource
        # unavailable 404 outcome, never a source identity; the
        # nominal fields are re-admitted before the comparison.
        if (type(outcome.kind) is str and type(outcome.reason) is str
                and (outcome.kind, outcome.reason) == (
                    psr.KIND_REFUSED, psr.REASON_REFUSED)):
            return RouteRefusalWire(
                404, "source-unavailable", "resource unavailable",
                request_id, None)
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    if type(outcome) is pegen.EvidenceProviderFailure:
        # The established typed provider failure maps only from its
        # existing bounded outcome.
        if (type(outcome.reason) is str
                and outcome.reason in pegen.PROVIDER_REASONS):
            return RouteRefusalWire(
                502, "provider-failure", "downstream service unavailable",
                request_id, None)
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    if type(outcome) is pegen.EvidenceInsufficient:
        # The explicit insufficient-evidence outcome stays a
        # distinct success for its existing owner; a reason outside
        # the owner's fixed default is not its fixed value.
        if (type(outcome.reason) is str
                and outcome.reason == pegen.EvidenceInsufficient().reason):
            return RefusalToProject(KIND_REFUSED, REASON_SUCCESS)
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    if type(outcome) is pra.OnlineRouteAdmission:
        # The route success envelope releases no wire value.
        return RefusalToProject(KIND_REFUSED, REASON_SUCCESS)
    if type(outcome) is phe.HTTPEnvelopeRefused:
        # The reviewed envelope refusal: one fixed content-free wire
        # value per established cause, the nominal cause re-admitted
        # before any comparison or lookup.
        return _project_envelope(outcome, request_id)
    if type(outcome) is psl.ServingSlotOutcome:
        # The reviewed serving slot outcome: the full pool limit,
        # the definite original deadline and the one generic
        # refused cause, the nominal kind re-admitted before any
        # comparison or lookup.
        return _project_slot(outcome, request_id)
    if type(outcome) is pbod.FixedBodyReadRefused:
        # The reviewed fixed body read refusal: one fixed
        # content-free wire value per established cause, the
        # nominal cause re-admitted before any comparison or
        # lookup.
        return _project_body_read(outcome, request_id)
    if type(outcome) is psin.ServingInputRefused:
        # The reviewed serving input refusal: one fixed
        # content-free wire value per established cause, the
        # nominal cause re-admitted before any comparison or
        # lookup.
        return _project_serving_input(outcome, request_id)
    return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)


def render_refusal_document(value, request_id, body_cap_bytes):
    """Render one projected refusal wire value into the exact
    complete bounded JSON document bytes with the existing HTTP
    status for the normal serving owner.

    ``value`` is the exact projected refusal value or the existing
    fixed inability-to-project result, ``request_id`` the matching
    server request identity and ``body_cap_bytes`` the trusted byte
    cap, all received explicitly.  Returns the bounded
    :class:`RefusalDocument` - the exact complete UTF-8 JSON bytes
    of the complete ordered document (code, message and
    request_id, with the established field only when the exact
    finite row defines it) and the projected HTTP status with no
    separate body field - or the fixed content-free refusal.  The
    projection's complete finite status, code, message and field
    associations are the sole admission source; the nominal value's
    observable primitive fields and the matching bounded server
    identity are bound before serialization; and the exact encoded
    byte count, including multibyte request identifiers, is checked
    against the trusted cap before the bytes release.  A foreign,
    incomplete, changed or inconsistent value, a mismatched row or
    field association, a mismatched or unbounded request identity,
    an unbounded cap or an over-cap document releases no bytes and
    no ordinary exception; the normal serving owner stages the
    released bytes under the existing original cutoff.
    """
    if type(body_cap_bytes) is not int or body_cap_bytes < 1:
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    if not _admit_request_id(request_id):
        return RefusalToProject(KIND_REFUSED, REASON_REQUEST_ID)
    if type(value) is RefusalToProject:
        # The existing fixed inability-to-project result: a
        # synthetic projection failure carries no usable bytes.
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    if type(value) is not RouteRefusalWire:
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    status = getattr(value, "status", _MISSING_FIELD)
    code = getattr(value, "code", _MISSING_FIELD)
    message = getattr(value, "message", _MISSING_FIELD)
    bound_id = getattr(value, "request_id", _MISSING_FIELD)
    field = getattr(value, "field", _MISSING_FIELD)
    if (status is _MISSING_FIELD or code is _MISSING_FIELD
            or message is _MISSING_FIELD or bound_id is _MISSING_FIELD
            or field is _MISSING_FIELD):
        # An incomplete nominal value: no slot is missing on the
        # exact type, so any absence releases nothing.
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    if (type(status) is not int or type(code) is not str
            or type(message) is not str or type(bound_id) is not str
            or (field is not None and type(field) is not str)):
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    if (status, code, message) not in _DOCUMENT_ROWS:
        # A mismatched row: no established finite wire value
        # releases document bytes.
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    if field != _DOCUMENT_ROWS[(status, code, message)]:
        # An inconsistent optional field: the row's established
        # field association is the sole field source.
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    if not _admit_request_id(bound_id):
        return RefusalToProject(KIND_REFUSED, REASON_REQUEST_ID)
    if bound_id != request_id:
        # A mismatched server request identity: the bound identity
        # must match the wire value's exactly.
        return RefusalToProject(KIND_REFUSED, REASON_REQUEST_ID)
    document = {"code": code, "message": message, "request_id": bound_id}
    if field is not None:
        document["field"] = field
    body = json.dumps(
        document, ensure_ascii=False, separators=(",", ":")).encode(
            "utf-8", errors="strict")
    if len(body) > body_cap_bytes:
        # The over-cap document: the exact encoded byte count,
        # including multibyte request identifiers, stays with the
        # trusted cap.
        return RefusalToProject(KIND_REFUSED, REASON_UNKNOWN)
    return RefusalDocument(status, body)


def make_profile_unavailable_refusal(request_id):
    """The one private owned serving-profile unavailable refusal
    wire value for the exact trusted request identity.

    ``request_id`` is the bounded UTF-8 trusted request identity,
    received explicitly.  Returns the finite
    :class:`RouteRefusalWire` with the fixed 503 status, the
    stable profile-unavailable code and the fixed safe message,
    carrying no field, or the fixed content-free refusal to
    project for a mismatched or unbounded identity.  The normal
    serving owner renders the released value through the existing
    bounded document operation and stages it under the existing
    original cutoff; the configured answer gate consumes this
    refusal in its own later scope.
    """
    if not _admit_request_id(request_id):
        return RefusalToProject(KIND_REFUSED, REASON_REQUEST_ID)
    status, code, message = _PROFILE_UNAVAILABLE_WIRE
    return RouteRefusalWire(status, code, message, request_id, None)


def verify_profile_unavailable_document(body):
    """The exact owned serving-profile unavailable document check.

    ``body`` is the candidate complete byte value, received
    explicitly.  Returns true only when the value is the exact
    complete bounded UTF-8 JSON document of the owned row: the
    complete ordered document carries code, message and
    request_id with no field, the code and message are the fixed
    safe row values, the request identity is bounded exactly as
    the trusted owners bound it, and the bytes are the exact
    canonical serialization.  A body longer than the finite
    pre-decode byte bound of the owned row is withheld before
    any Unicode decoding or JSON parsing.  A malformed document,
    a foreign code, message or identity, an established field on
    the row, or any non-canonical byte difference releases
    nothing and no ordinary exception.
    """
    if type(body) is not bytes or not body:
        return False
    if len(body) > _PROFILE_UNAVAILABLE_DOCUMENT_MAX_BYTES:
        # The finite pre-decode byte bound: an oversized foreign
        # body is withheld before any Unicode decoding or JSON
        # parsing.
        return False
    try:
        document = json.loads(body.decode("utf-8", errors="strict"))
    except (UnicodeDecodeError, ValueError):
        return False
    if (type(document) is not dict
            or list(document) != ["code", "message", "request_id"]):
        return False
    if (document["code"], document["message"]) != (
            _PROFILE_UNAVAILABLE_WIRE[1], _PROFILE_UNAVAILABLE_WIRE[2]):
        return False
    if not _admit_request_id(document["request_id"]):
        return False
    return json.dumps(
        document, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8", errors="strict") == body
