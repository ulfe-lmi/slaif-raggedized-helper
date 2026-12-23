"""Bounded public search response projection over the normal retained
rerank composition (PAR-014-SEARCH-RESPONSE-PROJECTION-A).

The bounded public-search data projection
(``private_online_search_result.project_search_response``) is a private
transport-neutral read-only seam over the normal caller surface
(``raw_snapshot_query.RetainedRerankCompositionResult``) and the
released original outcome of the reviewed ranked-original projection:

- the executed stage over the real retained synthetic query projects
  the outward 16.2 public response: the trusted request identity, the
  retained snapshot, the successful status, the contextual hybrid
  reranked mode and the bounded observed worker timings, with each
  public hit carrying the chunk/document/revision/title, the literal
  original excerpt bytes and the exact anchored source spans copied
  only from the actually admitted excerpt records, and the measured
  modality, fused and reranker scores copied from the validated typed
  rows under the exact identity joins - the measured modality values
  proven separate from their rank and the fused score;
- the explicitly authorized RRF-only stage projects the fixed labeled
  degraded mode with the authorized fixed reason, the measured
  applicable modality and fused values preserved, and the honest
  missing reranker score and worker timings absent, never zero;
- the genuine no-hit shape is the successful response with the empty
  hit list for the distinct empty successful interaction;
- a foreign result or group, a mismatched source or snapshot
  binding, an unsupported fusion state, a foreign ordinal or
  partition retained row, a rank-mismatched or non-finite typed
  row, a malformed typed excerpt offset or bytes and every upstream
  refusal or insufficiency carry explicit safe typed outcomes before
  any public value is emitted; the absence of a modality row stays
  an explicit absence, distinguishable from a measured zero.

The fixture reuses the existing locked synthetic setup directly: the
real retained rerank query over the real private socket FAKE worker
and the actual original store of the reviewed titled dual world and
the bounded lower-span two-source witness, with the shared native
resident encoder session, the cached synthetic CPU fixture and the
short local AF_UNIX scratch; the actual pin and encoder are closed on
every exit path of each focused test.  All synthetic and offline: no
representative measurement, deployed service, GPU, precision or
installed-service qualification is established.  Bounded pytest in
owned scratch: wall 120s, CPU 60s, address space 1 GiB, one thread.
Baseline NOT_RUN. DHA NONE.
"""
import sys
import time
from dataclasses import fields, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_rerank_candidate_projection as projection_test  # noqa: E402
from test_private_ranked_originals import (  # noqa: E402
    DEADLINE_MS,
    DOC,
    END_LEASE,
    _assert_oracle,
    _excerpt_authority,
    _excerpt_provider,
    _transport,
    retained,  # noqa: F401
    short_retained,  # noqa: F401
    short_titled_dual,  # noqa: F401
    titled_dual,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    config,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_search_result as sor,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_ranked_originals as projo,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_query as q,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_result_ordering as ordering,
)


def _identity(hit):
    """The exact retained identity join key: ordinal, partition,
    chunk, revision, representation and scope bytes.  The internal
    row IDs stay internal join fields only, out of the outward
    payload."""
    return (hit.ordinal, hit.partition_id, hit.chunk_id,
            hit.revision_id, hit.representation_id, hit.scope_bytes)


def _rows_by_identity(result, attr):
    return {_identity(row): row
            for row in getattr(result.query.hybrid, attr).hits}


def test_executed_stage_projects_the_16_2_public_response(
        short_retained, tmp_path):  # noqa: B950, F811
    with _transport(short_retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        provider = projection_test._provider(
            [projection_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2, composition=composition)
        stage = result.stage
        assert type(stage) is ordering.OrderedRerankResult
        assert stage.kind == ordering.KIND_RERANKED
        kernel_hits = result.query.hybrid.fusion.hits
        # The controlled two-row tie: the executed stage scores fully
        # reverse the fused order.
        assert [(hit.ordinal, hit.rank) for hit in kernel_hits] == [
            (0, 1), (1, 2)]
        assert [(row.hit.ordinal, row.rerank_score)
                for row in stage.hits] == [(1, 0.5), (0, 0.25)]
        assert all(h.score == 1.0 / 61 for h in kernel_hits)
        held_rows = projection_test._held_by_ordinal(held)
        auth_c = _excerpt_authority(held_rows[1])
        auth_a = _excerpt_authority(held_rows[0])
        key_c = (auth_c.document_id, auth_c.revision_id,
                 auth_c.scope_sha256)
        key_a = (auth_a.document_id, auth_a.revision_id,
                 auth_a.scope_sha256)
        ep = _excerpt_provider({key_c: auth_c, key_a: auth_a})
        projected = projo.project_ranked_originals(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=2, end=time.monotonic() + END_LEASE)
        assert type(projected) is projo.RankedOriginalGroup
        assert (projected.kind, projected.stage_kind,
                projected.reason) == (
            projo.KIND_GROUP, ordering.KIND_RERANKED, None)
        assert projected.hits[0] is kernel_hits[1]
        assert projected.hits[1] is kernel_hits[0]
        response = sor.project_search_response("req-1", result, projected)
        assert type(response) is sor.SearchResponse
        assert (response.kind, response.request_id, response.snapshot_id,
                response.status, response.retrieval_mode, response.degraded,
                response.degradation_reason) == (
            sor.KIND_RESPONSE, "req-1", final1, sor.STATUS_SUCCESS,
            sor.MODE_RERANKED, False, None)
        # The outward projection includes only the 16.2 named fields.
        assert {f.name for f in fields(sor.SearchResponse)} == {
            "kind", "request_id", "snapshot_id", "status",
            "retrieval_mode", "degraded", "degradation_reason",
            "rerank_queue_seconds", "rerank_compute_seconds", "hits"}
        assert {f.name for f in fields(sor.SearchHit)} == {
            "chunk_id", "document_id", "document_revision", "title",
            "excerpt", "source_spans", "dense_score", "lexical_score",
            "fused_score", "rerank_score"}
        # Bounded stage timings: the observed worker values, and no
        # other stage timing is emitted.
        assert (response.rerank_queue_seconds,
                response.rerank_compute_seconds) == (
            stage.queue_seconds, stage.compute_seconds)
        assert response.rerank_queue_seconds >= 0.0
        assert response.rerank_compute_seconds >= 0.0
        # Stage order is preserved: the reversed top hit first.
        assert len(response.hits) == 2
        dense_rows = _rows_by_identity(result, "dense")
        lexical_rows = _rows_by_identity(result, "lexical")
        for index, (hit, group, pub) in enumerate(
                zip(projected.hits, projected.groups, response.hits)):
            doc_key = "c" if index == 0 else "a"
            _assert_oracle(d, hit, group, doc_key)
            # Chunk/document/revision/title copied from the actually
            # admitted excerpt records.
            assert (pub.chunk_id, pub.document_id, pub.document_revision,
                    pub.title) == (
                group[0].chunk_id, group[0].document_id,
                group[0].revision_id, group[0].title)
            assert pub.title in ("Sigma Original", "Alpha Original")
            # The exact original span bytes and anchored spans in
            # original fragment order.
            assert pub.excerpt == b"".join(
                e.excerpt_bytes for e in group)
            assert pub.source_spans == tuple(
                sor.SearchSourceSpan(e.block_id, e.start, e.end,
                                     e.anchor)
                for e in group)
            # Score provenance under the exact identity joins: the
            # measured modality values from the validated typed rows,
            # the validated fused score and the observed rerank score.
            dense_row = dense_rows.get(_identity(hit))
            lexical_row = lexical_rows.get(_identity(hit))
            assert (pub.dense_score, pub.lexical_score) == (
                dense_row.score if dense_row is not None else None,
                lexical_row.score if lexical_row is not None else None)
            assert pub.fused_score == hit.score == 1.0 / 61
            # In this world each fused hit appears in exactly one
            # modality; the other stage's score stays an explicit
            # absence, never zero.
            assert (hit.dense_rank is None) == (dense_row is None)
            assert (hit.lexical_rank is None) == (lexical_row is None)
            assert (dense_row is None) != (lexical_row is None)
            row = dense_row if dense_row is not None else lexical_row
            measured = (pub.dense_score if dense_row is not None
                        else pub.lexical_score)
            assert measured == row.score
            assert measured > 0.0
            # The measured modality value is separate from its rank
            # and from the fused score.
            assert measured != float(row.rank)
            assert measured != pub.fused_score
            assert pub.rerank_score == (0.5 if index == 0 else 0.25)
        assert owner.check() == held
        assert not reached


def test_titled_world_releases_the_reversed_top_hit(retained, tmp_path):  # noqa: B950, F811
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        provider = projection_test._provider(
            [projection_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2, composition=composition)
        stage = result.stage
        assert type(stage) is ordering.OrderedRerankResult
        kernel_hits = result.query.hybrid.fusion.hits
        assert [(row.hit.ordinal, row.rerank_score)
                for row in stage.hits] == [(1, 0.5), (0, 0.25)]
        held_rows = projection_test._held_by_ordinal(held)
        auth_c = _excerpt_authority(held_rows[1])
        key_c = (auth_c.document_id, auth_c.revision_id,
                 auth_c.scope_sha256)
        ep = _excerpt_provider({key_c: auth_c})
        projected = projo.project_ranked_originals(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=1, end=time.monotonic() + END_LEASE)
        assert type(projected) is projo.RankedOriginalGroup
        assert projected.hits[0] is kernel_hits[1]
        # The released group projects twelve anchored spans over the
        # retained titled world.
        group = projected.groups[0]
        assert len(group) == 12
        _assert_oracle(d, kernel_hits[1], group, "c")
        response = sor.project_search_response("req-1", result, projected)
        assert type(response) is sor.SearchResponse
        assert response.snapshot_id == final1
        assert (response.retrieval_mode, response.degraded,
                response.degradation_reason) == (
            sor.MODE_RERANKED, False, None)
        assert len(response.hits) == 1
        pub = response.hits[0]
        assert (pub.document_id, pub.title) == ("c", "Sigma Original")
        assert len(pub.source_spans) == 12
        assert pub.excerpt == b"".join(e.excerpt_bytes for e in group)
        assert pub.source_spans == tuple(
            sor.SearchSourceSpan(e.block_id, e.start, e.end, e.anchor)
            for e in group)
        # Every public span is the exact block text slice at the
        # admitted character offsets.
        blocks_by_id = {b.block_id: b for b in d["journeys"]["c"]["blocks"]}
        for span in pub.source_spans:
            block = blocks_by_id[span.block_id]
            assert block.text[span.start:span.end].encode("utf-8") in (
                e.excerpt_bytes for e in group)
        assert pub.rerank_score == 0.5
        assert pub.fused_score == 1.0 / 61
        assert owner.check() == held
        assert not reached


def test_authorized_rrf_only_projects_fixed_mode_without_rerank_values(
        retained, tmp_path):  # noqa: B950, F811
    policy = config.DegradationPolicy(
        enabled=True, allow=[config.DegradationStep(name="rrf-only")])
    with _transport(retained, tmp_path, policy=policy,
                    collaborator_flags={"worker_crash": True}) as (
        d, root, encoder, identity, final1, first, owner, held,
        reached, collaborator, transport, client, composition):
        provider = projection_test._provider(
            [projection_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2, composition=composition)
        stage = result.stage
        assert type(stage) is ordering.RrfOnlyResult
        assert (stage.kind, stage.reason) == (
            ordering.KIND_RRF_ONLY, "reranker unavailable")
        kernel_hits = result.query.hybrid.fusion.hits
        assert stage.hits == kernel_hits
        held_rows = projection_test._held_by_ordinal(held)
        auth_a = _excerpt_authority(held_rows[0])
        key_a = (auth_a.document_id, auth_a.revision_id,
                 auth_a.scope_sha256)
        ep = _excerpt_provider({key_a: auth_a})
        projected = projo.project_ranked_originals(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=1, end=time.monotonic() + END_LEASE)
        assert type(projected) is projo.RankedOriginalGroup
        assert (projected.stage_kind, projected.reason) == (
            ordering.KIND_RRF_ONLY, "reranker unavailable")
        assert projected.hits[0] is kernel_hits[0]
        response = sor.project_search_response("req-1", result, projected)
        assert type(response) is sor.SearchResponse
        # The fixed labeled degraded mode with the authorized fixed
        # reason; no reranker score and no worker timings.
        assert (response.retrieval_mode, response.degraded,
                response.degradation_reason) == (
            sor.MODE_RRF_ONLY, True, "reranker unavailable")
        assert (response.rerank_queue_seconds,
                response.rerank_compute_seconds) == (None, None)
        assert len(response.hits) == 1
        pub = response.hits[0]
        group = projected.groups[0]
        _assert_oracle(d, kernel_hits[0], group, "a")
        assert (pub.document_id, pub.title) == ("a", "Alpha Original")
        assert pub.excerpt == b"".join(e.excerpt_bytes for e in group)
        # The honest missing reranker score under the authorized
        # degradation, with the measured applicable values preserved.
        assert pub.rerank_score is None
        assert pub.fused_score == 1.0 / 61
        hit = kernel_hits[0]
        dense_row = _rows_by_identity(result, "dense").get(_identity(hit))
        lexical_row = _rows_by_identity(result, "lexical").get(_identity(hit))
        assert (pub.dense_score, pub.lexical_score) == (
            dense_row.score if dense_row is not None else None,
            lexical_row.score if lexical_row is not None else None)
        row = dense_row if dense_row is not None else lexical_row
        measured = (pub.dense_score if dense_row is not None
                    else pub.lexical_score)
        assert measured == row.score > 0.0
        assert owner.check() == held
        assert not reached


def test_no_hit_shape_and_explicit_safe_outcomes(retained, tmp_path):  # noqa: B950, F811
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        provider = projection_test._provider(
            [projection_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2, composition=composition)
        assert result.stage is not None
        kernel_hits = result.query.hybrid.fusion.hits
        assert len(kernel_hits) == 2
        held_rows = projection_test._held_by_ordinal(held)
        auth_c = _excerpt_authority(held_rows[1])
        key_c = (auth_c.document_id, auth_c.revision_id,
                 auth_c.scope_sha256)
        ep = _excerpt_provider({key_c: auth_c})
        projected = projo.project_ranked_originals(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=1, end=time.monotonic() + END_LEASE)
        assert type(projected) is projo.RankedOriginalGroup
        top = kernel_hits[1]
        assert projected.hits[0] is top

        # The genuine no-hit shape: the current authorization
        # restricts every row of the held snapshot, so the distinct
        # empty successful query projects the successful empty hit
        # list, not an error.
        restrictions = p.Restrictions(schema_version=1, corpora=(),
                                      versions=())
        empty_provider = projection_test._provider(
            [projection_test._authority(restrictions=restrictions)])
        empty_result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            empty_provider, dense_k=1, lexical_k=1,
            deadline_ms=DEADLINE_MS, pair_cap=2, composition=composition)
        assert empty_result.stage is None
        assert empty_result.query.hybrid.fusion.hits == ()
        eep = _excerpt_provider({})
        eprojected = projo.project_ranked_originals(
            empty_result, d["store"], d["derived"], str(root), owner, eep,
            count=1, end=time.monotonic() + END_LEASE)
        assert type(eprojected) is projo.RankedOriginalEmpty
        empty_response = sor.project_search_response(
            "req-1", empty_result, eprojected)
        assert type(empty_response) is sor.SearchResponse
        assert empty_response.hits == ()
        assert (empty_response.status, empty_response.retrieval_mode,
                empty_response.degraded,
                empty_response.degradation_reason) == (
            sor.STATUS_SUCCESS, sor.MODE_EMPTY, False, None)
        assert (empty_response.rerank_queue_seconds,
                empty_response.rerank_compute_seconds) == (None, None)
        assert (empty_response.request_id,
                empty_response.snapshot_id) == ("req-1", final1)
        assert eep.calls == []

        # A foreign released group over the empty interaction refuses
        # before any public value.
        foreign = sor.project_search_response(
            "req-1", empty_result,
            projo.RankedOriginalGroup(projo.KIND_GROUP,
                                      ordering.KIND_RERANKED, None, (), ()))
        assert type(foreign) is sor.SearchRefused
        assert foreign.reason == sor.REASON_RELEASED
        # A nonempty fusion without a stage is an inconsistent
        # retained state, not the distinct empty interaction.
        no_stage = sor.project_search_response(
            "req-1",
            q.RetainedRerankCompositionResult(result.query, None),
            projected)
        assert no_stage.reason == sor.REASON_STAGE

        # A foreign group hit object over the executed stage refuses
        # at the exact identity link.
        external = projo.RankedOriginalGroup(
            projo.KIND_GROUP, ordering.KIND_RERANKED, None,
            (kernel_hits[0],), projected.groups)
        external_out = sor.project_search_response("req-1", result, external)
        assert external_out.reason == sor.REASON_LINK
        # A released group labeled for the other stage refuses.
        wrong_stage = projo.RankedOriginalGroup(
            projo.KIND_GROUP, ordering.KIND_RRF_ONLY, "reranker unavailable",
            projected.hits, projected.groups)
        assert (sor.project_search_response("req-1", result, wrong_stage)
                .reason == sor.REASON_LINK)
        # A mismatched source: the excerpt carries the other chunk
        # identity or the foreign snapshot binding.
        group0 = projected.groups[0]
        for bad in (replace(group0[0], chunk_id="sha256:" + "9" * 64),
                    replace(group0[0], snapshot_id="sha256:" + "z" * 64)):
            mismatched = projo.RankedOriginalGroup(
                projo.KIND_GROUP, ordering.KIND_RERANKED, None,
                projected.hits, ((bad, *group0[1:]),))
            assert (sor.project_search_response("req-1", result,
                                                mismatched).reason
                    == sor.REASON_SOURCE)
        # A malformed typed excerpt offset or a non-bytes excerpt
        # refuses at the source binding, not with a raw exception.
        for bad in (replace(group0[0], start="x"),
                    replace(group0[0], excerpt_bytes="not-bytes")):
            malformed = projo.RankedOriginalGroup(
                projo.KIND_GROUP, ordering.KIND_RERANKED, None,
                projected.hits, ((bad, *group0[1:]),))
            assert (sor.project_search_response("req-1", result,
                                                malformed).reason
                    == sor.REASON_SOURCE)

        # The fused component rank is the exact proof that the
        # underlying modality contributed: the admitted projection
        # emits the measured value for the contributing modality and
        # the explicit absence - never zero - for the other.
        dense_rows = result.query.hybrid.dense.hits
        lexical_rows = result.query.hybrid.lexical.hits
        dense_key = _identity(top)
        if any(_identity(r) == dense_key for r in dense_rows):
            present, absent = "dense", "lexical"
            present_rows = dense_rows
            present_row = next(r for r in dense_rows
                               if _identity(r) == dense_key)
        else:
            present, absent = "lexical", "dense"
            present_rows = lexical_rows
            present_row = next(r for r in lexical_rows
                               if _identity(r) == dense_key)
        absent_rows = lexical_rows if present == "dense" else dense_rows
        other_row = next(r for r in absent_rows
                         if _identity(r) != dense_key)

        def hybrid_without(modality, rows):
            mod = getattr(result.query.hybrid, modality)
            return replace(result.query.hybrid, **{modality:
                                                   replace(mod, hits=rows)})

        def composition_with(hybrid_result):
            return q.RetainedRerankCompositionResult(
                replace(result.query, hybrid=hybrid_result), result.stage)

        base = sor.project_search_response("req-1", result, projected)
        assert type(base) is sor.SearchResponse
        assert (getattr(base.hits[0], present + "_score")
                == present_row.score > 0.0)
        assert getattr(base.hits[0], absent + "_score") is None
        # Only the exact supported fusion state - COMPLETE for both
        # modalities and a non-degraded fusion - is admitted before
        # any rank-to-score join is validated.
        fusion = result.query.hybrid.fusion
        for bad_fusion in (replace(fusion, dense_status="PARTIAL"),
                           replace(fusion, lexical_status="PARTIAL"),
                           replace(fusion, degraded=True)):
            assert (sor.project_search_response(
                "req-1", composition_with(
                    replace(result.query.hybrid, fusion=bad_fusion)),
                projected).reason == sor.REASON_QUERY)
        # A non-None component rank proves the modality contributed;
        # the missing row under that identity is a fixed score refusal.
        missing = sor.project_search_response(
            "req-1",
            composition_with(hybrid_without(
                present,
                tuple(r for r in present_rows
                      if _identity(r) != dense_key))),
            projected)
        assert missing.reason == sor.REASON_SCORE
        # A row under the exact identity for the None expected rank
        # also refuses.
        foreign_row = replace(other_row, ordinal=top.ordinal,
                              partition_id=top.partition_id,
                              chunk_id=top.chunk_id,
                              revision_id=top.revision_id,
                              representation_id=top.representation_id,
                              scope_bytes=top.scope_bytes)
        foreign_out = sor.project_search_response(
            "req-1",
            composition_with(hybrid_without(absent, (foreign_row,))),
            projected)
        assert foreign_out.reason == sor.REASON_SCORE
        # A measured zero stays a measured zero, never an absence.
        zero = sor.project_search_response(
            "req-1",
            composition_with(hybrid_without(
                present, (replace(present_row, score=0.0),))),
            projected)
        assert type(zero) is sor.SearchResponse
        assert getattr(zero.hits[0], present + "_score") == 0.0
        assert getattr(zero.hits[0], present + "_score") is not None
        # A non-finite row score or a rank that disagrees with the
        # fused hit's component rank refuses.
        nan = sor.project_search_response(
            "req-1",
            composition_with(hybrid_without(
                present, (replace(present_row, score=float("nan")),))),
            projected)
        assert nan.reason == sor.REASON_SCORE
        rank_mismatch = sor.project_search_response(
            "req-1",
            composition_with(hybrid_without(
                present, (replace(present_row, rank=present_row.rank + 1),))),
            projected)
        assert rank_mismatch.reason == sor.REASON_SCORE
        # The score join is the exact retained identity including the
        # internal row IDs: a row under a different ordinal or
        # partition is a foreign retained row and refuses even when
        # its other fields match.
        for foreign_row_key in (
                replace(present_row, ordinal=present_row.ordinal + 1),
                replace(present_row, partition_id="0" * 64)):
            foreign_key_out = sor.project_search_response(
                "req-1",
                composition_with(
                    hybrid_without(present, (foreign_row_key,))),
                projected)
            assert foreign_key_out.reason == sor.REASON_SCORE

        # The trusted request identity shape is bounded.
        for bad_id in ("", "x" * 129, 123):
            assert (sor.project_search_response(bad_id, result, projected)
                    .reason == sor.REASON_REQUEST_ID)
        # An upstream refusal or insufficiency carries no released
        # public value.
        assert (sor.project_search_response(
            "req-1", result,
            projo.RankedOriginalRefused(
                projo.KIND_REFUSED, "binding refused")).reason
            == sor.REASON_RELEASED)
        assert (sor.project_search_response(
            "req-1", result,
            projo.RankedOriginalInsufficient(
                projo.KIND_INSUFFICIENT, "ceiling exceeded")).reason
            == sor.REASON_RELEASED)
        assert owner.check() == held
        assert not reached
