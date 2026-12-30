"""Synthetic evidence for native pair admission through resident batch scoring."""

import asyncio
import os
import sys
import time
from concurrent.futures import CancelledError
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_rerank_forward as forward
from slaif_raggedized_helper import private_rerank_native_scoring as native_scoring
from slaif_raggedized_helper import private_rerank_scoring as scoring
from slaif_raggedized_helper import rerank_pair_admission as admission
from slaif_raggedized_helper import tokenizer_session as sessions
from slaif_raggedized_helper.rerank_local_transport import AdmittedWork
from slaif_raggedized_helper.rerank_request_ownership import Request
from slaif_raggedized_helper.rerank_wire import RerankWirePair, RerankWireRequest

from test_private_rerank_forward import RecordingClassifier, RecordingTorch, Tensor

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))
from test_native_tokenizers import make_native  # noqa: E402


MODEL = "sha256:" + "a" * 64
MARKER = "synthetic non-authoritative marker"
PAIRS = (
    RerankWirePair("synthetic-z", "hello", "café 世界"),
    RerankWirePair("synthetic-a", "café", "hello"),
    RerankWirePair("synthetic-m", "hello café", "世界"),
    RerankWirePair("synthetic-b", "世界", "café hello café"),
    RerankWirePair("synthetic-c", "hello", "hello"),
)
IDS = tuple(pair.pair_id for pair in PAIRS)
PAIR_LIMIT = 8
BATCH_CEILING = 2


@pytest.fixture
def native_config(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    return make(paths[1], role="reranker_pair"), runtime


@pytest.fixture
def work(native_config):
    definition, _ = native_config
    declared = RerankWireRequest(
        "synthetic-native-scoring", MODEL, "sha256:" + admission.definition_fingerprint(definition),
        12.0, PAIRS,
    )
    return AdmittedWork(Request(f"uid:{os.getuid()}", declared.request_id,
                                time.monotonic() + 10, "op-0000000001"), declared)


@pytest.fixture
def resident():
    framework = RecordingTorch()
    return RecordingClassifier(framework), framework


@pytest.fixture
def opened(monkeypatch):
    records = []

    class ObservedSession(sessions.Session):
        def __init__(self, definitions, runtime, operation_end):
            super().__init__(definitions, runtime, operation_end)
            self.encodings = []
            records.append((self, self._child, Path(self._tmp.name), operation_end))

        def _encode_reranker_pair(self, query, passage, *, limit):
            encoded = super()._encode_reranker_pair(query, passage, limit=limit)
            self.encodings.append((query, passage, limit, encoded))
            return encoded

    monkeypatch.setattr(native_scoring, "Session", ObservedSession)
    return records


def _not_cancelled():
    return False


def _scorer(work, native_config, resident, *, cancelled=_not_cancelled, **overrides):
    definition, runtime = native_config
    model, framework = resident
    options = dict(model=model, framework=framework, definition=definition, runtime=runtime,
                   pair_limit=PAIR_LIMIT, batch_ceiling=BATCH_CEILING, is_cancelled=cancelled)
    return native_scoring.native_rerank_scorer(work, **(options | overrides))


def _score(work, native_config, score_batch, *, cancelled=_not_cancelled):
    definition, runtime = native_config
    return scoring.score_admitted_work(
        work, expected_model_fingerprint=MODEL, definition=definition, runtime=runtime,
        pair_limit=PAIR_LIMIT, batch_size=BATCH_CEILING,
        is_cancelled=cancelled, score_batch=score_batch,
    )


def _assert_cleaned(opened, work):
    [(session, child, directory, end)] = opened
    assert end == work.deadline
    assert session._child is None and child.poll() is not None
    assert child.stdin.closed and child.stdout.closed
    assert not directory.exists()
    return session.encodings


def _model_calls(resident):
    return [event for event in resident[1].events if event[0] == "model"]


def test_native_scoring_preserves_complete_ids_masks_and_raw_scores(
    work, native_config, resident, opened, monkeypatch,
):
    model, framework = resident
    expected_scores = ((-1.25, 2.5), (0.0, -3.25), (4.5,))
    logits = iter(expected_scores)
    original = framework.record

    def record(event):
        original(event)
        if event[0] == "model":
            values = next(logits)
            model.logits = Tensor(framework, [[value] for value in values], (len(values), 1),
                                  framework.float16, model.weights[0].device)

    monkeypatch.setattr(framework, "record", record)
    rows = []
    with _scorer(work, native_config, resident) as score_batch:
        assert not opened

        def capture(batch):
            result = score_batch(batch)
            assert type(result) is tuple
            rows.append(result)
            return result

        result = _score(work, native_config, capture)
        with pytest.raises(scoring.RerankScoringError, match="context closed"):
            score_batch(())

    assert rows == [((IDS[0], -1.25), (IDS[1], 2.5)), ((IDS[2], 0.0), (IDS[3], -3.25)),
                    ((IDS[4], 4.5),)]
    assert result.request is work.request
    assert result.model_fingerprint == MODEL
    assert result.tokenizer_fingerprint == work.wire.tokenizer_fingerprint
    assert tuple(result.scores.items()) == tuple(row for batch in rows for row in batch)
    assert _model_calls(resident) == [
        ("model", ((1, 3, 2, 2, 4, 0, 2), (1, 4, 2, 2, 3, 2, 1)),
         ((1, 1, 1, 1, 1, 1, 1), (1, 1, 1, 1, 1, 1, 0))),
        ("model", ((1, 3, 4, 2, 2, 0, 2, 1), (1, 0, 2, 2, 4, 3, 4, 2)),
         ((1, 1, 1, 1, 1, 1, 1, 0), (1, 1, 1, 1, 1, 1, 1, 1))),
        ("model", ((1, 3, 2, 2, 3, 2),), ((1, 1, 1, 1, 1, 1),)),
    ]
    assert [(query, passage, limit, encoding.count.count)
            for query, passage, limit, encoding in _assert_cleaned(opened, work)] == [
        (pair.query, pair.passage, PAIR_LIMIT, length)
        for pair, length in zip(PAIRS, (7, 6, 7, 8, 6), strict=True)
    ]


@pytest.mark.parametrize("field", ["model_fingerprint", "tokenizer_fingerprint"])
def test_wrong_wire_identity_keeps_native_scoring_dormant(
    work, native_config, resident, opened, field,
):
    work = replace(work, wire=replace(work.wire, **{field: "sha256:" + "b" * 64}))
    with _scorer(work, native_config, resident) as score_batch:
        with pytest.raises(scoring.RerankScoringError, match="identity mismatch"):
            _score(work, native_config, score_batch)
    assert not opened and not resident[1].events


def test_changed_native_definition_refuses_before_forward(work, native_config, resident, opened):
    different = replace(native_config[0], preprocessing="synthetic-alternate")
    with _scorer(work, native_config, resident, definition=different) as score_batch:
        with pytest.raises(scoring.RerankScoringError, match="batch scoring refused"):
            _score(work, native_config, score_batch)
    assert len(_assert_cleaned(opened, work)) == 1
    assert not resident[1].events


@pytest.mark.parametrize(("field", "value"), [
    ("count", 7), ("count", 6.0), ("artifact_sha256", "0" * 64),
    ("backend_version", "0.0.0"), ("role", "bge_body"), ("model_revision", MARKER),
    ("preprocessing", MARKER), ("input_sha256", "0" * 64), ("mode", "single"),
    ("serialization", MARKER),
])
def test_altered_later_count_refuses_the_whole_batch(work, native_config, resident, opened,
                                                     field, value):
    with _scorer(work, native_config, resident) as score_batch:
        def altered(batch):
            first, second = batch
            return score_batch((first, replace(second, count=replace(second.count,
                                                                     **{field: value}))))

        with pytest.raises(scoring.RerankScoringError, match="batch scoring refused") as caught:
            _score(work, native_config, altered)
        assert MARKER not in repr(caught.value) and caught.value.__context__ is None
        assert len(_assert_cleaned(opened, work)) == 2
        with pytest.raises(scoring.RerankScoringError, match="context closed"):
            score_batch(())
    assert not resident[1].events


@pytest.mark.parametrize(("field", "value"), [("pair_id", "synthetic-foreign"),
                                             ("query", "hello"), ("passage", "café")])
def test_altered_batch_input_withholds_prior_batch_and_closes_session(
    work, native_config, resident, opened, field, value,
):
    with _scorer(work, native_config, resident) as score_batch:
        def altered(batch):
            if batch[0].pair_id == IDS[2]:
                return score_batch((batch[0], replace(batch[1], **{field: value})))
            return score_batch(batch)

        with pytest.raises(scoring.RerankScoringError, match="batch scoring refused"):
            _score(work, native_config, altered)
    assert len(_model_calls(resident)) == 1
    assert len(_assert_cleaned(opened, work)) == 2


@pytest.mark.parametrize("shape", ["short", "mutable"])
def test_native_count_must_match_complete_immutable_encoding(
    work, native_config, resident, opened, monkeypatch, shape,
):
    encode = sessions.Session._encode_reranker_pair

    def encoded(*args, **kwargs):
        result = encode(*args, **kwargs)
        if args[1:3] == (PAIRS[1].query, PAIRS[1].passage):
            ids = result.ids[:-1] if shape == "short" else list(result.ids)
            return replace(result, ids=ids)
        return result

    monkeypatch.setattr(sessions.Session, "_encode_reranker_pair", encoded)
    with _scorer(work, native_config, resident) as score_batch:
        with pytest.raises(scoring.RerankScoringError, match="batch scoring refused"):
            _score(work, native_config, score_batch)
    assert len(_assert_cleaned(opened, work)) == 2
    assert not resident[1].events


@pytest.mark.parametrize("condition", ["expiry", "cancellation"])
@pytest.mark.parametrize("cut", ["before-admission", "during-encoding", "during-forward"])
def test_cooperative_stops_withhold_output_and_limit_model_calls(
    work, native_config, resident, opened, monkeypatch, condition, cut,
):
    stopped = False

    def clock():
        return work.deadline if stopped and condition == "expiry" else time.monotonic()

    def cancelled():
        return stopped and condition == "cancellation"

    def stop():
        nonlocal stopped
        stopped = True

    monkeypatch.setattr(scoring, "_monotonic", clock)
    monkeypatch.setattr(forward, "time", SimpleNamespace(monotonic=clock))
    if cut == "during-encoding":
        encode = sessions.Session._encode_reranker_pair

        def encoded(*args, **kwargs):
            result = encode(*args, **kwargs)
            if args[1:3] == (PAIRS[2].query, PAIRS[2].passage):
                stop()
            return result

        monkeypatch.setattr(sessions.Session, "_encode_reranker_pair", encoded)
    elif cut == "during-forward":
        framework = resident[1]
        original = framework.record

        def record(event):
            original(event)
            if event[0] == "model" and len(_model_calls(resident)) == 2:
                stop()

        monkeypatch.setattr(framework, "record", record)

    expected = (
        admission.PairOperationDeadline if condition == "expiry" else scoring.RerankScoringCancelled
    )
    with _scorer(work, native_config, resident, cancelled=cancelled) as score_batch:
        if cut == "before-admission":
            stop()
        with pytest.raises(expected):
            _score(work, native_config, score_batch, cancelled=cancelled)
    if cut == "before-admission":
        assert not opened and not resident[1].events
    else:
        count = 3 if cut == "during-encoding" else 4
        assert len(_assert_cleaned(opened, work)) == count
        assert len(_model_calls(resident)) == count - 2
        assert len([event for event in resident[1].events if event[0] == "convert"]) == (
            2 if cut == "during-forward" and condition == "cancellation" else 1
        )


def test_expiry_during_final_tokenizer_cleanup_withholds_all_scores(
    work, native_config, resident, opened, monkeypatch,
):
    closed = False
    original = sessions.Session.close

    def close(session):
        nonlocal closed
        original(session)
        if opened and session is opened[0][0]:
            closed = True

    monkeypatch.setattr(sessions.Session, "close", close)
    monkeypatch.setattr(scoring, "_monotonic",
                        lambda: work.deadline if closed else time.monotonic())
    with _scorer(work, native_config, resident) as score_batch:
        with pytest.raises(admission.PairOperationDeadline):
            _score(work, native_config, score_batch)
    assert len(_assert_cleaned(opened, work)) == len(PAIRS)
    assert len(_model_calls(resident)) == 3


@pytest.mark.parametrize(("stage", "exception"), [
    ("tokenizer", KeyboardInterrupt), ("model", KeyboardInterrupt),
    ("convert", InterruptedError), ("model", asyncio.CancelledError),
    ("observer", CancelledError), ("inference-exit", SystemExit),
])
def test_interruption_preserves_identity_and_cleans_up(
    work, native_config, resident, opened, monkeypatch, stage, exception,
):
    failure = exception(MARKER)
    framework = resident[1]
    original_read = sessions.Session._read

    def read(self, *args):
        if len(args) == 2:
            raise failure
        return original_read(self, *args)

    def cancelled():
        if stage == "observer" and opened:
            raise failure
        return False

    if stage == "tokenizer":
        monkeypatch.setattr(sessions.Session, "_read", read)
    elif stage != "observer":
        framework.fail_at = stage
        framework.failure = failure

    with pytest.raises(exception) as caught, _scorer(
        work, native_config, resident, cancelled=cancelled,
    ) as score_batch:
        _score(work, native_config, score_batch, cancelled=cancelled)
    assert caught.value is failure
    assert len(_model_calls(resident)) == (0 if stage in ("tokenizer", "observer") else 1)
    assert not framework.inference and not framework.autocast_disabled
    _assert_cleaned(opened, work)


def test_abandoned_scoring_context_closes_the_live_tokenizer(
    work, native_config, resident, opened,
):
    with _scorer(work, native_config, resident) as score_batch:
        def failed_callback(batch):
            score_batch(batch)
            assert opened[0][1].poll() is None
            raise RuntimeError(MARKER)

        with pytest.raises(scoring.RerankScoringError, match="batch scoring refused") as caught:
            _score(work, native_config, failed_callback)
        assert MARKER not in repr(caught.value) and caught.value.__context__ is None
    with pytest.raises(scoring.RerankScoringError, match="context closed"):
        score_batch(())
    assert len(_model_calls(resident)) == 1
    assert len(_assert_cleaned(opened, work)) == 2
