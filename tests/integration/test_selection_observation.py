"""Read-only pointer observations in disposable private snapshot namespaces."""

from contextlib import contextmanager
import fcntl
import os
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import raw_snapshot_selection as selector
from slaif_raggedized_helper.private_selection_observation import (
    SelectionObservation as State,
    compare_selection,
)

_OLD = "sha256:" + "a" * 64
_NEW = "sha256:" + "b" * 64
_OTHER = "sha256:" + "c" * 64
_PREVIOUS = selector._encode_enriched(1, _OLD)
_TARGET = selector._encode_enriched(2, _NEW)


@pytest.fixture
def root(tmp_path):
    root = tmp_path / "store"
    root.mkdir(mode=0o700)
    (root / "snapshots").mkdir(mode=0o700)
    return root


def _write_pointer(root, raw):
    path = root / "current.json"
    if path.exists():
        path.unlink()
    if raw is not None:
        path.write_bytes(raw)
        path.chmod(0o400)
    return path


def _compare(root, **changes):
    options = dict(
        expected_pointer_bytes=_PREVIOUS, candidate_snapshot_id=_NEW,
        expected_generation=2, end=monotonic() + 2.0,
    )
    return compare_selection(str(root), **(options | changes))


@pytest.mark.parametrize(("actual", "expected"), [
    (_PREVIOUS, State.PREVIOUS),
    (_TARGET, State.TARGET),
    (selector._encode_enriched(2, _OTHER), State.UNEXPECTED),
    (selector._encode_enriched(3, _NEW), State.UNEXPECTED),
    (None, State.UNEXPECTED),
    (selector._encode(2, _NEW), State.UNAVAILABLE),
    (_TARGET + b"\n", State.UNAVAILABLE),
    (b"x" * 513, State.UNAVAILABLE),
])
def test_exact_locked_observation_leaves_contents_unchanged(root, monkeypatch, actual, expected):
    pointer = _write_pointer(root, actual)
    (root / "snapshots" / "unrelated").write_bytes(b"synthetic unread data")
    reads = []
    read = selector.reader._read

    def pointer_only(owner, parent, name, *args, **kwargs):
        reads.append(name)
        return read(owner, parent, name, *args, **kwargs)

    monkeypatch.setattr(selector.reader, "_read", pointer_only)
    before = pointer.stat() if pointer.exists() else None
    assert _compare(root) is expected
    assert reads and set(reads) == {"current.json"}
    if actual is None:
        assert not pointer.exists()
    else:
        assert pointer.read_bytes() == actual
        assert selector.reader._signature(pointer.stat()) == selector.reader._signature(before)
    assert (root / "snapshots" / "unrelated").read_bytes() == b"synthetic unread data"


def test_first_selection_requires_established_namespace(root):
    options = dict(expected_pointer_bytes=None, expected_generation=1)
    assert _compare(root, **options) is State.PREVIOUS
    _write_pointer(root, selector._encode_enriched(1, _NEW))
    assert _compare(root, **options) is State.TARGET
    _write_pointer(root, selector._encode_enriched(1, _OTHER))
    assert _compare(root, **options) is State.UNEXPECTED
    (root / "snapshots").rmdir()
    _write_pointer(root, None)
    assert _compare(root, **options) is State.UNAVAILABLE
    assert list(root.iterdir()) == []


@pytest.mark.parametrize("changes", [
    {"expected_pointer_bytes": bytearray(_PREVIOUS)},
    {"expected_pointer_bytes": b""},
    {"expected_pointer_bytes": _PREVIOUS + b"\n"},
    {"expected_pointer_bytes": selector._encode(1, _OLD)},
    {"expected_pointer_bytes": selector._encode_enriched(2**63 - 1, _OLD)},
    {"expected_pointer_bytes": None},
    {"expected_generation": 1},
    {"expected_generation": True},
    {"expected_generation": 2.0},
    {"expected_generation": 2**63},
    {"candidate_snapshot_id": "sha256:" + "B" * 64},
    {"candidate_snapshot_id": None},
    {"end": True},
    {"end": float("nan")},
    {"end": float("inf")},
    {"end": 0.0},
])
def test_bad_expectation_never_opens_namespace(root, monkeypatch, changes):
    def unexpected(*args, **kwargs):
        pytest.fail("the invalid expectation reached namespace admission")

    monkeypatch.setattr(selector._Operation, "open", unexpected)
    assert _compare(root, **changes) is State.UNAVAILABLE
    assert _compare(root, end=monotonic() + 121.0) is State.UNAVAILABLE


@contextmanager
def _lock(root, mode):
    fd = os.open(root / "snapshots", os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, mode | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


def test_shared_lock_and_bounded_contention(root, monkeypatch):
    _write_pointer(root, _TARGET)
    with _lock(root, fcntl.LOCK_SH):
        assert _compare(root) is State.TARGET

    now = 100.0
    end = now + 0.03
    sleeps = []

    def advance(delay):
        nonlocal now
        assert len(sleeps) < 4 and 0 < delay <= 0.01
        sleeps.append(delay)
        now += delay

    clock = SimpleNamespace(monotonic=lambda: now, sleep=advance)
    monkeypatch.setattr(selector, "time", clock)
    with _lock(root, fcntl.LOCK_EX):
        assert _compare(root, end=end) is State.UNAVAILABLE
    assert len(sleeps) >= 3 and sum(sleeps) == pytest.approx(0.03)
    assert now == end
    assert (root / "current.json").read_bytes() == _TARGET


@pytest.mark.parametrize("drift", [
    "pointer", "same-bytes", "appeared", "namespace", "root", "read",
])
def test_locked_observation_refuses_drift_and_faults(root, monkeypatch, drift):
    initial = None if drift == "appeared" else _TARGET
    _write_pointer(root, initial)
    read = selector._Operation.pointer
    first = True

    def changed(op):
        nonlocal first
        value = read(op)
        if first:
            first = False
            if drift in {"pointer", "same-bytes", "appeared"}:
                replacement = root / "replacement"
                replacement.write_bytes(_PREVIOUS if drift == "pointer" else _TARGET)
                replacement.chmod(0o400)
                replacement.replace(root / "current.json")
            elif drift == "namespace":
                (root / "snapshots").rename(root / "retained")
                (root / "snapshots").mkdir(mode=0o700)
            elif drift == "root":
                root.rename(root.with_name("retained-root"))
                root.mkdir(mode=0o700)
                (root / "snapshots").mkdir(mode=0o700)
            else:
                raise OSError("synthetic pointer read fault")
        return value

    monkeypatch.setattr(selector._Operation, "pointer", changed)
    assert _compare(root) is State.UNAVAILABLE
    assert not first


def test_late_expiry_withholds_observed_state(root, monkeypatch):
    _write_pointer(root, _TARGET)
    end = monotonic() + 2.0
    cleanup = selector._Operation.cleanup

    def late(op):
        result = cleanup(op)
        monkeypatch.setattr(selector.time, "monotonic", lambda: end)
        return result

    monkeypatch.setattr(selector._Operation, "cleanup", late)
    assert _compare(root, end=end) is State.UNAVAILABLE


@pytest.mark.parametrize("interrupted", [False, True])
def test_ambiguous_close_is_local_and_preserves_first_interruption(root, monkeypatch, interrupted):
    _write_pointer(root, _TARGET)
    prior = object()
    monkeypatch.setattr(selector, "_pending", [prior])
    monkeypatch.setattr(selector.reader, "_pending", [])
    first = KeyboardInterrupt("synthetic pointer interruption")
    real_cleanup = selector._Operation.cleanup
    armed, close_calls = [], []

    class CloseProbe:
        def __getattr__(self, name):
            return getattr(os, name)

        def close(self, descriptor):
            os.close(descriptor)
            if descriptor in armed:
                close_calls.append(descriptor)
                if interrupted:
                    raise SystemExit("synthetic secondary close interruption")
                raise OSError("synthetic ambiguous close")

    def cleanup(op):
        armed.append(op.parent)
        return real_cleanup(op)

    def interrupted_read(op):
        raise first

    with monkeypatch.context() as patch:
        patch.setattr(selector.reader, "os", CloseProbe())
        patch.setattr(selector._Operation, "cleanup", cleanup)
        if interrupted:
            patch.setattr(selector._Operation, "pointer", interrupted_read)
            with pytest.raises(KeyboardInterrupt) as caught:
                _compare(root)
            assert caught.value is first
        else:
            assert _compare(root) is State.CLEANUP_PENDING
    original = selector._pending[1]
    assert selector._pending == [prior, original]
    assert original.owner.unknown == set(close_calls) and not original.owner.fds
    assert close_calls == armed and len(close_calls) == 1
    assert _compare(root) is State.TARGET
    assert selector._pending == [prior, original]
    assert (root / "current.json").read_bytes() == _TARGET
