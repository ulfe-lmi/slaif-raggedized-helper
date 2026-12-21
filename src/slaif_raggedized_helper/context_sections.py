"""Deterministic original section selection for long parents.

Order PAR-010-SECTION-SELECTION-A: the first deterministic original
section-selection operation for the contextualization path.  Given the
trusted complete original block sequence, the exact Registry and a
bound target, :func:`select_section` verifies the exact ordered
complete revision and extraction (the same established scope and exact
fragment binding as the whole-parent entry), derives the canonical
original heading hierarchy from the verified rows with the same bounded
heading-level semantics as the existing structured bundle, and selects
the one coherent section containing every original source fragment of
the target.

    The selection preserves the registering original heading, its
    ancestors and the coherent original block order, and exposes original
    bytes only: no generated rows, no serialization, no rendered token
    observation and no dispatch.  The ancestor heading records are
    derived with actual heading levels (a skipped level does not retain
    a peer), while the claimed target heading path comparison keeps the
    existing bundle depth-indexed path semantics.  The approved
    whole-parent entry (:mod:`slaif_raggedized_helper.context_generation`)
    remains the only dispatched annotation path in this slice.  The
    missing TOC/reference extraction seam is retained explicitly:
    headings are the original ``kind='heading'`` block records only, and
    no table-of-contents or reference rows are invented.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from slaif_raggedized_helper.context_generation import ContextualizationError
from slaif_raggedized_helper.provenance_records import (
    Block,
    Chunk,
    Grants,
    ProvenanceError,
    Registry,
    Restrictions,
    Scope,
    SourceFragment,
    reader_allows,
)
from slaif_raggedized_helper.schema import fingerprint

SELECTION_SCHEMA_VERSION = 1

#: The exact bounded heading-level semantics of the existing structured
#: bundle (ingestion heading stack): up to three leading spaces, one to
#: six hashes followed by a space or tab; a heading block whose text
#: does not match falls back to level 1.
HEADING_LINE_RE = re.compile(r"^ {0,3}(#{1,6})[ \t]")

#: The complete approved extraction window bound (same as the
#: whole-parent entry).
MAX_SEQUENCE_BLOCKS = 4096


def _heading_level(text: str) -> int:
    """Bounded original heading level (structured bundle semantics)."""
    match = HEADING_LINE_RE.match(text)
    return len(match.group(1)) if match else 1


@dataclass(frozen=True)
class SectionSelection:
    """One deterministic original section selection bound to its identity.

    ``selected`` is the exact ordered original block record run of the
    chosen section: it starts with the nearest containing original
    heading (``opening_block``) when the section is heading-opened,
    retains every preceding original block within that section, and
    ends before the next original heading at the same or shallower
    level.  For a pre-heading original prefix (no containing heading),
    ``opening_block`` is ``None`` and the run starts at the first block
    and ends before the first original heading.  ``ancestors`` are the
    exact original ancestor heading records of the opening heading in
    order (outermost first), derived with actual heading levels so a
    skipped level never retains a peer: the enclosing chain excluding
    the opening heading itself, and empty for a leading run.
    ``selection_fingerprint`` is the versioned canonical digest binding
    the selection identity, the target chunk identity and the exact
    content/anchor records of every selected and ancestor block.
    ``scope`` is the admitted scope from the exact registry fragment
    binding.
    """

    revision_id: str
    extraction_id: str
    scope: Scope
    opening_block: Block | None
    ancestors: tuple[Block, ...]
    selected: tuple[Block, ...]
    selection_fingerprint: str


def select_section(
    registry: Registry,
    blocks: tuple[Block, ...],
    target: Chunk,
    grants: Grants,
    restrictions: Restrictions | None = None,
) -> SectionSelection:
    """Select the one original section containing every target fragment.

    All refusals are fixed, input-free
    :class:`~slaif_raggedized_helper.context_generation.ContextualizationError`
    reasons.  The operation performs no dispatch and no generation
    input construction.
    """
    # 0. The typed public seam: malformed nominal shapes fail with the
    #    existing fixed refusals before any access.
    if type(registry) is not Registry or type(blocks) is not tuple:
        raise ContextualizationError("section sequence out of bounds")
    if not 1 <= len(blocks) <= MAX_SEQUENCE_BLOCKS:
        raise ContextualizationError("section sequence out of bounds")
    if type(target) is not Chunk:
        raise ContextualizationError("target chunk binding refused")
    if type(grants) is not Grants or (
        restrictions is not None and type(restrictions) is not Restrictions
    ):
        raise ContextualizationError("scope refused")

    # 1. The trusted complete original block sequence must be the exact
    #    ordered complete revision + extraction of the bound target:
    #    every verified registry block of that exact key, in registry
    #    order, each record registry-identical.  Incomplete or reordered
    #    supplied sequences are refused, and a different extraction of
    #    the same revision cannot enter the sequence.
    key = (target.revision_id, target.extraction_id)
    complete = sorted(
        (
            block
            for block in registry._blocks.values()
            if (block.revision_id, block.extraction_id) == key
        ),
        key=lambda block: block.order,
    )
    if len(blocks) != len(complete):
        raise ContextualizationError("section sequence incomplete")
    for supplied, expected in zip(blocks, complete):
        if type(supplied) is not Block or supplied != expected:
            raise ContextualizationError("section sequence incomplete")

    # 2. Established scope and exact fragment binding (registry
    #    validation), then the all-labels reader authorization.
    try:
        scope = registry.bind_chunk(target)
    except ProvenanceError:
        raise ContextualizationError("target chunk binding refused") from None
    try:
        allowed = reader_allows(scope, grants, restrictions)
    except ProvenanceError:
        raise ContextualizationError("scope refused") from None
    if not allowed:
        raise ContextualizationError("scope refused")

    fragment_positions: list[int] = []
    positions = {block.block_id: i for i, block in enumerate(blocks)}
    for fragment in target.fragments:
        if not isinstance(fragment, SourceFragment):
            continue
        block = registry._blocks.get(fragment.block_id)
        if block is None or (block.revision_id, block.extraction_id) != key:
            raise ContextualizationError("target chunk binding refused")
        fragment_positions.append(positions[fragment.block_id])
    if not fragment_positions:
        raise ContextualizationError("target has no source fragment")

    # 3. Canonical original heading hierarchy from the verified rows,
    #    with the same bounded heading-level semantics as the existing
    #    structured bundle.  Two derived views: ``paths`` keeps the
    #    existing bundle depth-indexed stack semantics (custody/legacy
    #    compatibility for the claimed target heading path), while the
    #    ancestor records use actual levels (a heading pops every
    #    same-or-shallower heading, so a skipped level never retains a
    #    peer).
    bundle_stack: list[tuple[str, Block]] = []
    level_stack: list[tuple[int, Block]] = []
    paths: dict[str, tuple[str, ...]] = {}
    ancestor_chains: dict[str, tuple[Block, ...]] = {}
    heading_indices: list[int] = []
    for index, block in enumerate(blocks):
        if block.kind == "heading":
            level = _heading_level(block.text)
            del bundle_stack[level - 1 :]
            while level_stack and level_stack[-1][0] >= level:
                level_stack.pop()
            ancestor_chains[block.block_id] = tuple(b for _, b in level_stack)
            bundle_stack.append((block.text, block))
            level_stack.append((level, block))
            heading_indices.append(index)
        paths[block.block_id] = tuple(text for text, _ in bundle_stack)

    # 4. One section contains every original source fragment of the
    #    target: the nearest containing original heading must agree for
    #    all fragment blocks (a missing containing heading is the
    #    explicit leading run).
    def containing_heading(block_index: int) -> int | None:
        if blocks[block_index].kind == "heading":
            # A heading block opens and belongs to its own section: the
            # nearest containing original heading of a heading record is
            # the record itself.
            return block_index
        for index in reversed(heading_indices):
            if index < block_index:
                return index
        return None

    containing = {containing_heading(i) for i in fragment_positions}
    if len(containing) > 1:
        raise ContextualizationError("target spans incompatible sections")
    opening_index = containing.pop()

    if opening_index is None:
        # A pre-heading original prefix is an explicit leading run.
        opening = None
        ancestors = ()
        run_start = 0
        run_end = heading_indices[0] if heading_indices else len(blocks)
    else:
        opening = blocks[opening_index]
        level = _heading_level(opening.text)
        ancestors = ancestor_chains[opening.block_id]
        run_start = opening_index
        run_end = len(blocks)
        for index in heading_indices:
            if index > opening_index and _heading_level(blocks[index].text) <= level:
                run_end = index
                break

    selection = blocks[run_start:run_end]

    def record_identity(block: Block) -> dict:
        # The source record identity: the exact block identity, order,
        # kind, anchor and original content digest (text_sha256 is the
        # digest of the exact original bytes).
        return {
            "block_id": block.block_id,
            "order": block.order,
            "kind": block.kind,
            "anchor": block.anchor,
            "text_sha256": block.text_sha256,
        }

    selection_fingerprint = fingerprint(
        {
            "kind": "contextualization-section-selection",
            "version": SELECTION_SCHEMA_VERSION,
            "revision_id": key[0],
            "extraction_id": key[1],
            "chunk_id": target.chunk_id,
            "opening_block_id": opening.block_id if opening is not None else None,
            "run": [run_start, run_end],
            "selected_blocks": [record_identity(block) for block in selection],
            "ancestor_blocks": [record_identity(block) for block in ancestors],
        }
    )

    # 5. Reject a differing claimed target heading path (the bundle
    #    per-fragment claimed path must equal the derived canonical
    #    path of every source fragment block).
    for fragment in target.fragments:
        if isinstance(fragment, SourceFragment) and (
            paths[fragment.block_id] != target.heading_path
        ):
            raise ContextualizationError("target heading path mismatch")

    return SectionSelection(
        revision_id=key[0],
        extraction_id=key[1],
        scope=scope,
        opening_block=opening,
        ancestors=ancestors,
        selected=selection,
        selection_fingerprint=selection_fingerprint,
    )
