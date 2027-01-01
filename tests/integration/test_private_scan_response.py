"""Private reviewed-scan JSON staged by the existing HTTP response owner."""

import json
from time import monotonic

import pytest

from slaif_raggedized_helper import private_online_http_response as http
from slaif_raggedized_helper import private_scan_response as response
from slaif_raggedized_helper.private_online_serving_response import stage_serving_route_response
from slaif_raggedized_helper.private_online_serving_slots import ServingSlotOutcome, _SLOT_LIMIT
from slaif_raggedized_helper.private_scan_citation import stage_scan_citation
from slaif_raggedized_helper.private_scan_serving import ServedScan
from slaif_raggedized_helper.schema import UsageMetrics
from slaif_raggedized_helper.source_evidence import _json
import test_private_scan_reopen as reopen_fixture

scan = reopen_fixture.scan
held = reopen_fixture.held

_REQUEST = "scan-response-synthetic"
_REFUSED = "^private scan response refused$"


def _citation():
    excerpt = "  Débit 37 L/min 🌊  "
    return {
        "request_id": _REQUEST, "document_id": "débit", "document_revision": "sha256:" + "a" * 64,
        "product_version": "1", "page_number": 2, "image_path": "/v1/images/" + "b" * 64,
        "excerpt": excerpt, "origin": "visual_transcription",
        "uncertainty": "reviewed visual transcription",
        "source_span": {"block_id": "sha256:" + "c" * 64, "start": 0,
                        "end": len(excerpt), "anchor": "page:2:line:3"},
    }


def _stage(result, **overrides):
    options = dict(request_id=_REQUEST, end=monotonic() + 10.0, byte_ceiling=16384)
    return response.stage_scan_response(result, **(options | overrides))


def test_exact_reviewed_scan_wire_uses_utf8_byte_length():
    citation = _citation()
    result = ServedScan("answered", _json(citation), UsageMetrics(input_tokens=42, output_tokens=0))
    staged = _stage(result)
    assert type(staged) is http.HTTPResponseStaged and staged.status == 200
    assert staged.body == _json({
        "request_id": _REQUEST, "evidence_kind": "reviewed_scan", "status": "answered",
        "answer": citation["excerpt"], "citations": [citation],
    })
    assert len(staged.body) > len(staged.body.decode("utf-8"))
    assert staged.head == (
        b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n"
        + f"Content-Length: {len(staged.body)}\r\n".encode()
        + b"Connection: close\r\n\r\n"
    )
    assert _stage(result, byte_ceiling=len(staged.body)) == staged
    assert _stage(result, byte_ceiling=len(staged.body) - 1) == http.HTTPResponseStagingRefused(
        http.KIND_REFUSED, http.REASON_CAP,
    )


def test_stages_existing_exact_citation_projection(held):
    answer, page, _, end = held
    request_id = answer.observation.request_id
    raw = stage_scan_citation(
        answer, page, request_id=request_id, blocks=answer.hit.blocks, byte_ceiling=8192,
    )
    staged = _stage(
        ServedScan("answered", raw, answer.observation.usage), request_id=request_id, end=end,
    )
    parsed = json.loads(staged.body)
    assert parsed["citations"] == [json.loads(raw)]
    assert parsed["answer"] == answer.block.text and parsed["request_id"] == request_id


@pytest.mark.parametrize("status", ["no_hit", "tied", "unsupported", "unmatched", "duplicate"])
def test_misses_collapse_without_citation_disposition_or_usage(status):
    staged = _stage(ServedScan(status, None, UsageMetrics(input_tokens=321, output_tokens=0)))
    assert type(staged) is http.HTTPResponseStaged and staged.status == 200
    assert json.loads(staged.body) == {
        "request_id": _REQUEST, "evidence_kind": "reviewed_scan", "status": "insufficient_evidence",
        "answer": None, "citations": [],
    }


def test_capacity_uses_unchanged_serving_projection():
    end = monotonic() + 10.0
    outcome = ServingSlotOutcome(_SLOT_LIMIT)
    existing = stage_serving_route_response(_REQUEST, outcome, end=end, body_ceiling_bytes=4096)
    result = _stage(outcome, end=end, byte_ceiling=4096)
    assert type(result) is http.HTTPResponseStaged and result.status == 429
    assert result == existing


@pytest.mark.parametrize(("field", "value"), [
    ("request_id", "another-request"),
    ("document_id", ""),
    ("document_revision", "sha256:" + "A" * 64),
    ("product_version", 1),
    ("page_number", True),
    ("page_number", 2**31),
    ("image_path", "/v1/images/" + "b" * 64 + "?raw=1"),
    ("excerpt", "a\u2028b"),
    ("excerpt", "[unreadable]"),
    ("excerpt", "x" * 1025),
    ("origin", "native"),
    ("uncertainty", "unknown"),
    ("usage", None),
])
def test_citation_shape_and_identity_refusal(field, value):
    citation = _citation() | {field: value}
    with pytest.raises(ValueError, match=_REFUSED) as caught:
        _stage(ServedScan("answered", _json(citation), None))
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize(("field", "value"), [
    ("block_id", "invented"),
    ("start", False),
    ("end", 999),
    ("anchor", "page:1:line:3"),
    ("anchor", "page:2:line:0"),
    ("anchor", "page:2:line:257"),
    ("origin", "added-field"),
])
def test_span_must_address_exact_full_literal_line(field, value):
    citation = _citation()
    citation["source_span"][field] = value
    with pytest.raises(ValueError, match=_REFUSED):
        _stage(ServedScan("answered", _json(citation), None))


@pytest.mark.parametrize("raw", [
    b"\xff", b"[]", b" " + _json(_citation()), b" " * 8193,
    b'{"request_id":"scan-response-synthetic",' + _json(_citation())[1:],
])
def test_noncanonical_invalid_or_unbounded_citation_refuses(raw):
    with pytest.raises(ValueError, match=_REFUSED):
        _stage(ServedScan("answered", raw, None))


@pytest.mark.parametrize("result", [
    None, ServedScan("foreign", None, None), ServedScan("answered", None, None),
    ServedScan("no_hit", b"{}", None), ServingSlotOutcome("foreign"),
])
def test_foreign_or_inconsistent_result_refuses(result):
    with pytest.raises(ValueError, match=_REFUSED):
        _stage(result)


def test_invalid_cap_and_deadline_have_no_staged_bytes():
    result = ServedScan("unsupported", None, None)
    for cap in (True, 0, -1):
        with pytest.raises(ValueError, match=_REFUSED):
            _stage(result, byte_ceiling=cap)
    invalid = _stage(result, end=float("nan"))
    assert invalid == http.HTTPResponseStagingRefused(http.KIND_REFUSED, http.REASON_END)
    expired = _stage(result, end=monotonic() - 0.1)
    assert expired == http.HTTPResponseStagingRefused(http.KIND_REFUSED, http._DEADLINE_EXPIRED)


def test_expiry_at_final_http_stage_and_interruption(monkeypatch):
    end = monotonic() + 10.0
    result = ServedScan("no_hit", None, None)
    make_head = http._head

    def expire(*args):
        head = make_head(*args)
        patch.setattr(http.time, "monotonic", lambda: end)
        return head

    with monkeypatch.context() as patch:
        patch.setattr(http, "_head", expire)
        expired = _stage(result, end=end)
    assert expired == http.HTTPResponseStagingRefused(http.KIND_REFUSED, http._DEADLINE_EXPIRED)

    interruption = KeyboardInterrupt()

    def interrupt(*args):
        raise interruption

    monkeypatch.setattr(http, "_head", interrupt)
    with pytest.raises(KeyboardInterrupt) as caught:
        _stage(result)
    assert caught.value is interruption
