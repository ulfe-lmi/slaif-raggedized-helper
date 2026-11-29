import json

import pytest

from slaif_raggedized_helper import embedding_artifacts, embedding_space, embedding_staging
from test_embedding_space import fixture


def test_schema2_copy_and_cleanup(tmp_path):
    root = tmp_path / "source"
    manifest, _, _, d, t = fixture(root)
    weight = next(x for x in manifest["files"] if x["role"] == "weights")
    (root / weight["path"]).rename(root / "pytorch_model.bin")
    weight["path"] = "pytorch_model.bin"
    manifest.update(schema=2, checkpoint_format="pytorch-state-dict")
    raw = json.dumps(manifest).encode()
    inv = embedding_artifacts.verify_artifacts(raw, root)
    expected = embedding_space.admit(raw, root, d, t, inv.inventory_id)
    (root / "custom.py").write_text("canary")
    with embedding_staging.stage(raw, root, d, t, inv.inventory_id) as staged:
        path = staged.path
        assert staged.space == expected
        assert {str(p.relative_to(path)) for p in path.rglob("*") if p.is_file()} == {
            f.path for f in inv.files
        }
        for f in inv.files:
            assert (path / f.path).read_bytes() == (root / f.path).read_bytes()
    assert not path.exists()
    assert (root / "custom.py").read_text() == "canary"
    with pytest.raises(RuntimeError):
        with embedding_staging.stage(raw, root, d, t, inv.inventory_id) as staged:
            path = staged.path
            raise RuntimeError
    assert not path.exists()


def test_mutation_after_admission_refused(tmp_path, monkeypatch):
    root = tmp_path / "source"
    _, raw, inv, d, t = fixture(root)
    embedding_space.admit(raw, root, d, t, inv.inventory_id)
    original = embedding_space.admit

    def mutate(*args, **kwargs):
        result = original(*args, **kwargs)
        (root / "tokenizer.json").write_bytes(b"changed")
        return result

    monkeypatch.setattr(embedding_space, "admit", mutate)
    with pytest.raises(ValueError):
        with embedding_staging.stage(raw, root, d, t, inv.inventory_id, parent=tmp_path):
            pytest.fail("staged changed bytes")
    assert sorted(p.name for p in tmp_path.iterdir()) == ["source"]


def test_bad_parent_timeout_and_source(tmp_path):
    root = tmp_path / "source"
    _, raw, inv, d, t = fixture(root)
    embedding_space.admit(raw, root, d, t, inv.inventory_id)
    parent = tmp_path / "public"
    parent.mkdir(mode=0o755)
    for kwargs in ({"parent": parent}, {"timeout": 1e-100}):
        with pytest.raises(ValueError):
            with embedding_staging.stage(raw, root, d, t, inv.inventory_id, **kwargs):
                pytest.fail("unexpected stage")
    (root / "tokenizer.json").unlink()
    (root / "tokenizer.json").symlink_to(root / "config.json")
    with pytest.raises(ValueError):
        with embedding_staging.stage(raw, root, d, t, inv.inventory_id):
            pytest.fail("unexpected stage")


def test_interrupted_copy_cleans_up(tmp_path, monkeypatch):
    root = tmp_path / "source"
    _, raw, inv, d, t = fixture(root)
    embedding_space.admit(raw, root, d, t, inv.inventory_id)
    original_open = embedding_artifacts._open_file
    original_admit = embedding_space.admit
    copying = False
    calls = []

    def admit(*args, **kwargs):
        nonlocal copying
        result = original_admit(*args, **kwargs)
        copying = True
        return result

    def interrupted(*args):
        if copying:
            calls.append(True)
            raise OSError("interrupted private path")
        return original_open(*args)

    monkeypatch.setattr(embedding_space, "admit", admit)
    monkeypatch.setattr(embedding_artifacts, "_open_file", interrupted)
    with pytest.raises(embedding_staging.StagingRefused):
        with embedding_staging.stage(raw, root, d, t, inv.inventory_id, parent=tmp_path):
            pytest.fail("unexpected stage")
    assert calls == [True]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["source"]


def test_parent_swap_is_refused_and_owned_tree_cleaned(tmp_path, monkeypatch):
    import os

    root = tmp_path / "source"
    _, raw, inv, d, t = fixture(root)
    embedding_space.admit(raw, root, d, t, inv.inventory_id)
    parent = tmp_path / "parent"
    parent.mkdir(mode=0o700)
    moved = tmp_path / "moved"
    foreign = tmp_path / "foreign"
    foreign.mkdir(mode=0o700)
    (foreign / "keep").write_bytes(b"keep")
    real = os.mkdir
    calls = []

    def swap(name, mode=0o777, *, dir_fd=None):
        if str(name).startswith("embedding-stage-"):
            calls.append(dir_fd)
            parent.rename(moved)
            parent.symlink_to(foreign, target_is_directory=True)
        return real(name, mode, dir_fd=dir_fd)

    monkeypatch.setattr(os, "mkdir", swap)
    with pytest.raises(embedding_staging.StagingRefused, match="^staging refused$"):
        with embedding_staging.stage(raw, root, d, t, inv.inventory_id, parent=parent):
            pytest.fail("replacement parent admitted")
    assert len(calls) == 1 and calls[0] is not None
    assert list(moved.iterdir()) == []
    assert [(p.name, p.read_bytes()) for p in foreign.iterdir()] == [("keep", b"keep")]


def test_mutation_during_copy_refused(tmp_path, monkeypatch):
    import os

    root = tmp_path / "source"
    _, raw, inv, d, t = fixture(root)
    embedding_space.admit(raw, root, d, t, inv.inventory_id)
    original_admit = embedding_space.admit
    original_read = os.read
    copying = False
    changed = []

    def admit(*args, **kwargs):
        nonlocal copying
        result = original_admit(*args, **kwargs)
        copying = True
        return result

    def read(fd, size):
        data = original_read(fd, size)
        if copying and data and not changed:
            target = os.readlink(f"/proc/self/fd/{fd}")
            if target == str(root / "tokenizer.json"):
                (root / "tokenizer.json").write_bytes(b"X" * len(data))
                changed.append(True)
        return data

    monkeypatch.setattr(embedding_space, "admit", admit)
    monkeypatch.setattr(os, "read", read)
    with pytest.raises(embedding_staging.StagingRefused):
        with embedding_staging.stage(raw, root, d, t, inv.inventory_id, parent=tmp_path):
            pytest.fail("changed source admitted")
    assert changed == [True]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["source"]


def test_shared_deadline_expires_after_first_admission(tmp_path, monkeypatch):
    root = tmp_path / "source"
    _, raw, inv, d, t = fixture(root)
    embedding_space.admit(raw, root, d, t, inv.inventory_id)
    original = embedding_space.admit
    clock = [100.0]
    timeouts = []
    monkeypatch.setattr(embedding_staging.time, "monotonic", lambda: clock[0])

    def delayed(*args, **kwargs):
        timeouts.append(kwargs["timeout"])
        result = original(*args, **kwargs)
        clock[0] += 3
        return result

    monkeypatch.setattr(embedding_space, "admit", delayed)
    with pytest.raises(embedding_staging.StagingRefused):
        with embedding_staging.stage(raw, root, d, t, inv.inventory_id, parent=tmp_path, timeout=2):
            pytest.fail("expired stage admitted")
    assert timeouts == [2]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["source"]


def test_refusal_traceback_is_sanitized(tmp_path):
    import traceback

    root = tmp_path / "source"
    _, raw, inv, d, t = fixture(root)
    embedding_space.admit(raw, root, d, t, inv.inventory_id)
    secret = "private-parent-canary-12345"
    with pytest.raises(embedding_staging.StagingRefused) as caught:
        with embedding_staging.stage(raw, root, d, t, inv.inventory_id, parent=tmp_path / secret):
            pytest.fail("missing parent admitted")
    assert secret not in str(caught.value)
    assert secret not in "".join(traceback.format_exception(caught.value))


@pytest.mark.parametrize("timeout", [0, -1, 121, float("nan"), float("inf"), True, "1"])
def test_timeout_validation(tmp_path, timeout):
    root = tmp_path / "source"
    _, raw, inv, d, t = fixture(root)
    embedding_space.admit(raw, root, d, t, inv.inventory_id)
    with pytest.raises(embedding_staging.StagingRefused):
        with embedding_staging.stage(raw, root, d, t, inv.inventory_id, timeout=timeout):
            pytest.fail("invalid timeout admitted")


def test_cleanup_failure_preserves_caller_exception(tmp_path, monkeypatch):
    root = tmp_path / "source"
    _, raw, inv, d, t = fixture(root)
    embedding_space.admit(raw, root, d, t, inv.inventory_id)
    original = embedding_staging._cleanup

    def failing(entries):
        original(entries)
        raise RuntimeError("staging cleanup failed")

    monkeypatch.setattr(embedding_staging, "_cleanup", failing)
    with pytest.raises(LookupError, match="caller") as exc:
        with embedding_staging.stage(raw, root, d, t, inv.inventory_id, parent=tmp_path):
            raise LookupError("caller")
    assert exc.value.__notes__ == ["staging cleanup failed"]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["source"]


@pytest.mark.parametrize("change", ["same_size", "longer", "shorter"])
def test_bytes_changed_before_copy_refused(tmp_path, monkeypatch, change):
    root = tmp_path / "source"
    _, raw, inv, d, t = fixture(root)
    embedding_space.admit(raw, root, d, t, inv.inventory_id)
    original = embedding_space.admit
    changed = []

    def mutate(*args, **kwargs):
        result = original(*args, **kwargs)
        target = root / "tokenizer.json"
        data = target.read_bytes()
        replacement = {"same_size": b"x" * len(data), "longer": data + b"x", "shorter": b""}
        target.write_bytes(replacement[change])
        changed.append(True)
        return result

    monkeypatch.setattr(embedding_space, "admit", mutate)
    with pytest.raises(embedding_staging.StagingRefused):
        with embedding_staging.stage(raw, root, d, t, inv.inventory_id, parent=tmp_path):
            pytest.fail("changed source admitted")
    assert changed == [True]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["source"]


def test_write_interruption_removes_partial_files(tmp_path, monkeypatch):
    import os

    root = tmp_path / "source"
    _, raw, inv, d, t = fixture(root)
    embedding_space.admit(raw, root, d, t, inv.inventory_id)
    original = os.write
    writes = []

    def interrupted(fd, data):
        writes.append(len(data))
        if len(writes) == 1:
            return original(fd, data[:1])
        raise OSError("injected copy failure")

    monkeypatch.setattr(os, "write", interrupted)
    with pytest.raises(embedding_staging.StagingRefused):
        with embedding_staging.stage(raw, root, d, t, inv.inventory_id, parent=tmp_path):
            pytest.fail("partial copy admitted")
    assert len(writes) == 2
    assert sorted(p.name for p in tmp_path.iterdir()) == ["source"]


def test_deadline_expires_during_copy(tmp_path, monkeypatch):
    import os

    root = tmp_path / "source"
    _, raw, inv, d, t = fixture(root)
    embedding_space.admit(raw, root, d, t, inv.inventory_id)
    original_admit = embedding_space.admit
    original_read = os.read
    clock = [100.0]
    copying = False
    reads = []
    monkeypatch.setattr(embedding_staging.time, "monotonic", lambda: clock[0])

    def admitted(*args, **kwargs):
        nonlocal copying
        result = original_admit(*args, **kwargs)
        copying = True
        return result

    def delayed(fd, size):
        result = original_read(fd, size)
        if copying and result:
            reads.append(size)
            clock[0] += 3
        return result

    monkeypatch.setattr(embedding_space, "admit", admitted)
    monkeypatch.setattr(os, "read", delayed)
    with pytest.raises(embedding_staging.StagingRefused):
        with embedding_staging.stage(raw, root, d, t, inv.inventory_id, parent=tmp_path, timeout=2):
            pytest.fail("expired copy admitted")
    assert reads == [65536]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["source"]


def test_source_and_parent_symlink_refusal(tmp_path):
    from dataclasses import replace

    root = tmp_path / "source"
    _, raw, inv, d, t = fixture(root)
    embedding_space.admit(raw, root, d, t, inv.inventory_id)
    link = tmp_path / "link"
    link.symlink_to(root, target_is_directory=True)
    with pytest.raises(embedding_staging.StagingRefused):
        with embedding_staging.stage(raw, link, d, replace(t, artifact=link / "tokenizer.json"),
                                     inv.inventory_id):
            pytest.fail("symlink source admitted")
    with pytest.raises(embedding_staging.StagingRefused):
        with embedding_staging.stage(raw, root, d, t, inv.inventory_id, parent=link):
            pytest.fail("symlink parent admitted")


@pytest.mark.parametrize("case", ["file", "total"])
def test_manifest_size_bounds_without_allocation(tmp_path, case):
    root = tmp_path / "source"
    manifest, raw, inv, d, t = fixture(root)
    embedding_space.admit(raw, root, d, t, inv.inventory_id)
    weight = next(entry for entry in manifest["files"] if entry["role"] == "weights")
    if case == "file":
        weight["size"] = 4 * 1024**3 + 1
    else:
        fixed_total = sum(entry["size"] for entry in manifest["files"] if entry is not weight)
        weight["size"] = 4 * 1024**3
        second = dict(weight, path="second.safetensors", size=4 * 1024**3 - fixed_total)
        manifest["files"].append(second)
        embedding_artifacts._admit(json.dumps(manifest).encode())
        second["size"] += 1
    oversized = json.dumps(manifest).encode()
    with pytest.raises(embedding_artifacts.ArtifactRefused):
        embedding_artifacts._admit(oversized)
    with pytest.raises(embedding_staging.StagingRefused):
        with embedding_staging.stage(oversized, root, d, t, inv.inventory_id):
            pytest.fail("oversized manifest admitted")


@pytest.mark.parametrize("case", ["root", "nested"])
def test_directory_open_failure_cleans_created_directory(tmp_path, monkeypatch, case):
    import errno
    import os

    root = tmp_path / "source"
    _, raw, inv, d, t = fixture(root)
    embedding_space.admit(raw, root, d, t, inv.inventory_id)
    parent = tmp_path / "parent"
    parent.mkdir(mode=0o700)
    with embedding_staging.stage(raw, root, d, t, inv.inventory_id, parent=parent) as staged:
        assert staged.space.inventory_id == inv.inventory_id
    assert list(parent.iterdir()) == []
    original = os.open
    original_mkdir = os.mkdir
    reached = []
    created = []

    def mkdir(name, mode=0o777, *, dir_fd=None):
        result = original_mkdir(name, mode, dir_fd=dir_fd)
        if str(name).startswith("embedding-stage-"):
            created.append(True)
        return result

    def fail(name, flags, mode=0o777, *, dir_fd=None):
        leaf = os.fspath(name)
        targeted = ((case == "root" and leaf.startswith("embedding-stage-")) or
                    (case == "nested" and leaf == "1_Pooling"))
        if created and targeted and dir_fd is not None and flags & os.O_DIRECTORY:
            reached.append(True)
            raise OSError(errno.EMFILE, "injected descriptor exhaustion")
        return original(name, flags, mode, dir_fd=dir_fd)

    monkeypatch.setattr(os, "mkdir", mkdir)
    monkeypatch.setattr(os, "open", fail)
    with pytest.raises(embedding_staging.StagingRefused, match="^staging refused$") as exc:
        with embedding_staging.stage(raw, root, d, t, inv.inventory_id, parent=parent):
            pytest.fail("directory open unexpectedly succeeded")
    assert created == [True] and reached == [True]
    assert not getattr(exc.value, "__notes__", [])
    assert list(parent.iterdir()) == []


def test_fixed_end_validation_and_late_first_refusal(tmp_path, monkeypatch):
    import os

    root = tmp_path / "source"
    _, raw, inv, d, t = fixture(root)
    embedding_space.admit(raw, root, d, t, inv.inventory_id)
    parent = tmp_path / "parent"
    parent.mkdir(mode=0o700)
    original_mkdir = os.mkdir
    mkdir_calls = []

    def recorded(name, mode=0o777, *, dir_fd=None):
        mkdir_calls.append(str(name))
        return original_mkdir(name, mode, dir_fd=dir_fd)

    monkeypatch.setattr(os, "mkdir", recorded)
    original_admit = embedding_space.admit
    admit_calls = []
    timeouts = []

    def counted(*args, **kwargs):
        admit_calls.append(1)
        return original_admit(*args, **kwargs)

    monkeypatch.setattr(embedding_space, "admit", counted)
    now = embedding_staging.time.monotonic()
    for end in (now + 200.0, now - 1.0, now, int(now + 20.0), True, "20.0", None,
                float("nan"), float("inf"), -float("inf")):
        with pytest.raises(embedding_staging.StagingRefused, match="^staging refused$"):
            with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                     end=end, parent=parent):
                pytest.fail("invalid fixed end admitted")
    assert admit_calls == []
    assert mkdir_calls == []
    assert sorted(p.name for p in tmp_path.iterdir()) == ["parent", "source"]
    clock = [100.0]
    monkeypatch.setattr(embedding_staging.time, "monotonic", lambda: clock[0])

    def late_first(*args, **kwargs):
        timeouts.append(kwargs["timeout"])
        result = original_admit(*args, **kwargs)
        clock[0] += 10
        return result

    monkeypatch.setattr(embedding_space, "admit", late_first)
    with pytest.raises(embedding_staging.StagingRefused, match="^staging refused$"):
        with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                 end=104.0, parent=parent):
            pytest.fail("lapsed end admitted")
    assert timeouts == [4.0]
    assert mkdir_calls == []
    assert list(parent.iterdir()) == []
    # The actual second manifest parse reaches the end: no parent inference after it.
    clock[0] = 100.0
    first_inventory_done = False
    parent_resolutions = []
    actual_manifest = embedding_artifacts._admit
    actual_gettempdir = embedding_staging.tempfile.gettempdir

    def inventory(*args, **kwargs):
        nonlocal first_inventory_done
        result = original_admit(*args, **kwargs)
        first_inventory_done = True
        return result

    def manifest(raw_bytes):
        result = actual_manifest(raw_bytes)
        if first_inventory_done:
            clock[0] = 105.0
        return result

    def temporary_parent():
        parent_resolutions.append(clock[0])
        return actual_gettempdir()

    monkeypatch.setattr(embedding_space, "admit", inventory)
    monkeypatch.setattr(embedding_artifacts, "_admit", manifest)
    monkeypatch.setattr(embedding_staging.tempfile, "gettempdir", temporary_parent)
    with pytest.raises(embedding_staging.StagingRefused, match="^staging refused$"):
        with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                 end=104.0):
            pytest.fail("parent inference after the lapsed end")
    assert first_inventory_done
    assert parent_resolutions == []
    assert mkdir_calls == []
    # An actual expiry during bounded name preparation stops the real stage
    # creation before any directory attempt, with the prepared name unused.
    clock[0] = 100.0
    monkeypatch.setattr(embedding_space, "admit", original_admit)
    monkeypatch.setattr(embedding_artifacts, "_admit", actual_manifest)
    monkeypatch.setattr(embedding_staging.tempfile, "gettempdir", actual_gettempdir)
    names_prepared = 0
    actual_token_hex = embedding_staging.secrets.token_hex

    def late_name(size):
        nonlocal names_prepared
        generated = actual_token_hex(size)
        names_prepared += 1
        clock[0] = 105.0
        return generated

    monkeypatch.setattr(embedding_staging.secrets, "token_hex", late_name)
    with pytest.raises(embedding_staging.StagingRefused, match="^staging refused$"):
        with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                 end=104.0, parent=parent):
            pytest.fail("expiry during name preparation admitted")
    assert names_prepared == 1
    assert mkdir_calls == []
    assert list(parent.iterdir()) == []


def test_fixed_end_stable_slices_and_late_staged_refusal(tmp_path, monkeypatch):
    import os
    from pathlib import Path

    root = tmp_path / "source"
    _, raw, inv, d, t = fixture(root)
    expected = embedding_space.admit(raw, root, d, t, inv.inventory_id)
    parent = tmp_path / "parent"
    parent.mkdir(mode=0o700)
    clock = [100.0]
    monkeypatch.setattr(embedding_staging.time, "monotonic", lambda: clock[0])
    original_admit = embedding_space.admit
    slices = []
    slice_clocks = []

    def measured(*args, **kwargs):
        slices.append(kwargs["timeout"])
        slice_clocks.append(clock[0])
        result = original_admit(*args, **kwargs)
        clock[0] += 2
        return result

    monkeypatch.setattr(embedding_space, "admit", measured)
    with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                             end=120.0, parent=parent) as staged:
        assert staged.space == expected
        path = staged.path
        assert path.parent == parent
        assert {str(p.relative_to(path)) for p in path.rglob("*") if p.is_file()} == {
            f.path for f in inv.files
        }
        for f in inv.files:
            assert (path / f.path).read_bytes() == (root / f.path).read_bytes()
    assert not path.exists()
    assert sorted(p.name for p in tmp_path.iterdir()) == ["parent", "source"]
    assert slices == [20.0, 18.0]
    assert slices[0] + slice_clocks[0] == slices[1] + slice_clocks[1] == 120.0
    late = tmp_path / "late"
    late.mkdir(mode=0o700)
    clock[0] = 100.0
    original_verify = embedding_artifacts.verify_artifacts
    verifies = []

    def late_verify(*args, **kwargs):
        verifies.append(1)
        result = original_verify(*args, **kwargs)
        if len(verifies) == 2:
            clock[0] = 106.0
        return result

    monkeypatch.setattr(embedding_artifacts, "verify_artifacts", late_verify)
    late_slices = []
    late_clocks = []

    def late_measured(*args, **kwargs):
        late_slices.append(kwargs["timeout"])
        late_clocks.append(clock[0])
        result = original_admit(*args, **kwargs)
        clock[0] += 2
        return result

    monkeypatch.setattr(embedding_space, "admit", late_measured)
    with pytest.raises(embedding_staging.StagingRefused, match="^staging refused$"):
        with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                 end=105.0, parent=late):
            pytest.fail("staged reread past the end admitted")
    assert verifies == [1, 1]
    assert late_slices == [5.0, 3.0]
    assert late_slices[0] + late_clocks[0] == late_slices[1] + late_clocks[1] == 105.0
    assert list(late.iterdir()) == []
    assert sorted(p.name for p in tmp_path.iterdir()) == ["late", "parent", "source"]
    # The actual staged inventory reaches the end: refusal at the real staged return,
    # before later path observations and mode changes, with the exact new stage cleaned.
    staged_late = tmp_path / "staged-late"
    staged_late.mkdir(mode=0o700)
    clock[0] = 100.0
    inventory_calls = []
    late_observations = []
    actual_path_check = embedding_staging._path_matches

    def second_inventory(*args, **kwargs):
        result = original_admit(*args, **kwargs)
        inventory_calls.append(1)
        if len(inventory_calls) == 2:
            clock[0] = 105.0
        return result

    def observed_path_check(*args, **kwargs):
        if clock[0] >= 104.0:
            late_observations.append(1)
        return actual_path_check(*args, **kwargs)

    monkeypatch.setattr(embedding_space, "admit", second_inventory)
    monkeypatch.setattr(embedding_staging, "_path_matches", observed_path_check)
    with pytest.raises(embedding_staging.StagingRefused, match="^staging refused$"):
        with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                 end=104.0, parent=staged_late):
            pytest.fail("late staged reread admitted")
    assert inventory_calls == [1, 1]
    assert late_observations == []
    assert list(staged_late.iterdir()) == []
    # The first stage interruption keeps its identity through a true source-root close
    # fault, and the owner still reaches the actual parent release.
    tail = tmp_path / "tail"
    tail.mkdir(mode=0o700)
    clock[0] = 100.0
    actual_parent = embedding_staging._parent
    pinned = {}
    interrupted = False
    source_close_faults = 0
    first = KeyboardInterrupt("first stage interruption")

    def pin_parent(*args, **kwargs):
        pinned["fd"] = actual_parent(*args, **kwargs)
        return pinned["fd"]

    def interrupt(*args, **kwargs):
        nonlocal interrupted
        interrupted = True
        raise first

    actual_close = os.close

    def faulty_close(fd):
        nonlocal source_close_faults
        target = os.readlink(f"/proc/self/fd/{fd}") if interrupted else None
        actual_close(fd)
        if interrupted and target == str(root):
            source_close_faults += 1
            raise OSError("synthetic source-root close uncertainty")

    monkeypatch.setattr(embedding_staging, "_parent", pin_parent)
    monkeypatch.setattr(embedding_staging, "_path_matches", interrupt)
    monkeypatch.setattr(os, "close", faulty_close)
    with pytest.raises(KeyboardInterrupt) as caught:
        with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                 end=110.0, parent=tail):
            pytest.fail("unexpected usable stage")
    assert caught.value is first
    assert "staging cleanup failed" in caught.value.__notes__
    assert source_close_faults == 1
    assert not os.path.exists(f"/proc/self/fd/{pinned['fd']}")
    assert list(tail.iterdir()) == []
    # A stage close fault during unrelated caller recovery reports the ordinary
    # cleanup refusal instead of being absorbed by the ambient recovery.
    recovery = tmp_path / "recovery"
    recovery.mkdir(mode=0o700)
    clock[0] = 100.0
    monkeypatch.setattr(embedding_space, "admit", original_admit)
    monkeypatch.setattr(embedding_artifacts, "verify_artifacts", original_verify)
    monkeypatch.setattr(embedding_staging, "_parent", actual_parent)
    monkeypatch.setattr(embedding_staging, "_path_matches", actual_path_check)
    actual_record = embedding_staging._record_directory
    pinned_stage = {}
    leaving = False
    stage_close_faults = 0

    def observed_record(*args, **kwargs):
        fd = actual_record(*args, **kwargs)
        if "fd" not in pinned_stage:
            pinned_stage["fd"] = fd
        return fd

    def recovery_close(fd):
        nonlocal stage_close_faults
        actual_close(fd)
        if leaving and fd == pinned_stage.get("fd"):
            stage_close_faults += 1
            raise OSError("synthetic stage close uncertainty")

    monkeypatch.setattr(embedding_staging, "_record_directory", observed_record)
    monkeypatch.setattr(os, "close", recovery_close)
    try:
        raise ValueError("unrelated caller recovery")
    except ValueError:
        with pytest.raises(RuntimeError, match="^staging cleanup failed$"):
            with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                     end=110.0, parent=recovery):
                leaving = True
    assert stage_close_faults == 1
    assert not os.path.exists(f"/proc/self/fd/{pinned_stage['fd']}")
    assert list(recovery.iterdir()) == []
    # A true stage close fault after an ordinary exit reports the ordinary
    # cleanup refusal, and both owned tail releases still run.
    ordinary = tmp_path / "ordinary"
    ordinary.mkdir(mode=0o700)
    clock[0] = 100.0
    monkeypatch.setattr(embedding_space, "admit", original_admit)
    monkeypatch.setattr(embedding_artifacts, "verify_artifacts", original_verify)
    monkeypatch.setattr(embedding_staging, "_parent", actual_parent)
    monkeypatch.setattr(embedding_staging, "_path_matches", actual_path_check)
    monkeypatch.setattr(embedding_staging, "_record_directory", actual_record)
    ordinary_stage = {}
    ordinary_faults = 0
    held_tail = {}

    def tail_target(fd):
        try:
            return os.readlink(f"/proc/self/fd/{fd}")
        except FileNotFoundError:
            return None

    def ordinary_record(*args, **kwargs):
        fd = actual_record(*args, **kwargs)
        if "fd" not in ordinary_stage:
            ordinary_stage["fd"] = fd
        return fd

    def ordinary_close(fd):
        nonlocal ordinary_faults
        actual_close(fd)
        if fd == ordinary_stage.get("fd"):
            ordinary_faults += 1
            raise OSError("synthetic stage close uncertainty")

    monkeypatch.setattr(embedding_staging, "_record_directory", ordinary_record)
    monkeypatch.setattr(os, "close", ordinary_close)
    with pytest.raises(RuntimeError, match="^staging cleanup failed$"):
        with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                 end=110.0, parent=ordinary) as staged:
            for fd in (int(entry.name) for entry in Path("/proc/self/fd").iterdir()):
                target = tail_target(fd)
                if target is None:
                    continue
                if target in (str(ordinary), str(root)):
                    held_tail[fd] = target
    assert ordinary_faults == 1
    assert set(held_tail.values()) == {str(ordinary), str(root)} and len(held_tail) == 2
    assert all(not os.path.exists(f"/proc/self/fd/{fd}") for fd in held_tail)
    assert list(ordinary.iterdir()) == []
    # A first caller interruption keeps its identity when a true stage close
    # reports a separate later interruption; both tail releases still run.
    interrupted = tmp_path / "interrupted"
    interrupted.mkdir(mode=0o700)
    clock[0] = 100.0
    monkeypatch.setattr(embedding_space, "admit", original_admit)
    monkeypatch.setattr(embedding_artifacts, "verify_artifacts", original_verify)
    monkeypatch.setattr(embedding_staging, "_parent", actual_parent)
    monkeypatch.setattr(embedding_staging, "_path_matches", actual_path_check)
    monkeypatch.setattr(embedding_staging, "_record_directory", actual_record)
    interrupted_stage = {}
    interrupted_faults = 0
    held_interrupted = {}
    first_caller = KeyboardInterrupt("first actual caller interruption")
    later_exit = SystemExit("later stage close interruption")

    def interrupted_record(*args, **kwargs):
        fd = actual_record(*args, **kwargs)
        if "fd" not in interrupted_stage:
            interrupted_stage["fd"] = fd
        return fd

    def interrupted_close(fd):
        nonlocal interrupted_faults
        actual_close(fd)
        if fd == interrupted_stage.get("fd"):
            interrupted_faults += 1
            raise later_exit

    monkeypatch.setattr(embedding_staging, "_record_directory", interrupted_record)
    monkeypatch.setattr(os, "close", interrupted_close)
    with pytest.raises(KeyboardInterrupt) as caught:
        with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                 end=110.0, parent=interrupted) as staged:
            for fd in (int(entry.name) for entry in Path("/proc/self/fd").iterdir()):
                target = tail_target(fd)
                if target is None:
                    continue
                if target in (str(interrupted), str(root)):
                    held_interrupted[fd] = target
            raise first_caller
    assert caught.value is first_caller
    assert "staging cleanup failed" in caught.value.__notes__
    assert interrupted_faults == 1
    assert set(held_interrupted.values()) == {str(interrupted), str(root)}
    assert len(held_interrupted) == 2
    assert all(not os.path.exists(f"/proc/self/fd/{fd}") for fd in held_interrupted)
    assert list(interrupted.iterdir()) == []
    # A first copy interruption keeps its identity when a true copied-file
    # close reports a separate later interruption; both owned releases run.
    copy = tmp_path / "copy"
    copy.mkdir(mode=0o700)
    clock[0] = 100.0
    monkeypatch.setattr(embedding_space, "admit", original_admit)
    monkeypatch.setattr(embedding_artifacts, "verify_artifacts", original_verify)
    monkeypatch.setattr(embedding_staging, "_parent", actual_parent)
    monkeypatch.setattr(embedding_staging, "_path_matches", actual_path_check)
    monkeypatch.setattr(embedding_staging, "_record_directory", actual_record)
    copy_started = {}
    copy_read_fault = {}
    copy_close_fault = {}
    first_copy = KeyboardInterrupt("first actual copy interruption")
    later_copy_exit = SystemExit("later copied-file close interruption")
    actual_read = os.read

    def copy_record(*args, **kwargs):
        fd = actual_record(*args, **kwargs)
        copy_started["value"] = True
        return fd

    def interrupted_read(fd, amount):
        payload = actual_read(fd, amount)
        target = Path(os.readlink(f"/proc/self/fd/{fd}"))
        if copy_started.get("value") and target.is_relative_to(root) and payload:
            if "fd" not in copy_read_fault:
                copy_read_fault["fd"] = fd
                raise first_copy
        return payload

    def interrupted_copy_close(fd):
        target = Path(os.readlink(f"/proc/self/fd/{fd}"))
        actual_close(fd)
        if ("fd" in copy_read_fault and "fd" not in copy_close_fault
                and target.is_relative_to(copy) and target.is_file()):
            copy_close_fault["fd"] = fd
            raise later_copy_exit

    monkeypatch.setattr(embedding_staging, "_record_directory", copy_record)
    monkeypatch.setattr(os, "read", interrupted_read)
    monkeypatch.setattr(os, "close", interrupted_copy_close)
    with pytest.raises(KeyboardInterrupt) as caught:
        with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                 end=110.0, parent=copy):
            pytest.fail("unexpected usable stage")
    assert caught.value is first_copy
    assert "fd" in copy_read_fault and "fd" in copy_close_fault
    assert not os.path.exists(f"/proc/self/fd/{copy_read_fault['fd']}")
    assert not os.path.exists(f"/proc/self/fd/{copy_close_fault['fd']}")
    assert list(copy.iterdir()) == []
    # A later actual stage close interruption leads an earlier ordinary body
    # error, and every safe release still runs.
    priority = tmp_path / "priority"
    priority.mkdir(mode=0o700)
    clock[0] = 100.0
    monkeypatch.setattr(embedding_space, "admit", original_admit)
    monkeypatch.setattr(embedding_artifacts, "verify_artifacts", original_verify)
    monkeypatch.setattr(embedding_staging, "_parent", actual_parent)
    monkeypatch.setattr(embedding_staging, "_path_matches", actual_path_check)
    monkeypatch.setattr(embedding_staging, "_record_directory", actual_record)
    priority_stage = {}
    priority_faults = 0
    ordinary_body = ValueError("ordinary caller fault")
    later_release = SystemExit("first actual close interruption")

    def priority_record(*args, **kwargs):
        fd = actual_record(*args, **kwargs)
        if "fd" not in priority_stage:
            priority_stage["fd"] = fd
        return fd

    def priority_close(fd):
        nonlocal priority_faults
        actual_close(fd)
        if fd == priority_stage.get("fd"):
            priority_faults += 1
            raise later_release

    monkeypatch.setattr(embedding_staging, "_record_directory", priority_record)
    monkeypatch.setattr(os, "close", priority_close)
    with pytest.raises(SystemExit) as caught:
        with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                 end=110.0, parent=priority):
            raise ordinary_body
    assert caught.value is later_release
    assert priority_faults == 1
    assert list(priority.iterdir()) == []
    # A later actual stage close interruption leads an earlier ordinary
    # cleanup mode fault after an ordinary context exit.
    cleanup = tmp_path / "cleanup"
    cleanup.mkdir(mode=0o700)
    clock[0] = 100.0
    monkeypatch.setattr(embedding_space, "admit", original_admit)
    monkeypatch.setattr(embedding_artifacts, "verify_artifacts", original_verify)
    monkeypatch.setattr(embedding_staging, "_parent", actual_parent)
    monkeypatch.setattr(embedding_staging, "_path_matches", actual_path_check)
    monkeypatch.setattr(embedding_staging, "_record_directory", actual_record)
    cleanup_stage = {}
    cleanup_closes = 0
    cleanup_modes = 0
    cleanup_leaving = False
    cleanup_release = SystemExit("first actual close interruption")
    actual_fchmod = os.fchmod

    def cleanup_record(*args, **kwargs):
        fd = actual_record(*args, **kwargs)
        if "fd" not in cleanup_stage:
            cleanup_stage["fd"] = fd
        return fd

    def cleanup_mode(fd, value):
        nonlocal cleanup_modes
        actual_fchmod(fd, value)
        if cleanup_leaving and fd == cleanup_stage.get("fd"):
            cleanup_modes += 1
            raise OSError("ordinary stage mode observation failure")

    def cleanup_close(fd):
        nonlocal cleanup_closes
        actual_close(fd)
        if cleanup_leaving and fd == cleanup_stage.get("fd"):
            cleanup_closes += 1
            raise cleanup_release

    monkeypatch.setattr(embedding_staging, "_record_directory", cleanup_record)
    monkeypatch.setattr(os, "fchmod", cleanup_mode)
    monkeypatch.setattr(os, "close", cleanup_close)
    with pytest.raises(SystemExit) as caught:
        with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                 end=110.0, parent=cleanup):
            cleanup_leaving = True
    assert caught.value is cleanup_release
    assert cleanup_closes == 1 and cleanup_modes == 1
    assert list(cleanup.iterdir()) == []
    # A hostile annotation fault cannot displace the first actual caller
    # interruption, even with a later ordinary stage close uncertainty.
    hostile = tmp_path / "hostile"
    hostile.mkdir(mode=0o700)
    clock[0] = 100.0
    monkeypatch.setattr(embedding_space, "admit", original_admit)
    monkeypatch.setattr(embedding_artifacts, "verify_artifacts", original_verify)
    monkeypatch.setattr(embedding_staging, "_parent", actual_parent)
    monkeypatch.setattr(embedding_staging, "_path_matches", actual_path_check)
    monkeypatch.setattr(embedding_staging, "_record_directory", actual_record)
    monkeypatch.setattr(os, "fchmod", actual_fchmod)
    hostile_stage = {}
    hostile_faults = 0

    class Hostile(KeyboardInterrupt):
        def add_note(self, note):
            raise RuntimeError("synthetic annotation fault")

    first_hostile = Hostile("first actual caller interruption")

    def hostile_record(*args, **kwargs):
        fd = actual_record(*args, **kwargs)
        if "fd" not in hostile_stage:
            hostile_stage["fd"] = fd
        return fd

    def hostile_close(fd):
        nonlocal hostile_faults
        actual_close(fd)
        if fd == hostile_stage.get("fd"):
            hostile_faults += 1
            raise OSError("ordinary stage close uncertainty")

    monkeypatch.setattr(embedding_staging, "_record_directory", hostile_record)
    monkeypatch.setattr(os, "close", hostile_close)
    with pytest.raises(KeyboardInterrupt) as caught:
        with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                 end=110.0, parent=hostile):
            raise first_hostile
    assert caught.value is first_hostile
    assert hostile_faults == 1
    assert list(hostile.iterdir()) == []
    # A later actual copied-file close interruption leads an earlier ordinary
    # copy fault, with both owned file releases still completed.
    copy_priority = tmp_path / "copy-priority"
    copy_priority.mkdir(mode=0o700)
    clock[0] = 100.0
    monkeypatch.setattr(embedding_space, "admit", original_admit)
    monkeypatch.setattr(embedding_artifacts, "verify_artifacts", original_verify)
    monkeypatch.setattr(embedding_staging, "_parent", actual_parent)
    monkeypatch.setattr(embedding_staging, "_path_matches", actual_path_check)
    monkeypatch.setattr(embedding_staging, "_record_directory", actual_record)
    monkeypatch.setattr(os, "fchmod", actual_fchmod)
    cp_started = {}
    cp_read_fault = {}
    cp_close_fault = {}
    ordinary_copy = OSError("ordinary copy fault")
    first_copy_release = SystemExit("first actual copy release interruption")

    def cp_record(*args, **kwargs):
        fd = actual_record(*args, **kwargs)
        cp_started["value"] = True
        return fd

    def cp_read(fd, amount):
        payload = actual_read(fd, amount)
        target = Path(os.readlink(f"/proc/self/fd/{fd}"))
        if cp_started.get("value") and target.is_relative_to(root) and payload:
            if "fd" not in cp_read_fault:
                cp_read_fault["fd"] = fd
                raise ordinary_copy
        return payload

    def cp_close(fd):
        target = Path(os.readlink(f"/proc/self/fd/{fd}"))
        actual_close(fd)
        if ("fd" in cp_read_fault and "fd" not in cp_close_fault
                and target.is_relative_to(copy_priority) and target.is_file()):
            cp_close_fault["fd"] = fd
            raise first_copy_release

    monkeypatch.setattr(embedding_staging, "_record_directory", cp_record)
    monkeypatch.setattr(os, "read", cp_read)
    monkeypatch.setattr(os, "close", cp_close)
    with pytest.raises(SystemExit) as caught:
        with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                 end=110.0, parent=copy_priority):
            pytest.fail("unexpected usable stage")
    assert caught.value is first_copy_release
    assert "fd" in cp_read_fault and "fd" in cp_close_fault
    assert not os.path.exists(f"/proc/self/fd/{cp_read_fault['fd']}")
    assert not os.path.exists(f"/proc/self/fd/{cp_close_fault['fd']}")
    assert list(copy_priority.iterdir()) == []
    # A close fault on an earlier walk descriptor stops the actual path
    # advance without repeating the uncertain close, and the newly owned
    # descriptor is still released.
    pin = tmp_path / "pin"
    pin.mkdir(mode=0o700)
    clock[0] = 100.0
    monkeypatch.setattr(embedding_space, "admit", original_admit)
    monkeypatch.setattr(embedding_artifacts, "verify_artifacts", original_verify)
    monkeypatch.setattr(embedding_staging, "_parent", actual_parent)
    monkeypatch.setattr(embedding_staging, "_path_matches", actual_path_check)
    monkeypatch.setattr(embedding_staging, "_record_directory", actual_record)
    monkeypatch.setattr(os, "fchmod", actual_fchmod)
    monkeypatch.setattr(os, "close", actual_close)
    actual_open = os.open
    pin_walking = False
    pin_opened = []
    pin_attempts = []
    pin_faults = 0

    def pin_parent(*args, **kwargs):
        nonlocal pin_walking
        pin_walking = True
        try:
            return actual_parent(*args, **kwargs)
        finally:
            pin_walking = False

    def pin_opened_fd(*args, **kwargs):
        fd = actual_open(*args, **kwargs)
        if pin_walking:
            pin_opened.append(fd)
        return fd

    def pin_close(fd):
        nonlocal pin_faults
        if pin_walking:
            pin_attempts.append(fd)
            if len(pin_opened) >= 2 and fd == pin_opened[0] and not pin_faults:
                actual_close(fd)
                pin_faults += 1
                raise OSError("ordinary uncertainty after actual close")
        return actual_close(fd)

    monkeypatch.setattr(embedding_staging, "_parent", pin_parent)
    monkeypatch.setattr(os, "open", pin_opened_fd)
    monkeypatch.setattr(os, "close", pin_close)
    with pytest.raises(embedding_staging.StagingRefused, match="^staging refused$"):
        with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                 end=110.0, parent=pin):
            pytest.fail("unexpected usable stage")
    assert pin_faults == 1
    assert len(pin_opened) == 2
    assert pin_attempts.count(pin_opened[0]) == 1
    assert all(not os.path.exists(f"/proc/self/fd/{fd}") for fd in pin_opened)
    assert list(pin.iterdir()) == []
    # A first actual rewalk descriptor interruption survives a later true
    # close interruption of the same descriptor, with the exact stage still
    # removed.
    fresh = tmp_path / "fresh"
    fresh.mkdir(mode=0o700)
    clock[0] = 100.0
    monkeypatch.setattr(embedding_space, "admit", original_admit)
    monkeypatch.setattr(embedding_artifacts, "verify_artifacts", original_verify)
    monkeypatch.setattr(embedding_staging, "_parent", actual_parent)
    monkeypatch.setattr(embedding_staging, "_path_matches", actual_path_check)
    monkeypatch.setattr(embedding_staging, "_record_directory", actual_record)
    monkeypatch.setattr(os, "fchmod", actual_fchmod)
    monkeypatch.setattr(os, "open", actual_open)
    monkeypatch.setattr(os, "close", actual_close)
    actual_fstat = os.fstat
    fresh_observing = False
    fresh_candidate = None
    fresh_first = KeyboardInterrupt("first actual rewalk interruption")
    fresh_later = SystemExit("later actual rewalk close interruption")
    fresh_first_seen = False
    fresh_later_seen = False

    def fresh_matching(*args, **kwargs):
        nonlocal fresh_observing
        fresh_observing = True
        try:
            return actual_path_check(*args, **kwargs)
        finally:
            fresh_observing = False

    def fresh_parent(*args, **kwargs):
        nonlocal fresh_candidate
        fd = actual_parent(*args, **kwargs)
        if fresh_observing:
            fresh_candidate = fd
        return fd

    def fresh_inspected(fd):
        nonlocal fresh_first_seen
        result = actual_fstat(fd)
        if fresh_observing and fd == fresh_candidate and not fresh_first_seen:
            fresh_first_seen = True
            raise fresh_first
        return result

    def fresh_release(fd):
        nonlocal fresh_later_seen
        actual_close(fd)
        if (fresh_observing and fd == fresh_candidate and fresh_first_seen
                and not fresh_later_seen):
            fresh_later_seen = True
            raise fresh_later

    monkeypatch.setattr(embedding_staging, "_path_matches", fresh_matching)
    monkeypatch.setattr(embedding_staging, "_parent", fresh_parent)
    monkeypatch.setattr(os, "fstat", fresh_inspected)
    monkeypatch.setattr(os, "close", fresh_release)
    with pytest.raises(KeyboardInterrupt) as caught:
        with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                 end=110.0, parent=fresh):
            pytest.fail("unexpected usable stage")
    assert caught.value is fresh_first
    assert fresh_first_seen and fresh_later_seen
    assert fresh_candidate is not None
    assert not os.path.exists(f"/proc/self/fd/{fresh_candidate}")
    assert list(fresh.iterdir()) == []
    # A first actual new stage descriptor interruption survives a later
    # true close interruption of the same descriptor, with the recorded
    # matched name still removed.
    newdir = tmp_path / "newdir"
    newdir.mkdir(mode=0o700)
    clock[0] = 100.0
    monkeypatch.setattr(embedding_space, "admit", original_admit)
    monkeypatch.setattr(embedding_artifacts, "verify_artifacts", original_verify)
    monkeypatch.setattr(embedding_staging, "_parent", actual_parent)
    monkeypatch.setattr(embedding_staging, "_path_matches", actual_path_check)
    monkeypatch.setattr(embedding_staging, "_record_directory", actual_record)
    monkeypatch.setattr(os, "fchmod", actual_fchmod)
    monkeypatch.setattr(os, "open", actual_open)
    monkeypatch.setattr(os, "close", actual_close)
    monkeypatch.setattr(os, "fstat", actual_fstat)
    new_observing = False
    new_candidate = None
    new_first = KeyboardInterrupt("first actual new stage interruption")
    new_later = SystemExit("later actual new stage close interruption")
    new_first_seen = False
    new_later_seen = False

    def new_recording(*args, **kwargs):
        nonlocal new_observing
        new_observing = True
        try:
            return actual_record(*args, **kwargs)
        finally:
            new_observing = False

    def new_opened_fd(*args, **kwargs):
        nonlocal new_candidate
        fd = actual_open(*args, **kwargs)
        if new_observing:
            new_candidate = fd
        return fd

    def new_inspected(fd):
        nonlocal new_first_seen
        result = actual_fstat(fd)
        if new_observing and fd == new_candidate and not new_first_seen:
            new_first_seen = True
            raise new_first
        return result

    def new_release(fd):
        nonlocal new_later_seen
        actual_close(fd)
        if (new_observing and fd == new_candidate and new_first_seen
                and not new_later_seen):
            new_later_seen = True
            raise new_later

    monkeypatch.setattr(embedding_staging, "_record_directory", new_recording)
    monkeypatch.setattr(os, "open", new_opened_fd)
    monkeypatch.setattr(os, "fstat", new_inspected)
    monkeypatch.setattr(os, "close", new_release)
    with pytest.raises(KeyboardInterrupt) as caught:
        with embedding_staging._stage_fixed_end(raw, root, d, t, inv.inventory_id,
                                                 end=110.0, parent=newdir):
            pytest.fail("unexpected usable stage")
    assert caught.value is new_first
    assert new_first_seen and new_later_seen
    assert new_candidate is not None
    assert not os.path.exists(f"/proc/self/fd/{new_candidate}")
    assert list(newdir.iterdir()) == []
    assert sorted(p.name for p in tmp_path.iterdir()) == [
        "cleanup", "copy", "copy-priority", "fresh", "hostile", "interrupted",
        "late", "newdir", "ordinary", "parent", "pin", "priority", "recovery",
        "source", "staged-late", "tail"]
