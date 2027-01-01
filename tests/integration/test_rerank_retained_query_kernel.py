"""Bounded private retained rerank kernel over the fixed retained query
(PAR-012-RETAINED-QUERY-KERNEL-A).

The package-private rerank operation
(``raw_snapshot_query._search_retained_rerank_data``) reuses the fixed
retained-query implementation unchanged - the same held enriched pin,
the same bounded resident CPU encoding, retrieval, fusion and fused
citation checks, and the same policy observations - and adds the bounded
rerank composition on top of the same selected original candidate
prefix (the pair_cap-bounded fused prefix):

- the genuine positive is the controlled two-row tie of the existing
  accepted product over the actual staged retained enriched snapshot
  (question 'document', dense_k=1, lexical_k=1, both fused scores
  exactly 1/61, existing fused ranks preserved): the one absolute query
  end is carried through the native pair admission and the rerank
  request, the same current policy revalidates after the full held-pin
  validation before the native pair exposure, at the actual private
  dispatch effect and at the final return, the controlled in-process
  effect observes the exact strict request - the exact admitted pair
  order and values with the real observed counts and pinned input
  digests - and returns a strict decoded response whose scores change
  the ordering, and the exact admitted prefix joins positionally to the
  decoded finite scores through the existing ordering module with every
  source, scope, chunk, revision and original fused-rank field kept on
  the original hit objects;
- independently changed current policy immediately before the
  dispatch effect yields zero dispatch (the native exposure still
  ran), and an ordinary bounded fixture in which the held pin ceases
  to validate during native completion shows the full held revalidation
  immediately before the dispatch effect refusing with no dispatch, the
  native admission completed with the absolute end carried to the
  native admission and the held pin restored in both controls;
- a nonempty dispatch effect must return the typed wire response: a
  missing or untyped result is refused by the strict ordering check
  after the dispatch, reserving the absent values for the distinct
  empty interaction;
- the strict response validation and result ordering complete before
  the final full pin/current-policy release check - a fixture observes
  the release policy after the synthetic ordered result has been
  formed, and a changed current policy at release refuses after the
  dispatch effect and the formed order with no result released, the
  held pin intact;
- an empty result has no pair or rerank effect: the genuinely empty
  retained result (the current authorization restricting all rows)
  returns the distinct empty interaction without any pair count, wire
  exposure or dispatch, with the preserved ordinary empty result;
- only the operator's explicit RRF-only choice with an eligible typed
  worker outcome produces the labeled degradation preserving the
  admitted fused prefix with no manufactured scores or timings; the
  same eligible refusal without the explicit policy and a non-eligible
  typed refusal under it both refuse content-free;
- the optional trusted absolute end on the bridge's monotonic clock,
  supplied by the trusted composition and never by request data,
  refuses when elapsed or malformed with the fixed words before any
  pair count, and a finite later end can only reduce the computed end,
  clipping the native admission deadline and the carried wire duration.

The shared retained fixture and the pinned native fixture helpers are
reused unchanged from the reviewed retained projection and source-owned
pair request suites, and the actual pin and encoder are closed on every
exit path of each focused test.  The actual private transport is a
downstream proof.

All synthetic and offline: the owned loopback session over the
controlled synthetic worker and the cached synthetic CPU fixture are the
only execution; the resident session loads no model package or weights,
and no representative measurement, deployed service, GPU, precision or
installed-service qualification is established.  Bounded pytest in owned
scratch: wall 120s, CPU 60s, address space 1 GiB, one thread.
RERANK-01 NOT_RUN. DHA NONE.
"""
import hashlib
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_owned_enriched_dual_partition_composition import dual  # noqa: F401, E402
import test_rerank_candidate_projection as projection_test  # noqa: E402
import test_rerank_pair_request as pair_test  # noqa: E402

from slaif_raggedized_helper import (  # noqa: E402
    config,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_query as q,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_pair_admission as rpa,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_pair_request as rpr,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_result_ordering as ordering,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_wire as rw,
)

DOC = pair_test.DOC
REQUEST_ID = "rqk-012-retained-kernel-a"
MODEL_FP = pair_test.MODEL_FP


def _fixture(dual, tmp_path, monkeypatch, **kwargs):  # noqa: F811
    # The projection identity binds the pair cap: the retained fixture
    # and the kernel call must use the same explicit cap, so the
    # independent expected pair-ID assertion stays valid.
    kwargs.setdefault("pair_cap", 2)
    return pair_test._projection_fixture(dual, tmp_path, monkeypatch, **kwargs)


def _authority_state(*epochs):
    return [projection_test._authority(epoch=e) for e in epochs]


def test_two_candidate_tie_composes_the_ordered_rerank_result(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        proj = outcome.projection
        assert [(c.ordinal, c.dense_rank, c.lexical_rank, c.fused_rank,
                 c.fused_score) for c in proj.candidates] == [
            (0, 1, None, 1, 1.0 / 61), (1, None, 1, 2, 1.0 / 61)]
        runtime, definition = pair_test.native_fixture(tmp_path)
        hits = outcome.query.hybrid.fusion.hits
        assert len(hits) == 2
        pids = [pair_test.expected_pair_id(REQUEST_ID, proj, c)
                for c in proj.candidates]
        assert len(set(pids)) == 2
        seen = []

        def dispatch(request, operation_end):
            seen.append((request, operation_end))
            return rw.RerankWireExecuted(
                request.request_id,
                {pids[0]: 0.25, pids[1]: 0.75},
                request.model_fingerprint,
                0.5,
                0.5,
            )

        controls = q.RetainedRerankControls(
            definition, runtime, 500, REQUEST_ID, MODEL_FP, dispatch)
        provider = projection_test._provider(
            [projection_test._authority()])
        start = time.monotonic()
        result = q._search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, deadline_ms=60000,
            pair_cap=2, controls=controls)
        assert type(result) is q.RetainedRerankResult
        # The fixed boundary sequence gains the native pair exposure and
        # the actual private dispatch effect before the existing release.
        assert provider.boundaries == [
            "before_encode",
            "before_encode",
            "before_retrieval",
            "before_pair_exposure",
            "before_dispatch",
            "before_return",
        ]
        # The one absolute query end is carried to the dispatch effect.
        assert len(seen) == 1
        sent_request, sent_end = seen[0]
        assert start + 60.0 <= sent_end < start + 65.0
        # The controlled in-process effect observed the exact strict
        # request: the exact admitted pair order and values.
        assert type(sent_request) is rw.RerankWireRequest
        assert sent_request is result.pair_request.request
        assert sent_request.request_id == REQUEST_ID
        assert sent_request.model_fingerprint == MODEL_FP
        assert sent_request.tokenizer_fingerprint == \
            "sha256:" + pair_test.expected_fingerprint(definition)
        assert [pair.pair_id for pair in sent_request.pairs] == pids
        assert [pair.query for pair in sent_request.pairs] == [DOC, DOC]
        for pair, cand in zip(sent_request.pairs, proj.candidates):
            assert pair.passage.encode("utf-8") == cand.rendered_bytes
        # The strict pair request retains the exact admitted order, the
        # actual observed counts and the ordered source associations.
        assert type(result.pair_request) is rpr.SourceOwnedPairRequest
        request_value = result.pair_request
        assert [a.pair_id for a in request_value.associations] == pids
        assert [a.count.count for a in request_value.associations] == \
            [pair_test.EXPECTED_COUNT] * 2
        for a, digest in zip(request_value.associations, pair_test.DIGESTS):
            assert a.input_sha256 == a.count.input_sha256 == digest
        # The decoded finite scores change the ordering; the original
        # fused hit objects keep every source, scope, chunk, revision
        # and original fused-rank field.
        assert type(result.ordered) is ordering.OrderedRerankResult
        ordered = result.ordered
        kernel_hits = result.query.hybrid.fusion.hits
        assert len(kernel_hits) == 2
        assert ordered.kind == ordering.KIND_RERANKED
        assert [(row.hit.ordinal, row.rerank_score)
                for row in ordered.hits] == [(1, 0.75), (0, 0.25)]
        for row, hit in zip(ordered.hits, (kernel_hits[1], kernel_hits[0])):
            assert row.hit is hit
            assert (row.hit.partition_id, row.hit.chunk_id,
                    row.hit.revision_id, row.hit.representation_id) == (
                hit.partition_id, hit.chunk_id, hit.revision_id,
                hit.representation_id)
            assert (row.hit.dense_rank, row.hit.lexical_rank, row.hit.rank,
                    row.hit.score) == (hit.dense_rank, hit.lexical_rank,
                                       hit.rank, hit.score)
            assert row.hit.scope_bytes == hit.scope_bytes
            assert row.hit.original_chunk_bytes == hit.original_chunk_bytes
        assert ordered.model_fingerprint == MODEL_FP
        assert (ordered.queue_seconds, ordered.compute_seconds) == (0.5, 0.5)
        # The typed success response is the effect's decoded result.
        assert type(result.response) is rw.RerankWireExecuted
        assert result.response.request_id == REQUEST_ID
        assert dict(result.response.scores) == {pids[0]: 0.25, pids[1]: 0.75}
        # The preserved ordinary result and the canonical projection
        # identity over the same fixtures.
        provider2 = projection_test._provider([projection_test._authority()])
        ordinary = q.search_retained_enriched_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider2, dense_k=1, lexical_k=1)
        assert ordinary == result.query
        assert result.projection.projection_id == proj.projection_id
        assert result.query.hybrid.fusion.hits == hits
        # The held pin stays intact through the private effects.
        assert owner.check() == held
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_policy_change_before_dispatch_yields_zero_dispatch(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        calls = []

        def dispatch(request, operation_end):
            calls.append((request, operation_end))
            return rw.RerankWireRefusal(request.request_id, "reranker unavailable")

        controls = q.RetainedRerankControls(
            definition, runtime, 500, REQUEST_ID, MODEL_FP, dispatch)
        # The same current policy holds through the native pair exposure
        # and changes immediately before the dispatch effect.
        provider = projection_test._provider(_authority_state(
            projection_test.EPOCH, projection_test.EPOCH,
            projection_test.EPOCH, projection_test.EPOCH,
            projection_test.EPOCH_OTHER))
        real_session = rpa.Session
        sessions = []

        def recording_session(*args, **kwargs):
            sessions.append((args, kwargs))
            return real_session(*args, **kwargs)

        start = time.monotonic()
        with monkeypatch.context() as ctx:
            ctx.setattr(rpa, "Session", recording_session)
            with pytest.raises(q.PinnedQueryError) as error:
                q._search_retained_rerank_data(
                    d["store"], d["derived"], str(root), owner, encoder,
                    DOC, provider, dense_k=1, lexical_k=1,
                    deadline_ms=60000, pair_cap=2, controls=controls)
        assert str(error.value) == "pinned query refused"
        assert provider.boundaries == [
            "before_encode",
            "before_encode",
            "before_retrieval",
            "before_pair_exposure",
            "before_dispatch",
        ]
        # The native exposure ran through the real paired count with the
        # one absolute query end carried to the native admission, but
        # the private dispatch effect was never reached.
        assert len(sessions) == 1
        session_args, session_kwargs = sessions[0]
        assert session_kwargs == {}
        assert start + 60.0 <= session_args[2] < start + 65.0
        assert calls == []
        assert owner.state == "ACTIVE"
        assert owner.check() == held
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_pin_loss_during_native_completion_yields_no_dispatch(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        calls = []

        def dispatch(request, operation_end):
            calls.append(1)
            return rw.RerankWireExecuted(
                request.request_id,
                {pair_id: 1.0 for pair_id in request.pair_ids},
                request.model_fingerprint,
                0.1,
                0.1,
            )

        controls = q.RetainedRerankControls(
            definition, runtime, 500, REQUEST_ID, MODEL_FP, dispatch)
        provider = projection_test._provider([projection_test._authority()])
        # The held pin ceases to validate during native completion:
        # the durable owner journal record is swapped after the
        # pre-exposure revalidation and before the native admission
        # completes, so the full revalidation immediately before the
        # dispatch effect observes the lost held identity.
        journal_records = list(
            (d["handles"]["a"][2] / "annotation_job_journals").iterdir())
        assert len(journal_records) == 1
        journal_record = journal_records[0]
        original_bytes = journal_record.read_bytes()
        flipped = original_bytes[:-1] + bytes([original_bytes[-1] ^ 1])
        checks = []
        real_check = owner.check
        real_session = rpa.Session
        sessions = []

        def recording_session(*args, **kwargs):
            sessions.append(args)
            return real_session(*args, **kwargs)

        def late_check(*args, **kwargs):
            value = real_check(*args, **kwargs)
            checks.append(1)
            # The seventh held check is the pre-exposure revalidation:
            # the flip lands during the native completion that follows.
            if len(checks) == 7:
                journal_record.write_bytes(flipped)
            return value

        with monkeypatch.context() as ctx:
            ctx.setattr(owner, "check", late_check)
            ctx.setattr(rpa, "Session", recording_session)
            with pytest.raises(q.PinnedQueryError) as error:
                q._search_retained_rerank_data(
                    d["store"], d["derived"], str(root), owner, encoder,
                    DOC, provider, dense_k=1, lexical_k=1, pair_cap=2,
                    controls=controls)
        journal_record.write_bytes(original_bytes)
        assert str(error.value) == "pinned query refused"
        # The native admission completed with the absolute end carried
        # to the native admission; the full held revalidation before
        # the dispatch effect refused, and the dispatch was never
        # reached.
        assert len(sessions) == 1
        assert sessions[0][2] is not None
        # The pre-dispatch revalidation refused: the failed check
        # raises and is not recorded.
        assert checks == [1, 1, 1, 1, 1, 1, 1]
        assert provider.boundaries == [
            "before_encode",
            "before_encode",
            "before_retrieval",
            "before_pair_exposure",
        ]
        assert calls == []
        assert owner.state == "ACTIVE"
        assert owner.check() == held
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_policy_change_at_release_refuses_after_dispatch(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        calls = []

        def dispatch(request, operation_end):
            calls.append((request, operation_end))
            return rw.RerankWireExecuted(
                request.request_id,
                {pair_id: 1.0 for pair_id in request.pair_ids},
                request.model_fingerprint,
                0.25,
                0.25,
            )

        controls = q.RetainedRerankControls(
            definition, runtime, 500, REQUEST_ID, MODEL_FP, dispatch)
        # The same current policy holds through exposure and dispatch
        # and changes at the release boundary.
        provider = projection_test._provider(_authority_state(
            projection_test.EPOCH, projection_test.EPOCH,
            projection_test.EPOCH, projection_test.EPOCH,
            projection_test.EPOCH, projection_test.EPOCH_OTHER))
        # The release policy is observed after the synthetic ordered
        # result has been formed: record the boundary sequence at the
        # actual join.
        join_boundaries = []
        real_join = ordering.join_reranked_results

        def recording_join(*args, **kwargs):
            join_boundaries.append(list(provider.boundaries))
            return real_join(*args, **kwargs)

        with monkeypatch.context() as ctx:
            ctx.setattr(ordering, "join_reranked_results", recording_join)
            with pytest.raises(q.PinnedQueryError) as error:
                q._search_retained_rerank_data(
                    d["store"], d["derived"], str(root), owner, encoder,
                    DOC, provider, dense_k=1, lexical_k=1, pair_cap=2,
                    controls=controls)
        assert str(error.value) == "pinned query refused"
        assert provider.boundaries == [
            "before_encode",
            "before_encode",
            "before_retrieval",
            "before_pair_exposure",
            "before_dispatch",
            "before_return",
        ]
        # The dispatch effect happened, the strict response
        # validation and the order result formed before the release
        # policy was observed; no result is released and the held pin
        # is intact.
        assert len(calls) == 1
        assert join_boundaries == [[
            "before_encode",
            "before_encode",
            "before_retrieval",
            "before_pair_exposure",
            "before_dispatch",
        ]]
        assert owner.state == "ACTIVE"
        assert owner.check() == held
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_empty_result_has_no_pair_or_rerank_effect(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        calls = []

        def dispatch(request, operation_end):
            calls.append(1)
            raise AssertionError("dispatch reached on empty result")

        controls = q.RetainedRerankControls(
            definition, runtime, 500, REQUEST_ID, MODEL_FP, dispatch)
        # The genuinely empty retained result: the current authorization
        # restricts every row of the held snapshot.
        restrictions = p.Restrictions(schema_version=1, corpora=(), versions=())
        provider = projection_test._provider(
            [projection_test._authority(restrictions=restrictions)])

        def refusing_session(*args, **kwargs):
            calls.append(1)
            raise AssertionError("native session reached on empty result")

        with monkeypatch.context() as ctx:
            ctx.setattr(rpa, "Session", refusing_session)
            result = q._search_retained_rerank_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider, dense_k=1, lexical_k=1, pair_cap=2,
                controls=controls)
        assert calls == []
        assert type(result) is q.RetainedRerankResult
        # The distinct empty interaction: no pair count, no wire
        # exposure, no dispatch; the response and the ordered result
        # are absent.
        assert type(result.pair_request) is rpr.EmptySourceOwnedPairRequest
        assert result.response is None
        assert result.ordered is None
        assert result.projection.candidates == ()
        assert result.query.hybrid.fusion.hits == ()
        assert result.query.question_sha256 == \
            hashlib.sha256(DOC.encode("utf-8")).hexdigest()
        empty = result.pair_request
        assert empty.projection_id == result.projection.projection_id
        assert (empty.question, empty.question_sha256) == (
            DOC, hashlib.sha256(DOC.encode("utf-8")).hexdigest())
        assert empty.definition_fingerprint == \
            pair_test.expected_fingerprint(definition)
        assert (empty.model_fingerprint, empty.request_id, empty.limit) == \
            (MODEL_FP, REQUEST_ID, 500)
        assert empty.deadline_seconds > 0
        # The preserved ordinary empty result over the same
        # authorization.
        provider2 = projection_test._provider(
            [projection_test._authority(restrictions=restrictions)])
        ordinary = q.search_retained_enriched_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider2, dense_k=1, lexical_k=1)
        assert ordinary == result.query
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_explicit_rrf_only_degradation_and_refusals(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        hits = outcome.query.hybrid.fusion.hits

        def refusal(reason):
            def dispatch(request, operation_end):
                return rw.RerankWireRefusal(request.request_id, reason)
            return dispatch

        policy = config.DegradationPolicy(
            enabled=True, allow=[config.DegradationStep(name="rrf-only")])
        controls = q.RetainedRerankControls(
            definition, runtime, 500, REQUEST_ID, MODEL_FP,
            refusal("reranker unavailable"), policy)
        provider = projection_test._provider([projection_test._authority()])
        result = q._search_retained_rerank_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            provider, dense_k=1, lexical_k=1, pair_cap=2,
            controls=controls)
        assert type(result.ordered) is ordering.RrfOnlyResult
        ordered = result.ordered
        assert ordered.kind == ordering.KIND_RRF_ONLY
        assert ordered.reason == "reranker unavailable"
        # The admitted fused prefix is preserved in order with all
        # original evidence; no rerank scores or timings are
        # manufactured.
        kernel_hits = result.query.hybrid.fusion.hits
        assert kernel_hits == hits
        assert ordered.hits == kernel_hits
        for row_hit, hit in zip(ordered.hits, kernel_hits):
            assert row_hit is hit
        assert not hasattr(ordered, "model_fingerprint")
        assert not hasattr(ordered, "queue_seconds")
        assert type(result.response) is rw.RerankWireRefusal
        assert result.response.reason == "reranker unavailable"
        # Without the explicit operator policy the same eligible
        # refusal has no RRF-only result.
        controls2 = q.RetainedRerankControls(
            definition, runtime, 500, REQUEST_ID, MODEL_FP,
            refusal("reranker unavailable"))
        provider2 = projection_test._provider([projection_test._authority()])
        with pytest.raises(q.PinnedQueryError) as error:
            q._search_retained_rerank_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider2, dense_k=1, lexical_k=1, pair_cap=2,
                controls=controls2)
        assert str(error.value) == "pinned query refused"
        # A non-eligible typed refusal never enters the degradation
        # branch, even under the explicit policy.
        controls3 = q.RetainedRerankControls(
            definition, runtime, 500, REQUEST_ID, MODEL_FP,
            refusal("pair budget exceeded"), policy)
        provider3 = projection_test._provider([projection_test._authority()])
        with pytest.raises(q.PinnedQueryError) as error:
            q._search_retained_rerank_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider3, dense_k=1, lexical_k=1, pair_cap=2,
                controls=controls3)
        assert str(error.value) == "pinned query refused"
        assert owner.check() == held
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_nonempty_dispatch_refuses_a_missing_typed_response(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        calls = []

        def dispatch(request, operation_end):
            calls.append(1)
            return None

        controls = q.RetainedRerankControls(
            definition, runtime, 500, REQUEST_ID, MODEL_FP, dispatch)
        provider = projection_test._provider([projection_test._authority()])
        with pytest.raises(q.PinnedQueryError) as error:
            q._search_retained_rerank_data(
                d["store"], d["derived"], str(root), owner, encoder,
                DOC, provider, dense_k=1, lexical_k=1, pair_cap=2,
                controls=controls)
        assert str(error.value) == "pinned query refused"
        # The dispatch effect was reached; the strict ordering check
        # refused the missing typed result, reserving the absent
        # values for the distinct empty interaction.
        assert calls == [1]
        assert provider.boundaries == [
            "before_encode",
            "before_encode",
            "before_retrieval",
            "before_pair_exposure",
            "before_dispatch",
        ]
        assert owner.state == "ACTIVE"
        assert owner.check() == held
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_absolute_query_end_clips_the_request_budget(dual, tmp_path, monkeypatch):  # noqa: F811
    import math

    (d, root, owner, encoder, held, reached, outcome) = _fixture(
        dual, tmp_path, monkeypatch)
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        proj = outcome.projection
        # A finite later absolute end bounds the supplied 3600s budget.
        # Near a binary exponent change, independent additions can round
        # differently before subtraction. An integral origin keeps the scripted
        # offsets exact while staying comparable to the native monotonic clock.
        t0 = float(math.ceil(time.monotonic()))
        with monkeypatch.context() as ctx:
            ctx.setattr(rpr, "_monotonic",
                        pair_test.scripted_clock([t0, t0, t0 + 1, t0 + 1]))
            result = rpr.build_source_owned_pair_request(
                proj, definition, runtime, 500, REQUEST_ID, MODEL_FP,
                3600.0, operation_end=t0 + 5)
        assert type(result) is rpr.SourceOwnedPairRequest
        assert result.request.deadline_seconds == 4.0
        # The shorter stage budget can only reduce the absolute end.
        t1 = float(math.ceil(time.monotonic()))
        with monkeypatch.context() as ctx:
            ctx.setattr(rpr, "_monotonic",
                        pair_test.scripted_clock([t1, t1, t1 + 0.25,
                                                  t1 + 0.25]))
            result = rpr.build_source_owned_pair_request(
                proj, definition, runtime, 500, REQUEST_ID, MODEL_FP,
                1.0, operation_end=t1 + 30)
        assert type(result) is rpr.SourceOwnedPairRequest
        assert result.request.deadline_seconds == 0.75
        # An elapsed or malformed absolute end refuses before any pair
        # count, with the fixed content-safe reason.
        for bad in (t0 - 1, "5", True, float("inf"), 10 ** 400):
            with pytest.raises(rpr.PairRequestError) as error:
                rpr.build_source_owned_pair_request(
                    proj, definition, runtime, 500, REQUEST_ID, MODEL_FP,
                    1.0, operation_end=bad)
            assert str(error.value) == "deadline budget refused"
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()
