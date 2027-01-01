"""Stage one private reviewed scan citation for a trusted caller.

The caller supplies the server-held answer and actual freshly reread reviewed
blocks. The caller owns current original and review authorization, verified
records, the byte ceiling and the terminal checks after staging. The image
path is a locator for the existing authorized read. It conveys no authority,
and this function performs no reads or release.
"""

from dataclasses import replace
from math import isfinite
import re
from typing import cast

from .private_online_page_image import OriginalPageImageBinding
from .private_page_observation_record import _checked_model
from .private_page_transcription import PageQuote
from .private_page_transcription_output import parse_page_transcription
from .private_page_visual_blocks import _check_revision, _project
from .private_scan_answer import ScanLineAnswer
from .private_visual_lookup import ReviewedPage, VisualHit, _page_identity
from .private_visual_quote import parse_visual_quote
from .provenance_records import Block, Scope, admit_record
from .schema import UsageMetrics
from .source_evidence import _json

_FAILURE = "private scan citation refused"
_DIGEST = re.compile(r"sha256:[0-9a-f]{64}")
_UNCERTAINTY = (
    "reviewed visual transcription",
    "reviewed visual transcription with unreadable material",
)


def _checked_block(raw: Block) -> Block:
    if (
        type(raw) is not Block or type(raw.text) is not str
        or not 1 <= len(raw.text) <= 1024
        or raw.geometry is not None or raw.crop_ref is not None
    ):
        raise ValueError
    return cast(Block, admit_record("Block", vars(raw)))


def _checked_blocks(blocks: tuple[Block, ...]) -> tuple[Block, ...]:
    if type(blocks) is not tuple or not 1 <= len(blocks) <= 256:
        raise ValueError
    return tuple(_checked_block(raw) for raw in blocks)


def _checked_quote(
    observation: PageQuote, binding: OriginalPageImageBinding, request_id: str,
) -> str:
    if (
        type(observation) is not PageQuote
        or type(observation.binding) is not OriginalPageImageBinding
        or replace(observation.binding) != binding
        or type(observation.request_id) is not str or observation.request_id != request_id
        or type(observation.quote) is not str or not 1 <= len(observation.quote) <= 1024
        or any(type(pin) is not str or not _DIGEST.fullmatch(pin) for pin in (
            observation.backend_fingerprint, observation.projector_fingerprint,
            observation.prompt_fingerprint,
        ))
    ):
        raise ValueError
    _checked_model(observation.model)
    if observation.usage is not None:
        if type(observation.usage) is not UsageMetrics:
            raise ValueError
        UsageMetrics.model_validate(vars(observation.usage), strict=True)
    quote = observation.quote
    if parse_visual_quote(_json({"quote": quote}).decode("utf-8")) != quote:
        raise ValueError
    return quote


def stage_scan_citation(
    answer: ScanLineAnswer,
    page: ReviewedPage,
    *,
    request_id: str,
    blocks: tuple[Block, ...],
    byte_ceiling: int,
) -> bytes:
    """Stage a bounded JSON projection of one exact, independently reread visual line."""
    try:
        if (
            type(answer) is not ScanLineAnswer
            or type(page) is not ReviewedPage
            or type(request_id) is not str or not 1 <= len(request_id) <= 128
            or not request_id.strip()
            or type(byte_ceiling) is not int or byte_ceiling < 1
        ):
            raise ValueError
        request_id.encode("utf-8")
        scope, manifest_id, work_key = _page_identity(page)
        _check_revision(page.revision, page.work)
        binding = page.work.binding
        image_id = binding.image_ref.image_id
        page_ref = f"page:{binding.page_number}"
        hit = answer.hit
        if (
            type(hit) is not VisualHit
            or type(hit.scope) is not Scope or type(hit.scope.labels) is not tuple
            or hit.scope.processing_approved is not True
            or admit_record("Scope", vars(hit.scope)) != scope
            or type(hit.revision_id) is not str or hit.revision_id != scope.revision_id
            or type(hit.page_number) is not int or hit.page_number != binding.page_number
            or type(hit.image_id) is not str or hit.image_id != image_id
            or type(hit.manifest_id) is not str or hit.manifest_id != manifest_id
            or type(hit.work_key) is not str or hit.work_key != work_key
            or type(hit.extraction_id) is not str
            or type(hit.score) is not float or not isfinite(hit.score) or hit.score <= 0
        ):
            raise ValueError
        quote = _checked_quote(answer.observation, binding, request_id)
        fresh = _checked_blocks(blocks)
        lines = tuple(block.text for block in fresh)
        uncertainty = fresh[0].uncertainty
        if (
            uncertainty not in _UNCERTAINTY
            or sum(len(line.encode("utf-8")) for line in lines) > 8192
        ):
            raise ValueError
        transcription = parse_page_transcription(_json({
            "lines": lines, "unreadable": uncertainty == _UNCERTAINTY[1],
        }).decode("utf-8"))
        dependency, expected = _project(
            transcription, page.revision, page_ref, work_key, manifest_id, image_id,
        )
        if (
            hit.extraction_id != dependency.extraction_id
            or fresh != expected
            or _checked_blocks(hit.blocks) != expected
        ):
            raise ValueError
        block, = (block for block in fresh if block.text == quote)
        if _checked_block(answer.block) != block:
            raise ValueError
        payload = _json({
            "request_id": request_id,
            "document_id": scope.document_id,
            "document_revision": scope.revision_id,
            "product_version": scope.version,
            "page_number": binding.page_number,
            "image_path": f"/v1/images/{image_id}",
            "excerpt": block.text,
            "origin": block.origin,
            "uncertainty": block.uncertainty,
            "source_span": {"block_id": block.block_id, "start": 0, "end": len(block.text),
                            "anchor": block.anchor},
        })
        if len(payload) <= byte_ceiling:
            return payload
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
