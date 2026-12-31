"""Private work scoring with the independent native tokenizer and synthetic scores."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import sys
import time
from concurrent.futures import CancelledError, ThreadPoolExecutor
from dataclasses import FrozenInstanceError, replace
from pathlib import Path
from queue import Queue

import pytest

from slaif_raggedized_helper import private_rerank_scoring as scoring
from slaif_raggedized_helper import rerank_pair_admission as admission
from slaif_raggedized_helper.rerank_local_transport import (
    AdmittedWork,
    RerankLocalClient,
    RerankLocalTransport,
)
from slaif_raggedized_helper.rerank_request_ownership import RUNNING, SUCCESS, Request
from slaif_raggedized_helper.rerank_wire import (
    MAX_PAIRS,
    MAX_TEXT_CHARS,
    RerankWireError,
    RerankWireExecuted,
    RerankWirePair,
    RerankWireRequest,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_native_tokenizers import make_native  # noqa: E402

MODEL = "sha256:" + "a" * 64
OTHER_MODEL = "sha256:" + "b" * 64
REQUEST_ID = "synthetic-private-request"
MARKER = "synthetic non-authoritative marker"
PASSAGES = ("café 世界", "hello", "世界 café", "hello café", "世界")


@pytest.fixture
def native_config(tmp_path):
    artifacts, runtime, make = make_native(tmp_path)
    return make(artifacts[0], role="reranker_pair"), runtime


def _wire_request(definition, count):
    return RerankWireRequest(
        REQUEST_ID, MODEL, "sha256:" + admission.definition_fingerprint(definition), 12.0,
        tuple(RerankWirePair(f"private-pair-{i}", "hello", PASSAGES[i % len(PASSAGES)])
              for i in range(count)),
    )


@pytest.fixture
def work(native_config):
    declared = _wire_request(native_config[0], 5)
    return AdmittedWork(Request(f"uid:{os.getuid()}", declared.request_id,
                                time.monotonic() + 10, "op-0000000001"), declared)


def _score(work, native_config, callback, **overrides):
    definition, runtime = native_config
    options = dict(expected_model_fingerprint=MODEL, definition=definition, runtime=runtime,
                   pair_limit=6, batch_size=2, is_cancelled=lambda: False, score_batch=callback)
    return scoring.score_admitted_work(work, **(options | overrides))


def _scores(batch):
    return tuple((pair.pair_id, -pair.count.count if index == 0 else index / 4)
                 for index, pair in enumerate(batch))[::-1]


class CapturingCollaborator:
    def __init__(self):
        self.started = Queue()

    def start(self, work):
        self.started.put_nowait(work)

    def cancel(self, work):
        pass

    def warm(self):
        pass

    def stop(self):
        pass


@pytest.mark.parametrize("batch_size,sizes", [(1, [1] * 9), (2, [2, 2, 2, 2, 1]),
                                               (4, [4, 4, 1]), (8, [8, 1])])
def test_actual_transport_delivers_complete_scored_work(tmp_path, native_config, monkeypatch,
                                                        batch_size, sizes):
    definition, _ = native_config
    declared = _wire_request(definition, 9)
    root = tmp_path / "s"
    root.mkdir(mode=0o700)
    collaborator = CapturingCollaborator()
    transport = RerankLocalTransport(
        root, os.getuid(), collaborator, model_fingerprint=MODEL,
        tokenizer_fingerprint=declared.tokenizer_fingerprint, clock=time.monotonic,
    )
    client = RerankLocalClient(root, expected_model_fingerprint=MODEL,
                               expected_tokenizer_fingerprint=declared.tokenizer_fingerprint)
    calls = []
    expected_scores = {}
    count_observations = []
    real_admit = admission.admit_pairs

    def admit(definition, runtime, limit, pairs, operation_end):
        assert operation_end is admitted_work.deadline
        assert pairs == tuple((p.pair_id, p.query, p.passage) for p in declared.pairs)
        admitted = real_admit(definition, runtime, limit, pairs, operation_end)
        count_observations.extend(p.count for p in admitted)
        return admitted

    def score(batch):
        assert type(batch) is tuple
        assert len(count_observations) == 9
        calls.append(batch)
        rows = _scores(batch)
        expected_scores.update(rows)
        return rows

    monkeypatch.setattr(admission, "admit_pairs", admit)
    transport.open()
    try:
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(client.rerank, declared)
            admitted_work = collaborator.started.get(timeout=3)
            try:
                assert type(admitted_work) is AdmittedWork and admitted_work.wire == declared
                wait_end = time.monotonic() + 2
                while transport._owner.state(admitted_work.operation) != RUNNING:
                    assert time.monotonic() < wait_end
                    time.sleep(0.001)
                result = _score(admitted_work, native_config, score, batch_size=batch_size)
                assert result.request is admitted_work.request
                assert tuple(result.scores) == declared.pair_ids
                assert dict(result.scores) == expected_scores
                assert (result.model_fingerprint, result.tokenizer_fingerprint) == (
                    MODEL, declared.tokenizer_fingerprint,
                )
                outcome = transport.submit_result(result.request.operation, dict(result.scores),
                                                  queue_seconds=0.125, compute_seconds=0.25)
                assert outcome.state == SUCCESS
            except BaseException:
                transport.abnormal(admitted_work.operation)
                raise
            reply = future.result(timeout=3)
    finally:
        assert transport.close()

    assert type(reply) is RerankWireExecuted
    assert (reply.request_id, reply.model_fingerprint, dict(reply.scores)) == (
        REQUEST_ID, MODEL, expected_scores,
    )
    assert [len(batch) for batch in calls] == sizes
    observed = tuple(pair for batch in calls for pair in batch)
    for pair, original, count in zip(observed, declared.pairs, count_observations, strict=True):
        raw = json.dumps([original.query, original.passage], ensure_ascii=True,
                         separators=(",", ":")).encode("utf-8")
        assert (pair.pair_id, pair.query, pair.passage) == (
            original.pair_id, original.query, original.passage,
        )
        assert pair.count is count
        assert count.count == 4 + len(original.passage.split())
        assert count.input_sha256 == hashlib.sha256(raw).hexdigest()
        assert count.mode == "pair"
        assert count.artifact_sha256 == definition.sha256
    assert all(repr(pair) == "ScoringPair()" for pair in observed)
    assert repr(result) == "ScoredWork()"
    with pytest.raises(FrozenInstanceError):
        observed[0].passage = MARKER
    with pytest.raises(TypeError):
        result.scores[observed[0].pair_id] = 0.0


def test_later_over_budget_pair_keeps_scorer_dormant(work, native_config):
    over_budget = RerankWirePair("private-over-budget", "hello", "café 世界 hello")
    pairs = (*work.wire.pairs[:3], over_budget)
    work = replace(work, wire=replace(work.wire, pairs=pairs))
    calls = []
    with pytest.raises(admission.PairBudgetExceeded) as error:
        _score(work, native_config, calls.append)
    assert (error.value.index, error.value.observed, error.value.limit) == (3, 7, 6)
    assert repr(error.value) == "PairBudgetExceeded('reranker pair budget exceeded')"
    assert calls == []


@pytest.mark.parametrize("change,refusal", [
    (lambda w: replace(w, wire=None), scoring.RerankScoringError),
    (lambda w: replace(w, request=object()), scoring.RerankScoringError),
    (lambda w: replace(w, request=replace(w.request, request_id=MARKER)),
     scoring.RerankScoringError),
    (lambda w: replace(w, request=replace(w.request, owner="uid:4294967296")),
     scoring.RerankScoringError),
    (lambda w: replace(w, request=replace(w.request, operation=MARKER)),
     scoring.RerankScoringError),
    (lambda w: replace(w, request=replace(w.request, deadline=time.monotonic() + 20)),
     scoring.RerankScoringError),
    (lambda w: replace(w, request=replace(w.request, deadline=True)),
     admission.PairOperationDeadline),
    (lambda w: replace(w, request=replace(w.request, deadline=10**400)),
     admission.PairOperationDeadline),
    (lambda w: replace(w, wire=replace(w.wire, deadline_seconds=True)), RerankWireError),
    (lambda w: replace(w, wire=replace(w.wire, deadline_seconds=float("nan"))), RerankWireError),
    (lambda w: replace(w, wire=replace(w.wire, pairs=list(w.wire.pairs))), RerankWireError),
    (lambda w: replace(w, wire=replace(w.wire, pairs=())), RerankWireError),
    (lambda w: replace(w, wire=replace(w.wire, pairs=(w.wire.pairs[0],) * (MAX_PAIRS + 1))),
     RerankWireError),
    (lambda w: replace(w, wire=replace(w.wire, pairs=(object(),))), RerankWireError),
    (lambda w: replace(w, wire=replace(w.wire, pairs=(w.wire.pairs[0],) * 2)),
     admission.PairValidationError),
    (lambda w: replace(w, wire=replace(w.wire, pairs=(RerankWirePair("p", "hello", "\ud800"),))),
     RerankWireError),
    (lambda w: replace(w, wire=replace(w.wire,
                       pairs=(RerankWirePair("p", "hello", "a" * (MAX_TEXT_CHARS + 1)),))),
     RerankWireError),
    (lambda w: replace(w, wire=replace(w.wire, model_fingerprint=OTHER_MODEL)),
     scoring.RerankScoringError),
    (lambda w: replace(w, wire=replace(w.wire, tokenizer_fingerprint=OTHER_MODEL)),
     scoring.RerankScoringError),
], ids=["wire-missing", "request-shape", "request-mismatch", "owner-shape", "operation-shape",
        "expanded-end", "end-bool", "end-overflow", "budget-bool", "budget-nan", "mutable-pairs",
        "empty",
        "pair-cap", "pair-shape", "duplicate-id", "utf8", "text-cap", "model", "tokenizer"])
def test_work_declaration_refusals_precede_native_effect(work, native_config, monkeypatch,
                                                        change, refusal):
    native_calls, score_calls = [], []
    monkeypatch.setattr(admission, "Session", lambda *args: native_calls.append(args))
    with pytest.raises(refusal) as error:
        _score(change(work), native_config, score_calls.append)
    assert MARKER not in repr(error.value)
    assert native_calls == score_calls == []


@pytest.mark.parametrize("overrides,refusal", [
    ({"batch_size": True}, scoring.RerankScoringError),
    ({"batch_size": 3}, scoring.RerankScoringError),
    ({"pair_limit": 0}, admission.PairValidationError),
    ({"runtime": object()}, scoring.RerankScoringError),
    ({"is_cancelled": None}, scoring.RerankScoringError),
    ({"score_batch": None}, scoring.RerankScoringError),
    ({"expected_model_fingerprint": OTHER_MODEL}, scoring.RerankScoringError),
])
def test_trusted_configuration_refusals_precede_admission(work, native_config, monkeypatch,
                                                         overrides, refusal):
    calls = []
    monkeypatch.setattr(admission, "admit_pairs", lambda *a, **kw: calls.append((a, kw)))
    with pytest.raises(refusal):
        _score(work, native_config, calls.append, **overrides)
    assert calls == []


@pytest.mark.parametrize("response", [
    lambda rows: rows[:1],
    lambda rows: (*rows, (MARKER, 1)),
    lambda rows: (rows[0], rows[0]),
    lambda rows: (rows[0], ("private-pair-4", 1)),
    lambda rows: (rows[0], (object(), 1)),
    lambda rows: (rows[0], [rows[1][0], 1]),
    lambda rows: iter(rows),
    lambda rows: (rows[0], (rows[1][0], True)),
    lambda rows: (rows[0], (rows[1][0], MARKER)),
    lambda rows: (rows[0], (rows[1][0], float("nan"))),
    lambda rows: (rows[0], (rows[1][0], float("inf"))),
    lambda rows: (rows[0], (rows[1][0], float("-inf"))),
    lambda rows: (rows[0], (rows[1][0], 10**400)),
], ids=["missing", "extra", "duplicate", "foreign-batch-id", "id-type", "row-type", "iterator",
        "bool", "score-type", "nan", "positive-inf", "negative-inf", "overflow"])
def test_malformed_second_batch_has_no_result_or_extra_calls(work, native_config, response):
    calls = []

    def score(batch):
        calls.append(tuple(pair.pair_id for pair in batch))
        rows = _scores(batch)
        return response(rows) if len(calls) == 2 else rows

    with pytest.raises(scoring.RerankScoringError) as error:
        _score(work, native_config, score)
    assert MARKER not in repr(error.value)
    assert calls == [work.wire.pair_ids[:2], work.wire.pair_ids[2:4]]


@pytest.mark.parametrize("check,scored", [(1, 0), (2, 0), (3, 1), (4, 1), (5, 2), (6, 2)])
@pytest.mark.parametrize("condition", ["deadline", "cancellation"])
def test_cooperative_cut_points_withhold_result(work, native_config, monkeypatch, condition,
                                                check, scored):
    work = replace(work, wire=replace(work.wire, pairs=work.wire.pairs[:3]))
    clock = work.deadline - 1
    monkeypatch.setattr(scoring, "_monotonic", lambda: clock)
    checks = 0
    calls = []

    def cancelled():
        nonlocal checks, clock
        checks += 1
        if checks == check and condition == "deadline":
            clock = work.deadline
        return checks == check and condition == "cancellation"

    def score(batch):
        calls.append(tuple(pair.pair_id for pair in batch))
        return _scores(batch)

    refusal = (admission.PairOperationDeadline if condition == "deadline"
               else scoring.RerankScoringCancelled)
    with pytest.raises(refusal):
        _score(work, native_config, score, is_cancelled=cancelled)
    assert checks == check
    assert calls == [work.wire.pair_ids[i * 2:i * 2 + 2] for i in range(scored)]


def test_second_batch_reaches_end_while_scoring(work, native_config, monkeypatch):
    clock = work.deadline - 1
    monkeypatch.setattr(scoring, "_monotonic", lambda: clock)
    calls = []

    def score(batch):
        nonlocal clock
        calls.append(tuple(pair.pair_id for pair in batch))
        if len(calls) == 2:
            clock = work.deadline
        return _scores(batch)

    with pytest.raises(admission.PairOperationDeadline):
        _score(work, native_config, score)
    assert calls == [work.wire.pair_ids[:2], work.wire.pair_ids[2:4]]


@pytest.mark.parametrize("raised", [KeyboardInterrupt, SystemExit, asyncio.CancelledError,
                                    CancelledError, InterruptedError, RuntimeError])
@pytest.mark.parametrize("source", ["batch", "observer"])
def test_callback_interruptions_propagate_and_other_failures_are_redacted(work, native_config,
                                                                          raised, source):
    failure = raised(MARKER)
    calls = []

    def fault(*args):
        calls.append(args)
        raise failure

    options = {"is_cancelled": fault} if source == "observer" else {"score_batch": fault}
    if raised is RuntimeError:
        with pytest.raises(scoring.RerankScoringError) as error:
            _score(work, native_config, _scores, **options)
        assert MARKER not in repr(error.value)
        assert error.value.__context__ is None
    else:
        with pytest.raises(raised) as error:
            _score(work, native_config, _scores, **options)
        assert error.value is failure
    assert len(calls) == 1


def test_non_boolean_cancellation_observation_is_refused(work, native_config):
    calls = []
    with pytest.raises(scoring.RerankScoringError, match="cancellation observation refused"):
        _score(work, native_config, calls.append, is_cancelled=lambda: 0)
    assert calls == []
