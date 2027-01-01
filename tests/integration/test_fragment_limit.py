"""Source-fragment limits over real structured extraction."""

from contextlib import closing
from dataclasses import asdict, fields
from hashlib import sha256
import json

import pytest

from slaif_raggedized_helper import chunking as c, provenance_records as p, structured_text as s
from test_structured_text_composition import create_store


def extract(tmp_path, text):
    store, (revision, *_) = create_store(tmp_path, text)
    with closing(store):
        extracted = s.extract(store, revision.revision_id)
    return p.Registry((revision,), (extracted.dependency,), extracted.blocks), extracted.blocks


def build(registry, blocks, counters, policy, reuse):
    if reuse:
        return c._build(registry, blocks, counters, 'query', policy, reuse=True)
    return c.build(registry, blocks, counters, 'query', policy)


def recording_counters(records):
    def measure(mode, query, text):
        records.append((mode, query, text))
        return len(query.split()) + len(text.split())

    return c.Counters(
        'body', 'representation', 'pair',
        lambda text: measure('body', '', text),
        lambda text: measure('representation', '', text),
        lambda query, text: measure('pair', query, text),
    )


def assert_exact_coverage(blocks, result):
    by_id = {block.block_id: block for block in blocks}
    coverage = {block.block_id: set() for block in blocks}
    ids = [chunk.chunk_id for chunk in result.chunks]
    for index, (chunk, link) in enumerate(zip(result.chunks, result.neighbors, strict=True)):
        assert link.chunk_id == ids[index]
        assert link.previous_chunk_id == (ids[index - 1] if index else None)
        assert link.next_chunk_id == (ids[index + 1] if index + 1 < len(ids) else None)
        assert chunk.text == ''.join(fragment.copied_text for fragment in chunk.fragments)
        for fragment in chunk.fragments:
            assert type(fragment) is p.SourceFragment
            block = by_id[fragment.block_id]
            assert fragment.copied_text == block.text[fragment.start:fragment.end]
            coverage[block.block_id].update(range(fragment.start, fragment.end))
    assert coverage == {block.block_id: set(range(len(block.text))) for block in blocks}


@pytest.mark.parametrize('reuse', [False, True])
@pytest.mark.parametrize('entries', [15, 16, 17, 18])
def test_fragment_boundaries_preserve_all_literal_blocks(tmp_path, entries, reuse):
    parts = [
        f'Ž🚀 entry {index}.\r\n' if index % 2 == 0 else ' \t\n'
        for index in range(entries)
    ]
    text = ''.join(parts)
    registry, blocks = extract(tmp_path, text)
    assert [block.text for block in blocks] == parts
    calls = []
    counters = recording_counters(calls)
    policy = c.FragmentPolicy(max_source_fragments=16)
    result = build(registry, blocks, counters, policy, reuse)
    sizes = [len(chunk.fragments) for chunk in result.chunks]
    assert sizes == ([entries] if entries <= 16 else [16, entries - 16])
    assert [f.block_id for chunk in result.chunks for f in chunk.fragments] == [
        block.block_id for block in blocks
    ]
    assert ''.join(chunk.text for chunk in result.chunks) == text
    assert_exact_coverage(blocks, result)
    over_cap = {
        ''.join(parts[start:stop])
        for start in range(entries) for stop in range(start + 17, entries + 1)
    }
    assert calls and not any(value in over_cap for _, _, value in calls)
    for chunk in result.chunks:
        assert ('body', '', chunk.text) in calls
        assert ('representation', '', chunk.text) in calls
        assert ('pair', 'query', chunk.text) in calls
        assert ('pair', '', chunk.text) in calls
        assert ('pair', 'query', '') in calls

    legacy = build(registry, blocks, recording_counters([]), None, reuse)
    assert len(legacy.chunks) == 1
    assert legacy == build(registry, blocks, recording_counters([]), c.Policy(), reuse)
    definition = json.dumps({
        'version': 2, 'policy': asdict(c.Policy()),
        'identities': ('body', 'representation', 'pair'),
        'provenance': 'SUPPLIED_UNVERIFIED',
        'query_sha256': sha256(b'query').hexdigest(),
    }, sort_keys=True, ensure_ascii=True, separators=(',', ':'))
    assert legacy.chunks[0].policy_id == p.policy_id(definition)
    assert all(chunk.policy_id != legacy.chunks[0].policy_id for chunk in result.chunks)


@pytest.mark.parametrize('reuse', [False, True])
def test_protected_run_over_cap_refuses_before_measuring(tmp_path, reuse):
    text = 'Warning: isolate power.\r\n\r\n1. Stop now.\n\nPrerequisite: use lock.\n'
    registry, blocks = extract(tmp_path, text)
    assert len(blocks) == 5
    fitting = build(registry, blocks, recording_counters([]),
                    c.FragmentPolicy(max_source_fragments=5), reuse)
    assert [chunk.text for chunk in fitting.chunks] == [text]
    calls = []
    with pytest.raises(ValueError):
        build(registry, blocks, recording_counters(calls),
              c.FragmentPolicy(max_source_fragments=4), reuse)
    assert calls == []


@pytest.mark.parametrize('reuse', [False, True])
def test_table_continuations_repeat_exact_header_within_cap(tmp_path, reuse):
    text = '| Name | Unit |\r\n| --- | --- |\r\n| flow | L/s |\n| volt | V |\n| current | A |\n'
    registry, blocks = extract(tmp_path, text)
    header, *rows = blocks
    calls = []
    policy = c.FragmentPolicy(max_source_fragments=2)
    result = build(registry, blocks, recording_counters(calls), policy, reuse)
    assert [chunk.text for chunk in result.chunks] == [header.text + row.text for row in rows]
    assert all(chunk.fragments[0] == result.chunks[0].fragments[0] for chunk in result.chunks)
    assert not any(sum(row.text in value for row in rows) > 1 for _, _, value in calls)
    assert_exact_coverage(blocks, result)
    with pytest.raises(ValueError):
        build(registry, blocks, recording_counters([]), c.FragmentPolicy(max_source_fragments=1),
              reuse)
    with pytest.raises(ValueError):
        build(registry, blocks, recording_counters([]),
              c.FragmentPolicy(max_source_fragments=2, pair_max=15, query_reserve=2), reuse)


@pytest.mark.parametrize('reuse', [False, True])
@pytest.mark.parametrize('cap', [1, 2])
def test_sentence_split_and_optional_overlap_obey_cap(tmp_path, reuse, cap):
    sentences = ('One two three. ', 'Four five six. ', 'Seven eight nine. ', 'Ten eleven twelve.')
    registry, blocks = extract(tmp_path, ''.join(sentences))
    calls = []
    policy = c.FragmentPolicy(max_source_fragments=cap, target=6, soft_max=7)
    result = build(registry, blocks, recording_counters(calls), policy, reuse)
    expected = sentences if cap == 1 else tuple(a + b for a, b in zip(sentences, sentences[1:]))
    assert tuple(chunk.text for chunk in result.chunks) == expected
    assert all(len(chunk.fragments) == cap for chunk in result.chunks)
    assert all(chunk.counts[0].count <= policy.soft_max for chunk in result.chunks)
    assert_exact_coverage(blocks, result)
    if cap == 1:
        assert not any(value == sentences[0] + sentences[1] for _, _, value in calls)
    else:
        assert not any(value == ''.join(sentences[:3]) for _, _, value in calls)


def test_policy_helpers_revalidate_exact_complete_shapes():
    legacy = c.Policy()
    capped = c.FragmentPolicy(max_source_fragments=1)
    mapping = vars(legacy).copy()
    assert tuple(mapping) == tuple(field.name for field in fields(c.Policy))
    assert type(c.policy_from_mapping(mapping)) is c.Policy
    assert c.policy_snapshot(legacy) == legacy and c.policy_snapshot(legacy) is not legacy
    assert type(c.policy_from_mapping(vars(capped))) is c.FragmentPolicy
    assert c.policy_snapshot(capped) == capped and c.policy_snapshot(capped) is not capped
    assert c.policy_from_mapping(dict(reversed(tuple(mapping.items())))) == legacy

    for value in (True, None, 0, 17, 1.0, '16'):
        with pytest.raises(c.ChunkingError, match='^invalid policy$'):
            c.policy_from_mapping(mapping | {'max_source_fragments': value})
    for value in ({}, mapping | {'other': 1}, mapping | {'target': None}, capped, None):
        with pytest.raises(c.ChunkingError, match='^invalid policy$'):
            c.policy_from_mapping(value)

    class OtherPolicy(c.Policy):
        pass

    forged_legacy = c.Policy()
    object.__setattr__(forged_legacy, 'max_source_fragments', 16)
    forged_capped = c.FragmentPolicy(max_source_fragments=16)
    object.__delattr__(forged_capped, 'max_source_fragments')
    for value in (OtherPolicy(), forged_legacy, forged_capped, mapping, None):
        with pytest.raises(c.ChunkingError, match='^invalid policy$'):
            c.policy_snapshot(value)
