"""Fixed dense, lexical and fused ranking over the actual admitted
enriched catalog (PAR-011-ENRICHED-CATALOG-RANKING-A).

The three fixed enriched entries (``raw_dense_search.search_enriched``,
``raw_lexical_search.search_enriched`` and
``raw_hybrid_search.search_enriched``) rank the actual verified
enriched catalog through the existing dense, lexical and fusion
algorithms, bound to the exact enriched snapshot, the canonical query
context and the original-backed citation bytes:

- one genuine two-original setup: the actual staged builder candidate
  over the owned dual fixture publishes through
  ``publish_enriched_directory`` (the exact final core carrying the
  frozen verification-policy fingerprint in passed state and the
  distinct final snapshot ID), and the fixed private enriched load
  materializes the admitted ``EnrichedCatalog`` that every modality
  consumes; the query space, definition, execution and policy
  fingerprints are derived from the actual final core bytes;
- the dense positive: the exact scores from the retained vectors over
  the same declared candidate set, the deterministic tie-break on a
  zero-scoring query, the original-backed citation bytes, the
  snapshot and catalog identity, the deterministic result identity and
  the exact final validation of the frozen publisher;
- the lexical positive: one exclusive token ranks exactly the owning
  row with the exact analyzer and lucene backend, and a non-occurring
  token yields no hit over the same admitted row set;
- the fused positive: the recomputed canonical query identity, the
  rank-fusion contribution and tie-break over the same admitted rows,
  the per-modality ranks, the complete fusion statuses and the
  citation provenance;
- a mismatched query identity, a malformed payload, a bound or
  authority violation, a tampered enriched core (the staged
  validation state, a displaced snapshot identity, and one flipped
  map or membership byte), a non-enriched catalog type and the raw
  family entries over the enriched directory all refuse
  content-free;
- a narrowed genuine scope yields zero eligible everywhere in all
  modalities, and the matching restriction set leaves the dense
  ranking byte-equal.

All synthetic and offline: the owned 127.0.0.1 loopback and the
cached synthetic native fixture are the only execution; the entries
under test start no worker, dispatch no query and issue no new
annotation transport.  No serving, representative qualification,
deployment or hardware work is added.  Baseline NOT_RUN.  DHA NONE.
"""

import dataclasses
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_enriched_snapshot_file_builder_composition import _build  # noqa: E402
from test_enriched_snapshot_publication_composition import final_core_of  # noqa: E402
from test_enriched_verified_partition_composition import _owners  # noqa: E402
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    DEFINITION_FINGERPRINT,
    SPACE_ID,
    dual,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_dense_search as dense,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_hybrid_search as hybrid,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_lexical_search as lexical,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_manifest as manifest,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_publication as publication,
)


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _unit(index):
    vec = np.zeros(1024, dtype="<f4")
    vec[index] = 1.0
    return vec.tobytes()


@pytest.fixture
def published(dual, tmp_path):  # noqa: F811
    """One genuine two-original setup: the actual staged candidate
    publishes through the genuine private enriched entry and the fixed
    private enriched load materializes the admitted catalog over it;
    the query context is derived from the actual final core bytes."""
    d = dual
    ids = tuple(sorted({r.bundle_container_id for r in d["wire_rows"]}))
    staged = _build(d, ids)
    final_core = final_core_of(staged.core_bytes)
    final_id = "sha256:" + _sha(final_core)
    assert final_id != staged.candidate_id
    root = tmp_path / "private"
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
    return dict(
        d=d, source=source, root=str(root), final_core=final_core,
        final_id=final_id, core=core, partition=d["partition"],
        space=embedding["space_id"], definition=embedding["definition_fingerprint"],
        policy=embedding["query_policy_fingerprint"],
        execution=embedding["query_execution_fingerprint"])


def _identity(ctx):
    return dict(query_space_id=ctx["space"],
                query_definition_fingerprint=ctx["definition"],
                query_policy_id=ctx["policy"],
                query_execution_fingerprint=ctx["execution"])


def _dense(ctx, source, **overrides):
    kwargs = dict(_identity(ctx), grants=GRANTS_OK)
    kwargs.update(overrides)
    return dense.search_enriched(source, _unit(0), **kwargs)


def _decl(source, ordinal):
    return json.loads(source.rows[ordinal].declaration_bytes)


def _dense_order(source, scores):
    return sorted(range(len(source.rows)),
                  key=lambda i: (-scores[i], _decl(source, i)["chunk_id"],
                                 _decl(source, i)["revision_id"],
                                 _decl(source, i)["representation_id"]))


def _exclusive_token(source):
    """The lexicographically smallest token occurring in exactly one
    admitted row's indexed terms, with the owning ordinal."""
    sets = [{term[0] for term in row.terms} for row in source.rows]
    exclusive = sorted({t for i, mine in enumerate(sets) for t in mine
                        if all(t not in other for j, other in enumerate(sets)
                               if j != i)})
    assert exclusive and "zebra" not in sets[0] | sets[1]
    token = exclusive[0]
    ordinal = next(i for i, mine in enumerate(sets) if token in mine)
    return token, ordinal


def test_dense_ranks_the_actual_admitted_enriched_catalog(published):
    """The dense positive: the exact scores from the retained vectors,
    the deterministic tie-break, the citation bytes, the snapshot and
    catalog identity and the deterministic result identity over the
    genuine final catalog."""
    ctx, source = published, published["source"]
    final_id, core, partition = ctx["final_id"], ctx["core"], ctx["partition"]
    # The final core carries the exact final validation of the frozen
    # publisher and its identity derives from its exact bytes.
    assert core["validation"] == {
        "state": "passed",
        "validator_fingerprint": publication.ENRICHED_VERIFICATION_FINGERPRINT}
    assert manifest._parse_enriched(ctx["final_core"]).snapshot_id == final_id
    query = _unit(0)
    result = _dense(ctx, source)
    # The result is bound to the exact snapshot and catalog identity.
    assert result.snapshot_id == final_id
    assert result.catalog_id == source.catalog_id
    assert result.query_payload_sha256 == _sha(query)
    assert (result.query_origin, result.qualification) == (
        "SUPPLIED_UNVERIFIED", "NOT_QUALIFIED")
    assert result.trace is None
    # The exact dense scores from the retained vectors: one row holds
    # the query axis, the other scores exactly zero.
    expected = [float(np.dot(np.frombuffer(query, dtype="<f4"),
                             np.frombuffer(row.vector_bytes, dtype="<f4")))
                for row in source.rows]
    order = _dense_order(source, expected)
    assert [h.ordinal for h in result.hits] == order
    assert expected[order[0]] == 1.0 and expected[order[1]] == 0.0
    for rank, (hit, ordinal) in enumerate(zip(result.hits, order), 1):
        row = source.rows[ordinal]
        decl = _decl(source, ordinal)
        assert (hit.rank, hit.score) == (rank, pytest.approx(expected[ordinal], abs=1e-6))
        assert (hit.partition_id, hit.chunk_id, hit.revision_id,
                hit.representation_id) == (
            decl["partition_id"], decl["chunk_id"], decl["revision_id"],
            decl["representation_id"])
        assert hit.scope_bytes == row.scope_bytes
        assert hit.original_chunk_bytes == row.chunk_bytes
    # The admitted row set, the declared partition and the caps.
    assert (result.eligible, result.selected, result.returned) == (2, 2, 2)
    assert not result.partition_cap_applied and not result.global_cap_applied
    assert [(c.partition_id, c.eligible, c.selected, c.returned)
            for c in result.allowed_partition_counts] == [(partition, 2, 2, 2)]
    # The deterministic result identity over the same admitted catalog.
    assert _dense(ctx, source) == result
    # A zero-scoring query keeps the deterministic tie-break.
    tie = dense.search_enriched(source, _unit(2), grants=GRANTS_OK,
                                **_identity(ctx))
    assert [h.ordinal for h in tie.hits] == _dense_order(source, (0.0, 0.0))
    assert all(h.score == 0.0 for h in tie.hits)


def test_lexical_ranks_the_actual_admitted_enriched_catalog(published):
    """The lexical positive: one exclusive token ranks exactly the
    owning row with the exact analyzer and lucene backend, and a
    non-occurring token yields no hit over the same admitted row
    set."""
    ctx, source = published, published["source"]
    final_id, core, partition = ctx["final_id"], ctx["core"], ctx["partition"]
    token, ordinal = _exclusive_token(source)
    result = lexical.search_enriched(source, token, grants=GRANTS_OK)
    assert result.snapshot_id == final_id
    assert result.catalog_id == source.catalog_id
    assert result.query_text_sha256 == _sha(token.encode("utf-8"))
    assert result.analyzer_fingerprint == core["analyzer"]["fingerprint"]
    assert (result.backend, result.method) == ("bm25s-lucene/0.2.14/2.5.4/1.18.1",
                                               "lucene")
    assert result.trace is None
    assert [h.ordinal for h in result.hits] == [ordinal]
    row = source.rows[ordinal]
    decl = _decl(source, ordinal)
    hit = result.hits[0]
    assert hit.rank == 1 and hit.score > 0
    assert (hit.partition_id, hit.chunk_id, hit.revision_id,
            hit.representation_id) == (
        decl["partition_id"], decl["chunk_id"], decl["revision_id"],
        decl["representation_id"])
    assert hit.scope_bytes == row.scope_bytes and hit.chunk_bytes == row.chunk_bytes
    assert (result.eligible, result.matching, result.selected, result.returned) == (
        2, 1, 1, 1)
    assert not result.partition_cap_applied and not result.global_cap_applied
    assert [(c.partition_id, c.eligible, c.matching, c.selected, c.returned)
            for c in result.partitions] == [(partition, 2, 1, 1, 1)]
    # The non-occurring token yields no hit over the same admitted set.
    none = lexical.search_enriched(source, "zebra", grants=GRANTS_OK)
    assert none.hits == ()
    assert (none.eligible, none.matching, none.selected, none.returned) == (
        2, 0, 0, 0)
    assert [(c.partition_id, c.eligible, c.matching, c.selected, c.returned)
            for c in none.partitions] == [(partition, 2, 0, 0, 0)]
    assert none.snapshot_id == final_id and none.catalog_id == source.catalog_id


def test_hybrid_fuses_the_actual_admitted_enriched_catalog(published):
    """The fused positive: the recomputed canonical query identity,
    the rank-fusion contribution and tie-break over the same admitted
    rows, the per-modality ranks, the complete fusion statuses and
    the citation provenance."""
    ctx, source = published, published["source"]
    final_id = ctx["final_id"]
    token, _ = _exclusive_token(source)
    query = _unit(0)
    text_sha, payload_sha = _sha(token.encode("utf-8")), _sha(query)
    result = hybrid.search_enriched(source, token, query, grants=GRANTS_OK,
                                    **_identity(ctx))
    # The canonical query identity recomputed from the exact wire.
    authority = [GRANTS_OK.model_dump(mode="json"), None]
    authority_sha = _sha(json.dumps(authority, sort_keys=True, ensure_ascii=False,
                                    separators=(",", ":"), allow_nan=False).encode())
    assert result.authority_sha256 == authority_sha
    wire = dict(kind="enriched-hybrid-query/v1", snapshot_id=final_id,
                catalog_id=source.catalog_id, query_text_sha256=text_sha,
                query_payload_sha256=payload_sha, **_identity(ctx),
                authority_sha256=authority_sha,
                dense_k=60, lexical_k=60, partition_cap=60, k=60)
    assert result.query_id == _sha(json.dumps(wire, sort_keys=True,
                                              ensure_ascii=False,
                                              separators=(",", ":"),
                                              allow_nan=False).encode())
    assert (result.snapshot_id, result.catalog_id) == (final_id, source.catalog_id)
    assert (result.query_origin, result.qualification) == (
        "SUPPLIED_UNVERIFIED", "NOT_QUALIFIED")
    # Both modalities ran over the same admitted row set and identity.
    assert (result.dense.snapshot_id, result.lexical.snapshot_id) == (final_id,) * 2
    assert result.dense.catalog_id == result.lexical.catalog_id == source.catalog_id
    dense_ranks = {h.ordinal: h.rank for h in result.dense.hits}
    lexical_ranks = {h.ordinal: h.rank for h in result.lexical.hits}
    assert set(dense_ranks) == {0, 1}
    assert set(lexical_ranks) <= {0, 1} and len(lexical_ranks) == 1
    expected = {}
    for ordinal in set(dense_ranks) | set(lexical_ranks):
        expected[ordinal] = (
            sum(1.0 / (60 + r) for r in (dense_ranks.get(ordinal),
                                         lexical_ranks.get(ordinal))
                if r is not None),
            dense_ranks.get(ordinal), lexical_ranks.get(ordinal))

    def keyf(ordinal):
        decl = _decl(source, ordinal)
        return (-expected[ordinal][0], decl["chunk_id"], decl["revision_id"],
                decl["representation_id"])
    order = sorted(expected, key=keyf)
    fr = result.fusion
    assert (fr.snapshot_id, fr.catalog_id, fr.query_id) == (
        final_id, source.catalog_id, result.query_id)
    assert (fr.ranking_origin, fr.qualification) == (
        "SUPPLIED_UNVERIFIED", "NOT_QUALIFIED")
    assert (fr.dense_status, fr.lexical_status, fr.degraded) == (
        "COMPLETE", "COMPLETE", False)
    assert [h.ordinal for h in fr.hits] == order
    for rank, (hit, ordinal) in enumerate(zip(fr.hits, order), 1):
        row = source.rows[ordinal]
        assert (hit.rank, hit.dense_rank, hit.lexical_rank) == (
            rank, expected[ordinal][1], expected[ordinal][2])
        assert hit.score == pytest.approx(expected[ordinal][0], abs=1e-12)
        assert hit.scope_bytes == row.scope_bytes
        assert hit.original_chunk_bytes == row.chunk_bytes
        assert hit.partition_id == _decl(source, ordinal)["partition_id"]
    assert (fr.dense_input_rows, fr.lexical_input_rows, fr.unique_candidates,
            fr.overlap_candidates, fr.returned) == (
        len(result.dense.hits), len(result.lexical.hits), len(expected),
        len(set(dense_ranks) & set(lexical_ranks)), len(order))
    assert not fr.global_cap_applied
    # The fused order is stable and the row scope admits under the
    # genuine reader gate.
    for hit in fr.hits:
        scope = p.admit_record("Scope", hit.scope_bytes)
        assert p.reader_allows(scope, GRANTS_OK, None)


def test_mismatched_identity_and_malformed_inputs_refuse(published):
    """A mismatched query identity, a malformed payload, a bound or
    authority violation each refuses content-free on the enriched
    entries with no ranking outside the exact admission."""
    ctx, source = published, published["source"]
    query = _unit(0)
    token, _ = _exclusive_token(source)
    identity = _identity(ctx)
    for variant in (
            dict(identity, query_space_id="f" * 64),
            dict(identity, query_definition_fingerprint="sha256:" + "f" * 64),
            dict(identity, query_policy_id="e" * 64),
            dict(identity, query_execution_fingerprint="e" * 64)):
        with pytest.raises(dense.DenseSearchError):
            dense.search_enriched(source, query, grants=GRANTS_OK, **variant)
        with pytest.raises(hybrid.HybridSearchError):
            hybrid.search_enriched(source, token, query, grants=GRANTS_OK,
                                   **variant)
    bad_payloads = [b"\x00" * 4095, b"\x00" * 4097, b"\x00" * 4096]
    nan = bytearray(_unit(0))
    nan[0:4] = np.float32(np.nan).tobytes()
    bad_payloads.append(bytes(nan))
    for payload in bad_payloads:
        with pytest.raises(dense.DenseSearchError):
            dense.search_enriched(source, payload, grants=GRANTS_OK, **identity)
        with pytest.raises(hybrid.HybridSearchError):
            hybrid.search_enriched(source, token, payload, grants=GRANTS_OK,
                                   **identity)
    for kwargs in (dict(k=0), dict(k=61), dict(k="60"), dict(partition_cap=0),
                   dict(deadline_ms=0)):
        with pytest.raises(dense.DenseSearchError):
            dense.search_enriched(source, query, grants=GRANTS_OK, **identity,
                                  **kwargs)
    # A null grants is the fixed dense engine's zero-eligible empty
    # ranking, not a refusal; the result stays inside the admission.
    null = dense.search_enriched(source, query, grants=None, **identity)
    assert null.hits == () and (null.eligible, null.selected, null.returned) == (
        0, 0, 0)
    with pytest.raises(dense.DenseSearchError):
        dense.search_enriched(source, query, grants="grants", **identity)
    with pytest.raises(lexical.LexicalSearchError):
        lexical.search_enriched(source, token, grants="grants")
    with pytest.raises(lexical.LexicalSearchError):
        lexical.search_enriched(source, token, grants=GRANTS_OK, k=0)
    with pytest.raises(lexical.LexicalSearchError):
        lexical.search_enriched(source, 12345, grants=GRANTS_OK)
    with pytest.raises(lexical.LexicalSearchError):
        lexical.search_enriched(source, "x" * 8193, grants=GRANTS_OK)
    with pytest.raises(hybrid.HybridSearchError):
        hybrid.search_enriched(source, token, query, grants=None, **identity)
    with pytest.raises(hybrid.HybridSearchError):
        hybrid.search_enriched(source, token, query, grants=GRANTS_OK,
                               dense_k=61, **identity)


def test_tampered_enriched_catalog_refuses(published):
    """The admission gate: the staged validation state, a displaced
    snapshot identity, one flipped map or membership byte and a
    non-enriched catalog type each refuse on every enriched entry."""
    ctx, source = published, published["source"]
    query = _unit(0)
    token, _ = _exclusive_token(source)
    identity = _identity(ctx)
    staged_core = json.loads(ctx["final_core"])
    staged_core["validation"] = {"state": "unproven", "validator_fingerprint": None}
    staged_bytes = json.dumps(staged_core, sort_keys=True, ensure_ascii=True,
                              separators=(",", ":")).encode("ascii")
    tampered = [
        dataclasses.replace(source, core_bytes=staged_bytes),
        dataclasses.replace(source, snapshot_id="sha256:" + "f" * 64),
        dataclasses.replace(source, row_map_bytes=source.row_map_bytes[:-1] + b"x"),
        dataclasses.replace(
            source, membership_bytes=source.membership_bytes[:-1] + b"x"),
        catalog.Catalog(snapshot_id=ctx["final_id"], core_bytes=b"{}",
                        row_map_bytes=b"{}", revisions=(), dependencies=(),
                        blocks=(), rows=(), catalog_id="sha256:" + "f" * 64),
        dict(snapshot_id=ctx["final_id"]),
    ]
    # A materialized row whose canonical scope disagrees with the
    # verified membership entry scope is refused at the shared
    # boundary before any scoring.
    row = source.rows[0]
    scope_obj = dict(json.loads(row.scope_bytes))
    scope_obj["corpus"] = "other"
    wrong_scope = json.dumps(scope_obj, sort_keys=True, ensure_ascii=True,
                             separators=(",", ":")).encode("ascii")
    rows = tuple(dataclasses.replace(r, scope_bytes=wrong_scope)
                 if i == 0 else r for i, r in enumerate(source.rows))
    tampered.append(dataclasses.replace(source, rows=rows))
    for candidate in tampered:
        with pytest.raises(dense.DenseSearchError):
            dense.search_enriched(candidate, query, grants=GRANTS_OK, **identity)
        with pytest.raises(lexical.LexicalSearchError):
            lexical.search_enriched(candidate, token, grants=GRANTS_OK)
        with pytest.raises(hybrid.HybridSearchError):
            hybrid.search_enriched(candidate, token, query, grants=GRANTS_OK,
                                   **identity)
    # The untouched catalog still ranks after the tampered refusals.
    assert _dense(ctx, source).returned == 2


def test_raw_entries_refuse_the_enriched_directory(published):
    """The cross-family boundary: the raw family entries over the
    actual published enriched directory refuse content-free, and the
    public raw signatures and their caller paths stay exact."""
    ctx, source = published, published["source"]
    d, root, final_id = ctx["d"], ctx["root"], ctx["final_id"]
    query = _unit(0)
    token, _ = _exclusive_token(source)
    identity = _identity(ctx)
    with pytest.raises(catalog.CatalogError):
        catalog.load_catalog(d["store"], d["derived"], root, final_id)
    with pytest.raises(dense.DenseSearchError):
        dense.search(d["store"], d["derived"], root, final_id, query,
                     grants=GRANTS_OK, **identity)
    with pytest.raises(lexical.LexicalSearchError):
        lexical.search(d["store"], d["derived"], root, final_id, token,
                       grants=GRANTS_OK)
    with pytest.raises(hybrid.HybridSearchError):
        hybrid.search(d["store"], d["derived"], root, final_id, token, query,
                      grants=GRANTS_OK, **identity)


def test_narrowed_genuine_scope_yields_no_ranking(published):
    """A narrowed genuine scope yields zero eligible everywhere in all
    modalities, and the matching restriction set leaves the dense
    ranking byte-equal."""
    ctx, source = published, published["source"]
    token, _ = _exclusive_token(source)
    query = _unit(0)
    identity = _identity(ctx)
    narrowed = p.Restrictions(schema_version=1, corpora=("ctx",), versions=("2",))
    dr = dense.search_enriched(source, query, grants=GRANTS_OK, restrictions=narrowed,
                               **identity)
    assert dr.hits == ()
    assert (dr.eligible, dr.selected, dr.returned) == (0, 0, 0)
    assert dr.allowed_partition_counts == ()
    lr = lexical.search_enriched(source, token, grants=GRANTS_OK,
                                 restrictions=narrowed)
    assert lr.hits == ()
    assert (lr.eligible, lr.matching, lr.selected, lr.returned) == (0, 0, 0, 0)
    assert lr.partitions == ()
    hr = hybrid.search_enriched(source, token, query, grants=GRANTS_OK,
                                restrictions=narrowed, **identity)
    assert hr.fusion.hits == ()
    assert hr.dense.eligible == 0 and hr.lexical.eligible == 0
    # The matching restriction set leaves the dense ranking exact.
    matching = p.Restrictions(schema_version=1, corpora=("ctx",), versions=("1",))
    assert dense.search_enriched(source, query, grants=GRANTS_OK,
                                 restrictions=matching, **identity) == _dense(ctx, source)
