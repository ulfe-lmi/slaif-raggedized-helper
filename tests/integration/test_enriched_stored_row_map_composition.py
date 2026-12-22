# ruff: noqa: F811
"""Owned enriched stored row-map construction witness
(PAR-011-ENRICHED-STORED-ROW-MAP-A).

ONE actual private construction seam over the reviewed actual synthetic
owner fixtures: the fixed private enriched row-map construction entry
(``raw_snapshot_row_builder._build_enriched``) sharing the public raw
entry's bounded declaration and group admission, the actual
original-bundle and stored-batch opening, the exact dependency and scope
correspondence, the per-record selection and the canonical row
numbering, with the fixed enriched representation policy and the
existing private enriched wire kind selecting the variant:

- one real two-row positive construction over the exact stored
  original-backed rows of the two-document owned dual-partition fixture
  (two original-backed documents with different exact
  document/revision scopes under the same corpus/version/labels
  partition key, one whole stored batch): the canonical candidate bytes
  equal the existing independently assembled map, the map parses with
  the existing enriched codec, every selected batch position is
  retained exactly once, the deterministic repetition holds, and the
  actual owner and projection stages
  (``enriched_snapshot_partitions.load_owned_enriched_partition``)
  verify the exact candidate bytes (subset identity, wire-order dense
  vectors over the stored positions, zero tokenizer startup, no new
  annotation transport, no publication and unaltered durable accepted
  evidence);
- the frozen raw before/after result on the normal public entry (exact
  raw bytes over the independently assembled raw hand map, the raw kind
  gate with the enriched gate refusing, the existing final raw
  source-group revalidation preserved, the raw entry byte-identical
  before and after, and the private enriched entry refusing the
  raw-family stored batches);
- bounded content-free refusals with the existing bounded behavior:
  mixed raw/enriched policy in both directions (separate tests over
  the two owned fixtures), a wrong source (the whole dual batch paired
  with only one owning original bundle, both documents), an extra
  unrelated pair that attributes zero rows beside otherwise complete
  coverage, a repeated chunk/representation record re-stored in a
  second whole batch, a wrong tokenizer dependency, the row bound on
  actual admitted rows (exact limit versus one over with a bounded
  small test limit), and the out-of-budget declaration, group and
  deadline admissions plus the pinned normalization policy.

All synthetic and offline: owned 127.0.0.1 loopback, unique synthetic
canary key, cached synthetic native fixture, supplied synthetic
(hand-built) stored vectors, no external network, product services,
real keys, GPU or model downloads.  The native count in the synthetic
setup establishes the expected stored rows; the construction and
projection stages under test cover no worker startup and no live model
execution.  The construction result is bounded candidate metadata only:
no trusted render, accepted response or vector data is accepted from a
caller as proof, the first accepting consumer still freshly verifies
the actual durable original, annotation and batch evidence and both
projections, and the local candidate is no snapshot or query authority.
No manifest, catalog, publisher, normal CLI, persisted owner map, model
or hardware is added.  Encoder and representative results NOT_RUN.
DHA NONE.
"""

import sys
from dataclasses import asdict
from pathlib import Path
import hashlib

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
import test_owned_enriched_dual_partition_composition as dualmod  # noqa: E402
from test_owned_enriched_dual_partition_composition import dual  # noqa: E402, F401
from test_raw_snapshot_source_rows_composition import actual, mapwire  # noqa: E402, F401
from test_enriched_snapshot_source_rows_composition import _forbidden_session  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    derived_store,
    embedding_batch_store as bs,
    enriched_embedding_batch_plan as eebp,
)
from slaif_raggedized_helper import embedding_vectors  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_row_builder as builder,
    raw_snapshot_rows as rrs,
    raw_snapshot_source_rows,
    retrieval_representation as rr,
    schema,
    vector_codec,
)
from slaif_raggedized_helper.source_admission import OriginalStore  # noqa: E402

RECEIPT_FIELDS = (
    "chunk_id",
    "revision_id",
    "extraction_id",
    "representation_id",
    "rendered_sha256",
    "source_scope_sha256",
    "input_sha256",
    "token_count",
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def enriched_policy_hash():
    return eebp._enriched_policy_fingerprint(rr.EnrichedPolicy(), rr.BatchPolicy())


def raw_policy_hash():
    return schema.fingerprint(
        dict(
            kind="embedding-representation-policy-v1",
            policy=asdict(rr.Policy()),
            batch_policy=asdict(rr.BatchPolicy()),
        )
    )[7:]


def enriched_declaration(d):
    return mapwire(dict(d["header"], schema=1, kind=builder._ENRICHED_DECLARATION_KIND))


def dual_groups(d):
    return tuple(
        sorted({(row.bundle_container_id, row.batch_container_id) for row in d["wire_rows"]})
    )


def record_of(row):
    return {key: getattr(row, key) for key in RECEIPT_FIELDS}


def publish_control_batch(d, rows, tokenizer=None, matrix=None):
    """Publish one whole control batch over the supplied stored rows."""
    tokenizer_sha256 = tokenizer if tokenizer is not None else d["defs"][1].sha256
    deps = dict(
        space_id=dualmod.SPACE_ID,
        inventory_id="b" * 64,
        definition_fingerprint="c" * 64,
        execution_fingerprint=dualmod.EXECUTION_FINGERPRINT,
        tokenizer_sha256=tokenizer_sha256,
        representation_policy_fingerprint=d["header"]["representation_policy_fingerprint"],
        normalization_policy_id=embedding_vectors.POLICY_ID,
    )
    if matrix is None:
        matrix = np.zeros((len(rows), 1024), dtype="<f4")
        for position in range(len(rows)):
            matrix[position, 0] = 1.0
    enc = vector_codec.encode(matrix, bs.POLICY)
    batch_obj = dict(
        schema=1,
        kind="embedding-batch-v1",
        dependencies=deps,
        rows=rows,
        vector_container_sha256=enc.container_sha256,
        vector_payload_sha256=enc.payload_sha256,
        codec_policy_fingerprint=bs.POLICY.fingerprint(),
    )
    return bs.publish(d["derived"], dualmod.wire(batch_obj), enc.container)


def test_enriched_positive_and_raw_parity(dual, monkeypatch):
    """One real two-row construction over the exact stored
    original-backed rows of the two-document owned dual-partition
    fixture: the canonical candidate bytes equal the existing
    independently assembled map, the map parses with the existing
    enriched codec with every selected batch position retained exactly
    once, and the actual owner and projection stages verify the exact
    candidate bytes with zero tokenizer startup, no new transport, no
    publication and unaltered durable accepted evidence."""
    d = dual
    reached = _forbidden_session(monkeypatch)
    groups = dual_groups(d)
    assert len(groups) == 2 and {p[1] for p in groups} == {d["batch_id"]}
    roots = [
        d["derived_root"],
        d["store_root"],
        d["handles"]["a"][2],
        d["handles"]["c"][2],
    ]
    pre_files = {str(root): dualmod._tree(root) for root in roots}
    pre_evidence = {
        h[2]: dualmod._durable_evidence(h[2], h[1].plan_bytes, d["derived"])
        for h in (d["handles"]["a"], d["handles"]["c"])
    }
    pre_counts = dualmod._counts(d)
    result = builder._build_enriched(d["store"], d["derived"], enriched_declaration(d), groups)
    assert not reached

    # The exact canonical candidate bytes against the existing
    # independently assembled map.
    assert result.map_bytes == d["map_bytes"]
    assert result.map_sha256 == digest(d["map_bytes"])
    assert (result.row_count, result.group_count) == (2, 2)
    assert (result.execution_origin, result.qualification) == (
        "SUPPLIED_UNVERIFIED",
        "NOT_QUALIFIED",
    )
    # Deterministic repetition.
    assert result == builder._build_enriched(
        d["store"], d["derived"], enriched_declaration(d), groups
    )
    # The map parses with the existing enriched codec and retains every
    # selected batch position exactly once.
    parsed = rrs._parse_enriched(result.map_bytes)
    assert [row.chunk_id for row in parsed.rows] == [row.chunk_id for row in d["wire_rows"]]
    assert {row.batch_row for row in parsed.rows if row.batch_container_id == d["batch_id"]} == set(
        range(len(d["wire_rows"]))
    )
    # The actual owner and projection stages over the exact candidate
    # bytes: the exact private enriched wire subset, the wire-order
    # dense vectors over the stored positions, the payload identity.
    value = dualmod._entry(d, map_bytes=result.map_bytes, observation=lambda: v2.POLICY)
    subset = rrs._enriched_subset(result.map_bytes, d["partition"])
    assert value.subset_bytes == subset.subset_bytes
    assert value.subset_sha256 == digest(subset.subset_bytes)
    assert value.dense.row_map_sha256 == value.subset_sha256
    assert value.dense.partition_id == d["partition"]
    assert value.dense.row_count == 2
    decoded = vector_codec.decode(
        value.dense.container_bytes, value.dense.container_sha256, bs.POLICY
    )
    assert decoded.shape == (2, 1024)
    for i, wire_row in enumerate(d["wire_rows"]):
        assert np.array_equal(decoded.matrix[i], d["matrix"][wire_row.batch_row])
    # No new annotation transport, no publication and the durable
    # accepted evidence is unaltered.
    assert dualmod._counts(d) == pre_counts
    assert {str(root): dualmod._tree(root) for root in roots} == pre_files
    for handle in (d["handles"]["a"], d["handles"]["c"]):
        assert (
            dualmod._durable_evidence(handle[2], handle[1].plan_bytes, d["derived"])
            == pre_evidence[handle[2]]
        )


def test_frozen_raw_before_and_after(actual):
    """The normal raw call keeps its exact raw bytes over the
    independently assembled raw hand map, the raw kind gate holds with
    the enriched gate refusing, the existing final raw source-group
    revalidation is preserved, the raw entry is byte-identical before
    and after, and the private enriched entry refuses the raw-family
    stored batches."""
    originals, derived, mapping, bundle_id, _, _ = actual
    declaration = {k: v for k, v in mapping.items() if k != "rows"}
    declaration["kind"] = "slaif-raw-row-map-build-declaration-v1"
    declaration_bytes = mapwire(declaration)
    groups = tuple(sorted({(bundle_id, row["batch_container_id"]) for row in mapping["rows"]}))
    before = builder.build(originals, derived, declaration_bytes, groups)
    assert before.map_bytes == mapwire(mapping)
    assert before.map_sha256 == digest(before.map_bytes)
    assert (before.row_count, before.group_count) == (3, 2)
    assert len(rrs.parse(before.map_bytes).rows) == 3
    with pytest.raises(rrs.RowMapError):
        rrs._parse_enriched(before.map_bytes)
    for bundle, batch in groups:
        group = raw_snapshot_source_rows.load_group(
            originals, derived, before.map_bytes, bundle, batch
        )
        assert {row.declaration.batch_row for row in group.rows} == set(range(len(group.rows)))
    with pytest.raises(builder.BuildError):
        builder._build_enriched(
            originals,
            derived,
            mapwire(
                dict(
                    declaration,
                    kind=builder._ENRICHED_DECLARATION_KIND,
                    representation_policy_fingerprint=enriched_policy_hash(),
                )
            ),
            groups,
        )
    after = builder.build(originals, derived, declaration_bytes, groups)
    assert after == before
    assert after.map_bytes == before.map_bytes


def test_mixed_family_raw_entry_refuses(dual):
    """The public raw entry over the enriched-family stored batch
    refuses content-free at the actual stored-batch opening (the
    fixed raw representation policy against the stored enriched
    dependency)."""
    d = dual
    declaration = dict(
        d["header"],
        schema=1,
        kind="slaif-raw-row-map-build-declaration-v1",
        representation_policy_fingerprint=raw_policy_hash(),
    )
    with pytest.raises(builder.BuildError):
        builder.build(
            d["store"],
            d["derived"],
            mapwire(declaration),
            ((d["wire_rows"][0].bundle_container_id, d["batch_id"]),),
        )


def test_mixed_family_enriched_entry_refuses(actual):
    """The private enriched entry over the raw-family stored batches
    refuses content-free at the actual stored-batch opening (the
    fixed enriched representation policy against the stored raw
    dependency)."""
    originals, derived, mapping, bundle_id, _, _ = actual
    declaration = {k: v for k, v in mapping.items() if k != "rows"}
    declaration.update(
        kind=builder._ENRICHED_DECLARATION_KIND,
        representation_policy_fingerprint=enriched_policy_hash(),
    )
    groups = tuple(sorted({(bundle_id, row["batch_container_id"]) for row in mapping["rows"]}))
    with pytest.raises(builder.BuildError):
        builder._build_enriched(originals, derived, mapwire(declaration), groups)


def test_wrong_source_refuses(dual):
    """The whole dual batch paired with only one owning original
    bundle refuses content-free for both documents: the selected whole
    batch cannot retain the other document's stored position without
    its owning bundle pair."""
    d = dual
    bundle_ids = sorted({row.bundle_container_id for row in d["wire_rows"]})
    for owner_bundle in bundle_ids:
        with pytest.raises(builder.BuildError):
            builder._build_enriched(
                d["store"],
                d["derived"],
                enriched_declaration(d),
                ((owner_bundle, d["batch_id"]),),
            )


def test_unrelated_pair_refuses(dual):
    """An extra declared pair that attributes zero rows refuses
    content-free beside otherwise complete coverage: a whole batch
    holding only the other original bundle's stored row, paired with
    the non-owning bundle."""
    d = dual
    bundle_ids = sorted({row.bundle_container_id for row in d["wire_rows"]})
    owned = next(row for row in d["wire_rows"] if row.bundle_container_id == bundle_ids[0])
    extra_batch = publish_control_batch(d, [record_of(owned)])
    groups = tuple(sorted(dual_groups(d) + ((bundle_ids[1], extra_batch),)))
    assert len(groups) == 3
    with pytest.raises(builder.BuildError):
        builder._build_enriched(d["store"], d["derived"], enriched_declaration(d), groups)


def test_duplicate_record_refuses(dual):
    """A repeated chunk/representation record re-stored in a second
    whole batch refuses content-free: the canonical rows and the
    existing codec admit each chunk and representation once."""
    d = dual
    first = d["wire_rows"][0]
    batch_id = publish_control_batch(d, [record_of(first)])
    groups = tuple(sorted(dual_groups(d) + ((first.bundle_container_id, batch_id),)))
    assert len(groups) == 3
    with pytest.raises(builder.BuildError):
        builder._build_enriched(d["store"], d["derived"], enriched_declaration(d), groups)


def test_row_bound_exact_and_over(dual, monkeypatch):
    """The row bound applies to actual admitted rows with the
    bounded small test limit: the valid multi-bundle input fills the
    exact limit and one over it refuses before the over-limit append."""
    d = dual
    declaration = enriched_declaration(d)
    groups = dual_groups(d)
    monkeypatch.setattr(builder, "_MAX_ROWS", 2)
    result = builder._build_enriched(d["store"], d["derived"], declaration, groups)
    assert result.row_count == 2
    monkeypatch.setattr(builder, "_MAX_ROWS", 1)
    with pytest.raises(builder.BuildError):
        builder._build_enriched(d["store"], d["derived"], declaration, groups)


def test_wrong_tokenizer_refuses(dual):
    """A stored batch whose tokenizer dependency does not match the
    original collection's bge_representation artifact refuses
    content-free at the actual stored-batch opening."""
    d = dual
    batch_id = publish_control_batch(
        d,
        [record_of(row) for row in d["wire_rows"]],
        tokenizer="e" * 64,
        matrix=d["matrix"],
    )
    with pytest.raises(builder.BuildError):
        builder._build_enriched(
            d["store"],
            d["derived"],
            enriched_declaration(d),
            ((d["wire_rows"][0].bundle_container_id, batch_id),),
        )


def _stores():
    return object.__new__(OriginalStore), object.__new__(derived_store.Store)


def _declaration(**changes):
    obj = dict(
        schema=1,
        kind=builder._ENRICHED_DECLARATION_KIND,
        space_id="a" * 64,
        definition_fingerprint="sha256:" + "b" * 64,
        representation_policy_fingerprint=enriched_policy_hash(),
        chunk_policy_fingerprint="c" * 64,
        normalization_policy_id=embedding_vectors.POLICY_ID,
    )
    obj.update(changes)
    return mapwire(obj)


def test_out_of_budget_refuses():
    """The existing bounded behavior at the assembly boundary: an
    out-of-budget declaration, more than 128 explicit pairs, the
    deadline admission and a declaration outside the pinned
    normalization policy each refuse content-free before any store
    access."""
    stores = _stores()
    oversized = _declaration(space_id="a" * 4000)
    assert len(oversized) > 4096
    with pytest.raises(builder.BuildError):
        builder._build_enriched(*stores, oversized, ())
    too_many = tuple((format(i, "064x"), format(i + 1, "064x")) for i in range(129))
    with pytest.raises(builder.BuildError):
        builder._build_enriched(*stores, _declaration(), too_many)
    for deadline in (True, 0, 120001, 1.0):
        with pytest.raises(builder.BuildError):
            builder._build_enriched(*stores, _declaration(), (), deadline_ms=deadline)
    with pytest.raises(builder.BuildError):
        builder._build_enriched(*stores, _declaration(normalization_policy_id="e" * 64), ())
