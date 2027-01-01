"""Private warmup evidence with real isolated children and synthetic CPU execution."""

import json
import threading
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_online_serving_encoder_warmup as warmup
from slaif_raggedized_helper.isolated_cpu_embedding import IsolatedCPUEmbeddingSession
from slaif_raggedized_helper.private_evaluate_encoder_input import load_approved
from slaif_raggedized_helper.private_online_serving_encoder import ServingResidentEncoder
from slaif_raggedized_helper.query_embedding import ResidentQueryEncoder
from test_private_online_serving_encoder import _serving_world


def _end():
    return time.monotonic() + 29.0


def _claimed(reference, end):
    """The actual destination at the claim seam, with composition outside this test."""
    destination = ServingResidentEncoder(reference, end)
    destination._claimed = True
    return destination


def _refusal():
    return pytest.raises(
        warmup.ServingEncoderWarmupError,
        match="^private serving encoder warmup unavailable$",
    )


class _Interrupt(BaseException):
    pass


@pytest.fixture
def prepared(tmp_path, monkeypatch):
    world = _serving_world(tmp_path, monkeypatch)
    owner = warmup.ServingEncoderWarmup()
    try:
        yield owner, world, str(world["enc_path"])
    finally:
        owner.close()


def test_standalone_warmup_transfers_once_and_destination_releases(prepared, monkeypatch):
    owner, _, reference = prepared
    observed = []
    real_init = ResidentQueryEncoder.__init__
    real_enter = ResidentQueryEncoder.__enter__
    read_end = _end()
    clock = time.monotonic

    def load_witness(ref, end):
        observed.append(("read", ref, end))
        return load_approved(ref, end)

    def init_witness(self, *args, **kwargs):
        observed.append(("init", self))
        real_init(self, *args, **kwargs)

    def enter_witness(self):
        assert owner._encoder is self
        assert self._fixed_end is None
        observed.append(("enter", self))
        entered = real_enter(self)
        # The read clock has reached its cutoff by the standalone entry return.
        monkeypatch.setattr(
            warmup.encoder_input, "time", SimpleNamespace(monotonic=lambda: read_end)
        )
        return entered

    def unexpected(*args, **kwargs):
        pytest.fail("warmup uses standalone startup and performs no query")

    monkeypatch.setattr(warmup.encoder_input, "load_approved", load_witness)
    monkeypatch.setattr(ResidentQueryEncoder, "__init__", init_witness)
    monkeypatch.setattr(ResidentQueryEncoder, "__enter__", enter_witness)
    monkeypatch.setattr(ResidentQueryEncoder, "_init_fixed_end", unexpected)
    monkeypatch.setattr(ResidentQueryEncoder, "encode_query", unexpected)
    monkeypatch.setattr(ResidentQueryEncoder, "_encode_expected_identity_admitted", unexpected)

    owner.warm(reference, read_end=read_end)
    monkeypatch.setattr(warmup.encoder_input, "time", SimpleNamespace(monotonic=clock))
    encoder = owner._encoder
    assert type(encoder) is ResidentQueryEncoder
    session = encoder.cleanup_owner
    assert type(session) is IsolatedCPUEmbeddingSession
    worker = session._worker._child
    tokenizer = session._tokenizer._child
    stage = session._token_definition.artifact.parent
    assert worker.poll() is None and tokenizer.poll() is None
    assert stage.is_dir()

    end = _end()
    destination = _claimed(reference, end)
    try:
        assert owner.transfer_to(destination) is None
        assert destination.encoder is encoder
        assert encoder.cleanup_owner is session
        assert session._worker._child is worker
        assert session._tokenizer._child is tokenizer
        assert observed == [
            ("read", reference, read_end),
            ("init", encoder),
            ("enter", encoder),
            ("read", reference, end),
        ]
        assert observed[0][2] is read_end
        assert observed[3][2] is end
        with _refusal():
            owner.transfer_to(_claimed(reference, end))
        with _refusal():
            owner.warm(reference, read_end=read_end)
        owner.close()
        assert worker.poll() is None and tokenizer.poll() is None
    finally:
        destination.release()
    assert encoder._state == session._state == "closed"
    assert worker.poll() is not None and tokenizer.poll() is not None
    assert not stage.exists()


def test_transfer_refuses_changed_inputs_and_unclaimed_destination(prepared):
    owner, world, reference = prepared
    owner.warm(reference, read_end=_end())
    encoder = owner._encoder
    destination = _claimed(reference, _end())

    declaration = world["enc_path"]
    original = declaration.read_bytes()
    another = declaration.with_name("another.json")
    another.write_bytes(original)
    another.chmod(0o400)
    with _refusal():
        owner.transfer_to(_claimed(str(another), _end()))
    with _refusal():
        owner.transfer_to(ServingResidentEncoder(reference, _end()))

    changed = json.loads(original)
    changed["worker_policy"]["max_rows"] -= 1
    declaration.chmod(0o600)
    declaration.write_text(json.dumps(changed))
    declaration.chmod(0o400)
    assert load_approved(reference, _end()).declaration.worker_policy.max_rows == 7
    with _refusal():
        owner.transfer_to(destination)
    assert destination.encoder is None and owner._encoder is encoder

    declaration.chmod(0o600)
    declaration.write_bytes(original)
    declaration.chmod(0o400)
    world["manifest_path"].write_bytes(world["raw"] + b"\n")
    assert load_approved(reference, _end()).manifest == world["raw"] + b"\n"
    with _refusal():
        owner.transfer_to(destination)
    assert destination.encoder is None and owner._encoder is encoder
    assert encoder._state == "open"


def test_invalid_and_late_ends_refuse_before_start_or_attachment(prepared, monkeypatch):
    owner, _, reference = prepared
    for bad_end in (None, True, 30, float("nan"), float("inf"), time.monotonic(), _end() + 2.0):
        refused = warmup.ServingEncoderWarmup()
        with _refusal():
            refused.warm(reference, read_end=bad_end)
        assert refused._encoder is None
        refused.close()

    with monkeypatch.context() as patch:
        def controlled_late_load(ref, end):
            result = load_approved(ref, end)
            patch.setattr(warmup.encoder_input, "time", SimpleNamespace(monotonic=lambda: end))
            return result

        patch.setattr(warmup.encoder_input, "load_approved", controlled_late_load)
        refused = warmup.ServingEncoderWarmup()
        with _refusal():
            refused.warm(reference, read_end=_end())
        assert refused._encoder is None
        refused.close()

    owner.warm(reference, read_end=_end())
    for bad_end in (None, 30, float("nan"), time.monotonic(), _end() + 2.0):
        destination = _claimed(reference, bad_end)
        with _refusal():
            owner.transfer_to(destination)
        assert destination.encoder is None

    destination = _claimed(reference, _end())
    encoder = owner._encoder
    check = encoder._check

    def late_check():
        check()
        monkeypatch.setattr(
            warmup.encoder_input, "time", SimpleNamespace(monotonic=lambda: destination.end)
        )

    monkeypatch.setattr(encoder, "_check", late_check)
    with _refusal():
        owner.transfer_to(destination)
    assert destination.encoder is None and owner._encoder is encoder


def test_unused_closed_and_concurrently_busy_owners_refuse(prepared, monkeypatch):
    owner, _, reference = prepared
    destination = _claimed(reference, _end())
    closed = warmup.ServingEncoderWarmup()
    with _refusal():
        closed.transfer_to(destination)
    closed.close()
    closed.close()
    with _refusal():
        closed.warm(reference, read_end=_end())

    reading = threading.Event()
    release = threading.Event()
    errors = []

    def obstructed_read(*args):
        reading.set()
        assert release.wait(5)
        raise OSError("synthetic read fault")

    def attempt():
        try:
            owner.warm(reference, read_end=_end())
        except BaseException as error:
            errors.append(error)

    monkeypatch.setattr(warmup.encoder_input, "load_approved", obstructed_read)
    thread = threading.Thread(target=attempt)
    thread.start()
    try:
        assert reading.wait(5)
        with _refusal():
            owner.warm(reference, read_end=_end())
        with _refusal():
            owner.transfer_to(destination)
        with _refusal():
            owner.close()
    finally:
        release.set()
        thread.join(5)
    assert not thread.is_alive()
    assert len(errors) == 1 and type(errors[0]) is warmup.ServingEncoderWarmupError
    assert errors[0].__cause__ is errors[0].__context__ is None
    with _refusal():
        owner.warm(reference, read_end=_end())
    assert destination.encoder is owner._encoder is None


def test_transfer_requires_same_process_open_state_and_live_worker(prepared, monkeypatch):
    owner, _, reference = prepared
    owner.warm(reference, read_end=_end())
    encoder = owner._encoder
    session = encoder.cleanup_owner
    destination = _claimed(reference, _end())
    with monkeypatch.context() as patch:
        patch.setattr(warmup, "os", SimpleNamespace(getpid=lambda: owner._pid + 1))
        with _refusal():
            owner.transfer_to(destination)
        with _refusal():
            owner.close()
    with session._lock, _refusal():
        owner.transfer_to(destination)
    with monkeypatch.context() as patch:
        patch.setattr(session, "_policy_snapshot", ())
        with _refusal():
            owner.transfer_to(destination)
    with monkeypatch.context() as patch:
        patch.setattr(session._worker._child, "poll", lambda: 1)
        with _refusal():
            owner.transfer_to(destination)
    with monkeypatch.context() as patch:
        patch.setattr(session._worker, "_deadline", time.monotonic())
        with _refusal():
            owner.transfer_to(destination)
    session.close()
    with _refusal():
        owner.transfer_to(destination)
    encoder.close()
    with _refusal():
        owner.transfer_to(destination)
    assert destination.encoder is None and owner._encoder is encoder


def test_entry_interrupt_keeps_owner_and_pending_close_is_retried(prepared, monkeypatch):
    owner, _, reference = prepared
    interrupted = _Interrupt()
    enter = ResidentQueryEncoder.__enter__

    def interrupted_entry(self):
        enter(self)
        raise interrupted

    monkeypatch.setattr(ResidentQueryEncoder, "__enter__", interrupted_entry)
    with pytest.raises(_Interrupt) as caught:
        owner.warm(reference, read_end=_end())
    assert caught.value is interrupted
    encoder = owner._encoder
    session = encoder.cleanup_owner
    assert encoder._state == "open"
    with _refusal():
        owner.transfer_to(_claimed(reference, _end()))

    with encoder._lock, _refusal():
        owner.close()
    assert owner._encoder is encoder
    assert session._worker._child.poll() is None

    close_interrupted = _Interrupt()

    def interrupted_close():
        raise close_interrupted

    worker = session._worker
    with monkeypatch.context() as patch:
        patch.setattr(worker, "close", interrupted_close)
        with pytest.raises(_Interrupt) as caught:
            owner.close()
        assert caught.value is close_interrupted
        assert owner._encoder is encoder
        assert session._worker is worker
        assert worker._child.poll() is None
        assert session._stage is not None

    owner.close()
    assert worker._child is None
    assert session._tokenizer is session._worker is session._stage is owner._encoder is None
    monkeypatch.setattr(worker, "close", lambda: pytest.fail("settled close is inert"))
    owner.close()


@pytest.mark.parametrize("attached", [False, True])
def test_transfer_interrupt_preserves_custody_at_attachment(prepared, monkeypatch, attached):
    owner, _, reference = prepared
    owner.warm(reference, read_end=_end())
    encoder = owner._encoder
    destination = _claimed(reference, _end())
    interrupted = _Interrupt()
    set_field = ServingResidentEncoder.__setattr__

    def interrupted_attachment(self, name, value):
        if self is destination and name == "encoder":
            if attached:
                set_field(self, name, value)
            raise interrupted
        set_field(self, name, value)

    monkeypatch.setattr(ServingResidentEncoder, "__setattr__", interrupted_attachment)
    try:
        with pytest.raises(_Interrupt) as caught:
            owner.transfer_to(destination)
        assert caught.value is interrupted
        if attached:
            assert destination.encoder is encoder and owner._encoder is None
            owner.close()
            assert encoder._state == "open"
        else:
            assert destination.encoder is None and owner._encoder is encoder
    finally:
        destination.release()
