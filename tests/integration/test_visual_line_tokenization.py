"""Exact observed tokenizer receipts for synthetic reviewed visual lines."""

from contextlib import closing
from hashlib import sha256
import json

import pytest

from slaif_raggedized_helper import chunking
from slaif_raggedized_helper import native_chunking as nc
from slaif_raggedized_helper import native_tokenizers as native
from slaif_raggedized_helper import provenance_records as p
from test_native_tokenizers import make_native
from test_structured_text_composition import create_store


def _input_digest(first, second=None):
    wire = json.dumps([first, second], ensure_ascii=True, separators=(",", ":")).encode()
    return sha256(wire).hexdigest()


@pytest.mark.parametrize("visual", [True, False], ids=["visual-lines", "ordinary-text"])
def test_observed_line_receipts(tmp_path, visual):
    paths, runtime, definition = make_native(tmp_path)
    definitions = (
        definition(paths[0], "bge_body"),
        definition(paths[0], "bge_representation"),
        definition(paths[1], "reranker_pair"),
    )
    lines = ("37 L/min", "RAVEN 204")
    query = "flow"
    policy = chunking.Policy(pair_max=1280, deadline_ms=15000)
    store, (revision, *_) = create_store(tmp_path, "\n".join(lines))
    with closing(store):
        dependency = p.Dependency(
            schema_version=1, revision_id=revision.revision_id,
            extraction_id=p.extraction_id("synthetic-lines"), definition="synthetic-lines",
        )
        blocks = tuple(
            p.Block(
                schema_version=1, block_id=f"synthetic-line-{index}",
                revision_id=revision.revision_id, extraction_id=dependency.extraction_id,
                order=index, kind="visual" if visual else "text", anchor=f"page:1:line:{index + 1}",
                text=line, text_sha256=sha256(line.encode()).hexdigest(),
                origin="visual_transcription" if visual else "native",
                page_ref="page:1" if visual else None,
                uncertainty="reviewed visual transcription" if visual else None,
            )
            for index, line in enumerate(lines)
        )
        registry = p.Registry((revision,), (dependency,), blocks)
        result = nc.build(registry, blocks, *definitions, runtime, query, policy)
        chunk, = result.chunks
        expected = ("\n" if visual else "").join(lines)
        expected_inputs = ((expected, None), (expected, None), (query, expected))
        assert chunk.text == expected
        assert chunk.heading_path == ()
        assert len(result.receipts) == 3
        assert tuple(receipt.chunk_id for receipt in result.receipts) == (chunk.chunk_id,) * 3
        assert tuple(receipt.count.role for receipt in result.receipts) == (
            "bge_body", "bge_representation", "reranker_pair",
        )
        assert tuple(receipt.count.input_sha256 for receipt in result.receipts) == tuple(
            _input_digest(*args) for args in expected_inputs
        )
        expected_counts = tuple(
            native.count(item, runtime, *args)
            for item, args in zip(definitions, expected_inputs, strict=True)
        )
        assert tuple(receipt.count for receipt in result.receipts) == expected_counts
        assert tuple(count.count for count in chunk.counts) == tuple(
            receipt.count for receipt in expected_counts
        )
        first, second = (
            p.SourceFragment(
                schema_version=1, kind="source", block_id=block.block_id,
                start=0, end=len(block.text), copied_text=block.text,
            )
            for block in blocks
        )
        separator = (p.Separator(schema_version=1, kind="separator", text="\n"),) if visual else ()
        assert chunk.fragments == (first, *separator, second)
        assert registry.bind_chunk(chunk) == p.catalog((revision,))[0]
        assert registry.bind_neighbors(result.chunks, result.neighbors) == result.neighbors

        policy_definition = {
            "version": 1, "kind": "observed-local-native", "policy": vars(policy),
            "definitions": [receipt.definition_fingerprint for receipt in result.receipts],
            "query_input_sha256": _input_digest(query),
            "serialization": "utf8-json-v1;no-truncation;no-padding;special-tokens",
        }
        if visual:
            policy_definition["visual_join"] = "visual-lines-lf-v1"
        expected_id = p.policy_id(json.dumps(
            policy_definition, ensure_ascii=True, sort_keys=True, separators=(",", ":"),
        ))
        assert chunk.policy_id == expected_id
        assert result == nc.build(registry, blocks, *definitions, runtime, query, policy)
