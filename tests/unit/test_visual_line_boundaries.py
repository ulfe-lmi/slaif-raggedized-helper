"""Reviewed visual lines preserve literal offsets and count their separators."""

from contextlib import closing
from hashlib import sha256
import json

import pytest

from slaif_raggedized_helper import chunking as c, provenance_records as p
from slaif_raggedized_helper.source_admission import OriginalStore, Source

_QUERY = "q"
_IDENTITIES = ("fixture-body", "fixture-representation", "fixture-pair")
_COUNTERS = c.Counters(*_IDENTITIES, len, len, lambda query, text: len(query) + len(text))


@pytest.fixture
def make_blocks(tmp_path):
    original = b"synthetic source"
    (tmp_path / "source").write_bytes(original)
    with closing(OriginalStore(tmp_path / "store")) as store:
        revision = store.admit(tmp_path, Source(
            logical_id="synthetic", relative_path="source", display_uri="source",
            corpus="synthetic", access_labels=("staff",), processing_approved=True,
            redistribution_rights="allowed", media_type="text/plain", size=len(original),
            sha256=sha256(original).hexdigest(),
        ))
    definition = "synthetic page extraction"
    dependency = p.Dependency(
        schema_version=1, revision_id=revision.revision_id,
        extraction_id=p.extraction_id(definition), definition=definition,
    )

    def make(lines, *, kinds=None, origins=None):
        blocks = tuple(p.Block(
            schema_version=1, block_id=f"block-{index}", revision_id=revision.revision_id,
            extraction_id=dependency.extraction_id, order=index, kind=kind,
            anchor=f"page:1:line:{index + 1}", origin=origin, page_ref="page:1",
            uncertainty="reviewed visual transcription", text=text,
            text_sha256=sha256(text.encode("utf-8")).hexdigest(),
        ) for index, (text, kind, origin) in enumerate(zip(
            lines, kinds or ("visual",) * len(lines),
            origins or ("visual_transcription",) * len(lines), strict=True,
        )))
        return p.Registry((revision,), (dependency,), blocks), blocks

    return make


@pytest.fixture(params=[False, True], ids=["supplied", "reused-measurements"])
def build(request):
    if request.param:
        return lambda registry, blocks, policy: c._build(
            registry, blocks, _COUNTERS, _QUERY, policy, reuse=True,
        )
    return lambda registry, blocks, policy: c.build(registry, blocks, _COUNTERS, _QUERY, policy)


def _policy_id(policy, *, visual):
    fields = {
        "version": 2, "policy": policy.__dict__, "identities": _IDENTITIES,
        "provenance": "SUPPLIED_UNVERIFIED",
        "query_sha256": sha256(_QUERY.encode("utf-8")).hexdigest(),
    }
    if visual:
        fields["visual_join"] = "visual-lines-lf-v1"
    return p.policy_id(json.dumps(fields, sort_keys=True, ensure_ascii=True, separators=(",", ":")))


def test_literal_lines_fit_exactly_and_bind_with_lf(make_blocks, build):
    lines = ("37 L/min", "RAVEN", "  RAVEN [unreadable]  ")
    text = "\n".join(lines)
    limit = len(text)
    policy = c.Policy(
        target=limit, soft_max=limit, representation_max=limit, pair_max=limit + 1,
        query_reserve=1,
    )
    registry, blocks = make_blocks(lines)
    result = build(registry, blocks, policy)
    chunk, = result.chunks
    assert chunk.text == text
    assert tuple(count.count for count in chunk.counts) == (limit, limit, limit + 1)
    assert chunk.policy_id == _policy_id(policy, visual=True)
    assert chunk.chunk_id == p.chunk_id(chunk)
    assert build(registry, blocks, policy) == result
    assert registry.bind_chunk(chunk).revision_id == blocks[0].revision_id
    assert registry.bind_neighbors(result.chunks, result.neighbors) == result.neighbors
    separator = p.Separator(schema_version=1, kind="separator", text="\n")
    assert chunk.fragments[1::2] == (separator, separator)
    assert chunk.fragments[::2] == tuple(p.SourceFragment(
        schema_version=1, kind="source", block_id=block.block_id, start=0,
        end=len(line), copied_text=line,
    ) for block, line in zip(blocks, lines, strict=True))


@pytest.mark.parametrize("limits", [
    {"target": 4}, {"target": 4, "soft_max": 4},
    {"representation_max": 4}, {"pair_max": 5, "query_reserve": 1},
], ids=["target", "soft", "representation", "reranker-pair"])
def test_separator_forces_split_at_limits(make_blocks, build, limits):
    registry, blocks = make_blocks(("ab", "cd"))
    result = build(registry, blocks, c.Policy(**limits))
    assert tuple(chunk.text for chunk in result.chunks) == ("ab", "cd")
    assert all(len(chunk.fragments) == 1 for chunk in result.chunks)
    assert registry.bind_neighbors(result.chunks, result.neighbors) == result.neighbors


def test_fragment_ceiling_flushes_without_boundary_separators(make_blocks, build):
    registry, blocks = make_blocks(("x",) * 256)
    result = build(registry, blocks, c.Policy())
    assert tuple(len(chunk.fragments) for chunk in result.chunks) == (255, 255)
    assert tuple(chunk.text for chunk in result.chunks) == ("\n".join(("x",) * 128),) * 2
    assert [fragment.block_id for chunk in result.chunks for fragment in chunk.fragments[::2]] == [
        block.block_id for block in blocks
    ]


@pytest.mark.parametrize("lines", [("",), ("Too long. Next.",)])
def test_empty_or_indivisible_oversize_refuses(make_blocks, build, lines):
    registry, blocks = make_blocks(lines)
    with pytest.raises(ValueError):
        build(registry, blocks, c.Policy(target=12, soft_max=12))


@pytest.mark.parametrize(("kinds", "origins"), [
    (("text", "text"), ("native", "native")),
    (("visual", "visual"), ("native", "visual_transcription")),
    (("visual", "text"), ("visual_transcription", "visual_transcription")),
])
def test_native_and_mixed_sequences_keep_existing_policy_and_text(
    make_blocks, build, kinds, origins,
):
    registry, blocks = make_blocks(("ab", "cd"), kinds=kinds, origins=origins)
    policy = c.Policy()
    chunk, = build(registry, blocks, policy).chunks
    assert chunk.text == "abcd"
    assert all(type(fragment) is p.SourceFragment for fragment in chunk.fragments)
    assert tuple(count.count for count in chunk.counts) == (4, 4, 5)
    assert chunk.policy_id == _policy_id(policy, visual=False)
