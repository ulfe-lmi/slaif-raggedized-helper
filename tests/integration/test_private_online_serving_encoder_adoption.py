"""Bounded handoff tests with a scoped sibling stand-in and real encoder custody.

The resident fixture uses an isolated synthetic CPU worker. It loads no model
package or weights. The test-local sibling represents the handoff contract.
"""

import sys
import time
from types import ModuleType, SimpleNamespace

import pytest
from test_private_online_serving_encoder import _retained_identity_refs, _serving_world

from slaif_raggedized_helper import private_online_serving_encoder as serving
from slaif_raggedized_helper.query_embedding import ResidentQueryEncoder

_WARMUP_MODULE = "slaif_raggedized_helper.private_online_serving_encoder_warmup"
_REFUSAL = "private serving resident encoder unavailable"
_REFERENCE = "synthetic-approved-encoder.json"


class _Interruption(BaseException):
    pass


def _unexpected(*args, **kwargs):
    pytest.fail("unexpected call during serving handoff")


def _assert_refused(call, *, normalized=True):
    with pytest.raises(serving.ServingResidentEncoderError) as caught:
        call()
    error = caught.value
    assert str(error) == _REFUSAL
    assert error.__cause__ is None
    assert error.__context__ is None
    assert error.__suppress_context__ is normalized
    return error


@pytest.fixture
def warmup_type(monkeypatch):
    class ServingEncoderWarmup:
        def __init__(self, handoff):
            self.handoff = handoff
            self.destinations = []

        def transfer_to(self, destination):
            assert type(destination) is serving.ServingResidentEncoder
            assert destination._claimed is True
            assert destination.encoder is None
            self.destinations.append(destination)
            self.handoff(destination)

        close = _unexpected

    sibling = ModuleType(_WARMUP_MODULE)
    sibling.ServingEncoderWarmup = ServingEncoderWarmup
    monkeypatch.setitem(sys.modules, _WARMUP_MODULE, sibling)
    return ServingEncoderWarmup


@pytest.fixture
def prepared_encoder(tmp_path, monkeypatch):
    world = _serving_world(tmp_path, monkeypatch)
    record = serving.encoder_input.load_approved(str(world["enc_path"]), time.monotonic() + 30.0)
    declaration = record.declaration
    encoder = ResidentQueryEncoder(
        record.manifest,
        declaration.artifact_root,
        declaration.definition,
        declaration.tokenizer_definition,
        declaration.inventory_id,
        declaration.tokenizer_runtime,
        declaration.cpu_runtime,
        worker_policy=declaration.worker_policy,
    )
    with encoder:
        yield encoder


@pytest.fixture
def no_cold_path(monkeypatch):
    monkeypatch.setattr(serving.encoder_input, "load_approved", _unexpected)
    monkeypatch.setattr(ResidentQueryEncoder, "_init_fixed_end", _unexpected)
    monkeypatch.setattr(ResidentQueryEncoder, "__enter__", _unexpected)
    monkeypatch.setattr(ResidentQueryEncoder, "encode_query", _unexpected)
    monkeypatch.setattr(ResidentQueryEncoder, "_encode_expected_identity_admitted", _unexpected)


def test_handoff_acquires_once_and_releases_the_attached_encoder(
    prepared_encoder, no_cold_path, warmup_type
):
    end = time.monotonic() + 30.0
    owner = serving.ServingResidentEncoder(_REFERENCE, end)

    def handoff(destination):
        assert destination.encoder_declaration is _REFERENCE
        assert destination.end is end
        destination.encoder = prepared_encoder

    warmup = warmup_type(handoff)
    assert owner.bind_warmup(warmup) is None
    assert not warmup.destinations
    assert owner.encoder is None
    owner.release()
    assert prepared_encoder._state == "open"

    assert owner.acquire() is owner
    assert warmup.destinations == [owner]
    assert owner.encoder is prepared_encoder
    assert prepared_encoder._state == "open"
    _assert_refused(owner.acquire, normalized=False)
    _assert_refused(lambda: owner.bind_warmup(warmup))
    assert warmup.destinations == [owner]

    session = prepared_encoder.cleanup_owner
    owner.release()
    assert prepared_encoder._state == session._state == "closed"
    assert session._tokenizer is session._worker is session._stage is None
    owner.release()


def test_binding_requires_an_exact_warmup_and_fresh_empty_destination(warmup_type, no_cold_path):
    class DerivedWarmup(warmup_type):
        pass

    owner = serving.ServingResidentEncoder(_REFERENCE, time.monotonic() + 30.0)
    duck = SimpleNamespace(transfer_to=_unexpected)
    for wrong_warmup in (None, duck, DerivedWarmup(_unexpected)):
        _assert_refused(lambda: owner.bind_warmup(wrong_warmup))

    occupied = serving.ServingResidentEncoder(_REFERENCE, owner.end)
    occupied.encoder = object()
    original = occupied.encoder
    _assert_refused(lambda: occupied.bind_warmup(warmup_type(_unexpected)))
    assert occupied.encoder is original

    warmup = warmup_type(lambda destination: None)
    owner.bind_warmup(warmup)
    _assert_refused(lambda: owner.bind_warmup(warmup))
    _assert_refused(lambda: owner.bind_warmup(warmup_type(_unexpected)))
    assert not warmup.destinations
    _assert_refused(owner.acquire)
    assert warmup.destinations == [owner]


def test_binding_refuses_when_the_optional_sibling_is_unavailable(monkeypatch, no_cold_path):
    monkeypatch.setitem(sys.modules, _WARMUP_MODULE, None)
    owner = serving.ServingResidentEncoder(_REFERENCE, time.monotonic() + 30.0)
    _assert_refused(lambda: owner.bind_warmup(object()))
    assert owner.encoder is None
    assert owner._claimed is False


@pytest.mark.parametrize("end", [100.0, 130.01, float("nan"), 120], ids=[
    "spent", "over-ceiling", "not-finite", "wrong-type"
])
def test_initial_end_refusal_does_not_attempt_handoff(end, monkeypatch, no_cold_path, warmup_type):
    monkeypatch.setattr(serving, "time", SimpleNamespace(monotonic=lambda: 100.0))
    owner = serving.ServingResidentEncoder(_REFERENCE, end)
    warmup = warmup_type(_unexpected)
    owner.bind_warmup(warmup)
    _assert_refused(owner.acquire)
    _assert_refused(owner.acquire, normalized=False)
    _assert_refused(lambda: owner.bind_warmup(warmup))
    assert not warmup.destinations
    assert owner.encoder is None


def test_handoff_refusal_preserves_caller_cleanup_before_attachment(
    prepared_encoder, no_cold_path, warmup_type
):
    fault = OSError("synthetic handoff detail")

    def refused(destination):
        raise fault

    owner = serving.ServingResidentEncoder(_REFERENCE, time.monotonic() + 30.0)
    warmup = warmup_type(refused)
    owner.bind_warmup(warmup)
    error = _assert_refused(owner.acquire)
    assert _retained_identity_refs(error, fault) == []
    _assert_refused(owner.acquire, normalized=False)
    owner.release()

    assert warmup.destinations == [owner]
    assert owner.encoder is None
    assert prepared_encoder._state == "open"
    prepared_encoder.close()
    assert prepared_encoder._state == "closed"


def test_handoff_requires_nominal_attachment(warmup_type, no_cold_path):
    class DerivedEncoder(ResidentQueryEncoder):
        close = _unexpected

    def wrong_attachment(destination):
        destination.encoder = object.__new__(DerivedEncoder)

    owner = serving.ServingResidentEncoder(_REFERENCE, time.monotonic() + 30.0)
    warmup = warmup_type(wrong_attachment)
    owner.bind_warmup(warmup)
    _assert_refused(owner.acquire)
    assert warmup.destinations == [owner]
    assert owner.encoder is None
    owner.release()


def test_handoff_at_original_end_rolls_back(
    monkeypatch, prepared_encoder, no_cold_path, warmup_type
):
    clock = SimpleNamespace(now=100.0)
    monkeypatch.setattr(serving, "time", SimpleNamespace(monotonic=lambda: clock.now))
    owner = serving.ServingResidentEncoder(_REFERENCE, 130.0)

    def late(destination):
        destination.encoder = prepared_encoder
        clock.now = 130.0

    warmup = warmup_type(late)
    owner.bind_warmup(warmup)
    _assert_refused(owner.acquire)
    _assert_refused(owner.acquire, normalized=False)
    assert warmup.destinations == [owner]
    assert owner.encoder is prepared_encoder
    assert prepared_encoder._state == prepared_encoder.cleanup_owner._state == "closed"
    owner.release()


def test_failed_handoff_keeps_pending_close_reachable(prepared_encoder, no_cold_path, warmup_type):
    def failed(destination):
        destination.encoder = prepared_encoder
        raise OSError("synthetic handoff detail after attachment")

    owner = serving.ServingResidentEncoder(_REFERENCE, time.monotonic() + 30.0)
    warmup = warmup_type(failed)
    owner.bind_warmup(warmup)
    session = prepared_encoder.cleanup_owner
    assert prepared_encoder._lock.acquire(blocking=False)
    try:
        _assert_refused(owner.acquire)
        assert warmup.destinations == [owner]
        assert owner.encoder is prepared_encoder
        assert prepared_encoder._state == session._state == "open"
        _assert_refused(owner.release)
        assert session._worker is not None
    finally:
        prepared_encoder._lock.release()
    owner.release()
    assert prepared_encoder._state == session._state == "closed"
    assert session._tokenizer is session._worker is session._stage is None


@pytest.mark.parametrize("handoff_interrupted", [False, True], ids=[
    "cleanup-interrupted", "handoff-and-cleanup-interrupted"
])
def test_handoff_preserves_the_first_interruption(
    handoff_interrupted, monkeypatch, prepared_encoder, no_cold_path, warmup_type
):
    handoff_fault = _Interruption() if handoff_interrupted else OSError("synthetic handoff detail")
    cleanup_fault = _Interruption()

    def interrupted(destination):
        destination.encoder = prepared_encoder
        raise handoff_fault

    def interrupted_close():
        raise cleanup_fault

    owner = serving.ServingResidentEncoder(_REFERENCE, time.monotonic() + 30.0)
    warmup = warmup_type(interrupted)
    owner.bind_warmup(warmup)
    with monkeypatch.context() as patch:
        patch.setattr(prepared_encoder, "close", interrupted_close)
        with pytest.raises(_Interruption) as caught:
            owner.acquire()
    assert caught.value is (handoff_fault if handoff_interrupted else cleanup_fault)
    assert warmup.destinations == [owner]
    assert owner.encoder is prepared_encoder
    assert prepared_encoder._state == "open"
    owner.release()
    assert prepared_encoder._state == prepared_encoder.cleanup_owner._state == "closed"
