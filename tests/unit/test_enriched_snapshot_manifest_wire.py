"""Pure structural controls for the private enriched core manifest wire.

Controlled structural evidence on synthesized admitted-shape declarations:
no store, no worker launch, no file access, no data staging, no runtime
qualification, no current snapshot admission, no network, no hardware claim
and no subjective relevance. The enriched core uses its own explicit kind
and representation declaration and the distinct enriched row-map,
source-membership and lexical descriptor schemas, sharing the normalized
FP32 dense descriptor schema, with cross-family kinds and mixed descriptors
as fixed refusals. The enriched source-membership descriptor leaves room
for binding exact admitted original and owner evidence in the later
membership codec; it confers no permission to access a journal path. The
frozen raw manifest, files and publication tests keep the raw format, entry
and matcher behavior byte-stable.
"""
import dataclasses
import hashlib
import json
from dataclasses import FrozenInstanceError

import pytest

from slaif_raggedized_helper import raw_snapshot_manifest as core
from slaif_raggedized_helper.embedding_vectors import POLICY_ID

H = "a" * 64
RAW_KIND = "slaif-raw-snapshot-core-v1"
ENRICHED_KIND = "slaif-enriched-snapshot-core-v1"
DENSE = "slaif-normalized-fp32le-d1024-npy-v1"
RAW_ROLES = {
    "row_map": "slaif-raw-row-map-v1",
    "source_membership": "slaif-raw-source-membership-v1",
    "lexical_terms": "slaif-raw-lexical-terms-v1",
}
ENRICHED_ROLES = {
    "row_map": "slaif-enriched-row-map-v1",
    "source_membership": "slaif-enriched-source-membership-v1",
    "lexical_terms": "slaif-enriched-lexical-terms-v1",
}


def enc(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode()


def record(kind, representation, roles):
    files = [
        {
            "path": "map",
            "role": "row_map",
            "schema": roles["row_map"],
            "bytes": 0,
            "sha256": H,
        },
        {
            "path": "members",
            "role": "source_membership",
            "schema": roles["source_membership"],
            "bytes": 0,
            "sha256": H,
        },
        {
            "path": "z/dense",
            "role": "dense",
            "schema": DENSE,
            "bytes": 4,
            "sha256": H,
        },
        {
            "path": "z/terms",
            "role": "lexical_terms",
            "schema": roles["lexical_terms"],
            "bytes": 4,
            "sha256": H,
        },
    ]
    return {
        "schema": 1,
        "kind": kind,
        "representation": representation,
        "embedding": {
            "space_id": H,
            "definition_fingerprint": "sha256:" + H,
            "query_policy_fingerprint": H,
            "query_execution_fingerprint": H,
            "corpus_execution_fingerprints": [H],
            "normalization_policy_id": POLICY_ID,
            "precision_qualification_ref": None,
        },
        "analyzer": {
            "fingerprint": H,
            "backend": "bm25s-lucene",
            "bm25s_version": "0.2.14",
            "numpy_version": "2.5.4",
            "scipy_version": "1.18.1",
        },
        "chunk_policy_fingerprint": H,
        "representation_policy_fingerprint": H,
        "sources": {"active_revisions": ["sha256:" + H], "withdrawn_revisions": []},
        "row_count": 1,
        "row_map_path": "map",
        "membership_path": "members",
        "files": files,
        "partitions": [
            {
                "partition_id": "sha256:" + H,
                "row_count": 1,
                "row_map_sha256": H,
                "dense_path": "z/dense",
                "lexical_path": "z/terms",
            }
        ],
        "validation": {"state": "unproven", "validator_fingerprint": None},
    }


def entry_for(kind):
    if kind == ENRICHED_KIND:
        return core._parse_enriched
    return core.parse


def test_enriched_positive_exact_core():
    data = enc(record(ENRICHED_KIND, "enriched", ENRICHED_ROLES))
    result = core._parse_enriched(data)
    assert type(result) is core.EnrichedSnapshotManifest
    assert result.snapshot_id == "sha256:" + hashlib.sha256(data).hexdigest()
    assert result.core_bytes == data
    assert len(result.files) == 4 and len(result.partitions) == 1
    assert all(type(f) is core.FileDescriptor for f in result.files)
    assert all(type(p) is core.PartitionDescriptor for p in result.partitions)
    assert result.active_revisions == ("sha256:" + H,) and result.withdrawn_revisions == ()
    # The shared normalized FP32 dense descriptor and the distinct
    # enriched descriptor schemas are admitted on the exact declared files.
    assert [f.schema for f in result.files] == [
        ENRICHED_ROLES["row_map"],
        ENRICHED_ROLES["source_membership"],
        DENSE,
        ENRICHED_ROLES["lexical_terms"],
    ]
    with pytest.raises(FrozenInstanceError):
        result.files[0].path = "other"
    x = record(ENRICHED_KIND, "enriched", ENRICHED_ROLES)
    x["files"][0]["bytes"] = 1
    assert core._parse_enriched(enc(x)).snapshot_id != result.snapshot_id


def test_raw_entry_byte_stable_and_cross_family_refusals():
    data = enc(record(RAW_KIND, "raw", RAW_ROLES))
    result = core.parse(data)
    assert type(result) is core.RawSnapshotManifest
    assert result.snapshot_id == "sha256:" + hashlib.sha256(data).hexdigest()
    assert [f.schema for f in result.files] == [
        RAW_ROLES["row_map"],
        RAW_ROLES["source_membership"],
        DENSE,
        RAW_ROLES["lexical_terms"],
    ]
    # Cross-family kinds are fixed refusals in both directions.
    enriched = enc(record(ENRICHED_KIND, "enriched", ENRICHED_ROLES))
    with pytest.raises(core.ManifestError):
        core.parse(enriched)
    with pytest.raises(core.ManifestError):
        core._parse_enriched(data)


@pytest.mark.parametrize(
    "change",
    [
        lambda x: x.update(kind=RAW_KIND),
        lambda x: x.update(representation="raw"),
    ],
)
def test_enriched_kind_and_representation_refusals(change):
    x = record(ENRICHED_KIND, "enriched", ENRICHED_ROLES)
    change(x)
    with pytest.raises(core.ManifestError):
        core._parse_enriched(enc(x))
    with pytest.raises(core.ManifestError):
        core.parse(enc(x))


@pytest.mark.parametrize(
    "change",
    [
        lambda x: x.update(kind=ENRICHED_KIND),
        lambda x: x.update(representation="enriched"),
    ],
)
def test_raw_kind_and_representation_refusals(change):
    x = record(RAW_KIND, "raw", RAW_ROLES)
    change(x)
    with pytest.raises(core.ManifestError):
        core.parse(enc(x))
    with pytest.raises(core.ManifestError):
        core._parse_enriched(enc(x))


@pytest.mark.parametrize("role", ["row_map", "source_membership", "dense", "lexical_terms"])
def test_mixed_descriptor_refusals(role):
    for kind, entry in ((ENRICHED_KIND, core._parse_enriched), (RAW_KIND, core.parse)):
        x = record(kind, "enriched" if kind == ENRICHED_KIND else "raw",
                   ENRICHED_ROLES if kind == ENRICHED_KIND else RAW_ROLES)
        for f in x["files"]:
            if f["role"] == role:
                if role == "dense":
                    f["schema"] = "slaif-normalized-fp32le-d512-npy-v1"
                else:
                    f["schema"] = (
                        RAW_ROLES[role]
                        if kind == ENRICHED_KIND
                        else ENRICHED_ROLES[role]
                    )
        with pytest.raises(core.ManifestError):
            entry(enc(x))


@pytest.mark.parametrize(
    "change",
    [
        lambda x: x["partitions"][0].update(dense_path="z/terms"),
        lambda x: x["partitions"][0].update(lexical_path="z/dense"),
        lambda x: x["partitions"][0].update(dense_path="map"),
        lambda x: x["partitions"][0].update(lexical_path="members"),
        lambda x: x["partitions"][0].update(row_count=2),
        lambda x: x.update(row_count=2),
        lambda x: x["files"].append(
            {
                "path": "z/extra",
                "role": "dense",
                "schema": DENSE,
                "bytes": 0,
                "sha256": H,
            }
        ),
        lambda x: x.update(row_map_path="members"),
    ],
)
def test_incompatible_reference_refusals(change):
    for kind, entry in ((ENRICHED_KIND, core._parse_enriched), (RAW_KIND, core.parse)):
        x = record(kind, "enriched" if kind == ENRICHED_KIND else "raw",
                   ENRICHED_ROLES if kind == ENRICHED_KIND else RAW_ROLES)
        change(x)
        with pytest.raises(core.ManifestError):
            entry(enc(x))


@pytest.mark.parametrize(
    "change",
    [
        lambda x: x.update(row_count=4097),
        lambda x: x["files"][0].update(bytes=16 * 1048576 + 1),
        lambda x: x["files"][2].update(bytes=64 * 1048576 + 1),
        lambda x: (
            x["files"][0].update(bytes=16 * 1048576),
            x["files"][1].update(bytes=16 * 1048576),
            x["files"][2].update(bytes=64 * 1048576),
            x["files"][3].update(bytes=16 * 1048576),
        ),
        lambda x: x["files"].extend(
            [
                {
                    "path": "f%03d/dense" % i,
                    "role": "dense",
                    "schema": DENSE,
                    "bytes": 0,
                    "sha256": H,
                }
                for i in range(255)
            ]
        ),
    ],
)
def test_enriched_limit_refusals(change):
    x = record(ENRICHED_KIND, "enriched", ENRICHED_ROLES)
    change(x)
    with pytest.raises(core.ManifestError):
        core._parse_enriched(enc(x))


def test_enriched_wire_refusals():
    x = record(ENRICHED_KIND, "enriched", ENRICHED_ROLES)
    for data in (enc(x) + b"\n", b'{"schema":1,"schema":1}', b"{}", b"x" * 262145):
        with pytest.raises(core.ManifestError):
            core._parse_enriched(data)
    x = record(ENRICHED_KIND, "enriched", ENRICHED_ROLES)
    x["row_count"] = 1.0
    with pytest.raises(core.ManifestError):
        core._parse_enriched(json.dumps(x, sort_keys=True, separators=(",", ":")).encode())


def test_enriched_descriptor_grants_nothing():
    # The enriched source-membership descriptor is declarative only: the
    # same bytes and digests would bind exact admitted original and owner
    # evidence in the later membership codec; nothing here opens files or
    # reaches a journal path.
    data = enc(record(ENRICHED_KIND, "enriched", ENRICHED_ROLES))
    result = core._parse_enriched(data)
    descriptor = result.files[1]
    assert descriptor.role == "source_membership"
    assert descriptor.schema == ENRICHED_ROLES["source_membership"]
    assert descriptor.bytes == 0 and descriptor.sha256 == H
    assert [f.name for f in dataclasses.fields(result)] == [
        "core_bytes",
        "snapshot_id",
        "files",
        "partitions",
        "active_revisions",
        "withdrawn_revisions",
    ]
