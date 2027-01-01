"""Private observation storage with the actual record codec and Derived Store."""

from dataclasses import replace
from hashlib import sha256
from time import monotonic

import pytest

from slaif_raggedized_helper import derived_store
from slaif_raggedized_helper import private_page_observation_store as storage
from slaif_raggedized_helper.private_online_page_image import OriginalPageImageBinding
from slaif_raggedized_helper.private_page_observation_record import PageWork, encode_observation
from slaif_raggedized_helper.private_page_transcription import PageObservation
from slaif_raggedized_helper.private_page_transcription_output import PageTranscription
from slaif_raggedized_helper.private_page_transcription_request import (
    build_page_transcription_request,
)
from slaif_raggedized_helper.schema import Capability, ModelIdentity, UsageMetrics, fingerprint

_MARKER = "synthetic-non-authoritative-marker"
_FAILURE = "private page observation store refused"


@pytest.fixture
def prepared():
    binding = OriginalPageImageBinding(
        "sha256:" + "1" * 64, "2" * 64, 2, 612, 792, "synthetic-renderer", "3" * 64,
    )
    model = ModelIdentity(
        name="synthetic-observation-ž", adapter="gateway-responses", revision="synthetic-v1",
        declared_capabilities=frozenset({Capability.TEXT, Capability.VISION, Capability.JSON_MODE}),
    )
    work = PageWork(
        binding=binding,
        model=model,
        backend_fingerprint="sha256:" + "4" * 64,
        projector_fingerprint="sha256:" + "5" * 64,
        producer_fingerprint="sha256:" + "6" * 64,
        scope_fingerprint="sha256:" + "7" * 64,
    )
    request = build_page_transcription_request(
        binding, request_id="synthetic-review", model=model,
        max_output_tokens=64, deadline_seconds=5.0,
    )
    result = PageObservation(
        binding=binding,
        request_id=request.request_id,
        transcription=PageTranscription(("  Pretok: 3,50 L/min  ", "Oznaka: [unreadable]"), True),
        backend_fingerprint=work.backend_fingerprint,
        model=model,
        projector_fingerprint=work.projector_fingerprint,
        prompt_fingerprint=fingerprint(request.items[0].text),
        usage=UsageMetrics(output_tokens=0),
    )
    return work, result


@pytest.fixture
def stored(tmp_path, prepared):
    with derived_store.Store(tmp_path) as store:
        manifest_id = storage.publish_observation(store, *prepared)
        assert not store._closed
    return tmp_path, manifest_id


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded fixture reached an unexpected storage operation")


def _read(root, manifest_id, work, *, authorize=lambda *_: True, **overrides):
    options = dict(end=monotonic() + 10.0, authorize=authorize)
    return storage.read_observation(str(root), manifest_id, work, **(options | overrides))


def _fixed(caught):
    assert caught.value.args == (_FAILURE,)
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.fixture
def closes(monkeypatch):
    closed = []
    ordinary_close = derived_store.Store.close

    def close(store):
        closed.append(store)
        ordinary_close(store)

    monkeypatch.setattr(derived_store.Store, "close", close)
    return closed


@pytest.mark.parametrize("with_usage", [False, True])
def test_exact_publication_and_reopen_after_clean_close(tmp_path, prepared, closes, with_usage):
    work, result = prepared
    if not with_usage:
        result = replace(result, usage=None)
    metadata, member = encode_observation(work, result)
    with derived_store.Store(tmp_path) as writer:
        digest = storage.publish_observation(writer, work, result)
        assert not writer._closed
        snapshot = writer.load(digest)
        assert sha256(snapshot.manifest).hexdigest() == digest
        assert snapshot.members == (derived_store.Member("transcription", member),)
        assert metadata in snapshot.manifest
    assert closes == [writer]
    end = monotonic() + 10
    authorized = []

    def authorize(current, deadline):
        assert current is work and deadline is end
        authorized.append(len(closes))
        if len(authorized) == 2:
            assert closes[-1]._closed and not closes[-1]._pending
        return True

    reopened = _read(tmp_path, digest, work, authorize=authorize, end=end)
    assert authorized == [1, 2] and len(closes) == 2
    assert closes[-1]._existing and closes[-1]._end is end
    assert type(reopened) is PageObservation
    assert reopened == result and reopened.binding == work.binding
    assert reopened.binding is not work.binding
    assert repr(reopened).find(result.transcription.lines[0]) == -1


@pytest.mark.parametrize("field,value", [
    ("root", "relative"), ("root", "/"), ("root", "/synthetic/../store"),
    ("manifest_id", "x" * 64), ("manifest_id", "A" * 64),
    ("manifest_id", "sha256:" + "1" * 64), ("manifest_id", b"1" * 64),
    ("work", None), ("authorize", None),
    ("end", 0.0), ("end", 1), ("end", float("inf")), ("end", 10 ** 30.0),
])
def test_bad_entry_refuses_before_authority_or_storage(prepared, monkeypatch, field, value):
    monkeypatch.setattr(derived_store.Store, "_open_existing", _unexpected)
    options = dict(root="/synthetic/store", manifest_id="1" * 64, work=prepared[0],
                   end=monotonic() + 10, authorize=_unexpected)
    options[field] = value
    with pytest.raises(ValueError) as caught:
        storage.read_observation(**options)
    _fixed(caught)


@pytest.mark.parametrize("denial", [False, 1, None])
def test_initial_denial_does_not_open_or_create(tmp_path, prepared, monkeypatch, denial):
    root = tmp_path / "existing-only"
    monkeypatch.setattr(derived_store.Store, "_open_existing", _unexpected)
    with pytest.raises(ValueError) as caught:
        _read(root, "1" * 64, prepared[0], authorize=lambda *_: denial)
    _fixed(caught)
    assert not root.exists()


@pytest.mark.parametrize("case", ["missing_id", "wrong_producer", "wrong_scope", "wrong_original"])
def test_missing_manifest_or_mismatched_work_does_not_release(
    stored, prepared, closes, case,
):
    root, digest = stored
    work, _ = prepared
    if case == "missing_id":
        digest = "f" * 64
    elif case == "wrong_producer":
        work = replace(work, producer_fingerprint="sha256:" + "f" * 64)
    elif case == "wrong_scope":
        work = replace(work, scope_fingerprint="sha256:" + "f" * 64)
    else:
        binding = replace(work.binding, source_revision="sha256:" + "f" * 64)
        work = replace(work, binding=binding)
    auth = []

    def authorize(*args):
        auth.append(args)
        return True

    with pytest.raises(ValueError) as caught:
        _read(root, digest, work, authorize=authorize)
    _fixed(caught)
    assert len(auth) == len(closes) == 1 and closes[0]._closed


@pytest.mark.parametrize("case", ["withdrawn", "expired", "changed_scope", "changed_model"])
@pytest.mark.parametrize("phase", ["entry", "release"])
def test_authority_mutation_withdrawal_or_expiry_prevents_release(
    stored, prepared, closes, monkeypatch, case, phase,
):
    root, digest = stored
    work, _ = prepared
    calls = []
    end = monotonic() + 10

    def authorize(current, cutoff):
        calls.append(cutoff)
        assert current is work and cutoff is end
        if phase == "release" and len(calls) == 1:
            return True
        if phase == "release":
            assert len(closes) == 1 and closes[0]._closed and not closes[0]._pending
        if case == "withdrawn":
            return False
        if case == "expired":
            monkeypatch.setattr(storage, "monotonic", lambda: end)
        elif case == "changed_scope":
            object.__setattr__(current, "scope_fingerprint", "sha256:" + "f" * 64)
        else:
            object.__setattr__(current.model, "revision", "synthetic-changed-revision")
        return True

    with pytest.raises(ValueError) as caught:
        _read(root, digest, work, authorize=authorize, end=end)
    _fixed(caught)
    assert len(calls) == (2 if phase == "release" else 1)
    assert len(closes) == (1 if phase == "release" else 0)


@pytest.mark.parametrize("names", [(), ("other",), ("transcription", "other")])
def test_wrong_member_set_refuses_before_decode(tmp_path, prepared, monkeypatch, names):
    work, result = prepared
    metadata, member = encode_observation(work, result)
    with derived_store.Store(tmp_path) as writer:
        members = tuple(derived_store.Member(name, member) for name in names)
        digest = writer.publish(metadata, members)
    monkeypatch.setattr(storage, "decode_observation", _unexpected)
    with pytest.raises(ValueError) as caught:
        _read(tmp_path, digest, work)
    _fixed(caught)


@pytest.mark.parametrize("kind", ["manifest", "member"])
def test_corrupt_storage_refuses_with_clean_settlement(stored, prepared, closes, kind):
    root, digest = stored
    work, result = prepared
    if kind == "manifest":
        path = root / "derived/v1/manifests" / digest
    else:
        _, member = encode_observation(work, result)
        path = root / "derived/v1/objects" / sha256(member).hexdigest()
    raw = path.read_bytes()
    path.chmod(0o600)
    path.write_bytes(bytes([raw[0] ^ 1]) + raw[1:])
    path.chmod(0o400)
    with pytest.raises(ValueError) as caught:
        _read(root, digest, work)
    _fixed(caught)
    assert len(closes) == 1 and closes[0]._closed and not closes[0]._pending


def test_busy_existing_store_refuses_and_closes_once(stored, prepared, monkeypatch, closes):
    root, digest = stored
    real_load = derived_store.Store.load

    def busy_load(store, manifest_id):
        assert store._existing and store._read_guard.acquire(blocking=False)
        try:
            return real_load(store, manifest_id)
        finally:
            store._read_guard.release()

    monkeypatch.setattr(derived_store.Store, "load", busy_load)
    with pytest.raises(ValueError) as caught:
        _read(root, digest, prepared[0])
    _fixed(caught)
    assert len(closes) == 1 and closes[0]._closed


@pytest.mark.parametrize("boundary", ["open", "load", "decode", "close"])
def test_ordinary_faults_refuse_under_one_close(stored, prepared, monkeypatch, boundary):
    root, digest = stored
    real_close = derived_store.Store.close
    closed = []

    def fail(*args, **kwargs):
        raise OSError(_MARKER)

    def close(store):
        real_close(store)
        closed.append(store)
        if boundary == "close":
            fail()

    monkeypatch.setattr(derived_store.Store, "close", close)
    if boundary == "open":
        monkeypatch.setattr(derived_store.Store, "_open_existing", fail)
    elif boundary == "load":
        monkeypatch.setattr(derived_store.Store, "load", fail)
    elif boundary == "decode":
        monkeypatch.setattr(storage, "decode_observation", fail)
    with pytest.raises(ValueError) as caught:
        _read(root, digest, prepared[0])
    _fixed(caught)
    assert len(closed) == (0 if boundary == "open" else 1)


def test_load_interruption_survives_close_fault_and_prevents_final_authority(
    stored, prepared, monkeypatch,
):
    root, digest = stored
    interrupt = KeyboardInterrupt(_MARKER)
    real_close = derived_store.Store.close
    closed = []
    calls = []

    def load(*args):
        raise interrupt

    def close(store):
        real_close(store)
        closed.append(store)
        raise OSError(_MARKER)

    def authorize(*args):
        calls.append(args)
        return True

    monkeypatch.setattr(derived_store.Store, "load", load)
    monkeypatch.setattr(derived_store.Store, "close", close)
    with pytest.raises(KeyboardInterrupt) as caught:
        _read(root, digest, prepared[0], authorize=authorize)
    assert caught.value is interrupt and len(calls) == len(closed) == 1
    assert closed[0]._closed


def test_close_expiry_refuses_before_final_authority(stored, prepared, monkeypatch):
    root, digest = stored
    real_close = derived_store.Store.close
    end = monotonic() + 10
    calls = []
    closed = []

    def close(store):
        real_close(store)
        closed.append(store)
        monkeypatch.setattr(storage, "monotonic", lambda: end)

    def authorize(*args):
        calls.append(args)
        return True

    monkeypatch.setattr(derived_store.Store, "close", close)
    with pytest.raises(ValueError) as caught:
        _read(root, digest, prepared[0], authorize=authorize, end=end)
    _fixed(caught)
    assert len(calls) == len(closed) == 1


def test_publication_requires_exact_writable_store(stored, prepared, monkeypatch):
    root, _ = stored
    with derived_store.Store(root) as closed:
        pass
    with derived_store.Store._open_existing(str(root), end=monotonic() + 10.0) as existing:
        monkeypatch.setattr(storage, "encode_observation", _unexpected)
        for store in (closed, existing, object()):
            with pytest.raises(ValueError) as caught:
                storage.publish_observation(store, *prepared)
            _fixed(caught)
        assert not existing._closed
