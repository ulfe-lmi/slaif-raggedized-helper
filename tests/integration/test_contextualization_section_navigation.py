"""Focused witness for bounded original section navigation
(order PAR-010-SECTION-NAVIGATION-A).

ONE actual combined seam over real owned Markdown originals: owned
manifest -> OriginalStore -> real structured text extraction ->
provenance.Registry -> deterministic manual target chunks ->
navigate_section (the real select_section unchanged, verified
Source.title provenance with the source-backed heading fallback and the
explicit absence, ordered original heading contents with actual levels,
bounded explicit same-document one-hop fragment references, and the
prepared deduplicated destination bodies).

No dispatch: the navigator never constructs a generation request and no
server exists in this file.  No generated rows and no rendered token
observation: the result exposes original bytes and identities only.  No
generator call and no installed tokenizer measurement belongs in this
proof.

Acceptance coverage (order criteria 1-4, including the reviewed FIX):

- criterion 1: start from the exact complete original, its registry, the
  bound target and the same grants and restrictions used by the selector;
  derive and use the real selection internally; admit Source.title from
  the exact verified original revision and scope, with the source-backed
  heading fallback and the explicit absence; preserve the original
  ordered heading records with actual levels and source identities; the
  supported fixture also adds a document-authored Contents section as
  original blocks, and its links do not seed the reference set;
- criterion 2: the bounded explicit same-document fragment link
  originating inside the selected material, the exact original linking
  block and matched destination blocks (the referenced fact outside the
  selected section), source order preserved, repeated (link block, name)
  identities deduplicated, one reference hop; the focused real fixture
  distinguishes genuine body links from inline-code literal syntax and
  heading-block link-like text, one-backtick and two-backtick inline-
  code literals and ambiguous backtick lines (left unsupported, neither
  resolved nor refused), preserves both authentic link origins that
  reference one anchor, observes the deduplicated original destination
  bodies in verified document order, and shows the second matching
  anchor, the missing destination, the fence containing anchor/link-like
  source, unsupported, escaped, nested and ambiguous target forms,
  other-document links and reference chains;
- criterion 3: the deterministic versioned identity binds the selection,
  the exact title provenance, the original contents, the reference
  records and the prepared destination bodies; bounded source work and
  refusal are represented explicitly, with the finite aggregate scan
  budget (the existing native structured-text character limit)
  established before any line or token work and the forward-only
  link-scan bound covering unsuccessful matches as well as the matched
  occurrences; generated text, fence literals, inline-code literals,
  escaped or nested link-like text, same-revision other-extraction rows
  and foreign revisions cannot become reference authority;
- criterion 4: the normal integration fixture admits a real original
  Markdown revision, extracts its native blocks, assembles the registry
  and target and observes exact selected, contents and referenced
  records; the denial cases include the second matching anchor, the
  missing destination, the fence, the partial caller view, the
  mismatched original scope and the bounded-work refusal; a changed
  admitted original title, contents or destination changes identity
  whenever it changes the prepared material; the result has no authority
  to expose the entire parent or a cross-document result.

All synthetic and offline: no dispatch, no external network, product
services, real keys, GPU or model downloads.
"""

from __future__ import annotations

import hashlib
import json
import os
import re

import pytest

from slaif_raggedized_helper import provenance_records as p, structured_text as st
from slaif_raggedized_helper.context_generation import ContextualizationError
from slaif_raggedized_helper.context_navigation import (
    MAX_REFERENCE_LINKS,
    MAX_SCAN_CHARS,
    NavigationWork,
    SectionNavigation,
    navigate_section,
)
from slaif_raggedized_helper.source_admission import OriginalStore, parse_manifest

GRANTS_OK = p.Grants(
    schema_version=1,
    corpora=("ctx",),
    versions=("1",),
    labels=("internal", "restricted"),
)
GRANTS_NARROW = p.Grants(
    schema_version=1,
    corpora=("ctx",),
    versions=("1",),
    labels=("internal",),
)


def sentence(words, prefix):
    return " ".join(f"{prefix}{j:04d}" for j in range(words)) + "."


# Real owned Markdown original: an oversized structured parent with a
# pre-heading original prefix, a document-authored Contents section as
# original blocks (heading plus original list blocks with fragment
# links), two literal named anchor declarations, two authentic body-link
# origins for the #calibration anchor (the linking block and the later
# body block), one-backtick and two-backtick inline-code literal link
# examples that must stay unsupported, and a heading block carrying
# link-like text that must not be scanned.  The referenced fact #warmup
# sits outside the selected section.
DOC_NAV = (
    sentence(40, "intro")
    + "\n\n"
    + "# Guide\n"
    + "\n"
    + sentence(60, "guide")
    + "\n\n"
    + "## Contents\n"
    + "\n"
    + "- [Calibration](#calibration)\n"
    + "- [Warmup](#warmup)\n"
    + "\n"
    + "# Calibration\n"
    + "\n"
    + '<a id="calibration"></a>\n'
    + "\n"
    + "See the [warmup pre-step](#warmup) before starting, and the "
    + "[calibration mark](#calibration). "
    + "Type `[sample](#sample)` and ``[copy](#warmup)`` exactly as shown.\n"
    + "\n"
    + sentence(120, "calib")
    + " The [calibration mark](#calibration) names this section.\n"
    + "\n"
    + "# Warmup [status](#warmup)\n"
    + "\n"
    + '<a id="warmup"></a>\n'
    + "\n"
    + sentence(80, "warm")
    + "\n\n"
    + sentence(80, "warm2")
    + "\n"
)

# Real owned Markdown original with a second matching anchor (ambiguous
# declaration), a missing destination, and a fence containing
# anchor/link-like source that is not reference authority.
DOC_DUP = (
    sentence(20, "dintro")
    + "\n\n"
    + "# Section\n"
    + "\n"
    + '<a id="dup"></a>\n'
    + "\n"
    + "A [first reference](#dup) and a [gone link](#nowhere) and a [coded](#coded).\n"
    + "\n"
    + "```python\n"
    + '<a id="coded"></a>\n'
    + "see [coded](#coded) here\n"
    + "```\n"
    + "\n"
    + sentence(60, "dbody")
    + "\n\n"
    + "# Other\n"
    + "\n"
    + '<a id="dup"></a>\n'
    + "\n"
    + sentence(40, "dother")
    + "\n"
)

# Real owned Markdown original whose selected material carries only
# unsupported link forms: other-document targets, non-pure-fragment
# names, an empty fragment, an empty label, escaped link-like text and
# an ambiguous backtick line (conservatively fully unsupported).  None
# is a grammar occurrence.
DOC_UNSUPP = (
    sentence(10, "uintro")
    + "\n\n"
    + "# Section\n"
    + "\n"
    + "A [path](other.md#x), a [remote](https://e/x), a [bad](#a b), "
    + "a [multi](#a#b), an [empty](#), [no](x#y) "
    + "and \\[escaped\\](#esc).\n"
    + "\n"
    + "A mixed `a`[odd](#odd)``b`c example.\n"
    + "\n"
    + sentence(40, "ubody")
    + "\n"
)

# Real owned Markdown original with two identical (link block, name)
# occurrences in one selected block: source order with deduplication.
DOC_REPEAT = (
    sentence(10, "rintro")
    + "\n\n"
    + "# Section\n"
    + "\n"
    + '<a id="mark"></a>\n'
    + "\n"
    + "A [twice](#mark) and again [twice](#mark).\n"
    + "\n"
    + sentence(40, "rbody")
    + "\n"
)

# Real owned Markdown original without headings or an admitted title:
# the explicit absence and the leading run.
DOC_MIN = "A single paragraph with no headings at all.\n"


def bound_doc(n):
    # One selected original text block carrying n grammar-conforming
    # fragment links with n distinct names, and the n declarations in one
    # original text block outside the section.
    links = "\n".join(f"[l{j:04d}](#m{j:04d})" for j in range(n))
    decls = "\n".join(f'<a id="m{j:04d}"></a>' for j in range(n))
    return (
        sentence(10, "bind")
        + "\n\n"
        + "# Bound\n"
        + "\n"
        + links
        + "\n\n"
        + "# End\n"
        + "\n"
        + decls
        + "\n"
        + "\n"
        + sentence(20, "bbody")
        + "\n"
    )


def build_nav(tmp_path, name, doc, *, title="Owned guide"):
    """ONE owned journey: Markdown original -> store -> real structured
    text extraction -> registry."""
    os.chmod(tmp_path, 0o700)  # private owned fixture root
    root = tmp_path / name / "root"
    root.mkdir(parents=True)
    raw = doc.encode("utf-8")
    (root / "doc.md").write_bytes(raw)
    source = dict(
        logical_id=name,
        relative_path="doc.md",
        display_uri=f"urn:owned-{name}",
        corpus="ctx",
        access_labels=["internal", "restricted"],
        processing_approved=True,
        redistribution_rights="allowed",
        media_type="text/markdown",
        version="1",
        size=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
    )
    if title is not None:
        source["title"] = title
    sources = parse_manifest(
        json.dumps(dict(schema_version=1, sources=[source])).encode()
    ).sources
    store = OriginalStore(tmp_path / name / "store")
    rev = store.admit(root, sources[0])
    struct = st.extract(store, rev.revision_id)
    registry = p.Registry((rev,), (struct.dependency,), struct.blocks)
    return store, rev, struct, registry


def derived_paths(blocks):
    """The documented bundle heading-stack paths over the verified rows."""
    paths = {}
    stack: list[str] = []
    for block in blocks:
        if block.kind == "heading":
            match = re.match(r"^ {0,3}(#{1,6})[ \t]", block.text)
            level = len(match.group(1)) if match else 1
            del stack[level - 1 :]
            stack.append(block.text)
        paths[block.block_id] = tuple(stack)
    return paths


def manual_chunk(fragment_blocks, heading_path, *, revision_id, extraction_id):
    """One registry-valid target chunk over exact full-block fragments."""
    fragments = tuple(
        p.SourceFragment(
            schema_version=1,
            kind="source",
            block_id=block.block_id,
            start=0,
            end=len(block.text),
            copied_text=block.text,
        )
        for block in fragment_blocks
    )
    text = "".join(block.text for block in fragment_blocks)
    placeholder = p.Chunk(
        schema_version=1,
        chunk_id="sha256:" + "0" * 64,
        revision_id=revision_id,
        extraction_id=extraction_id,
        policy_id=p.policy_id("owned-section-navigation-policy"),
        fragments=fragments,
        text=text,
        text_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
        heading_path=heading_path,
    )
    return placeholder.model_copy(update={"chunk_id": p.chunk_id(placeholder)})


def block_by_prefix(blocks, prefix):
    for block in blocks:
        if block.text.startswith(prefix):
            return block
    raise AssertionError(prefix)


def heading_block(blocks, text):
    for block in blocks:
        if block.kind == "heading" and block.text == text:
            return block
    raise AssertionError(text)


def navigation_target(blocks, rev, struct, prefix):
    note = block_by_prefix(blocks, prefix)
    paths = derived_paths(blocks)
    return note, manual_chunk(
        (note,),
        paths[note.block_id],
        revision_id=rev.revision_id,
        extraction_id=struct.dependency.extraction_id,
    )


def test_intact_section_navigation_witness(tmp_path):
    store, rev, struct, registry = build_nav(tmp_path, "nav", DOC_NAV)
    try:
        blocks = struct.blocks
        # Pinned fixture shape: 26 ordered original blocks over the four
        # original headings, including the document-authored Contents
        # section as original blocks.
        assert len(blocks) == 26
        assert [b.kind for b in blocks] == [
            "text", "text", "heading", "text", "text", "text", "heading", "text",
            "list", "list", "text", "heading", "text", "text", "text", "text",
            "text", "text", "text", "heading", "text", "text", "text", "text",
            "text", "text",
        ]
        guide_head = heading_block(blocks, "# Guide\n")
        contents_head = heading_block(blocks, "## Contents\n")
        calib_head = heading_block(blocks, "# Calibration\n")
        warm_head = heading_block(blocks, "# Warmup [status](#warmup)\n")
        calib_decl = block_by_prefix(blocks, '<a id="calibration">')
        warm_decl = block_by_prefix(blocks, '<a id="warmup">')
        note, target = navigation_target(blocks, rev, struct, "See the ")
        calib_body = block_by_prefix(blocks, "calib0000")
        assert derived_paths(blocks)[note.block_id] == ("# Calibration\n",)

        nav = navigate_section(rev, registry, blocks, target, GRANTS_OK)
        assert isinstance(nav, SectionNavigation)
        assert (nav.revision_id, nav.extraction_id) == (
            rev.revision_id,
            struct.dependency.extraction_id,
        )
        # The admitted scope is the stable one from the exact binding.
        assert nav.scope == registry.bind_chunk(target)
        assert nav.scope.labels == ("internal", "restricted")

        # The real selection, derived and used unchanged.
        assert nav.selection.opening_block is calib_head
        assert nav.selection.ancestors == ()
        assert tuple(nav.selection.selected) == blocks[
            blocks.index(calib_head):blocks.index(warm_head)
        ]
        assert note in nav.selection.selected

        # Verified original title provenance from the exact revision.
        assert nav.title.kind == "source_title"
        assert nav.title.title == "Owned guide"
        assert nav.title.block_id is None and nav.title.block_order is None

        # The ordered original heading contents with actual levels.
        assert [c.level for c in nav.contents] == [1, 2, 1, 1]
        assert [c.text for c in nav.contents] == [
            "# Guide\n", "## Contents\n", "# Calibration\n", "# Warmup [status](#warmup)\n",
        ]
        for record, block in zip(
            nav.contents, (guide_head, contents_head, calib_head, warm_head)
        ):
            assert record.block_id == block.block_id
            assert record.order == block.order
            assert record.anchor == block.anchor
            assert record.text_sha256 == block.text_sha256

        # The document-authored Contents section is original blocks, and
        # its links do not seed the reference set (outside the selection).
        toc1, toc2 = blocks[8], blocks[9]
        assert toc1.kind == toc2.kind == "list"
        assert toc1.text == "- [Calibration](#calibration)\n"
        assert toc2.text == "- [Warmup](#warmup)\n"
        assert toc1 not in nav.selection.selected
        assert toc2 not in nav.selection.selected
        assert contents_head not in nav.selection.selected

        # The focused fixture distinguishes genuine body links from
        # inline literal syntax and heading-block link-like text.
        assert "`[sample](#sample)`" in note.text
        assert "[status](#warmup)" in warm_head.text

        # The bounded explicit reference set: the exact original linking
        # blocks and matched destination identities in source order, one
        # hop; the referenced fact (#warmup) sits outside the selected
        # section, and both authentic #calibration origins are kept.
        assert len(nav.references) == 3
        first, second, third = nav.references
        assert first.name == "warmup"
        assert first.link_block_id == note.block_id
        assert first.link_block_order == note.order
        assert first.destination_block_id == warm_decl.block_id
        assert first.destination_block_order == warm_decl.order
        assert first.destination_anchor == warm_decl.anchor
        assert first.destination_text_sha256 == warm_decl.text_sha256
        assert first.destination_in_selected is False
        assert second.name == "calibration"
        assert second.link_block_id == note.block_id
        assert second.destination_block_id == calib_decl.block_id
        assert second.destination_block_order == calib_decl.order
        assert second.destination_in_selected is True
        assert third.name == "calibration"
        assert third.link_block_id == calib_body.block_id
        assert third.link_block_order == calib_body.order
        assert third.destination_block_id == calib_decl.block_id
        assert third.destination_in_selected is True
        assert nav.refusals == ()

        # The prepared destination bodies: deduplicated exact original
        # destination records in verified document order; the two
        # authentic #calibration origins expose one destination body.
        assert [b.block_id for b in nav.destination_bodies] == [
            calib_decl.block_id,
            warm_decl.block_id,
        ]
        assert [b for b in nav.destination_bodies if b.block_id == calib_decl.block_id] \
            == [calib_decl]
        for body in nav.destination_bodies:
            assert body.origin == "native"
            assert body.text.encode("utf-8") in DOC_NAV.encode("utf-8")

        # Bounded source work represented explicitly: the aggregate
        # anchor-scan work measured against the established budget, and
        # the aggregate scanned text within the established character
        # budget, and the link occurrences counting the resolved and
        # unsuccessful alike (the one- and two-backtick literals and the
        # heading link are not occurrences).
        assert nav.work == NavigationWork(
            blocks_scanned=26,
            selected_text_blocks_scanned=7,
            scanned_chars=4000,
            link_occurrences=3,
            link_bound=MAX_REFERENCE_LINKS,
        )
        assert MAX_SCAN_CHARS == st.MAX_CHARS

        # Original bytes only: every identity is a registry-native block
        # whose exact text bytes occur in the owned original.
        doc_bytes = DOC_NAV.encode("utf-8")
        for record in nav.references:
            destination = next(
                b for b in blocks if b.block_id == record.destination_block_id
            )
            assert record.destination_text_sha256 == destination.text_sha256
            assert destination.origin == "native"
            assert destination.text.encode("utf-8") in doc_bytes
        for content in nav.contents:
            assert content.text.encode("utf-8") in doc_bytes

        # Deterministic versioned identity: stable across calls.
        again = navigate_section(rev, registry, blocks, target, GRANTS_OK)
        assert again.navigation_fingerprint == nav.navigation_fingerprint
        assert nav.navigation_fingerprint.startswith("sha256:")
    finally:
        store.close()


def test_title_provenance_fallbacks_and_original_refusals(tmp_path):
    store, rev, struct, registry = build_nav(tmp_path, "nav", DOC_NAV, title=None)
    min_store, min_rev, min_struct, min_registry = build_nav(
        tmp_path, "min", DOC_MIN, title=None
    )
    try:
        blocks = struct.blocks
        guide_head = heading_block(blocks, "# Guide\n")
        note, target = navigation_target(blocks, rev, struct, "See the ")

        # Source-backed heading fallback: the first original heading
        # record with its exact block identity.
        nav = navigate_section(rev, registry, blocks, target, GRANTS_OK)
        assert nav.title.kind == "source_heading"
        assert nav.title.title == guide_head.text
        assert nav.title.block_id == guide_head.block_id
        assert nav.title.block_order == guide_head.order
        assert nav.title.block_text_sha256 == guide_head.text_sha256

        # Explicit absence: no admitted title and no heading record, the
        # leading run selection.
        min_blocks = min_struct.blocks
        assert len(min_blocks) == 1 and min_blocks[0].kind == "text"
        min_target = manual_chunk(
            (min_blocks[0],),
            (),
            revision_id=min_rev.revision_id,
            extraction_id=min_struct.dependency.extraction_id,
        )
        min_nav = navigate_section(min_rev, min_registry, min_blocks, min_target, GRANTS_OK)
        assert min_nav.title.kind == "absent" and min_nav.title.title is None
        assert min_nav.contents == () and min_nav.references == ()
        assert min_nav.destination_bodies == () and min_nav.refusals == ()
        assert min_nav.selection.opening_block is None
        assert min_nav.work == NavigationWork(
            blocks_scanned=1,
            selected_text_blocks_scanned=1,
            scanned_chars=44,
            link_occurrences=0,
            link_bound=MAX_REFERENCE_LINKS,
        )

        # A forged revision identity is refused by the catalogue before
        # any title admission.
        forged = rev.model_copy(
            update={"source": rev.source.model_copy(update={"title": "Tampered"})}
        )
        with pytest.raises(ContextualizationError, match="^original revision refused$"):
            navigate_section(forged, registry, blocks, target, GRANTS_OK)
        with pytest.raises(ContextualizationError, match="^original revision refused$"):
            navigate_section("not a revision", registry, blocks, target, GRANTS_OK)

        # A foreign verified revision is the mismatched original scope.
        with pytest.raises(ContextualizationError, match="^original revision mismatch$"):
            navigate_section(min_rev, registry, blocks, target, GRANTS_OK)
    finally:
        store.close()
        min_store.close()


def test_reference_grammar_refusals(tmp_path):
    store, rev, struct, registry = build_nav(tmp_path, "dup", DOC_DUP)
    unsupp_store, unsupp_rev, unsupp_struct, unsupp_registry = build_nav(
        tmp_path, "unsupp", DOC_UNSUPP
    )
    try:
        blocks = struct.blocks
        # Pinned shape: 17 ordered original blocks; the fence is one
        # original code block containing anchor/link-like source.
        assert len(blocks) == 17
        fence = next(b for b in blocks if b.kind == "code")
        assert '<a id="coded"></a>' in fence.text
        assert "see [coded](#coded) here" in fence.text
        note, target = navigation_target(blocks, rev, struct, "A [first reference](#dup)")

        nav = navigate_section(rev, registry, blocks, target, GRANTS_OK)

        # The second matching anchor is ambiguous; the missing
        # destination and the fence-only declaration are missing.  The
        # fence content is never scanned, so exactly three grammar
        # occurrences were observed.
        assert nav.references == ()
        assert [(r.reason, r.name) for r in nav.refusals] == [
            ("reference destination ambiguous", "dup"),
            ("reference destination missing", "nowhere"),
            ("reference destination missing", "coded"),
        ]
        assert all(r.link_block_id == note.block_id for r in nav.refusals)
        assert nav.work.link_occurrences == 3
        assert nav.work.blocks_scanned == len(blocks)
        assert nav.destination_bodies == ()

        # Unsupported forms are not grammar occurrences at all: the
        # other-document, non-pure-fragment, empty-fragment, empty-label
        # and escaped link-like texts carry no authority and no refusal.
        unsupp_blocks = unsupp_struct.blocks
        unsupp_note, unsupp_target = navigation_target(
            unsupp_blocks, unsupp_rev, unsupp_struct, "A [path](other.md#x)"
        )
        assert "\\[escaped\\](#esc)" in unsupp_note.text
        unsupp_nav = navigate_section(
            unsupp_rev, unsupp_registry, unsupp_blocks, unsupp_target, GRANTS_OK
        )
        assert unsupp_nav.references == () and unsupp_nav.refusals == ()
        assert unsupp_nav.destination_bodies == ()
        assert unsupp_nav.work.link_occurrences == 0
    finally:
        store.close()
        unsupp_store.close()


def test_partial_view_and_scope_refusals(tmp_path):
    store, rev, struct, registry = build_nav(tmp_path, "nav", DOC_NAV)
    try:
        blocks = struct.blocks
        note, target = navigation_target(blocks, rev, struct, "See the ")

        # Partial caller views are refused by the real selection.
        with pytest.raises(ContextualizationError, match="^section sequence incomplete$"):
            navigate_section(rev, registry, blocks[:13], target, GRANTS_OK)
        swapped = blocks[:3] + (blocks[4], blocks[3]) + blocks[5:]
        with pytest.raises(ContextualizationError, match="^section sequence incomplete$"):
            navigate_section(rev, registry, swapped, target, GRANTS_OK)
        with pytest.raises(ContextualizationError, match="^section sequence out of bounds$"):
            navigate_section(rev, registry, (), target, GRANTS_OK)

        # A same-revision second-extraction row cannot enter the view.
        second_dependency = p.Dependency(
            schema_version=1,
            revision_id=rev.revision_id,
            extraction_id=p.extraction_id("owned-nav-second-extraction"),
            definition="owned-nav-second-extraction",
        )
        second_blocks = tuple(
            b.model_copy(
                update={
                    "extraction_id": second_dependency.extraction_id,
                    "block_id": "s2-" + b.block_id,
                }
            )
            for b in blocks
        )
        mixed_registry = p.Registry(
            (rev,), (struct.dependency, second_dependency), blocks + second_blocks
        )
        mixed = blocks[:25] + (second_blocks[25],)
        with pytest.raises(ContextualizationError, match="^section sequence incomplete$"):
            navigate_section(rev, mixed_registry, mixed, target, GRANTS_OK)

        # The all-labels reader authorization still governs the scope.
        with pytest.raises(ContextualizationError, match="^scope refused$"):
            navigate_section(rev, registry, blocks, target, GRANTS_NARROW)

        # Typed seam refusals with the established fixed reasons.
        with pytest.raises(ContextualizationError, match="^target chunk binding refused$"):
            navigate_section(rev, registry, blocks, "not a chunk", GRANTS_OK)
        with pytest.raises(ContextualizationError, match="^scope refused$"):
            navigate_section(rev, registry, blocks, target, "not grants")
    finally:
        store.close()


def test_bounded_work_refusal_and_deduplication(tmp_path):
    ok_store, ok_rev, ok_struct, ok_registry = build_nav(
        tmp_path, "bound-ok", bound_doc(MAX_REFERENCE_LINKS)
    )
    fail_store, fail_rev, fail_struct, fail_registry = build_nav(
        tmp_path, "bound-fail", bound_doc(MAX_REFERENCE_LINKS + 1)
    )
    repeat_store, repeat_rev, repeat_struct, repeat_registry = build_nav(
        tmp_path, "repeat", DOC_REPEAT
    )
    try:
        # Exactly at the bound: every occurrence resolves.
        ok_blocks = ok_struct.blocks
        ok_note, ok_target = navigation_target(ok_blocks, ok_rev, ok_struct, "[l0000](#m0000)")
        ok_nav = navigate_section(ok_rev, ok_registry, ok_blocks, ok_target, GRANTS_OK)
        assert ok_nav.work.link_occurrences == MAX_REFERENCE_LINKS
        assert len(ok_nav.references) == MAX_REFERENCE_LINKS
        assert [r.name for r in ok_nav.references] == [
            f"m{j:04d}" for j in range(MAX_REFERENCE_LINKS)
        ]
        assert all(r.destination_in_selected is False for r in ok_nav.references)
        # All 64 names are declared in one original text block: the
        # prepared destination bodies deduplicate to that one original.
        assert len(ok_nav.destination_bodies) == 1
        assert ok_nav.refusals == ()

        # One past the bound refuses with the fixed input-free reason.
        fail_blocks = fail_struct.blocks
        fail_note, fail_target = navigation_target(
            fail_blocks, fail_rev, fail_struct, "[l0000](#m0000)"
        )
        with pytest.raises(ContextualizationError, match="^reference work bound exceeded$"):
            navigate_section(fail_rev, fail_registry, fail_blocks, fail_target, GRANTS_OK)

        # Repeated (link block, name) identities deduplicate in source
        # order.
        repeat_blocks = repeat_struct.blocks
        repeat_note, repeat_target = navigation_target(
            repeat_blocks, repeat_rev, repeat_struct, "A [twice](#mark)"
        )
        repeat_nav = navigate_section(
            repeat_rev, repeat_registry, repeat_blocks, repeat_target, GRANTS_OK
        )
        assert repeat_nav.work.link_occurrences == 2
        assert len(repeat_nav.references) == 1
        assert repeat_nav.references[0].name == "mark"
        assert len(repeat_nav.destination_bodies) == 1
        assert repeat_nav.refusals == ()
    finally:
        ok_store.close()
        fail_store.close()
        repeat_store.close()


def test_navigation_identity_binding(tmp_path):
    store, rev, struct, registry = build_nav(tmp_path, "nav", DOC_NAV)
    renamed_store, renamed_rev, renamed_struct, renamed_registry = build_nav(
        tmp_path, "renamed", DOC_NAV, title="Renamed guide"
    )
    try:
        blocks = struct.blocks
        warm_head = heading_block(blocks, "# Warmup [status](#warmup)\n")
        warm_decl = block_by_prefix(blocks, '<a id="warmup">')
        note, target = navigation_target(blocks, rev, struct, "See the ")
        base = navigate_section(rev, registry, blocks, target, GRANTS_OK)

        # Stable across calls on the same exact material.
        assert (
            navigate_section(rev, registry, blocks, target, GRANTS_OK)
            .navigation_fingerprint == base.navigation_fingerprint
        )

        # A changed admitted original title changes the identity.
        renamed_blocks = renamed_struct.blocks
        renamed_note, renamed_target = navigation_target(
            renamed_blocks, renamed_rev, renamed_struct, "See the "
        )
        renamed = navigate_section(
            renamed_rev, renamed_registry, renamed_blocks, renamed_target, GRANTS_OK
        )
        assert renamed.title.kind == "source_title"
        assert renamed.title.title == "Renamed guide"
        assert renamed.navigation_fingerprint != base.navigation_fingerprint

        # A changed original contents record (heading bytes) in an
        # independently validated registry snapshot changes the identity.
        altered_text = warm_head.text.replace("# Warmup", "# Heating")
        altered_warm_head = warm_head.model_copy(
            update={
                "text": altered_text,
                "text_sha256": hashlib.sha256(altered_text.encode("utf-8")).hexdigest(),
            }
        )
        altered_blocks = tuple(
            altered_warm_head if b.block_id == warm_head.block_id else b for b in blocks
        )
        altered_registry = p.Registry((rev,), (struct.dependency,), altered_blocks)
        altered = navigate_section(rev, altered_registry, altered_blocks, target, GRANTS_OK)
        assert altered.contents[-1].text == "# Heating [status](#warmup)\n"
        assert altered.navigation_fingerprint != base.navigation_fingerprint

        # A changed destination record changes the identity and moves the
        # reference to the explicit missing refusal (the prepared
        # destination bodies shrink accordingly).
        moved_text = '<a id="warmup-two"></a>\n'
        moved_decl = warm_decl.model_copy(
            update={
                "text": moved_text,
                "text_sha256": hashlib.sha256(moved_text.encode("utf-8")).hexdigest(),
            }
        )
        moved_blocks = tuple(
            moved_decl if b.block_id == warm_decl.block_id else b for b in blocks
        )
        moved_registry = p.Registry((rev,), (struct.dependency,), moved_blocks)
        moved = navigate_section(rev, moved_registry, moved_blocks, target, GRANTS_OK)
        assert [r.name for r in moved.references] == ["calibration", "calibration"]
        assert [(r.reason, r.name) for r in moved.refusals] == [
            ("reference destination missing", "warmup")
        ]
        assert [b.block_id for b in moved.destination_bodies] == [
            b.block_id for b in base.destination_bodies if b is not warm_decl
        ]
        assert moved.navigation_fingerprint != base.navigation_fingerprint
    finally:
        store.close()
        renamed_store.close()
