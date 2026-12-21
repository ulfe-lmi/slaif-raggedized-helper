import os
from pathlib import Path

import pytest

from slaif_raggedized_helper import raw_snapshot_directory as directory


def test_invalid_configuration_and_nonexception(monkeypatch):
    for root, ident in [
        ("/", "sha256:" + "a" * 64),
        ("/tmp/../x", "sha256:" + "a" * 64),
        ("/tmp/x", "sha256:" + "A" * 64),
    ]:
        with pytest.raises(directory.DirectoryError):
            directory.load_directory(None, None, root, ident)
    marker = KeyboardInterrupt()

    def stop(*args):
        raise marker

    monkeypatch.setattr(directory, "_load", stop)
    with pytest.raises(KeyboardInterrupt) as caught:
        directory.load_directory(None, None, "/tmp/x", "sha256:" + "a" * 64)
    assert caught.value is marker


def test_closed_then_raises_never_retried(tmp_path, monkeypatch):
    owner = directory._Owner()
    fd = owner.open(str(tmp_path), directory._DIR)
    real_close = os.close
    calls = []

    def fail(number):
        calls.append(number)
        real_close(number)
        raise OSError("injected close uncertainty")

    with monkeypatch.context() as patch:
        patch.setattr(os, "close", fail)
        with pytest.raises(OSError):
            owner.close(fd)
    replacement = os.open(str(tmp_path), directory._DIR)
    try:
        assert replacement == fd
        assert owner.cleanup() is None
        os.fstat(replacement)
        assert calls == [fd] and fd in owner.unknown and owner in directory._pending
    finally:
        real_close(replacement)

    # Bounded wrapper release check: an owned synthetic loader scope using the
    # real descriptor owner and its cleanup helper retains a pending
    # reservation with a physically closed uncertain descriptor; the detached
    # wrapper must refuse the synthetic result before release.
    sentinel = object()
    acquired = []
    faulted = []

    class CloseProbe:
        def __getattr__(self, name):
            return getattr(os, name)

        def close(self, descriptor):
            real_close(descriptor)
            if descriptor in acquired and descriptor not in faulted:
                faulted.append(descriptor)
                raise OSError(5, "synthetic close uncertainty")

    def bounded_load(owner, *_):
        descriptor = owner.open(str(tmp_path), directory._DIR)
        acquired.append(descriptor)
        directory._finish(owner, descriptor)
        return sentinel

    before = list(directory._pending)
    with monkeypatch.context() as patch:
        patch.setattr(directory, "_load", bounded_load)
        patch.setattr(directory, "os", CloseProbe())
        try:
            raise ValueError("synthetic caller recovery")
        except ValueError:
            with pytest.raises(directory.DirectoryError) as excinfo:
                directory.load_directory(
                    None, None, str(tmp_path), "sha256:" + "a" * 64
                )
    assert excinfo.value.args == ("snapshot directory refused",)
    new = [owner for owner in directory._pending if all(owner is not old for old in before)]
    assert len(acquired) == 1 and acquired == faulted and len(new) == 1
    assert new[0].unknown == set(faulted) and not new[0].fds
    assert not Path(f"/proc/self/fd/{faulted[0]}").exists()
