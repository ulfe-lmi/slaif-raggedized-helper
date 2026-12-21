"""Focused witness for deterministic original section selection
(order PAR-010-SECTION-SELECTION-A).

ONE actual combined seam over a real owned Markdown original: owned
manifest -> OriginalStore -> real structured text extraction ->
provenance.Registry with a same-revision second extraction ->
deterministic chunk-counter fixture chunks -> select_section (exact
ordered complete sequence verification, established scope and exact
fragment binding, all-labels reader authorization, canonical original
heading hierarchy, one coherent original section).

No dispatch: the selector never constructs a generation request and no
server exists in this file; the oversized whole parent is observed as a
refusal of the established ParentRequestBuilder entry under the
configured budget. No rendered token observation: the supplied
whitespace-split counter serves only the deterministic chunk fixture as
SUPPLIED_UNVERIFIED counts, and the selection performs no counting.

Acceptance coverage (order criteria 1-4):

- criterion 1: the supplied ordered view must be the exact ordered
  complete revision + extraction of the bound target (the established
  whole-parent completeness semantics); a different extraction of the
  same revision cannot enter the sequence or the target; the stable
  scope remains subject to the all-labels reader authorization; a
  differing claimed target heading path is rejected;
- criterion 2: the run starts with the nearest containing original
  heading, retains the preceding original blocks within that section,
  ends before the next original heading at the same or shallower
  level, and returns the exact original ancestor heading records in
  order along with the selection identity and the admitted scope; an
  actual pre-heading original prefix is an explicit leading run;
  incomplete or reordered supplied sequences and targets spanning
  incompatible sections are refused; original bytes only, no generated
  rows;
  the ancestor records are derived with actual heading levels (a
  skipped level never retains a peer) while the claimed heading path
  comparison keeps the existing bundle depth-indexed semantics; the
  selection fingerprint binds the exact selected and ancestor content
  and anchors, so changed selected original bytes in an independently
  validated registry snapshot invalidate it with the target retained;
  malformed nominal shapes on the typed public seam are refused with
  the existing fixed reasons before access;
- criterion 3: the real owned Markdown original proves an oversized
  whole parent (the whole-parent budget refusal) alongside the valid
  selection of an intact section; earlier source material within the
  target section survives and adjacent sibling sections are excluded;
  heading disagreement, reordered or incomplete rows, foreign
  extraction, and pre-heading or incompatible multi-fragment targets
  are covered;
- criterion 4: one focused boxed test file on the canonical .venv with
  a private owned fixture root (boxed at the ordered invocation: one
  thread, wall 120 s, CPU 60 s, address space 1 GiB); scoped Ruff. The
  missing TOC/reference extraction seam is retained explicitly:
  headings are the original kind='heading' block records only, and no
  table-of-contents or reference rows are invented. No section
  dispatch, no rendered token observation, no production data or
  installed model, no readiness claim.

All synthetic and offline: no dispatch, no external network, product
services, real keys, GPU or model downloads.
"""

from __future__ import annotations

import hashlib
import json
import os
import re

import pytest

from slaif_raggedized_helper import chunking, provenance_records as p, structured_text as st
from slaif_raggedized_helper.context_generation import (
    ANNOTATION_INSTRUCTION_V1,
    ANNOTATION_TEMPLATE_ID_V1,
    ContextualizationError,
    ParentRequestBuilder,
    Sampling,
)
from slaif_raggedized_helper.context_sections import SectionSelection, select_section
from slaif_raggedized_helper.schema import Capability, ModelIdentity
from slaif_raggedized_helper.source_admission import OriginalStore, parse_manifest

MODEL_NAME = "synthetic-qwen"
TEMPLATE_ID = ANNOTATION_TEMPLATE_ID_V1
INSTRUCTION = ANNOTATION_INSTRUCTION_V1
SAMPLING = Sampling(temperature=0.2, top_p=0.9)
MODEL = ModelIdentity(
    name=MODEL_NAME,
    adapter="gateway-responses",
    revision="fixture",
    declared_capabilities=frozenset({Capability.TEXT, Capability.JSON_MODE}),
)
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


# Real owned Markdown original: an actual pre-heading original prefix,
# then five original headings of mixed levels opening five coherent
# sections (~860 words of distinct, non-procedural prose). No
# warning/prerequisite/procedure/table/fence triggers.
DOC_LONG = (
    sentence(40, "intro")
    + "\n\n"
    + "# Setup\n"
    + "\n"
    + sentence(120, "setup")
    + "\n\n"
    + sentence(120, "setup2")
    + "\n\n"
    + "## Preparation\n"
    + "\n"
    + sentence(120, "prep")
    + "\n\n"
    + "# Calibration\n"
    + "\n"
    + sentence(120, "calib")
    + "\n\n"
    + "## Warmup\n"
    + "\n"
    + sentence(60, "warm")
    + "\n\n"
    + sentence(100, "warm2")
    + "\n\n"
    + "# Verification\n"
    + "\n"
    + sentence(120, "verify")
    + "\n\n"
    + sentence(120, "verify2")
    + "\n"
)

# Real owned Markdown original with a skipped heading level: an H1
# opens the document, then two H3 siblings with no H2 between them.
DOC_SKIPPED = (
    "# Engine\n"
    + "\n"
    + sentence(30, "engine")
    + "\n\n"
    + "### First sibling\n"
    + "\n"
    + sentence(30, "sib1")
    + "\n\n"
    + "### Second sibling\n"
    + "\n"
    + sentence(30, "sib2")
    + "\n"
)


def make_counters():
    """The existing deterministic chunk-counter fixture (006): whitespace-
    split SUPPLIED_UNVERIFIED counts; not a qualified tokenizer."""
    return chunking.Counters(
        "body-fixture",
        "representation-fixture",
        "pair-fixture",
        lambda t: len(t.split()),
        lambda t: len(t.split()),
        lambda q, t: len(q.split()) + len(t.split()) + 3,
    )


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
        policy_id=p.policy_id("owned-section-selection-policy"),
        fragments=fragments,
        text=text,
        text_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
        heading_path=heading_path,
    )
    return placeholder.model_copy(update={"chunk_id": p.chunk_id(placeholder)})


def make_builder(registry, *, grants=GRANTS_OK, max_parent_bytes=None):
    kwargs = dict(
        grants=grants,
        restrictions=None,
        model=MODEL,
        template_id=TEMPLATE_ID,
        instruction=INSTRUCTION,
        sampling=SAMPLING,
        deadline_seconds=30.0,
    )
    if max_parent_bytes is not None:
        kwargs["max_parent_bytes"] = max_parent_bytes
    return ParentRequestBuilder(registry, **kwargs)


def build_journey(tmp_path):
    """ONE owned journey: Markdown original -> store -> real structured
    text extraction -> registry (plus a same-revision second
    extraction) -> deterministic fixture chunks."""
    os.chmod(tmp_path, 0o700)  # private owned fixture root
    root = tmp_path / "root"
    root.mkdir()
    raw = DOC_LONG.encode("utf-8")
    (root / "long").write_bytes(raw)
    sources = parse_manifest(
        json.dumps(
            dict(
                schema_version=1,
                sources=[
                    dict(
                        logical_id="long",
                        relative_path="long",
                        display_uri="urn:owned-long",
                        corpus="ctx",
                        access_labels=["internal", "restricted"],
                        processing_approved=True,
                        redistribution_rights="allowed",
                        media_type="text/markdown",
                        version="1",
                        size=len(raw),
                        sha256=hashlib.sha256(raw).hexdigest(),
                    )
                ],
            )
        ).encode()
    ).sources
    store = OriginalStore(tmp_path / "store")
    rev = store.admit(root, sources[0])
    struct = st.extract(store, rev.revision_id)
    blocks = struct.blocks

    # The pinned owned document shape: 27 ordered original blocks over
    # the five original headings, and the deterministic 18-chunk split
    # under the 100-word target (each full paragraph, heading pair and
    # isolated blank block is pinned below through the selection).
    assert len(blocks) == 27
    assert [b.text for b in blocks if b.kind == "heading"] == [
        "# Setup\n",
        "## Preparation\n",
        "# Calibration\n",
        "## Warmup\n",
        "# Verification\n",
    ]

    second_dependency = p.Dependency(
        schema_version=1,
        revision_id=rev.revision_id,
        extraction_id=p.extraction_id("owned-long-second-extraction"),
        definition="owned-long-second-extraction",
    )
    second_blocks = tuple(
        block.model_copy(
            update={
                "extraction_id": second_dependency.extraction_id,
                # block IDs are registry-global; a second extraction of
                # the same revision carries its own records.
                "block_id": "s2-" + block.block_id,
            }
        )
        for block in blocks
    )
    registry = p.Registry(
        (rev,),
        (struct.dependency, second_dependency),
        blocks + second_blocks,
    )
    policy = chunking.Policy(target=100, soft_max=200, pair_max=500, query_reserve=8)
    result = chunking.build(registry, blocks, make_counters(), "hello", policy)
    assert len(result.chunks) == 18
    return store, rev, struct, second_dependency, registry, result


def build_skipped_journey(tmp_path):
    """Owned skipped-level journey: an H1, then two H3 siblings (no
    H2), over a real owned Markdown original."""
    os.chmod(tmp_path, 0o700)  # private owned fixture root
    root = tmp_path / "root"
    root.mkdir()
    raw = DOC_SKIPPED.encode("utf-8")
    (root / "skipped").write_bytes(raw)
    sources = parse_manifest(
        json.dumps(
            dict(
                schema_version=1,
                sources=[
                    dict(
                        logical_id="skipped",
                        relative_path="skipped",
                        display_uri="urn:owned-skipped",
                        corpus="ctx",
                        access_labels=["internal", "restricted"],
                        processing_approved=True,
                        redistribution_rights="allowed",
                        media_type="text/markdown",
                        version="1",
                        size=len(raw),
                        sha256=hashlib.sha256(raw).hexdigest(),
                    )
                ],
            )
        ).encode()
    ).sources
    store = OriginalStore(tmp_path / "store")
    rev = store.admit(root, sources[0])
    struct = st.extract(store, rev.revision_id)
    blocks = struct.blocks
    # The pinned skipped-level shape: 11 ordered original blocks over
    # H1, H3 and H3.
    assert len(blocks) == 11
    assert [b.text for b in blocks if b.kind == "heading"] == [
        "# Engine\n",
        "### First sibling\n",
        "### Second sibling\n",
    ]
    registry = p.Registry((rev,), (struct.dependency,), blocks)
    return store, rev, struct, registry


def named_blocks(blocks):
    def heading(text):
        for b in blocks:
            if b.kind == "heading" and b.text == text:
                return b
        raise AssertionError(text)

    def prefix(text):
        for b in blocks:
            if b.text.startswith(text):
                return b
        raise AssertionError(text)

    return dict(
        intro=prefix("intro0000"),
        setup_head=heading("# Setup\n"),
        setup=prefix("setup0000"),
        setup2=prefix("setup2000"),
        prep_head=heading("## Preparation\n"),
        prep=prefix("prep0000"),
        calib_head=heading("# Calibration\n"),
        calib=prefix("calib0000"),
        warm_head=heading("## Warmup\n"),
        warm=prefix("warm0000"),
        warm2=prefix("warm2000"),
        ver_head=heading("# Verification\n"),
        verify=prefix("verify0000"),
        verify2=prefix("verify2000"),
    )


def chunk_with(chunks, text_prefix):
    for chunk in chunks:
        if any(
            isinstance(f, p.SourceFragment) and f.copied_text.startswith(text_prefix)
            for f in chunk.fragments
        ):
            return chunk
    raise AssertionError(text_prefix)


def fragment_block_ids(chunk):
    return [f.block_id for f in chunk.fragments if isinstance(f, p.SourceFragment)]


def test_intact_section_selection_witness(tmp_path):
    store, rev, struct, _second, registry, result = build_journey(tmp_path)
    try:
        blocks = struct.blocks
        names = named_blocks(blocks)
        extraction_id = struct.dependency.extraction_id
        chunks = result.chunks

        target = chunk_with(chunks, "warm2000")
        # Pinned fixture shape: the late Warmup target holds the second
        # Warmup paragraph (plus at most its trailing blank block); the
        # section heading and the earlier paragraph sit in the previous
        # chunk, so the selection must retain them from the section.
        target_fragment_ids = set(fragment_block_ids(target))
        assert names["warm2"].block_id in target_fragment_ids
        assert names["warm"].block_id not in target_fragment_ids
        assert names["warm_head"].block_id not in target_fragment_ids
        warm_head_target = chunk_with(chunks, "warm0000")
        assert names["warm_head"].block_id in fragment_block_ids(warm_head_target)
        assert names["warm"].block_id in fragment_block_ids(warm_head_target)

        # Criterion 3 (oversized whole parent): the real owned Markdown
        # original exceeds the configured parent budget, and the
        # established whole-parent entry refuses with zero dispatch.
        parent_text_bytes = sum(len(b.text.encode("utf-8")) for b in blocks)
        assert parent_text_bytes > 1000
        builder = make_builder(registry, max_parent_bytes=1000)
        with pytest.raises(ContextualizationError, match="^parent budget exceeded$"):
            builder.build_request(rev.revision_id, extraction_id, blocks, target)
        # The default structural budget covers the complete parent.
        built = make_builder(registry).build_request(rev.revision_id, extraction_id, blocks, target)
        assert 1000 < built.parent.serialization_bytes <= 65_536

        # Criterion 2: the valid selection of the intact Warmup section,
        # observed alongside the refusal.
        warm_sel = select_section(registry, blocks, target, GRANTS_OK)
        assert isinstance(warm_sel, SectionSelection)
        assert (warm_sel.revision_id, warm_sel.extraction_id) == (
            rev.revision_id,
            extraction_id,
        )
        # The admitted scope is the stable one from the exact binding.
        assert warm_sel.scope == registry.bind_chunk(target)
        assert warm_sel.scope.labels == ("internal", "restricted")
        assert warm_sel.opening_block is names["warm_head"]
        assert warm_sel.ancestors == (names["calib_head"],)
        run_end = blocks.index(names["ver_head"])
        assert tuple(warm_sel.selected) == blocks[blocks.index(names["warm_head"]) : run_end]
        # Earlier source material within the target section survives in
        # the selection although it is not in the target.
        assert names["warm"].block_id in [b.block_id for b in warm_sel.selected]
        # Adjacent sibling sections remain excluded.
        selected_ids = [b.block_id for b in warm_sel.selected]
        for excluded in ("calib", "verify", "verify2", "setup", "prep"):
            assert names[excluded].block_id not in selected_ids
        # Original bytes only, no generated rows: every selected record
        # is an original native block whose exact text bytes occur in
        # the owned original.
        doc_bytes = DOC_LONG.encode("utf-8")
        for block in warm_sel.selected:
            assert type(block) is p.Block
            assert block.origin == "native"
            assert block.text.encode("utf-8") in doc_bytes

        # Selection identity: stable across calls, distinct across
        # targets (the identity binds the admitted target chunk).
        again = select_section(registry, blocks, target, GRANTS_OK)
        assert again.selection_fingerprint == warm_sel.selection_fingerprint
        assert warm_sel.selection_fingerprint.startswith("sha256:")
        warm_head_sel = select_section(registry, blocks, warm_head_target, GRANTS_OK)
        assert tuple(warm_head_sel.selected) == tuple(warm_sel.selected)
        assert warm_head_sel.selection_fingerprint != warm_sel.selection_fingerprint

        # A heading record as a target fragment selects its own section.
        assert warm_head_sel.opening_block is names["warm_head"]
        assert warm_head_sel.ancestors == (names["calib_head"],)

        # Criterion 1: the Setup run opens at a top-level heading (no
        # ancestors) and ends before the next same-level heading,
        # retaining its subsection.
        setup_sel = select_section(registry, blocks, chunk_with(chunks, "setup0000"), GRANTS_OK)
        assert setup_sel.opening_block is names["setup_head"]
        assert setup_sel.ancestors == ()
        assert (
            tuple(setup_sel.selected)
            == blocks[blocks.index(names["setup_head"]) : blocks.index(names["calib_head"])]
        )
        setup_ids = [b.block_id for b in setup_sel.selected]
        assert names["prep_head"].block_id in setup_ids
        assert names["prep"].block_id in setup_ids
        assert names["calib"].block_id not in setup_ids

        # Criterion 2: an actual pre-heading original prefix is an
        # explicit leading run (no containing original heading).
        intro_target = chunk_with(chunks, "intro0000")
        assert intro_target.heading_path == ()
        intro_sel = select_section(registry, blocks, intro_target, GRANTS_OK)
        assert intro_sel.opening_block is None
        assert intro_sel.ancestors == ()
        assert tuple(intro_sel.selected) == blocks[: blocks.index(names["setup_head"])]
    finally:
        store.close()


def test_sequence_integrity_refusals(tmp_path):
    store, rev, struct, second_dependency, registry, result = build_journey(tmp_path)
    try:
        blocks = struct.blocks
        target = chunk_with(result.chunks, "warm2000")

        # Incomplete supplied window: the empty view and a contiguous
        # subset are refused with the fixed input-free reason.
        with pytest.raises(ContextualizationError, match="^section sequence out of bounds$"):
            select_section(registry, (), target, GRANTS_OK)
        with pytest.raises(ContextualizationError, match="^section sequence incomplete$"):
            select_section(registry, blocks[:13], target, GRANTS_OK)

        # Reordered supplied rows: two adjacent records swapped.
        swapped = blocks[:3] + (blocks[4], blocks[3]) + blocks[5:]
        with pytest.raises(ContextualizationError, match="^section sequence incomplete$"):
            select_section(registry, swapped, target, GRANTS_OK)

        # A same-revision block of the second extraction cannot enter
        # the sequence: the ordered view keeps registry order but the
        # final record is the copied block of the second extraction.
        second_blocks = tuple(
            b
            for b in registry._blocks.values()
            if b.extraction_id == second_dependency.extraction_id
        )
        assert len(second_blocks) == len(blocks)
        mixed = blocks[:26] + (second_blocks[26],)
        with pytest.raises(ContextualizationError, match="^section sequence incomplete$"):
            select_section(registry, mixed, target, GRANTS_OK)

        # A target of the second extraction cannot enter with the
        # primary view: the complete selection for the target's exact
        # extraction is the second extraction's own records.
        second_target = manual_chunk(
            (second_blocks[blocks.index(named_blocks(blocks)["warm2"])],),
            ("# Calibration\n", "## Warmup\n"),
            revision_id=rev.revision_id,
            extraction_id=second_dependency.extraction_id,
        )
        assert registry.bind_chunk(second_target).revision_id == rev.revision_id
        with pytest.raises(ContextualizationError, match="^section sequence incomplete$"):
            select_section(registry, blocks, second_target, GRANTS_OK)
    finally:
        store.close()


def test_selection_boundary_refusals(tmp_path):
    store, rev, struct, _second, registry, result = build_journey(tmp_path)
    try:
        blocks = struct.blocks
        names = named_blocks(blocks)
        paths = derived_paths(blocks)
        extraction_id = struct.dependency.extraction_id
        target = chunk_with(result.chunks, "warm2000")

        # A target whose original fragments sit in two different
        # sections (Warmup and Verification).
        cross = manual_chunk(
            (names["warm2"], names["verify"]),
            paths[names["warm2"].block_id],
            revision_id=rev.revision_id,
            extraction_id=extraction_id,
        )
        with pytest.raises(ContextualizationError, match="^target spans incompatible sections$"):
            select_section(registry, blocks, cross, GRANTS_OK)

        # A pre-heading fragment plus a section fragment: the leading
        # run and the Setup section are incompatible sections.
        leading_cross = manual_chunk(
            (names["intro"], names["setup"]),
            paths[names["setup"].block_id],
            revision_id=rev.revision_id,
            extraction_id=extraction_id,
        )
        with pytest.raises(ContextualizationError, match="^target spans incompatible sections$"):
            select_section(registry, blocks, leading_cross, GRANTS_OK)

        # A differing claimed target heading path (the record is
        # re-identified so the exact binding still holds).
        forged_path = target.model_copy(update={"heading_path": ("# Setup\n",)})
        forged_path = forged_path.model_copy(update={"chunk_id": p.chunk_id(forged_path)})
        with pytest.raises(ContextualizationError, match="^target heading path mismatch$"):
            select_section(registry, blocks, forged_path, GRANTS_OK)

        # Stable scope remains subject to the all-labels authorization:
        # the granted labels lack 'restricted', so the admitted scope is
        # refused although the target binds in the registry.
        with pytest.raises(ContextualizationError, match="^scope refused$"):
            select_section(registry, blocks, target, GRANTS_NARROW)

        # A forged content hash fails the exact registry fragment
        # binding before any selection work.
        forged_hash = target.model_copy(update={"text_sha256": "0" * 64})
        with pytest.raises(ContextualizationError, match="^target chunk binding refused$"):
            select_section(registry, blocks, forged_hash, GRANTS_OK)

        # Malformed nominal shapes on the typed public seam are refused
        # with the existing fixed reasons before any access.
        with pytest.raises(ContextualizationError, match="^section sequence out of bounds$"):
            select_section("not a registry", blocks, target, GRANTS_OK)
        with pytest.raises(ContextualizationError, match="^section sequence out of bounds$"):
            select_section(registry, list(blocks), target, GRANTS_OK)
        with pytest.raises(ContextualizationError, match="^target chunk binding refused$"):
            select_section(registry, blocks, "not a chunk", GRANTS_OK)
        with pytest.raises(ContextualizationError, match="^scope refused$"):
            select_section(registry, blocks, target, "not grants")
        with pytest.raises(ContextualizationError, match="^scope refused$"):
            select_section(registry, blocks, target, GRANTS_OK, "not restrictions")
    finally:
        store.close()


def test_skipped_level_ancestor_chain(tmp_path):
    store, rev, struct, registry = build_skipped_journey(tmp_path)
    try:
        blocks = struct.blocks

        def heading(text):
            for b in blocks:
                if b.kind == "heading" and b.text == text:
                    return b
            raise AssertionError(text)

        engine_head = heading("# Engine\n")
        first_head = heading("### First sibling\n")
        second_head = heading("### Second sibling\n")
        sib2 = next(b for b in blocks if b.text.startswith("sib20000"))
        paths = derived_paths(blocks)

        # The bundle path is depth-indexed and retains the peer after a
        # skipped heading level (custody/legacy compatibility with the
        # existing structured bundle and the chunk heading_path).
        assert paths[sib2.block_id] == (
            engine_head.text,
            first_head.text,
            second_head.text,
        )
        target = manual_chunk(
            (sib2,),
            paths[sib2.block_id],
            revision_id=rev.revision_id,
            extraction_id=struct.dependency.extraction_id,
        )
        sel = select_section(registry, blocks, target, GRANTS_OK)
        # The selected ancestor records use actual levels: the second
        # H3 has only the H1 as its ancestor; the first H3 is a sibling
        # and is excluded from both the chain and the selection.
        assert sel.opening_block is second_head
        assert sel.ancestors == (engine_head,)
        assert first_head.block_id not in [b.block_id for b in sel.ancestors]
        assert first_head.block_id not in [b.block_id for b in sel.selected]
        assert tuple(sel.selected) == blocks[blocks.index(second_head) :]
    finally:
        store.close()


def test_selection_fingerprint_content_invalidation(tmp_path):
    store, rev, struct, _second, registry, result = build_journey(tmp_path)
    try:
        blocks = struct.blocks
        names = named_blocks(blocks)
        target = chunk_with(result.chunks, "warm2000")
        base_sel = select_section(registry, blocks, target, GRANTS_OK)

        # A second independently validated Registry snapshot over the
        # same owned target and block IDs, with changed selected
        # original bytes (the retained earlier in-section paragraph);
        # no broader registry edit.
        altered_text = names["warm"].text + " altered"
        altered_warm = names["warm"].model_copy(
            update={
                "text": altered_text,
                "text_sha256": hashlib.sha256(altered_text.encode("utf-8")).hexdigest(),
            }
        )
        altered_blocks = tuple(
            altered_warm if b.block_id == names["warm"].block_id else b for b in blocks
        )
        altered_registry = p.Registry((rev,), (struct.dependency,), altered_blocks)
        altered_sel = select_section(altered_registry, altered_blocks, target, GRANTS_OK)

        # Same section shape and retained target identity, different
        # original bytes: the selection fingerprint must invalidate.
        assert altered_sel.opening_block == names["warm_head"]
        assert altered_sel.ancestors == (names["calib_head"],)
        assert altered_sel.selection_fingerprint != base_sel.selection_fingerprint
        again = select_section(altered_registry, altered_blocks, target, GRANTS_OK)
        assert again.selection_fingerprint == altered_sel.selection_fingerprint
        assert again.selection_fingerprint != base_sel.selection_fingerprint
    finally:
        store.close()
