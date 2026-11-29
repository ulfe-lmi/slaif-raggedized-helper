"""Existing-only derived Store custody witnesses for the named evaluation."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import hashlib
import os
import time

import pytest

from slaif_raggedized_helper import derived_store
from slaif_raggedized_helper import raw_snapshot_directory as raw_ds
from slaif_raggedized_helper import raw_snapshot_pin as pin
from test_raw_snapshot_pin_composition import setup_pair  # noqa: E402
from test_raw_snapshot_source_rows_composition import actual  # noqa: E401, F401

UNAVAILABLE = "store unavailable"
INVALID = "invalid container"
PENDING = "store close pending"
BUSY = "store busy"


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


def namespace(store_root):
    tree = []
    for sub in (
        "",
        "blobs",
        "revisions",
        "derived",
        "derived/v1",
        "derived/v1/objects",
        "derived/v1/manifests",
    ):
        path = store_root + ("/" + sub if sub else "")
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


def test_stable_existing_only_derived_store_serves_native_pin_load(
    actual, tmp_path, monkeypatch  # noqa: F811
):
    originals, _derived, _mapping, bundle_id, _batch, _reps = actual
    _pair_originals, _pair_derived, root, a, _b, current = setup_pair(actual, tmp_path)
    store_root = str(originals.root)
    baseline = fd_count()
    before = namespace(store_root)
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
    reader = derived_store.Store._open_existing(store_root, end=time.monotonic() + 30)
    try:
        assert type(reader) is derived_store.Store
        assert fd_count() == baseline + 5
        snapshot = reader.load(bundle_id)
        assert hashlib.sha256(snapshot.manifest).hexdigest() == bundle_id
        again = reader.load(bundle_id)
        assert snapshot.manifest == again.manifest
        assert [m.data for m in snapshot.members] == [m.data for m in again.members]
        owner = pin.PinOwner()
        try:
            captured = owner.acquire_selected_data(originals, reader, root)
            assert captured.data.snapshot_id == a and captured.data == current.data
        finally:
            owner.close()
    finally:
        reader.close()
    monkeypatch.undo()
    assert namespace(store_root) == before
    assert mkdirs == [] and fsyncs == []
    assert fd_count() == baseline
    assert reader._owner.fds == set() and reader._owner.unknown == set()
    opens = []
    closes = []
    real_open = os.open
    real_close = os.close

    def count_open(*args, **kwargs):
        opens.append(1)
        return real_open(*args, **kwargs)

    def count_close(fd):
        closes.append(fd)
        return real_close(fd)

    with monkeypatch.context() as patch:
        patch.setattr(os, "open", count_open)
        patch.setattr(os, "close", count_close)
        with pytest.raises(derived_store.StoreError, match=UNAVAILABLE):
            reader.load(bundle_id)
        reader.close()
    assert opens == [] and closes == []


def test_refusals_keep_descriptor_custody(tmp_path, monkeypatch):
    end = time.monotonic() + 30
    store_root = str(tmp_path / "store")
    for bad in (
        "",
        "/",
        "relative",
        store_root + "/",
        store_root + "//x",
        store_root + "/./x",
        store_root + "/../x",
        store_root + "/\x00x",
        store_root + ("/deep" * 65),
    ):
        with pytest.raises(derived_store.StoreError, match=UNAVAILABLE):
            derived_store.Store._open_existing(bad, end=end)
    with pytest.raises(derived_store.StoreError, match=UNAVAILABLE):
        derived_store.Store._open_existing(str(tmp_path / "missing"), end=end)
    with pytest.raises(derived_store.StoreError, match=UNAVAILABLE):
        derived_store.Store._open_existing(str(tmp_path), end=time.monotonic() - 5)
    with pytest.raises(derived_store.StoreError, match=UNAVAILABLE):
        derived_store.Store._open_existing(str(tmp_path), end="30")
    with pytest.raises(derived_store.StoreError, match=UNAVAILABLE):
        derived_store.Store._open_existing(str(tmp_path), end=float("inf"))
    with pytest.raises(derived_store.StoreError, match=UNAVAILABLE):
        derived_store.Store._open_existing(str(tmp_path), end=time.monotonic() + 31)
    with pytest.raises(derived_store.StoreError, match=UNAVAILABLE):
        derived_store.Store._open_existing(str(tmp_path), end=30)
    with pytest.raises(derived_store.StoreError, match=UNAVAILABLE):
        derived_store.Store._open_existing(str(tmp_path), end=True)
    with pytest.raises(derived_store.StoreError, match=UNAVAILABLE):
        type("Sub", (derived_store.Store,), {})._open_existing(
            str(tmp_path / "missing"), end=end
        )

    def layout(name, *, root_mode=0o700, derived=True, v1=True, objects=True,
               manifests=True, child_mode=0o700, derived_link=False):
        root = tmp_path / name
        root.mkdir(mode=root_mode)
        if derived:
            if derived_link:
                target = tmp_path / (name + "-target")
                (target / "v1").mkdir(mode=child_mode, parents=True)
                (target / "v1" / "objects").mkdir(mode=child_mode)
                (target / "v1" / "manifests").mkdir(mode=child_mode)
                (root / "derived").symlink_to(target)
            else:
                d = root / "derived"
                d.mkdir(mode=child_mode)
                if v1:
                    v = d / "v1"
                    v.mkdir(mode=child_mode)
                    if objects:
                        (v / "objects").mkdir(mode=child_mode)
                    if manifests:
                        (v / "manifests").mkdir(mode=child_mode)
        return root

    base = fd_count()
    wrong_mode = layout("open-root", root_mode=0o755, derived=False)
    wrong_before = namespace(str(wrong_mode))
    for root in (
        layout("no-children", derived=False),
        layout("derived-only", v1=False),
        layout("no-objects", objects=False),
        layout("no-manifests", manifests=False),
        wrong_mode,
        layout("open-children", child_mode=0o755),
        layout("linked-derived", derived_link=True),
    ):
        with pytest.raises(derived_store.StoreError, match=UNAVAILABLE):
            derived_store.Store._open_existing(str(root), end=end)
    assert namespace(str(wrong_mode)) == wrong_before
    real_root = tmp_path / "linked-real"
    (real_root / "derived" / "v1").mkdir(mode=0o700, parents=True)
    (real_root / "derived" / "v1" / "objects").mkdir(mode=0o700)
    (real_root / "derived" / "v1" / "manifests").mkdir(mode=0o700)
    linked = tmp_path / "linked-store"
    linked.symlink_to(real_root)
    with pytest.raises(derived_store.StoreError, match=UNAVAILABLE):
        derived_store.Store._open_existing(str(linked), end=end)
    assert fd_count() == base

    (tmp_path / "store").mkdir(mode=0o700)
    writer = derived_store.Store(store_root)
    try:
        payload = b"derived witness payload " * 400
        ident = writer.publish(b"{}", (derived_store.Member("data", payload),))
        member_digest = hashlib.sha256(payload).hexdigest()
        open_base = fd_count()
        reader = derived_store.Store._open_existing(store_root, end=time.monotonic() + 30)
        try:
            held = {
                reader._root_fd,
                reader._derived_fd,
                reader._v1_fd,
                reader._objects,
                reader._manifests,
            }
            assert type(reader) is derived_store.Store and fd_count() == open_base + 5
            snapshot = reader.load(ident)
            assert hashlib.sha256(snapshot.manifest).hexdigest() == ident
            assert [m.data for m in snapshot.members] == [payload]
            assert reader._owner.fds == held and reader._owner.unknown == set()
            before = namespace(store_root)
            with pytest.raises(derived_store.StoreError, match=UNAVAILABLE):
                reader.publish(b"{}", (derived_store.Member("x", b"y"),))
            assert namespace(store_root) == before
            # The legacy-only private mutation helpers are gated directly,
            # before any mkdir, fsync, opening or writing.
            mutation_before = namespace(store_root)
            mutation_base = fd_count()
            with pytest.raises(derived_store.StoreError, match=UNAVAILABLE):
                reader._directory(reader._v1_fd, "injected")
            with pytest.raises(derived_store.StoreError, match=UNAVAILABLE):
                reader._put(reader._objects, "0" * 64, b"injected", time.monotonic() + 30)
            assert namespace(store_root) == mutation_before
            assert fd_count() == mutation_base
            # A changed or replaced intermediate directory must refuse
            # before any data name is opened or any byte is read.
            v1_dir = store_root + "/derived/v1"
            data_opens = []
            read_bytes = []
            real_open = os.open
            real_read = os.read

            def chain_open(path, flags, *args, **kwargs):
                if kwargs.get("dir_fd") in held and not flags & os.O_DIRECTORY:
                    data_opens.append(1)
                return real_open(path, flags, *args, **kwargs)

            def chain_read(fd, size, *args, **kwargs):
                data = real_read(fd, size, *args, **kwargs)
                read_bytes.append(len(data))
                return data

            os.chmod(v1_dir, 0o750)
            try:
                with monkeypatch.context() as patch:
                    patch.setattr(os, "open", chain_open)
                    patch.setattr(os, "read", chain_read)
                    with pytest.raises(derived_store.StoreError, match=INVALID):
                        reader.load(ident)
            finally:
                os.chmod(v1_dir, 0o700)
            assert data_opens == [] and read_bytes == []
            assert reader._owner.fds == held and reader._owner.unknown == set()
            assert reader.load(ident).manifest == snapshot.manifest
            detached = tmp_path / "v1-detached"
            os.rename(v1_dir, str(detached))
            os.mkdir(v1_dir, 0o700)
            try:
                with monkeypatch.context() as patch:
                    patch.setattr(os, "open", chain_open)
                    patch.setattr(os, "read", chain_read)
                    with pytest.raises(derived_store.StoreError, match=INVALID):
                        reader.load(ident)
            finally:
                os.rmdir(v1_dir)
                os.rename(str(detached), v1_dir)
            assert data_opens == [] and read_bytes == []
            assert reader._owner.fds == held and reader._owner.unknown == set()
            assert reader.load(ident).manifest == snapshot.manifest
            # A real intermediate change observed in-read is refused by the
            # verified release recheck after the bytes were actually read.
            mid_faults = []

            def mid_read(fd, size, *args, **kwargs):
                data = real_read(fd, size, *args, **kwargs)
                try:
                    target = os.readlink(f"/proc/self/fd/{fd}")
                except OSError:
                    target = ""
                if target.startswith(store_root + "/derived/v1/objects/") and not mid_faults:
                    mid_faults.append(1)
                    os.chmod(v1_dir, 0o750)
                return data

            with monkeypatch.context() as patch:
                patch.setattr(os, "read", mid_read)
                with pytest.raises(derived_store.StoreError, match=INVALID):
                    reader.load(ident)
            assert mid_faults == [1]
            os.chmod(v1_dir, 0o700)
            assert reader._owner.fds == held and reader._owner.unknown == set()
            assert reader.load(ident).manifest == snapshot.manifest
            # The existing branches never take the legacy lock; the legacy
            # branch still does.
            class _Probe:
                def __init__(self, inner):
                    self.inner = inner
                    self.calls = []

                def acquire(self, *args, **kwargs):
                    self.calls.append(1)
                    return self.inner.acquire(*args, **kwargs)

                def release(self, *args, **kwargs):
                    return self.inner.release(*args, **kwargs)

                def __enter__(self):
                    self.calls.append(1)
                    return self.inner.__enter__()

                def __exit__(self, *args):
                    return self.inner.__exit__(*args)

            reader_probe = _Probe(reader._lock)
            writer_probe = _Probe(writer._lock)
            reader._lock = reader_probe
            writer._lock = writer_probe
            try:
                assert reader.load(ident).manifest == snapshot.manifest
                with pytest.raises(derived_store.StoreError, match=UNAVAILABLE):
                    reader.publish(b"{}", (derived_store.Member("x", b"y"),))
                assert writer.load(ident).manifest == snapshot.manifest
            finally:
                reader._lock = reader_probe.inner
                writer._lock = writer_probe.inner
            assert reader_probe.calls == [] and writer_probe.calls == [1]
            obj = store_root + "/derived/v1/objects/" + member_digest
            old_ino = os.stat(obj).st_ino
            os.rename(obj, obj + ".swapped")
            fd = os.open(obj, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            try:
                os.write(fd, b"wrong object")
            finally:
                os.close(fd)
            assert os.stat(obj).st_ino != old_ino
            with pytest.raises(derived_store.StoreError, match=INVALID):
                reader.load(ident)
            os.unlink(obj)
            os.rename(obj + ".swapped", obj)
            man = store_root + "/derived/v1/manifests/" + ident
            os.rename(man, man + ".real")
            os.symlink(man + ".real", man)
            with pytest.raises(derived_store.StoreError, match=INVALID):
                reader.load(ident)
            os.unlink(man)
            os.rename(man + ".real", man)
            with pytest.raises(derived_store.StoreError, match=INVALID):
                reader.load("f" * 64)
            new_parent = tmp_path / "new-parent"
            new_parent.mkdir(mode=0o700)
            os.rename(store_root, str(new_parent / "store"))
            assert not os.path.lexists(store_root)
            with pytest.raises(derived_store.StoreError, match=INVALID) as excinfo:
                reader.load(ident)
            assert excinfo.value.__context__ is None and excinfo.value.__cause__ is None
            os.rename(str(new_parent / "store"), store_root)
            assert reader.load(ident).manifest == snapshot.manifest
            real_monotonic = time.monotonic
            with monkeypatch.context() as patch:
                patch.setattr(time, "monotonic", lambda: real_monotonic() + 3600)
                with pytest.raises(derived_store.StoreError, match=INVALID):
                    reader.load(ident)
            assert reader.load(ident).manifest == snapshot.manifest
            reader._read_guard.acquire()
            try:
                busy_opens = []
                busy_closes = []
                real_open = os.open
                real_close = os.close

                def busy_open(*args, **kwargs):
                    busy_opens.append(1)
                    return real_open(*args, **kwargs)

                def busy_close(fd):
                    busy_closes.append(fd)
                    return real_close(fd)

                with monkeypatch.context() as patch:
                    patch.setattr(os, "open", busy_open)
                    patch.setattr(os, "close", busy_close)
                    with pytest.raises(derived_store.StoreError, match=BUSY):
                        reader.load(ident)
                    with pytest.raises(derived_store.StoreError, match=BUSY):
                        reader.close()
                assert busy_opens == [] and busy_closes == []
            finally:
                reader._read_guard.release()
            real_getpid = os.getpid
            with monkeypatch.context() as patch:
                patch.setattr(os, "getpid", lambda: real_getpid() + 1)
                foreign_opens = []
                foreign_closes = []
                real_open = os.open
                real_close = os.close

                def foreign_open(*args, **kwargs):
                    foreign_opens.append(1)
                    return real_open(*args, **kwargs)

                def foreign_close(fd):
                    foreign_closes.append(fd)
                    return real_close(fd)

                with monkeypatch.context() as inner:
                    inner.setattr(os, "open", foreign_open)
                    inner.setattr(os, "close", foreign_close)
                    with pytest.raises(derived_store.StoreError, match=INVALID):
                        reader.load(ident)
                    with pytest.raises(
                        derived_store.StoreError, match="store close refused"
                    ):
                        reader.close()
                assert foreign_opens == [] and foreign_closes == []
        finally:
            reader.close()
        assert fd_count() == open_base
        assert reader._owner.fds == set() and reader._owner.unknown == set()
        opens = []
        closes = []
        real_open = os.open
        real_close = os.close

        def count_open(*args, **kwargs):
            opens.append(1)
            return real_open(*args, **kwargs)

        def count_close(fd):
            closes.append(fd)
            return real_close(fd)

        with monkeypatch.context() as patch:
            patch.setattr(os, "open", count_open)
            patch.setattr(os, "close", count_close)
            with pytest.raises(derived_store.StoreError, match=UNAVAILABLE):
                reader.load(ident)
            reader.close()
        assert opens == [] and closes == []

        # A bounded setup-time mode change during the final actual root
        # refresh refuses the constructor after every known close has been
        # attempted, returning no usable store and leaving no live fd.
        setup_base = fd_count()
        v1_path = store_root + "/derived/v1"
        setup_walks = []
        setup_closes = []
        real_root = raw_ds._root
        real_close = os.close

        def setup_walk(owner, path):
            walked = real_root(owner, path)
            setup_walks.append(1)
            if len(setup_walks) == 2:
                # The fault lands in the setup-completion refresh only,
                # after acquisition of all five held descriptors.
                os.chmod(v1_path, 0o750)
            return walked

        def setup_close(fd):
            try:
                target = os.readlink(f"/proc/self/fd/{fd}")
            except OSError:
                target = ""
            if target in (
                store_root,
                store_root + "/derived",
                v1_path,
                store_root + "/derived/v1/objects",
                store_root + "/derived/v1/manifests",
            ):
                setup_closes.append(target)
            return real_close(fd)

        with monkeypatch.context() as patch:
            patch.setattr(raw_ds, "_root", setup_walk)
            patch.setattr(os, "close", setup_close)
            try:
                with pytest.raises(
                    derived_store.StoreError, match=UNAVAILABLE
                ) as excinfo:
                    derived_store.Store._open_existing(
                        store_root, end=time.monotonic() + 30
                    )
            finally:
                os.chmod(v1_path, 0o700)
        assert excinfo.value.__context__ is None and excinfo.value.__cause__ is None
        assert len(setup_walks) == 2
        held_targets = (
            store_root + "/derived",
            v1_path,
            store_root + "/derived/v1/objects",
            store_root + "/derived/v1/manifests",
        )
        for target in held_targets:
            assert setup_closes.count(target) == 1
        # The held root close plus the setup walk's temporary root fd close.
        assert setup_closes.count(store_root) == 2
        assert len(setup_closes) == 6
        assert fd_count() == setup_base
        recovered = derived_store.Store._open_existing(
            store_root, end=time.monotonic() + 30
        )
        try:
            assert not recovered._closed
        finally:
            recovered.close()

        sentinel = KeyboardInterrupt()
        real_open = os.open

        def interrupt_open(path, flags, *args, **kwargs):
            if (flags & os.O_DIRECTORY) and path == "objects":
                raise sentinel
            return real_open(path, flags, *args, **kwargs)

        interrupt_base = fd_count()
        with monkeypatch.context() as patch:
            patch.setattr(os, "open", interrupt_open)
            with pytest.raises(KeyboardInterrupt) as excinfo:
                derived_store.Store._open_existing(store_root, end=time.monotonic() + 30)
        assert excinfo.value is sentinel and fd_count() == interrupt_base

        reader = derived_store.Store._open_existing(store_root, end=time.monotonic() + 30)
        try:
            held = {
                reader._root_fd,
                reader._derived_fd,
                reader._v1_fd,
                reader._objects,
                reader._manifests,
            }
            sentinel2 = KeyboardInterrupt()

            def interrupt_read(fd, size):
                raise sentinel2

            with monkeypatch.context() as patch:
                patch.setattr(os, "read", interrupt_read)
                with pytest.raises(KeyboardInterrupt) as excinfo:
                    reader.load(ident)
            assert excinfo.value is sentinel2
            assert reader._owner.fds == held and reader._owner.unknown == set()
            assert reader.load(ident).manifest == snapshot.manifest
        finally:
            reader.close()

        reader = derived_store.Store._open_existing(store_root, end=time.monotonic() + 30)
        walk_base = fd_count()
        try:
            held = {
                reader._root_fd,
                reader._derived_fd,
                reader._v1_fd,
                reader._objects,
                reader._manifests,
            }
            scratch = tmp_path / "walk-temps"
            scratch.mkdir(mode=0o700)
            (scratch / "one").mkdir(mode=0o700)
            (scratch / "two").mkdir(mode=0o700)
            real_root = raw_ds._root
            real_open = os.open
            real_close = os.close

            def walk_fails_with_temps(owner, path):
                for sub in ("one", "two"):
                    fd = real_open(str(scratch / sub), raw_ds._DIR)
                    owner.fds.add(fd)
                raise FileNotFoundError("injected walk failure")

            with monkeypatch.context() as patch:
                patch.setattr(raw_ds, "_root", walk_fails_with_temps)
                with pytest.raises(FileNotFoundError):
                    reader._root_path_identity()
            assert reader._owner.fds == held and reader._owner.unknown == set()
            assert fd_count() == walk_base

            fresh_fds = []
            fault_armed = [False]
            faulted = []
            sentinel_close = OSError("injected first temporary close refusal")

            def walk_leaves_temps(owner, path):
                for sub in ("one", "two"):
                    fd = real_open(str(scratch / sub), raw_ds._DIR)
                    owner.fds.add(fd)
                    fresh_fds.append(fd)
                walked = real_root(owner, path)
                fault_armed[0] = True
                return walked

            def fault_first_temp_close(fd):
                if fault_armed[0] and not faulted:
                    faulted.append(fd)
                    real_close(fd)
                    raise sentinel_close
                return real_close(fd)

            with monkeypatch.context() as patch:
                patch.setattr(raw_ds, "_root", walk_leaves_temps)
                patch.setattr(os, "close", fault_first_temp_close)
                with pytest.raises(OSError) as excinfo:
                    reader._root_path_identity()
            assert excinfo.value is sentinel_close
            assert len(faulted) == 1 and len(fresh_fds) == 2
            assert reader._owner.fds == held and reader._owner.unknown == set(faulted)
            assert fd_count() == walk_base
            latch_opens = []

            def latch_open2(*args, **kwargs):
                latch_opens.append(1)
                return real_open(*args, **kwargs)

            with monkeypatch.context() as patch:
                patch.setattr(os, "open", latch_open2)
                with pytest.raises(derived_store.StoreError, match=INVALID):
                    reader.load(ident)
            assert latch_opens == []
        finally:
            # A latched pending refusal is the only close state left after the fault.
            if not reader._closed:
                try:
                    reader.close()
                except derived_store.StoreError:
                    pass

        reader = derived_store.Store._open_existing(store_root, end=time.monotonic() + 30)
        walk_base2 = fd_count()
        try:
            held = {
                reader._root_fd,
                reader._derived_fd,
                reader._v1_fd,
                reader._objects,
                reader._manifests,
            }
            scratch2 = tmp_path / "walk-temps2"
            scratch2.mkdir(mode=0o700)
            (scratch2 / "one").mkdir(mode=0o700)
            (scratch2 / "two").mkdir(mode=0o700)
            real_root = raw_ds._root
            real_open = os.open
            real_close = os.close
            fault_armed = [False]
            faulted2 = []
            sentinel_interrupt = KeyboardInterrupt()

            def walk_leaves_temps2(owner, path):
                for sub in ("one", "two"):
                    fd = real_open(str(scratch2 / sub), raw_ds._DIR)
                    owner.fds.add(fd)
                walked = real_root(owner, path)
                fault_armed[0] = True
                return walked

            def fault_first_temp_close2(fd):
                if fault_armed[0] and not faulted2:
                    faulted2.append(fd)
                    real_close(fd)
                    raise sentinel_interrupt
                return real_close(fd)

            with monkeypatch.context() as patch:
                patch.setattr(raw_ds, "_root", walk_leaves_temps2)
                patch.setattr(os, "close", fault_first_temp_close2)
                with pytest.raises(KeyboardInterrupt) as excinfo:
                    reader._root_path_identity()
            assert excinfo.value is sentinel_interrupt
            assert reader._owner.fds == held and reader._owner.unknown == set(faulted2)
            assert fd_count() == walk_base2
        finally:
            # A latched pending refusal is the only close state left after the fault.
            if not reader._closed:
                try:
                    reader.close()
                except derived_store.StoreError:
                    pass

        reader = derived_store.Store._open_existing(store_root, end=time.monotonic() + 30)
        try:
            held = {
                reader._root_fd,
                reader._derived_fd,
                reader._v1_fd,
                reader._objects,
                reader._manifests,
            }
            walk_base3 = fd_count()
            gone = tmp_path / "walk-gone"
            gone.mkdir(mode=0o700)
            os.rename(store_root, str(gone / "store"))
            assert not os.path.lexists(store_root)
            for _ in range(3):
                with pytest.raises(FileNotFoundError):
                    reader._root_path_identity()
                assert reader._owner.fds == held
                assert reader._owner.unknown == set()
                assert fd_count() == walk_base3
            os.rename(str(gone / "store"), store_root)
            assert reader.load(ident).manifest == snapshot.manifest
        finally:
            if not reader._closed:
                reader.close()
            if os.path.lexists(str(gone / "store")):
                os.rename(str(gone / "store"), store_root)
            gone.rmdir()

        transient_faults = []
        transient_base = fd_count()
        reader = derived_store.Store._open_existing(store_root, end=time.monotonic() + 30)
        try:
            held = {
                reader._root_fd,
                reader._derived_fd,
                reader._v1_fd,
                reader._objects,
                reader._manifests,
            }
            real_close = os.close

            def fault_transient(fd):
                # Fault only the read's file descriptor, never the walk's temporary closes.
                try:
                    target = os.readlink(f"/proc/self/fd/{fd}")
                except OSError:
                    target = ""
                if target.startswith(store_root + "/derived/v1/objects/") or target.startswith(
                    store_root + "/derived/v1/manifests/"
                ):
                    real_close(fd)
                    transient_faults.append(fd)
                    raise OSError("injected transient close refusal")
                return real_close(fd)

            with monkeypatch.context() as patch:
                patch.setattr(os, "close", fault_transient)
                with pytest.raises(derived_store.StoreError, match=INVALID):
                    reader.load(ident)
            assert len(transient_faults) == 1
            uncertain = transient_faults[0]
            assert reader._owner.fds == held and reader._owner.unknown == {uncertain}
            assert fd_count() == transient_base + len(held)
            latch_opens = []
            real_open = os.open

            def latch_open(*args, **kwargs):
                latch_opens.append(1)
                return real_open(*args, **kwargs)

            with monkeypatch.context() as patch:
                patch.setattr(os, "open", latch_open)
                with pytest.raises(derived_store.StoreError, match=INVALID):
                    reader.load(ident)
            assert latch_opens == []
            held_attempts = []

            def held_close(fd):
                held_attempts.append(fd)
                return real_close(fd)

            with monkeypatch.context() as patch:
                patch.setattr(os, "close", held_close)
                with pytest.raises(derived_store.StoreError, match=PENDING):
                    reader.close()
            assert sorted(held_attempts) == sorted(held)
            assert reader._owner.fds == set() and reader._owner.unknown == {uncertain}
            with monkeypatch.context() as patch:
                patch.setattr(os, "close", held_close)
                with pytest.raises(derived_store.StoreError, match=PENDING):
                    reader.close()
            assert len(held_attempts) == len(held)
        finally:
            # A latched pending refusal is the only close state left after the fault.
            if not reader._closed:
                try:
                    reader.close()
                except derived_store.StoreError:
                    pass

        close_base = fd_count()
        reader = derived_store.Store._open_existing(store_root, end=time.monotonic() + 30)
        try:
            held = {
                reader._root_fd,
                reader._derived_fd,
                reader._v1_fd,
                reader._objects,
                reader._manifests,
            }
            attempts = []
            real_close = os.close

            def fault_close(fd):
                attempts.append(fd)
                if fd in held:
                    real_close(fd)
                    raise OSError("injected close refusal")
                return real_close(fd)

            with monkeypatch.context() as patch:
                patch.setattr(os, "close", fault_close)
                with pytest.raises(derived_store.StoreError, match=PENDING):
                    reader.close()
            assert len(attempts) == len(held) and sorted(attempts) == sorted(held)
            assert reader._owner.fds == set() and reader._owner.unknown == held
            assert fd_count() == close_base
            pending_calls = []

            def pending_close(fd):
                pending_calls.append(fd)
                return real_close(fd)

            with monkeypatch.context() as patch:
                patch.setattr(os, "close", pending_close)
                with pytest.raises(derived_store.StoreError, match=PENDING):
                    reader.close()
            assert pending_calls == []
        finally:
            # A latched pending refusal is the only close state left after the fault.
            if not reader._closed:
                try:
                    reader.close()
                except derived_store.StoreError:
                    pass

        exit_base = fd_count()
        reader = derived_store.Store._open_existing(store_root, end=time.monotonic() + 30)
        try:
            held = {
                reader._root_fd,
                reader._derived_fd,
                reader._v1_fd,
                reader._objects,
                reader._manifests,
            }
            exit_faults = []
            real_close = os.close

            def fault_exit_close(fd):
                if fd in held:
                    exit_faults.append(fd)
                    real_close(fd)
                    raise OSError("injected exit close refusal")
                return real_close(fd)

            sentinel_exit = KeyboardInterrupt()
            with monkeypatch.context() as patch:
                patch.setattr(os, "close", fault_exit_close)
                with pytest.raises(KeyboardInterrupt) as excinfo:
                    with reader:
                        raise sentinel_exit
            assert excinfo.value is sentinel_exit
            assert sorted(exit_faults) == sorted(held)
            assert reader._owner.fds == set() and reader._owner.unknown == held
            assert fd_count() == exit_base
        finally:
            # A latched pending refusal is the only close state left after the fault.
            if not reader._closed:
                try:
                    reader.close()
                except derived_store.StoreError:
                    pass

        # Final rewalk and file cleanup fault subcases under unrelated
        # caller recovery: the present operation's actual close failure is
        # its primary - the caller's unrelated active exception never is -
        # so a physically closed pending reservation refuses every usable
        # setup/read/batch result instead of being returned with one.
        caller_base = fd_count()
        caller_pending = tuple(raw_ds._pending)
        caller_walks = []
        rewalk_faults = []
        rewalk_temp_closes = []
        rewalk_targets = []
        real_root = raw_ds._root
        real_open = os.open
        real_close = os.close
        held_targets = (
            store_root,
            store_root + "/derived",
            store_root + "/derived/v1",
            store_root + "/derived/v1/objects",
            store_root + "/derived/v1/manifests",
        )

        def caller_rewalk(owner, path):
            walked = real_root(owner, path)
            caller_walks.append(walked)
            return walked

        def rewalk_close_fault(fd):
            try:
                target = os.readlink(f"/proc/self/fd/{fd}")
            except OSError:
                target = ""
            if target in held_targets:
                rewalk_targets.append(target)
            if len(caller_walks) == 2 and fd == caller_walks[-1]:
                # After the rewalk returns, this number names only the
                # walk temporary root, so it is a descriptor identity.
                rewalk_temp_closes.append(fd)
            real_close(fd)
            if len(caller_walks) == 2 and fd == caller_walks[-1] and not rewalk_faults:
                rewalk_faults.append(fd)
                raise OSError(5, "synthetic close uncertainty")

        refused = None
        try:
            raise ValueError("synthetic caller recovery")
        except ValueError:
            with monkeypatch.context() as patch:
                patch.setattr(raw_ds, "_root", caller_rewalk)
                patch.setattr(os, "close", rewalk_close_fault)
                with pytest.raises(derived_store.StoreError, match=UNAVAILABLE) as excinfo:
                    refused = derived_store.Store._open_existing(
                        store_root, end=time.monotonic() + 30
                    )
        assert refused is None
        # The fixed refusal is the primary with no raw cause; the caller's
        # unrelated exception stays only implicit suppressed context.
        assert excinfo.value.__cause__ is None
        assert excinfo.value.__suppress_context__ is True
        assert len(caller_walks) == 2 and rewalk_faults == [caller_walks[-1]]
        faulted_rewalk = rewalk_faults[0]
        assert rewalk_temp_closes == [faulted_rewalk]
        assert not Path(f"/proc/self/fd/{faulted_rewalk}").exists()
        assert fd_count() == caller_base
        for target in held_targets:
            assert rewalk_targets.count(target) == (2 if target == store_root else 1)
        assert len(rewalk_targets) == 6
        retained = [
            owner
            for owner in raw_ds._pending
            if all(owner is not old for old in caller_pending)
        ]
        assert len(retained) == 1
        assert retained[0].unknown == {faulted_rewalk} and not retained[0].fds
        caller_pending2 = tuple(raw_ds._pending)
        caller_walks2 = []
        interrupt_faults = []
        sentinel_rewalk = KeyboardInterrupt("synthetic rewalk close interruption")

        def caller_rewalk2(owner, path):
            walked = real_root(owner, path)
            caller_walks2.append(walked)
            return walked

        def rewalk_interrupt_close(fd):
            real_close(fd)
            if len(caller_walks2) == 2 and fd == caller_walks2[-1] and not interrupt_faults:
                interrupt_faults.append(fd)
                raise sentinel_rewalk

        try:
            raise ValueError("synthetic caller recovery")
        except ValueError:
            with monkeypatch.context() as patch:
                patch.setattr(raw_ds, "_root", caller_rewalk2)
                patch.setattr(os, "close", rewalk_interrupt_close)
                with pytest.raises(KeyboardInterrupt) as excinfo:
                    derived_store.Store._open_existing(
                        store_root, end=time.monotonic() + 30
                    )
        assert excinfo.value is sentinel_rewalk
        assert len(caller_walks2) == 2 and interrupt_faults == [caller_walks2[-1]]
        assert not Path(f"/proc/self/fd/{interrupt_faults[0]}").exists()
        assert fd_count() == caller_base
        retained2 = [
            owner
            for owner in raw_ds._pending
            if all(owner is not old for old in caller_pending2)
        ]
        assert len(retained2) == 1
        assert retained2[0].unknown == set(interrupt_faults) and not retained2[0].fds
        file_base = fd_count()
        reader = derived_store.Store._open_existing(store_root, end=time.monotonic() + 30)
        try:
            held = {
                reader._root_fd,
                reader._derived_fd,
                reader._v1_fd,
                reader._objects,
                reader._manifests,
            }
            file_faults = []
            real_open = os.open
            real_close = os.close

            def file_close_fault(fd):
                try:
                    target = os.readlink(f"/proc/self/fd/{fd}")
                except OSError:
                    target = ""
                if (
                    target.startswith(store_root + "/derived/v1/objects/")
                    or target.startswith(store_root + "/derived/v1/manifests/")
                ) and not file_faults:
                    real_close(fd)
                    file_faults.append(fd)
                    raise OSError("synthetic file cleanup uncertainty")
                return real_close(fd)

            try:
                raise ValueError("synthetic caller recovery")
            except ValueError:
                with monkeypatch.context() as patch:
                    patch.setattr(os, "close", file_close_fault)
                    with pytest.raises(derived_store.StoreError, match=INVALID) as excinfo:
                        reader.load(ident)
            # The fixed refusal is the primary with no raw cause; the
            # caller's unrelated exception stays only implicit suppressed
            # context.
            assert excinfo.value.__cause__ is None
            assert excinfo.value.__suppress_context__ is True
            assert len(file_faults) == 1
            uncertain_file = file_faults[0]
            assert not Path(f"/proc/self/fd/{uncertain_file}").exists()
            assert reader._owner.fds == held and reader._owner.unknown == {uncertain_file}
            assert fd_count() == file_base + len(held)
            latch_opens = []

            def latch_open3(*args, **kwargs):
                latch_opens.append(1)
                return real_open(*args, **kwargs)

            with monkeypatch.context() as patch:
                patch.setattr(os, "open", latch_open3)
                with pytest.raises(derived_store.StoreError, match=INVALID):
                    reader.load(ident)
            assert latch_opens == []
            held_attempts = []

            def held_close3(fd):
                held_attempts.append(fd)
                return real_close(fd)

            with monkeypatch.context() as patch:
                patch.setattr(os, "close", held_close3)
                with pytest.raises(derived_store.StoreError, match=PENDING):
                    reader.close()
            assert sorted(held_attempts) == sorted(held)
            assert reader._owner.fds == set() and reader._owner.unknown == {uncertain_file}
            pending_calls = []

            def pending_close3(fd):
                pending_calls.append(fd)
                return real_close(fd)

            with monkeypatch.context() as patch:
                patch.setattr(os, "close", pending_close3)
                with pytest.raises(derived_store.StoreError, match=PENDING):
                    reader.close()
            assert pending_calls == []
        finally:
            # A latched pending refusal is the only close state left after the fault.
            if not reader._closed:
                try:
                    reader.close()
                except derived_store.StoreError:
                    pass

        # First actual interruption priority: an actual non-Exception
        # interruption inside the real rewalk or real read keeps its
        # identity over a later actual close interruption, and the retained
        # pending reservation stays truthfully accounted.
        first_base = fd_count()
        first_pending = tuple(raw_ds._pending)
        setup_observations = []
        setup_tracked = []
        setup_close_attempts = []
        real_root = raw_ds._root
        real_close = os.close
        first_setup = KeyboardInterrupt("synthetic first setup interruption")
        late_setup = SystemExit("synthetic later close interruption")

        def first_setup_walk(owner, path):
            observed = real_root(owner, path)
            setup_observations.append(observed)
            if len(setup_observations) == 2:
                setup_tracked.append(observed)
                raise first_setup
            return observed

        def late_setup_close(fd):
            real_close(fd)
            if setup_tracked and fd == setup_tracked[0] and not setup_close_attempts:
                setup_close_attempts.append(fd)
                raise late_setup

        with monkeypatch.context() as patch:
            patch.setattr(raw_ds, "_root", first_setup_walk)
            patch.setattr(os, "close", late_setup_close)
            with pytest.raises(KeyboardInterrupt) as excinfo:
                derived_store.Store._open_existing(store_root, end=time.monotonic() + 30)
        assert excinfo.value is first_setup
        assert setup_close_attempts == setup_tracked
        assert not Path(f"/proc/self/fd/{setup_tracked[0]}").exists()
        assert fd_count() == first_base
        retained3 = [
            owner
            for owner in raw_ds._pending
            if all(owner is not old for old in first_pending)
        ]
        assert len(retained3) == 1
        assert retained3[0].unknown == set(setup_tracked) and not retained3[0].fds
        read_base = fd_count()
        reader = derived_store.Store._open_existing(store_root, end=time.monotonic() + 30)
        try:
            held = {
                reader._root_fd,
                reader._derived_fd,
                reader._v1_fd,
                reader._objects,
                reader._manifests,
            }
            read_tracked = []
            read_close_attempts = []
            real_open = os.open
            real_close = os.close
            real_read = os.read
            first_read = KeyboardInterrupt("synthetic first read interruption")
            late_read = SystemExit("synthetic later close interruption")

            def first_read_probe(fd, bound, *args, **kwargs):
                data = real_read(fd, bound, *args, **kwargs)
                try:
                    target = os.readlink(f"/proc/self/fd/{fd}")
                except OSError:
                    target = ""
                if (
                    target.startswith(store_root + "/derived/v1/objects/")
                    or target.startswith(store_root + "/derived/v1/manifests/")
                ) and not read_tracked:
                    read_tracked.append(fd)
                    raise first_read
                return data

            def late_read_close(fd):
                real_close(fd)
                if read_tracked and fd == read_tracked[0] and not read_close_attempts:
                    read_close_attempts.append(fd)
                    raise late_read

            with monkeypatch.context() as patch:
                patch.setattr(os, "read", first_read_probe)
                patch.setattr(os, "close", late_read_close)
                with pytest.raises(KeyboardInterrupt) as excinfo:
                    reader.load(ident)
            assert excinfo.value is first_read
            assert read_close_attempts == read_tracked
            assert not Path(f"/proc/self/fd/{read_tracked[0]}").exists()
            assert reader._owner.fds == held and reader._owner.unknown == set(read_tracked)
            assert fd_count() == read_base + len(held)
            latch_opens = []

            def latch_open4(*args, **kwargs):
                latch_opens.append(1)
                return real_open(*args, **kwargs)

            with monkeypatch.context() as patch:
                patch.setattr(os, "open", latch_open4)
                with pytest.raises(derived_store.StoreError, match=INVALID):
                    reader.load(ident)
            assert latch_opens == []
            held_attempts4 = []

            def held_close4(fd):
                held_attempts4.append(fd)
                return real_close(fd)

            with monkeypatch.context() as patch:
                patch.setattr(os, "close", held_close4)
                with pytest.raises(derived_store.StoreError, match=PENDING):
                    reader.close()
            assert sorted(held_attempts4) == sorted(held)
            assert reader._owner.fds == set() and reader._owner.unknown == set(read_tracked)
            pending_calls4 = []

            def pending_close4(fd):
                pending_calls4.append(fd)
                return real_close(fd)

            with monkeypatch.context() as patch:
                patch.setattr(os, "close", pending_close4)
                with pytest.raises(derived_store.StoreError, match=PENDING):
                    reader.close()
            assert pending_calls4 == []
        finally:
            # A latched pending refusal is the only close state left after the fault.
            if not reader._closed:
                try:
                    reader.close()
                except derived_store.StoreError:
                    pass
    finally:
        writer.close()
