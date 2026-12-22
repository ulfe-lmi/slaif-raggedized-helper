"""Pure structural controls for the private enriched row-map wire.

Controlled structural evidence on synthesized admitted-shape declarations:
no store, no worker launch, no persisted original changes, no network, no
hardware claim and no subjective relevance. The frozen raw row-map tests keep
the raw format and entry behavior byte-stable.
"""
import dataclasses
import hashlib
import json

import pytest

from slaif_raggedized_helper import raw_snapshot_rows as codec
from slaif_raggedized_helper.embedding_vectors import POLICY_ID


def h(n):
    return f"{n:064x}"


def enc(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode()


def row(n, part=1, batch=None):
    return dict(
        ordinal=n,
        partition_id="sha256:" + h(part),
        partition_row=n,
        chunk_id="sha256:" + h(n + 10),
        revision_id="sha256:" + h(30),
        extraction_id="sha256:" + h(31),
        representation_id=h(n + 40),
        rendered_sha256=h(50),
        source_scope_sha256=h(51),
        input_sha256=h(52),
        token_count=2,
        bundle_container_id=h(53),
        bundle_metadata_sha256=h(54),
        batch_container_id=h(batch or 55),
        batch_metadata_sha256=h(56),
        batch_row=n,
        execution_fingerprint=h(57),
    )


def mapping(rows=(), kind="slaif-enriched-row-map-v1"):
    return dict(
        schema=1,
        kind=kind,
        space_id="a" * 64,
        definition_fingerprint="sha256:" + "a" * 64,
        representation_policy_fingerprint="a" * 64,
        chunk_policy_fingerprint="a" * 64,
        normalization_policy_id=POLICY_ID,
        rows=list(rows),
    )


def fixture():
    r = [row(0), row(1, batch=58), row(2, part=2, batch=59)]
    r[2]["partition_row"] = 0
    return mapping(r)


def test_enriched_parse_identity_and_subset_binding():
    m = fixture()
    data = enc(m)
    result = codec._parse_enriched(data)
    assert type(result) is codec.EnrichedRowMap
    assert result.map_bytes == data
    assert len(result.rows) == 3
    part = m["rows"][0]["partition_id"]
    selected = codec._enriched_subset(data, part)
    assert type(selected) is codec.EnrichedPartitionSubset
    assert selected.partition_id == part
    assert [r.ordinal for r in selected.rows] == [0, 1]
    assert [r.partition_row for r in selected.rows] == [0, 1]
    assert selected.rows[0].chunk_id == m["rows"][0]["chunk_id"]
    assert selected.subset_sha256 == hashlib.sha256(selected.subset_bytes).hexdigest()
    # The map's partition hash is exactly the returned subset digest.
    assert dict(result.partition_hashes)[part] == selected.subset_sha256
    decoded = json.loads(selected.subset_bytes)
    assert decoded["kind"] == "slaif-enriched-partition-row-map-v1"
    assert decoded["partition_id"] == part
    assert decoded["rows"] == m["rows"][:2]
    assert set(decoded) == set(codec._HEADER) | {"schema", "kind", "partition_id", "rows"}
    for key in codec._HEADER:
        assert decoded[key] == m[key]
    part_b = m["rows"][2]["partition_id"]
    selected_b = codec._enriched_subset(data, part_b)
    assert [r.ordinal for r in selected_b.rows] == [2]
    assert [r.partition_row for r in selected_b.rows] == [0]
    assert json.loads(selected_b.subset_bytes)["rows"] == [m["rows"][2]]


def test_raw_byte_and_subset_parity():
    m = fixture()
    raw = codec.parse(enc(mapping(m["rows"], kind="slaif-raw-row-map-v1")))
    part = m["rows"][0]["partition_id"]
    raw_subset = codec.subset_bytes(raw, part)
    # The raw subset digest is unchanged by the enriched lane.
    assert hashlib.sha256(raw_subset).hexdigest() == dict(raw.partition_hashes)[part]
    selected = codec._enriched_subset(enc(m), part)
    # Same canonical content, only the versioned kind differs.
    decoded = json.loads(selected.subset_bytes)
    assert decoded["kind"] == "slaif-enriched-partition-row-map-v1"
    raw_shaped = dict(decoded)
    raw_shaped["kind"] = "slaif-raw-partition-row-map-v1"
    assert enc(raw_shaped) == raw_subset
    # Map-level parity: identical headers and row contract.
    enriched = codec._parse_enriched(enc(m))
    for key in codec._HEADER:
        assert getattr(enriched, key) == getattr(raw, key)
    assert [r.ordinal for r in enriched.rows] == [r.ordinal for r in raw.rows]
    assert dict(enriched.partition_hashes) != dict(raw.partition_hashes)


def test_cross_kind_refusals():
    m = fixture()
    enriched_data = enc(m)
    raw_data = enc(mapping(m["rows"], kind="slaif-raw-row-map-v1"))
    part = m["rows"][0]["partition_id"]
    with pytest.raises(codec.RowMapError):
        codec.parse(enriched_data)
    with pytest.raises(codec.RowMapError):
        codec._parse_enriched(raw_data)
    with pytest.raises(codec.RowMapError):
        codec._enriched_subset(raw_data, part)
    with pytest.raises(codec.RowMapError):
        codec.subset_bytes(codec._parse_enriched(enriched_data), part)
    assert type(codec.parse(raw_data)) is codec.RawRowMap
    assert type(codec._parse_enriched(enriched_data)) is codec.EnrichedRowMap


@pytest.mark.parametrize(
    "change",
    [
        lambda m: m.update(snapshot_id="x"),
        lambda m: m.update(schema=True),
        lambda m: m.update(space_id="A" * 64),
        lambda m: m.update(definition_fingerprint=h(1)),
        lambda m: m.update(kind="slaif-raw-row-map-v1"),
        lambda m: m["rows"][0].update(ordinal=True),
        lambda m: m["rows"][0].update(token_count=1),
        lambda m: m["rows"][0].update(batch_row=128),
        lambda m: m["rows"][0].update(extra="x"),
        lambda m: m["rows"][0].update(representation_id="sha256:" + h(1)),
        lambda m: m["rows"][0].update(chunk_id="../../bad"),
        lambda m: m["rows"][1].update(partition_row=0),
        lambda m: m["rows"][1].update(chunk_id=m["rows"][0]["chunk_id"]),
        lambda m: m["rows"][1].update(representation_id=m["rows"][0]["representation_id"]),
        lambda m: m["rows"][1].update(
            batch_container_id=m["rows"][0]["batch_container_id"], batch_row=0
        ),
        lambda m: m["rows"][1].update(
            batch_container_id=m["rows"][0]["batch_container_id"], batch_metadata_sha256=h(99)
        ),
        lambda m: m["rows"][1].update(bundle_metadata_sha256=h(99)),
        lambda m: m["rows"][1].update(revision_id="sha256:" + h(99)),
        lambda m: m["rows"].reverse(),
    ],
)
def test_enriched_structural_refusals(change):
    m = fixture()
    change(m)
    with pytest.raises(codec.RowMapError):
        codec._parse_enriched(enc(m))
    with pytest.raises(codec.RowMapError):
        codec._enriched_subset(enc(m), fixture()["rows"][0]["partition_id"])


def test_enriched_caps_and_wire_refusals():
    m = fixture()
    for b in (
        enc(m) + b"\n",
        b'{"schema":1,"schema":1}',
        b"{}",
        b"x" * (16 * 1048576 + 1),
        enc({**mapping(), "schema": 1.0}),
        enc({**mapping(), "rows": [None] * 4097}),
        b"",
    ):
        with pytest.raises(codec.RowMapError):
            codec._parse_enriched(b)
    rows = [row(i, part=i + 1, batch=i + 100) for i in range(129)]
    for r in rows:
        r["partition_row"] = 0
        r["batch_row"] = 0
    with pytest.raises(codec.RowMapError):
        codec._parse_enriched(enc(mapping(rows)))
    with pytest.raises(codec.RowMapError):
        codec._enriched_subset(enc(m), "sha256:" + h(999))
    with pytest.raises(codec.RowMapError):
        codec._enriched_subset(enc(m), h(999))
    with pytest.raises(codec.RowMapError):
        codec._enriched_subset("not-bytes", m["rows"][0]["partition_id"])


def test_fresh_recheck_and_subset_identity():
    # The entry re-parses the exact bytes; a displaced global ordinal changes
    # the exact subset bytes and digest, so forged subset metadata cannot bind.
    m = fixture()
    data = enc(m)
    part = m["rows"][2]["partition_id"]
    before = codec._enriched_subset(data, part)
    m["rows"].pop(0)
    for index, item in enumerate(m["rows"]):
        item["ordinal"] = index
        if item["partition_id"] != part:
            item["partition_row"] = 0
    after = codec._enriched_subset(enc(m), part)
    assert json.loads(before.subset_bytes)["rows"][0]["ordinal"] == 2
    assert json.loads(after.subset_bytes)["rows"][0]["ordinal"] == 1
    assert before.subset_sha256 != after.subset_sha256
    assert dict(codec._parse_enriched(enc(m)).partition_hashes)[part] == after.subset_sha256


def test_enriched_carriers_are_frozen():
    m = fixture()
    result = codec._parse_enriched(enc(m))
    with pytest.raises(dataclasses.FrozenInstanceError):
        result.space_id = "bad"
    with pytest.raises(dataclasses.FrozenInstanceError):
        result.rows[0].batch_row = 7
    selected = codec._enriched_subset(enc(m), m["rows"][0]["partition_id"])
    with pytest.raises(dataclasses.FrozenInstanceError):
        selected.subset_sha256 = "x"
