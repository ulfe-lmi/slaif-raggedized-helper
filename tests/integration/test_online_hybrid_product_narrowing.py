"""Private enriched hybrid entry over the typed owner's validated
product (PAR-014-HYBRID-PRODUCT-NARROWING-A).

``raw_hybrid_search._search_enriched_product`` composes one candidate
set over the exact admitted enriched catalog through the existing
retained metadata narrowing (the verified original Source metadata and
the actual current grants and restrictions; the typed owner's
validated product is the only product authority and nothing is
inferred from the corpus, title or source path), binds the exact
catalog and validates the resulting row identities through the current
hybrid catalog admission, and carries the same canonical sorted
ordinal tuple into both private enriched scorer entries before either
engine forms a matrix or BM25 index or applies per-partition and
global caps.  Over the genuine finalized enriched data (the locked
two-original published catalog of
``test_enriched_catalog_ranking_composition`` and one published
two-original catalog whose admitted original sources carry the
distinct verified products alpha and beta, with the dual fixture's
exact row layout, partition and identities):

- the exact product match composes the exact owning row while the
  unfiltered winner in the same allowed partition never enters the
  dense matrix or the BM25 index or scorer and cannot take a
  candidate slot under small caps;
- an absent product composes the explicit empty selection, performs
  no scoring and yields the honest empty result;
- distinct validated products binding coincident selected sets yield
  distinct new query identities, and the same selected set as the
  legacy full-allowance run keeps a distinct identity;
- a no-product run over the locked catalog is byte-equal to the
  legacy ``search_enriched`` ranking, whose existing witnesses stay
  preserved in their own module;
- a mismatched or noncanonical catalog ID, a non-enriched catalog
  type, a tampered snapshot identity, a detached canonical ID control
  with both submitted IDs equal over different genuine materialized
  data, a malformed validated product, null grants and a spent,
  expired or crossed deadline each refuse content-free before either
  engine forms a matrix or BM25 index;
- the existing reader allowance intersects the candidate set before
  the product composition: a narrowed genuine restriction empties it
  and a matching restriction keeps the product row;
- the legacy enriched entry keeps its original cheap query, vector,
  authority and end preflight before the full core and membership
  catalog admission: a malformed text refuses with zero catalog
  admissions, the preparation baseline behavior.

All synthetic and offline: the owned 127.0.0.1 loopback and the
cached synthetic native fixture are the only execution; the entry
under test starts no worker, dispatches no query and issues no new
annotation transport.  No current policy provider, reranker
transport, attached query owner or normal route work is added.
Baseline NOT_RUN.  DHA NONE.
"""

import dataclasses
import hashlib
import inspect
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_enriched_catalog_ranking_composition import (  # noqa: E402, F401
    published as _legacy_published,
)
import test_contextualization_owned_reuse as v2  # noqa: E402
from test_native_tokenizers import make_native  # noqa: E402
from test_retrieval_representation_composition import make_bundle  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_enriched_snapshot_source_rows_composition import _complete  # noqa: E402
from test_enriched_snapshot_file_builder_composition import _build  # noqa: E402
from test_enriched_snapshot_publication_composition import final_core_of  # noqa: E402
from test_enriched_verified_partition_composition import _owners  # noqa: E402
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    DOC_A,
    DOC_C,
    EXECUTION_FINGERPRINT,
    DEFINITION_FINGERPRINT,
    SPACE_ID,
    dual,  # noqa: F401
    canonical_map,
    digest,
    wire,
)

from slaif_raggedized_helper import derived_store  # noqa: E402
from slaif_raggedized_helper import embedding_batch_store as bs  # noqa: E402
from slaif_raggedized_helper import embedding_vectors  # noqa: E402
from slaif_raggedized_helper import enriched_retrieval as er  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_source_rows as esr,
)
from slaif_raggedized_helper import ingestion_store  # noqa: E402
from slaif_raggedized_helper import native_tokenizers as nt  # noqa: E402
from slaif_raggedized_helper import provenance_records as p  # noqa: E402
from slaif_raggedized_helper import raw_dense_search as dense  # noqa: E402
from slaif_raggedized_helper import raw_hybrid_search as hybrid  # noqa: E402
from slaif_raggedized_helper import raw_lexical_search as lexical  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_catalog as catalog  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_publication as publication  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_rows as rrs  # noqa: E402
from slaif_raggedized_helper import retrieval_representation as rr  # noqa: E402
from slaif_raggedized_helper import schema  # noqa: E402
from slaif_raggedized_helper import vector_codec  # noqa: E402
from slaif_raggedized_helper.source_admission import (  # noqa: E402
    OriginalStore,
    parse_manifest,
)


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _unit(index):
    vec = np.zeros(1024, dtype="<f4")
    vec[index] = 1.0
    return vec.tobytes()


def _identity(ctx):
    return dict(query_space_id=ctx["space"],
                query_definition_fingerprint=ctx["definition"],
                query_policy_id=ctx["policy"],
                query_execution_fingerprint=ctx["execution"])


def _decl(source, ordinal):
    return json.loads(source.rows[ordinal].declaration_bytes)


def _terms(source, ordinal):
    return [term[0] for term in source.rows[ordinal].terms]


def _products(source):
    return {i: json.loads(row.source_bytes).get("product")
            for i, row in enumerate(source.rows)}


def _product_ordinal(source, product):
    ordinal = [i for i, value in _products(source).items() if value == product]
    assert len(ordinal) == 1
    return ordinal[0]


def _exclusive_token(source, ordinal):
    """The lexicographically smallest token occurring in exactly one
    admitted row's indexed terms, for the given ordinal."""
    sets = [{term[0] for term in row.terms} for row in source.rows]
    exclusive = sorted(t for t in sets[ordinal]
                       if all(t not in other
                              for j, other in enumerate(sets) if j != ordinal))
    assert exclusive
    return exclusive[0]


def _selected(ctx, product, text, payload, expected=None, **overrides):
    kwargs = dict(_identity(ctx), grants=GRANTS_OK)
    kwargs.update(overrides)
    return hybrid._search_enriched_product(
        ctx["source"],
        ctx["source"].catalog_id if expected is None else expected,
        product, text, payload, **kwargs)


def _scorer_spies(monkeypatch):
    """Observe the actual dense score matrix and the actual BM25
    index/score seams; the real engines still run through the
    recorded calls."""
    calls = {"matrix": [], "index": [], "score": []}
    real_dense_score = dense._score
    real_lexical_index = lexical._index
    real_lexical_score = lexical._score

    def spy_dense(matrix, query):
        calls["matrix"].append([row.tobytes() for row in matrix])
        return real_dense_score(matrix, query)

    def spy_index(scorer, token_rows):
        calls["index"].append([list(row) for row in token_rows])
        real_lexical_index(scorer, token_rows)

    def spy_score(scorer, query_terms):
        scores = real_lexical_score(scorer, query_terms)
        calls["score"].append(list(query_terms))
        return scores

    monkeypatch.setattr(dense, "_score", spy_dense)
    monkeypatch.setattr(lexical, "_index", spy_index)
    monkeypatch.setattr(lexical, "_score", spy_score)
    return calls


@pytest.fixture
def published(_legacy_published):  # noqa: F811
    """The locked two-original published enriched catalog from the
    legacy ranking witness module."""
    return _legacy_published


def _store_two_product(tmp_path):
    """The dual fixture's two documents, whose admitted original
    sources carry the distinct verified products alpha and beta."""
    root = tmp_path / "root"
    root.mkdir()
    raw_a = DOC_A.encode("utf-8")
    raw_c = DOC_C.encode("utf-8")
    (root / "a").write_bytes(raw_a)
    (root / "c").write_bytes(raw_c)

    def source(name, raw, product):
        return dict(
            logical_id=name,
            relative_path=name,
            display_uri=f"urn:owned-{name}",
            corpus="ctx",
            access_labels=["internal"],
            processing_approved=True,
            redistribution_rights="allowed",
            media_type="text/markdown",
            product=product,
            version="1",
            size=len(raw),
            sha256=hashlib.sha256(raw).hexdigest(),
        )

    sources = parse_manifest(
        json.dumps(
            dict(schema_version=1,
                 sources=[source("a", raw_a, "alpha"),
                          source("c", raw_c, "beta")])
        ).encode()
    ).sources
    store = OriginalStore(tmp_path / "store")
    return store, [store.admit(root, s) for s in sources]


@pytest.fixture
def dual_product(tmp_path, server):
    """The locked dual pipeline over the admitted original sources
    carrying the distinct verified products alpha and beta; the row
    layout, partition and identities are the dual fixture's exact
    ones."""
    # The product pipeline is isolated under its own tmp_path base so
    # both published fixtures can coexist in one test.
    ptmp = tmp_path / "product"
    ptmp.mkdir(mode=0o700)
    paths, runtime, make = make_native(ptmp)
    store, (rev_a, rev_c) = _store_two_product(ptmp)
    derived_root = v2._store_root(ptmp, "derived")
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
        h_a = _complete(journeys["a"], t_a, ptmp, "dual-a", derived, server)
        h_c = _complete(journeys["c"], t_c, ptmp, "dual-c", derived, server)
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


@pytest.fixture
def published_product(dual_product, tmp_path):  # noqa: F811
    """The genuine two-original finalized enriched catalog whose
    admitted original sources carry the verified products alpha and
    beta; the query context derives from the actual final core bytes."""
    d = dual_product
    ids = tuple(sorted({r.bundle_container_id for r in d["wire_rows"]}))
    staged = _build(d, ids)
    final_core = final_core_of(staged.core_bytes)
    final_id = "sha256:" + _sha(final_core)
    assert final_id != staged.candidate_id
    root = tmp_path / "private_product"
    root.mkdir(mode=0o700)
    pub = publication.publish_enriched_directory(
        d["store"], d["derived"], str(root), staged.core_bytes, staged.files,
        owners=_owners(d), grants=GRANTS_OK, restrictions=None,
        template_id=TEMPLATE_ID, policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY)
    assert pub.created and pub.snapshot_id == final_id
    source = catalog.load_enriched_catalog(
        d["store"], d["derived"], str(root), final_id,
        owners=_owners(d), grants=GRANTS_OK, restrictions=None,
        template_id=TEMPLATE_ID, policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY)
    assert type(source) is catalog.EnrichedCatalog
    assert source.snapshot_id == final_id
    assert len(source.rows) == 2
    core = json.loads(final_core)
    embedding = core["embedding"]
    assert embedding["space_id"] == SPACE_ID
    assert embedding["definition_fingerprint"] == DEFINITION_FINGERPRINT
    # The verified products alpha and beta, one per admitted row.
    assert sorted(_products(source).values()) == ["alpha", "beta"]
    return dict(
        d=d, source=source, root=str(root), final_core=final_core,
        final_id=final_id, core=core, partition=d["partition"],
        space=embedding["space_id"], definition=embedding["definition_fingerprint"],
        policy=embedding["query_policy_fingerprint"],
        execution=embedding["query_execution_fingerprint"])


def test_exact_product_match_narrows_both_engines_before_matrices_or_indices(
        published_product, monkeypatch):
    """The exact product match composes the exact owning row; the
    unfiltered winner in the same allowed partition never enters the
    dense matrix or the BM25 index or scorer and cannot take a
    candidate slot under small caps."""
    ctx, source = published_product, published_product["source"]
    final_id, partition = ctx["final_id"], ctx["partition"]
    alpha = _product_ordinal(source, "alpha")
    beta = 1 - alpha
    # One allowed partition: the product row and the competing row.
    assert _decl(source, alpha)["partition_id"] == partition
    assert _decl(source, beta)["partition_id"] == partition
    # The query matches both rows lexically and the non-product row
    # wins the dense modality unfiltered: the strong competing row in
    # the same allowed partition.
    text = f"{_exclusive_token(source, alpha)} {_exclusive_token(source, beta)}"
    payload = _unit(beta)
    base = hybrid.search_enriched(source, text, payload, **_identity(ctx),
                                  grants=GRANTS_OK, dense_k=1, lexical_k=1,
                                  partition_cap=1, k=1)
    # Unfiltered, the winner spends the single dense slot and both
    # rows match lexically.
    assert [h.ordinal for h in base.dense.hits] == [beta]
    assert base.lexical.matching == 2
    assert len(base.fusion.hits) == 1
    calls = _scorer_spies(monkeypatch)
    res = _selected(ctx, "alpha", text, payload, dense_k=1, lexical_k=1,
                    partition_cap=1, k=1)
    # The actual dense matrix is exactly the selected row's retained
    # vector; the winner's vector never forms a matrix.
    assert calls["matrix"] == [[source.rows[alpha].vector_bytes]]
    # The actual BM25 input is exactly the selected row's token row;
    # the winner's material never enters the index or the scorer even
    # though the query carries the winner's exclusive token.
    assert calls["index"] == [[_terms(source, alpha)]]
    assert len(calls["score"]) == 1
    # The unfiltered winner cannot take a candidate slot: every
    # returned ordinal is in the selected set.
    assert [h.ordinal for h in res.dense.hits] == [alpha]
    assert [h.ordinal for h in res.lexical.hits] == [alpha]
    assert [h.ordinal for h in res.fusion.hits] == [alpha]
    hit = res.fusion.hits[0]
    assert (hit.dense_rank, hit.lexical_rank, hit.rank) == (1, 1, 1)
    assert hit.score == pytest.approx(2.0 / 61, abs=1e-12)
    assert hit.scope_bytes == source.rows[alpha].scope_bytes
    assert hit.original_chunk_bytes == source.rows[alpha].chunk_bytes
    # Each modality's eligible partition counts are the derived
    # selected-set counts under the small caps.
    assert (res.dense.eligible, res.dense.selected, res.dense.returned) == (1, 1, 1)
    assert [(c.partition_id, c.eligible, c.selected, c.returned)
            for c in res.dense.allowed_partition_counts] == [(partition, 1, 1, 1)]
    assert (res.lexical.eligible, res.lexical.matching, res.lexical.selected,
            res.lexical.returned) == (1, 1, 1, 1)
    assert [(c.partition_id, c.eligible, c.matching, c.selected, c.returned)
            for c in res.lexical.partitions] == [(partition, 1, 1, 1, 1)]
    # The fusion evidence is complete and honest.
    fr = res.fusion
    assert (fr.dense_input_rows, fr.lexical_input_rows, fr.unique_candidates,
            fr.overlap_candidates, fr.returned) == (1, 1, 1, 1, 1)
    assert not fr.global_cap_applied
    assert (fr.dense_status, fr.lexical_status, fr.degraded) == (
        "COMPLETE", "COMPLETE", False)
    # The identity binds the exact validated product and selected set;
    # the original authority and source fingerprints stay intact.
    assert res.snapshot_id == final_id and res.catalog_id == source.catalog_id
    assert res.query_id != base.query_id
    assert res.query_text_sha256 == _sha(text.encode("utf-8"))
    assert res.query_payload_sha256 == _sha(payload)
    assert res.authority_sha256 == base.authority_sha256
    assert (res.query_origin, res.qualification) == (
        "SUPPLIED_UNVERIFIED", "NOT_QUALIFIED")


def test_absent_product_composes_explicit_empty_selection_without_scoring(
        published_product, monkeypatch):
    """An absent product composes the explicit empty selection,
    performs no scoring and yields the honest empty result."""
    ctx, source = published_product, published_product["source"]
    text = _exclusive_token(source, 0)
    payload = _unit(0)
    calls = _scorer_spies(monkeypatch)
    res = _selected(ctx, "gamma", text, payload)
    # No scoring at all: no dense matrix and no BM25 index or score.
    assert calls["matrix"] == [] and calls["index"] == [] and calls["score"] == []
    assert res.dense.hits == ()
    assert (res.dense.eligible, res.dense.selected, res.dense.returned) == (0, 0, 0)
    assert res.dense.allowed_partition_counts == ()
    assert res.lexical.hits == ()
    assert (res.lexical.eligible, res.lexical.matching, res.lexical.selected,
            res.lexical.returned) == (0, 0, 0, 0)
    assert res.lexical.partitions == ()
    fr = res.fusion
    assert fr.hits == ()
    assert (fr.dense_input_rows, fr.lexical_input_rows, fr.unique_candidates,
            fr.overlap_candidates, fr.returned) == (0, 0, 0, 0, 0)
    assert not fr.global_cap_applied
    assert (fr.dense_status, fr.lexical_status, fr.degraded) == (
        "COMPLETE", "COMPLETE", False)
    assert res.snapshot_id == ctx["final_id"]
    assert res.catalog_id == source.catalog_id


def test_coincident_selected_sets_keep_distinct_query_identities(
        published_product, published):
    """Distinct validated products binding coincident selected sets
    yield distinct new query identities, and the same selected set as
    the legacy full-allowance run keeps a distinct identity."""
    pctx, psource = published_product, published_product["source"]
    text = _exclusive_token(psource, 0)
    payload = _unit(0)
    # Two absent products compose the same (empty) selected set, but
    # the new identity binds the exact validated product.
    one = _selected(pctx, "gamma", text, payload)
    two = _selected(pctx, "delta", text, payload)
    assert one.dense == two.dense and one.lexical == two.lexical
    assert one.fusion.hits == () and two.fusion.hits == ()
    assert one.query_id != two.query_id
    assert dataclasses.replace(one.fusion, query_id="") == \
        dataclasses.replace(two.fusion, query_id="")
    # The same selected set as the legacy full-allowance run over the
    # locked no-product catalog: the new identity still differs from
    # the legacy enriched query identity.
    ctx, source = published, published["source"]
    tok_a = _exclusive_token(source, 0)
    tok_b = _exclusive_token(source, 1)
    query = f"{tok_a} {tok_b}"
    legacy = hybrid.search_enriched(source, query, _unit(0), **_identity(ctx),
                                    grants=GRANTS_OK)
    parity = _selected(ctx, None, query, _unit(0))
    assert sorted(h.ordinal for h in legacy.fusion.hits) == [0, 1]
    assert sorted(h.ordinal for h in parity.fusion.hits) == [0, 1]
    assert parity.query_id != legacy.query_id


def test_no_product_parity_with_the_legacy_enriched_entry(published, monkeypatch):
    """A no-product run over the locked catalog composes the full
    reader allowance and is byte-equal to the legacy
    ``search_enriched`` ranking, whose existing witnesses stay
    preserved in their own module."""
    ctx, source = published, published["source"]
    # The locked catalog carries no product metadata: no product
    # composes the full reader allowance, and the explicit full
    # selection through both private scorer entries is byte-equal to
    # the legacy entry.
    assert _products(source) == {0: None, 1: None}
    tok_a = _exclusive_token(source, 0)
    tok_b = _exclusive_token(source, 1)
    query = f"{tok_a} {tok_b}"
    payload = _unit(0)
    legacy = hybrid.search_enriched(source, query, payload, **_identity(ctx),
                                    grants=GRANTS_OK)
    calls = _scorer_spies(monkeypatch)
    res = _selected(ctx, None, query, payload)
    # Both engines ran on the full explicit selection.
    assert calls["matrix"] == [
        [source.rows[0].vector_bytes, source.rows[1].vector_bytes]]
    assert calls["index"] == [[_terms(source, 0), _terms(source, 1)]]
    assert len(calls["score"]) == 1
    assert res.dense == legacy.dense
    assert res.lexical == legacy.lexical
    assert dataclasses.replace(res.fusion, query_id="") == \
        dataclasses.replace(legacy.fusion, query_id="")
    assert res.query_id != legacy.query_id
    assert (res.snapshot_id, res.catalog_id, res.query_text_sha256,
            res.query_payload_sha256, res.authority_sha256) == (
        legacy.snapshot_id, legacy.catalog_id, legacy.query_text_sha256,
        legacy.query_payload_sha256, legacy.authority_sha256)


def test_public_signature_and_legacy_identity_stay_exact(published):
    """The public enriched signature and the legacy query identity
    stay exact; the new entry is a private module-level function only."""
    params = list(inspect.signature(hybrid.search_enriched).parameters)
    assert params == ["source", "text", "query_payload", "query_space_id",
                      "query_definition_fingerprint", "query_policy_id",
                      "query_execution_fingerprint", "grants", "restrictions",
                      "dense_k", "lexical_k", "partition_cap", "k", "deadline_ms"]
    sig = inspect.signature(hybrid.search_enriched)
    assert sig.parameters["restrictions"].default is None
    assert (sig.parameters["dense_k"].default, sig.parameters["lexical_k"].default,
            sig.parameters["partition_cap"].default, sig.parameters["k"].default,
            sig.parameters["deadline_ms"].default) == (60, 60, 60, 60, 120000)
    # The new entry is private; its call shape is the expected
    # catalog ID, the validated product, the query context, the
    # authority and the bounded caps.
    assert not hasattr(hybrid, "search_enriched_product")
    params = list(inspect.signature(hybrid._search_enriched_product).parameters)
    assert params == ["source", "expected_catalog_id", "product", "text",
                      "query_payload", "query_space_id",
                      "query_definition_fingerprint", "query_policy_id",
                      "query_execution_fingerprint", "grants", "restrictions",
                      "dense_k", "lexical_k", "partition_cap", "k", "deadline_ms"]
    sig = inspect.signature(hybrid._search_enriched_product)
    assert sig.parameters["restrictions"].default is None
    assert (sig.parameters["dense_k"].default,
            sig.parameters["lexical_k"].default,
            sig.parameters["partition_cap"].default, sig.parameters["k"].default,
            sig.parameters["deadline_ms"].default) == (60, 60, 60, 60, 120000)
    # The existing caller outcome stays exact over the locked catalog.
    ctx, source = published, published["source"]
    token = _exclusive_token(source, 0)
    result = hybrid.search_enriched(source, token, _unit(0), **_identity(ctx),
                                    grants=GRANTS_OK)
    assert (result.dense.eligible, result.lexical.eligible) == (2, 2)
    assert result.fusion.query_id == result.query_id
    assert result.fusion.snapshot_id == ctx["final_id"]


def test_catalog_product_and_boundary_refusals_prevent_scoring(
        published, published_product, monkeypatch):
    """A mismatched or noncanonical catalog ID, a non-enriched catalog
    type, a tampered snapshot identity, a detached canonical ID control
    with both submitted IDs equal over different genuine materialized
    data, a malformed validated product, null grants and a spent or
    out-of-bound deadline each refuse content-free before either engine
    forms a matrix or BM25 index."""
    ctx, source = published_product, published_product["source"]
    text = _exclusive_token(source, 0)
    payload = _unit(0)
    calls = _scorer_spies(monkeypatch)
    # A malformed validated product refuses before any candidate
    # custody, matrix or BM25 work.
    for bad_product in ("", "x" * 257, 123, b"alpha", ("alpha",)):
        with pytest.raises(hybrid.HybridSearchError):
            _selected(ctx, bad_product, text, payload)
    # A mismatched expected canonical catalog ID refuses before any
    # work.
    last = source.catalog_id[-1]
    mismatched = source.catalog_id[:-1] + ("0" if last != "0" else "1")
    with pytest.raises(hybrid.HybridSearchError):
        _selected(ctx, "alpha", text, payload, expected=mismatched)
    noncanonical = dataclasses.replace(source,
                                       catalog_id="catalog-not-a-digest")
    with pytest.raises(hybrid.HybridSearchError):
        hybrid._search_enriched_product(
            noncanonical, "catalog-not-a-digest", "alpha", text, payload,
            **_identity(ctx), grants=GRANTS_OK)
    # The canonical expected ID against the noncanonical catalog
    # refuses the same way: the binding is the canonical ID itself.
    with pytest.raises(hybrid.HybridSearchError):
        hybrid._search_enriched_product(
            noncanonical, source.catalog_id, "alpha", text, payload,
            **_identity(ctx), grants=GRANTS_OK)
    # A non-enriched catalog type and a tampered snapshot identity
    # refuse through the fixed enriched family admission.
    with pytest.raises(hybrid.HybridSearchError):
        hybrid._search_enriched_product(
            catalog.Catalog(snapshot_id=ctx["final_id"], core_bytes=b"{}",
                            row_map_bytes=b"{}", revisions=(), dependencies=(),
                            blocks=(), rows=(), catalog_id=source.catalog_id),
            source.catalog_id, "alpha", text, payload,
            **_identity(ctx), grants=GRANTS_OK)
    with pytest.raises(hybrid.HybridSearchError):
        hybrid._search_enriched_product(
            dataclasses.replace(source, snapshot_id="sha256:" + "f" * 64),
            source.catalog_id, "alpha", text, payload,
            **_identity(ctx), grants=GRANTS_OK)
    # The detached canonical ID control: a different genuine
    # materialized catalog relabeled with the locked catalog's
    # declared ID.  Both submitted IDs are equal and canonical, yet
    # the exact canonical identity of the actually materialized data
    # differs, so the binding refuses before any matrix or BM25 work.
    other = published["source"]
    assert other.catalog_id != source.catalog_id
    forged = dataclasses.replace(source, catalog_id=other.catalog_id)
    with pytest.raises(hybrid.HybridSearchError):
        hybrid._search_enriched_product(
            forged, other.catalog_id, "alpha", text, payload,
            **_identity(ctx), grants=GRANTS_OK)
    # The hybrid family's own boundary shapes refuse the same way.
    for overrides in (dict(grants=None), dict(dense_k=0), dict(lexical_k=61),
                      dict(partition_cap=0), dict(k=0), dict(k=61),
                      dict(deadline_ms=0), dict(deadline_ms=120001),
                      dict(query_space_id="a" * 63)):
        with pytest.raises(hybrid.HybridSearchError):
            _selected(ctx, "alpha", text, payload, **overrides)
    with pytest.raises(hybrid.HybridSearchError):
        hybrid._search_enriched_product(
            source, source.catalog_id, "alpha", "x" * 8193, payload,
            **_identity(ctx), grants=GRANTS_OK)
    with pytest.raises(hybrid.HybridSearchError):
        hybrid._search_enriched_product(
            source, source.catalog_id, "alpha", text, payload[:4095],
            **_identity(ctx), grants=GRANTS_OK)
    # Every refusal above stayed before any matrix or BM25 work.
    assert calls["matrix"] == [] and calls["index"] == [] and calls["score"] == []
    # The untouched catalog still ranks through both entries.
    assert hybrid.search_enriched(source, text, payload, **_identity(ctx),
                                  grants=GRANTS_OK).dense.eligible == 2
    assert _selected(ctx, None, text, payload).dense.eligible == 2


def test_deadline_bound_and_expiry_refuse_before_scoring(
        published_product, monkeypatch):
    """The whole-request deadline bound and the one ms floor stay
    exact on the new entry; expiry refuses content-free before any
    matrix or BM25 work."""
    ctx, source = published_product, published_product["source"]
    text = _exclusive_token(source, 0)
    payload = _unit(0)
    calls = _scorer_spies(monkeypatch)
    for bad_deadline in (0, 120001, 1.5, "120000"):
        with pytest.raises(hybrid.HybridSearchError):
            _selected(ctx, "alpha", text, payload, deadline_ms=bad_deadline)
    # The one ms floor expires at the first deadline observation
    # before any composition or scoring.
    with pytest.raises(hybrid.HybridSearchError):
        _selected(ctx, "alpha", text, payload, deadline_ms=1)
    assert calls["matrix"] == [] and calls["index"] == [] and calls["score"] == []


def test_clock_crossing_after_catalog_preflight_refuses(
        published_product, monkeypatch):
    """The one operation deadline is established before the candidate
    set is composed: a bounded clock crossing after the catalog
    identity preflight and before the selection work refuses
    content-free with exactly the entry start and the one preflight
    observation as its only clock reads."""
    ctx, source = published_product, published_product["source"]
    text = _exclusive_token(source, 0)
    payload = _unit(0)
    calls = _scorer_spies(monkeypatch)
    t0 = time.monotonic()
    crossed = t0 + 0.002
    state = {"calls": 0}

    def fake_monotonic():
        state["calls"] += 1
        # The first observation is the entry start; every later
        # observation sees the crossed clock.
        return t0 if state["calls"] == 1 else crossed

    monkeypatch.setattr(time, "monotonic", fake_monotonic)
    with pytest.raises(hybrid.HybridSearchError):
        _selected(ctx, "alpha", text, payload, deadline_ms=1)
    assert state["calls"] == 2
    assert calls["matrix"] == [] and calls["index"] == [] and calls["score"] == []


def test_legacy_preflight_runs_before_full_catalog_admission(published, monkeypatch):
    """The legacy enriched entry keeps the original cheap query,
    vector, authority and end preflight before the full core and
    membership catalog admission: a malformed text refuses with
    zero catalog admissions, the preparation baseline behavior, and
    an accepted run admits the same catalog exactly
    three times: once in the shared body and once inside each
    public scorer entry, the existing baseline behavior."""
    ctx, source = published, published["source"]
    calls = {"admission": 0}
    real_admit = dense._admitted_enriched_core

    def counting_admission(candidate):
        calls["admission"] += 1
        return real_admit(candidate)

    monkeypatch.setattr(dense, "_admitted_enriched_core", counting_admission)
    for bad_text in ("x" * 8193, 12345):
        with pytest.raises(hybrid.HybridSearchError):
            hybrid.search_enriched(source, bad_text, _unit(0), **_identity(ctx),
                                   grants=GRANTS_OK)
    assert calls["admission"] == 0
    # An accepted run over the same catalog: the shared body admits
    # once, and each public scorer entry re-admits internally, so
    # the baseline accepted run performs exactly three admissions.
    token = _exclusive_token(source, 0)
    assert hybrid.search_enriched(source, token, _unit(0), **_identity(ctx),
                                  grants=GRANTS_OK).dense.eligible == 2
    assert calls["admission"] == 3


def test_reader_allowance_intersects_the_candidate_set(
        published_product, monkeypatch):
    """The existing reader allowance intersects the candidate set
    before the product composition: a narrowed genuine restriction
    empties it with no scoring, and a matching restriction keeps the
    product row while the competing row stays out of both engines."""
    ctx, source = published_product, published_product["source"]
    alpha = _product_ordinal(source, "alpha")
    # The query is the selected product row's own exclusive token, so
    # the matching-restriction run indexes and scores exactly that row.
    text = _exclusive_token(source, alpha)
    payload = _unit(alpha)
    # A narrowed genuine restriction removes every row for every
    # product: the explicit empty selection, nothing indexed or
    # scored.
    narrowed = p.Restrictions(schema_version=1, corpora=("ctx",), versions=("2",))
    calls = _scorer_spies(monkeypatch)
    for product in (None, "alpha"):
        res = _selected(ctx, product, text, payload, restrictions=narrowed)
        assert res.dense.hits == () and res.lexical.hits == ()
        assert res.dense.eligible == 0 and res.lexical.eligible == 0
        assert res.fusion.hits == ()
    assert calls["matrix"] == [] and calls["index"] == [] and calls["score"] == []
    # A matching restriction keeps the product row and keeps the
    # competing row out of both engines.
    matching = p.Restrictions(schema_version=1, corpora=("ctx",), versions=("1",))
    calls = _scorer_spies(monkeypatch)
    res = _selected(ctx, "alpha", text, payload, restrictions=matching)
    assert [h.ordinal for h in res.dense.hits] == [alpha]
    assert [h.ordinal for h in res.fusion.hits] == [alpha]
    assert res.dense.eligible == 1 and res.lexical.eligible == 1
    assert calls["matrix"] == [[source.rows[alpha].vector_bytes]]
    assert calls["index"] == [[_terms(source, alpha)]]
    # Null grants refuse in the hybrid family, as the legacy entry
    # does.
    calls = _scorer_spies(monkeypatch)
    with pytest.raises(hybrid.HybridSearchError):
        _selected(ctx, None, text, payload, grants=None)
    assert calls["matrix"] == [] and calls["index"] == [] and calls["score"] == []
    with pytest.raises(hybrid.HybridSearchError):
        hybrid.search_enriched(source, text, payload, **_identity(ctx),
                               grants=None)
