"""Fresh original-backed enriched membership composition against actual stores.

The private enriched builder and source validator are exercised against real
original-backed ingestion bundles from the cached synthetic native fixture:
two selected original bundles with enriched rows plus one explicitly
selected original whose enriched map omits every row, so its entry carries
the authorized empty-row ordinals (original-only eligibility; no
matched-cohort claim).  The membership bytes are rebuilt from the current
originals and compared byte-for-byte, the ordinary raw entry stays
byte-stable on the same rows, a refreshed structural hash cannot make an
invented scope or bundle valid, and bounded absent or changed original
fixtures are refused.  The per-row owner references remain value-only
fixtures in this lane: the actual source proof covers the source entries
only, while the reference's current owner is matched by the later
whole-file validator against independently matched COMPLETE-owner evidence.
No model or tokenizer starts after the original fixtures exist: subprocess
spawning, store publication and file writes are forbidden in the proven
paths.
"""

import hashlib
import json
import os
import subprocess

import pytest

from test_native_tokenizers import make_native
from test_raw_snapshot_manifest import record
from test_raw_snapshot_rows import h
from test_retrieval_representation_composition import make_bundle
from test_structured_text_composition import create_store
from slaif_raggedized_helper import derived_store, embedding_vectors, ingestion_store
from slaif_raggedized_helper import raw_snapshot_membership as m
from slaif_raggedized_helper import raw_snapshot_rows as rows
from slaif_raggedized_helper import schema

SPACE = "a" * 64
DEFINITION = "b" * 64
REPRESENTATION = "c" * 64
EXECUTION = "d" * 64
RAW_MAP = "slaif-raw-row-map-v1"
ENRICHED_MAP = "slaif-enriched-row-map-v1"
ENRICHED_MEMBERSHIP = "slaif-enriched-source-membership-v1"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def enc(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode()


def references_for(count, base=7):
    return tuple(
        m.OwnerReference(i, "sha256:" + h(base + 3 * i), h(base + 3 * i + 1), h(base + 3 * i + 2))
        for i in range(count)
    )


@pytest.fixture
def actual(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    defs = (
        make(paths[0], "bge_body"),
        make(paths[0], "bge_representation"),
        make(paths[1], "reranker_pair"),
    )
    originals, revisions = create_store(
        tmp_path, "# Heading\n\n" + "alpha beta gamma delta. " * 600
    )
    derived = derived_store.Store(tmp_path / "store")
    try:
        bundles = []
        for revision in revisions:
            metadata, members, _, _ = make_bundle(originals, revision, defs, runtime)
            bundle_id = ingestion_store.publish(originals, derived, metadata, members)
            bundle = ingestion_store.load(originals, derived, bundle_id)
            scope = bundle.scope.model_dump(mode="json")
            bundles.append(
                dict(
                    revision=revision,
                    bundle_id=bundle_id,
                    chunks=[c.chunk_id for c in sorted(bundle.chunks, key=lambda c: c.chunk_id)],
                    scope=scope,
                    scope_hash=schema.fingerprint(
                        {"kind": "embedding-source-scope-v1", "scope": scope}
                    )[7:],
                    partition=schema.fingerprint(
                        {
                            "schema": 1,
                            "corpus": scope["corpus"],
                            "version": scope["version"],
                            "labels": scope["labels"],
                        }
                    ),
                    extraction_id=bundle.dependency.extraction_id,
                    metadata_sha=digest(bundle.metadata_json),
                    policy=json.loads(bundle.metadata_json)["chunking"]["policy_id"],
                )
            )
        assert len(bundles) == 3
        assert len({b["policy"] for b in bundles}) == 1
        assert all(len(b["chunks"]) >= 2 for b in bundles)
        assert len({b["partition"] for b in bundles}) == 2
        assert bundles[0]["partition"] == bundles[2]["partition"]
        yield originals, derived, bundles
    finally:
        derived.close()
        originals.close()


def planned_rows(bundles, take):
    result = []
    for bundle, count in zip(bundles, take):
        for chunk_id in bundle["chunks"][:count]:
            result.append(
                dict(
                    chunk_id=chunk_id,
                    revision_id=bundle["revision"].revision_id,
                    extraction_id=bundle["extraction_id"],
                    bundle_container_id=bundle["bundle_id"],
                    bundle_metadata_sha256=bundle["metadata_sha"],
                    source_scope_sha256=bundle["scope_hash"],
                    partition_id=bundle["partition"],
                    representation_id=digest(
                        f"rep:{bundle['bundle_id']}:{chunk_id}".encode()
                    ),
                    rendered_sha256=digest(
                        f"rendered:{bundle['bundle_id']}:{chunk_id}".encode()
                    ),
                    input_sha256=digest(f"input:{bundle['bundle_id']}:{chunk_id}".encode()),
                    token_count=2,
                    batch_container_id=digest(
                        f"batch:{bundle['bundle_id']}:{chunk_id}".encode()
                    ),
                    batch_metadata_sha256=digest(
                        f"batch-meta:{bundle['bundle_id']}:{chunk_id}".encode()
                    ),
                    batch_row=0,
                    execution_fingerprint=EXECUTION,
                )
            )
    result.sort(key=lambda r: (r["partition_id"], r["chunk_id"], r["representation_id"]))
    running = {}
    for index, row in enumerate(result):
        row["ordinal"] = index
        row["partition_row"] = running.get(row["partition_id"], 0)
        running[row["partition_id"]] = row["partition_row"] + 1
    return result


def map_object(kind, row_list, policy):
    return dict(
        schema=1,
        kind=kind,
        space_id=SPACE,
        definition_fingerprint="sha256:" + DEFINITION,
        representation_policy_fingerprint=REPRESENTATION,
        chunk_policy_fingerprint=policy[7:],
        normalization_policy_id=embedding_vectors.POLICY_ID,
        rows=row_list,
    )


def core_for(map_bytes, membership_bytes, active):
    parsed = rows._parse_enriched(map_bytes)
    value = record()
    value["kind"] = "slaif-enriched-snapshot-core-v1"
    value["representation"] = "enriched"
    value["row_count"] = len(parsed.rows)
    value["chunk_policy_fingerprint"] = parsed.chunk_policy_fingerprint
    value["representation_policy_fingerprint"] = parsed.representation_policy_fingerprint
    value["embedding"]["space_id"] = parsed.space_id
    value["embedding"]["definition_fingerprint"] = parsed.definition_fingerprint
    value["embedding"]["normalization_policy_id"] = parsed.normalization_policy_id
    value["embedding"]["corpus_execution_fingerprints"] = sorted(
        {r.execution_fingerprint for r in parsed.rows}
    )
    value["files"][0].update(
        schema=ENRICHED_MAP, bytes=len(map_bytes), sha256=digest(map_bytes)
    )
    value["files"][1].update(
        schema=ENRICHED_MEMBERSHIP, bytes=len(membership_bytes), sha256=digest(membership_bytes)
    )
    value["sources"]["active_revisions"] = list(active)
    for index, (partition, partition_digest) in enumerate(parsed.partition_hashes):
        dense_path, terms_path = f"z/{index}/dense", f"z/{index}/terms"
        value["files"].extend(
            [
                dict(
                    path=dense_path,
                    role="dense",
                    schema="slaif-normalized-fp32le-d1024-npy-v1",
                    bytes=4,
                    sha256=h(1),
                ),
                dict(
                    path=terms_path,
                    role="lexical_terms",
                    schema="slaif-enriched-lexical-terms-v1",
                    bytes=4,
                    sha256=h(2),
                ),
            ]
        )
        value["partitions"].append(
            dict(
                partition_id=partition,
                row_count=sum(r.partition_id == partition for r in parsed.rows),
                row_map_sha256=partition_digest,
                dense_path=dense_path,
                lexical_path=terms_path,
            )
        )
    value["validation"] = dict(state="passed", validator_fingerprint=h(3))
    return enc(value)


def admit(originals, derived, bundles, take=(2, 1, 0)):
    row_list = planned_rows(bundles, take)
    policy = bundles[0]["policy"]
    map_bytes = enc(map_object(ENRICHED_MAP, row_list, policy))
    ids = tuple(sorted(b["bundle_id"] for b in bundles))
    rebuilt = m._build_enriched(
        originals, derived, map_bytes, ids, (), references_for(len(row_list))
    )
    core_bytes = core_for(
        map_bytes, rebuilt.membership_bytes, [e.revision_id for e in rebuilt.entries]
    )
    return row_list, map_bytes, ids, core_bytes, rebuilt


def test_actual_multi_source_positive_with_empty_source(actual):
    originals, derived, bundles = actual
    row_list, map_bytes, ids, core_bytes, rebuilt = admit(originals, derived, bundles)
    assert type(rebuilt) is m.EnrichedMembership
    assert rebuilt.row_count == 3
    assert len(rebuilt.entries) == 3
    assert {e.bundle_container_id for e in rebuilt.entries} == set(ids)
    ordinals_by_bundle = {b["bundle_id"]: [] for b in bundles}
    for row in row_list:
        ordinals_by_bundle[row["bundle_container_id"]].append(row["ordinal"])
    for entry in rebuilt.entries:
        assert entry.ordinals == tuple(sorted(ordinals_by_bundle[entry.bundle_container_id]))
    empty = next(e for e in rebuilt.entries if e.bundle_container_id == bundles[2]["bundle_id"])
    assert empty.ordinals == ()
    assert [r.ordinal for r in rebuilt.references] == [0, 1, 2]
    # Current source byte equality: rebuilt from the current originals, the
    # enriched membership re-parses to the exact supplied bytes.
    result = m._validate_enriched(
        originals, derived, core_bytes, map_bytes, rebuilt.membership_bytes
    )
    assert result.membership_bytes == rebuilt.membership_bytes
    # Stable raw bytes: the ordinary raw entry keeps its exact carrier and
    # byte-stable output on the same rows, including the empty-source entry.
    raw_map = enc(map_object(RAW_MAP, row_list, bundles[0]["policy"]))
    raw = m.build(originals, derived, raw_map, ids, ())
    raw_again = m.build(originals, derived, raw_map, ids, ())
    assert raw.membership_bytes == raw_again.membership_bytes
    assert raw.entries == rebuilt.entries
    assert raw.sha256 != rebuilt.sha256


def test_no_model_or_tokenizer_after_originals(actual, monkeypatch):
    originals, derived, bundles = actual
    row_list, map_bytes, ids, core_bytes, rebuilt = admit(originals, derived, bundles)

    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected side effect")

    monkeypatch.setattr(subprocess, "Popen", forbidden)
    monkeypatch.setattr(derived_store.Store, "publish", forbidden)
    with monkeypatch.context() as patch:
        patch.setattr(os, "write", forbidden)
        result = m._validate_enriched(
            originals, derived, core_bytes, map_bytes, rebuilt.membership_bytes
        )
    assert result.membership_bytes == rebuilt.membership_bytes


def test_refreshed_hash_cannot_make_invented_scope_valid(actual):
    originals, derived, bundles = actual
    row_list, map_bytes, ids, core_bytes, rebuilt = admit(originals, derived, bundles)
    membership = json.loads(rebuilt.membership_bytes)
    entry = next(
        e for e in membership["entries"] if e["bundle_container_id"] == bundles[0]["bundle_id"]
    )
    entry["scope"]["document_id"] += "-forged"
    entry["source_scope_sha256"] = schema.fingerprint(
        {"kind": "embedding-source-scope-v1", "scope": entry["scope"]}
    )[7:]
    forged_membership = enc(membership)
    core = json.loads(core_bytes)
    descriptor = next(f for f in core["files"] if f["path"] == core["membership_path"])
    descriptor.update(bytes=len(forged_membership), sha256=digest(forged_membership))
    with pytest.raises(m.MembershipError):
        m._validate_enriched(originals, derived, enc(core), map_bytes, forged_membership)


def test_refreshed_hash_cannot_make_invented_bundle_valid(actual):
    originals, derived, bundles = actual
    row_list, map_bytes, ids, core_bytes, rebuilt = admit(originals, derived, bundles)
    invented = tuple(sorted(ids + ("f" * 64,)))
    with pytest.raises(m.MembershipError):
        m._build_enriched(
            originals, derived, map_bytes, invented, (), references_for(3)
        )


def test_changed_original_fixture_refused_and_restored(actual):
    originals, derived, bundles = actual
    row_list, map_bytes, ids, core_bytes, rebuilt = admit(originals, derived, bundles)
    blob = originals.root / "blobs" / bundles[0]["revision"].blob
    saved = blob.read_bytes()
    try:
        blob.write_bytes(b"corrupted original")
        with pytest.raises(m.MembershipError):
            m._build_enriched(
                originals, derived, map_bytes, ids, (), references_for(3)
            )
        with pytest.raises(m.MembershipError):
            m._validate_enriched(
                originals, derived, core_bytes, map_bytes, rebuilt.membership_bytes
            )
    finally:
        blob.write_bytes(saved)
    result = m._validate_enriched(
        originals, derived, core_bytes, map_bytes, rebuilt.membership_bytes
    )
    assert result.membership_bytes == rebuilt.membership_bytes


def test_absent_original_fixture_refused(actual):
    originals, derived, bundles = actual
    row_list, map_bytes, ids, core_bytes, rebuilt = admit(originals, derived, bundles)
    blob = originals.root / "blobs" / bundles[0]["revision"].blob
    saved = blob.read_bytes()
    try:
        blob.unlink()
        with pytest.raises(m.MembershipError):
            m._build_enriched(
                originals, derived, map_bytes, ids, (), references_for(3)
            )
    finally:
        blob.write_bytes(saved)


def test_entry_scope_and_metadata_mismatches_refused(actual):
    originals, derived, bundles = actual
    row_list, map_bytes, ids, core_bytes, rebuilt = admit(originals, derived, bundles)
    refs = references_for(3)
    policy = bundles[0]["policy"]

    def build_with(rows_, map_bytes_, ids_=ids, withdrawn=()):
        return m._build_enriched(originals, derived, map_bytes_, ids_, withdrawn, refs)

    base = planned_rows(bundles, (2, 1, 0))
    base[0]["source_scope_sha256"] = "e" * 64
    with pytest.raises(m.MembershipError):
        build_with(base, enc(map_object(ENRICHED_MAP, base, policy)))
    base = planned_rows(bundles, (2, 1, 0))
    base[0]["bundle_metadata_sha256"] = "e" * 64
    with pytest.raises(m.MembershipError):
        build_with(base, enc(map_object(ENRICHED_MAP, base, policy)))
    base = planned_rows(bundles, (2, 1, 0))
    with pytest.raises(m.MembershipError):
        build_with(base, enc(map_object(ENRICHED_MAP, base, "sha256:" + "e" * 64)))
    # A selected revision also listed as withdrawn is refused.
    withdrawn = (bundles[0]["revision"].revision_id,)
    with pytest.raises(m.MembershipError):
        build_with(planned_rows(bundles, (2, 1, 0)), map_bytes, withdrawn=withdrawn)


def test_reference_cardinality_checked_before_work(actual, monkeypatch):
    originals, derived, bundles = actual
    row_list, map_bytes, ids, core_bytes, rebuilt = admit(originals, derived, bundles)
    calls = []

    def forbidden(*args, **kwargs):
        calls.append(True)
        raise AssertionError("unexpected store access")

    monkeypatch.setattr(ingestion_store, "load", forbidden)
    monkeypatch.setattr(derived_store.Store, "load", forbidden)
    for refs in (references_for(2), references_for(4)):
        with pytest.raises(m.MembershipError):
            m._build_enriched(originals, derived, map_bytes, ids, (), refs)
    assert not calls


def test_owner_references_stay_value_only(actual):
    originals, derived, bundles = actual
    row_list, map_bytes, ids, core_bytes, rebuilt = admit(originals, derived, bundles)
    assert rebuilt.references == references_for(3)
    for ref in rebuilt.references:
        assert ref.job_id.startswith("sha256:")
        # The builder persists only the value-only digests; no owner
        # location, journal path or annotation authority reaches the wire.
        assert ref.job_id.encode() in rebuilt.membership_bytes
        assert ref.plan_sha256.encode() in rebuilt.membership_bytes
        assert ref.member_sha256.encode() in rebuilt.membership_bytes
