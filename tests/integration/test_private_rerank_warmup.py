"""Synthetic maximum-shape warmup through the isolated native tokenizer."""

import time
from concurrent.futures import CancelledError
from dataclasses import replace
from functools import partial
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import native_tokenizers as native
from slaif_raggedized_helper import private_rerank_forward as forward
from slaif_raggedized_helper import private_rerank_warmup as warmup
from slaif_raggedized_helper import rerank_pair_admission as admission
from slaif_raggedized_helper import rerank_request_ownership as ownership
from slaif_raggedized_helper import tokenizer_session as sessions
from slaif_raggedized_helper.private_rerank_operation import RerankDeviceCompletionError

from test_private_rerank_forward import RecordingClassifier, RecordingTorch, Tensor
from test_private_rerank_native_scoring import make_native

MARKER = "synthetic non-authoritative marker"


@pytest.fixture
def resident(monkeypatch, tmp_path):
    paths, runtime, make = make_native(tmp_path)
    definition = make(paths[1], role="reranker_pair")
    framework = RecordingTorch()
    model = RecordingClassifier(framework)
    end = time.monotonic() + 8
    clock = SimpleNamespace(monotonic=time.monotonic)
    monkeypatch.setattr(forward, "time", clock)
    observed = SimpleNamespace(opened=[], encodings=[], confirmed=0)

    class ObservedSession(sessions.Session):
        on_close = None

        def __init__(self, definitions, runtime, operation_end):
            super().__init__(definitions, runtime, operation_end)
            observed.opened.append((self, self._child, Path(self._tmp.name), operation_end))

        def _encode_reranker_pair(self, query, passage, *, limit):
            encoded = super()._encode_reranker_pair(query, passage, limit=limit)
            observed.encodings.append((query, passage, limit, encoded))
            return encoded

        def close(self):
            super().close()
            if self.on_close is not None:
                self.on_close()

    monkeypatch.setattr(warmup, "Session", ObservedSession)

    def assert_cleaned():
        session, child, directory, opened_end = observed.opened[-1]
        assert opened_end == end and session._child is None
        assert child.poll() is not None and child.stdin.closed and child.stdout.closed
        assert not directory.exists()

    def expire():
        clock.monotonic = lambda: end

    def confirm():
        assert_cleaned()
        assert not framework.inference and not framework.autocast_disabled
        observed.confirmed += 1
        return True

    def run(*, pair_limit=768, **overrides):
        options = dict(query="hello", passage="café " * (pair_limit - 5),
                       definition=definition, runtime=runtime, pair_limit=pair_limit,
                       batch_ceiling=2, operation_end=end, model=model, framework=framework,
                       confirm_device_completion=confirm)
        return warmup.warm_resident_reranker(**(options | overrides))

    return SimpleNamespace(
        run=run, observed=observed, model=model, framework=framework, expire=expire,
        confirm=confirm, assert_cleaned=assert_cleaned, session_class=ObservedSession,
        definition=definition,
    )


def _model_calls(resident):
    return [event for event in resident.framework.events if event[0] == "model"]


@pytest.mark.parametrize("pair_limit", [768, 1280])
@pytest.mark.parametrize("batch_ceiling", [1, 2, 4, 8])
def test_native_specials_fill_the_entire_batch_in_one_forward(
    resident, pair_limit, batch_ceiling,
):
    assert resident.run(pair_limit=pair_limit, batch_ceiling=batch_ceiling) is None
    expected_ids = (1, 3, 2, 2) + (4,) * (pair_limit - 5) + (2,)
    [(query, passage, limit, encoding)] = resident.observed.encodings
    assert (query, passage) == ("hello", "café " * (pair_limit - 5))
    assert limit == encoding.count.count == len(encoding.ids) == pair_limit
    assert encoding.count.mode == "pair" and encoding.count.artifact_sha256 == (
        resident.definition.sha256
    )
    assert encoding.ids == expected_ids
    assert _model_calls(resident) == [
        ("model", (expected_ids,) * batch_ceiling, ((1,) * pair_limit,) * batch_ceiling),
    ]
    assert [event[0] for event in resident.framework.events].count("tolist") == 1
    assert len(resident.observed.opened) == resident.observed.confirmed == 1


@pytest.mark.parametrize("delta", [-1, 1], ids=["short", "over-limit"])
def test_wrong_native_shape_closes_session_before_device_effect(resident, delta):
    error = warmup.RerankWarmupError if delta < 0 else native.TokenizerError
    with pytest.raises(error):
        resident.run(passage="café " * (763 + delta))
    resident.assert_cleaned()
    assert not resident.framework.events and resident.observed.confirmed == 0


@pytest.mark.parametrize("field,value", [
    ("pair_limit", 1281), ("batch_ceiling", True), ("batch_ceiling", 3),
    ("query", (3,)), ("query", "x" * 100001), ("passage", "\ud800"),
    ("confirm_device_completion", None),
])
def test_invalid_configuration_or_fixture_refuses_before_setup(resident, field, value):
    with pytest.raises(warmup.RerankWarmupError):
        resident.run(**{field: value})
    assert not resident.observed.opened and not resident.framework.events


def test_mismatched_definition_refuses_before_forward(resident):
    with pytest.raises(native.TokenizerError, match="tokenizer session refused"):
        resident.run(definition=replace(resident.definition, sha256="0" * 64))
    assert not resident.observed.opened and not resident.framework.events


@pytest.mark.parametrize("end", [0, float("inf"), float("nan"), True])
def test_expired_or_invalid_end_refuses_before_setup(resident, end):
    with pytest.raises(admission.PairOperationDeadline):
        resident.run(operation_end=end)
    assert not resident.observed.opened and not resident.framework.events


def test_deadline_after_cleanup_refuses_before_forward(resident, monkeypatch):
    monkeypatch.setattr(resident.session_class, "on_close",
                        staticmethod(resident.expire))
    with pytest.raises(forward.RerankForwardDeadline):
        resident.run()
    resident.assert_cleaned()
    assert not resident.framework.events and resident.observed.confirmed == 0


@pytest.mark.parametrize("stage", ["parameters", "model", "inference-exit", "confirmation"])
def test_deadline_during_or_after_forward_still_observes_physical_completion(
    resident, monkeypatch, stage,
):
    record_original = resident.framework.record

    def record(event):
        record_original(event)
        if event[0] == stage:
            resident.expire()

    def confirm():
        if stage == "confirmation":
            resident.expire()
        return resident.confirm()

    monkeypatch.setattr(resident.framework, "record", record)
    with pytest.raises(forward.RerankForwardDeadline):
        resident.run(confirm_device_completion=confirm)
    assert len(_model_calls(resident)) == (0 if stage == "parameters" else 1)
    assert resident.observed.confirmed == 1


@pytest.mark.parametrize("values,shape", [
    ([[1.0]], (1, 1)), ([[1.0], [float("nan")]], (2, 1)),
    ([[1.0], [float("inf")]], (2, 1)),
])
def test_invalid_output_refuses_warmth_after_confirming_completion(resident, values, shape):
    model, framework = resident.model, resident.framework
    model.logits = Tensor(framework, values, shape, framework.float16, model.weights[0].device)
    with pytest.raises(forward.RerankForwardError, match="forward output refused"):
        resident.run()
    assert len(_model_calls(resident)) == resident.observed.confirmed == 1


def test_cleanup_failure_refuses_before_forward(resident, monkeypatch):
    def fault():
        raise OSError(MARKER)

    monkeypatch.setattr(resident.session_class, "on_close", staticmethod(fault))
    with pytest.raises(warmup.RerankWarmupError, match="tokenizer cleanup refused") as caught:
        resident.run()
    assert MARKER not in str(caught.value)
    resident.assert_cleaned()
    assert not resident.framework.events and resident.observed.confirmed == 0


def test_encoding_interruption_keeps_identity_when_cleanup_also_fails(resident, monkeypatch):
    failure = KeyboardInterrupt(MARKER)

    def encoding_fault(*args, **kwargs):
        raise failure

    def cleanup_fault():
        raise OSError(MARKER)

    monkeypatch.setattr(resident.session_class, "_encode_reranker_pair", encoding_fault)
    monkeypatch.setattr(resident.session_class, "on_close", staticmethod(cleanup_fault))
    with pytest.raises(KeyboardInterrupt) as caught:
        resident.run()
    assert caught.value is failure
    resident.assert_cleaned()
    assert not resident.framework.events and resident.observed.confirmed == 0


@pytest.mark.parametrize("stage", ["tensor", "model"])
@pytest.mark.parametrize("error_type", [OSError, InterruptedError, KeyboardInterrupt])
def test_forward_fault_confirms_once_and_preserves_interruption(resident, stage, error_type):
    failure = error_type(MARKER)
    resident.framework.fail_at = stage
    resident.framework.failure = failure
    expected = forward.RerankForwardError if error_type is OSError else error_type
    with pytest.raises(expected) as caught:
        resident.run()
    if error_type is OSError:
        assert MARKER not in str(caught.value)
    else:
        assert caught.value is failure
    assert resident.observed.confirmed == 1


@pytest.mark.parametrize("outcome", [False, 1, OSError, CancelledError, InterruptedError],
                         ids=["false", "truthy", "fault", "cancelled", "interrupted"])
def test_unconfirmed_observer_keeps_completion_uncertain_after_expiry(resident, outcome):
    failure = outcome(MARKER) if isinstance(outcome, type) else None

    def confirm():
        resident.confirm()
        resident.expire()
        if failure is not None:
            raise failure
        return outcome

    if outcome in (CancelledError, InterruptedError):
        with pytest.raises(outcome) as caught:
            resident.run(confirm_device_completion=confirm)
        assert caught.value is failure
        uncertainty = caught.value.__cause__
    else:
        with pytest.raises(RerankDeviceCompletionError) as caught:
            resident.run(confirm_device_completion=confirm)
        uncertainty = caught.value
    assert type(uncertainty) is RerankDeviceCompletionError
    assert str(uncertainty) == "reranker device completion unconfirmed"
    assert resident.observed.confirmed == 1


def test_forward_interruption_keeps_identity_when_completion_is_uncertain(resident):
    failure = InterruptedError(MARKER)
    resident.framework.fail_at = "model"
    resident.framework.failure = failure

    def confirm():
        resident.confirm()
        raise OSError(MARKER)

    with pytest.raises(InterruptedError) as caught:
        resident.run(confirm_device_completion=confirm)
    assert caught.value is failure
    assert type(failure.__cause__) is RerankDeviceCompletionError
    assert resident.observed.confirmed == 1


@pytest.mark.parametrize("refusal", ["short-pair", "unconfirmed"])
def test_actual_owner_publishes_warmth_only_after_normal_completion(resident, refusal):
    collaborator = SimpleNamespace(start=lambda _: None, cancel=lambda _: None,
                                   stop=lambda: None, warm=resident.run)
    owner = ownership.RerankRequestOwner(max_pending=1, max_inflight=1, clock=time.monotonic,
                                         collaborator=collaborator)
    assert owner.status == "running" and not owner.readiness()

    def confirm():
        assert owner.status == "running" and not owner.readiness()
        return resident.confirm()

    collaborator.warm = partial(resident.run, confirm_device_completion=confirm)
    assert owner.warm() is None
    assert owner.status == "warmed" and owner.readiness()

    def uncertain():
        confirm()
        return False

    completion_failures = []

    def warm_with_uncertain_completion():
        try:
            resident.run(confirm_device_completion=uncertain)
        except RerankDeviceCompletionError as error:
            completion_failures.append(error)
            raise

    collaborator.warm = (partial(resident.run, passage="café") if refusal == "short-pair"
                         else warm_with_uncertain_completion)
    assert owner.warm() == ownership.Refused(ownership.REF_WARM_FAILED)
    assert owner.status == "running" and not owner.readiness()
    assert len(_model_calls(resident)) == (1 if refusal == "short-pair" else 2)
    assert len(completion_failures) == (0 if refusal == "short-pair" else 1)
