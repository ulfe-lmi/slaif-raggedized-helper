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
- the staged outward 16.2 JSON over the validated projection keeps
  the explicit finite outward field set: the retrieval mode and the
  degradation contract at the top level, the observed worker values
  in milliseconds under the separate names in the bounded timings_ms
  object, the strict UTF-8 excerpt text with the exact code points
  and the real multibyte sequences on the wire, the ordered hits and
  anchored spans, every present score including a genuine zero and
  the absent scores as null, the distinct empty and the authorized
  RRF-only stage meanings, and the precise byte-ceiling behavior; a
  bounded malformed DTO, an unsupported stage, invalid UTF-8, a
  detached source field, a non-finite score, a non-finite derived
  timing or an oversized nominal input or nested collection receives
  one fixed content-free refusal before any response bytes are
  released, bounded before any exhaustive check or conversion.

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
import json
import sys
import time
from dataclasses import fields, replace
from pathlib import Path
from types import SimpleNamespace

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
    private_online_search_wire as swire,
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


def _stage_clock(monkeypatch, samples):
    """Supply only the retained query's stage samples and record each read."""
    remaining = iter(samples)
    observed = []

    def monotonic_ns():
        sample = next(remaining)
        observed.append(sample)
        return sample

    monkeypatch.setattr(q, "time", SimpleNamespace(
        monotonic=time.monotonic, monotonic_ns=monotonic_ns))
    return observed


def test_executed_stage_projects_the_16_2_public_response(
        short_retained, tmp_path, monkeypatch):  # noqa: B950, F811
    samples = (1_000_000, 1_999_999, 4_999_998)
    observed = _stage_clock(monkeypatch, samples)
    with _transport(short_retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        provider = projection_test._provider(
            [projection_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2,
            composition=replace(composition, request_id="req-1"))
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
            "rerank_queue_seconds", "rerank_compute_seconds", "hits",
            "retrieval_ms", "reranking_ms"}
        assert {f.name for f in fields(sor.SearchHit)} == {
            "chunk_id", "document_id", "document_revision", "title",
            "excerpt", "source_spans", "dense_score", "lexical_score",
            "fused_score", "rerank_score"}
        # Worker observations keep their original values.
        assert (response.rerank_queue_seconds,
                response.rerank_compute_seconds) == (
            stage.queue_seconds, stage.compute_seconds)
        assert response.rerank_queue_seconds >= 0.0
        assert response.rerank_compute_seconds >= 0.0
        timing = result.query_timing
        assert type(timing) is q.RetainedQueryTiming
        assert (timing.request_id, timing.snapshot_id) == ("req-1", final1)
        assert (timing.retrieval_ns, timing.reranking_ns) == (999_999, 2_999_999)
        assert observed == list(samples)
        assert (response.retrieval_ms, response.reranking_ms) == (0, 2)
        assert type(response.retrieval_ms) is type(response.reranking_ms) is int

        # Each foreign or malformed observation leaves the valid result
        # and both worker observations intact.
        invalid = (
            None,
            SimpleNamespace(request_id="req-1", snapshot_id=final1,
                            retrieval_ns=999_999, reranking_ns=2_999_999),
            replace(timing, request_id="other-request"),
            replace(timing, snapshot_id="sha256:" + "0" * 64),
            replace(timing, retrieval_ns=1.5),
            replace(timing, retrieval_ns=True),
            replace(timing, retrieval_ns=-1),
            replace(timing, retrieval_ns=None),
            replace(timing, reranking_ns=1.5),
            replace(timing, reranking_ns=False),
            replace(timing, reranking_ns=-1),
            replace(timing, reranking_ns=None),
            replace(timing, retrieval_ns=119_999_999_999, reranking_ns=2),
        )
        without_timings = replace(response, retrieval_ms=None, reranking_ms=None)
        for observation in invalid:
            changed = replace(result, query_timing=observation)
            assert sor.project_search_response("req-1", changed, projected) == without_timings

        exact = replace(timing, retrieval_ns=119_999_000_000, reranking_ns=1_000_000)
        changed = replace(result, query_timing=exact)
        assert sor.project_search_response("req-1", changed, projected) == replace(
            response, retrieval_ms=119_999, reranking_ms=1)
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


def _wire_response(mode=sor.MODE_RERANKED, degraded=False, reason=None,
                   queue=0.5, compute=0.125, hits=()):
    """One validated-projection-shaped DTO for the wire witness,
    over the fixed successful status and the exact fixed stage
    contract of its label."""
    return sor.SearchResponse(
        sor.KIND_RESPONSE, "req-1", "snapshot-1", sor.STATUS_SUCCESS,
        mode, degraded, reason, queue, compute, hits)


def _wire_hit(excerpt=None, dense=0.25, lexical=None,
              fused=1.0 / 61, rerank=0.5):
    """One anchored public hit DTO with the strict UTF-8 excerpt
    bytes and one ordered source span."""
    if excerpt is None:
        excerpt = "podaljšanje".encode("utf-8")
    return sor.SearchHit(
        "sha256:" + "a" * 64, "doc-1", "rev-1", "Title", excerpt,
        (sor.SearchSourceSpan("block-1", 0, len(excerpt), "urn:a#1"),),
        dense, lexical, fused, rerank)


def test_executed_stage_wire_stages_the_16_2_public_json(
        short_retained, tmp_path, monkeypatch):  # noqa: B950, F811
    _stage_clock(monkeypatch, (1_000_000, 1_999_999, 4_999_998))
    with _transport(short_retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        provider = projection_test._provider(
            [projection_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2,
            composition=replace(composition, request_id="req-1"))
        stage = result.stage
        assert type(stage) is ordering.OrderedRerankResult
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
        response = sor.project_search_response("req-1", result, projected)
        assert type(response) is sor.SearchResponse
        staged = swire.stage_search_response_wire(response, 1048576)
        assert type(staged) is swire.SearchWireStaged
        assert staged.kind == swire.KIND_STAGED
        assert type(staged.payload) is bytes and len(staged.payload) > 0
        document = json.loads(staged.payload.decode("utf-8"))
        # The explicit finite outward field set in its fixed order.
        assert list(document) == [
            "request_id", "snapshot_id", "status", "retrieval_mode",
            "degraded", "degradation_reason", "timings_ms", "hits"]
        assert list(document["timings_ms"]) == [
            "rerank_queue_ms", "rerank_compute_ms", "retrieval_ms", "reranking_ms"]
        for wire_hit in document["hits"]:
            assert set(wire_hit) == {
                "chunk_id", "document_id", "document_revision", "title",
                "excerpt", "source_spans", "dense_score",
                "lexical_score", "fused_score", "rerank_score"}
            for span in wire_hit["source_spans"]:
                assert set(span) == {"block_id", "start", "end", "anchor"}
        assert (document["request_id"], document["snapshot_id"],
                document["status"]) == ("req-1", final1,
                                        sor.STATUS_SUCCESS)
        # The fixed stage contract over the executed stage: the mode
        # and the degradation contract at the top level, and the
        # actual observed worker values in milliseconds under the
        # separate names.
        assert (document["retrieval_mode"], document["degraded"],
                document["degradation_reason"]) == (
            sor.MODE_RERANKED, False, None)
        assert document["timings_ms"]["rerank_queue_ms"] == (
            stage.queue_seconds * 1000.0)
        assert document["timings_ms"]["rerank_compute_ms"] == (
            stage.compute_seconds * 1000.0)
        assert document["timings_ms"]["retrieval_ms"] == 0
        assert document["timings_ms"]["reranking_ms"] == 2
        assert type(document["timings_ms"]["retrieval_ms"]) is int
        assert type(document["timings_ms"]["reranking_ms"]) is int
        # The ordered hits with the strict UTF-8 excerpt text, the
        # ordered anchored spans and the exact measured scores.
        assert len(document["hits"]) == 2
        dense_rows = _rows_by_identity(result, "dense")
        lexical_rows = _rows_by_identity(result, "lexical")
        for index, (hit, group, pub, wire_hit) in enumerate(
                zip(projected.hits, projected.groups, response.hits,
                    document["hits"])):
            assert (wire_hit["chunk_id"], wire_hit["document_id"],
                    wire_hit["document_revision"], wire_hit["title"]) == (
                pub.chunk_id, pub.document_id, pub.document_revision,
                pub.title)
            assert wire_hit["excerpt"] == pub.excerpt.decode("utf-8")
            assert wire_hit["source_spans"] == [
                {"block_id": span.block_id, "start": span.start,
                 "end": span.end, "anchor": span.anchor}
                for span in pub.source_spans]
            assert wire_hit["fused_score"] == hit.score == 1.0 / 61
            dense_row = dense_rows.get(_identity(hit))
            lexical_row = lexical_rows.get(_identity(hit))
            assert wire_hit["dense_score"] == (
                dense_row.score if dense_row is not None else None)
            assert wire_hit["lexical_score"] == (
                lexical_row.score if lexical_row is not None else None)
            # The explicit absence is null, never zero, and a
            # measured value is never absent.
            if dense_row is None:
                assert wire_hit["dense_score"] is None
            else:
                assert wire_hit["dense_score"] > 0.0
            assert (dense_row is None) != (lexical_row is None)
            assert wire_hit["rerank_score"] == (
                0.5 if index == 0 else 0.25)
        assert owner.check() == held
        assert not reached


def test_wire_stages_strict_utf8_codepoints_spans_and_scores():
    excerpt = ("podaljšam rezervacijo za različico 2 - "
               "世界語で回答 - 𐍈").encode("utf-8")
    staged = swire.stage_search_response_wire(
            _wire_response(hits=(_wire_hit(excerpt=excerpt, dense=0.0),)),
            65536)
    assert type(staged) is swire.SearchWireStaged
    document = json.loads(staged.payload.decode("utf-8"))
    wire_hit = document["hits"][0]
    # The strict UTF-8 text with the exact code points: real
    # multibyte sequences on the wire, never ASCII escapes.
    assert wire_hit["excerpt"] == excerpt.decode("utf-8")
    assert "podaljšam".encode("utf-8") in staged.payload
    assert "世界語".encode("utf-8") in staged.payload
    assert "𐍈".encode("utf-8") in staged.payload
    assert b"\\u" not in staged.payload
    # The ordered anchored span values.
    assert wire_hit["source_spans"] == [
        {"block_id": "block-1", "start": 0,
         "end": len(excerpt), "anchor": "urn:a#1"}]
    # A genuine zero is preserved as the measured value; the absent
    # score is the explicit null.
    assert wire_hit["dense_score"] == 0.0
    assert wire_hit["dense_score"] is not None
    assert wire_hit["lexical_score"] is None
    assert wire_hit["fused_score"] == 1.0 / 61
    assert wire_hit["rerank_score"] == 0.5
    # The executed stage mode at the top level, and the observed
    # worker values in milliseconds under the separate names.
    assert document["retrieval_mode"] == sor.MODE_RERANKED
    assert (document["timings_ms"]["rerank_queue_ms"],
            document["timings_ms"]["rerank_compute_ms"]) == (500.0, 125.0)


def test_wire_authorized_rrf_only_json(retained, tmp_path, monkeypatch):  # noqa: B950, F811
    _stage_clock(monkeypatch, (3_000_000, 8_999_999))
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
            pair_cap=2,
            composition=replace(composition, request_id="req-1"))
        stage = result.stage
        assert (stage.kind, stage.reason) == (
            ordering.KIND_RRF_ONLY, "reranker unavailable")
        kernel_hits = result.query.hybrid.fusion.hits
        held_rows = projection_test._held_by_ordinal(held)
        auth_a = _excerpt_authority(held_rows[0])
        key_a = (auth_a.document_id, auth_a.revision_id,
                 auth_a.scope_sha256)
        ep = _excerpt_provider({key_a: auth_a})
        projected = projo.project_ranked_originals(
            result, d["store"], d["derived"], str(root), owner, ep,
            count=1, end=time.monotonic() + END_LEASE)
        assert type(projected) is projo.RankedOriginalGroup
        response = sor.project_search_response("req-1", result, projected)
        assert type(response) is sor.SearchResponse
        staged = swire.stage_search_response_wire(response, 1048576)
        assert type(staged) is swire.SearchWireStaged
        document = json.loads(staged.payload.decode("utf-8"))
        # The fixed labeled degraded mode with the authorized fixed
        # reason and no rerank score or worker observations, at the
        # top level.
        assert (document["retrieval_mode"], document["degraded"],
                document["degradation_reason"]) == (
            sor.MODE_RRF_ONLY, True, "reranker unavailable")
        assert document["timings_ms"]["rerank_queue_ms"] is None
        assert document["timings_ms"]["rerank_compute_ms"] is None
        timing = result.query_timing
        assert timing == q.RetainedQueryTiming("req-1", final1, 5_999_999, None)
        assert document["timings_ms"]["retrieval_ms"] == 5
        assert document["timings_ms"]["reranking_ms"] is None
        wrong_stage = replace(result, query_timing=replace(timing, reranking_ns=0))
        assert sor.project_search_response("req-1", wrong_stage, projected) == replace(
            response, retrieval_ms=None)
        assert (document["request_id"], document["snapshot_id"],
                document["status"]) == ("req-1", final1,
                                        sor.STATUS_SUCCESS)
        assert len(document["hits"]) == 1
        wire_hit = document["hits"][0]
        group = projected.groups[0]
        assert wire_hit["excerpt"] == b"".join(
            e.excerpt_bytes for e in group).decode("utf-8")
        assert wire_hit["source_spans"] == [
            {"block_id": e.block_id, "start": e.start, "end": e.end,
             "anchor": e.anchor}
            for e in group]
        assert wire_hit["rerank_score"] is None
        assert wire_hit["fused_score"] == 1.0 / 61
        hit = kernel_hits[0]
        dense_row = _rows_by_identity(result, "dense").get(_identity(hit))
        lexical_row = _rows_by_identity(result, "lexical").get(
            _identity(hit))
        assert wire_hit["dense_score"] == (
            dense_row.score if dense_row is not None else None)
        assert wire_hit["lexical_score"] == (
            lexical_row.score if lexical_row is not None else None)
        assert owner.check() == held
        assert not reached


def test_wire_empty_response_json(retained, tmp_path, monkeypatch):  # noqa: B950, F811
    _stage_clock(monkeypatch, (4_000_000, 4_999_999))
    with _transport(retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        # The current authorization restricts every row of the held
        # snapshot: the distinct empty successful interaction.
        restrictions = p.Restrictions(schema_version=1, corpora=(),
                                      versions=())
        empty_provider = projection_test._provider(
            [projection_test._authority(restrictions=restrictions)])
        empty_result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            empty_provider, dense_k=1, lexical_k=1,
            deadline_ms=DEADLINE_MS, pair_cap=2,
            composition=replace(composition, request_id="req-1"))
        assert empty_result.stage is None
        eep = _excerpt_provider({})
        eprojected = projo.project_ranked_originals(
            empty_result, d["store"], d["derived"], str(root), owner, eep,
            count=1, end=time.monotonic() + END_LEASE)
        assert type(eprojected) is projo.RankedOriginalEmpty
        empty_response = sor.project_search_response(
            "req-1", empty_result, eprojected)
        assert type(empty_response) is sor.SearchResponse
        staged = swire.stage_search_response_wire(empty_response, 1048576)
        assert type(staged) is swire.SearchWireStaged
        document = json.loads(staged.payload.decode("utf-8"))
        # The distinct empty response keeps the successful no-hit
        # shape with its exact stage meaning.
        assert document["hits"] == []
        assert (document["request_id"], document["snapshot_id"],
                document["status"]) == ("req-1", final1,
                                        sor.STATUS_SUCCESS)
        assert (document["retrieval_mode"], document["degraded"],
                document["degradation_reason"]) == (
            sor.MODE_EMPTY, False, None)
        assert document["timings_ms"]["rerank_queue_ms"] is None
        assert document["timings_ms"]["rerank_compute_ms"] is None
        timing = empty_result.query_timing
        assert timing == q.RetainedQueryTiming("req-1", final1, 999_999, None)
        assert document["timings_ms"]["retrieval_ms"] == 0
        assert document["timings_ms"]["reranking_ms"] is None
        wrong_stage = replace(empty_result, query_timing=replace(timing, reranking_ns=0))
        assert sor.project_search_response("req-1", wrong_stage, eprojected) == replace(
            empty_response, retrieval_ms=None)
        assert eep.calls == []
        assert owner.check() == held
        assert not reached


def test_wire_byte_ceiling_is_exact_and_precise(
        short_retained, tmp_path, monkeypatch):  # noqa: B950, F811
    _stage_clock(monkeypatch, (0, 119_999_000_000, 120_000_000_000))
    with _transport(short_retained, tmp_path) as (
            d, root, encoder, identity, final1, first, owner, held,
            reached, collaborator, transport, client, composition):
        provider = projection_test._provider(
            [projection_test._authority()])
        result = q.search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
            pair_cap=2,
            composition=replace(composition, request_id="req-1"))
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
        response = sor.project_search_response("req-1", result, projected)
        assert type(response) is sor.SearchResponse
        staged = swire.stage_search_response_wire(response, 1048576)
        assert type(staged) is swire.SearchWireStaged
        assert (response.retrieval_ms, response.reranking_ms) == (119_999, 1)
        ceiling = len(staged.payload)
        # The precise byte-ceiling behavior: the ceiling-sized
        # document stages and one less byte refuses.
        exact = swire.stage_search_response_wire(response, ceiling)
        assert type(exact) is swire.SearchWireStaged
        assert exact.payload == staged.payload
        for too_small in (ceiling - 1, 128, 1):
            out = swire.stage_search_response_wire(response, too_small)
            assert type(out) is swire.SearchWireRefused
            assert out.kind == swire.KIND_REFUSED
            assert out.reason == swire.REASON_CEILING
        # The trusted positive transport byte ceiling is an int of
        # at least one; anything else refuses at the ceiling.
        for bad in (0, -1, True, 1.0, "1024", None):
            out = swire.stage_search_response_wire(response, bad)
            assert type(out) is swire.SearchWireRefused
            assert out.reason == swire.REASON_CEILING
        assert owner.check() == held
        assert not reached


def test_wire_query_stage_timing_bounds_and_shape():
    base = _wire_response(hits=(_wire_hit(),))
    rrf_only = _wire_response(
        mode=sor.MODE_RRF_ONLY, degraded=True, reason="reranker unavailable",
        queue=None, compute=None, hits=(_wire_hit(rerank=None),))
    empty = _wire_response(mode=sor.MODE_EMPTY, queue=None, compute=None)
    for response, durations in (
        (base, (None, None)),
        (base, (0, 0)),
        (base, (119_999, 1)),
        (rrf_only, (None, None)),
        (rrf_only, (120_000, None)),
        (empty, (None, None)),
        (empty, (0, None)),
    ):
        retrieval, reranking = durations
        staged = swire.stage_search_response_wire(
            replace(response, retrieval_ms=retrieval, reranking_ms=reranking), 65_536)
        assert type(staged) is swire.SearchWireStaged
        timings = json.loads(staged.payload)["timings_ms"]
        assert (timings["retrieval_ms"], timings["reranking_ms"]) == durations

    for response, retrieval, reranking in (
        (base, None, 0),
        (base, 0, None),
        (base, False, 0),
        (base, 0, True),
        (base, 0.0, 0),
        (base, 0, 1.5),
        (base, -1, 0),
        (base, 0, -1),
        (base, 120_001, 0),
        (base, 0, 120_001),
        (base, 119_999, 2),
        (base, 10**5000, 0),
        (rrf_only, 0, 0),
        (empty, 0, 0),
    ):
        staged = swire.stage_search_response_wire(
            replace(response, retrieval_ms=retrieval, reranking_ms=reranking), 65_536)
        assert type(staged) is swire.SearchWireRefused
        assert staged.reason == swire.REASON_STAGE


def test_wire_malformed_dto_refusals_are_fixed_and_safe(monkeypatch):
    ceiling = 65536
    base = _wire_response(hits=(_wire_hit(),))
    assert type(swire.stage_search_response_wire(base, ceiling)) \
        is swire.SearchWireStaged
    fixed = {
        swire.REASON_RESPONSE, swire.REASON_STAGE, swire.REASON_TEXT,
        swire.REASON_SOURCE, swire.REASON_SCORE, swire.REASON_CEILING}

    def refused(value, limit=ceiling):
        out = swire.stage_search_response_wire(value, limit)
        assert type(out) is swire.SearchWireRefused
        assert out.kind == swire.KIND_REFUSED
        assert out.reason in fixed
        return out.reason

    def hit_of(**changes):
        return replace(base, hits=(replace(base.hits[0], **changes),))

    # The malformed DTO.
    assert refused(object()) == swire.REASON_RESPONSE
    assert refused({"hits": ()}) == swire.REASON_RESPONSE
    assert refused(sor.SearchRefused(sor.KIND_REFUSED, "x")) \
        == swire.REASON_RESPONSE
    assert refused(replace(base, kind="X")) == swire.REASON_RESPONSE
    assert refused(replace(base, request_id="")) == swire.REASON_RESPONSE
    assert refused(replace(base, request_id="x" * 129)) \
        == swire.REASON_RESPONSE
    assert refused(replace(base, request_id=7)) == swire.REASON_RESPONSE
    assert refused(replace(base, snapshot_id="")) == swire.REASON_RESPONSE
    assert refused(replace(base, snapshot_id=3)) == swire.REASON_RESPONSE
    assert refused(replace(base, status="answered")) == swire.REASON_RESPONSE
    assert refused(replace(base, hits=list(base.hits))) \
        == swire.REASON_RESPONSE
    assert refused(replace(base, hits=(object(),))) == swire.REASON_RESPONSE
    for field in ("chunk_id", "document_id", "document_revision", "title"):
        assert refused(hit_of(**{field: ""})) == swire.REASON_RESPONSE
        assert refused(hit_of(**{field: 9})) == swire.REASON_RESPONSE
    assert refused(hit_of(excerpt="text")) == swire.REASON_RESPONSE
    assert refused(hit_of(excerpt=b"")) == swire.REASON_RESPONSE
    # The invalid UTF-8.
    assert refused(hit_of(excerpt=b"\xff\xfe")) == swire.REASON_TEXT
    assert refused(replace(base, request_id="a\ud800b")) \
        == swire.REASON_TEXT
    assert refused(hit_of(title="t\ud800i")) == swire.REASON_TEXT
    # The unsupported stage.
    assert refused(replace(base, retrieval_mode="hybrid")) \
        == swire.REASON_STAGE
    assert refused(replace(base, degraded=True)) == swire.REASON_STAGE
    assert refused(
        replace(base, degradation_reason="reranker unavailable")
    ) == swire.REASON_STAGE
    assert refused(replace(base, rerank_queue_seconds=None)) \
        == swire.REASON_STAGE
    assert refused(replace(base, rerank_compute_seconds=-1.0)) \
        == swire.REASON_STAGE
    assert refused(replace(base, rerank_queue_seconds=float("nan"))) \
        == swire.REASON_STAGE
    assert refused(replace(base, hits=())) == swire.REASON_STAGE
    rrf = replace(
        base, retrieval_mode=sor.MODE_RRF_ONLY, degraded=True,
        degradation_reason="reranker unavailable",
        rerank_queue_seconds=None, rerank_compute_seconds=None,
        hits=(replace(base.hits[0], rerank_score=None),))
    assert type(swire.stage_search_response_wire(rrf, ceiling)) \
        is swire.SearchWireStaged
    assert refused(replace(rrf, degraded=False)) == swire.REASON_STAGE
    assert refused(replace(rrf, degradation_reason=None)) \
        == swire.REASON_STAGE
    assert refused(replace(rrf, degradation_reason="other")) \
        == swire.REASON_STAGE
    assert refused(replace(rrf, rerank_queue_seconds=0.0)) \
        == swire.REASON_STAGE
    assert refused(replace(rrf, hits=())) == swire.REASON_STAGE
    empty = replace(base, retrieval_mode=sor.MODE_EMPTY, hits=(),
                    rerank_queue_seconds=None, rerank_compute_seconds=None)
    assert type(swire.stage_search_response_wire(empty, ceiling)) \
        is swire.SearchWireStaged
    assert refused(replace(empty, hits=base.hits)) == swire.REASON_STAGE
    assert refused(replace(empty, degraded=True)) == swire.REASON_STAGE
    assert refused(replace(empty, degradation_reason="deadline exceeded")) \
        == swire.REASON_STAGE
    # The detached source fields.
    for bad_span in (
            sor.SearchSourceSpan("", 0, 5, "urn:a#1"),
            sor.SearchSourceSpan("block-1", 0, 5, ""),
            sor.SearchSourceSpan("block-1", 5, 5, "urn:a#1"),
            sor.SearchSourceSpan("block-1", -1, 5, "urn:a#1"),
            sor.SearchSourceSpan("block-1", 0, 5.0, "urn:a#1"),
            sor.SearchSourceSpan("block-1", True, 5, "urn:a#1"),
            ("block-1", 0, 5, "urn:a#1"),
    ):
        assert refused(hit_of(source_spans=(bad_span,))) \
            == swire.REASON_SOURCE
    assert refused(hit_of(source_spans=())) == swire.REASON_SOURCE
    assert refused(hit_of(source_spans=[base.hits[0].source_spans[0]])) \
        == swire.REASON_SOURCE
    # The non-finite score.
    for field, bad in (
            ("dense_score", float("nan")),
            ("dense_score", float("inf")),
            ("lexical_score", "0.5"),
            ("fused_score", 0.0),
            ("fused_score", -1.0),
            ("fused_score", float("nan")),
            ("rerank_score", None),
    ):
        assert refused(hit_of(**{field: bad})) == swire.REASON_SCORE
    # A bounded oversized nominal input refuses at the ceiling before
    # any decode or serialization.
    span = base.hits[0].source_spans[0]
    huge = sor.SearchHit("chunk-0", "doc-1", "rev-1", "t",
                         b"x" * 8192, (span,), 0.5, None, 1.0 / 61, 0.25)
    assert refused(_wire_response(hits=(huge,)), limit=1024) \
        == swire.REASON_CEILING
    mid = sor.SearchHit("chunk-0", "doc-1", "rev-1", "t",
                        b"x" * 1000, (span,), 0.5, None, 1.0 / 61, 0.25)
    assert refused(_wire_response(hits=(mid,)), limit=1024) \
        == swire.REASON_CEILING
    many = tuple(
        sor.SearchHit("chunk-" + str(i), "doc-1", "rev-1", "t", b"x",
                      (span,), 0.5, None, 1.0 / 61, 0.25)
        for i in range(4096))
    assert refused(_wire_response(hits=many), limit=1024) \
        == swire.REASON_CEILING
    # The derived non-finite timing: the seconds observation
    # converts to a non-finite millisecond product and refuses on
    # the fixed stage refusal, with no Infinity bytes and no
    # exception.
    for field in ("rerank_queue_seconds", "rerank_compute_seconds"):
        assert refused(replace(base, **{field: 1e308})) \
            == swire.REASON_STAGE
    # The oversized nominal offset: the decimal form cannot stay
    # within the ceiling, refused bounded before any integer-to-
    # string conversion.
    for bad_end, limit in ((10 ** 5000, 4096), (10 ** (10 ** 6), 65536)):
        assert refused(replace(base, hits=(replace(
            base.hits[0],
            source_spans=(replace(base.hits[0].source_spans[0],
                                  end=bad_end),),),)),
            limit=limit) == swire.REASON_CEILING
    # The early aggregate guard: the oversized nested span
    # collection refuses before the exhaustive span check runs.
    wide = replace(base, hits=(replace(
        base.hits[0], source_spans=base.hits[0].source_spans * 200),))
    visited = []
    original = swire._span_detached

    def spy(*args, **kwargs):
        visited.append(1)
        return original(*args, **kwargs)

    monkeypatch.setattr(swire, "_span_detached", spy)
    assert refused(wide, limit=256) == swire.REASON_CEILING
    assert len(visited) <= 16
    # The oversized aggregate excerpts refuse before materializing
    # or decoding: each excerpt alone stays within the ceiling.
    aggregate = tuple(
        replace(base.hits[0], excerpt=b"x" * 300) for _ in range(4))
    assert refused(_wire_response(hits=aggregate), limit=1024) \
        == swire.REASON_CEILING
    # The aggregate lower bound is the first check after the cheap
    # nominal shape admission: no text field longer than the
    # ceiling is encoded before the refusal.
    empty = replace(base, retrieval_mode=sor.MODE_EMPTY, hits=(),
                    snapshot_id="s" * 2048,
                    rerank_queue_seconds=None,
                    rerank_compute_seconds=None)
    inspected = []
    original_field = swire._text_field

    def field_spy(value):
        inspected.append(len(value))
        return original_field(value)

    monkeypatch.setattr(swire, "_text_field", field_spy)
    assert refused(empty, limit=512) == swire.REASON_CEILING
    assert all(checked <= 512 for checked in inspected)
    # The oversized final span anchor refuses before the document
    # is materialized.
    wide_anchor = replace(base, hits=(replace(
        base.hits[0],
        source_spans=(replace(base.hits[0].source_spans[0],
                              anchor="a" * 2048),),),))
    builds = []
    original_payload = swire._payload

    def payload_spy(value):
        builds.append(1)
        return original_payload(value)

    monkeypatch.setattr(swire, "_payload", payload_spy)
    assert refused(wide_anchor, limit=512) == swire.REASON_CEILING
    assert not builds
    # The fixed count floor rejects the overlarge hit tuple before
    # the exhaustive type scan.
    wide_hits = replace(base, hits=base.hits * 250)
    visited = []

    def checked_type(value):
        observed = type(value)
        if observed is sor.SearchHit:
            visited.append(1)
        return observed

    monkeypatch.setattr(swire, "type", checked_type, raising=False)
    assert refused(wide_hits, limit=512) == swire.REASON_CEILING
    assert len(visited) <= 16
