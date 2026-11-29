"""Existing-only OriginalStore custody witnesses for the named evaluation."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import hashlib
import os
import time

import pytest

from slaif_raggedized_helper import raw_snapshot_directory as raw_ds
from slaif_raggedized_helper import raw_snapshot_pin as pin
from slaif_raggedized_helper.source_admission import AdmissionError, OriginalStore
from test_raw_snapshot_pin_composition import setup_pair  # noqa: E402
from test_raw_snapshot_source_rows_composition import actual  # noqa: E402, F401
from test_structured_text_composition import create_store  # noqa: E402

TEXT = ("# Heading\n\n" + "alpha beta gamma delta. " * 600).encode("utf8")
UNAVAILABLE = "store unavailable"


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
    for sub in ("", "blobs", "revisions"):
        path = store_root + ("/" + sub if sub else "")
        fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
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


def test_stable_existing_only_reader_serves_native_pin_load(actual, tmp_path, monkeypatch):  # noqa: F811
    originals, derived, _mapping, _bundle, _batch, reps = actual
    _pair_originals, _pair_derived, root, a, _b, current = setup_pair(actual, tmp_path)
    store_root = str(originals.root)
    revision_id = reps[0].revision_id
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
    reader = OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
    try:
        assert type(reader) is OriginalStore
        assert fd_count() == baseline + 3
        record, blob = reader.read_verified(revision_id, max_bytes=len(TEXT))
        assert record.source.sha256 == hashlib.sha256(TEXT).hexdigest() and blob == TEXT
        owner = pin.PinOwner()
        try:
            captured = owner.acquire_selected_data(reader, derived, root)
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
        with pytest.raises(AdmissionError, match="invalid stored revision"):
            reader.read_original(revision_id)
        reader.close()
    assert opens == [] and closes == []


def test_refusals_keep_descriptor_custody(tmp_path, monkeypatch):
    end = time.monotonic() + 60
    for bad in (
        "",
        "/",
        "relative",
        str(tmp_path) + "/",
        str(tmp_path) + "//x",
        str(tmp_path) + "/./x",
        str(tmp_path) + "/../x",
        str(tmp_path) + "/\x00x",
        str(tmp_path) + ("/deep" * 65),
    ):
        with pytest.raises(AdmissionError, match=UNAVAILABLE):
            OriginalStore._open_existing(bad, end=end)
    with pytest.raises(AdmissionError, match=UNAVAILABLE):
        OriginalStore._open_existing(str(tmp_path / "missing"), end=end)
    with pytest.raises(AdmissionError, match=UNAVAILABLE):
        OriginalStore._open_existing(str(tmp_path), end=time.monotonic() - 5)
    with pytest.raises(AdmissionError, match=UNAVAILABLE):
        OriginalStore._open_existing(str(tmp_path), end="60")
    with pytest.raises(AdmissionError, match=UNAVAILABLE):
        OriginalStore._open_existing(str(tmp_path), end=float("inf"))
    with pytest.raises(AdmissionError, match=UNAVAILABLE):
        OriginalStore._open_existing(str(tmp_path), end=time.monotonic() + 121)
    with pytest.raises(AdmissionError, match=UNAVAILABLE):
        OriginalStore._open_existing(str(tmp_path), end=60)
    with pytest.raises(AdmissionError, match=UNAVAILABLE):
        OriginalStore._open_existing(str(tmp_path), end=True)
    with pytest.raises(AdmissionError, match=UNAVAILABLE):
        type("Sub", (OriginalStore,), {})._open_existing(str(tmp_path / "missing"), end=end)

    def layout(name, *, root_mode=0o700, blobs=True, revisions=True, blob_mode=0o700,
               blob_link=False):
        root = tmp_path / name
        root.mkdir(mode=root_mode)
        if blobs:
            if blob_link:
                target = tmp_path / (name + "-target")
                target.mkdir(mode=blob_mode)
                (root / "blobs").symlink_to(target)
            else:
                (root / "blobs").mkdir(mode=blob_mode)
        if revisions:
            (root / "revisions").mkdir(mode=0o700)
        return root

    base = fd_count()
    wrong_mode = layout("open-root", root_mode=0o755)
    wrong_before = namespace(str(wrong_mode))
    for root in (
        layout("no-children", blobs=False, revisions=False),
        layout("only-blobs", revisions=False),
        wrong_mode,
        layout("open-blobs", blob_mode=0o755),
        layout("linked-blobs", blob_link=True),
    ):
        with pytest.raises(AdmissionError, match=UNAVAILABLE):
            OriginalStore._open_existing(str(root), end=end)
    assert namespace(str(wrong_mode)) == wrong_before
    real_root = tmp_path / "linked-real"
    real_root.mkdir(mode=0o700)
    (real_root / "blobs").mkdir(mode=0o700)
    (real_root / "revisions").mkdir(mode=0o700)
    linked = tmp_path / "linked-root"
    linked.symlink_to(real_root)
    with pytest.raises(AdmissionError, match=UNAVAILABLE):
        OriginalStore._open_existing(str(linked), end=end)
    assert fd_count() == base

    writer, revisions = create_store(tmp_path, TEXT.decode("utf8"))
    try:
        store_root = str(writer.root)
        revision_id = revisions[0].revision_id
        open_base = fd_count()
        reader = OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        try:
            assert type(reader) is OriginalStore and fd_count() == open_base + 3
            held = {reader._root_fd, reader._children["blobs"], reader._children["revisions"]}
            record, blob = reader.read_verified(revision_id, max_bytes=len(TEXT))
            assert record.revision_id == revision_id and blob == TEXT
            assert reader._owner.fds == held and reader._owner.unknown == set()
            before = namespace(store_root)
            with pytest.raises(AdmissionError, match=UNAVAILABLE):
                reader.admit(tmp_path, revisions[0].source)
            with pytest.raises(AdmissionError, match=UNAVAILABLE):
                reader._publish("blobs", "f" * 64, b"x")
            assert namespace(store_root) == before
            old_ino = os.stat(store_root + "/blobs").st_ino
            os.rename(store_root + "/blobs", store_root + "/blobs.swapped")
            os.mkdir(store_root + "/blobs", 0o700)
            assert os.stat(store_root + "/blobs").st_ino != old_ino
            with pytest.raises(AdmissionError, match="invalid stored revision"):
                reader.read_original(revision_id)
            os.rmdir(store_root + "/blobs")
            os.rename(store_root + "/blobs.swapped", store_root + "/blobs")
            new_parent = tmp_path / "new-parent"
            new_parent.mkdir(mode=0o700)
            os.rename(store_root, new_parent / "store")
            assert not os.path.lexists(store_root)
            with pytest.raises(AdmissionError, match="invalid stored revision"):
                reader.read_original(revision_id)
            os.rename(new_parent / "store", store_root)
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
            with pytest.raises(AdmissionError, match="invalid stored revision"):
                reader.read_original(revision_id)
            reader.close()
        assert opens == [] and closes == []

        reader = OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        try:
            assert reader.read_original(revision_id) == TEXT
            real_monotonic = time.monotonic
            with monkeypatch.context() as patch:
                patch.setattr(time, "monotonic", lambda: real_monotonic() + 3600)
                with pytest.raises(AdmissionError, match="invalid stored revision"):
                    reader.read_original(revision_id)
            assert reader.read_original(revision_id) == TEXT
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
                    with pytest.raises(AdmissionError, match="store busy"):
                        reader.read_original(revision_id)
                    with pytest.raises(AdmissionError, match="store busy"):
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
                    with pytest.raises(AdmissionError, match="invalid stored revision"):
                        reader.read_original(revision_id)
                    with pytest.raises(AdmissionError, match="store close refused"):
                        reader.close()
                assert foreign_opens == [] and foreign_closes == []
        finally:
            reader.close()

        sentinel = KeyboardInterrupt()
        real_open = os.open

        def interrupt_open(path, flags, *args, **kwargs):
            if (flags & os.O_DIRECTORY) and path == "revisions":
                raise sentinel
            return real_open(path, flags, *args, **kwargs)

        interrupt_base = fd_count()
        with monkeypatch.context() as patch:
            patch.setattr(os, "open", interrupt_open)
            with pytest.raises(KeyboardInterrupt) as excinfo:
                OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        assert excinfo.value is sentinel and fd_count() == interrupt_base

        reader = OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        try:
            held = {reader._root_fd, reader._children["blobs"], reader._children["revisions"]}
            sentinel2 = KeyboardInterrupt()

            def interrupt_read(fd, size):
                raise sentinel2

            with monkeypatch.context() as patch:
                patch.setattr(os, "read", interrupt_read)
                with pytest.raises(KeyboardInterrupt) as excinfo:
                    reader.read_original(revision_id)
            assert excinfo.value is sentinel2
            assert reader._owner.fds == held and reader._owner.unknown == set()
            assert reader.read_original(revision_id) == TEXT
        finally:
            reader.close()

        reader = OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        walk_base = fd_count()
        try:
            held = {reader._root_fd, reader._children["blobs"], reader._children["revisions"]}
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
                with pytest.raises(AdmissionError, match="invalid stored revision"):
                    reader.read_original(revision_id)
            assert latch_opens == []
        finally:
            # A latched pending refusal is the only close state left after the fault.
            if not reader._closed:
                try:
                    reader.close()
                except AdmissionError:
                    pass

        reader = OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        walk_base2 = fd_count()
        try:
            held = {reader._root_fd, reader._children["blobs"], reader._children["revisions"]}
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
                except AdmissionError:
                    pass

        reader = OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        try:
            held = {reader._root_fd, reader._children["blobs"], reader._children["revisions"]}
            walk_base3 = fd_count()
            gone = tmp_path / "walk-gone"
            gone.mkdir(mode=0o700)
            os.rename(store_root, str(gone / "store"))
            assert not os.path.lexists(store_root)
            with pytest.raises(AdmissionError) as excinfo:
                reader.read_original(revision_id)
            assert excinfo.value.__context__ is None and excinfo.value.__cause__ is None
            for _ in range(3):
                with pytest.raises(FileNotFoundError):
                    reader._root_path_identity()
                assert reader._owner.fds == held
                assert reader._owner.unknown == set()
                assert fd_count() == walk_base3
            os.rename(str(gone / "store"), store_root)
            # The rename cycle changed the held root's ctime: the old reader's
            # signature is stale and it keeps refusing; a fresh reader serves.
            with pytest.raises(AdmissionError, match="invalid stored revision"):
                reader.read_original(revision_id)
            fresh = OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
            try:
                assert fresh.read_original(revision_id) == TEXT
            finally:
                fresh.close()
        finally:
            if not reader._closed:
                reader.close()
            if os.path.lexists(str(gone / "store")):
                os.rename(str(gone / "store"), store_root)
            gone.rmdir()

        transient_faults = []
        transient_base = fd_count()
        reader = OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        try:
            held = {reader._root_fd, reader._children["blobs"], reader._children["revisions"]}
            real_close = os.close

            def fault_transient(fd):
                # Fault only the read's file descriptor, never the walk's temporary closes.
                try:
                    target = os.readlink(f"/proc/self/fd/{fd}")
                except OSError:
                    target = ""
                if target.startswith(store_root + "/revisions/") or target.startswith(
                    store_root + "/blobs/"
                ):
                    real_close(fd)
                    transient_faults.append(fd)
                    raise OSError("injected transient close refusal")
                return real_close(fd)

            with monkeypatch.context() as patch:
                patch.setattr(os, "close", fault_transient)
                with pytest.raises(AdmissionError, match="invalid stored revision"):
                    reader.read_original(revision_id)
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
                with pytest.raises(AdmissionError, match="invalid stored revision"):
                    reader.read_original(revision_id)
            assert latch_opens == []
            held_attempts = []

            def held_close(fd):
                held_attempts.append(fd)
                return real_close(fd)

            with monkeypatch.context() as patch:
                patch.setattr(os, "close", held_close)
                with pytest.raises(AdmissionError, match="store close pending"):
                    reader.close()
            assert sorted(held_attempts) == sorted(held)
            assert reader._owner.fds == set() and reader._owner.unknown == {uncertain}
            with monkeypatch.context() as patch:
                patch.setattr(os, "close", held_close)
                with pytest.raises(AdmissionError, match="store close pending"):
                    reader.close()
            assert len(held_attempts) == len(held)
        finally:
            # A latched pending refusal is the only close state left after the fault.
            if not reader._closed:
                try:
                    reader.close()
                except AdmissionError:
                    pass

        close_base = fd_count()
        reader = OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        try:
            held = {reader._root_fd, reader._children["blobs"], reader._children["revisions"]}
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
                with pytest.raises(AdmissionError, match="store close pending"):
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
                with pytest.raises(AdmissionError, match="store close pending"):
                    reader.close()
            assert pending_calls == []
        finally:
            # A latched pending refusal is the only close state left after the fault.
            if not reader._closed:
                try:
                    reader.close()
                except AdmissionError:
                    pass

        # Bounded deterministic setup-window refusal: the real private child mode
        # is changed during the final observed root refresh of a fresh open, and
        # the repeated setup admission must refuse before the object returns.
        setup_base = fd_count()
        setup_opened = []
        setup_closed = []
        setup_live = set()
        setup_unknown_closes = []
        setup_held = set()
        setup_chmod_calls = []
        real_root = raw_ds._root
        real_open = os.open
        real_close = os.close
        components = len([part for part in store_root.split("/") if part])

        def setup_window_root(owner, path):
            if setup_chmod_calls:
                setup_held.update(setup_live)
                os.chmod(str(Path(path) / "revisions"), 0o750)
            setup_chmod_calls.append(1)
            return real_root(owner, path)

        def setup_record_open(*args, **kwargs):
            fd = real_open(*args, **kwargs)
            setup_opened.append(fd)
            setup_live.add(fd)
            return fd

        def setup_record_close(fd):
            if fd in setup_live:
                setup_live.discard(fd)
            else:
                setup_unknown_closes.append(fd)
            setup_closed.append(fd)
            return real_close(fd)

        with monkeypatch.context() as patch:
            patch.setattr(raw_ds, "_root", setup_window_root)
            patch.setattr(os, "open", setup_record_open)
            patch.setattr(os, "close", setup_record_close)
            with pytest.raises(AdmissionError, match=UNAVAILABLE):
                OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        assert len(setup_chmod_calls) == 2
        # Exactly the three held descriptors were live during the final observed
        # root refresh.
        assert len(setup_held) == 3
        assert os.stat(store_root + "/revisions").st_mode & 0o777 == 0o750
        # Every setup descriptor lifetime is closed exactly once: the three held
        # descriptors plus both temporary roots, with no unknown-number close or
        # retry and no live descriptor left.
        assert len(setup_opened) == 2 * components + 4
        assert len(setup_closed) == 2 * components + 4
        assert setup_unknown_closes == []
        assert setup_live == set()
        # No usable store: the mutated layout still refuses an unpatched open.
        with pytest.raises(AdmissionError, match=UNAVAILABLE):
            OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        assert fd_count() == setup_base
        # Restored mode: a fresh reader serves and closes cleanly.
        os.chmod(store_root + "/revisions", 0o700)
        fresh_reader = OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        try:
            assert fresh_reader.read_original(revision_id) == TEXT
        finally:
            fresh_reader.close()
        assert fd_count() == setup_base
        assert fresh_reader._owner.fds == set() and fresh_reader._owner.unknown == set()

        # Final root permission change: the real private root mode is changed
        # after the real final walk returns, before the final held and rewalked
        # observations of a fresh open, and the setup admission must refuse
        # before the object returns; the restored layout opens and serves
        # cleanly again.
        mode_base = fd_count()
        mode_changes = []
        mode_real_root = raw_ds._root

        def mode_window_root(owner, path):
            descriptor = mode_real_root(owner, path)
            if len(mode_changes) == 1:
                os.chmod(str(path), 0o750)
            mode_changes.append(1)
            return descriptor

        with monkeypatch.context() as patch:
            patch.setattr(raw_ds, "_root", mode_window_root)
            with pytest.raises(AdmissionError, match=UNAVAILABLE):
                OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        assert len(mode_changes) == 2
        assert os.stat(store_root).st_mode & 0o777 == 0o750
        assert fd_count() == mode_base
        # The mutated layout still refuses an unpatched open.
        with pytest.raises(AdmissionError, match=UNAVAILABLE):
            OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        os.chmod(store_root, 0o700)
        mode_fresh = OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        try:
            assert mode_fresh.read_original(revision_id) == TEXT
        finally:
            mode_fresh.close()
        assert fd_count() == mode_base
        assert mode_fresh._owner.fds == set() and mode_fresh._owner.unknown == set()

        # Caller recovery with a true close followed by uncertainty: under an
        # active unrelated caller exception, the final temporary root close is
        # physically closed and then reports uncertainty; setup must refuse with
        # the fixed error, retain a fresh pending-owner identity, and release no
        # usable reader.
        recovery_base = fd_count()
        recovery_walks = []
        recovery_faulted = []
        recovery_owner = []
        recovery_real_root = raw_ds._root
        recovery_real_close = os.close
        recovery_pending_before = list(raw_ds._pending)

        def recovery_observe(owner, path):
            recovery_owner.append(owner)
            descriptor = recovery_real_root(owner, path)
            recovery_walks.append(descriptor)
            return descriptor

        def recovery_close(fd):
            recovery_real_close(fd)
            if len(recovery_walks) == 2 and fd == recovery_walks[-1] and not recovery_faulted:
                recovery_faulted.append(fd)
                raise OSError(5, "synthetic close uncertainty")

        with monkeypatch.context() as patch:
            patch.setattr(raw_ds, "_root", recovery_observe)
            patch.setattr(os, "close", recovery_close)
            try:
                raise ValueError("synthetic caller recovery")
            except ValueError:
                with pytest.raises(AdmissionError, match=UNAVAILABLE):
                    OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        assert recovery_owner and recovery_owner[0] is recovery_owner[-1]
        assert len(recovery_walks) == 2
        assert len(recovery_faulted) == 1 and recovery_faulted[0] == recovery_walks[-1]
        owner = recovery_owner[0]
        assert owner not in recovery_pending_before and owner in raw_ds._pending
        assert owner.unknown == set(recovery_faulted) and owner.fds == set()
        assert owner.pid == os.getpid()
        assert not os.path.exists(f"/proc/self/fd/{recovery_faulted[0]}")
        assert fd_count() == recovery_base

        # First actual interruption with a later ordinary close: the real
        # second walk acquires its temporary descriptor and then raises its
        # interruption; the true close of that temporary reports ordinary
        # uncertainty afterwards; the first interruption keeps its identity
        # through the owned temporary teardown and the fresh pending-owner
        # identity remains truthful.
        interrupt_base = fd_count()
        interrupt_sentinel = KeyboardInterrupt("synthetic scoped interruption")
        interrupt_walks = []
        interrupt_closed = []
        interrupt_owner = []
        interrupt_real_root = raw_ds._root
        interrupt_real_close = os.close
        interrupt_pending_before = list(raw_ds._pending)

        def interrupt_observe(owner, path):
            interrupt_owner.append(owner)
            descriptor = interrupt_real_root(owner, path)
            interrupt_walks.append(descriptor)
            if len(interrupt_walks) == 2:
                raise interrupt_sentinel
            return descriptor

        def interrupt_close(fd):
            interrupt_real_close(fd)
            if len(interrupt_walks) == 2 and fd == interrupt_walks[-1] and not interrupt_closed:
                interrupt_closed.append(fd)
                raise OSError(5, "synthetic close uncertainty")

        with monkeypatch.context() as patch:
            patch.setattr(raw_ds, "_root", interrupt_observe)
            patch.setattr(os, "close", interrupt_close)
            with pytest.raises(KeyboardInterrupt) as excinfo:
                OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        assert excinfo.value is interrupt_sentinel
        assert interrupt_owner and interrupt_owner[0] is interrupt_owner[-1]
        assert len(interrupt_walks) == 2
        assert len(interrupt_closed) == 1 and interrupt_closed[0] == interrupt_walks[-1]
        interrupt_obj = interrupt_owner[0]
        assert interrupt_obj not in interrupt_pending_before and interrupt_obj in raw_ds._pending
        assert interrupt_obj.unknown == set(interrupt_closed) and interrupt_obj.fds == set()
        assert not os.path.exists(f"/proc/self/fd/{interrupt_closed[0]}")
        assert fd_count() == interrupt_base

        # Read release under caller recovery: a healthy reader performs the
        # genuine revision and blob data custody work, then its actual final
        # read-release rewalk close is physically closed and reports
        # uncertainty under an active unrelated caller exception; no result is
        # released after the real data work, the fresh pending-owner identity is
        # retained with the held set intact, and the latched owner refuses the
        # next observation before any open and the close reports pending.
        reader = OriginalStore._open_existing(store_root, end=time.monotonic() + 60)
        try:
            held = {reader._root_fd, reader._children["blobs"], reader._children["revisions"]}
            release_base = fd_count()
            release_walks = []
            release_faulted = []
            release_real_root = raw_ds._root
            release_real_close = os.close
            release_pending_before = list(raw_ds._pending)

            def release_observe(owner, path):
                descriptor = release_real_root(owner, path)
                release_walks.append(descriptor)
                return descriptor

            def release_close(fd):
                release_real_close(fd)
                if len(release_walks) == 4 and fd == release_walks[-1] and not release_faulted:
                    release_faulted.append(fd)
                    raise OSError(5, "synthetic close uncertainty")

            with monkeypatch.context() as patch:
                patch.setattr(raw_ds, "_root", release_observe)
                patch.setattr(os, "close", release_close)
                try:
                    raise ValueError("synthetic caller recovery")
                except ValueError:
                    with pytest.raises(AdmissionError, match="invalid stored revision"):
                        reader.read_original(revision_id)
            assert len(release_walks) == 4
            assert len(release_faulted) == 1 and release_faulted[0] == release_walks[-1]
            assert reader._owner not in release_pending_before
            assert reader._owner in raw_ds._pending
            assert reader._owner.unknown == set(release_faulted) and reader._owner.fds == held
            assert not os.path.exists(f"/proc/self/fd/{release_faulted[0]}")
            assert fd_count() == release_base
            latch_opens = []
            real_open = os.open

            def latch_open(*args, **kwargs):
                latch_opens.append(1)
                return real_open(*args, **kwargs)

            with monkeypatch.context() as patch:
                patch.setattr(os, "open", latch_open)
                with pytest.raises(AdmissionError, match="invalid stored revision"):
                    reader.read_original(revision_id)
            assert latch_opens == []
            held_attempts = []

            def held_close(fd):
                held_attempts.append(fd)
                return release_real_close(fd)

            with monkeypatch.context() as patch:
                patch.setattr(os, "close", held_close)
                with pytest.raises(AdmissionError, match="store close pending"):
                    reader.close()
            assert sorted(held_attempts) == sorted(held)
            assert reader._owner.fds == set() and reader._owner.unknown == set(release_faulted)
        finally:
            # A latched pending refusal is the only close state left after the fault.
            if not reader._closed:
                try:
                    reader.close()
                except AdmissionError:
                    pass
    finally:
        writer.close()
