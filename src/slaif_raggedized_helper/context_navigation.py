"""Bounded original section navigation for one oversized structured parent.

Order PAR-010-SECTION-NAVIGATION-A: source-backed navigation preparation for
the long-parent contextualization path (Architecture 10.2).  Given the
trusted complete original block sequence, the exact Registry, the bound
target and the same grants and restrictions used by the established section
selector, :func:`navigate_section` derives and uses the real selection
(:func:`slaif_raggedized_helper.context_sections.select_section`) unchanged,
then returns the verified original title provenance, the ordered original
heading contents of the extracted parent, and a bounded explicit
same-document reference set for the coherent selected section.

    The result exposes original bytes and identities only: no generated
    rows, no request construction, no rendered token observation, no
    dispatch and no claim that the entire parent or any cross-document
    material is exposed.  The later section request builder and validator
    own prompt and support admission; this component does not qualify the
    section request, the rendered budget, full Markdown/PDF, live quality
    or the whole program.

Bounded source grammar
----------------------

Reference authority is the admitted complete original sequence of exactly
one ``(revision_id, extraction_id)`` key: generated text, literals in
fenced code blocks, other same-revision extraction rows and foreign
revisions cannot become reference authority.

- Anchor declaration: one exact original line ``<a id="NAME"></a>``
  (``NAME`` from ``[A-Za-z0-9._-]+``) inside an original ``kind='text'``
  block.  The destination of the declaration is that block.  Declarations
  in non-text blocks (list, heading, table, code) are not recognized.
- Fragment link: one literal ``[LABEL](#NAME)`` occurrence (``LABEL``
  non-empty without ``[``, ``]`` or newline, ``NAME`` from
  ``[A-Za-z0-9._-]+``) inside a selected original ``kind='text'`` block,
  whose opening bracket is not itself escaped or bracketed.  Only links
  originating inside the selected material seed the reference set.
- Inline-code and escaped link-like text are left unsupported: a
  candidate occurrence inside a bounded inline-code span is not a link.
  Backtick runs (contiguous backtick delimiters) pair in order per line
  by equal length (a single-backtick span between its backticks, a
  two-backtick span between its delimiter runs); an unpaired trailing run
  spans to the end of the line; a line whose runs do not pair in order
  with equal lengths is conservatively left fully unsupported.  A
  candidate whose opening bracket is preceded by a backslash or an
  opening bracket is escaped or nested link-like text and is not a link.
  Unsupported text is neither resolved nor refused and contributes no
  destination.
- One reference hop: a selected link resolves to its declared destination
  block anywhere in the same complete original (the referenced fact may
  sit outside the selected section).  Reference chains are not followed.

Unsupported forms are documented, not refused: non-pure-fragment targets
(for example ``(path)``, ``(https://...)``, ``(#a b)``, ``(#a#b)`` names,
empty labels, labels with a second opening bracket, heading-block
link-like text), inline-code literals, ambiguous backtick lines and
escaped or nested link-like text are not link occurrences at all, and
fenced code content is never scanned.  Grammar-conforming occurrences
that cannot resolve are represented explicitly as refusal records with
fixed input-free reasons (missing destination, ambiguous destination),
and a scan past the bounded link work refuses with the fixed input-free
bound reason instead of returning a partial reference set.

Bounded source work
-------------------

A finite aggregate scan budget (the existing native structured-text
character limit) bounds the aggregate scanned text before any line or
token work, and the link-scan bound covers every grammar-conforming
occurrence: matched (resolved) and unsuccessful (refused) matches
alike.  The scan is forward-only over each exact original block text:
skipped literal regions are passed once, and the span inventory does not
multiply the scan work.

Link provenance and destination bodies serve distinct purposes:
``references`` records each authentic original linking block with its
name and destination identity (provenance for audit and identity
binding, one record per distinct (link block, name) origin), while
``destination_bodies`` is the deduplicated tuple of the exact original
destination block records in verified document order, prepared for the
next builder.  Two distinct linking blocks that reference the same
anchor keep both provenance records and expose one destination body.

The supported fixture adds a document-authored ``## Contents`` section as
original blocks (one heading record plus original list blocks); those
records are ordinary original content and, being outside the selected
material, their fragment links do not seed the reference set.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from slaif_raggedized_helper import structured_text
from slaif_raggedized_helper.context_generation import ContextualizationError
from slaif_raggedized_helper.context_sections import (
    HEADING_LINE_RE,
    MAX_SEQUENCE_BLOCKS,
    SectionSelection,
    select_section,
)
from slaif_raggedized_helper.provenance_records import (
    Block,
    Chunk,
    Grants,
    ProvenanceError,
    Registry,
    Restrictions,
    Scope,
    catalog,
)
from slaif_raggedized_helper.schema import fingerprint
from slaif_raggedized_helper.source_admission import Revision

NAVIGATION_SCHEMA_VERSION = 1

#: The bounded explicit same-document reference work bound: the maximum
#: grammar-conforming link occurrences scanned (matched and unsuccessful
#: alike).
MAX_REFERENCE_LINKS = 64

#: The finite aggregate scan budget established before any line or token
#: work: the maximum aggregate original text characters scanned for
#: declarations and links, the existing native structured-text character
#: limit.
MAX_SCAN_CHARS = structured_text.MAX_CHARS

#: The exact line form of one literal named anchor declaration.
ANCHOR_DECLARATION_RE = re.compile(r'<a id="([A-Za-z0-9._-]+)"></a>')

#: The literal same-document fragment link form (pure fragment target;
#: the label cannot include a second opening bracket).
FRAGMENT_LINK_RE = re.compile(r"\[[^]\n[]+\]\(#([A-Za-z0-9._-]+)\)")


def _heading_level(text: str) -> int:
    """Bounded original heading level (the selector's exact semantics)."""
    match = HEADING_LINE_RE.match(text)
    return len(match.group(1)) if match else 1


def _backtick_runs(line: str) -> list[tuple[int, int]]:
    """The contiguous backtick delimiter runs of one exact line."""
    runs: list[tuple[int, int]] = []
    index = 0
    while index < len(line):
        if line[index] != "`":
            index += 1
            continue
        end = index
        while end < len(line) and line[end] == "`":
            end += 1
        runs.append((index, end))
        index = end
    return runs


def _pair_line(
    runs: list[tuple[int, int]], line_start: int, line_len: int
) -> list[tuple[int, int]]:
    """Pair one line's backtick runs by equal length into code spans.

    A run opens a span; the next run of the same length closes it (the
    span content is between the runs).  An unpaired trailing run spans to
    the end of the line.  A line whose runs do not pair in order with
    equal lengths is conservatively left fully unsupported.
    """
    if not runs:
        return []
    regions: list[tuple[int, int]] = []
    open_run = None
    for run in runs:
        if open_run is None:
            open_run = run
            continue
        if run[1] - run[0] != open_run[1] - open_run[0]:
            return [(line_start, line_start + line_len)]
        regions.append((line_start + open_run[1], line_start + run[0]))
        open_run = None
    if open_run is not None:
        regions.append((line_start + open_run[1], line_start + line_len))
    return regions


def _unsupported_regions(text: str) -> tuple[tuple[int, int], ...]:
    """The exact original regions that are not link authority.

    Inline-code spans (paired backtick runs) and conservatively
    unsupported ambiguous lines, sorted and non-overlapping, over the
    exact original text offsets.
    """
    regions: list[tuple[int, int]] = []
    line_start = 0
    for line in text.splitlines(keepends=True):
        regions.extend(_pair_line(_backtick_runs(line), line_start, len(line)))
        line_start += len(line)
    return tuple(sorted(regions))


def _link_names(text: str, regions: tuple[tuple[int, int], ...]) -> list[str]:
    """The forward-only scan of one exact original block text.

    Each grammar-conforming link occurrence in a supported region is
    reported in source order; unsupported regions are passed once
    forward, so the span inventory does not multiply the scan work and
    an escaped, nested or inlined candidate is never an occurrence.
    """
    names: list[str] = []
    pos = 0
    for region_start, region_end in regions:
        for match in FRAGMENT_LINK_RE.finditer(text, pos, region_start):
            start = match.start()
            if start > 0 and text[start - 1] in ("\\", "["):
                continue
            names.append(match.group(1))
        pos = region_end
    for match in FRAGMENT_LINK_RE.finditer(text, pos):
        start = match.start()
        if start > 0 and text[start - 1] in ("\\", "["):
            continue
        names.append(match.group(1))
    return names


@dataclass(frozen=True)
class TitleProvenance:
    """The verified original title provenance of the admitted revision.

    ``source_title`` admits ``Source.title`` from the exact verified
    original revision and its admitted scope; ``source_heading`` is the
    demonstrably source-backed fallback (the first original heading record
    of the extracted contents, with its exact block identity); ``absent``
    is the explicit absence when the revision has no title and the
    extracted contents have no heading record.
    """

    kind: Literal["source_title", "source_heading", "absent"]
    title: str | None
    block_id: str | None
    block_order: int | None
    block_text_sha256: str | None


@dataclass(frozen=True)
class HeadingContent:
    """One original ordered heading record of the extracted contents."""

    level: int
    block_id: str
    order: int
    anchor: str
    text: str
    text_sha256: str


@dataclass(frozen=True)
class SectionReference:
    """One resolved one-hop same-document fragment reference.

    ``link_block_*`` is the exact original linking block inside the
    selected material; ``destination_block_*`` is the matched destination
    block of the same complete original (it may lie outside the selected
    section).  ``destination_in_selected`` states that placement.  This
    record is link provenance: one record per distinct (link block, name)
    origin, so two distinct linking blocks that reference the same anchor
    keep both records.
    """

    name: str
    link_block_id: str
    link_block_order: int
    destination_block_id: str
    destination_block_order: int
    destination_anchor: str
    destination_text_sha256: str
    destination_in_selected: bool


@dataclass(frozen=True)
class ReferenceRefusal:
    """One explicit reference refusal with a fixed input-free reason."""

    reason: Literal["reference destination missing", "reference destination ambiguous"]
    name: str
    link_block_id: str
    link_block_order: int


@dataclass(frozen=True)
class NavigationWork:
    """The bounded source work of one navigation, represented explicitly.

    ``scanned_chars`` is the aggregate scanned text measured against the
    finite budget established before any line or token work;
    ``link_occurrences`` counts every grammar-conforming link occurrence
    scanned, matched (resolved) and unsuccessful (refused) alike.
    """

    blocks_scanned: int
    selected_text_blocks_scanned: int
    scanned_chars: int
    link_occurrences: int
    link_bound: int


@dataclass(frozen=True)
class SectionNavigation:
    """One bounded original section navigation bound to its identity.

    ``selection`` is the real, unchanged
    :class:`~slaif_raggedized_helper.context_sections.SectionSelection`
    derived from the exact trusted inputs.  ``title``, ``contents`` and
    ``references`` are the verified title provenance, the ordered original
    heading contents and the bounded explicit same-document link-provenance
    set (source order preserved, repeated (link block, name) identities
    deduplicated).  ``destination_bodies`` is the deduplicated tuple of
    the exact original destination block records in verified document
    order, prepared for the next builder (distinct from the link
    provenance).  ``refusals`` and ``work`` represent bounded source work
    and refusal explicitly.  ``navigation_fingerprint`` is the versioned
    canonical digest binding the selection identity, the exact title
    provenance, the original heading contents, the reference records and
    the prepared destination bodies, so a changed admitted original
    title, contents or destination changes the identity whenever it
    changes the prepared material.
    """

    revision_id: str
    extraction_id: str
    scope: Scope
    selection: SectionSelection
    title: TitleProvenance
    contents: tuple[HeadingContent, ...]
    references: tuple[SectionReference, ...]
    destination_bodies: tuple[Block, ...]
    refusals: tuple[ReferenceRefusal, ...]
    work: NavigationWork
    navigation_fingerprint: str


def _title_provenance(original: Revision, blocks: tuple[Block, ...]) -> TitleProvenance:
    supplied = original.source.title
    if supplied is not None:
        return TitleProvenance(
            kind="source_title", title=supplied, block_id=None, block_order=None,
            block_text_sha256=None,
        )
    for block in blocks:
        if block.kind == "heading":
            return TitleProvenance(
                kind="source_heading", title=block.text, block_id=block.block_id,
                block_order=block.order, block_text_sha256=block.text_sha256,
            )
    return TitleProvenance(
        kind="absent", title=None, block_id=None, block_order=None, block_text_sha256=None,
    )


def _record_identity(block: Block) -> dict:
    # The source record identity, the selector's exact idiom: the exact
    # block identity, order, kind, anchor and original content digest.
    return {
        "block_id": block.block_id,
        "order": block.order,
        "kind": block.kind,
        "anchor": block.anchor,
        "text_sha256": block.text_sha256,
    }


def navigate_section(
    original: Revision,
    registry: Registry,
    blocks: tuple[Block, ...],
    target: Chunk,
    grants: Grants,
    restrictions: Restrictions | None = None,
) -> SectionNavigation:
    """Prepare source-backed navigation for the selected section.

    All refusals are fixed, input-free
    :class:`~slaif_raggedized_helper.context_generation.ContextualizationError`
    reasons.  The operation performs no dispatch and no generation.
    """
    # 0. The typed public seam: malformed nominal shapes fail with the
    #    established fixed refusals before any access.
    if type(original) is not Revision:
        raise ContextualizationError("original revision refused")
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

    # 1. The real selection, derived and used unchanged: exact ordered
    #    complete sequence verification, established scope and exact
    #    fragment binding, all-labels reader authorization and the one
    #    coherent original section containing every target fragment.
    selection = select_section(registry, blocks, target, grants, restrictions)

    # 2. The exact verified original revision and its admitted scope:
    #    the revision identity is re-verified by the existing provenance
    #    catalogue (revision identity, blob digest, processing approval)
    #    and must be the selection's exact revision and scope.
    try:
        (admitted_scope,) = catalog((original,))
    except ProvenanceError:
        raise ContextualizationError("original revision refused") from None
    if original.revision_id != selection.revision_id or admitted_scope != selection.scope:
        raise ContextualizationError("original revision mismatch")

    # 3. The verified original title provenance of the exact revision.
    title = _title_provenance(original, blocks)

    # 4. The ordered original heading records of the extracted contents
    #    with actual levels and source identities (original bytes only),
    #    alongside their exact source blocks for the identity binding.
    content_blocks = tuple(block for block in blocks if block.kind == "heading")
    contents = tuple(
        HeadingContent(
            level=_heading_level(block.text),
            block_id=block.block_id,
            order=block.order,
            anchor=block.anchor,
            text=block.text,
            text_sha256=block.text_sha256,
        )
        for block in content_blocks
    )

    # 5. The finite aggregate scan budget, established before any line
    #    or token work: the aggregate original text characters scanned
    #    for declarations and links must stay within the existing native
    #    structured-text character limit.
    scanned_chars = sum(len(block.text) for block in blocks if block.kind == "text")
    if scanned_chars > MAX_SCAN_CHARS:
        raise ContextualizationError("reference scan bound exceeded")

    # 6. The bounded same-document declaration index over the exact
    #    complete original: one exact literal line per declaration, text
    #    blocks only; a second matching declaration makes the name
    #    ambiguous.  Fenced code and other block kinds are not authority.
    declarations: dict[str, Block] = {}
    ambiguous: set[str] = set()
    for block in blocks:
        if block.kind != "text":
            continue
        for line in block.text.splitlines():
            match = ANCHOR_DECLARATION_RE.fullmatch(line)
            if match is None:
                continue
            name = match.group(1)
            if name in declarations:
                ambiguous.add(name)
            else:
                declarations[name] = block

    # 7. The bounded explicit same-document reference set: literal
    #    fragment links originating inside the selected material only,
    #    source order preserved, repeated (link block, name) identities
    #    deduplicated, one hop.  The forward-only scan passes unsupported
    #    literal regions once; the bound covers every grammar-conforming
    #    occurrence, matched and unsuccessful alike.
    selected_ids = {block.block_id for block in selection.selected}
    references: list[SectionReference] = []
    refusals: list[ReferenceRefusal] = []
    seen: set[tuple[str, str]] = set()
    selected_text_blocks = 0
    occurrences = 0
    for block in selection.selected:
        if block.kind != "text":
            continue
        selected_text_blocks += 1
        regions = _unsupported_regions(block.text)
        for name in _link_names(block.text, regions):
            occurrences += 1
            if occurrences > MAX_REFERENCE_LINKS:
                raise ContextualizationError("reference work bound exceeded")
            key = (block.block_id, name)
            if key in seen:
                continue
            seen.add(key)
            if name in ambiguous:
                refusals.append(
                    ReferenceRefusal(
                        reason="reference destination ambiguous", name=name,
                        link_block_id=block.block_id, link_block_order=block.order,
                    )
                )
                continue
            destination = declarations.get(name)
            if destination is None:
                refusals.append(
                    ReferenceRefusal(
                        reason="reference destination missing", name=name,
                        link_block_id=block.block_id, link_block_order=block.order,
                    )
                )
                continue
            references.append(
                SectionReference(
                    name=name,
                    link_block_id=block.block_id,
                    link_block_order=block.order,
                    destination_block_id=destination.block_id,
                    destination_block_order=destination.order,
                    destination_anchor=destination.anchor,
                    destination_text_sha256=destination.text_sha256,
                    destination_in_selected=destination.block_id in selected_ids,
                )
            )

    # 8. The prepared destination bodies: the deduplicated exact original
    #    destination block records in verified document order, for the
    #    next builder.
    destinations: dict[str, Block] = {}
    for record in references:
        destinations.setdefault(
            record.destination_block_id,
            next(b for b in blocks if b.block_id == record.destination_block_id),
        )
    destination_bodies = tuple(sorted(destinations.values(), key=lambda b: b.order))

    # 9. The deterministic versioned identity binding the selection, the
    #    exact title provenance, the original contents, the reference
    #    records (and their explicit refusals) and the prepared
    #    destination bodies.
    navigation_fingerprint = fingerprint(
        {
            "kind": "contextualization-section-navigation",
            "version": NAVIGATION_SCHEMA_VERSION,
            "selection_fingerprint": selection.selection_fingerprint,
            "title": {
                "kind": title.kind,
                "title": title.title,
                "block_id": title.block_id,
                "block_text_sha256": title.block_text_sha256,
            },
            "contents": [
                {"level": record.level, **_record_identity(record_block)}
                for record, record_block in zip(contents, content_blocks)
            ],
            "references": [
                {
                    "name": record.name,
                    "link_block_id": record.link_block_id,
                    "link_block_order": record.link_block_order,
                    "destination": _record_identity(
                        next(block for block in blocks
                             if block.block_id == record.destination_block_id)
                    ),
                    "destination_in_selected": record.destination_in_selected,
                }
                for record in references
            ],
            "destination_bodies": [
                _record_identity(block) for block in destination_bodies
            ],
            "refusals": [
                {
                    "reason": record.reason,
                    "name": record.name,
                    "link_block_id": record.link_block_id,
                    "link_block_order": record.link_block_order,
                }
                for record in refusals
            ],
        }
    )

    return SectionNavigation(
        revision_id=selection.revision_id,
        extraction_id=selection.extraction_id,
        scope=selection.scope,
        selection=selection,
        title=title,
        contents=contents,
        references=tuple(references),
        destination_bodies=destination_bodies,
        refusals=tuple(refusals),
        work=NavigationWork(
            blocks_scanned=len(blocks),
            selected_text_blocks_scanned=selected_text_blocks,
            scanned_chars=scanned_chars,
            link_occurrences=occurrences,
            link_bound=MAX_REFERENCE_LINKS,
        ),
        navigation_fingerprint=navigation_fingerprint,
    )
