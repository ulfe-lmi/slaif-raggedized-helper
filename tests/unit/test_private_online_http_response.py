"""Private bounded HTTP response staging evidence (objective 014,
PAR-014-SERVING-HTTP-RESPONSE-STAGE-A).

Offline and fully synthetic: every status, content kind, body, end
and cap is generated here in memory; no socket, model, source,
policy, supplied_bytes, network route or listener is touched, and the
module under test performs no socket write, model work, header
parsing, source read, policy read or listener operation.  The owned
finite response stages are exercised directly: the exact head bytes
of every owned status, the minimal status bodies through the
genuine serving status owner, the explicit 503 with its stable
unavailable token and the one owned profile-unavailable JSON
document under the same explicit 503, the multibyte body length as
the exact byte count without any character-count assumption, the
complete body
identity, the foreign status and content kinds, the configured body
cap, the finite owned refusal vocabulary and a final clock
observation crossing the same original end during staging, with
every refusal asserted to release no usable partial object.
Baseline NOT_RUN. DHA NONE.
"""

import dataclasses
import inspect
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_online_http_response as hpr
from slaif_raggedized_helper import private_online_operation_admission as pooa
from slaif_raggedized_helper import private_online_refusal_wire as wire
from slaif_raggedized_helper import private_online_serving_status as ss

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

CANARY = b"canary-response-stage-" + b"m" * 16


def _end(offset=5.0):
    return time.monotonic() + offset


_MISSING_END = object()


def _staged(status, kind, body, *, end=_MISSING_END, cap=65536):
    value = hpr.stage_http_response(
        status, kind, body,
        end=_end() if end is _MISSING_END else end, body_cap_bytes=cap)
    assert type(value) is hpr.HTTPResponseStaged
    assert value.kind == hpr.KIND_STAGED
    return value


def _refused(status, kind, body, reason, *, end=_MISSING_END, cap=65536):
    value = hpr.stage_http_response(
        status, kind, body,
        end=_end() if end is _MISSING_END else end, body_cap_bytes=cap)
    assert type(value) is hpr.HTTPResponseStagingRefused
    assert value.kind == hpr.KIND_REFUSED
    assert value.reason == reason
    assert not hasattr(value, "head")
    assert not hasattr(value, "body")
    return value


def _exact_head(status, kind, length):
    return (f"HTTP/1.1 {status} {_PHRASES[status]}\r\n"
            f"Content-Type: {kind}\r\n"
            f"Content-Length: {length}\r\n"
            f"Connection: close\r\n"
            f"\r\n").encode("utf-8")


def test_module_origin_is_assigned_worktree():
    # Derived from this test file's resolved physical location
    # (tests/unit/... -> worktree root / src), so a canonical transfer
    # or CI keeps the same fail-closed origin check.
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (hpr, ss, wire, pooa):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), "module origin outside assigned worktree"


def test_public_api_surface():
    assert [field.name for field in dataclasses.fields(hpr.HTTPResponseStaged)
            ] == ["kind", "status", "head", "body"]
    assert [field.name
            for field in dataclasses.fields(hpr.HTTPResponseStagingRefused)
            ] == ["kind", "reason"]
    assert hpr.CONTENT_JSON == "application/json"
    assert hpr.CONTENT_STATUS == "text/plain"
    assert hpr.OWNED_CONTENT_KINDS == frozenset(
        {hpr.CONTENT_JSON, hpr.CONTENT_STATUS})
    assert hpr.OWNED_RESPONSE_STATUSES == (
        wire.WIRE_STATUSES | frozenset({200, 503}))
    assert hpr.RESPONSE_STAGING_REASONS == (
        hpr.REASON_STATUS, hpr.REASON_KIND, hpr.REASON_BODY,
        hpr.REASON_CAP, hpr.REASON_COMBINATION, hpr.REASON_END,
        pooa._DEADLINE_EXPIRED)
    assert set(hpr._STATUS_PHRASES) == hpr.OWNED_RESPONSE_STATUSES
    parameters = list(inspect.signature(hpr.stage_http_response)
                      .parameters)
    assert parameters == ["status", "content_kind", "body", "end",
                          "body_cap_bytes"]
    for name in ("end", "body_cap_bytes"):
        assert (inspect.signature(hpr.stage_http_response)
                .parameters[name].kind
                is inspect.Parameter.KEYWORD_ONLY)
    for value in (hpr.HTTPResponseStaged("STAGED", 200, b"", b""),
                  hpr.HTTPResponseStagingRefused("REFUSED", "x")):
        with pytest.raises(dataclasses.FrozenInstanceError):
            value.kind = "other"
        assert not hasattr(value, "__dict__")


@pytest.mark.parametrize(
    "status", sorted(s for s in hpr.OWNED_RESPONSE_STATUSES if s != 503))
def test_exact_head_bytes_per_owned_status(status):
    # Every owned status other than the explicit 503 stages its JSON
    # document with the exact head bytes: status line with the
    # standard phrase, the owned content kind and the byte length.
    body = b"{}"
    value = _staged(status, hpr.CONTENT_JSON, body)
    assert value.status == status
    assert value.body is body
    assert value.head == _exact_head(status, hpr.CONTENT_JSON, len(body))


def test_minimal_status_body_via_genuine_status_owner():
    liveness = ss.status_body(ss.project_liveness())
    assert liveness == "alive"
    value = _staged(200, hpr.CONTENT_STATUS, liveness)
    assert value.status == 200
    assert value.body == liveness.encode("utf-8")
    assert value.head == _exact_head(200, hpr.CONTENT_STATUS,
                                     len(liveness))
    readiness = ss.status_body(ss.ReadinessOutcome(ss.READINESS_READY))
    assert readiness == "ready"
    value = _staged(200, hpr.CONTENT_STATUS, readiness)
    assert value.body == readiness.encode("utf-8")
    assert value.head == _exact_head(200, hpr.CONTENT_STATUS,
                                     len(readiness))


def test_explicit_503_keeps_the_stable_unavailable_token():
    outcome = ss.ReadinessOutcome(ss.READINESS_UNAVAILABLE)
    body = ss.status_body(outcome)
    assert body == "unavailable"
    value = _staged(503, hpr.CONTENT_STATUS, body)
    assert value.status == 503
    assert value.body == b"unavailable"
    assert value.head == (b"HTTP/1.1 503 Service Unavailable\r\n"
                          b"Content-Type: text/plain\r\n"
                          b"Content-Length: 11\r\n"
                          b"Connection: close\r\n"
                          b"\r\n")
    _refused(503, hpr.CONTENT_JSON, b"{}", hpr.REASON_COMBINATION)
    _refused(503, hpr.CONTENT_STATUS, "alive", hpr.REASON_COMBINATION)
    _refused(503, hpr.CONTENT_STATUS, "ready", hpr.REASON_COMBINATION)


def test_owned_503_profile_unavailable_document_stages():
    # The one newly owned application refusal: the exact owned
    # profile-unavailable document stages through the explicit 503
    # with the literal Service Unavailable phrase, application/json,
    # the exact byte length and the fixed Connection close, and the
    # separate liveness and unavailable readiness fixtures keep
    # their existing status, kind and exact wire bytes.
    value = wire.make_profile_unavailable_refusal("req-stage-1")
    assert type(value) is wire.RouteRefusalWire
    document = wire.render_refusal_document(value, "req-stage-1", 65536)
    assert type(document) is wire.RefusalDocument
    body = document.body
    assert document.status == 503
    value = _staged(503, hpr.CONTENT_JSON, body, cap=len(body))
    assert value.status == 503
    assert value.body is body
    assert value.head == (b"HTTP/1.1 503 Service Unavailable\r\n"
                          b"Content-Type: application/json\r\n"
                          b"Content-Length: "
                          + str(len(body)).encode("ascii")
                          + b"\r\nConnection: close\r\n"
                          b"\r\n")
    liveness = ss.status_body(ss.project_liveness())
    staged = _staged(200, hpr.CONTENT_STATUS, liveness)
    assert staged.status == 200
    assert staged.body == liveness.encode("utf-8")
    token = ss.status_body(ss.ReadinessOutcome(ss.READINESS_UNAVAILABLE))
    staged = _staged(503, hpr.CONTENT_STATUS, token)
    assert staged.status == 503
    assert staged.body == b"unavailable"


def test_503_json_keeps_the_owned_document_only():
    # Bounded controls: a foreign or incomplete refusal value, a
    # mixed status/code/message row, a malformed or mismatched
    # request identity and any validation field on the row keep the
    # fixed combination refusal; only the complete owned document
    # is staged.  The staging owner keeps its ordinary exact-byte
    # discipline: the exhausted original end and the insufficient
    # body cap keep their fixed refusals for the owned document.
    value = wire.make_profile_unavailable_refusal("req-stage-1")
    document = wire.render_refusal_document(value, "req-stage-1", 65536)
    owned_body = document.body
    for body in ("owned document text", None, b"", bytearray(owned_body)):
        _refused(503, hpr.CONTENT_JSON, body, hpr.REASON_BODY)
    for body in (
        b"malformed",
        b" " + owned_body,
        owned_body + b" ",
        b'{"code":"profile-unavailable",'
        b'"message":"changed message",'
        b'"request_id":"req-stage-1"}',
        b'{"code":"capacity-exhausted",'
        b'"message":"serving profile unavailable",'
        b'"request_id":"req-stage-1"}',
        b'{"code":"profile-unavailable",'
        b'"message":"capacity unavailable",'
        b'"request_id":"req-stage-1"}',
        b'{"message":"serving profile unavailable",'
        b'"request_id":"req-stage-1",'
        b'"code":"profile-unavailable"}',
        b'{"code":"profile-unavailable",'
        b'"message":"serving profile unavailable",'
        b'"request_id":"req-stage-1",'
        b'"field":"question"}',
        b'{"code":"profile-unavailable",'
        b'"message":"serving profile unavailable",'
        b'"request_id":"' + b"r" * 129 + b'"}',
    ):
        _refused(503, hpr.CONTENT_JSON, body, hpr.REASON_COMBINATION)
    # The oversized foreign body is withheld by the verifier's
    # finite pre-decode byte bound, before any decoding or JSON
    # parsing.
    oversized = b"x" * (wire._PROFILE_UNAVAILABLE_DOCUMENT_MAX_BYTES
                        + 1)
    _refused(503, hpr.CONTENT_JSON, oversized, hpr.REASON_COMBINATION)
    _refused(503, hpr.CONTENT_JSON, owned_body,
             pooa._DEADLINE_EXPIRED, end=time.monotonic() - 1.0)
    _refused(503, hpr.CONTENT_JSON, owned_body, hpr.REASON_CAP,
             cap=len(owned_body) - 1)


def test_staged_head_keeps_the_fixed_connection_close():
    body = '{"scope":"\u017e"}'.encode("utf-8")
    value = _staged(429, hpr.CONTENT_JSON, body, cap=len(body))
    assert value.body is body
    assert value.head.startswith(b"HTTP/1.1 429 ")
    rows = value.head.split(b"\r\n")
    assert rows[-2:] == [b"", b""]
    assert rows.count(f"Content-Length: {len(body)}".encode()) == 1
    assert rows.count(b"Connection: close") == 1
    assert value.head == _exact_head(429, hpr.CONTENT_JSON, len(body))


def test_multibyte_body_length_keeps_the_byte_count():
    text = "Kako podaljšam rezervacijo? žšč č"
    assert len(text.encode("utf-8")) > len(text)
    body = text.encode("utf-8")
    value = _staged(200, hpr.CONTENT_JSON, body)
    assert value.body is body
    assert value.head == _exact_head(200, hpr.CONTENT_JSON, len(body))
    assert (f"Content-Length: {len(body)}\r\n").encode("utf-8") \
        in value.head
    assert (f"Content-Length: {len(text)}\r\n").encode("utf-8") \
        not in value.head


def test_complete_body_identity_for_document_bytes():
    body = bytes(range(256)) * 4
    value = _staged(200, hpr.CONTENT_JSON, body)
    assert value.body is body
    assert value.head == _exact_head(200, hpr.CONTENT_JSON, len(body))


@pytest.mark.parametrize(
    "status", [201, 301, 418, 599, 0, -1, 999999, 200.0, "200", True,
               None, ["200"]])
def test_foreign_status_refuses(status):
    _refused(status, hpr.CONTENT_JSON, b"{}", hpr.REASON_STATUS)


@pytest.mark.parametrize(
    "kind", ["text/html", "application/xml",
             "application/json; charset=utf-8", "APPLICATION/JSON",
             "text/plain ", b"application/json", "application/json\n",
             200, None])
def test_foreign_content_kind_refuses(kind):
    _refused(200, kind, b"{}", hpr.REASON_KIND)


def test_foreign_body_refuses():
    for body in (b"", "document", bytearray(b"{}"), 200, None, "{}"):
        _refused(200, hpr.CONTENT_JSON, body, hpr.REASON_BODY)
    for body in (b"alive", "", "alive extra", "Alive", "not-a-token",
                 None, 5):
        _refused(200, hpr.CONTENT_STATUS, body, hpr.REASON_BODY)


def test_status_kind_body_combination_refuses():
    _refused(200, hpr.CONTENT_STATUS, "unavailable",
             hpr.REASON_COMBINATION)
    _refused(404, hpr.CONTENT_STATUS, "unavailable",
             hpr.REASON_COMBINATION)
    _refused(503, hpr.CONTENT_JSON, b"{}", hpr.REASON_COMBINATION)
    for status in sorted(wire.WIRE_STATUSES):
        _refused(status, hpr.CONTENT_STATUS, "alive",
                 hpr.REASON_COMBINATION)


def test_configured_body_cap_bounds_the_staging():
    body = b"x" * 100
    value = _staged(200, hpr.CONTENT_JSON, body, cap=len(body))
    assert value.body is body
    _refused(200, hpr.CONTENT_JSON, body, hpr.REASON_CAP,
             cap=len(body) - 1)
    for cap in (0, -1, 1.0, "100", True, None):
        _refused(200, hpr.CONTENT_JSON, body, hpr.REASON_CAP, cap=cap)
    _refused(503, hpr.CONTENT_STATUS, "unavailable", hpr.REASON_CAP,
             cap=10)
    # The cap admission is the first check: a foreign status with a
    # foreign cap keeps the cap refusal.
    _refused(201, hpr.CONTENT_JSON, b"{}", hpr.REASON_CAP, cap=0)


def test_end_admission_and_expiry():
    now = time.monotonic()
    for end in (5, float("inf"), float("-inf"), float("nan"), True, None,
                "5.0", now + 61.0):
        _refused(200, hpr.CONTENT_JSON, b"{}", hpr.REASON_END, end=end)
    _refused(200, hpr.CONTENT_JSON, b"{}", pooa._DEADLINE_EXPIRED,
             end=now - 1.0)


def test_final_observation_crossing_the_original_end_refuses(monkeypatch):
    # Exactly three clock observations: the two end admissions and
    # the one final observation crossing the same original end.
    base = time.monotonic()
    remaining = [base, base, base + 1.0]

    def _clock():
        return remaining.pop(0)

    monkeypatch.setattr(time, "monotonic", _clock)
    end = base + 0.5
    value = hpr.stage_http_response(200, hpr.CONTENT_JSON, b"{}",
                                    end=end, body_cap_bytes=65536)
    assert remaining == []
    assert type(value) is hpr.HTTPResponseStagingRefused
    assert value.kind == hpr.KIND_REFUSED
    assert value.reason == pooa._DEADLINE_EXPIRED
    assert not hasattr(value, "head")
    assert not hasattr(value, "body")


def test_constructor_completion_at_the_original_end_withholds_stage(
        monkeypatch):
    # The complete staged value is constructed first; the one final
    # clock observation after construction and immediately before
    # release withholds it when it crosses the same original end.
    end = 110.0
    state = {"now": 100.0}
    actual = hpr.HTTPResponseStaged

    def observed_creation(*args, **kwargs):
        result = actual(*args, **kwargs)
        state["now"] = end
        return result

    monkeypatch.setattr(hpr, "time",
                        SimpleNamespace(monotonic=lambda: state["now"]))
    monkeypatch.setattr(hpr, "HTTPResponseStaged", observed_creation)
    value = hpr.stage_http_response(200, hpr.CONTENT_JSON, b"{}",
                                    end=end, body_cap_bytes=10)
    assert type(value) is hpr.HTTPResponseStagingRefused
    assert value.kind == hpr.KIND_REFUSED
    assert value.reason == pooa._DEADLINE_EXPIRED
    assert not hasattr(value, "head")
    assert not hasattr(value, "body")


def test_refusal_keeps_no_partial_object_usable():
    # One refusal per owned reason: the value keeps only the fixed
    # kind and reason, no canary supplied text escapes into the
    # representation, and the supplied bytes stay intact.
    supplied = CANARY
    now = time.monotonic()
    cases = (
        ((201, hpr.CONTENT_JSON, supplied, now + 5.0, 65536),
         hpr.REASON_STATUS),
        ((200, "text/html", supplied, now + 5.0, 65536), hpr.REASON_KIND),
        ((200, hpr.CONTENT_JSON, b"", now + 5.0, 65536), hpr.REASON_BODY),
        ((200, hpr.CONTENT_JSON, supplied, now + 5.0, 1), hpr.REASON_CAP),
        ((503, hpr.CONTENT_JSON, supplied, now + 5.0, 65536),
         hpr.REASON_COMBINATION),
        ((200, hpr.CONTENT_JSON, supplied, now + 61.0, 65536),
         hpr.REASON_END),
        ((200, hpr.CONTENT_JSON, supplied, now - 1.0, 65536),
         pooa._DEADLINE_EXPIRED),
    )
    for arguments, reason in cases:
        status, kind, body, end, cap = arguments
        value = hpr.stage_http_response(status, kind, body, end=end,
                                        body_cap_bytes=cap)
        assert [field.name for field in dataclasses.fields(value)] \
            == ["kind", "reason"]
        assert value.kind == hpr.KIND_REFUSED
        assert value.reason == reason
        assert CANARY not in repr(value).encode("utf-8", "replace")
        assert not hasattr(value, "head")
        assert not hasattr(value, "body")
    assert supplied == CANARY


_PAGE_PNG = b"\x89PNG\r\n\x1a\nsynthetic"


def test_page_png_exact_cap_and_body_identity():
    staged = hpr.stage_page_png(
        _PAGE_PNG, end=_end(), body_cap_bytes=len(_PAGE_PNG))
    assert type(staged) is hpr.HTTPResponseStaged
    assert staged.kind == hpr.KIND_STAGED
    assert staged.status == 200
    assert staged.body is _PAGE_PNG
    _refused(200, "image/png", _PAGE_PNG, hpr.REASON_KIND)


@pytest.mark.parametrize(("png", "cap", "reason"), [
    pytest.param(_PAGE_PNG, len(_PAGE_PNG) - 1, hpr.REASON_CAP, id="over-cap"),
    pytest.param(_PAGE_PNG, True, hpr.REASON_CAP, id="bool-cap"),
    pytest.param(_PAGE_PNG, 0, hpr.REASON_CAP, id="zero-cap"),
    pytest.param(b"", 64, hpr.REASON_BODY, id="empty-body"),
    pytest.param(bytearray(_PAGE_PNG), 64, hpr.REASON_BODY, id="mutable-body"),
    pytest.param(b"synthetic", 64, hpr.REASON_BODY, id="bad-signature"),
])
def test_page_png_refuses_invalid_shape_or_cap(png, cap, reason):
    assert hpr.stage_page_png(png, end=_end(), body_cap_bytes=cap) == (
        hpr.HTTPResponseStagingRefused(hpr.KIND_REFUSED, reason))


def test_page_png_refuses_expired_end():
    assert hpr.stage_page_png(_PAGE_PNG, end=_end(-1), body_cap_bytes=64) == (
        hpr.HTTPResponseStagingRefused(hpr.KIND_REFUSED, pooa._DEADLINE_EXPIRED))


def test_page_png_completion_at_original_end_withholds_stage(monkeypatch):
    end = 110.0
    now = 100.0
    actual = hpr.HTTPResponseStaged

    def observed_creation(*args):
        nonlocal now
        result = actual(*args)
        now = end
        return result

    monkeypatch.setattr(hpr, "time", SimpleNamespace(monotonic=lambda: now))
    monkeypatch.setattr(hpr, "HTTPResponseStaged", observed_creation)
    assert hpr.stage_page_png(_PAGE_PNG, end=end, body_cap_bytes=64) == (
        hpr.HTTPResponseStagingRefused(hpr.KIND_REFUSED, pooa._DEADLINE_EXPIRED))
