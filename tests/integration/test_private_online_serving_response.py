"""Private bounded serving route response composition evidence
(objective 014, PAR-014-SERVING-ROUTE-RESPONSE-A).

Offline and fully synthetic: every owner result, typed refusal,
request identity, end and ceiling is generated here in memory; no
input read, route execution, socket, model, source, policy,
supplied byte, listener or network operation is touched.  The
composition is exercised directly over the existing transport-
neutral results of the search, answer and retained source owners
(their already produced complete documents staged without a byte
change) and the existing typed refusals of those owners, the
serving input and the serving slot admission (through the
established projection and the reviewed document renderer), with
the exact head bytes, status, content type, byte length and
original end witnessed, and with every foreign, incomplete,
changed, inconsistent or over-cap value asserted to release no
usable stage.  The read-only liveness and readiness staging stays
in its existing owner and is not exercised here.
Baseline NOT_RUN. DHA NONE.
"""

import inspect
import json
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import citation_registry as cr
from slaif_raggedized_helper import private_citation_source as pcs
from slaif_raggedized_helper import private_online_answer_result as ar
from slaif_raggedized_helper import private_online_answer_route as par
from slaif_raggedized_helper import private_online_answer_wire as paw
from slaif_raggedized_helper import private_online_http_response as phr
from slaif_raggedized_helper import private_online_operation_admission as pooa
from slaif_raggedized_helper import private_online_refusal_wire as prw
from slaif_raggedized_helper import private_online_route_admission as pra
from slaif_raggedized_helper import private_online_search_result as sor
from slaif_raggedized_helper import private_online_search_route as psr
from slaif_raggedized_helper import private_online_search_wire as psw
from slaif_raggedized_helper import private_online_serving_input as psin
from slaif_raggedized_helper import private_online_serving_response as srr
from slaif_raggedized_helper import private_online_serving_slots as psl
from slaif_raggedized_helper import private_online_source_read as psrc
from slaif_raggedized_helper import private_online_source_route as psrs
from slaif_raggedized_helper import private_online_source_wire as ssw
from slaif_raggedized_helper import rerank_result_ordering as ordering

# The standard HTTP/1.1 reason phrases the exact head bytes must
# carry, witnessed independently of the module's own table.
_PHRASES = {
    200: "OK",
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    413: "Request Entity Too Large",
    422: "Unprocessable Entity",
    429: "Too Many Requests",
    500: "Internal Server Error",
    502: "Bad Gateway",
    503: "Service Unavailable",
    504: "Gateway Timeout",
}

REQUEST_ID = "srr-synthetic-request-0001"
SNAPSHOT_ID = "sha256:" + "0123456789abcdef" * 4
REVISION_ID = "sha256:" + "fedcba9876543210" * 4
SPAN_ID = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
DOCUMENT_ID = "manual-reservations"
BLOCK_ID = "block-0042"
TITLE = "Reservation manual"
EXCERPT_TEXT = "pódoljšam rezervacijo"
EXCERPT = EXCERPT_TEXT.encode("utf-8")
ANSWER_TEXT = "Rezervacijo pódoljšam [E1]."
CAP = 65536

_MISSING_END = object()


def _end(offset=5.0):
    return time.monotonic() + offset


def _crossed_end():
    return time.monotonic() - 0.001


def _exact_head(status, kind, length):
    return (f"HTTP/1.1 {status} {_PHRASES[status]}\r\n"
            f"Content-Type: {kind}\r\n"
            f"Content-Length: {length}\r\n"
            f"Connection: close\r\n"
            f"\r\n").encode("utf-8")


def _document_bytes(code, message, request_id, field=None):
    # The exact complete ordered document, witnessed independently
    # of the reviewed renderer.
    document = {"code": code, "message": message,
                "request_id": request_id}
    if field is not None:
        document["field"] = field
    return json.dumps(document, ensure_ascii=False,
                      separators=(",", ":")).encode("utf-8")


def _stage(request_id, outcome, *, end=_MISSING_END, cap=CAP):
    return srr.stage_serving_route_response(
        request_id, outcome,
        end=_end() if end is _MISSING_END else end,
        body_ceiling_bytes=cap)


def _staged(request_id, outcome, *, end=_MISSING_END, cap=CAP):
    value = _stage(request_id, outcome, end=end, cap=cap)
    # The exact existing stage result: the stage owner's actual
    # nominal output, not a copied stage shape.
    assert type(value) is phr.HTTPResponseStaged
    assert value.kind == phr.KIND_STAGED
    return value


def _refused_value(request_id, outcome, reason, *,
                   end=_MISSING_END, cap=CAP):
    value = _stage(request_id, outcome, end=end, cap=cap)
    assert type(value) is phr.HTTPResponseStagingRefused
    assert value.kind == phr.KIND_REFUSED
    assert value.reason == reason
    assert not hasattr(value, "head")
    assert not hasattr(value, "body")
    assert not hasattr(value, "status")
    return value


def _search_result(request_id=REQUEST_ID):
    # The actual successful search owner output: the complete
    # outward document staged by the reviewed search wire.
    span = sor.SearchSourceSpan(BLOCK_ID, 0, len(EXCERPT_TEXT),
                                "anchor-srr")
    hit = sor.SearchHit(
        "chunk-srr-0001", DOCUMENT_ID, REVISION_ID, TITLE,
        EXCERPT, (span,), 0.9, 0.7, 1.0, 0.8)
    response = sor.SearchResponse(
        sor.KIND_RESPONSE, request_id, SNAPSHOT_ID,
        sor.STATUS_SUCCESS, sor.MODE_RERANKED, False, None,
        0.0, 0.0, (hit,))
    staged = psw.stage_search_response_wire(response, CAP)
    assert type(staged) is psw.SearchWireStaged
    return psr.OnlineSearchRouteResult(
        request_id=request_id, status=psr.STATUS_SUCCESS,
        payload=staged.payload)


def _citation():
    return ar.AnswerCitationCandidate(
        "E1", DOCUMENT_ID, REVISION_ID, TITLE, None, BLOCK_ID,
        0, len(EXCERPT_TEXT),
        f"/v1/sources/{REVISION_ID}/spans/{SPAN_ID}")


def _answered_result(request_id=REQUEST_ID):
    # The actual answered answer owner output: the complete
    # outward document staged by the reviewed answer wire.
    candidate = ar.AnswerResultCandidate(
        ar.KIND_ANSWERED, request_id, SNAPSHOT_ID, ANSWER_TEXT,
        (_citation(),), ordering.KIND_RERANKED, None)
    staged = paw.stage_answer_response_wire(candidate, CAP)
    assert type(staged) is paw.AnswerWireStaged
    return par.OnlineAnswerRouteResult(
        request_id=request_id, status=par.STATUS_SUCCESS,
        payload=staged.payload)


def _insufficient_result(request_id=REQUEST_ID):
    # The actual insufficient answer owner output: the complete
    # distinct no-answer document staged by the reviewed answer
    # wire.
    candidate = ar.InsufficientResultCandidate(
        ar.KIND_INSUFFICIENT, request_id, SNAPSHOT_ID, None)
    staged = paw.stage_answer_response_wire(candidate, CAP)
    assert type(staged) is paw.AnswerWireStaged
    return par.OnlineAnswerRouteResult(
        request_id=request_id, status=par.STATUS_SUCCESS,
        payload=staged.payload)


def _span_payload(request_id=REQUEST_ID):
    # The actual retained span owner output: the complete outward
    # document staged by the reviewed source span wire.
    span = pcs.CitedOriginalSpan(
        span_bytes=EXCERPT, character_count=len(EXCERPT_TEXT),
        document_id=DOCUMENT_ID, snapshot_id=SNAPSHOT_ID,
        revision_id=REVISION_ID, block_id=BLOCK_ID,
        start=0, end=len(EXCERPT_TEXT), block_chars=40,
        anchor="anchor-srr",
        extraction_id="sha256:" + "a" * 64,
        text_sha256="sha256:" + "b" * 64,
        scope_sha256="sha256:" + "c" * 64,
        scope_digest="sha256:" + "d" * 64,
        source_sha256="sha256:" + "e" * 64,
        authorization_status="authorized")
    staged = ssw.stage_source_span_wire(span, request_id, CAP)
    assert type(staged) is ssw.SourceSpanWireStaged
    return staged.payload


def _source_result(status, request_id=REQUEST_ID, payload=b""):
    return psrs.OnlineSourceRouteResult(
        request_id=request_id, status=status, payload=payload)


def _route_wire(cause, field=None):
    # The established route row through the already established
    # shared projection, witnessed independently of the module.
    value = prw.project_route_refusal(
        pra.OnlineRouteRefused(cause, field), REQUEST_ID)
    assert type(value) is prw.RouteRefusalWire
    return value


def test_module_origin_is_assigned_worktree():
    # Derived from this test file's resolved physical location
    # (tests/integration/... -> worktree root / src), so a canonical
    # transfer or CI keeps the same fail-closed origin check.
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (srr, phr, prw, psr, par, psrs, psin, psl):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), (
            "module origin outside assigned worktree")


def test_public_api_surface():
    assert srr.__all__ == ("SERVING_ROUTE_RESPONSE_REASONS",
                           "stage_serving_route_response")
    assert srr.SERVING_ROUTE_RESPONSE_REASONS == (
        "route ceiling refused",
        "route request identity refused",
        "route result refused",
        "route refusal row refused",
        "route outcome refused",
    ) + phr.RESPONSE_STAGING_REASONS
    reasons = srr.SERVING_ROUTE_RESPONSE_REASONS
    assert len(set(reasons)) == len(reasons)
    parameters = list(
        inspect.signature(srr.stage_serving_route_response)
        .parameters)
    assert parameters == ["request_id", "outcome", "end",
                          "body_ceiling_bytes"]
    # The safe fixed source rows are the established wire rows,
    # witnessed through the existing projection.
    row_404 = prw.project_route_refusal(
        psrc.SourceSpanRefused(
            psrc.KIND_REFUSED, psrc.REASON_REFUSED), REQUEST_ID)
    assert (row_404.status, row_404.code, row_404.message) == (
        srr._SOURCE_ROW_BY_STATUS[psrs.STATUS_SOURCE_UNAVAILABLE])
    row_504 = _route_wire(pooa._DEADLINE_EXPIRED)
    assert (row_504.status, row_504.code, row_504.message) == (
        srr._SOURCE_ROW_BY_STATUS[psrs.STATUS_DEADLINE_EXPIRED])
    row_500 = _route_wire("route")
    assert (row_500.status, row_500.code, row_500.message) == (
        srr._SOURCE_ROW_BY_STATUS[psrs.STATUS_ROUTE_FAILED])


def test_search_success_stages_exact_document():
    result = _search_result()
    value = _staged(REQUEST_ID, result)
    document = json.loads(result.payload)
    assert document["request_id"] == REQUEST_ID
    assert value.status == 200
    assert value.head == _exact_head(
        200, "application/json", len(result.payload))
    assert value.body is result.payload
    assert value.body == result.payload
    assert json.loads(value.body)["request_id"] == REQUEST_ID


def test_answered_success_stages_exact_document():
    result = _answered_result()
    value = _staged(REQUEST_ID, result)
    assert value.status == 200
    assert value.head == _exact_head(
        200, "application/json", len(result.payload))
    assert value.body is result.payload
    document = json.loads(value.body)
    assert document["request_id"] == REQUEST_ID
    assert document["status"] == paw.STATUS_ANSWERED


def test_insufficient_success_stages_exact_document():
    result = _insufficient_result()
    value = _staged(REQUEST_ID, result)
    assert value.status == 200
    assert value.head == _exact_head(
        200, "application/json", len(result.payload))
    assert value.body is result.payload
    document = json.loads(value.body)
    assert document["request_id"] == REQUEST_ID
    assert document["status"] == paw.STATUS_INSUFFICIENT
    assert document["answer"] is None
    assert document["citations"] == []


def test_retained_span_success_stages_exact_document():
    payload = _span_payload()
    result = _source_result(psrs.STATUS_SUCCESS, payload=payload)
    value = _staged(REQUEST_ID, result)
    assert value.status == 200
    assert value.head == _exact_head(
        200, "application/json", len(payload))
    assert value.body is payload
    assert json.loads(value.body)["request_id"] == REQUEST_ID


def test_success_documents_are_distinct_and_single_encoded():
    # The successful answered and insufficient outcomes stay
    # distinct body documents, and no successful document receives
    # a second encoding through the stage.
    search = _search_result()
    answered = _answered_result()
    insufficient = _insufficient_result()
    span = _source_result(psrs.STATUS_SUCCESS,
                          payload=_span_payload())
    payloads = (search.payload, answered.payload,
                insufficient.payload, span.payload)
    assert len(set(payloads)) == 4
    assert answered.payload != insufficient.payload
    for result in (search, answered, insufficient, span):
        value = _staged(REQUEST_ID, result)
        assert value.body is result.payload
        assert value.body == result.payload
        length = int(value.head.split(b"Content-Length: ")[1]
                     .split(b"\r\n")[0])
        assert length == len(result.payload)


def test_source_unavailable_keeps_established_row():
    value = _staged(REQUEST_ID,
                    _source_result(psrs.STATUS_SOURCE_UNAVAILABLE))
    body = _document_bytes("source-unavailable", "resource unavailable",
                           REQUEST_ID)
    assert value.status == 404
    assert value.head == _exact_head(
        404, "application/json", len(body))
    assert value.body == body


def test_source_deadline_keeps_established_row():
    value = _staged(REQUEST_ID,
                    _source_result(psrs.STATUS_DEADLINE_EXPIRED))
    body = _document_bytes("deadline-exceeded", "deadline exceeded",
                           REQUEST_ID)
    assert value.status == 504
    assert value.head == _exact_head(
        504, "application/json", len(body))
    assert value.body == body


def test_source_route_failed_keeps_established_row():
    value = _staged(REQUEST_ID, _source_result(psrs.STATUS_ROUTE_FAILED))
    body = _document_bytes(
        "route-internal", "internal route failure", REQUEST_ID)
    assert value.status == 500
    assert value.head == _exact_head(
        500, "application/json", len(body))
    assert value.body == body


@pytest.mark.parametrize(
    ("cause", "field", "status", "code", "message"),
    [
        ("body-too-large", None, 413, "body-too-large",
         "request body too large"),
        ("body", None, 422, "request-body", "request field invalid"),
        ("question", "question", 422, "request-question",
         "request field invalid"),
        (pooa._UNAUTHENTICATED, None, 401, "unauthenticated",
         "request unauthenticated"),
        (pooa._OPERATION_DENIED, None, 403, "operation-denied",
         "request refused"),
        (pooa._DEADLINE_EXPIRED, None, 504, "deadline-exceeded",
         "deadline exceeded"),
        ("refused", None, 500, "route-internal",
         "internal route failure"),
        ("request-id", None, 500, "request-identity",
         "internal route failure"),
    ],
    ids=lambda value: repr(value),
)
def test_route_refusal_rows_staged_through_renderer(
        cause, field, status, code, message):
    value = _staged(REQUEST_ID, _route_wire(cause, field))
    body = _document_bytes(code, message, REQUEST_ID, field)
    assert value.status == status
    assert value.head == _exact_head(
        status, "application/json", len(body))
    assert value.body == body


@pytest.mark.parametrize(
    ("cause", "field", "status", "code", "message"),
    [
        (pooa._OPERATION_DENIED, None, 403, "operation-denied",
         "request refused"),
        (pooa._UNAUTHENTICATED, None, 401, "unauthenticated",
         "request unauthenticated"),
        (pooa._DEADLINE_EXPIRED, None, 504, "deadline-exceeded",
         "deadline exceeded"),
        ("body-too-large", None, 413, "body-too-large",
         "request body too large"),
        ("question", "question", 422, "request-question",
         "request field invalid"),
        ("route", None, 500, "route-internal",
         "internal route failure"),
    ],
    ids=lambda value: repr(value),
)
def test_typed_route_refusal_reaches_fixed_wire(
        cause, field, status, code, message):
    # The existing typed route refusal through the current mapper:
    # its fixed content-free wire document, staged exactly.
    value = _staged(REQUEST_ID,
                    pra.OnlineRouteRefused(cause, field))
    body = _document_bytes(code, message, REQUEST_ID, field)
    assert value.status == status
    assert value.head == _exact_head(
        status, "application/json", len(body))
    assert value.body == body


@pytest.mark.parametrize(
    ("kind", "slot"),
    [("search", "request_id"), ("search", "status"),
     ("search", "payload"), ("source", "request_id"),
     ("source", "status"), ("source", "payload")],
    ids=lambda value: repr(value),
)
def test_incomplete_nominal_result_releases_no_stage(kind, slot):
    # A missing nominal slot of the exact owner result stays inside
    # the fixed outward refusal with no ordinary exception.
    if kind == "search":
        outcome = psr.OnlineSearchRouteResult(
            REQUEST_ID, psr.STATUS_SUCCESS, EXCERPT)
    else:
        outcome = _source_result(psrs.STATUS_SUCCESS,
                                 payload=EXCERPT)
    object.__delattr__(outcome, slot)
    _refused_value(REQUEST_ID, outcome, srr.REASON_RESULT)


@pytest.mark.parametrize(
    ("cause", "status", "code", "message"),
    [
        ("authorization", 400, "request-invalid", "request invalid"),
        ("body-length-exceeds-cap", 413, "body-too-large",
         "request body too large"),
        ("short-read", 400, "body-incomplete", "request body invalid"),
        ("body-framing-missing", 400, "body-framing-missing",
         "request body invalid"),
        ("unknown-method", 400, "method-unknown", "request invalid"),
        ("scheme", 401, "unauthenticated", "request unauthenticated"),
        ("unknown-route", 404, "source-unavailable",
         "resource unavailable"),
        (pooa._DEADLINE_EXPIRED, 504, "deadline-exceeded",
         "deadline exceeded"),
        ("bound", 500, "config-invalid", "internal route failure"),
        ("result", 500, "route-internal", "internal route failure"),
    ],
    ids=lambda value: repr(value),
)
def test_serving_input_projections_staged(
        cause, status, code, message):
    value = _staged(REQUEST_ID, psin.ServingInputRefused(cause))
    body = _document_bytes(code, message, REQUEST_ID)
    assert value.status == status
    assert value.head == _exact_head(
        status, "application/json", len(body))
    assert value.body == body


@pytest.mark.parametrize(
    ("kind", "status", "code", "message"),
    [
        (psl._SLOT_LIMIT, 429, "capacity-exhausted",
         "capacity unavailable"),
        (psl._SLOT_DEADLINE_EXPIRED, 504, "deadline-exceeded",
         "deadline exceeded"),
        (psl._SLOT_REFUSED, 500, "route-internal",
         "internal route failure"),
    ],
    ids=lambda value: repr(value),
)
def test_serving_slot_outcomes_staged(kind, status, code, message):
    value = _staged(REQUEST_ID, psl.ServingSlotOutcome(kind))
    body = _document_bytes(code, message, REQUEST_ID)
    assert value.status == status
    assert value.head == _exact_head(
        status, "application/json", len(body))
    assert value.body == body


@pytest.mark.parametrize(
    "outcome",
    [_search_result, _answered_result,
     _insufficient_result,
     lambda: _source_result(psrs.STATUS_SUCCESS,
                            payload=_span_payload()),
     lambda: _route_wire(pooa._DEADLINE_EXPIRED),
     lambda: psl.ServingSlotOutcome(psl._SLOT_LIMIT)],
    ids=["search", "answered", "insufficient", "span", "wire",
         "slot"],
)
def test_crossed_end_keeps_definite_stage_refusal(outcome):
    # The original end crossed before stage release: the existing
    # definite stage refusal with no usable HTTP bytes.
    _refused_value(REQUEST_ID, outcome(), pooa._DEADLINE_EXPIRED,
                   end=_crossed_end())


@pytest.mark.parametrize(
    "malformed",
    [5, float("inf"), float("nan"), None,
     time.monotonic() + 10_000.0],
    ids=["int", "inf", "nan", "none", "over-ceiling"],
)
def test_malformed_end_keeps_existing_stage_reason(malformed):
    _refused_value(REQUEST_ID, _search_result(), phr.REASON_END,
                   end=malformed)


@pytest.mark.parametrize(
    "ceiling",
    [0, -1, True, "65536", 65536.0, None],
    ids=["zero", "negative", "bool", "str", "float", "none"],
)
def test_ceiling_admission(ceiling):
    _refused_value(REQUEST_ID, _search_result(), srr.REASON_CEILING,
                   cap=ceiling)


@pytest.mark.parametrize(
    "identity",
    ["", "x" * (cr.MAX_REQUEST_ID + 1), 7, None],
    ids=["empty", "over-long", "int", "none"],
)
def test_request_identity_admission(identity):
    _refused_value(identity, _search_result(), srr.REASON_REQUEST_ID)


@pytest.mark.parametrize(
    "result",
    [
        lambda: psr.OnlineSearchRouteResult(
            REQUEST_ID, psr.STATUS_SUCCESS, b""),
        lambda: psr.OnlineSearchRouteResult(
            REQUEST_ID, psr.STATUS_SUCCESS,
            bytearray(EXCERPT)),
        lambda: psr.OnlineSearchRouteResult(
            42, psr.STATUS_SUCCESS, EXCERPT),
        lambda: psr.OnlineSearchRouteResult(
            REQUEST_ID, 1, EXCERPT),
        lambda: psr.OnlineSearchRouteResult(
            REQUEST_ID, "answered", EXCERPT),
        lambda: psr.OnlineSearchRouteResult(
            "another-request", psr.STATUS_SUCCESS, EXCERPT),
        lambda: par.OnlineAnswerRouteResult(
            REQUEST_ID, par.STATUS_SUCCESS, None),
        lambda: par.OnlineAnswerRouteResult(
            REQUEST_ID, "insufficient", EXCERPT),
        lambda: _source_result(psrs.STATUS_SUCCESS, payload=b""),
        lambda: _source_result(psrs.STATUS_SOURCE_UNAVAILABLE,
                                payload=b"x"),
        lambda: _source_result("other-status"),
        lambda: _source_result(psrs.STATUS_ROUTE_FAILED,
                                request_id="another-request"),
    ],
    ids=["empty-payload", "bytearray-payload", "non-str-identity",
         "non-str-status", "changed-status", "changed-identity",
         "none-payload", "foreign-answer-status",
         "source-success-empty-payload", "source-non-success-payload",
         "source-unknown-status", "source-changed-identity"],
)
def test_incomplete_or_foreign_result_refused(result):
    _refused_value(REQUEST_ID, result(), srr.REASON_RESULT)


@pytest.mark.parametrize(
    ("wire", "note"),
    [
        (lambda: prw.RouteRefusalWire(
            400, "body-raw", "request body invalid", REQUEST_ID,
            "question"),
         "field-on-field-free-row"),
        (lambda: prw.RouteRefusalWire(
            200, "ok", "OK", REQUEST_ID, None),
         "foreign-row"),
        (lambda: prw.RouteRefusalWire(
            422, "request-question", "request field invalid",
            REQUEST_ID, "limit"),
         "mismatched-field"),
        (lambda: prw.RouteRefusalWire(
            401, "unauthenticated", "request unauthenticated",
            "another-request", None),
         "mismatched-identity"),
        (lambda: _route_wire("body-too-large"),
         "over-cap-document"),
    ],
    ids=["field-on-field-free-row", "foreign-row", "mismatched-field",
         "mismatched-identity", "over-cap-document"],
)
def test_inconsistent_refusal_row_refused(wire, note):
    cap = 1 if note == "over-cap-document" else CAP
    _refused_value(REQUEST_ID, wire(), srr.REASON_ROW, cap=cap)


@pytest.mark.parametrize(
    ("value", "note"),
    [
        (lambda: prw.RefusalToProject(
            prw.KIND_REFUSED, prw.REASON_REQUEST_ID),
         "fixed-refusal-to-project"),
        (lambda: prw.RefusalToProject(42, 99),
         "malformed-refusal-to-project"),
    ],
    ids=["fixed-refusal-to-project", "malformed-refusal-to-project"],
)
def test_inability_to_project_refused(value, note):
    _refused_value(REQUEST_ID, value(), srr.REASON_ROW)


@pytest.mark.parametrize(
    "outcome",
    [None, 42, "outcome", b"x", object(),
     SimpleNamespace(request_id=REQUEST_ID, status="success",
                     payload=b"x")],
    ids=["none", "int", "str", "bytes", "object", "namespace"],
)
def test_unrecognized_outcome_refused(outcome):
    _refused_value(REQUEST_ID, outcome, srr.REASON_OUTCOME)


def test_cap_mismatch_keeps_existing_stage_reason():
    # The byte ceiling applies to the successful complete result:
    # the existing stage cap refusal, no usable bytes.
    result = _search_result()
    _refused_value(REQUEST_ID, result, phr.REASON_CAP,
                   cap=len(result.payload) - 1)
