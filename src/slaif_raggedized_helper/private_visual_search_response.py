"""Frame reviewed visual hits supplied by the owning search operation.

The caller owns current authorization, original verification, fresh review
reads and the final release decision. Image paths are locators for the
separately authorized image route.
"""

import json
from math import isfinite
from time import monotonic

from . import private_online_http_response as http
from .private_page_layout import PageLayout, encode_page_layout
from .private_page_transcription_output import parse_page_transcription
from .private_page_transcription_request import _LAYOUT_FORMAT
from .private_page_visual_blocks import _check_revision, _project
from .private_scan_citation import _checked_blocks, _UNCERTAINTY
from .private_visual_lookup import ReviewedPage, VisualHit, _page_identity
from .provenance_records import Block, Scope, admit_record
from .source_evidence import _json

_FAILURE = "private visual search response refused"


def _project_hit(
    hit: VisualHit, page: ReviewedPage, blocks: tuple[Block, ...], layout: PageLayout | None,
) -> dict:
    if type(hit) is not VisualHit:
        raise ValueError
    scope, manifest_id, work_key = _page_identity(page)
    _check_revision(page.revision, page.work)
    binding = page.work.binding
    image_id = binding.image_ref.image_id
    if (
        type(hit.scope) is not Scope or type(hit.scope.labels) is not tuple
        or hit.scope.processing_approved is not True
        or admit_record("Scope", vars(hit.scope)) != scope
        or type(hit.revision_id) is not str or hit.revision_id != scope.revision_id
        or type(hit.page_number) is not int or hit.page_number != binding.page_number
        or type(hit.image_id) is not str or hit.image_id != image_id
        or type(hit.manifest_id) is not str or hit.manifest_id != manifest_id
        or type(hit.work_key) is not str or hit.work_key != work_key
        or type(hit.extraction_id) is not str
        or type(hit.score) is not float or not isfinite(hit.score) or hit.score <= 0.0
    ):
        raise ValueError
    fresh = _checked_blocks(blocks)
    lines = tuple(block.text for block in fresh)
    uncertainty = fresh[0].uncertainty
    if uncertainty not in _UNCERTAINTY or sum(len(line.encode("utf-8")) for line in lines) > 8192:
        raise ValueError
    transcription = parse_page_transcription(_json({
        "lines": lines, "unreadable": uncertainty == _UNCERTAINTY[1],
    }).decode("utf-8"))
    dependency, expected = _project(
        transcription, page.revision, f"page:{binding.page_number}",
        work_key, manifest_id, image_id,
    )
    if (
        hit.extraction_id != dependency.extraction_id
        or fresh != expected
        or _checked_blocks(hit.blocks) != expected
    ):
        raise ValueError

    row = {
        "document_id": scope.document_id,
        "document_revision": scope.revision_id,
        "product_version": scope.version,
        "page_number": binding.page_number,
        "image_path": f"/v1/images/{image_id}",
        "lexical_score": hit.score,
        "origin": "visual_transcription",
        "uncertainty": uncertainty,
        "lines": [
            {
                "excerpt": block.text,
                "source_span": {
                    "block_id": block.block_id, "start": 0, "end": len(block.text),
                    "anchor": block.anchor,
                },
            }
            for block in expected
        ],
    }
    if layout is not None:
        if (
            type(layout) is not PageLayout or page.work.observation_format != _LAYOUT_FORMAT
            or layout.lines != lines or layout.unreadable is not transcription.unreadable
        ):
            raise ValueError
        checked = json.loads(encode_page_layout(layout))
        row["layout"] = {
            "origin": "visual_interpretation",
            "uncertainty": "reviewed layout interpretation",
            "tables": checked["tables"],
            "arrows": checked["arrows"],
        }
    return row


def stage_visual_search(
    hits: tuple[VisualHit, ...],
    pages: tuple[ReviewedPage, ...],
    fresh_blocks: tuple[tuple[Block, ...], ...],
    *,
    request_id: str,
    end: float,
    byte_ceiling: int,
    layouts: tuple[PageLayout | None, ...] | None = None,
) -> http.HTTPResponseStaged | http.HTTPResponseStagingRefused:
    """Stage exact reviewed hits under the original cutoff.

    The trusted owner may supply independently approved, freshly reopened
    layouts in hit order. Their positions refer to the unchanged literal lines.
    """
    try:
        if (
            type(end) is not float or not isfinite(end) or not 0 < end - monotonic() <= 30
            or type(byte_ceiling) is not int or byte_ceiling < 1
            or type(request_id) is not str or not 1 <= len(request_id) <= 128
            or not request_id.strip()
            or any(type(items) is not tuple for items in (hits, pages, fresh_blocks))
            or not len(hits) == len(pages) == len(fresh_blocks) <= 32
        ):
            raise ValueError

        if layouts is None:
            layouts = (None,) * len(hits)
        elif type(layouts) is not tuple or len(layouts) != len(hits):
            raise ValueError

        rows = []
        response = {
            "request_id": request_id, "status": "success", "evidence_kind": "reviewed_scan",
            "retrieval_mode": "reviewed_scan_lexical", "hits": rows,
        }
        size = len(_json(response))
        if size > byte_ceiling:
            raise ValueError

        seen = set()
        previous = None
        for hit, page, blocks, layout in zip(hits, pages, fresh_blocks, layouts, strict=True):
            if monotonic() >= end:
                raise ValueError
            row = _project_hit(hit, page, blocks, layout)
            coordinate = (hit.revision_id, hit.page_number)
            order = (-hit.score, *coordinate)
            if coordinate in seen or (previous is not None and order <= previous):
                raise ValueError
            seen.add(coordinate)
            previous = order

            size += len(_json(row)) + bool(rows)
            if size > byte_ceiling:
                raise ValueError
            rows.append(row)

        if monotonic() < end:
            return http.stage_http_response(
                200, http.CONTENT_JSON, _json(response), end=end, body_cap_bytes=byte_ceiling,
            )
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
