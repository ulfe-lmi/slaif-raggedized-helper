"""Stage the bounded private response for an already authorized scan result."""

import json
import re

from .private_layout_choices import LayoutChoice, encode_choices
from .private_online_http_response import (
    CONTENT_JSON,
    HTTPResponseStaged,
    HTTPResponseStagingRefused,
    _admit_end,
    _refused,
    stage_http_response,
)
from .private_online_refusal_wire import _admit_request_id
from .private_online_serving_response import stage_serving_route_response
from .private_online_serving_slots import ServingSlotOutcome, _SLOT_LIMIT
from .private_scan_serving import LayoutCitation, ServedScan
from .private_visual_quote import parse_visual_quote
from .source_evidence import _json

_FAILURE = "private scan response refused"
_MAX_CITATION_BYTES = 8192
_MAX_LAYOUT_SUPPORT_BYTES = 65536
_STATUSES = frozenset({"answered", "no_hit", "tied", "unsupported", "unmatched", "duplicate"})
_CITATION_FIELDS = frozenset({
    "request_id", "document_id", "document_revision", "product_version", "page_number",
    "image_path", "excerpt", "origin", "uncertainty", "source_span",
})
_SPAN_FIELDS = frozenset({"block_id", "start", "end", "anchor"})
_DIGEST = re.compile(r"sha256:[0-9a-f]{64}")
_IMAGE_PATH = re.compile(r"/v1/images/[0-9a-f]{64}")
_UNCERTAINTY = (
    "reviewed visual transcription",
    "reviewed visual transcription with unreadable material",
)


def _checked_citation(raw: bytes, request_id: str) -> dict:
    if type(raw) is not bytes or not 1 <= len(raw) <= _MAX_CITATION_BYTES:
        raise ValueError
    citation = json.loads(raw.decode("utf-8"))
    if type(citation) is not dict or citation.keys() != _CITATION_FIELDS:
        raise ValueError
    document = citation["document_id"]
    revision = citation["document_revision"]
    version = citation["product_version"]
    page = citation["page_number"]
    path = citation["image_path"]
    excerpt = citation["excerpt"]
    span = citation["source_span"]
    if (
        citation["request_id"] != request_id or not request_id.strip()
        or type(document) is not str or not 1 <= len(document) <= 256
        or type(revision) is not str or not _DIGEST.fullmatch(revision)
        or (version is not None and (type(version) is not str or len(version) > 256))
        or type(page) is not int or not 1 <= page <= 2**31 - 1
        or type(path) is not str or not _IMAGE_PATH.fullmatch(path)
        or type(excerpt) is not str or not 1 <= len(excerpt) <= 1024
        or citation["origin"] != "visual_transcription"
        or citation["uncertainty"] not in _UNCERTAINTY
        or type(span) is not dict or span.keys() != _SPAN_FIELDS
    ):
        raise ValueError
    block_id = span["block_id"]
    anchor = span["anchor"]
    pattern = rf"page:{page}:line:([1-9][0-9]{{0,2}})"
    line = re.fullmatch(pattern, anchor) if type(anchor) is str else None
    if (
        type(block_id) is not str or not _DIGEST.fullmatch(block_id)
        or type(span["start"]) is not int or span["start"] != 0
        or type(span["end"]) is not int or span["end"] != len(excerpt)
        or line is None or int(line[1]) > 256
        or parse_visual_quote(_json({"quote": excerpt}).decode("utf-8")) != excerpt
        or _json(citation) != raw
    ):
        raise ValueError
    return citation


def _checked_layout_citations(
    layout: LayoutCitation, request_id: str, byte_ceiling: int,
) -> tuple[LayoutChoice, list[dict]]:
    choice = layout.choice
    if type(choice) is not LayoutChoice:
        raise ValueError
    choice = LayoutChoice(choice.kind, choice.positions, choice.lines)
    encode_choices((choice,))
    raw_citations = layout.citations
    if (
        type(raw_citations) is not tuple or len(raw_citations) != len(choice.positions)
        or any(type(raw) is not bytes for raw in raw_citations)
        or sum(map(len, raw_citations)) > min(_MAX_LAYOUT_SUPPORT_BYTES, byte_ceiling)
    ):
        raise ValueError

    records = []
    block_ids = set()
    scope = None
    for raw, position, line in zip(raw_citations, choice.positions, choice.lines, strict=True):
        record = _checked_citation(raw, request_id)
        page = record["page_number"]
        current_scope = (
            record["document_id"], record["document_revision"], record["product_version"],
            page, record["image_path"],
        )
        span = record["source_span"]
        block_id = span["block_id"]
        if (
            (scope is not None and current_scope != scope)
            or block_id in block_ids or span["anchor"] != f"page:{page}:line:{position}"
            or record["excerpt"] != line or record["uncertainty"] != _UNCERTAINTY[0]
        ):
            raise ValueError
        scope = current_scope
        block_ids.add(block_id)
        records.append(record)
    return choice, records


def _layout_body(choice: LayoutChoice, citations: list[dict], request_id: str) -> dict:
    if choice.kind == "cell":
        title, key_header, key, value_header, value = choice.lines
        answer = f"{title} · {key_header} = {key} · {value_header} = {value}"
    else:
        source, *destinations = choice.lines
        answer = source + " → " + ", ".join(destinations)
    return {
        "request_id": request_id,
        "evidence_kind": "reviewed_scan_layout",
        "status": "answered",
        "answer": answer,
        "citations": citations,
        "interpretation": {
            "kind": choice.kind,
            "origin": "visual_interpretation",
            "uncertainty": "reviewed layout interpretation",
            "positions": choice.positions,
        },
    }


def stage_scan_response(
    result: ServedScan | ServingSlotOutcome,
    *,
    request_id: str,
    end: float,
    byte_ceiling: int,
) -> HTTPResponseStaged | HTTPResponseStagingRefused:
    """Stage private reviewed-scan JSON or the existing capacity refusal.

    The trusted answer operation owns evidence verification and authorization.
    This boundary checks citation shape and request identity without lookup.
    Usage and internal scan dispositions stay with the supervisor. The caller
    owns delivery under the same end.
    """
    try:
        if (
            type(result) is ServingSlotOutcome
            and type(result.kind) is str and result.kind == _SLOT_LIMIT
        ):
            return stage_serving_route_response(
                request_id, result, end=end, body_ceiling_bytes=byte_ceiling,
            )
        if (
            type(result) is not ServedScan or type(result.status) is not str
            or result.status not in _STATUSES or not _admit_request_id(request_id)
            or type(byte_ceiling) is not int or byte_ceiling < 1
        ):
            raise ValueError
        end_refusal = _admit_end(end)
        if end_refusal is not None:
            return _refused(end_refusal)
        citation = None
        if result.status == "answered":
            if type(result.citation) is LayoutCitation:
                choice, citations = _checked_layout_citations(
                    result.citation, request_id, byte_ceiling,
                )
                if choice.kind != "line":
                    body = _json(_layout_body(choice, citations, request_id))
                    return stage_http_response(
                        200, CONTENT_JSON, body, end=end, body_cap_bytes=byte_ceiling,
                    )
                citation = citations[0]
            else:
                citation = _checked_citation(result.citation, request_id)
        elif result.citation is not None:
            raise ValueError
        body = _json({
            "request_id": request_id,
            "evidence_kind": "reviewed_scan",
            "status": "answered" if citation is not None else "insufficient_evidence",
            "answer": citation["excerpt"] if citation is not None else None,
            "citations": [citation] if citation is not None else [],
        })
        return stage_http_response(200, CONTENT_JSON, body, end=end, body_cap_bytes=byte_ceiling)
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
