"""Focused ownership witnesses for the private online serving store pair."""
import contextlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import hashlib
import inspect
import os
import time

import pytest

from slaif_raggedized_helper import derived_store
from slaif_raggedized_helper import private_online_serving_stores as pair_owner
from slaif_raggedized_helper.source_admission import AdmissionError, OriginalStore
from test_structured_text_composition import create_store  # noqa: E402

TEXT = ("# Heading\n\n" + "alpha beta gamma delta. " * 600).encode("utf8")
PAYLOAD = b"derived witness payload " * 400
FIXED = "existing store pair unavailable"
ORIG_SUBS = ("", "blobs", "revisions")
DERIV_SUBS = ("", "derived", "derived/v1", "derived/v1/objects", "derived/v1/manifests")
# The deliberate custody amendment admits only the one
# synchronization primitive of the bounded reservation: the bare
# thread-start tokens stay banned along with every other transport,
# worker and process token.
FORBIDDEN = (
    "Thread(",
    "start_new_thread(",
    "Process(",
    "subprocess",
    "urllib",
    "http.client",
    "requests",
    "signal",
    "socket.socket(",
    "listen(",
    "bind(",
    "accept(",
    "Popen(",
    "fork(",
)


@contextlib.contextmanager
def monkeypatch_close(fn):
    # The bounded os.close interception for the interruption witnesses.
    real = os.close
    os.close = fn
    try:
        yield
    finally:
        os.close = real



def fd_count():
    # The enumeration's own directory fd targets /proc/self/fd and is not custody work.
    count = 0
    for name in os.listdir("/proc/self/fd"):
        try:
            if os.readlink(f"/proc/self/fd/{name}") != "/proc/self/fd":
                count += 1
        except OSError:
            continue
    return count


def namespace(root, subs):
    tree = []
    for sub in subs:
        path = root + ("/" + sub if sub else "")
        try:
            fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        except FileNotFoundError:
            # Absent layout components are a stable marker in the namespace tuple.
            tree.append(None)
            continue
        try:
            st = os.fstat(fd)
            with os.scandir(path) as entries:
                listed = sorted(
                    (
                        entry.name,
                        entry.stat(follow_symlinks=False).st_ino,
                        entry.stat(follow_symlinks=False).st_mode,
                        entry.stat(follow_symlinks=False).st_mtime_ns,
                        entry.stat(follow_symlinks=False).st_ctime_ns,
                    )
                    for entry in entries
                )
            tree.append(
                (
                    st.st_dev,
                    st.st_ino,
                    st.st_mode,
                    st.st_mtime_ns,
                    st.st_ctime_ns,
                    tuple(listed),
                )
            )
        finally:
            os.close(fd)
    return tuple(tree)


def build_existing_pair(tmp_path):
    """Create pre-existing original and derived artifacts, then release the writers."""
    writer, revisions = create_store(tmp_path, TEXT.decode("utf8"))
    try:
        original_root = str(writer.root)
        revision_id = revisions[0].revision_id
    finally:
        writer.close()
    derived_root = str(tmp_path / "derived")
    (tmp_path / "derived").mkdir(mode=0o700)
    derived_writer = derived_store.Store(derived_root)
    try:
        ident = derived_writer.publish(b"{}", (derived_store.Member("data", PAYLOAD),))
    finally:
        derived_writer.close()
    # Prime the owner's deferred import before any custody baseline: on
    # Python 3.14 the first existing-only open lazily imports numpy, whose
    # ctypes machinery keeps one process-owned descriptor on the interpreter
    # binary that is not custody work of the store pair.
    primed = OriginalStore._open_existing(original_root, end=time.monotonic() + 15.0)
    primed.close()
    return original_root, revision_id, derived_root, ident


def spy_existing_opens(monkeypatch, captures):
    original_calls = []
    derived_calls = []
    real_original_open = OriginalStore._open_existing
    real_derived_open = derived_store.Store._open_existing

    def spy_original(_cls, root, *, end):
        original_calls.append((root, end))
        store = real_original_open(root, end=end)
        captures["original"] = store
        return store

    def spy_derived(_cls, root, *, end):
        derived_calls.append((root, end))
        store = real_derived_open(root, end=end)
        captures["derived"] = store
        return store

    monkeypatch.setattr(OriginalStore, "_open_existing", classmethod(spy_original))
    monkeypatch.setattr(derived_store.Store, "_open_existing", classmethod(spy_derived))
    return original_calls, derived_calls


class armed_clock:
    def __init__(self):
        self.now = time.monotonic()

    def __call__(self):
        return self.now

    def advance(self, delta):
        self.now += delta


def test_public_surface_and_origin():
    module_path = Path(pair_owner.__file__).resolve()
    assert module_path.name == "private_online_serving_stores.py"
    assert module_path.parent.name == "slaif_raggedized_helper"
    assert pair_owner.__all__ == [
        "ExistingStorePair",
        "SearchStoreCustody",
        "StorePairError",
    ]
    assert issubclass(pair_owner.StorePairError, ValueError)
    assert not hasattr(pair_owner, "open_existing_store_pair")
    assert list(inspect.signature(pair_owner.ExistingStorePair.__init__).parameters) == [
        "self",
        "end",
    ]
    assert list(inspect.signature(pair_owner.ExistingStorePair.acquire).parameters) == [
        "self",
        "original_root",
        "derived_root",
    ]
    assert list(inspect.signature(pair_owner.ExistingStorePair.release).parameters) == [
        "self",
    ]
    assert list(inspect.signature(pair_owner.SearchStoreCustody.__init__).parameters) == [
        "self",
    ]
    assert list(inspect.signature(pair_owner.SearchStoreCustody.reserve).parameters) == [
        "self",
    ]
    assert list(inspect.signature(pair_owner.SearchStoreCustody.attach).parameters) == [
        "self",
        "pair",
    ]
    assert list(inspect.signature(pair_owner.SearchStoreCustody.settle).parameters) == [
        "self",
    ]
    assert list(inspect.signature(pair_owner.SearchStoreCustody.retry_release).parameters) == [
        "self",
    ]


def test_module_source_keeps_the_bounded_scan():
    source = Path(pair_owner.__file__).resolve().read_text("utf8")
    for token in FORBIDDEN:
        assert token not in source
    # The deliberate amendment admits only the one synchronization
    # primitive of the bounded custody reservation, with no thread
    # start and no transport or worker machinery.
    assert "import threading" in source
    assert source.count("threading.") == 1
    assert "threading.Lock()" in source


def test_malformed_or_spent_end_is_refused_before_any_typed_open(tmp_path, monkeypatch):
    original_root, _revision_id, derived_root, _ident = build_existing_pair(tmp_path)
    original_before = namespace(original_root, ORIG_SUBS)
    derived_before = namespace(derived_root, DERIV_SUBS)
    baseline = fd_count()
    captures = {}
    original_calls, derived_calls = spy_existing_opens(monkeypatch, captures)
    now = time.monotonic()
    for bad in (now - 5.0, "60", float("inf"), 60, True, now + 31.0, now + 121.0):
        owner = pair_owner.ExistingStorePair(bad)
        with pytest.raises(pair_owner.StorePairError, match=FIXED):
            owner.acquire(original_root, derived_root)
        assert owner.original is None and owner.derived is None
        # The already claimed owner refuses a repeated acquisition before
        # changing any state.
        with pytest.raises(pair_owner.StorePairError, match=FIXED):
            owner.acquire(original_root, derived_root)
    assert original_calls == [] and derived_calls == [] and captures == {}
    assert namespace(original_root, ORIG_SUBS) == original_before
    assert namespace(derived_root, DERIV_SUBS) == derived_before
    assert fd_count() == baseline
    # A successful acquisition claims the owner: a repeated acquisition is
    # refused before any further typed open.
    end = time.monotonic() + 15.0
    owner = pair_owner.ExistingStorePair(end)
    pair = owner.acquire(original_root, derived_root)
    try:
        with pytest.raises(pair_owner.StorePairError, match=FIXED):
            owner.acquire(original_root, derived_root)
        assert original_calls == [(original_root, end)]
        assert derived_calls == [(derived_root, end)]
    finally:
        pair.release()
    # A genuine first-open layout refusal is likewise refused with nothing bound.
    bad_root = tmp_path / "bare-root"
    bad_root.mkdir(mode=0o700)
    open_base = fd_count()
    bound = dict(captures)
    end3 = time.monotonic() + 15.0
    owner = pair_owner.ExistingStorePair(end3)
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        owner.acquire(str(bad_root), derived_root)
    assert owner.original is None and owner.derived is None
    assert len(original_calls) == 2 and original_calls[1] == (str(bad_root), end3)
    assert derived_calls == [(derived_root, end)]
    # The failed first open bound nothing new onto the shared captures.
    assert captures == bound
    assert fd_count() == open_base


def test_positive_acquisition_reads_and_clean_release(tmp_path, monkeypatch):
    original_root, revision_id, derived_root, ident = build_existing_pair(tmp_path)
    original_before = namespace(original_root, ORIG_SUBS)
    derived_before = namespace(derived_root, DERIV_SUBS)
    baseline = fd_count()
    mkdirs = []
    fsyncs = []
    real_mkdir = os.mkdir
    real_fsync = os.fsync

    def count_mkdir(*args, **kwargs):
        mkdirs.append(1)
        return real_mkdir(*args, **kwargs)

    def count_fsync(fd):
        fsyncs.append(fd)
        return real_fsync(fd)

    monkeypatch.setattr(os, "mkdir", count_mkdir)
    monkeypatch.setattr(os, "fsync", count_fsync)
    captures = {}
    original_calls, derived_calls = spy_existing_opens(monkeypatch, captures)
    end = time.monotonic() + 15.0
    owner = pair_owner.ExistingStorePair(end)
    pair = owner.acquire(original_root, derived_root)
    try:
        assert pair is owner
        assert type(pair) is pair_owner.ExistingStorePair
        assert type(pair.original) is OriginalStore and pair.original is captures["original"]
        assert type(pair.derived) is derived_store.Store and pair.derived is captures["derived"]
        assert pair.end is end and pair.original._end is end and pair.derived._end is end
        assert original_calls == [(original_root, end)]
        assert derived_calls == [(derived_root, end)]
        assert len(pair.original._owner.fds) == 3 and len(pair.derived._owner.fds) == 5
        assert fd_count() == baseline + 8
        record, blob = pair.original.read_verified(revision_id, max_bytes=len(TEXT))
        assert record.revision_id == revision_id and blob == TEXT
        snapshot = pair.derived.load(ident)
        assert hashlib.sha256(snapshot.manifest).hexdigest() == ident
        assert tuple(member.name for member in snapshot.members) == ("data",)
        assert tuple(member.data for member in snapshot.members) == (PAYLOAD,)
        # Clean close is derived then original, witnessed on the held objects.
        order = []
        real_derived_close = pair.derived.close
        real_original_close = pair.original.close
        pair.derived.close = lambda: (order.append("derived"), real_derived_close())[-1]
        pair.original.close = lambda: (order.append("original"), real_original_close())[-1]
        try:
            pair.release()
            assert order == ["derived", "original"]
        finally:
            pair.derived.close = real_derived_close
            pair.original.close = real_original_close
    finally:
        pair.release()
    assert mkdirs == [] and fsyncs == []
    assert namespace(original_root, ORIG_SUBS) == original_before
    assert namespace(derived_root, DERIV_SUBS) == derived_before
    assert fd_count() == baseline
    assert pair.original._owner.fds == set() and pair.original._owner.unknown == set()
    assert pair.derived._owner.fds == set() and pair.derived._owner.unknown == set()
    # A second owned acquisition under its own new finite end sees the same exact data.
    end2 = time.monotonic() + 15.0
    owner2 = pair_owner.ExistingStorePair(end2)
    pair2 = owner2.acquire(original_root, derived_root)
    try:
        assert pair2 is owner2
        record2, blob2 = pair2.original.read_verified(revision_id, max_bytes=len(TEXT))
        assert record2.revision_id == revision_id and blob2 == TEXT
        snapshot2 = pair2.derived.load(ident)
        assert hashlib.sha256(snapshot2.manifest).hexdigest() == ident
        assert tuple(member.data for member in snapshot2.members) == (PAYLOAD,)
    finally:
        pair2.release()
    assert fd_count() == baseline
    assert pair2.original._owner.fds == set() and pair2.derived._owner.fds == set()


def test_second_open_fault_keeps_the_known_open_handle_reachable(tmp_path, monkeypatch):
    original_root, _revision_id, _derived_root, _ident = build_existing_pair(tmp_path)
    baseline = fd_count()
    # A genuine second-open refusal: an approved directory without the
    # existing derived layout.
    bad_root = tmp_path / "derived-bare"
    bad_root.mkdir(mode=0o700)
    # A clean compensating close leaves the bound handle released.
    owner = pair_owner.ExistingStorePair(time.monotonic() + 15.0)
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        owner.acquire(original_root, str(bad_root))
    assert owner.derived is None
    assert type(owner.original) is OriginalStore
    assert owner.original._closed is True
    assert owner.original._owner.fds == set() and owner.original._owner.unknown == set()
    assert fd_count() == baseline
    owner.release()
    assert fd_count() == baseline
    # A synthetic compensating close fault leaves the known-open handle
    # reachable on the separately created owner.
    real_original_close = OriginalStore.close
    close_faults = []

    def faulting_original_close(self):
        if not close_faults:
            close_faults.append(1)
            raise AdmissionError("store close refused")
        return real_original_close(self)

    monkeypatch.setattr(OriginalStore, "close", faulting_original_close)
    owner2 = pair_owner.ExistingStorePair(time.monotonic() + 15.0)
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        owner2.acquire(original_root, str(bad_root))
    assert close_faults == [1]
    assert owner2.derived is None
    assert type(owner2.original) is OriginalStore
    assert owner2.original._closed is False
    assert len(owner2.original._owner.fds) == 3 and owner2.original._owner.unknown == set()
    assert fd_count() == baseline + 3
    # The supported repeat releases the known-open handle.
    owner2.release()
    assert owner2.original._closed is True
    assert owner2.original._owner.fds == set() and owner2.original._owner.unknown == set()
    assert fd_count() == baseline


def test_reads_refuse_at_the_crossed_end(tmp_path, monkeypatch):
    original_root, revision_id, derived_root, ident = build_existing_pair(tmp_path)
    baseline = fd_count()
    clock = armed_clock()
    monkeypatch.setattr(time, "monotonic", clock)
    end = clock() + 10.0
    owner = pair_owner.ExistingStorePair(end)
    pair = owner.acquire(original_root, derived_root)
    try:
        assert pair.original._end is end and pair.derived._end is end
        _record, blob = pair.original.read_verified(revision_id, max_bytes=len(TEXT))
        assert blob == TEXT
        snapshot = pair.derived.load(ident)
        assert tuple(member.data for member in snapshot.members) == (PAYLOAD,)
        # The same original end is crossed after each actual acquisition.
        clock.advance(11.0)
        with pytest.raises(AdmissionError, match="invalid stored revision"):
            pair.original.read_verified(revision_id, max_bytes=len(TEXT))
        with pytest.raises(derived_store.StoreError, match="invalid container"):
            pair.derived.load(ident)
        pair.release()
    finally:
        pair.release()
    assert fd_count() == baseline
    assert pair.original._owner.fds == set() and pair.original._owner.unknown == set()
    assert pair.derived._owner.fds == set() and pair.derived._owner.unknown == set()


def test_late_original_return_after_the_cutoff_refuses_before_the_second_open(
    tmp_path, monkeypatch
):
    original_root, _revision_id, derived_root, _ident = build_existing_pair(tmp_path)
    baseline = fd_count()
    clock = armed_clock()
    monkeypatch.setattr(time, "monotonic", clock)
    end = clock() + 10.0
    captures = {}
    real_original_open = OriginalStore._open_existing
    real_derived_open = derived_store.Store._open_existing
    derived_calls = []

    def spy_original(_cls, root, *, end):
        store = real_original_open(root, end=end)
        captures["original"] = store
        # The original open returns after the cutoff has crossed.
        clock.advance(11.0)
        return store

    def spy_derived(_cls, root, *, end):
        derived_calls.append((root, end))
        return real_derived_open(root, end=end)

    monkeypatch.setattr(OriginalStore, "_open_existing", classmethod(spy_original))
    monkeypatch.setattr(derived_store.Store, "_open_existing", classmethod(spy_derived))
    owner = pair_owner.ExistingStorePair(end)
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        owner.acquire(original_root, derived_root)
    assert derived_calls == []
    original = captures["original"]
    assert owner.original is original
    assert owner.derived is None
    assert original._closed is True
    assert original._owner.fds == set() and original._owner.unknown == set()
    assert fd_count() == baseline


def test_late_derived_return_after_the_cutoff_releases_in_reverse_order(tmp_path, monkeypatch):
    original_root, _revision_id, derived_root, _ident = build_existing_pair(tmp_path)
    baseline = fd_count()
    clock = armed_clock()
    monkeypatch.setattr(time, "monotonic", clock)
    end = clock() + 10.0
    captures = {}
    order = []
    real_original_open = OriginalStore._open_existing
    real_derived_open = derived_store.Store._open_existing

    def spy_original(_cls, root, *, end):
        store = real_original_open(root, end=end)
        captures["original"] = store
        real_close = store.close
        store.close = lambda: (order.append("original"), real_close())[-1]
        return store

    def spy_derived(_cls, root, *, end):
        store = real_derived_open(root, end=end)
        captures["derived"] = store
        real_close = store.close
        store.close = lambda: (order.append("derived"), real_close())[-1]
        # The derived open returns after the cutoff has crossed.
        clock.advance(11.0)
        return store

    monkeypatch.setattr(OriginalStore, "_open_existing", classmethod(spy_original))
    monkeypatch.setattr(derived_store.Store, "_open_existing", classmethod(spy_derived))
    owner = pair_owner.ExistingStorePair(end)
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        owner.acquire(original_root, derived_root)
    assert order == ["derived", "original"]
    assert owner.original is captures["original"]
    assert owner.derived is captures["derived"]
    assert captures["derived"]._closed is True
    assert captures["original"]._closed is True
    assert captures["derived"]._owner.fds == set() and captures["derived"]._owner.unknown == set()
    assert captures["original"]._owner.fds == set() and captures["original"]._owner.unknown == set()
    assert fd_count() == baseline
    # An interruption during that rollback keeps its identity, and the
    # reverse-order coverage still attempts the original store.
    order2 = []
    held = []
    sentinel = KeyboardInterrupt("rollback interruption witness")
    real_close_fd = os.close

    def interrupting_close(fd):
        if fd in held:
            real_close_fd(fd)
            raise sentinel
        return real_close_fd(fd)

    def spy_original2(_cls, root, *, end):
        store = real_original_open(root, end=end)
        captures["original2"] = store
        real_close = store.close
        store.close = lambda: (order2.append("original"), real_close())[-1]
        return store

    def spy_derived2(_cls, root, *, end):
        store = real_derived_open(root, end=end)
        captures["derived2"] = store
        real_close = store.close
        store.close = lambda: (order2.append("derived"), real_close())[-1]
        held.extend(store._owner.fds)
        # The derived open returns after a fresh cutoff has crossed; the
        # rollback then meets the interruption on the derived descriptors.
        clock.advance(11.0)
        monkeypatch.setattr(os, "close", interrupting_close)
        return store

    monkeypatch.setattr(OriginalStore, "_open_existing", classmethod(spy_original2))
    monkeypatch.setattr(derived_store.Store, "_open_existing", classmethod(spy_derived2))
    end2 = clock() + 10.0
    owner2 = pair_owner.ExistingStorePair(end2)
    with pytest.raises(KeyboardInterrupt) as excinfo:
        owner2.acquire(original_root, derived_root)
    assert excinfo.value is sentinel
    assert order2 == ["derived", "original"]
    assert owner2.original is captures["original2"]
    assert owner2.derived is captures["derived2"]
    assert owner2.derived._closed is True
    assert owner2.derived._owner.fds == set() and owner2.derived._owner.unknown == set(held)
    assert owner2.original._closed is True
    assert owner2.original._owner.fds == set() and owner2.original._owner.unknown == set()
    assert fd_count() == baseline


def test_release_covers_the_held_objects_in_reverse_order_independently(tmp_path, monkeypatch):
    original_root, _revision_id, derived_root, _ident = build_existing_pair(tmp_path)
    baseline = fd_count()
    owner = pair_owner.ExistingStorePair(time.monotonic() + 15.0)
    pair = owner.acquire(original_root, derived_root)
    order = []
    real_derived_close = pair.derived.close
    real_original_close = pair.original.close
    pair.derived.close = lambda: (order.append("derived"), real_derived_close())[-1]
    pair.original.close = lambda: (order.append("original"), real_original_close())[-1]
    real_getpid = os.getpid
    with monkeypatch.context() as patch:
        patch.setattr(os, "getpid", lambda: real_getpid() + 1)
        with pytest.raises(pair_owner.StorePairError, match=FIXED):
            pair.release()
    assert order == ["derived", "original"]
    # A known-open release state remains reachable on both held objects.
    assert pair.derived._closed is False and pair.original._closed is False
    assert fd_count() == baseline + 8
    order.clear()
    try:
        pair.release()
        assert order == ["derived", "original"]
    finally:
        pair.derived.close = real_derived_close
        pair.original.close = real_original_close
    assert fd_count() == baseline
    assert pair.derived._owner.fds == set() and pair.derived._owner.unknown == set()
    assert pair.original._owner.fds == set() and pair.original._owner.unknown == set()


def test_release_keeps_a_known_open_state_reachable_for_supported_cleanup(tmp_path):
    original_root, _revision_id, derived_root, _ident = build_existing_pair(tmp_path)
    baseline = fd_count()
    owner = pair_owner.ExistingStorePair(time.monotonic() + 15.0)
    pair = owner.acquire(original_root, derived_root)
    held_derived = set(pair.derived._owner.fds)
    # Fault on the derived store: the original store is still covered in reverse order.
    assert pair.derived._read_guard.acquire(blocking=False)
    try:
        with pytest.raises(pair_owner.StorePairError, match=FIXED):
            pair.release()
    finally:
        pair.derived._read_guard.release()
    assert pair.original._closed is True
    assert pair.original._owner.fds == set()
    assert pair.derived._closed is False and pair.derived._owner.fds == held_derived
    assert fd_count() == baseline + 5
    # The known-open derived state supports the existing retry cleanup.
    pair.release()
    assert pair.derived._closed is True
    assert fd_count() == baseline
    assert pair.derived._owner.fds == set() and pair.derived._owner.unknown == set()
    # Fault on the original store: the derived store is covered first.
    owner2 = pair_owner.ExistingStorePair(time.monotonic() + 15.0)
    pair2 = owner2.acquire(original_root, derived_root)
    assert pair2.original._read_guard.acquire(blocking=False)
    try:
        with pytest.raises(pair_owner.StorePairError, match=FIXED):
            pair2.release()
    finally:
        pair2.original._read_guard.release()
    assert pair2.derived._closed is True
    assert pair2.derived._owner.fds == set()
    assert pair2.original._closed is False
    assert len(pair2.original._owner.fds) == 3
    assert fd_count() == baseline + 3
    pair2.release()
    assert pair2.original._closed is True
    assert fd_count() == baseline
    assert pair2.original._owner.fds == set() and pair2.original._owner.unknown == set()


def test_release_keeps_the_first_interruption_identity(tmp_path, monkeypatch):
    original_root, _revision_id, derived_root, _ident = build_existing_pair(tmp_path)
    baseline = fd_count()
    owner = pair_owner.ExistingStorePair(time.monotonic() + 15.0)
    pair = owner.acquire(original_root, derived_root)
    held = set(pair.derived._owner.fds)
    sentinel = KeyboardInterrupt("interruption witness")
    real_close = os.close
    hits = []

    def fault_close(fd):
        if fd in held:
            hits.append(fd)
            real_close(fd)
            raise sentinel
        return real_close(fd)

    with monkeypatch.context() as patch:
        patch.setattr(os, "close", fault_close)
        with pytest.raises(KeyboardInterrupt) as excinfo:
            pair.release()
    assert excinfo.value is sentinel
    assert sorted(hits) == sorted(held)
    # The interruption does not stop the reverse-order coverage: the original
    # store is closed, and the derived handle keeps its truthful uncertain state.
    assert pair.derived._closed is True
    assert pair.derived._owner.fds == set() and pair.derived._owner.unknown == held
    assert pair.original._closed is True
    assert pair.original._owner.fds == set() and pair.original._owner.unknown == set()
    assert fd_count() == baseline
    # An interruption on the original store keeps its identity after the
    # derived store is covered first in reverse acquisition order.
    owner2 = pair_owner.ExistingStorePair(time.monotonic() + 15.0)
    pair2 = owner2.acquire(original_root, derived_root)
    held2 = set(pair2.original._owner.fds)
    sentinel2 = KeyboardInterrupt("second interruption witness")
    hits2 = []

    def fault_close2(fd):
        if fd in held2:
            hits2.append(fd)
            real_close(fd)
            raise sentinel2
        return real_close(fd)

    with monkeypatch.context() as patch:
        patch.setattr(os, "close", fault_close2)
        with pytest.raises(KeyboardInterrupt) as excinfo2:
            pair2.release()
    assert excinfo2.value is sentinel2
    assert sorted(hits2) == sorted(held2)
    assert pair2.derived._closed is True
    assert pair2.derived._owner.fds == set() and pair2.derived._owner.unknown == set()
    assert pair2.original._closed is True
    assert pair2.original._owner.fds == set() and pair2.original._owner.unknown == held2
    assert fd_count() == baseline
    # An interruption after an ordinary fault keeps its identity over the
    # ordinary fault, and the known-open derived handle stays retryable.
    owner3 = pair_owner.ExistingStorePair(time.monotonic() + 15.0)
    pair3 = owner3.acquire(original_root, derived_root)
    sentinel3 = KeyboardInterrupt("third interruption witness")
    real_original_close = pair3.original.close

    def interrupting_close():
        raise sentinel3

    pair3.original.close = interrupting_close
    assert pair3.derived._read_guard.acquire(blocking=False)
    try:
        with pytest.raises(KeyboardInterrupt) as excinfo3:
            pair3.release()
    finally:
        pair3.derived._read_guard.release()
    assert excinfo3.value is sentinel3
    assert pair3.derived._closed is False
    assert pair3.original._closed is False
    pair3.original.close = real_original_close
    pair3.release()
    assert pair3.derived._closed is True and pair3.original._closed is True
    assert pair3.derived._owner.fds == set() and pair3.original._owner.fds == set()
    assert fd_count() == baseline


def test_custody_reservation_serializes_one_request_and_one_retry(tmp_path):
    original_root, _revision_id, derived_root, _ident = build_existing_pair(tmp_path)
    baseline = fd_count()
    custody = pair_owner.SearchStoreCustody()
    assert custody.pair is None
    # The reservation is taken with nothing attached and no contention.
    custody.reserve()
    # A reentrant or competing claim on the held reservation is refused
    # before changing any state, with no wait and no second attachment.
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        custody.reserve()
    # The first request attaches one fresh pair under its own end.
    end = time.monotonic() + 15.0
    pair = pair_owner.ExistingStorePair(end)
    custody.attach(pair)
    pair = pair.acquire(original_root, derived_root)
    # A second reservation is refused while the first request and its
    # attached pair are held.
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        custody.reserve()
    # The leaf's own cleanup closes the pair; settle reconciles the
    # confirmed clean pair and clears the slot.
    pair.release()
    custody.settle()
    assert custody.pair is None
    assert pair.original._closed is True and pair.derived._closed is True
    assert pair.original._owner.fds == set() and pair.derived._owner.fds == set()
    assert fd_count() == baseline
    # A fresh request under a distinct operation end is admitted on the
    # same caller-held custody.
    end2 = time.monotonic() + 15.0
    assert end2 != end
    custody.reserve()
    fresh = pair_owner.ExistingStorePair(end2)
    custody.attach(fresh)
    fresh = fresh.acquire(original_root, derived_root)
    fresh.release()
    custody.settle()
    assert custody.pair is None
    assert fd_count() == baseline
    # A retry with nothing retained is refused before any work.
    custody.reserve()
    custody.settle()
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        custody.retry_release()


def test_custody_settle_detaches_a_confirmed_clean_pair(tmp_path):
    original_root, _revision_id, derived_root, _ident = build_existing_pair(tmp_path)
    baseline = fd_count()
    custody = pair_owner.SearchStoreCustody()
    custody.reserve()
    pair = pair_owner.ExistingStorePair(time.monotonic() + 15.0)
    pair = pair.acquire(original_root, derived_root)
    custody.attach(pair)
    # The leaf's own cleanup runs first and closes both handles cleanly.
    pair.release()
    # Settle reconciles the confirmed clean pair and clears the slot.
    custody.settle()
    assert custody.pair is None
    assert pair.original._closed is True and pair.derived._closed is True
    assert pair.original._owner.fds == set() and pair.derived._owner.fds == set()
    assert fd_count() == baseline


def test_custody_keeps_a_faulted_partial_open_reachable(tmp_path, monkeypatch):
    original_root, _revision_id, _derived_root, _ident = build_existing_pair(tmp_path)
    bad_root = tmp_path / "custody-derived-bare"
    bad_root.mkdir(mode=0o700)
    baseline = fd_count()
    # A synthetic compensating close fault leaves the known-open original
    # handle attached to the pair after the partial-open rollback.
    real_original_close = OriginalStore.close
    close_faults = []

    def faulting_original_close(self):
        if not close_faults:
            close_faults.append(1)
            raise AdmissionError("store close refused")
        return real_original_close(self)

    monkeypatch.setattr(OriginalStore, "close", faulting_original_close)
    custody = pair_owner.SearchStoreCustody()
    custody.reserve()
    pair = pair_owner.ExistingStorePair(time.monotonic() + 15.0)
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        pair.acquire(original_root, str(bad_root))
    assert close_faults == [1]
    assert pair.derived is None
    assert type(pair.original) is OriginalStore
    assert pair.original._closed is False
    assert len(pair.original._owner.fds) == 3
    assert fd_count() == baseline + 3
    custody.attach(pair)
    # Settle sees the known-open handle and keeps the pair reachable.
    custody.settle()
    assert custody.pair is pair
    # A second reservation is refused while the pending custody is held.
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        custody.reserve()
    # The one explicit quiescent retry closes the known-open handle and
    # frees only the same held pair.
    custody.retry_release()
    assert custody.pair is None
    assert pair.original._closed is True
    assert pair.original._owner.fds == set() and pair.original._owner.unknown == set()
    assert fd_count() == baseline


def test_custody_keeps_a_pending_busy_handle_latched_across_retries(tmp_path):
    original_root, _revision_id, derived_root, _ident = build_existing_pair(tmp_path)
    baseline = fd_count()
    custody = pair_owner.SearchStoreCustody()
    custody.reserve()
    pair = pair_owner.ExistingStorePair(time.monotonic() + 15.0)
    pair = pair.acquire(original_root, derived_root)
    custody.attach(pair)
    held = set(pair.derived._owner.fds)
    # A real busy-read guard holds the derived store: the leaf's cleanup
    # closes the original, leaves the derived known-open, and settle keeps
    # the pair reachable for the retry.
    assert pair.derived._read_guard.acquire(blocking=False)
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        pair.release()
    assert pair.original._closed is True
    assert pair.derived._closed is False
    assert pair.derived._owner.fds == held
    custody.settle()
    assert custody.pair is pair
    # A second reservation is refused while the pending custody is held.
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        custody.reserve()
    # The quiescent retry meets the same busy guard: the pending handle
    # stays latched, with no repeated numerical close.
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        custody.retry_release()
    assert custody.pair is pair
    assert pair.derived._closed is False
    assert pair.derived._owner.fds == held
    assert fd_count() == baseline + 5
    # Once the guard releases, the same supported retry closes the handle
    # and frees the held pair.
    pair.derived._read_guard.release()
    custody.retry_release()
    assert custody.pair is None
    assert pair.derived._closed is True
    assert pair.derived._owner.fds == set() and pair.derived._owner.unknown == set()
    assert fd_count() == baseline


def test_custody_uncertain_lower_close_stays_latched(tmp_path, monkeypatch):
    original_root, _revision_id, derived_root, _ident = build_existing_pair(tmp_path)
    baseline = fd_count()
    custody = pair_owner.SearchStoreCustody()
    custody.reserve()
    pair = pair_owner.ExistingStorePair(time.monotonic() + 15.0)
    pair = pair.acquire(original_root, derived_root)
    custody.attach(pair)
    held = set(pair.derived._owner.fds)
    sentinel = KeyboardInterrupt("custody close interruption witness")
    real_close_fd = os.close
    hits = []

    def interrupting_close(fd):
        if fd in held:
            hits.append(fd)
            real_close_fd(fd)
            raise sentinel
        return real_close_fd(fd)

    with monkeypatch.context() as patch:
        patch.setattr(os, "close", interrupting_close)
        with pytest.raises(KeyboardInterrupt):
            pair.release()
    # The interruption leaves the derived store closed but uncertain:
    # the lower close is latched with the unknown descriptor identity.
    assert pair.derived._closed is True
    assert pair.derived._owner.fds == set() and pair.derived._owner.unknown == held
    assert pair.original._closed is True
    custody.settle()
    assert custody.pair is pair
    # The latched uncertain lower close refuses the retry without a
    # repeated numerical close of the unknown descriptor.
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        custody.retry_release()
    assert custody.pair is pair
    assert sorted(hits) == sorted(held)
    assert pair.derived._owner.unknown == held
    assert fd_count() == baseline


def test_custody_retry_preserves_the_first_interruption_identity(tmp_path):
    original_root, _revision_id, derived_root, _ident = build_existing_pair(tmp_path)
    baseline = fd_count()
    custody = pair_owner.SearchStoreCustody()
    custody.reserve()
    pair = pair_owner.ExistingStorePair(time.monotonic() + 15.0)
    pair = pair.acquire(original_root, derived_root)
    custody.attach(pair)
    held = set(pair.derived._owner.fds)
    # A real busy-read guard holds the derived store: the leaf's cleanup
    # closes the original, leaves the derived known-open, and settle
    # keeps the pair attached and releases the reservation.
    assert pair.derived._read_guard.acquire(blocking=False)
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        pair.release()
    custody.settle()
    assert custody.pair is pair
    # The quiescent retry meets the same busy guard: latched, no close.
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        custody.retry_release()
    assert custody.pair is pair
    assert pair.derived._closed is False and pair.derived._owner.fds == held
    # Once the guard releases, the retry closes the known-open handle;
    # the first actual interruption inside that release keeps its
    # identity, the reservation still releases, and the pair stays
    # reachable for a later retry.
    pair.derived._read_guard.release()
    sentinel = KeyboardInterrupt("custody retry interruption witness")
    real_close_fd = os.close
    hits = []

    def fault_close(fd):
        if fd in held:
            hits.append(fd)
            real_close_fd(fd)
            raise sentinel
        return real_close_fd(fd)

    with monkeypatch_close(fault_close):
        with pytest.raises(KeyboardInterrupt) as excinfo:
            custody.retry_release()
    assert excinfo.value is sentinel
    assert sorted(hits) == sorted(held)
    assert custody.pair is pair
    assert pair.derived._closed is True
    assert pair.derived._owner.fds == set() and pair.derived._owner.unknown == held
    assert pair.original._closed is True
    assert pair.original._owner.fds == set() and pair.original._owner.unknown == set()
    assert fd_count() == baseline
    # The reservation released across the interruption: a fresh claim
    # succeeds on the latched custody.
    assert custody._reservation.acquire(blocking=False)
    custody._reservation.release()
    # And the latched uncertain lower close still refuses a repeat.
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        custody.retry_release()
    assert custody.pair is pair
    assert pair.derived._owner.unknown == held
    assert fd_count() == baseline


class _ReservationSpy:
    """One whitebox recorder over the custody's real reservation.

    Counts each successful acquisition and each release, so an
    acquired refusal is witnessed as exactly one release for the one
    acquired reservation."""

    def __init__(self, real):
        self._real = real
        self.acquired = 0
        self.released = 0

    def acquire(self, blocking=True):
        got = self._real.acquire(blocking=blocking)
        if got:
            self.acquired += 1
        return got

    def release(self):
        self.released += 1
        self._real.release()


def test_custody_reserve_refuses_a_pair_retained_at_acquisition(tmp_path):
    original_root, _revision_id, derived_root, _ident = build_existing_pair(tmp_path)
    baseline = fd_count()
    custody = pair_owner.SearchStoreCustody()
    custody.reserve()
    pair = pair_owner.ExistingStorePair(time.monotonic() + 15.0)
    pair = pair.acquire(original_root, derived_root)
    custody.attach(pair)
    # No cleanup ran: settle keeps the retained pair reachable and
    # releases the reservation, leaving the latched custody.
    custody.settle()
    assert custody.pair is pair
    assert pair.original._closed is False and pair.derived._closed is False
    latched = fd_count()
    release_calls = []
    real_release = pair.release

    def spy_release():
        release_calls.append(1)
        return real_release()

    pair.release = spy_release
    real_reservation = custody._reservation
    spy = _ReservationSpy(real_reservation)
    custody._reservation = spy
    # The next request's reserve acquires the free reservation and
    # observes the retained pair at acquisition: the fixed refusal, no
    # state change, no release call, one release of the reservation.
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        custody.reserve()
    assert spy.acquired == 1
    assert spy.released == 1
    assert custody.pair is pair
    assert release_calls == []
    assert pair.original._closed is False and pair.derived._closed is False
    assert fd_count() == latched
    # The latched pair is still usable by the supported retry: the
    # reservation is free after the acquired refusal.
    custody.retry_release()
    assert custody.pair is None
    assert release_calls == [1]
    assert pair.original._closed is True and pair.derived._closed is True
    assert fd_count() == baseline
    # The real reservation is free: one release for the acquired
    # refusal and one for the retry, nothing else.
    assert spy.acquired == 2 and spy.released == 2
    assert real_reservation.acquire(blocking=False)
    real_reservation.release()


def test_custody_retry_refuses_a_pair_cleared_at_acquisition(tmp_path):
    original_root, _revision_id, derived_root, _ident = build_existing_pair(tmp_path)
    baseline = fd_count()
    custody = pair_owner.SearchStoreCustody()
    custody.reserve()
    pair = pair_owner.ExistingStorePair(time.monotonic() + 15.0)
    pair = pair.acquire(original_root, derived_root)
    custody.attach(pair)
    # The leaf's cleanup closes both handles and settle detaches the
    # confirmed clean pair with the reservation released.
    pair.release()
    custody.settle()
    assert custody.pair is None
    assert pair.original._closed is True and pair.derived._closed is True
    assert fd_count() == baseline
    release_calls = []
    real_release = pair.release

    def spy_release():
        release_calls.append(1)
        return real_release()

    pair.release = spy_release
    real_reservation = custody._reservation
    spy = _ReservationSpy(real_reservation)
    custody._reservation = spy
    # The quiescent retry acquires the free reservation and observes
    # the cleared slot at acquisition: the same fixed refusal, with no
    # release call on the freed pair and one release of the
    # reservation.
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        custody.retry_release()
    assert spy.acquired == 1
    assert spy.released == 1
    assert release_calls == []
    assert custody.pair is None
    assert pair.original._closed is True and pair.derived._closed is True
    assert fd_count() == baseline
    # The real reservation is free again: exactly one release for the
    # acquired refusal.
    assert real_reservation.acquire(blocking=False)
    real_reservation.release()
