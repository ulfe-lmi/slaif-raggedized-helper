from contextlib import closing
from dataclasses import asdict, replace
import json
from pathlib import Path
import sys

import pytest

from slaif_raggedized_helper import (
    chunking,
    derived_store,
    ingestion_bundle,
    ingestion_prepare,
    ingestion_profile,
    ingestion_store,
    native_chunking as nc,
    provenance_jsonl as jl,
    provenance_records as p,
)
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))
from test_ingestion_profile import document, encoded  # noqa: E402
from test_native_tokenizers import make_native  # noqa: E402
from test_retrieval_representation_composition import make_bundle  # noqa: E402
from test_structured_text_composition import create_store  # noqa: E402


@pytest.mark.parametrize("cap", [None, 1, 16])
def test_profile_policy_roundtrip_and_snapshot(cap):
    doc = document()
    if cap is not None:
        doc["chunk_policy"]["max_source_fragments"] = cap
    profile = ingestion_profile.parse_profile(encoded(doc))
    snapshot = ingestion_prepare._profile_snapshot(profile)
    expected_type = chunking.Policy if cap is None else chunking.FragmentPolicy
    assert type(profile.chunk_policy) is type(snapshot.chunk_policy) is expected_type
    assert asdict(profile.chunk_policy) == asdict(snapshot.chunk_policy) == doc["chunk_policy"]
    assert snapshot.chunk_policy is not profile.chunk_policy


@pytest.mark.parametrize("cap", [True, None, "2", 2.0, 0, 17])
def test_profile_rejects_bad_fragment_cap(cap):
    doc = document()
    doc["chunk_policy"]["max_source_fragments"] = cap
    with pytest.raises(ingestion_profile.ProfileError):
        ingestion_profile.parse_profile(encoded(doc))


@pytest.mark.parametrize("enabled", [False, True])
@pytest.mark.parametrize("change", ["missing", "extra", "wrong_type", "not_mapping"])
def test_profile_rejects_inexact_policy_shape(enabled, change):
    doc = document()
    policy = doc["chunk_policy"]
    if enabled:
        policy["max_source_fragments"] = 16
    if change == "missing":
        del policy["target"]
    elif change == "extra":
        policy["extra"] = 1
    elif change == "wrong_type":
        policy["target"] = True
    else:
        doc["chunk_policy"] = list(policy.items())
    with pytest.raises(ingestion_profile.ProfileError):
        ingestion_profile.parse_profile(encoded(doc))


@pytest.mark.parametrize("shape", ["base_with_cap", "enabled_without_cap", "subclass",
                                   "enabled_with_extra", "enabled_with_bad_type"])
def test_prepare_refuses_forged_policy_snapshot(shape):
    class ForeignPolicy(chunking.Policy):
        pass

    if shape == "subclass":
        policy = ForeignPolicy()
    elif shape == "base_with_cap":
        policy = chunking.Policy()
        object.__setattr__(policy, "max_source_fragments", 16)
    else:
        policy = chunking.FragmentPolicy(max_source_fragments=16)
        if shape == "enabled_without_cap":
            object.__delattr__(policy, "max_source_fragments")
        elif shape == "enabled_with_extra":
            object.__setattr__(policy, "extra", 1)
        else:
            object.__setattr__(policy, "max_source_fragments", True)
    profile = ingestion_profile.parse_profile(encoded(document()))
    with pytest.raises(ValueError):
        ingestion_prepare._profile_snapshot(replace(profile, chunk_policy=policy))


def _encode_records(kind, values):
    return jl.encode(kind, tuple(value.model_dump_json().encode() for value in values))


def _rebind(metadata, members, original_chunk, fragments, cap):
    metadata = json.loads(metadata)
    header = metadata["chunking"]
    definition = json.loads(header["policy_definition"])
    if cap is not None:
        header["policy"]["max_source_fragments"] = cap
        definition["policy"]["max_source_fragments"] = cap
    header["policy_definition"] = nc._json(definition).decode()
    header["policy_id"] = p.policy_id(header["policy_definition"])
    chunk = original_chunk.model_copy(
        update={"fragments": fragments, "policy_id": header["policy_id"]}
    )
    chunk = chunk.model_copy(update={"chunk_id": p.chunk_id(chunk)})
    link = p.Neighbors(schema_version=1, chunk_id=chunk.chunk_id,
                       previous_chunk_id=None, next_chunk_id=None)
    records = dict(members)
    receipts = json.loads(records["receipts"])
    for receipt in receipts["receipts"]:
        receipt["chunk_id"] = chunk.chunk_id
    records.update(chunks=_encode_records("Chunk", (chunk,)),
                   neighbors=_encode_records("Neighbors", (link,)), receipts=nc._json(receipts))
    return nc._json(metadata), tuple(records.items())


def test_prepare_and_reopen_fragment_cap_with_exact_rebound_bundle(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    definitions = (
        make(paths[0], "bge_body"), make(paths[0], "bge_representation"),
        make(paths[1], "reranker_pair"),
    )
    text = "hello world hello world\n"
    originals, revisions = create_store(tmp_path, text)
    derived_root = tmp_path / "derived"
    derived_root.mkdir(mode=0o700)
    legacy_policy = chunking.Policy(pair_max=1280)
    enabled_policy = chunking.FragmentPolicy(pair_max=1280, max_source_fragments=16)
    profile = ingestion_profile.Profile(runtime, *definitions, None, legacy_policy)
    revision = revisions[0]
    with closing(originals), closing(derived_store.Store(derived_root)) as derived:
        metadata, members, _, result = make_bundle(originals, revision, definitions, runtime)
        chunk, = result.chunks
        fragment, = chunk.fragments
        assert type(fragment) is p.SourceFragment and fragment.copied_text == text

        def prepare(selected):
            summary = ingestion_prepare.prepare(
                tmp_path / "store", derived_root, revision.revision_id, "structured_text",
                replace(profile, chunk_policy=selected), query="hello",
            )
            return ingestion_store.load(originals, derived, summary["bundle_id"])

        legacy = prepare(legacy_policy)
        assert legacy.metadata_json == metadata and legacy.members == members
        enabled = prepare(enabled_policy)
        enabled_metadata, enabled_members = _rebind(metadata, members, chunk, chunk.fragments, 16)
        assert enabled.metadata_json == enabled_metadata and enabled.members == enabled_members
        assert type(enabled.policy) is chunking.FragmentPolicy
        assert enabled.chunks[0].policy_id != chunk.policy_id
        assert enabled.chunks[0].chunk_id != chunk.chunk_id
        assert enabled.chunks[0].fragments == chunk.fragments

        def split(count):
            stops = (*range(1, count), len(text))
            starts = (0, *stops[:-1])
            return tuple(fragment.model_copy(update={
                "start": start, "end": stop, "copied_text": text[start:stop],
            }) for start, stop in zip(starts, stops, strict=True))

        at_cap, above_cap = split(16), split(17)
        metadata_at_cap, members_at_cap = _rebind(metadata, members, chunk, at_cap, 16)
        admitted = ingestion_bundle.validate(originals, metadata_at_cap, members_at_cap)
        assert admitted.chunks[0].fragments == at_cap
        assert admitted.chunks[0].counts == chunk.counts

        uncapped_metadata, uncapped_members = _rebind(metadata, members, chunk, above_cap, None)
        uncapped = ingestion_bundle.validate(originals, uncapped_metadata, uncapped_members)
        assert uncapped.chunks[0].fragments == above_cap
        over_metadata, over_members = _rebind(metadata, members, chunk, above_cap, 16)
        with pytest.raises(ingestion_bundle.BundleError, match="^ingestion bundle refused$"):
            ingestion_bundle.validate(originals, over_metadata, over_members)
