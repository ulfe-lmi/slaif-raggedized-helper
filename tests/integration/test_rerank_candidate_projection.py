"""Bounded private rerank candidate projection over the retained fused query
(PAR-012-RETAINED-CANDIDATE-PROJECTION-A).

The fixed private projection entry
(``raw_snapshot_query.search_retained_enriched_projection_data``) runs the
same retained enriched pinned query as the normal entry - the actual
resident CPU session encoding, the same bounded search and fusion, and the
same exact policy observations - and assembles the bounded rerank
candidates after the existing fused citation checks and before the final
held pin and fresh release policy checks:

- the genuine positive is the controlled two-row tie of the existing
  accepted product over the actual staged retained enriched snapshot:
  the dense and lexical modalities return distinct rows at the same
  stage rank, both fused scores are exactly 1/61, the existing fused
  ranks and rank origin are preserved, each projected candidate carries
  the exact rendered passage and the exact canonical chunk, source and
  scope bytes of its held bound row, an independent test oracle over the
  same two tied entries in both insertion orders agrees with the live
  canonical order, and a repeated normal call returns the identical
  versioned projection identity;
- the held bound rows are the correspondence authority: one controlled
  mismatched materialized catalog record with a recalculated catalog
  digest refuses content-free before the private projection is released,
  with the held pin intact, and the good counterpart from the same real
  pinned materialization serves both the ordinary result and the
  projection on the same fixtures;
- the final held pin and fresh current policy guard release of the
  private result: a changed current policy at the release boundary and a
  lost held identity observed by the final full revalidation both refuse
  with the existing content-free error, the held pin and the durable
  evidence unchanged;
- the configured pair cap bounds the candidate copy and the projection
  work while the ordinary fused result keeps its full order, and the cap
  boundary is refused before any effect.

The shared native resident encoder session and the bound enriched
builder helpers are reused unchanged from the ordinary retained
query suite (test_enriched_snapshot_query_composition), and the
actual pin and encoder are closed on every exit path of each
focused test.

All synthetic and offline: the owned loopback session over the controlled
synthetic worker and the cached synthetic CPU fixture are the only
execution; the resident session loads no model package or weights, and no
representative measurement, deployed service, GPU, precision or
installed-service qualification is established.  Bounded pytest in owned
scratch: wall 120s, CPU 60s, address space 1 GiB, one thread.
RERANK-01 NOT_RUN. DHA NONE.
"""

from dataclasses import replace
import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
)
from test_enriched_snapshot_file_builder_composition import (  # noqa: E402
    _ids,
    _third_original,
)
from test_enriched_snapshot_query_composition import (  # noqa: E402
    _acquire,
    _authority,
    _bound_builder,
    _provider,
    _session,
)
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    final_id_of,
    publish,
    select,
)
from test_enriched_snapshot_source_rows_composition import (  # noqa: E402
    _durable_evidence,
    _forbidden_session,
)
from test_enriched_verified_partition_composition import (  # noqa: E402
    _durable,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    _counts,
    dual,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_query as q,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_candidate_projection as projection,
)

DOC = "document"
EPOCH = "1" * 64
EPOCH_OTHER = "2" * 64


def _held_by_ordinal(held):
    held_by_ordinal = {}
    for part in held.data.partitions:
        for declaration, bound in zip(part.rows, part.bound_rows):
            held_by_ordinal[declaration.ordinal] = bound
    return held_by_ordinal


def _order_key(candidate):
    """The independent test oracle for the existing fused total order."""
    return (
        -candidate.fused_score,
        candidate.chunk_id,
        candidate.revision_id,
        candidate.representation_id,
    )


def _expected_projection_id(proj):
    """Independently recompute the versioned digest from the values."""
    identity = {
        "kind": projection.PROJECTION_KIND,
        "version": projection.PROJECTION_VERSION,
        "question_sha256": proj.question_sha256,
        "snapshot_id": proj.snapshot_id,
        "generation": proj.generation,
        "catalog_id": proj.catalog_id,
        "query_id": proj.query_id,
        "policy_epoch": proj.policy_epoch,
        "authority_sha256": proj.authority_sha256,
        "pair_cap": proj.pair_cap,
        "candidates": [
            {
                "ordinal": c.ordinal,
                "partition_id": c.partition_id,
                "chunk_id": c.chunk_id,
                "revision_id": c.revision_id,
                "representation_id": c.representation_id,
                "dense_rank": c.dense_rank,
                "lexical_rank": c.lexical_rank,
                "fused_rank": c.fused_rank,
                "fused_score": c.fused_score,
                "rendered_sha256": "sha256:" + hashlib.sha256(c.rendered_bytes).hexdigest(),
                "chunk_sha256": "sha256:" + hashlib.sha256(c.chunk_bytes).hexdigest(),
                "source_sha256": "sha256:" + hashlib.sha256(c.source_bytes).hexdigest(),
                "scope_sha256": "sha256:" + hashlib.sha256(c.scope_bytes).hexdigest(),
            }
            for c in proj.candidates
        ],
    }
    canonical = json.dumps(
        identity, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(canonical).hexdigest()


def _assert_durable_unchanged(d, pre_counts, pre_trees, pre_evidence):
    assert _counts(d) == pre_counts
    post_trees, _ = _durable(d)
    for root in (d["store_root"], d["handles"]["a"][2], d["handles"]["c"][2]):
        assert post_trees[str(root)] == pre_trees[str(root)]
    for h in (d["handles"]["a"], d["handles"]["c"]):
        assert _durable_evidence(h[2], h[1].plan_bytes, d["derived"]) == pre_evidence[h[2]]


def _setup(dual, tmp_path, monkeypatch):  # noqa: F811
    """One genuine final retained enriched publication under its
    generation-1 selection, held by an actual active pin."""
    d = dual
    rev_e, bundle_e_id = _third_original(d, tmp_path)
    reached = _forbidden_session(monkeypatch)
    root = tmp_path / "projection-root"
    root.mkdir(mode=0o700)
    encoder, identity = _session(d, tmp_path, monkeypatch)
    staged1 = _bound_builder(d, _ids(d, bundle_e_id), identity)
    final1 = final_id_of(staged1.core_bytes)
    publish(d, root, staged1.core_bytes, staged1.files)
    first = select(d, root, final1)
    assert first.pointer.generation == 1
    observation = [v2.POLICY]
    owner = pin.PinOwner()
    held = _acquire(d, root, owner, final1, 1, observation)
    assert owner.state == "ACTIVE"
    assert held.data == first.data
    return d, root, encoder, identity, final1, first, owner, held, reached


def test_retained_projection_serves_the_controlled_two_row_tie(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, encoder, identity, final1, first, owner, held, reached) = _setup(
        dual, tmp_path, monkeypatch
    )
    try:
        encodes = []
        original_encode = encoder.encode_query

        def counted_encode(text):
            value = original_encode(text)
            encodes.append((text, value.payload_sha256))
            return value

        monkeypatch.setattr(encoder, "encode_query", counted_encode)

        provider = _provider([_authority()])
        outcome = q.search_retained_enriched_projection_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC, provider,
            dense_k=1, lexical_k=1,
        )
        assert type(outcome) is q.RetainedEnrichedProjection
        # The shared execution: the same fixed boundary sequence and one
        # actual encoding for this question.
        assert provider.boundaries == [
            "before_encode",
            "before_encode",
            "before_retrieval",
            "before_return",
        ]
        assert encodes == [(DOC, outcome.query.query_payload_sha256)]
        query = outcome.query
        # The ordinary result is preserved on the same fixtures.
        assert (query.snapshot_id, query.generation) == (final1, 1)
        assert query.pointer_bytes == first.pointer.pointer_bytes
        assert query.question_sha256 == hashlib.sha256(DOC.encode()).hexdigest()
        assert query.query_execution_fingerprint == identity["execution"]
        assert query.authority_sha256 == q.lexical._authority_hash(GRANTS_OK, None)
        assert query.policy_epoch == EPOCH
        assert (
            query.execution_origin,
            query.authorization_status,
            query.qualification,
        ) == ("SUPPLIED_UNVERIFIED", "SUPPLIED_POLICY_PROVIDER_ONLY", "NOT_QUALIFIED")
        fusion = query.hybrid.fusion
        # The controlled two-row tie: distinct modalities at the same
        # stage rank, equal finite fused scores, existing fused ranks.
        assert (query.hybrid.dense.eligible, query.hybrid.lexical.eligible) == (2, 2)
        assert len(fusion.hits) == 2
        assert [(h.ordinal, h.dense_rank, h.lexical_rank, h.score, h.rank)
                for h in fusion.hits] == [
            (0, 1, None, 1.0 / 61, 1),
            (1, None, 1, 1.0 / 61, 2),
        ]
        held_rows = _held_by_ordinal(held)
        for hit in fusion.hits:
            bound = held_rows[hit.ordinal]
            assert hit.scope_bytes == bound.scope_bytes
            assert hit.original_chunk_bytes == bound.chunk_bytes
        # Each candidate keeps the existing identity, stage ranks, fused
        # rank and score, and the exact rendered passage and evidence of
        # the held bound row.
        proj = outcome.projection
        assert len(proj.candidates) == 2
        for cand, hit in zip(proj.candidates, fusion.hits):
            assert (cand.ordinal, cand.partition_id, cand.chunk_id, cand.revision_id,
                    cand.representation_id) == (
                hit.ordinal, hit.partition_id, hit.chunk_id, hit.revision_id,
                hit.representation_id,
            )
            assert (cand.dense_rank, cand.lexical_rank) == (hit.dense_rank, hit.lexical_rank)
            assert (cand.fused_rank, cand.fused_score) == (hit.rank, hit.score)
            bound = held_rows[cand.ordinal]
            assert cand.rendered_bytes == bound.rendered_text.encode("utf-8")
            assert cand.chunk_bytes == bound.chunk_bytes
            assert cand.source_bytes == bound.source_bytes
            assert cand.scope_bytes == bound.scope_bytes
        assert len({c.chunk_bytes for c in proj.candidates}) == 2
        assert 0 < proj.retained_bytes() <= projection.MAX_RETAINED_BYTES
        # The projection identity is bound to the held snapshot, the
        # retained generation, the catalog and the fused query.
        assert (proj.question, proj.question_sha256) == (
            DOC,
            query.question_sha256,
        )
        assert (proj.snapshot_id, proj.generation) == (final1, 1)
        assert proj.catalog_id == query.hybrid.catalog_id
        assert proj.query_id == fusion.query_id
        assert (proj.policy_epoch, proj.authority_sha256) == (
            EPOCH,
            query.authority_sha256,
        )
        assert proj.pair_cap == projection.DEFAULT_PAIR_CAP
        assert len(proj.projection_id) == 71 and proj.projection_id.startswith("sha256:")
        assert proj.projection_id == _expected_projection_id(proj)
        # The independent oracle over the same two tied entries in both
        # insertion orders agrees with the live canonical order.
        expected_a = sorted(proj.candidates, key=_order_key)
        expected_b = sorted(reversed(proj.candidates), key=_order_key)
        assert [c.chunk_id for c in expected_a] == [c.chunk_id for c in expected_b]
        assert [c.chunk_id for c in proj.candidates] == [c.chunk_id for c in expected_a]
        # A repeated normal call returns the identical versioned
        # projection identity over the same ordinary result.
        provider2 = _provider([_authority()])
        again = q.search_retained_enriched_projection_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC, provider2,
            dense_k=1, lexical_k=1,
        )
        assert again.projection.projection_id == proj.projection_id
        assert again.query.hybrid == query.hybrid
        assert encodes == [(DOC, outcome.query.query_payload_sha256)] * 2
        assert owner.check() == held
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_retained_projection_refuses_the_mismatched_catalog_record(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, encoder, identity, final1, first, owner, held, reached) = _setup(
        dual, tmp_path, monkeypatch
    )
    try:
        real_load = catalog.load_retained_enriched_catalog
        loaded = []

        def mismatched_load(*args, **kwargs):
            value = real_load(*args, **kwargs)
            loaded.append(value)
            rows = tuple(
                replace(row, rendered_bytes=b"controlled mismatch")
                if index == 0
                else row
                for index, row in enumerate(value.rows)
            )
            catalog_id = catalog._enriched_catalog_identity(
                value.snapshot_id, value.core_bytes, value.row_map_bytes,
                value.membership_bytes, value.revisions, value.dependencies,
                value.blocks, rows,
            )
            return replace(value, rows=rows, catalog_id=catalog_id)

        # The controlled mismatched catalog record with a recalculated
        # digest refuses before the private projection is released.
        with monkeypatch.context() as ctx:
            ctx.setattr(catalog, "load_retained_enriched_catalog", mismatched_load)
            provider = _provider([_authority()])
            with pytest.raises(q.PinnedQueryError) as refused:
                q.search_retained_enriched_projection_data(
                    d["store"], d["derived"], str(root), owner, encoder, DOC, provider,
                    dense_k=1, lexical_k=1,
                )
            assert str(refused.value) == "pinned query refused"
            assert len(loaded) == 1
            assert provider.boundaries == [
                "before_encode",
                "before_encode",
                "before_retrieval",
            ]
            assert owner.state == "ACTIVE"
        assert owner.check() == held
        # The good counterpart from the same real pinned materialization.
        real_source = catalog.load_retained_enriched_catalog(
            owner, d["store"], d["derived"], str(root)
        )
        provider2 = _provider([_authority()])
        good = q.search_retained_enriched_projection_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC, provider2,
            dense_k=1, lexical_k=1,
        )
        assert good.projection.catalog_id == real_source.catalog_id
        assert len(good.projection.candidates) == 2
        assert good.projection.projection_id == _expected_projection_id(good.projection)
        ordinary = q.search_retained_enriched_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            _provider([_authority()]), dense_k=1, lexical_k=1,
        )
        assert ordinary.hybrid.fusion.hits == good.query.hybrid.fusion.hits
        assert ordinary.question_sha256 == good.query.question_sha256
        assert owner.check() == held
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_retained_projection_release_guards_refuse_before_return(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, encoder, identity, final1, first, owner, held, reached) = _setup(
        dual, tmp_path, monkeypatch
    )
    pre_counts = _counts(d)
    pre_trees, pre_evidence = _durable(d)
    try:
        # A changed current policy before release refuses with the held
        # pin and the durable evidence unchanged.
        release_boundaries = []

        def release_provider(boundary, admission):
            release_boundaries.append(boundary)
            if boundary == "before_return":
                return _authority(EPOCH_OTHER)
            return _authority()

        with pytest.raises(q.PinnedQueryError) as refused:
            q.search_retained_enriched_projection_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                release_provider, dense_k=1, lexical_k=1,
            )
        assert str(refused.value) == "pinned query refused"
        assert release_boundaries == [
            "before_encode",
            "before_encode",
            "before_retrieval",
            "before_return",
        ]
        assert owner.state == "ACTIVE"
        assert owner.check() == held
        _assert_durable_unchanged(d, pre_counts, pre_trees, pre_evidence)
        # A lost held identity at the final boundary: the durable owner
        # journal record is swapped after the pre-retrieval pin check,
        # and the final full held revalidation refuses.
        journal_records = list((d["handles"]["a"][2] / "annotation_job_journals").iterdir())
        assert len(journal_records) == 1
        journal_record = journal_records[0]
        original_bytes = journal_record.read_bytes()
        flipped = original_bytes[:-1] + bytes([original_bytes[-1] ^ 1])
        late_checks = []
        real_check = owner.check

        def late_check(*args, **kwargs):
            value = real_check(*args, **kwargs)
            late_checks.append(1)
            if len(late_checks) == 6:
                journal_record.write_bytes(flipped)
            return value

        monkeypatch.setattr(owner, "check", late_check)
        provider = _provider([_authority()])
        try:
            with pytest.raises(q.PinnedQueryError) as refused:
                q.search_retained_enriched_projection_data(
                    d["store"], d["derived"], str(root), owner, encoder, DOC,
                    provider, dense_k=1, lexical_k=1,
                )
        finally:
            monkeypatch.undo()
            journal_record.write_bytes(original_bytes)
        assert str(refused.value) == "pinned query refused"
        assert late_checks == [1, 1, 1, 1, 1, 1]
        assert provider.boundaries == [
            "before_encode",
            "before_encode",
            "before_retrieval",
        ]
        assert owner.state == "ACTIVE"
        assert owner.check() == held
        owner.close()
        assert owner.state == "CLOSED"
        _assert_durable_unchanged(d, pre_counts, pre_trees, pre_evidence)
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_retained_projection_cap_bounds_candidate_copy(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, encoder, identity, final1, first, owner, held, reached) = _setup(
        dual, tmp_path, monkeypatch
    )
    try:
        encodes = []
        original_encode = encoder.encode_query

        def counted_encode(text):
            value = original_encode(text)
            encodes.append(text)
            return value

        monkeypatch.setattr(encoder, "encode_query", counted_encode)
        # The cap bounds the candidate copy and the projection work in
        # the existing fused order, while the ordinary fused result is
        # unchanged.
        provider = _provider([_authority()])
        capped = q.search_retained_enriched_projection_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC, provider,
            dense_k=1, lexical_k=1, pair_cap=1,
        )
        assert encodes == [DOC]
        assert capped.projection.pair_cap == 1
        assert len(capped.projection.candidates) == 1
        assert capped.projection.candidates[0].fused_rank == 1
        assert capped.projection.candidates[0].fused_score == 1.0 / 61
        assert len(capped.query.hybrid.fusion.hits) == 2
        assert (
            capped.query.execution_origin,
            capped.query.authorization_status,
            capped.query.qualification,
        ) == ("SUPPLIED_UNVERIFIED", "SUPPLIED_POLICY_PROVIDER_ONLY", "NOT_QUALIFIED")
        assert 0 < capped.projection.retained_bytes() <= projection.MAX_RETAINED_BYTES
        assert capped.projection.projection_id == _expected_projection_id(capped.projection)
        # The cap boundary is refused content-free before any effect.
        provider2 = _provider([_authority()])
        for bad in (0, 61, "1"):
            with pytest.raises(q.PinnedQueryError) as refused:
                q.search_retained_enriched_projection_data(
                    d["store"], d["derived"], str(root), owner, encoder, DOC,
                    provider2, dense_k=1, lexical_k=1, pair_cap=bad,
                )
            assert str(refused.value) == "pinned query refused"
        assert provider2.boundaries == []
        assert encodes == [DOC]
        assert owner.check() == held
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()
