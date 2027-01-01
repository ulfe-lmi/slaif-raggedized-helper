from time import monotonic

import pytest

from slaif_raggedized_helper import citation_registry as cr
from slaif_raggedized_helper import private_online_http_response as http
from slaif_raggedized_helper import private_online_refusal_wire as wire

_SCOPE_BODY = (
    b'{"code":"scope-unavailable","message":"query scope unavailable",'
    b'"request_id":"req-\xc5\xbe"}'
)
_PROFILE_BODY = (
    b'{"code":"profile-unavailable","message":"serving profile unavailable",'
    b'"request_id":"req-\xc5\xbe"}'
)


def test_exact_availability_registry_rows():
    assert {row: field for row, field in wire._DOCUMENT_ROWS.items() if row[0] == 503} == {
        (503, "profile-unavailable", "serving profile unavailable"): None,
        (503, "scope-unavailable", "query scope unavailable"): None,
    }


def _stage(body, cap):
    return http.stage_http_response(
        503, http.CONTENT_JSON, body, end=monotonic() + 1.0, body_cap_bytes=cap
    )


@pytest.mark.parametrize(
    ("make_refusal", "body", "is_profile"),
    (
        (wire.make_scope_unavailable_refusal, _SCOPE_BODY, False),
        (wire.make_profile_unavailable_refusal, _PROFILE_BODY, True),
    ),
)
def test_exact_availability_documents_stage(make_refusal, body, is_profile):
    request_id = "req-ž"
    value = make_refusal(request_id)
    assert type(value) is wire.RouteRefusalWire
    assert value.field is None
    document = wire.render_refusal_document(value, request_id, len(body))
    assert type(document) is wire.RefusalDocument
    assert document.status == 503
    assert document.body == body
    assert wire.verify_availability_document(body)
    assert wire.verify_profile_unavailable_document(body) is is_profile
    staged = _stage(document.body, len(body))
    assert type(staged) is http.HTTPResponseStaged
    assert staged.body is document.body
    assert staged.head == (
        b"HTTP/1.1 503 Service Unavailable\r\n"
        b"Content-Type: application/json\r\n"
        + f"Content-Length: {len(body)}\r\n".encode("ascii")
        + b"Connection: close\r\n\r\n"
    )
    assert _stage(body, len(body) - 1).reason == http.REASON_CAP


@pytest.mark.parametrize("request_id", [None, 42, "", "\ud800", "x" * (cr.MAX_REQUEST_ID + 1)])
def test_scope_refuses_invalid_request_identity(request_id):
    assert wire.make_scope_unavailable_refusal(request_id) == wire.RefusalToProject(
        wire.KIND_REFUSED, wire.REASON_REQUEST_ID
    )


@pytest.mark.parametrize(
    "body",
    [
        b"{",
        b"\xff",
        _SCOPE_BODY.replace(b"scope-unavailable", b"profile-unavailable"),
        _PROFILE_BODY.replace(b"profile-unavailable", b"scope-unavailable"),
        _SCOPE_BODY.replace(b"query scope unavailable", b"other message"),
        _SCOPE_BODY[:-1] + b',"field":"scope"}',
        _SCOPE_BODY[:-1] + b',"request_id":"req-\xc5\xbe"}',
        _SCOPE_BODY.replace(b'"req-\xc5\xbe"', b"null"),
        _SCOPE_BODY.replace(b'"req-\xc5\xbe"', b'""'),
        _SCOPE_BODY.replace(b'"req-\xc5\xbe"', b'"\\ud800"'),
        _SCOPE_BODY.replace(b"\xc5\xbe", b"\\u017e"),
        b" " + _SCOPE_BODY,
    ],
)
def test_foreign_availability_document_is_withheld(body):
    assert not wire.verify_availability_document(body)
    refused = _stage(body, len(body))
    assert type(refused) is http.HTTPResponseStagingRefused
    assert refused.reason == http.REASON_COMBINATION


def test_scope_accepts_maximum_escaped_identity():
    request_id = "\x00" * cr.MAX_REQUEST_ID
    expected = _SCOPE_BODY.replace(b"req-\xc5\xbe", b"\\u0000" * cr.MAX_REQUEST_ID)
    value = wire.make_scope_unavailable_refusal(request_id)
    document = wire.render_refusal_document(value, request_id, len(expected))
    assert document.body == expected
    assert wire.verify_availability_document(expected)
    assert type(_stage(expected, len(expected))) is http.HTTPResponseStaged


def test_oversized_availability_document_stays_out_of_json_decoder(monkeypatch):
    maximum = len(_PROFILE_BODY.replace(b"req-\xc5\xbe", b"\\u0000" * cr.MAX_REQUEST_ID))
    oversized = b"x" * (maximum + 1)

    def unexpected_decode(*args, **kwargs):
        pytest.fail("oversized document reached JSON decoding")

    monkeypatch.setattr(wire.json, "loads", unexpected_decode)
    assert not wire.verify_availability_document(oversized)
    assert _stage(oversized, len(oversized)).reason == http.REASON_COMBINATION
