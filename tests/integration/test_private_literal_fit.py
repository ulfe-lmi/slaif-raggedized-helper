"""Literal evidence fit through the retained ranked-original owner."""

from dataclasses import dataclass
from hashlib import sha256
import time

import pytest

from slaif_raggedized_helper import citation_registry
from slaif_raggedized_helper import config
from slaif_raggedized_helper import evidence_citation_pack
from slaif_raggedized_helper import ingestion_store
from slaif_raggedized_helper import private_citation_source
from slaif_raggedized_helper import private_ranked_originals as ranked
from slaif_raggedized_helper import provenance_records as provenance
from slaif_raggedized_helper import raw_snapshot_query
from slaif_raggedized_helper import rerank_result_ordering
import test_private_ranked_originals as retained
from test_private_citation_source import SUPPLIED, _install_policy_world, _policy_scope_digest
from test_retrieval_representation_composition import make_bundle

_HEADING = "# Archive flow limits\r\n"
_FACTS = (
    "hello world, gate 1 holds at 12 units 🚀.\n",
    "hello world, gate 2 holds at 13 units.\r\n",
    "hello world, gate 3 holds at 14 units.\n",
    "hello world, gate 4 holds at 15 units.\r\n",
    "hello world, gate 5 holds at 16 units.\n",
    "hello document, gate 6 holds at 17 units.\r\n",
    "hello document, gate 7 holds at 18 units.\n",
    "hello document, gate 8 holds at 19 units.\r\n",
    "hello document, gate 9 holds at 20 units.\n",
)
_BLANKS = (" \r\n\t\n", "\t\r\n", "  \n", "\r\n", "\n", " \t\r\n", "\t\n", " \r\n")


@dataclass(frozen=True)
class LiteralUnit:
    text: str
    kind: str
    expose: bool


_FITTED = (
    LiteralUnit(_HEADING, "heading", True),
    *(
        unit
        for fact, layout in zip(_FACTS[:-1], _BLANKS, strict=True)
        for unit in (LiteralUnit(fact, "text", True), LiteralUnit(layout, "text", False))
    ),
    LiteralUnit(_FACTS[-1], "text", True),
)


def _text(units):
    return "".join(unit.text for unit in units)


@pytest.fixture
def ranked_world(tmp_path, server, monkeypatch, request):
    parts, whole = request.param
    for world in retained._titled_dual_world(
        tmp_path, server, doc_a=_text(parts[0]), doc_c=_text(parts[1]),
    ):
        setup = retained.projection_test._setup(world, tmp_path, monkeypatch)
        try:
            if whole is not None:
                # The annotation plan admits at most 16 source fragments.
                # Independently pin the full prose layout through real bundle
                # publication, and use two legal retained targets to test the
                # ranked owner's aggregate ceiling.
                scratch = tmp_path / "whole-original"
                scratch.mkdir()
                store, (revision, _) = retained._store_two_titled(
                    scratch, _text(whole), retained.SHORT_C,
                )
                try:
                    metadata, members, _, _ = make_bundle(
                        store, revision, world["defs"], world["runtime"],
                    )
                    bundle_id = ingestion_store.publish(store, world["derived"], metadata, members)
                    bundle = ingestion_store.load(store, world["derived"], bundle_id)
                    whole_literal, _ = _assert_stored_layout(store, bundle, whole)
                    whole_spans = ranked._native_spans(
                        bundle.chunks[0], {block.block_id: block for block in bundle.blocks},
                    )
                finally:
                    store.close()
            else:
                whole_literal = whole_spans = None
            yield setup, parts, whole_literal, whole_spans
        finally:
            retained._retained_close(setup)


def _assert_stored_layout(store, bundle, units, hit=None):
    chunk, = bundle.chunks
    if hit is not None:
        assert chunk.chunk_id == hit.chunk_id
        assert provenance.admit_record("Chunk", hit.original_chunk_bytes) == chunk
    assert len(chunk.fragments) == len(bundle.blocks) == len(bundle.coverage) == len(units)

    text = _text(units)
    raw = text.encode("utf-8")
    revision, verified = store.read_verified(
        bundle.revision.revision_id, max_bytes=len(raw),
    )
    source_digest = sha256(raw).hexdigest()
    assert verified == raw and revision.source.sha256 == source_digest

    offset = byte_offset = 0
    line = 1
    section = 1 if units[0].kind == "heading" else 0
    exposed = []
    for unit, block, coverage, fragment in zip(
        units, bundle.blocks, bundle.coverage, chunk.fragments, strict=True,
    ):
        literal = unit.text.encode("utf-8")
        anchor = f"section:{section}/line:{line}"
        assert type(fragment) is provenance.SourceFragment
        assert block.origin == "native" and block.kind == unit.kind
        assert (block.anchor, block.text, block.text_sha256) == (
            anchor, unit.text, sha256(literal).hexdigest(),
        )
        assert (fragment.block_id, fragment.start, fragment.end, fragment.copied_text) == (
            block.block_id, 0, len(unit.text), unit.text,
        )
        assert (coverage.block_id, coverage.start, coverage.end) == (
            block.block_id, offset, offset + len(unit.text),
        )
        assert raw[byte_offset:byte_offset + len(literal)] == literal
        assert text[offset:offset + len(unit.text)] == unit.text
        if unit.expose:
            exposed.append((block.block_id, 0, len(unit.text), literal, anchor))
        offset += len(unit.text)
        byte_offset += len(literal)
        line += unit.text.count("\n")
    assert offset == len(text) and byte_offset == len(raw)
    assert "".join(fragment.copied_text for fragment in chunk.fragments) == text
    return tuple(exposed), source_digest


def _exercise(case, tmp_path):
    setup, parts, _, _ = case
    policy = config.DegradationPolicy(
        enabled=True, allow=[config.DegradationStep(name="rrf-only")],
    )
    with retained._transport(setup, tmp_path, policy=policy,
                             collaborator_flags={"worker_crash": True}) as transport:
        world, root, encoder, _, _, _, owner, held, reached, *_, composition = transport
        result = raw_snapshot_query.search_retained_rerank_data(
            world["store"], world["derived"], str(root), owner, encoder, retained.DOC,
            retained.projection_test._provider([retained.projection_test._authority()]),
            dense_k=1, lexical_k=1, deadline_ms=retained.DEADLINE_MS, pair_cap=2,
            composition=composition,
        )
        assert type(result.stage) is rerank_result_ordering.RrfOnlyResult
        hits = result.stage.hits
        assert [hit.ordinal for hit in hits] == [0, 1]
        held_rows = retained.projection_test._held_by_ordinal(held)
        expected = []
        states = {}
        for index, (hit, key, units) in enumerate(zip(hits, ("a", "c"), parts, strict=True)):
            assert hit.chunk_id == world["targets"][key].chunk_id
            literal, digest = _assert_stored_layout(
                world["store"], world["bundles"][key], units, hit,
            )
            expected.append((literal, digest))
            auth = retained._excerpt_authority(held_rows[index])
            states[(auth.document_id, auth.revision_id, auth.scope_sha256)] = auth
        provider = retained._excerpt_provider(states)
        projected = ranked.project_ranked_originals(
            result, world["store"], world["derived"], str(root), owner, provider,
            count=2, end=time.monotonic() + retained.END_LEASE,
        )
        assert owner.check() == held and not reached
        return projected, provider, hits, expected


def _assert_groups(projected, provider, hits, expected):
    span_count = sum(len(literal) for literal, _ in expected)
    assert (projected.kind, len(provider.calls)) == (ranked.KIND_GROUP, 4 + 3 * span_count), (
        "ranked projection must expose the complete fitted literal group",
        projected.kind, projected.reason, provider.calls,
    )
    assert type(projected) is ranked.RankedOriginalGroup
    assert projected.hits == hits
    expected_calls = []
    release_calls = []
    for group, (literal, digest) in zip(projected.groups, expected, strict=True):
        assert tuple(
            (excerpt.block_id, excerpt.start, excerpt.end, excerpt.excerpt_bytes, excerpt.anchor)
            for excerpt in group
        ) == literal
        assert all(excerpt.source_sha256 == digest for excerpt in group)
        key = (group[0].document_id, group[0].revision_id, group[0].scope_sha256)
        expected_calls += [("before_read", key)] + (
            [("before_read", key), ("before_read", key), ("before_return", key)] * len(literal)
        )
        release_calls.append(("before_return", key))
    assert provider.calls == expected_calls + release_calls
    return tuple(excerpt for group in projected.groups for excerpt in group)


@pytest.mark.parametrize(
    "ranked_world", [((_FITTED[:11], _FITTED[11:]), _FITTED)],
    indirect=True, ids=["18-stored-10-literal"],
)
def test_short_literal_prose_fits_and_citation_reopens(ranked_world, tmp_path, monkeypatch):
    projected, provider, hits, expected = _exercise(ranked_world, tmp_path)
    assert len(_FITTED) == 18
    whole_literal, whole_spans = ranked_world[2:]
    assert len(whole_literal) == 10
    group = _assert_groups(projected, provider, hits, expected)
    assert tuple((block, start, end) for block, start, end, _, _ in whole_literal) == whole_spans
    assert tuple(excerpt.excerpt_bytes for excerpt in group) == tuple(
        text for _, _, _, text, _ in whole_literal
    )
    assert all(excerpt.excerpt_bytes.strip(b" \t\r\n") for excerpt in group)

    setup, *_ = ranked_world
    world, root, _, _, snapshot_id, _, owner, _, _ = setup
    request_id = "literal-fit-original"
    pack = evidence_citation_pack.build_evidence_citation_pack(
        group, snapshot_id, group[0].catalog_id, request_id,
    )
    assert [entry.short_id for entry in pack.allocate()] == [f"E{i}" for i in range(1, 11)]
    citation, = pack.validate_returned(request_id, pack.pack_id, ("E2",))
    excerpt = citation.evidence
    assert excerpt is group[1]
    _, _, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "literal-policy", versions=("1",),
        documents=[(excerpt.document_id, [
            (excerpt.revision_id, _policy_scope_digest(excerpt.scope)),
        ])],
    )
    reopened = private_citation_source.open_cited_original_source(
        world["store"], world["derived"], str(root), owner, reader, SUPPLIED,
        citation.association.selector, end=time.monotonic() + 20.0,
        chunk_id=excerpt.chunk_id, representation_id=excerpt.representation_id,
        catalog_id=excerpt.catalog_id,
    )
    assert counts["match_operations"] == [("sources:read",)]
    assert (
        reopened.block_id, reopened.start, reopened.end, reopened.span_bytes, reopened.anchor,
    ) == expected[0][0][1]
    assert reopened.span_bytes == _FACTS[0].encode("utf-8")
    assert reopened.end == len(_FACTS[0]) < len(reopened.span_bytes)


def _list_parts(count):
    units = tuple(
        LiteralUnit(
            f"- hello {'archive' if i <= 8 else 'document'} item {i} is at the limit.\n",
            "list", True,
        )
        for i in range(1, count + 1)
    )
    return units[:8], units[8:]


@pytest.mark.parametrize(
    "ranked_world", [(_list_parts(16), None), (_list_parts(17), None)],
    indirect=True, ids=["16", "17"],
)
def test_meaningful_selector_ceiling_preserves_complete_group(ranked_world, tmp_path, monkeypatch):
    counts = []
    original = ranked._native_spans

    def observe(*args, **kwargs):
        spans = original(*args, **kwargs)
        counts.append(len(spans))
        return spans

    monkeypatch.setattr(ranked, "_native_spans", observe)
    projected, provider, hits, expected = _exercise(ranked_world, tmp_path)
    assert citation_registry.MAX_SELECTORS == 16
    assert counts == [len(literal) for literal, _ in expected]
    if sum(counts) == 16:
        assert len(_assert_groups(projected, provider, hits, expected)) == 16
    else:
        assert sum(counts) == 17
        assert type(projected) is ranked.RankedOriginalInsufficient
        assert (projected.kind, projected.reason) == (
            ranked.KIND_INSUFFICIENT, ranked.INSUFF_CEILING,
        )
        assert provider.calls == []
