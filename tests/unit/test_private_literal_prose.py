"""Literal selector coverage for structured prose and protected layout."""

from contextlib import closing
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import chunking, structured_text
from slaif_raggedized_helper.private_ranked_originals import _native_spans
from slaif_raggedized_helper.provenance_records import Registry, Separator, SourceFragment
from test_structured_text import make_store


def extract(tmp_path, text):
    store, revision = make_store(tmp_path, text.encode("utf-8"))
    with closing(store):
        return structured_text.extract(store, revision.revision_id)


def fragment(block, start=0, stop=None):
    stop = len(block.text) if stop is None else stop
    return SourceFragment(
        schema_version=1, kind="source", block_id=block.block_id,
        start=start, end=stop, copied_text=block.text[start:stop],
    )


def projected(blocks, fragments=None):
    chunk = SimpleNamespace(
        revision_id=blocks[0].revision_id,
        extraction_id=blocks[0].extraction_id,
        fragments=tuple(map(fragment, blocks)) if fragments is None else fragments,
    )
    by_id = {block.block_id: block for block in blocks}
    return tuple(
        by_id[block_id].text[start:stop] for block_id, start, stop in _native_spans(chunk, by_id)
    )


@pytest.mark.parametrize("line_end", ["\n", "\r\n"])
def test_fitted_chunk_has_eighteen_fragments_but_ten_literal_selectors(tmp_path, line_end):
    heading = "# Settings" + line_end
    paragraphs = tuple(f"Setting {index} is {index} μm.{line_end}" for index in range(9))
    gap = " \t" + line_end + line_end
    source = heading + gap.join(paragraphs)
    result = extract(tmp_path, source)
    registry = Registry((result.revision,), (result.dependency,), result.blocks)

    def length(text):
        return len(text.split()) + 2

    counters = chunking.Counters("body", "representation", "pair", length, length,
                                lambda query, text: length(query + " " + text))
    chunk, = chunking.build(registry, result.blocks, counters, "settings").chunks
    assert chunk.text == source and len(chunk.fragments) == 18
    spans = _native_spans(chunk, {block.block_id: block for block in result.blocks})
    assert spans == tuple(
        (block.block_id, 0, len(block.text)) for block in result.blocks if block.text != gap
    )
    assert projected(result.blocks, chunk.fragments) == (heading, *paragraphs)
    assert "".join(projected(result.blocks, chunk.fragments)) == heading + "".join(paragraphs)


@pytest.mark.parametrize("source", [
    "Fact.\n\n```text\n a\n\n b\n```\n\nNext.\n",
    "Fact.\n\n1. Item\n   continuation\n\nNext.\n",
    "Fact.\n\n| A | B |\n|---|---|\n|   | x |\n\nNext.\n",
    "Warning: isolate the motor first.\n\n1. Remove the cover.\n",
    "Fact.\n\u00a0\nNext.\n",
    "Fact.\n\n    indented code\n",
    "Fact.\r    verbatim\r\rOther.\r",
    "Fact.\n  \t",
])
def test_structural_and_unicode_layout_stays_literal(tmp_path, source):
    blocks = extract(tmp_path, source).blocks
    assert projected(blocks) == tuple(block.text for block in blocks)


def test_chunk_edges_and_clipped_fragments(tmp_path):
    blocks = extract(tmp_path, "\nFirst.\n \t\r\nNext.\n\n").blocks
    leading, first, gap, following, trailing = blocks
    assert projected(blocks) == (leading.text, first.text, following.text)
    assert projected((leading,)) == ()
    assert projected((first, gap, following), (
        fragment(first, stop=len(first.text) - 1), fragment(gap), fragment(following),
    )) == ("First.", gap.text, following.text)
    assert projected(blocks, (
        fragment(first), fragment(gap, start=1), fragment(following), fragment(trailing),
    )) == (first.text, gap.text[1:], following.text)
    assert projected((first, gap, following), (
        fragment(first), fragment(gap), fragment(following, start=1),
    )) == (first.text, gap.text, following.text[1:])


def test_nonstructured_or_unproven_layout_is_retained(tmp_path):
    first, gap, following = extract(tmp_path, "Fact.\n\nNext.\n").blocks
    for changed in (
        gap.model_copy(update={"block_id": "pdf-block", "page_ref": "page:1"}),
        gap.model_copy(update={"block_id": "unrecognized-text-block"}),
        gap.model_copy(update={"uncertainty": "uncertain layout"}),
    ):
        assert projected((first, changed, following)) == (first.text, gap.text, following.text)

    assert projected((first, gap, following), (
        fragment(first), fragment(gap).model_copy(update={"copied_text": "x"}),
        fragment(following),
    )) == (first.text, gap.text, following.text)
    with pytest.raises(ValueError):
        projected((first, following), (fragment(first), fragment(gap), fragment(following)))

    for changed in (
        gap.model_copy(update={"revision_id": "foreign-revision"}),
        gap.model_copy(update={"extraction_id": "foreign-extraction"}),
    ):
        with pytest.raises(ValueError):
            projected((first, changed, following))


def test_missing_original_neighbor_or_excluded_fragment_keeps_layout(tmp_path):
    blocks = extract(tmp_path, "Fact.\n\nWarning must remain here\n\nOther.\n").blocks
    first, initial_gap, warning, final_gap, following = blocks
    assert projected(blocks, tuple(map(fragment, (first, final_gap, following)))) == (
        first.text, final_gap.text, following.text,
    )
    separator = Separator(schema_version=1, kind="separator", text="\n")
    assert projected(blocks, (fragment(initial_gap), separator)) == ()
    visual = warning.model_copy(update={"origin": "visual_transcription"})
    blocks_with_visual = (first, initial_gap, visual, final_gap, following)
    assert projected(blocks_with_visual) == (
        first.text, initial_gap.text, final_gap.text, following.text,
    )
    assert projected(blocks, (fragment(first), fragment(initial_gap), separator)) == (
        first.text, initial_gap.text,
    )
