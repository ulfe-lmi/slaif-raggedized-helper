"""Check the exact private layout response wire with synthetic literal records."""

from dataclasses import replace
from time import monotonic

import pytest

from slaif_raggedized_helper import private_online_http_response as http
from slaif_raggedized_helper.private_layout_choices import LayoutChoice
from slaif_raggedized_helper.private_scan_serving import LayoutCitation, ServedScan
from slaif_raggedized_helper.source_evidence import _json
from test_private_scan_response import _REFUSED, _REQUEST, _citation, _stage


def _support(choice, **scope):
    records = []
    for position, line in zip(choice.positions, choice.lines, strict=True):
        record = _citation() | scope
        record["excerpt"] = line
        record["source_span"] = {
            "block_id": f"sha256:{position:064x}",
            "start": 0,
            "end": len(line),
            "anchor": f"page:{record['page_number']}:line:{position}",
        }
        records.append(record)
    return records


def _result(choice, records, status="answered"):
    return ServedScan(status, LayoutCitation(choice, tuple(map(_json, records))), None)


_CELL = LayoutChoice("cell", (1, 2, 5, 3, 6), ("Débit", "Mode", "A", "L/min", "37"))
_OUTGOING = LayoutChoice("outgoing", (5, 7, 3), ("Valve", "Puisard", "Puisard"))


@pytest.mark.parametrize(("choice", "answer"), [
    (_CELL, "Débit · Mode = A · L/min = 37"),
    (_OUTGOING, "Valve → Puisard, Puisard"),
])
def test_exact_interpretation_wire(choice, answer):
    records = _support(choice)
    result = _result(choice, records)
    staged = _stage(result)
    assert type(staged) is http.HTTPResponseStaged and staged.status == 200
    assert staged.body == _json({
        "request_id": _REQUEST,
        "evidence_kind": "reviewed_scan_layout",
        "status": "answered",
        "answer": answer,
        "citations": records,
        "interpretation": {
            "kind": choice.kind,
            "origin": "visual_interpretation",
            "uncertainty": "reviewed layout interpretation",
            "positions": list(choice.positions),
        },
    })
    assert staged.head == (
        b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n"
        + f"Content-Length: {len(staged.body)}\r\n".encode()
        + b"Connection: close\r\n\r\n"
    )
    assert _stage(result, byte_ceiling=len(staged.body)) == staged
    assert _stage(result, byte_ceiling=len(staged.body) - 1) == http.HTTPResponseStagingRefused(
        http.KIND_REFUSED, http.REASON_CAP,
    )
    assert "Puisard" not in repr(result.citation)


def test_line_choice_stages_legacy_wire_byte_for_byte():
    record = _citation()
    choice = LayoutChoice("line", (3,), (record["excerpt"],))
    assert _stage(_result(choice, [record])) == _stage(ServedScan("answered", _json(record), None))


@pytest.mark.parametrize(("field", "value"), [
    ("request_id", "other-request"),
    ("document_id", "other-document"),
    ("document_revision", "sha256:" + "f" * 64),
    ("product_version", None),
    ("page_number", 3),
    ("image_path", "/v1/images/" + "f" * 64),
    ("origin", "visual_interpretation"),
    ("uncertainty", "reviewed visual transcription with unreadable material"),
    ("excerpt", "Puisard "),
])
def test_rejects_changed_scope_or_literal(field, value):
    records = _support(_OUTGOING)
    records[-1][field] = value
    span = records[-1]["source_span"]
    span["end"] = len(records[-1]["excerpt"])
    span["anchor"] = f"page:{records[-1]['page_number']}:line:3"
    with pytest.raises(ValueError, match=_REFUSED) as caught:
        _stage(_result(_OUTGOING, records))
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize("change", ["swap", "anchor", "duplicate", "missing", "extra"])
def test_exact_support_order_and_distinct_blocks(change):
    records = _support(_OUTGOING)
    if change == "swap":
        records[1], records[2] = records[2], records[1]
    elif change == "anchor":
        records[1]["source_span"]["anchor"] = "page:2:line:8"
    elif change == "duplicate":
        records[1]["source_span"]["block_id"] = records[0]["source_span"]["block_id"]
    elif change == "missing":
        records.pop()
    else:
        records.append(records[0])
    with pytest.raises(ValueError, match=_REFUSED):
        _stage(_result(_OUTGOING, records))


@pytest.mark.parametrize("change", ["boolean position", "unknown kind", "list", "oversize", "miss"])
def test_refuses_foreign_choice_or_support_container(change):
    result = _result(_OUTGOING, _support(_OUTGOING))
    layout = result.citation
    if change == "boolean position":
        layout = replace(layout, choice=replace(_OUTGOING, positions=(True, 7, 3)))
    elif change == "unknown kind":
        layout = replace(layout, choice=replace(_OUTGOING, kind="other"))
    elif change == "list":
        layout = replace(layout, citations=list(layout.citations))
    elif change == "oversize":
        layout = replace(layout, citations=(b" " * 8193, *layout.citations[1:]))
    elif change == "miss":
        result = replace(result, status="no_hit")
    with pytest.raises(ValueError, match=_REFUSED):
        _stage(replace(result, citation=layout))


def test_support_limits_withhold_even_before_http_stage():
    result = _result(_CELL, _support(_CELL))
    total = sum(map(len, result.citation.citations))
    with pytest.raises(ValueError, match=_REFUSED):
        _stage(result, byte_ceiling=total - 1)

    many = LayoutChoice("outgoing", tuple(range(1, 66)), tuple(map(str, range(1, 66))))
    records = _support(many, document_id="🌊" * 256, product_version="🌊" * 256)
    result = _result(many, records)
    assert max(map(len, result.citation.citations)) <= 8192
    assert sum(map(len, result.citation.citations)) > 65536
    with pytest.raises(ValueError, match=_REFUSED):
        _stage(result, byte_ceiling=262144)


def test_final_deadline_and_interruption(monkeypatch):
    end = monotonic() + 10.0
    result = _result(_CELL, _support(_CELL))
    make_head = http._head

    def expire(*args):
        head = make_head(*args)
        patch.setattr(http.time, "monotonic", lambda: end)
        return head

    with monkeypatch.context() as patch:
        patch.setattr(http, "_head", expire)
        assert _stage(result, end=end) == http.HTTPResponseStagingRefused(
            http.KIND_REFUSED, http._DEADLINE_EXPIRED,
        )

    interruption = KeyboardInterrupt()

    def interrupt(*args):
        raise interruption

    monkeypatch.setattr(http, "_head", interrupt)
    with pytest.raises(KeyboardInterrupt) as caught:
        _stage(result)
    assert caught.value is interruption
