"""Owned enriched dual-projection partition composition witness
(PAR-011-OWNED-ENRICHED-DUAL-PARTITION-A).

ONE actual combined seam over the reviewed actual synthetic owner
fixtures: the exact private enriched wire subset freshly selected for
the declared partition, the bounded typed owner declarations covering
those exact selected targets (the wire carries no path; the trusted
internal declaration carries the already resolved journal root), the
actual stored-row owner binding of every selected row against its
admitted original bundle and exact positional batch data, the common
partition identity, definition, normalization, representation and
chunk policy checked from the actual evidence, and the same verified
rows and exact wire identity fed to the dense and lexical projections
by ``enriched_snapshot_partitions.load_owned_enriched_partition``:

- one real two-row positive construction over two original-backed
  documents with different exact document/revision scopes under the
  same corpus/version/labels partition key: the exact ordered wire
  rows, the exact canonical subset bytes and digest, the distinct
  stored vectors, the partition/ordinal sort on the actual shared
  row-map ordering with the stored batch positions kept independent
  (the batch row layout is reversed against the wire order and the
  observed dense vector order follows the wire), the exact dense
  vector order and the exact lexical terms from the same accepted
  enriched input, the readable original source span content, the two
  payloads agreeing on the subset digest, partition, row declarations
  and encoder space, the original citation evidence through the
  existing common bound row view, zero tokenizer startup, no new
  annotation transport, no derived publication and deterministic
  repetition;
- bounded content-free refusals that reach before either payload can
  be admitted: a reversed stored position (each row declaring the
  other stored row), a replaced owner (the two owner declarations
  swapped between the targets), an altered subset (one altered row
  digest, the raw row-map kind over the enriched gate and an unknown
  partition) and the owner declaration mismatches (a missing target,
  an unknown target, a duplicated target and an untyped declaration
  container), each with no new transport and unaltered durable
  accepted evidence;
- the read-side assembly spawns no worker and publishes nothing.

All synthetic and offline: owned 127.0.0.1 loopback, unique synthetic
canary key, cached synthetic native fixture, no external network,
product services, real keys, GPU or model downloads.  The native count
in the synthetic setup establishes the expected stored rows; the
entry under test covers no worker startup.  The existing owner
lifecycle applies and does not establish a read-only catalog.  No
manifest, catalog, publisher, normal CLI, persisted owner map, model
or hardware is added.  Encoder and representative results NOT_RUN.
DHA NONE.
"""

import dataclasses
import hashlib
import json
import sys
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))
from test_native_tokenizers import make_native  # noqa: E402

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_retrieval_representation_composition import make_bundle  # noqa: E402
from test_enriched_snapshot_source_rows_composition import (  # noqa: E402
    _complete,
    _durable_evidence,
    _forbidden_session,
)
from slaif_raggedized_helper import derived_store  # noqa: E402
from slaif_raggedized_helper import embedding_batch_store as bs  # noqa: E402
from slaif_raggedized_helper import embedding_vectors  # noqa: E402
from slaif_raggedized_helper import enriched_retrieval as er  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_partitions as esp,
)
from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_source_rows as esr,
)
from slaif_raggedized_helper import ingestion_store  # noqa: E402
from slaif_raggedized_helper import native_tokenizers as nt  # noqa: E402
from slaif_raggedized_helper import provenance_records as p  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_rows as rrs  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_lexical as rsl  # noqa: E402
from slaif_raggedized_helper import retrieval_representation as rr  # noqa: E402
from slaif_raggedized_helper import schema  # noqa: E402
from slaif_raggedized_helper import technical_analyzer  # noqa: E402
from slaif_raggedized_helper import vector_codec  # noqa: E402
from slaif_raggedized_helper.source_admission import (  # noqa: E402
    OriginalStore,
    parse_manifest,
)

SPACE_ID = "a" * 64
DEFINITION_FINGERPRINT = "sha256:" + "c" * 64
EXECUTION_FINGERPRINT = "d" * 64
DOC_A = "# Heading\n\n" + "\n\n".join("hello world. " * 30 for _ in range(15)) + "\n"
DOC_C = "# Section\n\n" + "\n\n".join("second document. " * 30 for _ in range(15)) + "\n"


def _store_two(tmp_path):
    """Two documents with the same corpus/version/labels partition key
    and different exact document/revision scopes."""
    root = tmp_path / "root"
    root.mkdir()
    raw_a = DOC_A.encode("utf-8")
    raw_c = DOC_C.encode("utf-8")
    (root / "a").write_bytes(raw_a)
    (root / "c").write_bytes(raw_c)

    def source(name, raw):
        return dict(
            logical_id=name,
            relative_path=name,
            display_uri=f"urn:owned-{name}",
            corpus="ctx",
            access_labels=["internal"],
            processing_approved=True,
            redistribution_rights="allowed",
            media_type="text/markdown",
            version="1",
            size=len(raw),
            sha256=hashlib.sha256(raw).hexdigest(),
        )

    sources = parse_manifest(
        json.dumps(
            dict(schema_version=1,
                 sources=[source("a", raw_a), source("c", raw_c)])
        ).encode()
    ).sources
    store = OriginalStore(tmp_path / "store")
    return store, [store.admit(root, s) for s in sources]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def wire(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def canonical_map(header, rows, kind=rrs._ENRICHED_KIND):
    obj = dict(schema=1, kind=kind, **header,
               rows=[asdict(row) for row in rows])
    return json.dumps(obj, sort_keys=True, ensure_ascii=True,
                      separators=(",", ":")).encode("ascii")


def _tree(root):
    out = {}
    for path in sorted(Path(root).rglob("*")):
        if path.is_file():
            out[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    return out


@pytest.fixture
def dual(tmp_path, server):
    paths, runtime, make = make_native(tmp_path)
    store, (rev_a, rev_c) = _store_two(tmp_path)
    derived_root = v2._store_root(tmp_path, "derived")
    derived = derived_store.Store(derived_root)
    try:
        defs = (make(paths[0], "bge_body"), make(paths[0], "bge_representation"),
                make(paths[1], "reranker_pair"))
        metadata_a, members_a, item_a, result_a = make_bundle(
            store, rev_a, defs, runtime)
        metadata_c, members_c, item_c, result_c = make_bundle(
            store, rev_c, defs, runtime)
        assert len(result_a.chunks) >= 1 and len(result_c.chunks) >= 1
        journeys = {
            "a": dict(store=store, rev_a=rev_a,
                      registry=p.Registry((rev_a,), (item_a.dependency,),
                                          item_a.blocks),
                      blocks=item_a.blocks,
                      extraction_id=item_a.dependency.extraction_id),
            "c": dict(store=store, rev_a=rev_c,
                      registry=p.Registry((rev_c,), (item_c.dependency,),
                                          item_c.blocks),
                      blocks=item_c.blocks,
                      extraction_id=item_c.dependency.extraction_id),
        }
        t_a, t_c = result_a.chunks[0], result_c.chunks[0]
        assert t_a.policy_id == t_c.policy_id
        h_a = _complete(journeys["a"], t_a, tmp_path, "dual-a", derived, server)
        h_c = _complete(journeys["c"], t_c, tmp_path, "dual-c", derived, server)
        assert h_a[3].status == "RUNNING" and h_c[3].status == "RUNNING"
        assert h_a[5].count("/v1/responses") == 1
        assert h_c[5].count("/v1/responses") == 1
        bundle_a_id = ingestion_store.publish(store, derived,
                                              metadata_a, members_a)
        bundle_c_id = ingestion_store.publish(store, derived,
                                              metadata_c, members_c)
        bundle_a = ingestion_store.load(store, derived, bundle_a_id)
        bundle_c = ingestion_store.load(store, derived, bundle_c_id)
        # The same partition key (corpus/version/labels) over two
        # different exact document/revision scopes.
        scope_a = bundle_a.scope.model_dump(mode="json")
        scope_c = bundle_c.scope.model_dump(mode="json")
        assert scope_a != scope_c
        assert (scope_c["corpus"], scope_c["version"], scope_c["labels"]) == \
            (scope_a["corpus"], scope_a["version"], scope_a["labels"])
        partition = schema.fingerprint(dict(
            schema=1, corpus=scope_a["corpus"], version=scope_a["version"],
            labels=scope_a["labels"]))
        # The stored-row values from the actual live owner render
        # (synthetic setup; the entry under test starts no worker).
        entries = []
        for handle, target, j, bundle, bundle_id in (
            (h_a, t_a, journeys["a"], bundle_a, bundle_a_id),
            (h_c, t_c, journeys["c"], bundle_c, bundle_c_id)):
            rep = er._owned_enriched_render(
                handle[2], handle[1].plan_bytes, handle[0],
                original=j["rev_a"], registry=j["registry"],
                approved_blocks=j["blocks"], target=target,
                grants=GRANTS_OK, restrictions=None,
                template_id=TEMPLATE_ID, policy=v2.POLICY,
                store=derived, definition=defs[1], native_runtime=runtime)
            assert rep.count == nt.count(defs[1], runtime, rep.text)
            entries.append(dict(
                chunk_id=rep.chunk_id,
                revision_id=rep.revision_id,
                extraction_id=rep.extraction_id,
                representation_id=rep.representation_id,
                rendered_sha256=rep.rendered_sha256,
                source_scope_sha256=schema.fingerprint(dict(
                    kind="embedding-source-scope-v1",
                    scope=rep.scope.model_dump(mode="json")))[7:],
                input_sha256=rep.count.input_sha256,
                token_count=rep.count.count,
                bundle_container_id=bundle_id,
                bundle_metadata_sha256=digest(bundle.metadata_json)))
        # The actual shared row-map ordering over the one partition.
        entries.sort(key=lambda r: (r["chunk_id"], r["representation_id"]))
        r0, r1 = entries
        # Distinct stored vectors; the reversed stored layout keeps the
        # batch positions independent of the wire order (batch row 0
        # holds the wire row at position 1).
        vectors = []
        for i in range(2):
            vector = np.zeros(1024, dtype="<f4")
            vector[i] = 1.0
            vectors.append(vector)
        matrix = np.stack([vectors[1], vectors[0]])
        enc = vector_codec.encode(matrix, bs.POLICY)
        header = dict(
            space_id=SPACE_ID,
            definition_fingerprint=DEFINITION_FINGERPRINT,
            representation_policy_fingerprint=schema.fingerprint(dict(
                kind=esr.ENRICHED_POLICY_KIND,
                enriched_policy=asdict(rr.EnrichedPolicy()),
                batch_policy=asdict(rr.BatchPolicy())))[7:],
            chunk_policy_fingerprint=t_a.policy_id.removeprefix("sha256:"),
            normalization_policy_id=embedding_vectors.POLICY_ID,
        )
        def stored_row(entry):
            # The stored batch row carries exactly the eight common
            # fields; the list position is the stored batch position.
            return {k: entry[k] for k in (
                "chunk_id", "revision_id", "extraction_id",
                "representation_id", "rendered_sha256",
                "source_scope_sha256", "input_sha256", "token_count")}
        batch_obj = dict(
            schema=1, kind="embedding-batch-v1",
            dependencies=dict(
                space_id=SPACE_ID, inventory_id="b" * 64,
                definition_fingerprint="c" * 64,
                execution_fingerprint=EXECUTION_FINGERPRINT,
                tokenizer_sha256=defs[1].sha256,
                representation_policy_fingerprint=header[
                    "representation_policy_fingerprint"],
                normalization_policy_id=embedding_vectors.POLICY_ID),
            rows=[stored_row(r1), stored_row(r0)],
            vector_container_sha256=enc.container_sha256,
            vector_payload_sha256=enc.payload_sha256,
            codec_policy_fingerprint=bs.POLICY.fingerprint())
        batch_metadata = wire(batch_obj)
        batch_id = bs.publish(derived, batch_metadata, enc.container)
        wire_rows = [
            rrs.Row(ordinal=0, partition_id=partition, partition_row=0,
                    chunk_id=r0["chunk_id"], revision_id=r0["revision_id"],
                    extraction_id=r0["extraction_id"],
                    representation_id=r0["representation_id"],
                    rendered_sha256=r0["rendered_sha256"],
                    source_scope_sha256=r0["source_scope_sha256"],
                    input_sha256=r0["input_sha256"],
                    token_count=r0["token_count"],
                    bundle_container_id=r0["bundle_container_id"],
                    bundle_metadata_sha256=r0["bundle_metadata_sha256"],
                    batch_container_id=batch_id,
                    batch_metadata_sha256=digest(batch_metadata),
                    batch_row=1,
                    execution_fingerprint=EXECUTION_FINGERPRINT),
            rrs.Row(ordinal=1, partition_id=partition, partition_row=1,
                    chunk_id=r1["chunk_id"], revision_id=r1["revision_id"],
                    extraction_id=r1["extraction_id"],
                    representation_id=r1["representation_id"],
                    rendered_sha256=r1["rendered_sha256"],
                    source_scope_sha256=r1["source_scope_sha256"],
                    input_sha256=r1["input_sha256"],
                    token_count=r1["token_count"],
                    bundle_container_id=r1["bundle_container_id"],
                    bundle_metadata_sha256=r1["bundle_metadata_sha256"],
                    batch_container_id=batch_id,
                    batch_metadata_sha256=digest(batch_metadata),
                    batch_row=0,
                    execution_fingerprint=EXECUTION_FINGERPRINT),
        ]
        map_bytes = canonical_map(header, wire_rows)
        yield dict(
            store=store, derived=derived,
            derived_root=derived_root, store_root=store.root,
            journeys=journeys, targets=dict(a=t_a, c=t_c),
            handles=dict(a=h_a, c=h_c),
            bundles=dict(a=bundle_a, c=bundle_c),
            partition=partition,
            matrix=matrix, vectors=vectors,
            batch_id=batch_id, batch_metadata=batch_metadata,
            wire_rows=wire_rows, header=header, map_bytes=map_bytes,
            defs=defs, runtime=runtime)
    finally:
        derived.close()
        store.close()


def _entry(d, map_bytes=None, owners=None, partition=None,
           grants=GRANTS_OK, restrictions=None, template_id=TEMPLATE_ID,
           policy=v2.POLICY, runtime=None, observation=None):
    ha, hc = d["handles"]["a"], d["handles"]["c"]
    if owners is None:
        owners = (
            esp.OwnerDeclaration(d["targets"]["a"].chunk_id, ha[2],
                                 ha[1].plan_bytes, ha[0]),
            esp.OwnerDeclaration(d["targets"]["c"].chunk_id, hc[2],
                                 hc[1].plan_bytes, hc[0]),
        )
    return esp.load_owned_enriched_partition(
        d["store"], d["derived"],
        d["map_bytes"] if map_bytes is None else map_bytes,
        d["partition"] if partition is None else partition,
        owners=owners, grants=grants, restrictions=restrictions,
        template_id=template_id, policy=policy, space_id=SPACE_ID,
        definition_fingerprint=DEFINITION_FINGERPRINT, runtime=runtime,
        policy_observation=observation)


def _counts(d):
    return (d["handles"]["a"][5].count("/v1/responses"),
            d["handles"]["c"][5].count("/v1/responses"))


def test_owned_enriched_dual_partition_positive(dual, monkeypatch, tmp_path):
    """One real two-row construction over two documents with different
    exact scopes under the same partition key: the exact wire identity,
    the distinct stored vectors, the wire-order dense vectors over the
    reversed stored layout, the exact lexical terms, the payload
    agreement, the citation evidence, zero tokenizer startup, no new
    transport, no publication and deterministic repetition."""
    d = dual
    reached = _forbidden_session(monkeypatch)
    roots = [d["derived_root"], d["store_root"],
             d["handles"]["a"][2], d["handles"]["c"][2]]
    pre_files = {str(root): _tree(root) for root in roots}
    pre_evidence = {h[2]: _durable_evidence(h[2], h[1].plan_bytes, d["derived"])
                    for h in (d["handles"]["a"], d["handles"]["c"])}
    pre_counts = _counts(d)
    value = _entry(d, observation=lambda: v2.POLICY)
    assert not reached

    # The exact private enriched wire subset, freshly selected.
    assert value.partition_id == d["partition"]
    subset = rrs._enriched_subset(d["map_bytes"], d["partition"])
    assert value.subset_bytes == subset.subset_bytes
    assert value.subset_sha256 == digest(subset.subset_bytes)
    assert [r.chunk_id for r in value.rows] == \
        [r.chunk_id for r in d["wire_rows"]]

    # Different document/revision scopes under the same partition key:
    # each row keeps its exact scope and citation bytes while the
    # common partition identity holds.
    assert value.bound_rows[0].scope_bytes != value.bound_rows[1].scope_bytes
    for bound in value.bound_rows:
        scope = json.loads(bound.scope_bytes)
        assert scope["corpus"] == "ctx" and scope["version"] == "1"
        assert scope["labels"] == ["internal"]
        assert schema.fingerprint(dict(
            schema=1, corpus=scope["corpus"], version=scope["version"],
            labels=scope["labels"])) == d["partition"]
    sources = {json.loads(b.source_bytes)["logical_id"]
               for b in value.bound_rows}
    assert sources == {"a", "c"}

    # The exact dense vector order follows the actual shared row-map
    # ordering, with the stored batch positions kept independent
    # (reversed layout).
    decoded = vector_codec.decode(value.dense.container_bytes,
                                  value.dense.container_sha256, bs.POLICY)
    assert decoded.shape == (2, 1024)
    for i, wire_row in enumerate(d["wire_rows"]):
        assert np.array_equal(decoded.matrix[i], d["matrix"][wire_row.batch_row])
    assert not np.array_equal(d["vectors"][0], d["vectors"][1])
    assert value.dense.row_map_sha256 == value.subset_sha256
    assert value.dense.partition_id == d["partition"]
    assert value.dense.space_id == SPACE_ID
    assert value.dense.definition_fingerprint == DEFINITION_FINGERPRINT
    assert value.dense.normalization_policy_id == embedding_vectors.POLICY_ID
    assert value.dense.row_count == 2

    # The exact lexical terms from the same accepted enriched input.
    record = rsl._record(value.lexical_bytes, rsl._ENRICHED_KIND)
    assert record.row_map_sha256 == value.subset_sha256
    assert record.partition_id == d["partition"]
    policy = technical_analyzer.Policy()
    for i, (wire_row, bound) in enumerate(zip(value.rows, value.bound_rows)):
        declared = record.rows[i]
        assert (declared.ordinal, declared.partition_row, declared.chunk_id,
                declared.representation_id, declared.rendered_sha256) == \
            (wire_row.ordinal, wire_row.partition_row, wire_row.chunk_id,
             wire_row.representation_id, wire_row.rendered_sha256)
        assert [(t.text, t.start, t.end, t.derivation) for t in declared.terms] == \
            [(t.text, t.start, t.end, t.derivation)
             for t in technical_analyzer.analyze(bound.rendered_text, policy).terms]
        assert declared.terms

    # The two payloads agree on subset digest, partition, row
    # declarations and encoder space.
    assert record.space_id == value.dense.space_id
    assert record.definition_fingerprint == value.dense.definition_fingerprint
    assert record.normalization_policy_id == value.dense.normalization_policy_id
    assert record.representation_policy_fingerprint == \
        d["header"]["representation_policy_fingerprint"]
    assert value.lexical_sha256 == digest(value.lexical_bytes)

    # The readable original source span content and the preserved
    # citation evidence through the existing common bound row view.
    for bound, (name, target) in zip(value.bound_rows,
                                     (("a", d["targets"]["a"]),
                                      ("c", d["targets"]["c"]))):
        chunk = json.loads(bound.chunk_bytes)
        assert chunk["text"] == target.text
        j = d["journeys"][name]
        blocks = {b.block_id: b for b in j["blocks"]}
        for fragment in target.fragments:
            if isinstance(fragment, p.SourceFragment):
                block = blocks[fragment.block_id]
                assert block.text[fragment.start:fragment.end] == \
                    fragment.copied_text

    # No new annotation transport, deterministic repetition and no
    # publication on the verified evidence: the entry spawns no
    # worker and publishes nothing (derived store, original store
    # and both journals byte-identical before and after).
    assert _counts(d) == pre_counts
    again = _entry(d)
    assert again == value
    assert {str(root): _tree(root) for root in roots} == pre_files
    for handle in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(handle[2], handle[1].plan_bytes,
                                 d["derived"]) == pre_evidence[handle[2]]
    assert ingestion_store.load(d["store"], d["derived"],
                                d["wire_rows"][0].bundle_container_id)
    assert bs.load(d["derived"], d["batch_id"], d["batch_metadata"])


def test_reversed_stored_position_refuses(dual):
    """Each row declaring the other stored row refuses content-free
    before either payload can be admitted, with no new transport and
    unaltered durable accepted evidence."""
    d = dual
    pre_counts = _counts(d)
    pre_evidence = {h[2]: _durable_evidence(h[2], h[1].plan_bytes, d["derived"])
                    for h in (d["handles"]["a"], d["handles"]["c"])}
    rows = [dataclasses.replace(d["wire_rows"][0], batch_row=0),
            dataclasses.replace(d["wire_rows"][1], batch_row=1)]
    with pytest.raises(esp.EnrichedPartitionsError):
        _entry(d, map_bytes=canonical_map(d["header"], rows))
    assert _counts(d) == pre_counts
    for handle in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(handle[2], handle[1].plan_bytes,
                                 d["derived"]) == pre_evidence[handle[2]]


def test_replaced_owner_refuses(dual):
    """The two owner declarations swapped between the targets refuse
    content-free before either payload can be admitted, with no new
    annotation transport."""
    d = dual
    ha, hc = d["handles"]["a"], d["handles"]["c"]
    pre_counts = _counts(d)
    owners = (
        esp.OwnerDeclaration(d["targets"]["a"].chunk_id, hc[2],
                             hc[1].plan_bytes, hc[0]),
        esp.OwnerDeclaration(d["targets"]["c"].chunk_id, ha[2],
                             ha[1].plan_bytes, ha[0]),
    )
    with pytest.raises(esp.EnrichedPartitionsError):
        _entry(d, owners=owners)
    assert _counts(d) == pre_counts


def test_altered_subset_refuses(dual):
    """One altered row digest, the raw row-map kind over the enriched
    gate and an unknown partition each refuse content-free before
    either payload can be admitted, with no new transport."""
    d = dual
    pre_counts = _counts(d)
    rows = [dataclasses.replace(d["wire_rows"][0], rendered_sha256="f" * 64),
            d["wire_rows"][1]]
    with pytest.raises(esp.EnrichedPartitionsError):
        _entry(d, map_bytes=canonical_map(d["header"], rows))
    with pytest.raises(esp.EnrichedPartitionsError):
        _entry(d, map_bytes=canonical_map(d["header"], d["wire_rows"],
                                          kind=rrs._RAW_KIND))
    with pytest.raises(esp.EnrichedPartitionsError):
        _entry(d, partition="sha256:" + "f" * 64)
    assert _counts(d) == pre_counts


def test_owner_declaration_mismatches_refuse(dual):
    """The owner declaration mismatches (a missing target, an unknown
    target, a duplicated target and an untyped declaration container)
    refuse content-free before either payload can be admitted."""
    d = dual
    ha, hc = d["handles"]["a"], d["handles"]["c"]
    ta, tc = d["targets"]["a"], d["targets"]["c"]
    good = (
        esp.OwnerDeclaration(ta.chunk_id, ha[2], ha[1].plan_bytes, ha[0]),
        esp.OwnerDeclaration(tc.chunk_id, hc[2], hc[1].plan_bytes, hc[0]),
    )
    with pytest.raises(esp.EnrichedPartitionsError):
        _entry(d, owners=(good[0],))
    with pytest.raises(esp.EnrichedPartitionsError):
        _entry(d, owners=(good[0], esp.OwnerDeclaration(
            "sha256:" + "f" * 64, hc[2], hc[1].plan_bytes, hc[0])))
    with pytest.raises(esp.EnrichedPartitionsError):
        _entry(d, owners=(good[0], esp.OwnerDeclaration(
            ta.chunk_id, hc[2], hc[1].plan_bytes, hc[0])))
    with pytest.raises(esp.EnrichedPartitionsError):
        _entry(d, owners=list(good))
