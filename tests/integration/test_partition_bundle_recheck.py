"""Reopen the original and the container on every adjacent parse-slot hit."""

from dataclasses import replace
from contextlib import closing
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import derived_store, ingestion_bundle, ingestion_store
from slaif_raggedized_helper.source_admission import OriginalStore
from test_native_tokenizers import make_native
from test_owned_enriched_dual_partition_composition import _store_two
from test_retrieval_representation_composition import make_bundle


@pytest.fixture
def bundles(tmp_path, monkeypatch):
    paths, runtime, make = make_native(tmp_path)
    definitions = (
        make(paths[0], "bge_body"), make(paths[0], "bge_representation"),
        make(paths[1], "reranker_pair"),
    )
    originals, revisions = _store_two(tmp_path)
    derived_root = tmp_path / "derived"
    derived_root.mkdir(mode=0o700)
    with closing(originals), derived_store.Store(derived_root) as derived:
        ids = []
        for revision in revisions:
            metadata, members, _, _ = make_bundle(originals, revision, definitions, runtime)
            ids.append(ingestion_store.publish(originals, derived, metadata, members))

        events = []
        validate, load, read = (
            ingestion_bundle.validate, derived_store.Store.load, OriginalStore.read_verified,
        )

        def count_validate(*args):
            events.append(("parse", None))
            return validate(*args)

        def count_load(store, container_id):
            events.append(("derived", container_id))
            return load(store, container_id)

        def count_read(store, revision_id, *, max_bytes):
            events.append(("original", max_bytes))
            return read(store, revision_id, max_bytes=max_bytes)

        monkeypatch.setattr(ingestion_bundle, "validate", count_validate)
        monkeypatch.setattr(derived_store.Store, "load", count_load)
        monkeypatch.setattr(OriginalStore, "read_verified", count_read)
        yield originals, derived, ids, events


def _phases(events):
    return [phase for phase, _ in events]


def test_adjacent_equal_bytes_reopen_both_stores_and_isolate_nested_values(bundles):
    originals, derived, (first, _), events = bundles
    slot = ingestion_store._AdjacentBundleParse()
    initial = slot.load(originals, derived, first)
    source_title, block_text = initial.revision.source.title, initial.blocks[0].text
    object.__setattr__(initial.revision.source, "title", "changed")
    object.__setattr__(initial.blocks[0], "text", "changed")

    second = slot.load(originals, derived, first)
    assert (second.revision.source.title, second.blocks[0].text) == (source_title, block_text)
    object.__setattr__(second.blocks[0], "text", "changed again")
    third = slot.load(originals, derived, first)
    assert third.blocks[0].text == block_text
    assert _phases(events) == [
        "derived", "parse", "original", "derived", "original", "derived", "original",
    ]
    assert [cap for phase, cap in events[4:] if phase == "original"] == [
        third.revision.source.size, third.revision.source.size,
    ]


def test_nonadjacent_container_and_separate_slot_parse_again(bundles):
    originals, derived, (first, second), events = bundles
    slot = ingestion_store._AdjacentBundleParse()
    for container_id in (first, second, first):
        slot.load(originals, derived, container_id)
    ingestion_store._AdjacentBundleParse().load(originals, derived, first)
    assert _phases(events) == ["derived", "parse", "original"] * 4


@pytest.mark.parametrize("cap", [
    "_MAX_RECHECK_BYTES", "_MAX_RECHECK_CHUNKS", "_MAX_RECHECK_BLOCKS",
])
def test_over_limit_uses_full_parser(bundles, monkeypatch, cap):
    originals, derived, (first, _), events = bundles
    monkeypatch.setattr(ingestion_store, cap, 0)
    slot = ingestion_store._AdjacentBundleParse()
    assert slot.load(originals, derived, first) == slot.load(originals, derived, first)
    assert _phases(events) == ["derived", "parse", "original"] * 2
    assert slot._entry is None


@pytest.mark.parametrize("change", ["invalid-id", "member", "original"])
def test_mismatch_and_invalid_input_clear_prior_parse(bundles, monkeypatch, change):
    originals, derived, (first, _), events = bundles
    slot = ingestion_store._AdjacentBundleParse()
    slot.load(originals, derived, first)
    events.clear()

    with monkeypatch.context() as patch:
        if change == "member":
            load = derived_store.Store.load

            def changed_member(store, container_id):
                snapshot = load(store, container_id)
                member, *rest = snapshot.members
                return replace(snapshot, members=(replace(member, data=b""), *rest))

            patch.setattr(derived_store.Store, "load", changed_member)
        elif change == "original":
            read = OriginalStore.read_verified

            def changed_original(*args, **kwargs):
                revision, raw = read(*args, **kwargs)
                return revision, b"!" + raw[1:]

            patch.setattr(OriginalStore, "read_verified", changed_original)

        with pytest.raises(ingestion_store.IngestionStoreError, match="^ingestion store refused$"):
            slot.load(originals, derived, "invalid" if change == "invalid-id" else first)
    assert slot._entry is None
    assert _phases(events) == {
        "invalid-id": [], "member": ["derived", "parse"],
        "original": ["derived", "original", "parse", "original"],
    }[change]
    events.clear()
    slot.load(originals, derived, first)
    assert _phases(events) == ["derived", "parse", "original"]


@pytest.mark.parametrize("interrupted", [False, True])
def test_recheck_expiry_or_interruption_discards_parse(bundles, monkeypatch, interrupted):
    originals, derived, (first, _), events = bundles
    slot = ingestion_store._AdjacentBundleParse()
    slot.load(originals, derived, first)
    events.clear()
    read, clock, fault = OriginalStore.read_verified, [0.0], KeyboardInterrupt()

    def interrupted_or_late(*args, **kwargs):
        result = read(*args, **kwargs)
        if interrupted:
            raise fault
        clock[0] = 5.0
        return result

    monkeypatch.setattr(ingestion_store, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    monkeypatch.setattr(OriginalStore, "read_verified", interrupted_or_late)
    error = KeyboardInterrupt if interrupted else ingestion_store.IngestionStoreError
    with pytest.raises(error) as caught:
        slot.load(originals, derived, first)
    if interrupted:
        assert caught.value is fault
    assert _phases(events) == ["derived", "original"]
    assert slot._entry is None
