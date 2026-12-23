"""Bounded ranked evidence selection over the normal retained rerank
composition (PAR-013-RANKED-SELECTION-A).

The bounded ranking handoff for the future evidence pack owner
(``evidence_ranked_selection.select_ranked_evidence``) consumes the
typed normal caller surface of the ordinary retained rerank
composition - the preserved query result with its full fused output
and the bounded stage result - and returns only the ordered bounded
prefix of the admitted stage as the selected original evidence
candidates for the later excerpt owner:

- the exact two-hit test over the existing controlled private socket
  fixture independently establishes the fused order of the controlled
  two-row tie and reverses the selection using the executed stage
  scores: the top-one selected candidate is the same original stage
  hit, the distinct source evidence the fused order would have
  taken;
- the separate pair-cap-of-one test requests two evidence candidates
  over the one-hit admitted stage and establishes that the selection
  returns only that prefix - no untouched fusion-tail hit is
  included;
- the explicitly authorized RRF-only stage over a correlated typed
  worker refusal is covered with its fixed reason, and the selection
  over it retains the fused order and the original evidence;
- the distinct empty interaction - the empty successful query with
  no stage - returns the distinct empty evidence outcome;
- every other inconsistent stage or prefix state refuses through the
  fixed typed result with the fixed content-safe reason vocabulary.

The shared retained fixture, the pinned native fixture, the fixed
trusted setup and the controlled synthetic worker are reused
unchanged from the reviewed projection, pair request, transport,
profile readiness and normal composition suites, with the cached
synthetic CPU fixture and the short local AF_UNIX scratch; the
actual pin and encoder are closed on every exit path of each focused
test.  The selection is pure: no source reopening, model dispatch,
support expansion or publication, and the original source read and
current authorization checks stay in the later excerpt owner.
All synthetic and offline: no representative measurement, deployed
service, GPU, precision or installed-service qualification is
established.  Bounded pytest in owned scratch: wall 120s, CPU 60s,
address space 1 GiB, one thread.  Baseline NOT_RUN. DHA NONE.
"""
import dataclasses
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_owned_enriched_dual_partition_composition import dual  # noqa: F401, E402
import test_rerank_candidate_projection as projection_test  # noqa: E402
import test_rerank_normal_composition as composition_test  # noqa: E402
import test_rerank_pair_request as pair_test  # noqa: E402

from slaif_raggedized_helper import (  # noqa: E402
    config,
)
from slaif_raggedized_helper import (  # noqa: E402
    evidence_ranked_selection as ers,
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

DOC = pair_test.DOC
DEADLINE_MS = 60000


def test_two_hit_executed_stage_reverses_the_fused_top_one(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = pair_test._projection_fixture(
        dual, tmp_path, monkeypatch, pair_cap=2)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = composition_test._transport_setup(
            tmp_path, definition, runtime)
        try:
            provider = projection_test._provider(
                [projection_test._authority()])
            result = q.search_retained_rerank_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
                pair_cap=2, composition=composition)
            assert type(result) is q.RetainedRerankCompositionResult
            assert type(result.stage) is ordering.OrderedRerankResult
            stage = result.stage
            assert stage.kind == ordering.KIND_RERANKED
            kernel_hits = result.query.hybrid.fusion.hits
            # Independently establish the fused order: the controlled
            # two-row tie admits both rows, fused rank one is the
            # ordinal-0 hit and the fused scores are equal.
            assert [(hit.ordinal, hit.rank) for hit in kernel_hits] == [
                (0, 1), (1, 2)]
            assert kernel_hits[0].score == kernel_hits[1].score == 1.0 / 61
            # The executed stage scores fully reverse that fused
            # order.
            assert [(row.hit.ordinal, row.rerank_score)
                    for row in stage.hits] == [(1, 0.5), (0, 0.25)]
            # The top-one selection over the stage is the same
            # original stage hit: the distinct source evidence the
            # fused order would have taken.
            selected = ers.select_ranked_evidence(result, count=1)
            assert type(selected) is ers.SelectedEvidenceResult
            assert selected.kind == ers.KIND_SELECTED
            assert selected.stage_kind == ordering.KIND_RERANKED
            # A normal reranked selection carries no degradation
            # reason.
            assert selected.reason is None
            assert len(selected.hits) == 1
            assert selected.hits[0] is stage.hits[0].hit
            assert selected.hits[0] is kernel_hits[1]
            assert selected.hits[0] is not kernel_hits[0]
            assert selected.hits[0].chunk_id != kernel_hits[0].chunk_id
            # The exact original scope, revision and row identity is
            # preserved on the selected candidate.
            top = selected.hits[0]
            source = kernel_hits[1]
            assert (top.ordinal, top.partition_id, top.chunk_id,
                    top.revision_id, top.representation_id) == (
                        source.ordinal, source.partition_id,
                        source.chunk_id, source.revision_id,
                        source.representation_id)
            assert (top.scope_bytes, top.original_chunk_bytes) == (
                source.scope_bytes, source.original_chunk_bytes)
            assert (top.dense_rank, top.lexical_rank, top.score,
                    top.rank) == (
                        source.dense_rank, source.lexical_rank,
                        source.score, source.rank)
            # A requested count above the admitted prefix returns
            # only that prefix, in stage order, over the same
            # original objects.
            full = ers.select_ranked_evidence(result, count=10)
            assert type(full) is ers.SelectedEvidenceResult
            assert full.reason is None
            assert len(full.hits) == 2
            assert full.hits[0] is kernel_hits[1]
            assert full.hits[1] is kernel_hits[0]
            # The query's full fused output stays untouched.
            assert result.query.hybrid.fusion.hits == kernel_hits
            assert result.query.hybrid.fusion.hits[0] is kernel_hits[0]
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_pair_cap_one_returns_only_the_admitted_prefix(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = pair_test._projection_fixture(
        dual, tmp_path, monkeypatch, pair_cap=1)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = composition_test._transport_setup(
            tmp_path, definition, runtime)
        try:
            provider = projection_test._provider(
                [projection_test._authority()])
            result = q.search_retained_rerank_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
                pair_cap=1, composition=composition)
            assert type(result.stage) is ordering.OrderedRerankResult
            kernel_hits = result.query.hybrid.fusion.hits
            # The full fusion still carries both tied rows; the
            # admitted stage prefix is exactly the first fused hit.
            assert [(hit.ordinal, hit.rank) for hit in kernel_hits] == [
                (0, 1), (1, 2)]
            assert len(result.stage.hits) == 1
            assert result.stage.hits[0].hit is kernel_hits[0]
            # Requesting two evidence candidates returns only the
            # admitted prefix: no untouched fusion-tail hit is
            # included.
            selected = ers.select_ranked_evidence(result, count=2)
            assert type(selected) is ers.SelectedEvidenceResult
            assert selected.stage_kind == ordering.KIND_RERANKED
            assert len(selected.hits) == 1
            assert selected.hits[0] is kernel_hits[0]
            assert all(hit is not kernel_hits[1] for hit in selected.hits)
            # Zero requested candidates select nothing over the
            # admitted stage.
            none_ = ers.select_ranked_evidence(result, count=0)
            assert type(none_) is ers.SelectedEvidenceResult
            assert none_.hits == ()
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_authorized_rrf_only_stage_keeps_fused_order_and_reason(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = pair_test._projection_fixture(
        dual, tmp_path, monkeypatch, pair_cap=2)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        policy = config.DegradationPolicy(
            enabled=True, allow=[config.DegradationStep(name="rrf-only")])
        (troot, collaborator, transport, client,
         composition) = composition_test._transport_setup(
            tmp_path, definition, runtime, policy=policy,
            collaborator_flags={"worker_crash": True})
        try:
            provider = projection_test._provider(
                [projection_test._authority()])
            result = q.search_retained_rerank_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
                pair_cap=2, composition=composition)
            assert type(result.stage) is ordering.RrfOnlyResult
            stage = result.stage
            assert stage.kind == ordering.KIND_RRF_ONLY
            assert stage.reason == "reranker unavailable"
            kernel_hits = result.query.hybrid.fusion.hits
            # The explicitly authorized RRF-only output retains its
            # fixed label, reason and fused order with the original
            # evidence preserved.
            assert len(kernel_hits) == 2
            assert stage.hits == kernel_hits
            for stage_hit, hit in zip(stage.hits, kernel_hits):
                assert stage_hit is hit
            # The bounded selection over the RRF-only stage preserves
            # the fused order and the original objects, and the
            # authorized RRF-only reason is preserved on the
            # selected output itself.
            selected = ers.select_ranked_evidence(result, count=1)
            assert type(selected) is ers.SelectedEvidenceResult
            assert selected.stage_kind == ordering.KIND_RRF_ONLY
            assert selected.reason == "reranker unavailable"
            assert selected.hits[0] is kernel_hits[0]
            # A requested count above the admitted prefix returns
            # only that prefix - the untouched fusion tail is never
            # backfilled.
            full = ers.select_ranked_evidence(result, count=4)
            assert len(full.hits) == 2
            # The reason is preserved on the selected output
            # itself, including when the requested count exceeds
            # the admitted prefix.
            assert full.reason == "reranker unavailable"
            assert full.hits[0] is kernel_hits[0]
            assert full.hits[1] is kernel_hits[1]
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_empty_interaction_returns_the_distinct_empty_evidence(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = pair_test._projection_fixture(
        dual, tmp_path, monkeypatch, pair_cap=2)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = composition_test._transport_setup(
            tmp_path, definition, runtime)
        try:
            # The genuinely empty retained result: the current
            # authorization restricts every row of the held snapshot.
            restrictions = p.Restrictions(schema_version=1, corpora=(), versions=())
            provider = projection_test._provider(
                [projection_test._authority(restrictions=restrictions)])
            result = q.search_retained_rerank_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
                pair_cap=2, composition=composition)
            assert type(result) is q.RetainedRerankCompositionResult
            assert result.stage is None
            assert result.query.hybrid.fusion.hits == ()
            selected = ers.select_ranked_evidence(result, count=1)
            # The distinct empty evidence outcome: not a selection
            # and not a refusal.
            assert type(selected) is ers.EmptyEvidenceResult
            assert selected.kind == ers.KIND_EMPTY
            assert type(selected) is not ers.SelectedEvidenceResult
            assert type(selected) is not ers.RefusedEvidenceResult
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_inconsistent_stage_or_prefix_states_refuse(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = pair_test._projection_fixture(
        dual, tmp_path, monkeypatch, pair_cap=2)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = composition_test._transport_setup(
            tmp_path, definition, runtime)
        try:
            provider = projection_test._provider(
                [projection_test._authority()])
            result = q.search_retained_rerank_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider, dense_k=1, lexical_k=1, deadline_ms=DEADLINE_MS,
                pair_cap=2, composition=composition)
            assert type(result.stage) is ordering.OrderedRerankResult
            kernel_hits = result.query.hybrid.fusion.hits
            assert len(kernel_hits) == 2

            def refused_over(stage, count=1):
                value = ers.select_ranked_evidence(
                    q.RetainedRerankCompositionResult(result.query, stage),
                    count=count)
                assert type(value) is ers.RefusedEvidenceResult
                assert value.kind == ers.KIND_REFUSED
                return value.reason

            # A nonempty fusion without a stage.
            assert refused_over(None) == ers.REASON_STAGE_MISSING
            # A stage whose hit is not an admitted fused record.
            forged_hit = dataclasses.replace(kernel_hits[1], ordinal=99)
            assert refused_over(
                ordering.OrderedRerankResult(
                    ordering.KIND_RERANKED,
                    (ordering.OrderedHit(kernel_hits[0], 0.5),
                     ordering.OrderedHit(forged_hit, 0.25)),
                    composition.model_fingerprint, 0.001, 0.002)
            ) == ers.REASON_PREFIX
            # A stage duplicating one fused record.
            assert refused_over(
                ordering.OrderedRerankResult(
                    ordering.KIND_RERANKED,
                    (ordering.OrderedHit(kernel_hits[0], 0.5),
                     ordering.OrderedHit(kernel_hits[0], 0.25)),
                    composition.model_fingerprint, 0.001, 0.002)
            ) == ers.REASON_PREFIX
            # An RRF-only stage that does not retain the fused order.
            assert refused_over(
                ordering.RrfOnlyResult(
                    ordering.KIND_RRF_ONLY,
                    (kernel_hits[1], kernel_hits[0]),
                    "reranker unavailable")
            ) == ers.REASON_PREFIX
            # A nominal stage with a non-string reason - including
            # an unhashable value and a str subclass - returns the
            # fixed typed refusal before any comparison or set
            # lookup.
            assert refused_over(
                ordering.RrfOnlyResult(
                    ordering.KIND_RRF_ONLY, tuple(kernel_hits), [])
            ) == ers.REASON_STAGE

            class _Str(str):
                pass

            assert refused_over(
                ordering.RrfOnlyResult(
                    ordering.KIND_RRF_ONLY, tuple(kernel_hits),
                    _Str("reranker unavailable"))
            ) == ers.REASON_STAGE
            # A stage label or reason outside the fixed vocabulary.
            assert refused_over(
                ordering.OrderedRerankResult(
                    "RERANKED-TAMPERED",
                    (ordering.OrderedHit(kernel_hits[0], 0.25),
                     ordering.OrderedHit(kernel_hits[1], 0.5)),
                    composition.model_fingerprint, 0.001, 0.002)
            ) == ers.REASON_STAGE
            assert refused_over(
                ordering.RrfOnlyResult(
                    ordering.KIND_RRF_ONLY, tuple(kernel_hits),
                    "model mismatch")
            ) == ers.REASON_STAGE
            # An unexpected stage type.
            assert refused_over(object()) == ers.REASON_STAGE
            # The requested count bounds.
            for bad in (-1, True, "2", 1.0):
                assert ers.select_ranked_evidence(
                    result, count=bad).reason == ers.REASON_COUNT
            # The caller surface bounds.
            assert ers.select_ranked_evidence(
                object(), count=1).reason == ers.REASON_QUERY
            assert ers.select_ranked_evidence(
                q.RetainedRerankCompositionResult(object(), None),
                count=1).reason == ers.REASON_QUERY
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()
