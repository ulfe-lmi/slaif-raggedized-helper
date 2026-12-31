"""Stage private reviewed scan citations for a trusted caller.

The caller supplies the server-held answer and actual freshly reread reviewed
blocks. The caller owns current original and review authorization, verified
records, the byte ceiling and the terminal checks after staging. The image
path is a locator for the existing authorized read. It conveys no authority,
and this function performs no reads or release.
"""

from dataclasses import dataclass, replace
from math import isfinite
import re
from typing import cast

from .private_layout_choices import LayoutChoice, encode_choices, layout_choices
from .private_online_page_image import OriginalPageImageBinding
from .private_page_layout import PageLayout
from .private_page_observation_record import _checked_model
from .private_page_transcription import PageChoice, PageQuote
from .private_page_transcription_output import parse_page_transcription
from .private_page_transcription_request import _LAYOUT_FORMAT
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


@dataclass(frozen=True, slots=True, repr=False)
class ScanLayoutAnswer:
    """Hold a provisional selection and its exact reviewed hit for staging."""

    hit: VisualHit
    choice: LayoutChoice
    observation: PageChoice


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


def _check_observation(
    observation: PageChoice | PageQuote, binding: OriginalPageImageBinding, request_id: str,
) -> None:
    if (
        type(observation.binding) is not OriginalPageImageBinding
        or replace(observation.binding) != binding
        or type(observation.request_id) is not str or observation.request_id != request_id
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


def _checked_quote(
    observation: PageQuote, binding: OriginalPageImageBinding, request_id: str,
) -> str:
    if (
        type(observation) is not PageQuote
        or type(observation.quote) is not str or not 1 <= len(observation.quote) <= 1024
    ):
        raise ValueError
    _check_observation(observation, binding, request_id)
    quote = observation.quote
    if parse_visual_quote(_json({"quote": quote}).decode("utf-8")) != quote:
        raise ValueError
    return quote


def _checked_projection(
    hit: VisualHit, page: ReviewedPage, request_id: str, blocks: tuple[Block, ...],
    byte_ceiling: int,
) -> tuple[Scope, OriginalPageImageBinding, tuple[Block, ...]]:
    if (
        type(page) is not ReviewedPage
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
    return scope, binding, fresh


def _citation_record(
    scope: Scope, binding: OriginalPageImageBinding, request_id: str, block: Block,
) -> bytes:
    return _json({
        "request_id": request_id,
        "document_id": scope.document_id,
        "document_revision": scope.revision_id,
        "product_version": scope.version,
        "page_number": binding.page_number,
        "image_path": f"/v1/images/{binding.image_ref.image_id}",
        "excerpt": block.text,
        "origin": block.origin,
        "uncertainty": block.uncertainty,
        "source_span": {"block_id": block.block_id, "start": 0, "end": len(block.text),
                        "anchor": block.anchor},
    })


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
        if type(answer) is not ScanLineAnswer:
            raise ValueError
        scope, binding, fresh = _checked_projection(
            answer.hit, page, request_id, blocks, byte_ceiling,
        )
        quote = _checked_quote(answer.observation, binding, request_id)
        block, = (block for block in fresh if block.text == quote)
        if _checked_block(answer.block) != block:
            raise ValueError
        payload = _citation_record(scope, binding, request_id, block)
        if len(payload) <= byte_ceiling:
            return payload
    except Exception:
        pass
    raise ValueError(_FAILURE) from None


def stage_layout_citations(
    answer: ScanLayoutAnswer,
    page: ReviewedPage,
    *,
    request_id: str,
    blocks: tuple[Block, ...],
    layout: PageLayout,
    byte_ceiling: int,
) -> tuple[bytes, ...]:
    """Stage full literal support from the exact layout freshly reread by the caller."""
    try:
        if type(answer) is not ScanLayoutAnswer or type(answer.observation) is not PageChoice:
            raise ValueError
        scope, binding, fresh = _checked_projection(
            answer.hit, page, request_id, blocks, byte_ceiling,
        )
        _check_observation(answer.observation, binding, request_id)
        if page.work.observation_format != _LAYOUT_FORMAT:
            raise ValueError
        choices = layout_choices(layout)
        selected = answer.observation.choice
        if (
            type(selected) is not int or not 1 <= selected <= len(choices)
            or layout.lines != tuple(block.text for block in fresh)
            or layout.unreadable != (fresh[0].uncertainty == _UNCERTAINTY[1])
        ):
            raise ValueError
        encode_choices((answer.choice,))
        choice = choices[selected - 1]
        if answer.choice != choice:
            raise ValueError
        remaining = min(65536, byte_ceiling)
        records = []
        for position in choice.positions:
            record = _citation_record(scope, binding, request_id, fresh[position - 1])
            if len(record) > min(8192, remaining):
                raise ValueError
            remaining -= len(record)
            records.append(record)
        return tuple(records)
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
