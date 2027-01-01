import hashlib
import json

import pytest
from pydantic import ValidationError

from slaif_raggedized_helper import provenance_records as p
from slaif_raggedized_helper.schema import fingerprint
from slaif_raggedized_helper.source_admission import Revision, Source


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def revision(**changes):
    data = dict(
        logical_id="doc",
        relative_path="a",
        display_uri="urn:x",
        corpus="c",
        access_labels=("private",),
        processing_approved=True,
        redistribution_rights="prohibited",
        media_type="text/plain",
        size=1,
        sha256="a" * 64,
        version="v1",
    )
    data.update(changes)
    source = Source(**data)
    return Revision(
        schema_version=1,
        revision_id=fingerprint(
            {"version": 1, "kind": "source-revision", "source": source.model_dump()}
        ),
        source=source,
        blob=source.sha256,
    )


def fixture():
    rev = revision()
    dep = p.Dependency(
        schema_version=1,
        revision_id=rev.revision_id,
        extraction_id=p.extraction_id("synthetic"),
        definition="synthetic",
    )
    text = "H😀e\u0301\nř"
    block = p.Block(
        schema_version=1,
        block_id="b",
        revision_id=rev.revision_id,
        extraction_id=dep.extraction_id,
        order=0,
        kind="table_header",
        anchor="page 1",
        text=text,
        text_sha256=digest(text),
        origin="native",
    )
    registry = p.Registry((rev,), (dep,), (block,))
    fragment = p.SourceFragment(
        schema_version=1, kind="source", block_id="b", start=1, end=5, copied_text=text[1:5]
    )
    chunk = p.Chunk(
        schema_version=1,
        chunk_id="temporary",
        revision_id=rev.revision_id,
        extraction_id=dep.extraction_id,
        policy_id=p.policy_id("fixture"),
        fragments=(fragment, p.Separator(schema_version=1, kind="separator", text="|"), fragment),
        text=text[1:5] + "|" + text[1:5],
        text_sha256=digest(text[1:5] + "|" + text[1:5]),
        counts=(
            p.TokenCount(
                schema_version=1, availability="unavailable", count=None, provenance="not measured"
            ),
        ),
    )
    chunk = chunk.model_copy(update={"chunk_id": p.chunk_id(chunk)})
    return rev, dep, block, registry, chunk


def test_exact_unicode_and_repeated_header():
    rev, dep, block, registry, chunk = fixture()
    assert registry.bind_chunk(chunk).labels == ("private",)
    assert chunk.text == "😀e\u0301\n|😀e\u0301\n"
    assert registry.bind_chunk(chunk).revision_id == rev.revision_id


def old_chunk_id(chunk):
    checked = p.Chunk.model_validate(chunk.model_dump(warnings=False))
    payload = {"version": 1, "kind": "chunk", "record": checked.model_dump(exclude={"chunk_id"})}
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return "sha256:" + digest("slaif-fingerprint-v1\n" + encoded)


@pytest.mark.parametrize("observation", ["available", "unavailable", "absent"])
def test_chunk_id_and_bound_scope_match_old_projection(observation):
    rev, _, _, registry, chunk = fixture()
    if observation == "available":
        count = p.TokenCount(
            schema_version=1, availability="available", count=9, provenance="synthetic observation"
        )
        chunk = chunk.model_copy(update={"counts": (count,)})
    elif observation == "absent":
        chunk = chunk.model_copy(update={"counts": ()})
    expected_id = old_chunk_id(chunk)
    assert p.chunk_id(chunk) == expected_id
    bound = chunk.model_copy(update={"chunk_id": expected_id})
    assert p.chunk_id(bound) == expected_id
    assert registry.bind_chunk(bound) == p.Scope(
        schema_version=1,
        document_id="doc",
        revision_id=rev.revision_id,
        corpus="c",
        version="v1",
        labels=("private",),
        processing_approved=True,
        redistribution_rights="prohibited",
    )


def assert_chunk_refusal(operation, value, message):
    with pytest.raises(p.ProvenanceError) as caught:
        operation(value)
    assert type(caught.value) is p.ProvenanceError
    assert str(caught.value) == message
    assert caught.value.__cause__ is None and caught.value.__suppress_context__


@pytest.mark.parametrize("malformed", ["source-fragment", "separator", "count", "chunk"])
def test_chunk_boundaries_refuse_malformed_copies(malformed):
    _, _, _, registry, chunk = fixture()
    source, separator, last = chunk.fragments
    if malformed == "source-fragment":
        changes = {"fragments": (source.model_copy(update={"start": True}), separator, last)}
    elif malformed == "separator":
        changes = {"fragments": (source, separator.model_copy(update={"text": ""}), last)}
    elif malformed == "count":
        changes = {"counts": (chunk.counts[0].model_copy(update={"count": 0}),)}
    else:
        changes = {"heading_path": ["synthetic heading"]}
    copied = chunk.model_copy(update=changes)
    assert_chunk_refusal(p.chunk_id, copied, "invalid chunk")
    assert_chunk_refusal(registry.bind_chunk, copied, "invalid chunk binding")


@pytest.mark.parametrize(
    "mismatch", ["copied-text", "assembled-text", "text-digest", "count", "id"]
)
def test_chunk_binding_refuses_schema_valid_mismatches(mismatch):
    _, _, _, registry, chunk = fixture()
    if mismatch == "copied-text":
        source, separator, last = chunk.fragments
        copied = source.model_copy(update={"copied_text": "synthetic"})
        text = copied.copied_text + separator.text + last.copied_text
        changed = chunk.model_copy(
            update={
                "fragments": (copied, separator, last),
                "text": text,
                "text_sha256": digest(text),
            }
        )
    elif mismatch == "assembled-text":
        text = chunk.text + "!"
        changed = chunk.model_copy(update={"text": text, "text_sha256": digest(text)})
    elif mismatch == "text-digest":
        changed = chunk.model_copy(update={"text_sha256": "0" * 64})
    elif mismatch == "count":
        count = p.TokenCount(
            schema_version=1, availability="available", count=9, provenance="synthetic observation"
        )
        changed = chunk.model_copy(update={"counts": (count,)})
    else:
        changed = chunk.model_copy(update={"chunk_id": "sha256:" + "0" * 64})
    expected_id = old_chunk_id(changed)
    assert p.chunk_id(changed) == expected_id
    if mismatch in {"copied-text", "assembled-text", "text-digest"}:
        changed = changed.model_copy(update={"chunk_id": expected_id})
    else:
        assert changed.chunk_id != expected_id
    assert_chunk_refusal(registry.bind_chunk, changed, "invalid chunk binding")


def test_direct_bind_and_public_id_each_take_one_fresh_deep_snapshot(monkeypatch):
    _, _, _, registry, chunk = fixture()
    expected_id = old_chunk_id(chunk)
    original_snapshot = p._snapshot
    snapshots = []

    def observe_snapshot(raw, cls):
        checked = original_snapshot(raw, cls)
        if cls is p.Chunk:
            assert raw is chunk
            snapshots.append(checked)
        return checked

    monkeypatch.setattr(p, "_snapshot", observe_snapshot)
    scope = registry.bind_chunk(chunk)
    assert len(snapshots) == 1
    assert registry.bind_chunk(chunk) == scope
    assert len(snapshots) == 2
    assert p.chunk_id(chunk) == expected_id
    assert len(snapshots) == 3
    inputs = (chunk, *snapshots)
    assert len({id(value) for value in inputs}) == 4
    assert len({id(value.fragments[0]) for value in inputs}) == 4
    assert len({id(value.counts[0]) for value in inputs}) == 4


@pytest.mark.parametrize(
    "changes",
    [
        dict(start=True),
        dict(start=-1),
        dict(end=100),
        dict(start=2, end=2),
        dict(copied_text="wrong"),
        dict(block_id="missing"),
    ],
)
def test_bad_fragments_fail_without_input(changes):
    _, _, _, registry, chunk = fixture()
    fragment = chunk.fragments[0].model_copy(update=changes)
    bad = chunk.model_copy(update={"fragments": (fragment,)})
    with pytest.raises(p.ProvenanceError, match="^invalid chunk binding$"):
        registry.bind_chunk(bad)


def test_corrupt_references_and_forged_models():
    rev, dep, block, _, chunk = fixture()
    for bad in (
        rev.model_copy(update={"blob": "b" * 64}),
        rev.model_copy(update={"source": rev.source.model_copy(update={"access_labels": None})}),
        rev.model_copy(update={"revision_id": "sha256:" + "0" * 64}),
    ):
        with pytest.raises(p.ProvenanceError):
            p.catalog((bad,))
    for bad in (
        block.model_copy(update={"text": "changed"}),
        block.model_copy(update={"extraction_id": "unknown"}),
    ):
        with pytest.raises(p.ProvenanceError):
            p.Registry((rev,), (dep,), (bad,))
    with pytest.raises(p.ProvenanceError):
        p.Registry((rev,), (dep,), (block, block))
    with pytest.raises(p.ProvenanceError):
        p.Registry((rev,), (dep.model_copy(update={"definition": "changed"}),), (block,))
    with pytest.raises(p.ProvenanceError):
        fixture()[3].bind_chunk(chunk.model_copy(update={"text_sha256": "wrong"}))


def test_counts_and_visual_requirements():
    with pytest.raises(ValidationError):
        p.TokenCount(schema_version=1, availability="available", count=None, provenance="fixture")
    with pytest.raises(ValidationError):
        p.TokenCount(schema_version=1, availability="unavailable", count=0, provenance="fixture")
    rev, dep, block, registry, _ = fixture()
    visual = block.model_copy(update={"origin": "visual_transcription"})
    with pytest.raises(p.ProvenanceError):
        p.Registry((rev,), (dep,), (visual,))
    visual = visual.model_copy(update={"page_ref": "page", "uncertainty": "unreadable"})
    p.Registry((rev,), (dep,), (visual,))
    derived = p.Derived(
        schema_version=1,
        artifact_id="d",
        origin="interpretation",
        target_revision=rev.revision_id,
        support_blocks=("b",),
        text="description",
        page_ref="page",
        uncertainty="uncertain",
    )
    assert registry.bind_derived(derived).labels == ("private",)
    with pytest.raises(p.ProvenanceError):
        registry.bind_derived(derived.model_copy(update={"page_ref": None}))


def test_reader_intersection():
    rev, _, _, registry, chunk = fixture()
    scope = registry.bind_chunk(chunk)
    grant = p.Grants(schema_version=1, corpora=("c",), versions=("v1",), labels=("private",))
    assert p.reader_allows(scope, grant)
    assert not p.reader_allows(scope, None)
    assert not p.reader_allows(scope, grant.model_copy(update={"labels": ()}))
    assert not p.reader_allows(scope, grant, p.Restrictions(schema_version=1, corpora=("other",)))
    assert not p.reader_allows(scope, grant.model_copy(update={"versions": ()}))


def test_safe_record_admission_and_roundtrip():
    import json

    _, _, _, registry, chunk = fixture()
    raw = chunk.model_dump(mode="json")
    parsed = p.admit_record("Chunk", raw)
    assert parsed == chunk and registry.bind_chunk(parsed).labels == ("private",)
    assert p.admit_record("Chunk", json.dumps(raw, ensure_ascii=False).encode()) == chunk
    canary = "PRIVATE_FIELD_CANARY"
    bad_values = [
        dict(raw, **{canary: "secret"}),
        dict(raw, fragments=[dict(raw["fragments"][0], **{canary: "secret"})]),
        b'{"schema_version":1,"schema_version":1}',
        b'{"schema_version":1,"text":"\\ud800"}',
        b"{" + b" " * p.MAX_ADMISSION_BYTES + b"}",
        {"schema_version": 1, "x": float("nan")},
    ]
    for value in bad_values:
        with pytest.raises(p.ProvenanceError) as caught:
            p.admit_record("Chunk", value)
        assert str(caught.value) == "invalid record"
        assert canary not in str(caught.value)
        assert caught.value.__cause__ is None and caught.value.__suppress_context__
    with pytest.raises(p.ProvenanceError, match="^invalid record$"):
        p.admit_record(canary, {})
    cyclic = {}
    cyclic["x"] = cyclic
    with pytest.raises(p.ProvenanceError, match="^invalid record$"):
        p.admit_record("Chunk", cyclic)


def second_chunk(chunk, **updates):
    fragment = p.SourceFragment(
        schema_version=1, kind="source", block_id="b", start=0, end=1, copied_text="H"
    )
    values = dict(fragments=(fragment,), text="H", text_sha256=digest("H"))
    values.update(updates)
    result = chunk.model_copy(update=values)
    return result.model_copy(update={"chunk_id": p.chunk_id(result)})


def test_neighbor_binding_and_unknown_relations():
    _, _, _, registry, first = fixture()
    second = second_chunk(first)
    left = p.admit_record(
        "Neighbors",
        dict(
            schema_version=1,
            chunk_id=first.chunk_id,
            previous_chunk_id=None,
            next_chunk_id=second.chunk_id,
        ),
    )
    right = p.admit_record(
        "Neighbors",
        dict(
            schema_version=1,
            chunk_id=second.chunk_id,
            previous_chunk_id=first.chunk_id,
            next_chunk_id=None,
        ),
    )
    assert registry.bind_neighbors((first, second), (left, right)) == (left, right)
    assert registry.bind_neighbors((first, second), (left,)) == (left,)
    assert registry.bind_neighbors((first,), ()) == ()
    for bad in (
        left.model_copy(update={"next_chunk_id": "unknown"}),
        left.model_copy(update={"next_chunk_id": first.chunk_id}),
        left.model_copy(update={"previous_chunk_id": second.chunk_id}),
    ):
        with pytest.raises(p.ProvenanceError, match="^invalid neighbor binding$"):
            registry.bind_neighbors((first, second), (bad,))
    with pytest.raises(p.ProvenanceError):
        registry.bind_neighbors((first, first), (left,))
    with pytest.raises(p.ProvenanceError):
        registry.bind_neighbors((first, second), (left, left))
    incompatible = second_chunk(first, policy_id=p.policy_id("other"))
    bad = left.model_copy(update={"next_chunk_id": incompatible.chunk_id})
    with pytest.raises(p.ProvenanceError):
        registry.bind_neighbors((first, incompatible), (bad,))


def test_neighbor_cross_revision_and_conflicting_reciprocal():
    rev, dep, block, _, first = fixture()
    other_rev = revision(title="metadata change")
    other_dep = p.Dependency(
        schema_version=1,
        revision_id=other_rev.revision_id,
        extraction_id=dep.extraction_id,
        definition=dep.definition,
    )
    other_block = block.model_copy(
        update={"block_id": "other", "revision_id": other_rev.revision_id}
    )
    registry = p.Registry((rev, other_rev), (dep, other_dep), (block, other_block))
    fragment = p.SourceFragment(
        schema_version=1, kind="source", block_id="other", start=0, end=1, copied_text="H"
    )
    other = first.model_copy(
        update={
            "revision_id": other_rev.revision_id,
            "fragments": (fragment,),
            "text": "H",
            "text_sha256": digest("H"),
        }
    )
    other = other.model_copy(update={"chunk_id": p.chunk_id(other)})
    link = p.Neighbors(
        schema_version=1,
        chunk_id=first.chunk_id,
        previous_chunk_id=None,
        next_chunk_id=other.chunk_id,
    )
    with pytest.raises(p.ProvenanceError):
        registry.bind_neighbors((first, other), (link,))
    second = second_chunk(first)
    third = second_chunk(first, heading_path=("another",))
    left = link.model_copy(update={"next_chunk_id": second.chunk_id})
    conflicting = p.Neighbors(
        schema_version=1,
        chunk_id=second.chunk_id,
        previous_chunk_id=third.chunk_id,
        next_chunk_id=None,
    )
    with pytest.raises(p.ProvenanceError):
        registry.bind_neighbors((first, second, third), (left, conflicting))


def neighbor_fixture(first):
    second = second_chunk(first)
    left = p.Neighbors(
        schema_version=1,
        chunk_id=first.chunk_id,
        previous_chunk_id=None,
        next_chunk_id=second.chunk_id,
    )
    right = p.Neighbors(
        schema_version=1,
        chunk_id=second.chunk_id,
        previous_chunk_id=first.chunk_id,
        next_chunk_id=None,
    )
    return (first, second), (right, left)


def test_neighbor_binding_takes_one_fresh_deep_snapshot_per_chunk(monkeypatch):
    rev, _, _, registry, first = fixture()
    chunks, links = neighbor_fixture(first)
    scope = p.Scope(
        schema_version=1,
        document_id="doc",
        revision_id=rev.revision_id,
        corpus="c",
        version="v1",
        labels=("private",),
        processing_approved=True,
        redistribution_rights="prohibited",
    )
    for chunk in chunks:
        assert chunk.chunk_id == p.chunk_id(chunk) == old_chunk_id(chunk)
    original_snapshot = p._snapshot
    snapshots = []

    def observe_snapshot(raw, cls):
        checked = original_snapshot(raw, cls)
        if cls is p.Chunk:
            snapshots.append((raw, checked))
        return checked

    monkeypatch.setattr(p, "_snapshot", observe_snapshot)
    for _ in range(2):
        assert registry.bind_chunk(first) == scope
        assert registry.bind_neighbors(chunks, links) == links

    expected_inputs = (first, *chunks) * 2
    assert len(snapshots) == len(expected_inputs)
    for (raw, checked), expected in zip(snapshots, expected_inputs, strict=True):
        assert raw is expected
        assert checked == raw
    values = (*chunks, *(checked for _, checked in snapshots))
    assert len({id(value) for value in values}) == len(values)
    assert len({id(value.fragments[0]) for value in values}) == len(values)
    # The fixture's original chunks share a count. Each binding snapshots it afresh.
    counts = (first.counts[0], *(checked.counts[0] for _, checked in snapshots))
    assert len({id(count) for count in counts}) == len(counts)


def test_public_bindings_refuse_malformed_nested_chunks_after_success():
    _, _, _, registry, first = fixture()
    chunks, links = neighbor_fixture(first)
    registry.bind_chunk(first)
    assert registry.bind_neighbors(chunks, links) == links
    source, separator, last = first.fragments
    for changes in (
        {"fragments": (source.model_copy(update={"start": True}), separator, last)},
        {"fragments": (source, separator.model_copy(update={"text": ""}), last)},
        {"counts": (first.counts[0].model_copy(update={"count": 0}),)},
    ):
        changed = first.model_copy(update=changes)
        assert_chunk_refusal(registry.bind_chunk, changed, "invalid chunk binding")
        assert_chunk_refusal(
            lambda value: registry.bind_neighbors((value, chunks[1]), links),
            changed,
            "invalid neighbor binding",
        )


def test_public_bindings_refuse_changed_chunk_values_after_success():
    _, _, _, registry, first = fixture()
    chunks, links = neighbor_fixture(first)
    registry.bind_chunk(first)
    assert registry.bind_neighbors(chunks, links) == links
    source, separator, last = first.fragments
    copied = source.model_copy(update={"copied_text": "synthetic"})
    copied_text = copied.copied_text + separator.text + last.copied_text
    for changes in (
        {"revision_id": "sha256:" + "0" * 64},
        {"extraction_id": p.extraction_id("other")},
        {"policy_id": "synthetic policy"},
        {
            "fragments": (copied, separator, last),
            "text": copied_text,
            "text_sha256": digest(copied_text),
        },
        {"text": first.text + "!", "text_sha256": digest(first.text + "!")},
        {"text_sha256": "0" * 64},
        {"chunk_id": "sha256:" + "0" * 64},
    ):
        changed = first.model_copy(update=changes)
        if "chunk_id" not in changes:
            changed = changed.model_copy(update={"chunk_id": old_chunk_id(changed)})
        # Matching link IDs leave chunk binding itself responsible for the refusal.
        right, left = links
        changed_links = (
            right.model_copy(update={"previous_chunk_id": changed.chunk_id}),
            left.model_copy(update={"chunk_id": changed.chunk_id}),
        )
        assert_chunk_refusal(registry.bind_chunk, changed, "invalid chunk binding")
        assert_chunk_refusal(
            lambda value: registry.bind_neighbors((value, chunks[1]), changed_links),
            changed,
            "invalid neighbor binding",
        )


def test_neighbor_binding_honors_public_bind_override(monkeypatch):
    rev, dep, block, _, first = fixture()
    chunks, links = neighbor_fixture(first)
    calls = []

    class ObservedRegistry(p.Registry):
        def bind_chunk(self, raw):
            calls.append(raw)
            return super().bind_chunk(raw)

    registry = ObservedRegistry((rev,), (dep,), (block,))
    assert registry.bind_neighbors(chunks, links) == links
    assert tuple(calls) == chunks
    assert all(checked is not raw for checked, raw in zip(calls, chunks, strict=True))

    def refuse_override(raw):
        assert raw == first and raw is not first
        raise ValueError("synthetic override refusal")

    monkeypatch.setattr(registry, "bind_chunk", refuse_override)
    with pytest.raises(p.ProvenanceError, match="^invalid neighbor binding$"):
        registry.bind_neighbors(chunks, links)
