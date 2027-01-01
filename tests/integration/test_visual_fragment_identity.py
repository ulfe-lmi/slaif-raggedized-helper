"""Observed token receipts for a capped synthetic visual transcription."""

from contextlib import closing
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import sys

from slaif_raggedized_helper import chunking, native_chunking, native_tokenizers
from slaif_raggedized_helper import provenance_records as p

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))
from test_native_tokenizers import make_native  # noqa: E402
from test_structured_text_composition import create_store  # noqa: E402

SERIALIZATION = "utf8-json-v1;no-truncation;no-padding;special-tokens"


def canonical(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"), sort_keys=True)


def input_digest(first, second=None):
    return sha256(canonical([first, second]).encode("ascii")).hexdigest()


def test_visual_join_and_fragment_cap_bind_the_same_policy(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    definitions = (
        make(paths[0], "bge_body"),
        make(paths[0], "bge_representation"),
        make(paths[1], "reranker_pair"),
    )
    lines = ("hello", "café", "世界")
    query = "hello"
    policy = chunking.FragmentPolicy(max_source_fragments=2, pair_max=1280, deadline_ms=15000)
    store, (revision, *_) = create_store(tmp_path, "\n".join(lines))
    with closing(store):
        dependency = p.Dependency(
            schema_version=1, revision_id=revision.revision_id,
            extraction_id=p.extraction_id("visual-fragment-fixture"),
            definition="visual-fragment-fixture",
        )
        blocks = tuple(
            p.Block(
                schema_version=1, block_id=f"visual-line-{index}",
                revision_id=revision.revision_id, extraction_id=dependency.extraction_id,
                order=index, kind="visual", anchor=f"page:1:line:{index + 1}",
                text=line, text_sha256=sha256(line.encode("utf-8")).hexdigest(),
                origin="visual_transcription", page_ref="page:1",
                uncertainty="reviewed synthetic transcription",
            )
            for index, line in enumerate(lines)
        )
        registry = p.Registry((revision,), (dependency,), blocks)
        result = native_chunking.build(registry, blocks, *definitions, runtime, query, policy)

    first, second = result.chunks
    assert (first.text, second.text) == ("hello\ncafé", "世界")
    a, b, c = (
        p.SourceFragment(
            schema_version=1, kind="source", block_id=block.block_id,
            start=0, end=len(block.text), copied_text=block.text,
        )
        for block in blocks
    )
    assert first.fragments == (a, p.Separator(schema_version=1, kind="separator", text="\n"), b)
    assert second.fragments == (c,)
    assert first.heading_path == second.heading_path == ()
    assert all(registry.bind_chunk(chunk) == p.catalog((revision,))[0] for chunk in result.chunks)
    assert registry.bind_neighbors(result.chunks, result.neighbors) == result.neighbors
    assert tuple((n.previous_chunk_id, n.next_chunk_id) for n in result.neighbors) == (
        (None, second.chunk_id), (first.chunk_id, None),
    )

    roles = ("bge_body", "bge_representation", "reranker_pair")
    fingerprints = tuple(
        sha256(canonical({
            "version": 1, "artifact_sha256": d.sha256, "backend_version": d.backend_version,
            "role": role, "model_revision": d.model_revision, "preprocessing": d.preprocessing,
            "mode": "pair" if index == 2 else "single", "serialization": SERIALIZATION,
        }).encode("ascii")).hexdigest()
        for index, (d, role) in enumerate(zip(definitions, roles, strict=True))
    )
    expected_policy = {
        "version": 1, "kind": "observed-local-native",
        "policy": asdict(chunking.Policy(pair_max=1280, deadline_ms=15000))
                  | {"max_source_fragments": 2},
        "definitions": fingerprints, "query_input_sha256": input_digest(query),
        "serialization": SERIALIZATION, "visual_join": "visual-lines-lf-v1",
    }
    policy_id = p.policy_id(canonical(expected_policy))
    assert len(result.receipts) == 6
    for index, (chunk, literal, counts) in enumerate(
        zip(result.chunks, ("hello\ncafé", "世界"), ((4, 4, 7), (3, 3, 6)), strict=True),
    ):
        assert chunk.policy_id == policy_id
        assert chunk.chunk_id == p.chunk_id(chunk)
        receipts = result.receipts[3 * index:3 * index + 3]
        assert tuple(receipt.chunk_id for receipt in receipts) == (chunk.chunk_id,) * 3
        assert tuple(receipt.definition_fingerprint for receipt in receipts) == fingerprints
        assert tuple(receipt.count.role for receipt in receipts) == roles
        inputs = ((literal, None), (literal, None), (query, literal))
        assert tuple(receipt.count.input_sha256 for receipt in receipts) == tuple(
            input_digest(*args) for args in inputs
        )
        assert tuple(receipt.count for receipt in receipts) == tuple(
            native_tokenizers.count(d, runtime, *args)
            for d, args in zip(definitions, inputs, strict=True)
        )
        assert tuple(receipt.count.count for receipt in receipts) == counts
        assert tuple(count.count for count in chunk.counts) == counts
