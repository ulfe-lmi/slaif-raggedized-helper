"""Focused witness for the bounded section request and exact support admission
(order PAR-010-SECTION-REQUEST-A).

ONE actual combined seam over genuine owned Markdown originals: owned
manifest -> OriginalStore -> real structured text extraction ->
provenance.Registry -> deterministic manual target chunks ->
ParentRequestBuilder.build_adapted_request (the actual configured builder
validates the original identity, the target binding, the access boundary
and the complete registered sequence BEFORE choosing a smaller view; only
an actual whole-parent structural overflow selects the section path; the
real unchanged navigator runs on the exact admitted original) -> the exact
contextualization result validator (a pure pre-admission reconstruction of
the exact aligned nominal request through the same adaptive entry; support
bound to the original sections or referenced fact blocks actually exposed
and available under the selected scope).

No dispatch: the builder and the validator perform no gateway call and no
server exists in this file. No rendered token observation: admission is
the exact UTF-8 structural byte count against the explicit whole-parent
budget and the explicit structural section envelope; byte budgets are not
token observations, supplied chunk counts keep their SUPPLIED_UNVERIFIED
provenance and installed token accounting is a separate gate. No
previously generated annotation becomes input: every admitted
serialization is built only from exact original block text.

Acceptance coverage (order criteria 1-4):

- criterion 1: the whole-parent case stays byte-identical to the legacy
  entry; only the actual whole-parent structural overflow selects the
  section path; unsupported input, omitted blocks, a mismatched source, a
  denied scope and a foreign extraction cannot select a smaller view; an
  unresolved or ambiguous supported reference prevents section request
  admission;
- criterion 2: the section construction states section_plus_references and
  includes the exact original title provenance, the selected section, the
  heading hierarchy, the extracted contents and the deduplicated
  explicitly referenced originals; the stable admitted section prefix and
  the repeated target stay separate; the whole-parent limits and the new
  structural section envelope are explicit; the exact source text is
  retained and any overflow refuses without trimming; the distinct section
  mode and exact admitted serialization are bound to the new generation
  identity; ordered source and scope are preserved;
- criterion 3: the exact aligned nominal request is reconstructed from
  current trusted builder inputs before result validation; support is
  bound to the original sections or referenced fact blocks actually
  exposed and available under the selected scope; the contents and title
  guide navigation and a contents label alone cannot qualify hidden
  factual support; a previous outside-section, wrong-version or
  excluded-original witness stays refused while the actually included
  explicit reference is accepted when the normal validator rules pass; no
  stale or caller-supplied mode or view becomes authority;
- criterion 4: a genuine admitted Markdown original with real sections and
  the exact target; one still-fitting whole-parent request compared
  byte-for-byte to the legacy entry; an otherwise eligible oversized
  original selecting the complete coherent section and an exact referenced
  fact beyond it; explicit mode, exact prefix contents and support
  accountability through the normal validator; unsupported or missing
  reference, unauthorized/incomplete parent, excluded original support,
  changed reference content and structural overflow exercised. The fixture
  uses no external service.

All synthetic and offline: no dispatch, no external network, product
services, real keys, GPU or model downloads.
"""

from __future__ import annotations

import hashlib
import json
import os
import re

import pytest

from slaif_raggedized_helper import context_validation as cv
from slaif_raggedized_helper import provenance_records as p, structured_text as st
from slaif_raggedized_helper.context_generation import (
    ANNOTATION_INSTRUCTION_V1,
    ANNOTATION_TEMPLATE_ID_V1,
    DEFAULT_MAX_PARENT_BYTES,
    DEFAULT_MAX_SECTION_BYTES,
    ContextualizationError,
    ParentAnnotationRequest,
    ParentRequestBuilder,
    Sampling,
    SectionAnnotationRequest,
    generation_fingerprint,
    parent_fingerprint,
    parent_serialization,
    section_generation_fingerprint,
    section_serialization,
    section_view_fingerprint,
    target_serialization,
)
from slaif_raggedized_helper.context_navigation import navigate_section
from slaif_raggedized_helper.schema import (
    MAX_INPUT_CHARS,
    Capability,
    CompletionOutcome,
    GeneratorResult,
    ModelIdentity,
    TextItem,
)
from slaif_raggedized_helper.source_admission import (
    OriginalStore,
    Revision,
    Source,
    parse_manifest,
)

TEMPLATE_ID = ANNOTATION_TEMPLATE_ID_V1
INSTRUCTION = ANNOTATION_INSTRUCTION_V1
SAMPLING = Sampling(temperature=0.2, top_p=0.9)
MODEL = ModelIdentity(
    name="synthetic-qwen",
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


# A genuine admitted Markdown original that fits the default whole-parent
# budget: real sections, one anchor declaration and one authentic body
# link whose destination sits in the other section.
DOC_SMALL = (
    "# Small guide\n"
    "\n"
    + sentence(30, "sintro")
    + "\n"
    "\n"
    + "## Part one\n"
    "\n"
    + '<a id="one"></a>\n'
    "\n"
    + "See the [part two note](#two) for the rest.\n"
    "\n"
    + sentence(40, "sone")
    + "\n"
    "\n"
    + "# Part two\n"
    "\n"
    + '<a id="two"></a>\n'
    "\n"
    + sentence(30, "stwo")
    + "\n"
)


def doc_req():
    # A genuine admitted Markdown original that is otherwise eligible and
    # whose complete parent serialization exceeds the default whole-parent
    # structural budget: a small coherent Calibration section (the target
    # section) with one authentic body link, a Warmup section holding the
    # referenced fact, and eight large filler sections providing the
    # overflow.
    parts = [
        "# Guide\n",
        "\n",
        sentence(500, "intro"),
        "\n",
        "\n",
        "# Calibration\n",
        "\n",
        '<a id="calibration"></a>',
        "\n",
        "\n",
        "See the [warmup pre-step](#warmup) before starting.\n",
        "\n",
        "\n",
        sentence(850, "calib"),
        "\n",
        "\n",
        "# Warmup\n",
        "\n",
        '<a id="warmup"></a>',
        "\n",
        "\n",
        sentence(350, "warm"),
        "\n",
    ]
    for j in range(8):
        parts += ["\n", f"# Fill {j}\n", "\n", sentence(800, f"fill{j:02d}"), "\n"]
    return "".join(parts)


DOC_REQ = doc_req()

# A small original whose selected material carries a grammar-conforming
# link with a missing destination (an unresolved supported reference).
DOC_MISS = (
    "# Miss\n"
    "\n"
    + '<a id="ok"></a>\n'
    "\n"
    + "A [good link](#ok) and a [gone link](#nowhere) here.\n"
    "\n"
    + sentence(200, "missbody")
    + "\n"
    "\n"
    + "# Tail\n"
    + "\n"
    + sentence(100, "misstail")
    + "\n"
)

# A small original whose selected material references a name with two
# matching declarations (an ambiguous supported reference).
DOC_AMB = (
    "# Amb\n"
    "\n"
    + '<a id="dup"></a>\n'
    "\n"
    + "A [dup link](#dup) here.\n"
    "\n"
    + sentence(200, "ambbody")
    + "\n"
    "\n"
    + "# Other\n"
    "\n"
    + '<a id="dup"></a>\n'
    "\n"
    + sentence(100, "ambother")
    + "\n"
)

# A single-section original: one paragraph, no headings at all (the
# selected leading run covers every original block).
DOC_NONES = sentence(300, "nones") + "\n"

# A small distinct original for the excluded-original witness.
DOC_OTHER = "# Other doc\n" + "\n" + sentence(40, "other") + "\n"


def build_req(tmp_path, name, doc, *, title="Owned section guide"):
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
        title=title,
    )
    sources = parse_manifest(
        json.dumps(dict(schema_version=1, sources=[source])).encode()
    ).sources
    store = OriginalStore(tmp_path / name / "store")
    rev = store.admit(root, sources[0])
    struct = st.extract(store, rev.revision_id)
    registry = p.Registry((rev,), (struct.dependency,), struct.blocks)
    return store, rev, struct, registry


def build_two_doc_journey(tmp_path):
    """The oversized admitted original plus a distinct excluded original."""
    store_a, rev_a, struct_a, _ = build_req(tmp_path, "req2", DOC_REQ)
    store_b, rev_b, struct_b, _ = build_req(tmp_path, "req2other", DOC_OTHER)
    registry = p.Registry(
        (rev_a, rev_b),
        (struct_a.dependency, struct_b.dependency),
        struct_a.blocks + struct_b.blocks,
    )
    return store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry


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
        policy_id=p.policy_id("owned-section-request-policy"),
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


def make_pdf_revision():
    """A well-formed admitted revision of an unsupported source medium."""
    raw = b"owned synthetic original for the media gate test\n"
    source = Source(
        logical_id="owned-media-doc",
        relative_path="doc.pdf",
        display_uri="urn:owned-media",
        corpus="ctx",
        access_labels=("internal",),
        processing_approved=True,
        redistribution_rights="allowed",
        media_type="application/pdf",
        size=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
        version="1",
    )
    return Revision(
        schema_version=1,
        revision_id=p.fingerprint(
            {"version": 1, "kind": "source-revision", "source": source.model_dump()}
        ),
        source=source,
        blob=source.sha256,
    )


def make_builder(registry, *, grants=GRANTS_OK, restrictions=None,
                 sampling=SAMPLING, max_parent_bytes=None, max_section_bytes=None):
    kwargs = dict(
        grants=grants,
        restrictions=restrictions,
        model=MODEL,
        template_id=TEMPLATE_ID,
        instruction=INSTRUCTION,
        sampling=sampling,
        deadline_seconds=30.0,
    )
    if max_parent_bytes is not None:
        kwargs["max_parent_bytes"] = max_parent_bytes
    if max_section_bytes is not None:
        kwargs["max_section_bytes"] = max_section_bytes
    return ParentRequestBuilder(registry, **kwargs)


def make_result(request, context, supports):
    """One controlled terminal result matched to the actual request ID."""
    return GeneratorResult(
        request_id=request.request_id,
        outcome=CompletionOutcome.TERMINAL,
        text=json.dumps(
            {
                "context": context,
                "support_block_ids": supports,
                "needs_review": False,
            }
        ),
        attempts=1,
    )


def req_target(blocks, rev, struct, prefix="See the [warmup pre-step]"):
    note = block_by_prefix(blocks, prefix)
    return note, manual_chunk(
        (note,),
        derived_paths(blocks)[note.block_id],
        revision_id=rev.revision_id,
        extraction_id=struct.dependency.extraction_id,
    )


def test_whole_parent_request_stays_byte_identical(tmp_path):
    store, rev, struct, registry = build_req(tmp_path, "small", DOC_SMALL)
    try:
        blocks = struct.blocks
        rev_id, ext_id = rev.revision_id, struct.dependency.extraction_id
        # The small original fits the default whole-parent budget.
        parent_text = parent_serialization(rev_id, ext_id, blocks)
        assert len(parent_text.encode("utf-8")) < DEFAULT_MAX_PARENT_BYTES
        note = block_by_prefix(blocks, "See the [part two note]")
        target = manual_chunk(
            (note,),
            derived_paths(blocks)[note.block_id],
            revision_id=rev_id,
            extraction_id=ext_id,
        )
        builder = make_builder(registry)
        legacy = builder.build_request(rev_id, ext_id, blocks, target)
        adapted = builder.build_adapted_request(rev, rev_id, ext_id, blocks, target)
        assert isinstance(adapted, ParentAnnotationRequest)
        # Byte-for-byte identical to the legacy entry.
        assert adapted.parent.serialization == legacy.parent.serialization
        assert adapted.parent.serialization == parent_text
        assert adapted.parent.serialization.startswith("slaif-parent-v1")
        assert adapted.request == legacy.request
        assert adapted.generation_fingerprint == legacy.generation_fingerprint
        assert adapted.parent.fingerprint == legacy.parent.fingerprint
    finally:
        store.close()


def test_oversized_original_selects_complete_section_request(tmp_path):
    store, rev, struct, registry = build_req(tmp_path, "req", DOC_REQ)
    try:
        blocks = struct.blocks
        rev_id, ext_id = rev.revision_id, struct.dependency.extraction_id
        # Otherwise eligible: the complete genuine original, real sections
        # and the actual whole-parent structural overflow at the default
        # budget.
        parent_bytes = len(
            parent_serialization(rev_id, ext_id, blocks).encode("utf-8")
        )
        assert parent_bytes > DEFAULT_MAX_PARENT_BYTES
        calib_head = heading_block(blocks, "# Calibration\n")
        warm_head = heading_block(blocks, "# Warmup\n")
        note, target = req_target(blocks, rev, struct)
        assert derived_paths(blocks)[note.block_id] == ("# Calibration\n",)

        builder = make_builder(registry)
        adapted = builder.build_adapted_request(rev, rev_id, ext_id, blocks, target)
        assert isinstance(adapted, SectionAnnotationRequest)
        section = adapted.section
        nav = navigate_section(rev, registry, blocks, target, GRANTS_OK)

        # The explicit mode and the exact admitted prefix: byte-identical
        # to the public serialization of the real unchanged navigator.
        prefix = adapted.request.items[0].text
        assert prefix == section.serialization == section_serialization(nav)
        assert len(adapted.request.items) == 2
        lines = prefix.splitlines()
        assert lines[0] == "slaif-section-v1"
        assert lines[1] == "mode=section_plus_references"
        assert "title_kind=source_title" in lines
        assert "title=Owned section guide" in lines
        assert section.title.kind == "source_title"
        assert section.title.title == "Owned section guide"

        # The complete coherent section: the ordered original run from the
        # opening heading to before the next same-level heading.
        assert tuple(section.selection.selected) == blocks[
            blocks.index(calib_head) : blocks.index(warm_head)
        ]
        assert section.selection.opening_block is calib_head
        assert section.selection.ancestors == ()
        assert note in section.selection.selected

        # The heading hierarchy and the extracted contents are exact.
        hierarchy_lines = [line for line in lines if line.startswith("---hierarchy ")]
        assert len(hierarchy_lines) == 1
        assert calib_head.block_id in hierarchy_lines[0]
        assert "level=1" in hierarchy_lines[0]
        assert [c.text for c in section.contents] == [
            b.text for b in blocks if b.kind == "heading"
        ]
        assert [c.level for c in section.contents] == [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]

        # The exact referenced fact beyond the selected section.
        warm_decl = block_by_prefix(blocks, '<a id="warmup">')
        assert section.destination_bodies == (warm_decl,)
        assert len(section.references) == 1
        assert section.references[0].destination_block_id == warm_decl.block_id
        assert section.references[0].destination_in_selected is False
        assert nav.refusals == ()

        # The stable admitted prefix retains the exact source text.
        for block in section.selection.selected:
            assert block.text in prefix
        assert warm_decl.text in prefix
        # The repeated target stays separate and exact.
        assert adapted.request.items[1].text == target_serialization(target)

        # Ordered source and scope preserved.
        assert (section.revision_id, section.extraction_id) == (rev_id, ext_id)
        assert section.scope == registry.bind_chunk(target)
        assert section.scope.labels == ("internal", "restricted")
        assert section.serialization_bytes == len(section.serialization.encode("utf-8"))
        assert section.serialization_bytes <= DEFAULT_MAX_SECTION_BYTES

        # The new generation identity binds the distinct section mode and
        # the exact admitted serialization.
        assert section.fingerprint == section_view_fingerprint(
            nav, section.serialization
        )
        assert adapted.generation_fingerprint == section_generation_fingerprint(
            section.fingerprint, target, MODEL, TEMPLATE_ID, INSTRUCTION, SAMPLING
        )
        assert adapted.generation_fingerprint != generation_fingerprint(
            parent_fingerprint(rev_id, ext_id, blocks),
            target, MODEL, TEMPLATE_ID, INSTRUCTION, SAMPLING,
        )
        assert adapted.request.request_id == (
            f"ctx-{adapted.generation_fingerprint.removeprefix('sha256:')[:32]}"
        )
        # Stable across calls on the same exact material; a changed
        # generation dependency invalidates only the generation identity.
        again = builder.build_adapted_request(rev, rev_id, ext_id, blocks, target)
        assert again.request == adapted.request
        assert again.section.fingerprint == section.fingerprint
        warm_builder = make_builder(registry, sampling=Sampling(temperature=0.4, top_p=0.9))
        warm = warm_builder.build_adapted_request(rev, rev_id, ext_id, blocks, target)
        assert warm.section.fingerprint == section.fingerprint
        assert warm.generation_fingerprint != adapted.generation_fingerprint
        # Paired distinct targets in the same actual section: the admitted
        # prefix is byte-identical and the section view identity is shared;
        # the target identity stays in the per-target generation identity
        # (and the derived request ID).
        calib_body = block_by_prefix(blocks, "calib0000")
        target2 = manual_chunk(
            (calib_body,),
            derived_paths(blocks)[calib_body.block_id],
            revision_id=rev_id,
            extraction_id=ext_id,
        )
        assert target2.chunk_id != target.chunk_id
        adapted2 = builder.build_adapted_request(rev, rev_id, ext_id, blocks, target2)
        assert isinstance(adapted2, SectionAnnotationRequest)
        assert adapted2.request.items[0].text == adapted.request.items[0].text
        assert adapted2.section.serialization == section.serialization
        assert adapted2.section.serialization_bytes == section.serialization_bytes
        assert adapted2.section.fingerprint == section.fingerprint
        assert adapted2.generation_fingerprint != adapted.generation_fingerprint
        assert adapted2.request.request_id != adapted.request.request_id
        assert adapted2.request.items[1].text != adapted.request.items[1].text
        # No previously generated annotation becomes input.
        assert "010a-marker" not in prefix
        assert "010a-marker" not in adapted.request.items[1].text
    finally:
        store.close()


def test_section_support_accountability_accepted(tmp_path):
    store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry = (
        build_two_doc_journey(tmp_path)
    )
    try:
        blocks = struct_a.blocks
        rev_id, ext_id = rev_a.revision_id, struct_a.dependency.extraction_id
        note, target = req_target(blocks, rev_a, struct_a)
        builder = make_builder(registry)
        adapted = builder.build_adapted_request(rev_a, rev_id, ext_id, blocks, target)
        assert isinstance(adapted, SectionAnnotationRequest)
        warm_decl = block_by_prefix(blocks, '<a id="warmup">')
        # The context is grounded in the target's own words; the support is
        # one block of the selected section plus the actually included
        # explicit reference (the referenced fact beyond the section).
        result = make_result(
            adapted.request, "warmup pre-step before starting",
            [note.block_id, warm_decl.block_id],
        )
        out = cv.validate_result(
            builder=builder,
            expected=adapted.request,
            result=result,
            original=rev_a,
            registry=registry,
            approved_blocks=blocks,
            target=target,
            grants=GRANTS_OK,
            restrictions=None,
            original_view_fingerprint=adapted.section.fingerprint,
            generation_fingerprint=adapted.generation_fingerprint,
        )
        assert out.status == "accepted"
        assert out.reason is None
        accepted = out.accepted
        assert accepted is not None
        assert accepted.context == "warmup pre-step before starting"
        assert accepted.support_block_ids == (note.block_id, warm_decl.block_id)
        assert accepted.request_id == adapted.request.request_id
        assert accepted.target_chunk_id == target.chunk_id
        assert accepted.generation_fingerprint == adapted.generation_fingerprint
        assert accepted.original_view_fingerprint == adapted.section.fingerprint
        assert accepted.enriched_scope == registry.bind_chunk(target)
        assert accepted.enriched_scope.labels == ("internal", "restricted")
        # The registry and the original target are untouched.
        assert registry.bind_chunk(target).labels == ("internal", "restricted")
        assert (
            target.text_sha256
            == hashlib.sha256(target.text.encode("utf-8")).hexdigest()
        )
    finally:
        store_a.close()
        store_b.close()


def test_section_support_boundary_refused(tmp_path):
    store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry = (
        build_two_doc_journey(tmp_path)
    )
    try:
        blocks = struct_a.blocks
        rev_id, ext_id = rev_a.revision_id, struct_a.dependency.extraction_id
        note, target = req_target(blocks, rev_a, struct_a)
        builder = make_builder(registry)
        adapted = builder.build_adapted_request(rev_a, rev_id, ext_id, blocks, target)
        assert isinstance(adapted, SectionAnnotationRequest)
        intro = block_by_prefix(blocks, "intro0000")
        guide_head = heading_block(blocks, "# Guide\n")
        other_block = max(struct_b.blocks, key=lambda b: len(b.text))
        common = dict(
            builder=builder,
            expected=adapted.request,
            original=rev_a,
            registry=registry,
            approved_blocks=blocks,
            target=target,
            grants=GRANTS_OK,
            restrictions=None,
            original_view_fingerprint=adapted.section.fingerprint,
            generation_fingerprint=adapted.generation_fingerprint,
        )

        def check(result, status, reason):
            out = cv.validate_result(result=result, **common)
            assert out.status == status
            assert out.reason == reason
            assert out.accepted is None

        # A previous outside-section witness (in the complete approved
        # view) stays refused.
        check(
            make_result(adapted.request, "warmup pre-step before starting",
                        [intro.block_id]),
            "rejected", "view",
        )
        # A contents label alone cannot qualify hidden factual support.
        check(
            make_result(adapted.request, "warmup pre-step before starting",
                        [guide_head.block_id]),
            "rejected", "view",
        )
        # An excluded original witness stays refused at the exact support
        # boundary (and the registry binding would refuse it as well).
        check(
            make_result(adapted.request, "warmup pre-step before starting",
                        [other_block.block_id]),
            "rejected", "view",
        )
        # A stale or caller-supplied mode/view is not authority: the
        # whole-parent view fingerprint of the same material is not the
        # section view identity.
        out = cv.validate_result(
            result=make_result(adapted.request, "warmup pre-step before starting",
                               [note.block_id]),
            original_view_fingerprint=parent_fingerprint(rev_id, ext_id, blocks),
            **{k: v for k, v in common.items() if k != "original_view_fingerprint"},
        )
        assert (out.status, out.reason) == ("rejected", "artifact")
        out = cv.validate_result(
            result=make_result(adapted.request, "warmup pre-step before starting",
                               [note.block_id]),
            original_view_fingerprint="sha256:" + "ab" * 32,
            **{k: v for k, v in common.items() if k != "original_view_fingerprint"},
        )
        assert (out.status, out.reason) == ("rejected", "artifact")
        # A tampered expected request is refused by the exact
        # reconstruction comparison.
        tampered = adapted.request.model_copy(
            update={
                "items": [
                    TextItem(text=adapted.request.items[0].text + " tampered"),
                    adapted.request.items[1],
                ]
            }
        )
        out = cv.validate_result(
            builder=builder,
            expected=tampered,
            result=make_result(tampered, "warmup pre-step before starting",
                               [note.block_id]),
            original=rev_a,
            registry=registry,
            approved_blocks=blocks,
            target=target,
            grants=GRANTS_OK,
            restrictions=None,
            original_view_fingerprint=adapted.section.fingerprint,
            generation_fingerprint=adapted.generation_fingerprint,
        )
        assert (out.status, out.reason) == ("rejected", "identity")
        # A forged target fails the registry binding.
        forged = target.model_copy(update={"text_sha256": "0" * 64})
        out = cv.validate_result(
            builder=builder,
            expected=adapted.request,
            result=make_result(adapted.request, "warmup pre-step before starting",
                               [note.block_id]),
            original=rev_a,
            registry=registry,
            approved_blocks=blocks,
            target=forged,
            grants=GRANTS_OK,
            restrictions=None,
            original_view_fingerprint=adapted.section.fingerprint,
            generation_fingerprint=adapted.generation_fingerprint,
        )
        assert (out.status, out.reason) == ("rejected", "binding")
    finally:
        store_a.close()
        store_b.close()


def test_changed_reference_content_refused(tmp_path):
    store, rev, struct, registry = build_req(tmp_path, "reqch", DOC_REQ)
    try:
        blocks = struct.blocks
        rev_id, ext_id = rev.revision_id, struct.dependency.extraction_id
        note, target = req_target(blocks, rev, struct)
        builder = make_builder(registry)
        built = builder.build_adapted_request(rev, rev_id, ext_id, blocks, target)
        assert isinstance(built, SectionAnnotationRequest)
        result = make_result(built.request, "warmup pre-step before starting",
                             [note.block_id])
        # The referenced fact's content changed in a new trusted registry
        # snapshot: the authoritative reconstruction no longer matches the
        # supplied construction.
        warm_decl = block_by_prefix(blocks, '<a id="warmup">')
        changed_text = '<a id="warmup"></a>\n' + sentence(10, "changed") + "\n"
        changed = warm_decl.model_copy(
            update={
                "text": changed_text,
                "text_sha256": hashlib.sha256(
                    changed_text.encode("utf-8")
                ).hexdigest(),
            }
        )
        changed_blocks = tuple(
            changed if b.block_id == warm_decl.block_id else b for b in blocks
        )
        changed_registry = p.Registry((rev,), (struct.dependency,), changed_blocks)
        builder_changed = make_builder(changed_registry)
        out = cv.validate_result(
            builder=builder_changed,
            expected=built.request,
            result=result,
            original=rev,
            registry=changed_registry,
            approved_blocks=changed_blocks,
            target=target,
            grants=GRANTS_OK,
            restrictions=None,
            original_view_fingerprint=built.section.fingerprint,
            generation_fingerprint=built.generation_fingerprint,
        )
        assert out.status == "rejected"
        assert out.reason == "identity"
        assert out.accepted is None
    finally:
        store.close()


def test_unsupported_reference_prevents_admission(tmp_path):
    # A missing destination and an ambiguous declaration both prevent the
    # section request admission; the navigator's explicit refusal records
    # are the reason.  The default-budget builders keep the whole-parent
    # entry because those small originals do not overflow it.
    for name, doc, prefix in (
        ("miss", DOC_MISS, "A [good link]"),
        ("amb", DOC_AMB, "A [dup link]"),
    ):
        store, rev, struct, registry = build_req(tmp_path, name, doc)
        try:
            blocks = struct.blocks
            rev_id, ext_id = rev.revision_id, struct.dependency.extraction_id
            note = block_by_prefix(blocks, prefix)
            target = manual_chunk(
                (note,),
                derived_paths(blocks)[note.block_id],
                revision_id=rev_id,
                extraction_id=ext_id,
            )
            # The configured whole-parent budget is exceeded.
            assert (
                len(
                    parent_serialization(rev_id, ext_id, blocks).encode("utf-8")
                )
                > 1000
            )
            builder = make_builder(registry, max_parent_bytes=1000)
            with pytest.raises(ContextualizationError, match="^section reference unresolved$"):
                builder.build_adapted_request(rev, rev_id, ext_id, blocks, target)
            nav = navigate_section(rev, registry, blocks, target, GRANTS_OK)
            assert nav.refusals
            # Without an actual overflow the section path is not selected.
            default_built = make_builder(registry).build_adapted_request(
                rev, rev_id, ext_id, blocks, target
            )
            assert isinstance(default_built, ParentAnnotationRequest)
        finally:
            store.close()


def test_smaller_view_never_selected_on_gate_refusal(tmp_path):
    store, rev, struct, registry = build_req(tmp_path, "reqgate", DOC_REQ)
    store_other, rev_other, struct_other, _ = build_req(
        tmp_path, "reqgateother", DOC_OTHER
    )
    try:
        blocks = struct.blocks
        rev_id, ext_id = rev.revision_id, struct.dependency.extraction_id
        note, target = req_target(blocks, rev, struct)
        # The genuine structural overflow condition actually holds.
        assert (
            len(parent_serialization(rev_id, ext_id, blocks).encode("utf-8"))
            > DEFAULT_MAX_PARENT_BYTES
        )
        builder = make_builder(registry)
        # Denied scope cannot select a smaller view.
        narrow = make_builder(registry, grants=GRANTS_NARROW)
        with pytest.raises(ContextualizationError, match="^scope refused$"):
            narrow.build_adapted_request(rev, rev_id, ext_id, blocks, target)
        # An omitted block (incomplete registered sequence) cannot either.
        with pytest.raises(ContextualizationError, match="^parent view incomplete$"):
            builder.build_adapted_request(rev, rev_id, ext_id, blocks[:-1], target)
        # A mismatched source (a foreign original identity) cannot.
        with pytest.raises(ContextualizationError, match="^original revision mismatch$"):
            builder.build_adapted_request(rev_other, rev_id, ext_id, blocks, target)
        # Unsupported input and a foreign extraction cannot.
        forged = target.model_copy(update={"text_sha256": "0" * 64})
        with pytest.raises(ContextualizationError, match="^target chunk binding refused$"):
            builder.build_adapted_request(rev, rev_id, ext_id, blocks, forged)
        foreign = target.model_copy(
            update={"extraction_id": p.extraction_id("foreign-extraction")}
        )
        with pytest.raises(ContextualizationError, match="^target chunk binding refused$"):
            builder.build_adapted_request(rev, rev_id, ext_id, blocks, foreign)
        with pytest.raises(ContextualizationError, match="^invalid parent request input$"):
            builder.build_adapted_request(rev, rev_id, ext_id, list(blocks), target)
        # Unsupported source media refuses before any adaptation is
        # requested.
        pdf_rev = make_pdf_revision()
        with pytest.raises(ContextualizationError, match="^scope refused$"):
            builder.build_adapted_request(pdf_rev, rev_id, ext_id, blocks, target)
        # A single-section original has no actual smaller admitted fact
        # view and cannot enter the section mode.
        store_nones, rev_nones, struct_nones, registry_nones = build_req(
            tmp_path, "reqgatenones", DOC_NONES
        )
        try:
            nb = struct_nones.blocks
            nb_target = manual_chunk(
                (nb[0],),
                derived_paths(nb)[nb[0].block_id],
                revision_id=rev_nones.revision_id,
                extraction_id=struct_nones.dependency.extraction_id,
            )
            assert (
                len(
                    parent_serialization(
                        rev_nones.revision_id,
                        struct_nones.dependency.extraction_id,
                        nb,
                    ).encode("utf-8")
                )
                > 1000
            )
            with pytest.raises(ContextualizationError, match="^section view not smaller$"):
                make_builder(registry_nones, max_parent_bytes=1000).build_adapted_request(
                    rev_nones,
                    rev_nones.revision_id,
                    struct_nones.dependency.extraction_id,
                    nb,
                    nb_target,
                )
        finally:
            store_nones.close()
    finally:
        store.close()
        store_other.close()


def test_section_envelope_exact_boundary(tmp_path):
    store, rev, struct, registry = build_req(tmp_path, "reqenv", DOC_REQ)
    try:
        blocks = struct.blocks
        rev_id, ext_id = rev.revision_id, struct.dependency.extraction_id
        note, target = req_target(blocks, rev, struct)
        parent_bytes = len(
            parent_serialization(rev_id, ext_id, blocks).encode("utf-8")
        )
        builder = make_builder(registry)
        adapted = builder.build_adapted_request(rev, rev_id, ext_id, blocks, target)
        assert isinstance(adapted, SectionAnnotationRequest)
        exact = adapted.section.serialization_bytes
        assert exact <= DEFAULT_MAX_SECTION_BYTES < DEFAULT_MAX_PARENT_BYTES
        # At the exact cap the admitted serialization is unchanged.
        at = make_builder(registry, max_section_bytes=exact).build_adapted_request(
            rev, rev_id, ext_id, blocks, target
        )
        assert at.section.serialization == adapted.section.serialization
        assert at.section.serialization_bytes == exact
        # One byte over the structural section envelope is refused without
        # trimming: a partial serialization is never returned.
        with pytest.raises(ContextualizationError, match="^section budget exceeded$"):
            make_builder(registry, max_section_bytes=exact - 1).build_adapted_request(
                rev, rev_id, ext_id, blocks, target
            )
        with pytest.raises(ContextualizationError, match="^section budget exceeded$"):
            make_builder(registry, max_section_bytes=500).build_adapted_request(
                rev, rev_id, ext_id, blocks, target
            )
        # The whole-parent limit is explicit too: covering it keeps the
        # whole-parent entry, byte-identical to the legacy construction.
        full = make_builder(registry, max_parent_bytes=parent_bytes)
        whole = full.build_adapted_request(rev, rev_id, ext_id, blocks, target)
        assert isinstance(whole, ParentAnnotationRequest)
        assert whole.parent.serialization == parent_serialization(
            rev_id, ext_id, blocks
        )
        legacy = full.build_request(rev_id, ext_id, blocks, target)
        assert whole.request == legacy.request
        # The envelope configuration boundary is fixed and input-free.
        with pytest.raises(ContextualizationError, match="^invalid builder configuration$"):
            make_builder(registry, max_section_bytes=0)
        with pytest.raises(ContextualizationError, match="^invalid builder configuration$"):
            make_builder(registry, max_section_bytes=MAX_INPUT_CHARS + 1)
    finally:
        store.close()
