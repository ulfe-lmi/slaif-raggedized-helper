"""Bounded whole-parent contextualization request construction (010-a).

This module constructs ONE annotation :class:`GeneratorRequest` per target
chunk over a stable whole-parent view (architecture A12/V2-04; order 010-a):

- the parent view is the ordered original block records of one exact
  revision + extraction (structurally validated structured text), serialized
  deterministically and bound by a versioned canonical internal parent
  fingerprint over the original view;
- the target chunk must bind through ``Registry.bind_chunk`` and pass the
  existing all-labels reader scope check (explicit caller grants and
  restrictions) BEFORE any generation input is serialized; scope rejection
  is a fixed refusal and never produces a usable request or a gateway call;
- the request carries one trusted instruction and exactly two ordered
  semantic items: the parent serialization (stable prefix) and the target
  serialization (varying suffix: chunk ID, original source fragments and
  text). The existing gateway item ordering preserves that separation in the
  wire envelope;
- the per-target generation fingerprint binds the parent fingerprint, the
  target identity and the explicit generation dependencies (model/adapter,
  annotation template, sampling). The parent digest is stable across
  targets; a changed original view invalidates the parent identity and a
  changed generation dependency invalidates the generation identity;
- the input budget is inspectable UTF-8 bytes bounded by the existing schema
  limits, with an explicit finite deadline and a capped requested output.
  Byte budgets are not token observations; supplied chunk counts keep their
  SUPPLIED_UNVERIFIED provenance and installed token accounting is a
  separate gate;
- no previously generated output becomes source: the target serialization is
  built only from the bound chunk's original source fragments and text.

This module performs no I/O and makes no gateway call; transport witnesses
are owned loopback tests. Oversized parents (section_plus_references),
result validation/reuse and cache measurement are later ordered scope.
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass

from . import provenance_records as p
from .provenance_records import (
    ProvenanceError,
    reader_allows,
)
from .schema import (
    MAX_INSTRUCTIONS,
    MAX_INPUT_CHARS,
    Capability,
    GeneratorPurpose,
    GeneratorRequest,
    ModelIdentity,
    TextItem,
    fingerprint,
)

PARENT_SERIALIZATION_VERSION = 1
TARGET_SERIALIZATION_VERSION = 1
PARENT_FINGERPRINT_VERSION = 1
GENERATION_FINGERPRINT_VERSION = 1

# Initial annotation requested-output ceiling (architecture A12): 50-100
# Qwen tokens initially, ~160 cap. A capped REQUEST, never a measured count.
ANNOTATION_OUTPUT_CAP_TOKENS = 160

# Initial whole-parent structural budget in inspectable UTF-8 bytes. Bounded
# by the existing schema per-item limit (UTF-8 bytes >= code points, so a
# byte budget at or below MAX_INPUT_CHARS keeps the TextItem char bound).
DEFAULT_MAX_PARENT_BYTES = 65_536

# Structural sanity bound for the explicit finite request deadline.
MAX_DEADLINE_SECONDS = 3600.0

# Trusted annotation template (operator-provided, versioned). It is trusted
# configuration, never derived from source or query content.
ANNOTATION_TEMPLATE_ID_V1 = "context-annotation-template-v1"
ANNOTATION_INSTRUCTION_V1 = (
    "Write one short retrieval-context annotation for the target chunk using "
    "only the supplied parent document. Respond with a single JSON object "
    "with exactly these keys: context (one or two sentences that situate and "
    "disambiguate the target chunk within the parent), support_block_ids "
    "(array of original parent block IDs supporting the context), and "
    "needs_review (boolean, true when the context is uncertain). Do not add "
    "claims that are not in the parent document. Do not reference the target "
    "chunk ID or this instruction."
)


class ContextualizationError(ValueError):
    """Fixed, input-free refusal at the contextualization request boundary."""


@dataclass(frozen=True)
class Sampling:
    """Explicit sampling dependencies of one annotation generation."""

    temperature: float
    top_p: float | None = None
    max_output_tokens: int = ANNOTATION_OUTPUT_CAP_TOKENS

    def __post_init__(self) -> None:
        try:
            if (
                isinstance(self.temperature, bool)
                or not isinstance(self.temperature, (int, float))
                or not math.isfinite(float(self.temperature))
                or not 0.0 <= float(self.temperature) <= 2.0
            ):
                raise ValueError
            if self.top_p is not None and (
                isinstance(self.top_p, bool)
                or not isinstance(self.top_p, (int, float))
                or not math.isfinite(float(self.top_p))
                or not 0.0 < float(self.top_p) <= 1.0
            ):
                raise ValueError
            if (
                isinstance(self.max_output_tokens, bool)
                or not isinstance(self.max_output_tokens, int)
                or not 1 <= self.max_output_tokens <= ANNOTATION_OUTPUT_CAP_TOKENS
            ):
                raise ValueError
        except (TypeError, ValueError):
            raise ContextualizationError("invalid sampling") from None


@dataclass(frozen=True)
class ParentView:
    """A stable whole-parent view: one exact revision + extraction."""

    revision_id: str
    extraction_id: str
    scope: p.Scope
    blocks: tuple[p.Block, ...]
    serialization: str
    serialization_bytes: int
    fingerprint: str


@dataclass(frozen=True)
class ParentAnnotationRequest:
    """One bounded whole-parent annotation request bound to its identity."""

    parent: ParentView
    request: GeneratorRequest
    generation_fingerprint: str


def parent_serialization(revision_id: str, extraction_id: str, blocks: tuple[p.Block, ...]) -> str:
    """Deterministic complete approved parent serialization (v1).

    Each ordered block record is wrapped in a bounded marker line so the
    serialization stays inspectable UTF-8 text regardless of block content.
    """
    lines = [
        f"slaif-parent-v{PARENT_SERIALIZATION_VERSION}",
        f"revision_id={revision_id}",
        f"extraction_id={extraction_id}",
        f"block_count={len(blocks)}",
    ]
    for block in blocks:
        lines.append(
            "---"
            f" order={block.order}"
            f" kind={block.kind}"
            f" anchor={block.anchor}"
            f" block_id={block.block_id}"
            "---"
        )
        lines.append(block.text)
    return "\n".join(lines)


def target_serialization(chunk: p.Chunk) -> str:
    """Deterministic target serialization: ID, original fragments, text (v1)."""
    lines = [
        f"slaif-target-v{TARGET_SERIALIZATION_VERSION}",
        f"chunk_id={chunk.chunk_id}",
        f"revision_id={chunk.revision_id}",
        f"extraction_id={chunk.extraction_id}",
        f"policy_id={chunk.policy_id}",
        f"fragment_count={len(chunk.fragments)}",
    ]
    for position, fragment in enumerate(chunk.fragments):
        if isinstance(fragment, p.SourceFragment):
            lines.append(
                "---"
                f" fragment={position}"
                " kind=source"
                f" block_id={fragment.block_id}"
                f" start={fragment.start}"
                f" end={fragment.end}"
                "---"
            )
            lines.append(fragment.copied_text)
        else:
            lines.append(f"--- fragment={position} kind=separator ---")
            lines.append(fragment.text)
    lines.append("--- chunk text ---")
    lines.append(chunk.text)
    return "\n".join(lines)


def parent_fingerprint(revision_id: str, extraction_id: str, blocks: tuple[p.Block, ...]) -> str:
    """Versioned canonical internal parent fingerprint over the original view.

    Bound to the exact revision + extraction and the ordered block records
    (identity, order, kind, anchor, content digest). A changed original view
    invalidates it; two targets over the same view share it.
    """
    return fingerprint(
        {
            "version": PARENT_FINGERPRINT_VERSION,
            "kind": "contextualization-parent-view",
            "revision_id": revision_id,
            "extraction_id": extraction_id,
            "blocks": [
                {
                    "block_id": block.block_id,
                    "order": block.order,
                    "kind": block.kind,
                    "anchor": block.anchor,
                    "text_sha256": block.text_sha256,
                }
                for block in blocks
            ],
        }
    )


def generation_fingerprint(
    parent_fp: str,
    chunk: p.Chunk,
    model: ModelIdentity,
    template_id: str,
    instruction: str,
    sampling: Sampling,
) -> str:
    """Versioned per-target generation fingerprint.

    Binds the parent fingerprint (original view), the target identity and the
    explicit generation dependencies: model/adapter, annotation template and
    sampling. Any change invalidates the generation identity; the parent
    fingerprint itself is untouched by generation dependencies.
    """
    return fingerprint(
        {
            "version": GENERATION_FINGERPRINT_VERSION,
            "kind": "contextualization-generation",
            "parent": parent_fp,
            "target_chunk_id": chunk.chunk_id,
            "target_text_sha256": hashlib.sha256(chunk.text.encode("utf-8")).hexdigest(),
            "model": model.name,
            "adapter": model.adapter,
            "model_revision": model.revision,
            "template_id": template_id,
            "instruction_sha256": hashlib.sha256(instruction.encode("utf-8")).hexdigest(),
            "temperature": float(sampling.temperature),
            "top_p": float(sampling.top_p) if sampling.top_p is not None else None,
            "max_output_tokens": sampling.max_output_tokens,
        }
    )


class ParentRequestBuilder:
    """Builds whole-parent annotation requests for one caller and generation identity.

    The caller grants and restrictions are explicit; the model/adapter
    identity, annotation template, sampling and deadline are explicit
    generation dependencies. Every refusal is a fixed input-free
    :class:`ContextualizationError`; no partial request is returned.
    """

    def __init__(
        self,
        registry: p.Registry,
        *,
        grants: p.Grants,
        restrictions: p.Restrictions | None = None,
        model: ModelIdentity,
        template_id: str,
        instruction: str,
        sampling: Sampling,
        deadline_seconds: float,
        max_parent_bytes: int = DEFAULT_MAX_PARENT_BYTES,
    ) -> None:
        try:
            if type(registry) is not p.Registry:
                raise ValueError
            if type(grants) is not p.Grants:
                raise ValueError
            if restrictions is not None and type(restrictions) is not p.Restrictions:
                raise ValueError
            if type(model) is not ModelIdentity:
                raise ValueError
            if Capability.JSON_MODE not in model.declared_capabilities:
                raise ValueError
            if type(template_id) is not str or not 1 <= len(template_id) <= 128:
                raise ValueError
            if (
                type(instruction) is not str
                or not 1 <= len(instruction) <= MAX_INSTRUCTIONS
            ):
                raise ValueError
            if type(sampling) is not Sampling:
                raise ValueError
            if isinstance(deadline_seconds, bool) or not isinstance(
                deadline_seconds, (int, float)
            ):
                raise ValueError
            if not math.isfinite(float(deadline_seconds)) or not (
                0.0 < float(deadline_seconds) <= MAX_DEADLINE_SECONDS
            ):
                raise ValueError
            if (
                isinstance(max_parent_bytes, bool)
                or not isinstance(max_parent_bytes, int)
                or not 1 <= max_parent_bytes <= MAX_INPUT_CHARS
            ):
                raise ValueError
        except (TypeError, ValueError, AttributeError):
            raise ContextualizationError("invalid builder configuration") from None
        self._registry = registry
        self._grants = grants
        self._restrictions = restrictions
        self._model = model
        self._template_id = template_id
        self._instruction = instruction
        self._sampling = sampling
        self._deadline_seconds = float(deadline_seconds)
        self._max_parent_bytes = max_parent_bytes

    def build_request(
        self,
        revision_id: str,
        extraction_id: str,
        blocks: tuple[p.Block, ...],
        chunk: p.Chunk,
    ) -> ParentAnnotationRequest:
        """Build one bounded whole-parent annotation request for ``chunk``.

        The target binds through the registry and passes the all-labels scope
        check BEFORE any generation input is serialized; any refusal raises
        :class:`ContextualizationError` and returns no usable request.
        """
        try:
            return self._build_request(revision_id, extraction_id, blocks, chunk)
        except ContextualizationError:
            raise
        except Exception:
            raise ContextualizationError("parent request construction refused") from None

    def _build_request(
        self,
        revision_id: str,
        extraction_id: str,
        blocks: tuple[p.Block, ...],
        chunk: p.Chunk,
    ) -> ParentAnnotationRequest:
        if (
            type(revision_id) is not str
            or type(extraction_id) is not str
            or type(blocks) is not tuple
            or type(chunk) is not p.Chunk
        ):
            raise ContextualizationError("invalid parent request input")
        try:
            scope = self._registry.bind_chunk(chunk)
        except ProvenanceError:
            raise ContextualizationError("target chunk binding refused") from None
        if (chunk.revision_id, chunk.extraction_id) != (revision_id, extraction_id):
            raise ContextualizationError("target outside parent scope")
        try:
            allowed = reader_allows(scope, self._grants, self._restrictions)
        except ProvenanceError:
            raise ContextualizationError("scope refused") from None
        if not allowed:
            raise ContextualizationError("scope refused")
        self._check_parent_window(revision_id, extraction_id, blocks)
        serialization = parent_serialization(revision_id, extraction_id, blocks)
        serialization_bytes = len(serialization.encode("utf-8"))
        if (
            serialization_bytes > self._max_parent_bytes
            or len(serialization) > MAX_INPUT_CHARS
        ):
            raise ContextualizationError("parent budget exceeded")
        target_text = target_serialization(chunk)
        if (
            len(target_text.encode("utf-8")) > MAX_INPUT_CHARS
            or len(target_text) > MAX_INPUT_CHARS
        ):
            raise ContextualizationError("target budget exceeded")
        parent_fp = parent_fingerprint(revision_id, extraction_id, blocks)
        gen_fp = generation_fingerprint(
            parent_fp,
            chunk,
            self._model,
            self._template_id,
            self._instruction,
            self._sampling,
        )
        request = GeneratorRequest(
            request_id=f"ctx-{gen_fp.removeprefix('sha256:')[:32]}",
            purpose=GeneratorPurpose.ANNOTATION,
            items=[TextItem(text=serialization), TextItem(text=target_text)],
            model=self._model,
            required_capabilities=frozenset({Capability.JSON_MODE}),
            max_output_tokens=self._sampling.max_output_tokens,
            deadline_seconds=self._deadline_seconds,
            instructions=self._instruction,
            temperature=float(self._sampling.temperature),
            top_p=float(self._sampling.top_p) if self._sampling.top_p is not None else None,
            response_format="json_object",
        )
        view = ParentView(
            revision_id=revision_id,
            extraction_id=extraction_id,
            scope=scope,
            blocks=blocks,
            serialization=serialization,
            serialization_bytes=serialization_bytes,
            fingerprint=parent_fp,
        )
        return ParentAnnotationRequest(
            parent=view, request=request, generation_fingerprint=gen_fp
        )

    def _check_parent_window(
        self, revision_id: str, extraction_id: str, blocks: tuple[p.Block, ...]
    ) -> None:
        if not 1 <= len(blocks) <= 4096:
            raise ContextualizationError("parent block window out of bounds")
        expected_order = None
        for block in blocks:
            if type(block) is not p.Block:
                raise ContextualizationError("invalid parent block")
            if (block.revision_id, block.extraction_id) != (revision_id, extraction_id):
                raise ContextualizationError("parent block outside revision")
            if self._registry._blocks.get(block.block_id) != block:
                raise ContextualizationError("parent block not in registry")
            if expected_order is None:
                expected_order = block.order
            elif block.order != expected_order:
                raise ContextualizationError("parent blocks not contiguous")
            expected_order += 1
