"""Pure structural controls for the private enriched dense projection.

Controlled structural evidence: an admitted-shape enriched row map built by
the reviewed enriched row-map wire, a multirow structural fixture with
distinct controlled normalized vectors in admitted order, ordered Row/vector
pairs rechecked against the exact map bytes, and bounded fixed refusals
including reversed row/vector pairs. No store lookup, no worker launch, no
persisted original changes, no network, no real encode and no publication.
The unchanged raw dense synthetic store composition keeps the raw entry and
vector encoding byte-stable.
"""
import dataclasses
import hashlib
import json

import numpy as np
import pytest

from slaif_raggedized_helper import embedding_vectors
from slaif_raggedized_helper import raw_snapshot_dense as dense
from slaif_raggedized_helper import raw_snapshot_rows as rows_codec
from slaif_raggedized_helper import vector_codec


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
        normalization_policy_id=embedding_vectors.POLICY_ID,
        rows=list(rows),
    )


def fixture():
    r = [row(0), row(1, batch=58), row(2, part=2, batch=59)]
    r[2]["partition_row"] = 0
    return mapping(r)


def changed_digest_map():
    m = fixture()
    m["rows"][0]["rendered_sha256"] = h(51)
    return enc(m)


def block(index, value=1.0):
    vector = np.zeros(1024, dtype="<f4")
    vector[index] = value
    return vector.tobytes()


def nan_block():
    vector = np.zeros(1024, dtype="<f4")
    vector[0] = np.nan
    return vector.tobytes()


def fixture_pairs(part_index=0):
    m = fixture()
    data = enc(m)
    part = m["rows"][0]["partition_id"] if part_index == 0 else m["rows"][2]["partition_id"]
    subset = rows_codec._enriched_subset(data, part)
    vectors = (block(0), block(1023)) if part_index == 0 else (block(1),)
    pairs = tuple(
        dense.BoundVectorRow(declaration, vector)
        for declaration, vector in zip(subset.rows, vectors)
    )
    return data, part, pairs


def test_enriched_projection_multirow_control():
    data, part, pairs = fixture_pairs()
    subset = rows_codec._enriched_subset(data, part)
    assert len(subset.rows) == 2
    result = dense._enriched_partition(data, part, pairs)
    assert type(result) is dense.DensePartition
    assert result.partition_id == subset.partition_id
    assert result.row_map_sha256 == subset.subset_sha256
    assert result.space_id == subset.space_id
    assert result.definition_fingerprint == subset.definition_fingerprint
    assert result.normalization_policy_id == subset.normalization_policy_id
    assert result.row_count == 2
    payload = pairs[0].vector_bytes + pairs[1].vector_bytes
    assert result.payload_sha256 == hashlib.sha256(payload).hexdigest()
    parsed = dense.parse(result.container_bytes, result.container_sha256, 2)
    assert parsed.matrix.tobytes() == payload
    assert parsed.policy_fingerprint == result.codec_policy_fingerprint
    assert result.codec_policy_fingerprint == dense.POLICY.fingerprint()
    # A same-shape independently encoded payload matches the fresh projection.
    matrix = np.frombuffer(payload, dtype="<f4").reshape(2, 1024)
    expected = vector_codec.encode(matrix, dense.POLICY)
    assert expected.container == result.container_bytes
    assert expected.container_sha256 == result.container_sha256
    # A fresh projection from exact re-encoded map bytes is byte-equal.
    fresh = dense._enriched_partition(enc(fixture()), part, pairs)
    assert fresh == result


def test_enriched_projection_single_row_partition():
    data, part, pairs = fixture_pairs(part_index=1)
    assert len(rows_codec._enriched_subset(data, part).rows) == 1
    result = dense._enriched_partition(data, part, pairs)
    assert result.row_count == 1
    assert result.row_map_sha256 == rows_codec._enriched_subset(data, part).subset_sha256
    assert (
        dense.parse(result.container_bytes, result.container_sha256, 1).matrix.tobytes()
        == pairs[0].vector_bytes
    )


def test_reversed_row_vector_pairs_refused_before_encoding(monkeypatch):
    data, part, pairs = fixture_pairs()
    calls = []
    real = vector_codec.encode

    def observed(*args, **kwargs):
        calls.append(1)
        return real(*args, **kwargs)

    monkeypatch.setattr(vector_codec, "encode", observed)
    with pytest.raises(dense.DenseError):
        dense._enriched_partition(data, part, pairs[::-1])
    assert not calls


def test_changed_map_digest_refused_before_encoding(monkeypatch):
    data, part, pairs = fixture_pairs()
    calls = []
    real = vector_codec.encode

    def observed(*args, **kwargs):
        calls.append(1)
        return real(*args, **kwargs)

    monkeypatch.setattr(vector_codec, "encode", observed)
    with pytest.raises(dense.DenseError):
        dense._enriched_partition(changed_digest_map(), part, pairs)
    assert not calls


def test_enriched_projection_performs_no_store_lookup(monkeypatch):
    data, part, pairs = fixture_pairs()

    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected store lookup")

    monkeypatch.setattr(dense.raw_snapshot_source_rows, "load_group", forbidden)
    monkeypatch.setattr(dense.derived_store.Store, "load", forbidden)
    assert dense._enriched_partition(data, part, pairs)


def test_raw_map_bytes_are_refused():
    data, part, pairs = fixture_pairs()
    raw_bytes = enc(mapping(fixture()["rows"], kind="slaif-raw-row-map-v1"))
    with pytest.raises(dense.DenseError):
        dense._enriched_partition(raw_bytes, part, pairs)


def _reversed(d, p, pr):
    return d, p, pr[::-1]


def _changed_digest(d, p, pr):
    return changed_digest_map(), p, pr


def _displaced_declaration(d, p, pr):
    other = rows_codec._enriched_subset(enc(fixture()), "sha256:" + h(2)).rows[0]
    return d, p, (dataclasses.replace(pr[0], declaration=other), pr[1])


def _truncated_pairs(d, p, pr):
    return d, p, pr[:1]


def _extended_pairs(d, p, pr):
    return d, p, pr + (pr[0],)


def _empty_pairs(d, p, pr):
    return d, p, ()


def _shortened_block(d, p, pr):
    return d, p, (dataclasses.replace(pr[0], vector_bytes=pr[0].vector_bytes[:4095]), pr[1])


def _lengthened_block(d, p, pr):
    return d, p, (dataclasses.replace(pr[0], vector_bytes=pr[0].vector_bytes + b"x"), pr[1])


def _mutable_block(d, p, pr):
    return d, p, (dataclasses.replace(pr[0], vector_bytes=bytearray(pr[0].vector_bytes)), pr[1])


def _bare_tuple(d, p, pr):
    return d, p, ((pr[0].declaration, pr[0].vector_bytes), pr[1])


def _dict_declaration(d, p, pr):
    pair = dense.BoundVectorRow({"declaration": pr[0].declaration}, pr[0].vector_bytes)
    return d, p, (pair, pr[1])


def _non_normalized(d, p, pr):
    return d, p, (dataclasses.replace(pr[0], vector_bytes=block(0, 0.5)), pr[1])


def _nan_block(d, p, pr):
    return d, p, (dataclasses.replace(pr[0], vector_bytes=nan_block()), pr[1])


def _mutable_map(d, p, pr):
    return bytearray(d), p, pr


def _bad_partition_shape(d, p, pr):
    return d, "g" * 64, pr


def _unknown_partition(d, p, pr):
    return d, "sha256:" + h(999), pr


@pytest.mark.parametrize(
    "fault",
    [
        _reversed,
        _changed_digest,
        _displaced_declaration,
        _truncated_pairs,
        _extended_pairs,
        _empty_pairs,
        _shortened_block,
        _lengthened_block,
        _mutable_block,
        _bare_tuple,
        _dict_declaration,
        _non_normalized,
        _nan_block,
        _mutable_map,
        _bad_partition_shape,
        _unknown_partition,
    ],
)
def test_enriched_projection_fixed_refusals(fault):
    data, part, pairs = fixture_pairs()
    bad_data, bad_part, bad_pairs = fault(data, part, pairs)
    with pytest.raises(dense.DenseError):
        dense._enriched_partition(bad_data, bad_part, bad_pairs)
