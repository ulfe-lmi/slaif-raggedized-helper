"""Descriptor ownership during bounded original-source acquisition."""

import os
import stat
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import source_admission as source


@pytest.fixture
def tree(tmp_path):
    nested = tmp_path / "outer" / "inner"
    nested.mkdir(parents=True)
    (nested / "sample").write_bytes(b"synthetic original")
    (nested / "directory").mkdir()
    root = os.open(tmp_path, os.O_DIRECTORY | os.O_RDONLY)
    try:
        yield root
    finally:
        os.close(root)


@pytest.fixture
def track(monkeypatch, tree):
    acquired = []
    closed = []
    probe = SimpleNamespace(
        acquired=acquired, closed=closed, open_error=None, leaf_error=None, close_errors=(),
    )
    real_open, real_dup, real_fstat, real_close = os.open, os.dup, os.fstat, os.close

    def open_fd(path, flags, *, dir_fd=None):
        if path == "inner" and probe.open_error is not None:
            raise probe.open_error
        fd = real_open(path, flags, dir_fd=dir_fd)
        acquired.append(fd)
        return fd

    def dup_fd(fd):
        duplicate = real_dup(fd)
        acquired.append(duplicate)
        return duplicate

    def fstat_fd(fd):
        result = real_fstat(fd)
        if stat.S_ISREG(result.st_mode) and probe.leaf_error is not None:
            raise probe.leaf_error
        return result

    def close_fd(fd):
        closed.append(fd)
        real_close(fd)
        if len(closed) <= len(probe.close_errors):
            raise probe.close_errors[len(closed) - 1]

    def acquire(path, hook=lambda phase: None):
        with monkeypatch.context() as patch:
            patch.setattr(source.os, "open", open_fd)
            patch.setattr(source.os, "dup", dup_fd)
            patch.setattr(source.os, "fstat", fstat_fd)
            patch.setattr(source.os, "close", close_fd)
            return source._open_source(tree, path, hook)

    probe.acquire = acquire
    yield probe
    for fd in acquired:
        if fd not in closed:
            real_close(fd)


def _assert_released(tree, track, count):
    assert len(track.acquired) == count
    assert sorted(track.closed) == sorted(track.acquired)
    for fd in track.acquired:
        with pytest.raises(OSError):
            os.fstat(fd)
    assert stat.S_ISDIR(os.fstat(tree).st_mode)


@pytest.mark.parametrize(("fault", "close_faults", "cleanup_wins"), [
    (OSError("synthetic metadata failure"), (), False),
    (OSError("synthetic metadata failure"), (OSError("synthetic close failure"),), False),
    (OSError("synthetic metadata failure"), (KeyboardInterrupt(), SystemExit()), True),
    (KeyboardInterrupt(), (OSError("synthetic close failure"), SystemExit()), False),
])
def test_leaf_metadata_failure_releases_all_and_keeps_first_interruption(
    tree, track, fault, close_faults, cleanup_wins,
):
    track.leaf_error = fault
    track.close_errors = close_faults
    expected = close_faults[0] if cleanup_wins else fault
    with pytest.raises(type(expected)) as caught:
        track.acquire("outer/inner/sample")
    assert caught.value is expected
    _assert_released(tree, track, 4)


@pytest.mark.parametrize("phase", ["open", "hook"])
def test_failed_nested_acquisition_keeps_the_caller_root(tree, track, phase):
    interrupted = KeyboardInterrupt()
    track.close_errors = (OSError("synthetic close failure"),)
    if phase == "open":
        track.open_error = interrupted
    steps = []

    def hook(event):
        steps.append(event)
        if len(steps) == 2:
            raise interrupted

    with pytest.raises(KeyboardInterrupt) as caught:
        track.acquire("outer/inner/sample", hook)
    assert caught.value is interrupted
    assert steps == ["directory_opened"] * (1 if phase == "open" else 2)
    _assert_released(tree, track, 2 if phase == "open" else 3)


def test_nonregular_leaf_refuses_and_releases_all(tree, track):
    track.close_errors = (OSError("synthetic close failure"),)
    with pytest.raises(source.AdmissionError, match="^source unavailable$"):
        track.acquire("outer/inner/directory")
    _assert_released(tree, track, 4)


def test_success_transfers_leaf_directories_and_links(tree, track):
    events = []
    leaf, dirs, links = track.acquire("outer/inner/sample", events.append)
    assert track.acquired == [*dirs, leaf]
    assert track.closed == [] and tree not in dirs
    assert events == ["directory_opened", "directory_opened"]
    assert links == [(dirs[0], "outer", dirs[1]), (dirs[1], "inner", dirs[2])]
    source._check_links(links)
    assert os.read(leaf, 64) == b"synthetic original"
    assert stat.S_ISDIR(os.fstat(tree).st_mode)
