"""Bounded whole-parent contextualization request construction (010-a/010-b).

This module constructs ONE annotation :class:`GeneratorRequest` per target
chunk over a stable whole-parent view (architecture A12/V2-04; orders
010-a/010-b):

- the parent view is the ordered original block records of one exact
  revision + extraction (structurally validated structured text) and MUST
  be the complete verified registry selection for the target's exact
  revision + extraction (the complete approved extraction). The builder
  compares the supplied ordered view against that complete selection
  reusing the registry's exact revision/extraction identity semantics
  before constructing any usable parent input: a contiguous subset —
  including one that omits a target original or one that contains the
  target but omits another original block — is refused. The complete view
  includes every target fragment; same-revision blocks from other
  extractions are not part of the selection and remain ineligible. The
  view is serialized deterministically and bound by a versioned canonical
  internal parent fingerprint over the original view;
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
- the input budget is the EXACT UTF-8 byte count of the complete parent
  serialization, checked against ``max_parent_bytes`` (bounded by the
  existing schema limits) with an explicit finite deadline and a capped
  requested output. The serialization is built incrementally so that
  materialization work and memory are bounded to the configured cap plus
  one individually bounded original block and its marker: a byte over the
  cap is rejected, and the exact authorized successful view keeps the
  stable serialization unchanged. Byte budgets are not token
  observations; supplied chunk counts keep their SUPPLIED_UNVERIFIED
  provenance and installed token accounting is a separate gate;
- no previously generated output becomes source: the target serialization is
  built only from the bound chunk's original source fragments and text.

This module performs no I/O and makes no gateway call; transport witnesses
are owned loopback tests. The adaptive entry (order
PAR-010-SECTION-REQUEST-A) selects the section_plus_references view only
for an actual whole-parent structural overflow of an otherwise valid
complete original; result validation/reuse and cache measurement are
separate ordered scope.
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from hmac import compare_digest
from typing import TYPE_CHECKING, Literal

from . import provenance_records as p
from .context_order_labels import ANNOTATION_INSTRUCTION_V2, ANNOTATION_TEMPLATE_ID_V2
from .provenance_records import (
    ProvenanceError,
    catalog,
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
from .source_admission import Revision

if TYPE_CHECKING:  # typing only: both modules import this one at runtime
    from .context_bundle_inputs import NativePageBinding
    from .context_navigation import (
        HeadingContent,
        SectionNavigation,
        SectionReference,
        TitleProvenance,
    )
    from .context_sections import SectionSelection

PARENT_SERIALIZATION_VERSION = 1
TARGET_SERIALIZATION_VERSION = 1
PARENT_FINGERPRINT_VERSION = 1
GENERATION_FINGERPRINT_VERSION = 1
SECTION_SERIALIZATION_VERSION = 1
SECTION_VIEW_FINGERPRINT_VERSION = 1
SECTION_GENERATION_FINGERPRINT_VERSION = 1

#: The explicit section request mode: the selected coherent section plus
#: the deduplicated explicitly referenced original bodies.
SECTION_MODE = "section_plus_references"

# Initial annotation requested-output ceiling (architecture A12): 50-100
# Qwen tokens initially, ~160 cap. A capped REQUEST, never a measured count.
ANNOTATION_OUTPUT_CAP_TOKENS = 160

# Initial whole-parent structural budget in inspectable UTF-8 bytes. Bounded
# by the existing schema per-item limit (UTF-8 bytes >= code points, so a
# byte budget at or below MAX_INPUT_CHARS keeps the TextItem char bound).
DEFAULT_MAX_PARENT_BYTES = 65_536

#: Initial structural section envelope in inspectable UTF-8 bytes for the
#: admitted section_plus_references serialization (order
#: PAR-010-SECTION-REQUEST-A), bounded by the existing schema per-item
#: limit exactly as the whole-parent budget is.
DEFAULT_MAX_SECTION_BYTES = 32_768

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


@dataclass(frozen=True)
class SectionView:
    """A stable section_plus_references view: one exact revision + extraction.

    ``selection`` is the real, unchanged
    :class:`~slaif_raggedized_helper.context_sections.SectionSelection` and
    ``title``, ``contents``, ``references`` and ``destination_bodies`` are
    the verified navigation records of the same admitted original
    (:mod:`slaif_raggedized_helper.context_navigation`).  ``serialization``
    is the exact admitted section serialization (the distinct section mode
    line, the exact original title provenance, the heading hierarchy, the
    extracted contents, the ordered selected section and the deduplicated
    referenced bodies), and ``fingerprint`` is the versioned identity
    binding the navigation identity and the exact admitted serialization.
    """

    revision_id: str
    extraction_id: str
    scope: p.Scope
    selection: SectionSelection
    title: TitleProvenance
    contents: tuple[HeadingContent, ...]
    references: tuple[SectionReference, ...]
    destination_bodies: tuple[p.Block, ...]
    serialization: str
    serialization_bytes: int
    fingerprint: str


@dataclass(frozen=True)
class SectionAnnotationRequest:
    """One bounded section_plus_references annotation request.

    The first request item is the stable admitted section serialization
    (the distinct section mode and its exact admitted bytes); the second is
    the repeated target serialization (chunk ID, original source fragments
    and text), kept separate exactly as in the whole-parent entry.
    """

    section: SectionView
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


def bounded_parent_serialization(
    revision_id: str, extraction_id: str, blocks: tuple[p.Block, ...], max_bytes: int
) -> tuple[str, int]:
    """Build the complete v1 serialization with a bounded materialization.

    Returns ``(serialization, exact UTF-8 byte count)`` when the complete
    serialization fits ``max_bytes``; the returned text is byte-identical
    to :func:`parent_serialization` for the same ordered view. If the exact
    running byte count goes over ``max_bytes``, raises
    :class:`ContextualizationError` ("parent budget exceeded") after
    materializing at most the configured cap plus one individually bounded
    original block and its marker.
    """
    lines = [
        f"slaif-parent-v{PARENT_SERIALIZATION_VERSION}",
        f"revision_id={revision_id}",
        f"extraction_id={extraction_id}",
        f"block_count={len(blocks)}",
    ]
    byte_sum = 0
    for line in lines:
        byte_sum += len(line.encode("utf-8"))
    for block in blocks:
        marker = (
            "---"
            f" order={block.order}"
            f" kind={block.kind}"
            f" anchor={block.anchor}"
            f" block_id={block.block_id}"
            "---"
        )
        for line in (marker, block.text):
            byte_sum += len(line.encode("utf-8"))
            lines.append(line)
            if byte_sum + len(lines) - 1 > max_bytes:
                raise ContextualizationError("parent budget exceeded")
    serialization = "\n".join(lines)
    return serialization, byte_sum + len(lines) - 1


def _block_marker(block: p.Block) -> str:
    """The exact original block marker line (the whole-parent idiom)."""
    return (
        "---"
        f" order={block.order}"
        f" kind={block.kind}"
        f" anchor={block.anchor}"
        f" block_id={block.block_id}"
        "---"
    )


def _section_heading_level(text: str) -> int:
    """Bounded original heading level (the selector's exact semantics)."""
    from slaif_raggedized_helper.context_sections import HEADING_LINE_RE

    match = HEADING_LINE_RE.match(text)
    return len(match.group(1)) if match else 1


def _section_hierarchy(selection: "SectionSelection") -> tuple[p.Block, ...]:
    """The exact ordered heading hierarchy of the selected section.

    The verified ancestor heading records (outermost first) plus the
    opening heading itself; the ancestor chain alone for a pre-heading
    leading run.
    """
    if selection.opening_block is None:
        return selection.ancestors
    return selection.ancestors + (selection.opening_block,)


def _section_lines(navigation: "SectionNavigation"):
    """Yield the exact admitted section serialization lines in order (v1).

    The distinct section mode, the exact original title provenance, the
    heading hierarchy, the extracted contents, the ordered selected
    section and the deduplicated referenced bodies, each with exact
    original text.
    """
    yield f"slaif-section-v{SECTION_SERIALIZATION_VERSION}"
    yield f"mode={SECTION_MODE}"
    yield f"revision_id={navigation.revision_id}"
    yield f"extraction_id={navigation.extraction_id}"
    yield f"title_kind={navigation.title.kind}"
    if navigation.title.kind == "source_title":
        yield f"title={navigation.title.title}"
    elif navigation.title.kind == "source_heading":
        yield f"title_block_id={navigation.title.block_id}"
        yield f"title_block_order={navigation.title.block_order}"
        yield f"title_block_sha256={navigation.title.block_text_sha256}"
    hierarchy = _section_hierarchy(navigation.selection)
    yield f"heading_hierarchy_count={len(hierarchy)}"
    for block in hierarchy:
        yield (
            "---"
            f"hierarchy order={block.order}"
            " kind=heading"
            f" anchor={block.anchor}"
            f" block_id={block.block_id}"
            f" level={_section_heading_level(block.text)}"
            "---"
        )
        yield block.text
    yield f"contents_count={len(navigation.contents)}"
    for record in navigation.contents:
        yield (
            "---"
            f"contents order={record.order}"
            f" block_id={record.block_id}"
            f" level={record.level}"
            "---"
        )
        yield record.text
    yield f"selected_block_count={len(navigation.selection.selected)}"
    for block in navigation.selection.selected:
        yield _block_marker(block)
        yield block.text
    yield f"referenced_block_count={len(navigation.destination_bodies)}"
    for block in navigation.destination_bodies:
        yield _block_marker(block)
        yield block.text


def section_serialization(navigation: "SectionNavigation") -> str:
    """Deterministic exact admitted section serialization (v1).

    States the distinct ``section_plus_references`` mode, the exact
    original title provenance, the heading hierarchy (ancestors plus the
    opening heading), the extracted contents (the ordered original heading
    records), the ordered selected section and the deduplicated
    explicitly referenced original bodies, each with exact original text.
    """
    return "\n".join(_section_lines(navigation))


def bounded_section_serialization(
    navigation: "SectionNavigation", max_bytes: int
) -> tuple[str, int]:
    """Build the exact admitted v1 serialization with a bounded materialization.

    Returns ``(serialization, exact UTF-8 byte count)`` when the complete
    admitted serialization fits ``max_bytes``; the returned text is
    byte-identical to :func:`section_serialization` for the same
    navigation. If the exact running byte count goes over ``max_bytes``,
    raises :class:`ContextualizationError` ("section budget exceeded")
    without trimming: a byte over the envelope is refused, and the exact
    authorized successful view keeps the stable serialization unchanged.
    """
    lines = []
    byte_sum = 0
    for line in _section_lines(navigation):
        byte_sum += len(line.encode("utf-8"))
        lines.append(line)
        if byte_sum + len(lines) - 1 > max_bytes:
            raise ContextualizationError("section budget exceeded")
    serialization = "\n".join(lines)
    return serialization, byte_sum + len(lines) - 1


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


def section_view_fingerprint(
    navigation: "SectionNavigation", serialization: str
) -> str:
    """Versioned canonical internal section view fingerprint.

    Binds the exact section mode, the approved original identity and scope
    (revision + extraction and the admitted scope record) and the exact
    stable prefix material (the exact admitted serialization bytes).  It
    deliberately excludes the target identity: distinct chunks in the same
    actual section have byte-identical admitted prefixes and share the
    view identity, while the target identity stays in the per-target
    section generation fingerprint.  A changed admitted original or a
    changed section envelope invalidates the view identity.
    """
    return fingerprint(
        {
            "version": SECTION_VIEW_FINGERPRINT_VERSION,
            "kind": "contextualization-section-view",
            "mode": SECTION_MODE,
            "revision_id": navigation.revision_id,
            "extraction_id": navigation.extraction_id,
            "scope": {
                "document_id": navigation.scope.document_id,
                "revision_id": navigation.scope.revision_id,
                "corpus": navigation.scope.corpus,
                "version": navigation.scope.version,
                "labels": list(navigation.scope.labels),
                "processing_approved": navigation.scope.processing_approved,
                "redistribution_rights": navigation.scope.redistribution_rights,
            },
            "serialization_sha256": hashlib.sha256(
                serialization.encode("utf-8")
            ).hexdigest(),
        }
    )


def section_generation_fingerprint(
    section_fp: str,
    chunk: p.Chunk,
    model: ModelIdentity,
    template_id: str,
    instruction: str,
    sampling: Sampling,
) -> str:
    """Versioned per-target section generation fingerprint.

    Binds the distinct section mode (through the section view identity and
    the distinct kind) and the exact admitted serialization (inside the
    section view identity), the target identity and the explicit generation
    dependencies: model/adapter, annotation template and sampling.  It is
    distinct from the whole-parent generation identity for the same target
    and the same dependencies.
    """
    return fingerprint(
        {
            "version": SECTION_GENERATION_FINGERPRINT_VERSION,
            "kind": "contextualization-generation-section",
            "section": section_fp,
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


def annotation_reasoning_effort(
    template_id: str, instruction: str | None, adapter: str, *, whole_parent: bool
) -> Literal["none"] | None:
    """Bind the reserved template pair to its supported request mode."""
    if template_id != ANNOTATION_TEMPLATE_ID_V2 and instruction != ANNOTATION_INSTRUCTION_V2:
        return None
    if (
        template_id != ANNOTATION_TEMPLATE_ID_V2
        or instruction != ANNOTATION_INSTRUCTION_V2
        or adapter != "gateway-responses"
        or not whole_parent
    ):
        raise ValueError("invalid V2 annotation template configuration")
    return "none"


class ParentRequestBuilder:
    """Builds whole-parent annotation requests for one caller and generation identity.

    The caller grants and restrictions are explicit; the model/adapter
    identity, annotation template, sampling and deadline are explicit
    generation dependencies. Every refusal is a fixed input-free
    :class:`ContextualizationError`; no partial request is returned.
    Trusted command reconstruction can bind a verified native PDF for
    whole-parent admission and result validation.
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
        max_section_bytes: int = DEFAULT_MAX_SECTION_BYTES,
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
            reasoning_effort = annotation_reasoning_effort(
                template_id, instruction, model.adapter, whole_parent=True
            )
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
            if (
                isinstance(max_section_bytes, bool)
                or not isinstance(max_section_bytes, int)
                or not 1 <= max_section_bytes <= MAX_INPUT_CHARS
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
        self._reasoning_effort = reasoning_effort
        self._sampling = sampling
        self._deadline_seconds = float(deadline_seconds)
        self._max_parent_bytes = max_parent_bytes
        self._max_section_bytes = max_section_bytes
        self._native_page: NativePageBinding | None = None

    def _matches_native_page(
        self, original: Revision, blocks: tuple[p.Block, ...], target: p.Chunk
    ) -> bool:
        """Check the verified native-page handoff before whole-parent reconstruction.

        The stored pin covers the bundle, revision, original byte digest and
        extraction. The binding also fixes the complete ordered blocks and
        selected target. The regular whole-parent builder rechecks registry
        completeness, target binding, current grants and budget.
        """
        binding = self._native_page
        if binding is None:
            return False
        # The PDF loader has producer dependencies. Import its pin contract
        # only for a builder carrying an explicit verified handoff.
        from .context_bundle_inputs import _BUNDLE_ID, NativePageBinding, _native_page_digest

        try:
            if (
                type(binding) is not NativePageBinding
                or type(binding.bundle_id) is not str
                or _BUNDLE_ID.fullmatch(binding.bundle_id) is None
                or type(binding.native_page_sha256) is not str
                or _BUNDLE_ID.fullmatch(binding.native_page_sha256) is None
                or type(binding.revision) is not Revision
                or binding.revision != original
                or type(binding.dependency) is not p.Dependency
                or (binding.dependency.revision_id, binding.dependency.extraction_id)
                != (target.revision_id, target.extraction_id)
                or binding.dependency
                != self._registry._dependencies.get((target.revision_id, target.extraction_id))
                or original.revision_id != target.revision_id
                or type(binding.blocks) is not tuple
                or binding.blocks != blocks
                or type(binding.target) is not p.Chunk
                or binding.target != target
            ):
                return False
            (scope,) = catalog((original,))
            source = original.source
            return (
                source.media_type == "application/pdf"
                and bool((source.title or "").strip())
                and bool((source.version or "").strip())
                and scope == self._registry._scopes.get(original.revision_id)
                and compare_digest(
                    binding.native_page_sha256, _native_page_digest(binding.bundle_id, binding)
                )
            )
        except (ValueError, TypeError, AttributeError):
            return False

    def build_request(
        self,
        revision_id: str,
        extraction_id: str,
        blocks: tuple[p.Block, ...],
        chunk: p.Chunk,
    ) -> ParentAnnotationRequest:
        """Build one bounded whole-parent annotation request for ``chunk``.

        The target binds through the registry and passes the all-labels scope
        check, and the supplied ordered view must equal the complete
        verified registry selection for the target's exact revision and
        extraction, BEFORE any generation input is serialized; any refusal
        raises :class:`ContextualizationError` and returns no usable
        request.
        """
        try:
            return self._build_request(revision_id, extraction_id, blocks, chunk)
        except ContextualizationError:
            raise
        except Exception:
            raise ContextualizationError("parent request construction refused") from None

    def build_adapted_request(
        self,
        original: Revision,
        revision_id: str,
        extraction_id: str,
        blocks: tuple[p.Block, ...],
        chunk: p.Chunk,
    ) -> ParentAnnotationRequest | SectionAnnotationRequest:
        """Build one bounded annotation request, adapting to an actual overflow.

        Order PAR-010-SECTION-REQUEST-A. The actual configured builder
        validates the original identity, the target binding, the access
        boundary and the complete registered sequence BEFORE choosing a
        smaller view. The whole-parent case stays byte-identical to the
        legacy entry: when the exact whole-parent serialization fits the
        whole-parent structural budget, the returned
        :class:`ParentAnnotationRequest` is the legacy construction itself.
        Only the actual whole-parent structural overflow selects the
        section_plus_references path: the actual unchanged navigator runs
        on the exact admitted original, an unresolved or ambiguous
        supported reference prevents admission, and the exact admitted
        section serialization must fit the explicit structural section
        envelope (any overflow refuses without trimming).

        Unsupported input, an omitted block, a mismatched source, a denied
        scope or a foreign extraction cannot select the smaller view: they
        are refused before the selection with the fixed input-free reasons.
        Unsupported source media refuses before any adaptation is
        requested (the established structured-text scope), exactly as the
        receiving validator's media guard does. The section mode requires
        an actual smaller admitted original fact view: the selected
        section plus the referenced bodies must count fewer original
        blocks than the complete registered sequence.
        No previously generated annotation becomes input.
        """
        try:
            if (
                type(revision_id) is not str
                or type(extraction_id) is not str
                or type(blocks) is not tuple
                or type(chunk) is not p.Chunk
            ):
                raise ContextualizationError("invalid parent request input")
            if type(original) is not Revision:
                raise ContextualizationError("original revision refused")
            if (
                original.source.media_type not in ("text/plain", "text/markdown")
                or original.source.processing_approved is not True
            ):
                raise ContextualizationError("scope refused")
            try:
                (admitted_scope,) = catalog((original,))
            except ProvenanceError:
                raise ContextualizationError("original revision refused") from None
            try:
                bound_scope = self._registry.bind_chunk(chunk)
            except ProvenanceError:
                raise ContextualizationError("target chunk binding refused") from None
            if (
                original.revision_id != revision_id
                or admitted_scope != bound_scope
            ):
                raise ContextualizationError("original revision mismatch")
            try:
                return self._build_request(revision_id, extraction_id, blocks, chunk)
            except ContextualizationError as exc:
                if self._reasoning_effort is not None or str(exc) != "parent budget exceeded":
                    raise
                return self._build_section_request(
                    original, revision_id, extraction_id, blocks, chunk
                )
        except ContextualizationError:
            raise
        except Exception:
            raise ContextualizationError(
                "context request construction refused"
            ) from None

    def _build_section_request(
        self,
        original: Revision,
        revision_id: str,
        extraction_id: str,
        blocks: tuple[p.Block, ...],
        chunk: p.Chunk,
    ) -> SectionAnnotationRequest:
        """The section_plus_references path after an actual overflow.

        Reached only when every whole-parent gate passed and the exact
        whole-parent structural budget was exceeded. The actual unchanged
        navigator runs on the exact admitted original (exact complete
        sequence, binding, scope, coherent section, verified title
        provenance, contents, references and destination bodies); an
        unresolved or ambiguous supported reference prevents admission;
        the admitted fact view (selected section plus referenced bodies)
        must be an actual smaller original view; and the exact admitted
        serialization must fit the explicit structural section envelope.
        """
        from slaif_raggedized_helper.context_navigation import navigate_section

        navigation = navigate_section(
            original,
            self._registry,
            blocks,
            chunk,
            self._grants,
            self._restrictions,
        )
        if navigation.refusals:
            raise ContextualizationError("section reference unresolved")
        # An actual smaller admitted original fact view is required: the
        # selected section plus the deduplicated referenced bodies must
        # count fewer original blocks than the complete registered
        # sequence.  A no-sections original (one coherent run selecting
        # every block) has no smaller section and cannot enter the mode.
        fact_view = {block.block_id for block in navigation.selection.selected}
        fact_view.update(
            block.block_id for block in navigation.destination_bodies
        )
        if len(fact_view) >= len(blocks):
            raise ContextualizationError("section view not smaller")
        serialization, serialization_bytes = bounded_section_serialization(
            navigation, self._max_section_bytes
        )
        if len(serialization) > MAX_INPUT_CHARS:
            raise ContextualizationError("section budget exceeded")
        target_text = target_serialization(chunk)
        if (
            len(target_text.encode("utf-8")) > MAX_INPUT_CHARS
            or len(target_text) > MAX_INPUT_CHARS
        ):
            raise ContextualizationError("target budget exceeded")
        view_fp = section_view_fingerprint(navigation, serialization)
        gen_fp = section_generation_fingerprint(
            view_fp,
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
            top_p=(
                float(self._sampling.top_p) if self._sampling.top_p is not None else None
            ),
            response_format="json_object",
        )
        view = SectionView(
            revision_id=navigation.revision_id,
            extraction_id=navigation.extraction_id,
            scope=navigation.scope,
            selection=navigation.selection,
            title=navigation.title,
            contents=navigation.contents,
            references=navigation.references,
            destination_bodies=navigation.destination_bodies,
            serialization=serialization,
            serialization_bytes=serialization_bytes,
            fingerprint=view_fp,
        )
        return SectionAnnotationRequest(
            section=view, request=request, generation_fingerprint=gen_fp
        )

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
        self._check_complete_parent_view(revision_id, extraction_id, blocks)
        serialization, serialization_bytes = bounded_parent_serialization(
            revision_id, extraction_id, blocks, self._max_parent_bytes
        )
        if len(serialization) > MAX_INPUT_CHARS:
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
            **({"reasoning_effort": self._reasoning_effort} if self._reasoning_effort else {}),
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

    def _check_complete_parent_view(
        self, revision_id: str, extraction_id: str, blocks: tuple[p.Block, ...]
    ) -> None:
        """Require the complete approved extraction at the whole-parent entry.

        The registry's exact revision/extraction identity selects every
        verified block of the target's exact revision + extraction (the
        complete verified registry selection). The supplied ordered view
        must equal that complete selection: every block present in the
        registry order, each record registry-identical. A contiguous subset
        is refused — including one that omits a target original and one
        that contains the target but omits another original block. Because
        ``bind_chunk`` already verified every target fragment against the
        same exact revision/extraction blocks, the complete view includes
        every target fragment. Same-revision blocks from other extractions
        are not in the selection and remain ineligible.
        """
        if not 1 <= len(blocks) <= 4096:
            raise ContextualizationError("parent block window out of bounds")
        selected = sorted(
            (
                block
                for block in self._registry._blocks.values()
                if (block.revision_id, block.extraction_id)
                == (revision_id, extraction_id)
            ),
            key=lambda block: block.order,
        )
        if len(blocks) != len(selected):
            raise ContextualizationError("parent view incomplete")
        for supplied, expected in zip(blocks, selected):
            if type(supplied) is not p.Block or supplied != expected:
                raise ContextualizationError("parent view incomplete")
