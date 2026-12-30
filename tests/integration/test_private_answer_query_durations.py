"""Private retained query durations over a held mixed-product snapshot."""

from contextlib import ExitStack
from dataclasses import FrozenInstanceError, replace
from types import SimpleNamespace
import time

import pytest

from test_online_retained_product_query import (
    BOUNDARIES,
    _exclusive_token,
    _fixture,
    _product_ordinal,
    dual_product,  # noqa: F401
    pair_test,
    projection_test,
)
from test_rerank_normal_composition import _authority_state, _transport_setup, REQUEST_ID

from slaif_raggedized_helper import config
from slaif_raggedized_helper import raw_snapshot_query as q
from slaif_raggedized_helper import rerank_local_transport as rlt
from slaif_raggedized_helper import rerank_result_ordering as ordering


SNAPSHOT = "sha256:" + "1" * 64


@pytest.fixture
def retained(dual_product, tmp_path, monkeypatch, request):  # noqa: F811
    with ExitStack() as stack:
        fx = _fixture(dual_product, tmp_path, monkeypatch)
        stack.callback(fx["encoder"].close)
        stack.callback(fx["owner"].close)
        runtime, definition = pair_test.native_fixture(tmp_path)
        policy = config.DegradationPolicy(
            enabled=True, allow=[config.DegradationStep(name="rrf-only")],
        )
        _, collaborator, transport, client, composition = _transport_setup(
            tmp_path, definition, runtime, policy=policy,
            collaborator_flags=getattr(request, "param", None),
        )
        stack.callback(transport.close)
        stack.callback(client.close)
        yield fx, collaborator, transport, composition


def _query(fx, composition, provider, end, product="alpha"):
    source = fx["source"]
    ordinal = _product_ordinal(source, "alpha")
    return q._search_retained_rerank_data_fixed_end(
        fx["d"]["store"], fx["d"]["derived"], str(fx["root"]), fx["owner"],
        fx["encoder"], _exclusive_token(source, ordinal), provider,
        end=end, dense_k=1, lexical_k=1, partition_cap=1, k=1, pair_cap=2,
        composition=composition, product=product,
    )


def _sample_clock(monkeypatch, samples):
    remaining = iter(samples)
    monkeypatch.setattr(
        q, "time", SimpleNamespace(monotonic=time.monotonic, monotonic_ns=remaining.__next__),
    )
    return remaining


def test_product_query_measures_projection_through_validated_join(retained, monkeypatch):
    fx, collaborator, _, composition = retained
    events = []
    now_ns = 10_000_000_000
    end = time.monotonic() + 10.0
    kernel_results = []

    def clock():
        events.append("sample")
        return now_ns

    def record(target, name, elapsed_ns):
        original = getattr(target, name)

        def observed(*args, **kwargs):
            nonlocal now_ns
            result = original(*args, **kwargs)
            now_ns += elapsed_ns
            events.append(name)
            return result

        monkeypatch.setattr(target, name, observed)

    real_dispatch = rlt.RerankLocalClient.rerank
    real_kernel = q._search_retained_rerank_data

    def dispatch(client, request, operation_end):
        assert operation_end is end
        assert request.request_id == REQUEST_ID
        return real_dispatch(client, request, operation_end)

    def capture(*args, **kwargs):
        result = real_kernel(*args, **kwargs)
        kernel_results.append(result)
        return result

    state = projection_test._provider([projection_test._authority()])

    def provider(boundary, admission):
        nonlocal now_ns
        if boundary == "before_return":
            events.append(boundary)
            now_ns += 37
        return state(boundary, admission)

    monkeypatch.setattr(q, "time", SimpleNamespace(
        monotonic=time.monotonic, monotonic_ns=clock,
    ))
    monkeypatch.setattr(q, "_search_retained_rerank_data", capture)
    monkeypatch.setattr(rlt.RerankLocalClient, "rerank", dispatch)
    record(fx["encoder"], "encode_query", 11)
    record(q.hybrid, "_search_enriched_product", 13)
    record(q, "_project_retained_candidates", 17)
    record(q.rpr, "build_source_owned_pair_request", 23)
    record(rlt.RerankLocalClient, "rerank", 29)
    record(ordering, "join_reranked_results", 31)

    result = _query(fx, composition, provider, end)

    assert events == [
        "sample", "encode_query", "_search_enriched_product", "_project_retained_candidates",
        "sample", "build_source_owned_pair_request", "rerank", "join_reranked_results",
        "sample", "before_return",
    ]
    assert state.boundaries == BOUNDARIES
    assert result.query_timing is kernel_results[0].query_timing
    assert result.query_timing == q.RetainedQueryTiming(REQUEST_ID, fx["final1"], 41, 83)
    assert result.query_timing.is_valid_for(REQUEST_ID, result.query.snapshot_id)
    assert type(result.stage) is ordering.OrderedRerankResult
    ordinal = _product_ordinal(fx["source"], "alpha")
    assert [(row.hit.ordinal, row.rerank_score) for row in result.stage.hits] == [(ordinal, 0.25)]
    assert (result.stage.queue_seconds, result.stage.compute_seconds) == (0.001, 0.002)
    assert len(collaborator.starts) == 1
    pair, = collaborator.starts[0].wire.pairs
    assert pair.passage.encode("utf-8") == fx["source"].rows[ordinal].rendered_bytes
    assert fx["owner"].check() == fx["held"]

    assert result == q.RetainedRerankCompositionResult(result.query, result.stage)
    assert "query_timing" not in repr(result)
    kernel = kernel_results[0]
    assert kernel == replace(kernel, query_timing=None)
    assert "query_timing" not in repr(kernel)


@pytest.mark.parametrize("retained", [{"worker_crash": True}], indirect=True)
def test_empty_and_fallback_record_only_retrieval(retained, monkeypatch):
    fx, collaborator, _, composition = retained
    provider = projection_test._provider([projection_test._authority()])
    samples = _sample_clock(monkeypatch, (77, 77, 78, 91))

    empty = _query(fx, composition, provider, time.monotonic() + 10.0, product="absent")
    assert empty.query.hybrid.fusion.hits == ()
    assert empty.stage is None
    assert empty.query_timing == q.RetainedQueryTiming(REQUEST_ID, fx["final1"], 0, None)
    assert collaborator.starts == []

    provider = projection_test._provider([projection_test._authority()])
    fallback = _query(fx, composition, provider, time.monotonic() + 10.0)
    assert type(fallback.stage) is ordering.RrfOnlyResult
    assert fallback.stage.hits == fallback.query.hybrid.fusion.hits
    assert fallback.query_timing == q.RetainedQueryTiming(REQUEST_ID, fx["final1"], 13, None)
    assert provider.boundaries == BOUNDARIES
    assert len(collaborator.starts) == 1
    assert list(samples) == []


def test_malformed_elapsed_sample_leaves_the_joined_stage_intact(retained, monkeypatch):
    fx, collaborator, _, composition = retained
    provider = projection_test._provider([projection_test._authority()])
    samples = _sample_clock(monkeypatch, (100, 120, 119))

    result = _query(fx, composition, provider, time.monotonic() + 10.0)

    assert type(result.stage) is ordering.OrderedRerankResult
    assert result.query_timing is None
    assert provider.boundaries == BOUNDARIES
    assert len(collaborator.starts) == 1
    assert list(samples) == []


def test_unchanged_policy_cuts_and_visible_interruption(retained, monkeypatch):
    fx, collaborator, transport, composition = retained
    epoch = projection_test.EPOCH
    changed = projection_test.EPOCH_OTHER
    pre_dispatch = projection_test._provider(_authority_state(*([epoch] * 4), changed))
    pre_return = projection_test._provider(_authority_state(*([epoch] * 5), changed))
    samples = _sample_clock(monkeypatch, (10, 20, 22, 32, 57, 58, 60))

    with pytest.raises(q.PinnedQueryError, match="^pinned query refused$"):
        _query(fx, composition, pre_dispatch, time.monotonic() + 10.0)
    assert pre_dispatch.boundaries == BOUNDARIES[:-1]
    assert collaborator.starts == []

    with pytest.raises(q.PinnedQueryError, match="^pinned query refused$"):
        _query(fx, composition, pre_return, time.monotonic() + 10.0)
    assert pre_return.boundaries == BOUNDARIES
    assert len(collaborator.starts) == 1

    def interrupted(*args, **kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr(rlt.RerankLocalClient, "rerank", interrupted)
    provider = projection_test._provider([projection_test._authority()])
    with pytest.raises(KeyboardInterrupt):
        _query(fx, composition, provider, time.monotonic() + 10.0)
    assert provider.boundaries == BOUNDARIES[:-1]
    assert len(collaborator.starts) == 1
    assert transport.live_operations() == ()
    assert fx["owner"].check() == fx["held"]
    assert list(samples) == []


@pytest.mark.parametrize("bad_duration", [
    True, False, -1, 0.0, float("nan"), float("inf"), 120_000_000_001, 10**100,
])
def test_malformed_duration_is_invalid_in_either_period(bad_duration):
    assert not q.RetainedQueryTiming(REQUEST_ID, SNAPSHOT, bad_duration, 0).is_valid_for(
        REQUEST_ID, SNAPSHOT,
    )
    assert not q.RetainedQueryTiming(REQUEST_ID, SNAPSHOT, 0, bad_duration).is_valid_for(
        REQUEST_ID, SNAPSHOT,
    )


def test_observation_requires_exact_identity_and_whole_query_bound():
    class OtherString(str):
        pass

    timing = q.RetainedQueryTiming(REQUEST_ID, SNAPSHOT, 0, 0)
    assert timing.is_valid_for(REQUEST_ID, SNAPSHOT)
    assert not timing.is_valid_for(REQUEST_ID + "-other", SNAPSHOT)
    assert not timing.is_valid_for(REQUEST_ID, "sha256:" + "2" * 64)
    assert not timing.is_valid_for(OtherString(REQUEST_ID), SNAPSHOT)
    assert not timing.is_valid_for(REQUEST_ID, OtherString(SNAPSHOT))
    assert not replace(timing, request_id="").is_valid_for("", SNAPSHOT)
    assert not replace(timing, snapshot_id="").is_valid_for(REQUEST_ID, "")
    assert not replace(timing, retrieval_ns=None).is_valid_for(REQUEST_ID, SNAPSHOT)
    assert replace(timing, retrieval_ns=120_000_000_000).is_valid_for(REQUEST_ID, SNAPSHOT)
    assert not replace(timing, retrieval_ns=120_000_000_000, reranking_ns=1).is_valid_for(
        REQUEST_ID, SNAPSHOT,
    )
    assert not hasattr(timing, "__dict__")
    with pytest.raises(FrozenInstanceError):
        timing.retrieval_ns = 1

    legacy = q.RetainedRerankCompositionResult(None, None)
    assert repr(legacy) == repr(replace(legacy, query_timing=timing))
    assert hash(legacy) == hash(replace(legacy, query_timing=timing))
    kernel = q.RetainedRerankResult(None, None, None, None, None)
    assert hash(kernel) == hash(replace(kernel, query_timing=timing))
