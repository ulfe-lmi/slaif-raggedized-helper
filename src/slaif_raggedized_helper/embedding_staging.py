"""Private, temporary staging of an admitted embedding inventory."""

import hashlib
import math
import os
import secrets
import stat
import tempfile
import time
from contextlib import contextmanager
from dataclasses import dataclass, replace
from pathlib import Path

from . import embedding_artifacts as artifacts, embedding_space


class StagingRefused(ValueError):
    """Staging failed without exposing caller input."""


@dataclass(frozen=True)
class Staged:
    path: Path
    manifest_bytes: bytes
    space: embedding_space.AdmittedSpace


def _identity(st):
    return st.st_dev, st.st_ino


def _parent(path, *, default):
    """Pin a parent through no-follow components; callers trust its ancestry."""
    if not isinstance(path, (str, Path)):
        raise ValueError
    path = os.fspath(path)
    if (type(path) is not str or not path.startswith("/") or path == "/"
            or os.path.normpath(path) != path or len(os.fsencode(path)) > 4096):
        raise ValueError
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in path.split("/")[1:]:
            nxt = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            prior = fd
            fd = nxt
            os.close(prior)
        st = os.fstat(fd)
        private = st.st_uid == os.geteuid() and not st.st_mode & 0o077
        sticky = (default and st.st_uid in (0, os.geteuid())
                  and bool(st.st_mode & stat.S_ISVTX))
        if not (private or sticky):
            raise ValueError
        return fd
    except BaseException as failure:
        try:
            os.close(fd)
        except BaseException as close_fault:
            raise _first_fault(failure, close_fault)
        raise failure


def _same_name(parent_fd, name, expected):
    return _identity(os.stat(name, dir_fd=parent_fd, follow_symlinks=False)) == expected


def _path_matches(parent_path, parent_fd, name, stage_fd, default):
    check = _parent(parent_path, default=default)
    try:
        matched = (_identity(os.fstat(check)) == _identity(os.fstat(parent_fd))
                   and _same_name(check, name, _identity(os.fstat(stage_fd))))
    except BaseException as failure:
        try:
            os.close(check)
        except BaseException as close_fault:
            failure = _first_fault(failure, close_fault)
        raise failure
    os.close(check)
    return matched


def _record_directory(parent_fd, name, entries):
    """Record a just-created name before attempting to acquire its descriptor."""
    st = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
    if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.geteuid():
        raise ValueError
    identity = _identity(st)
    index = len(entries)
    entries.append((parent_fd, name, identity, True, None))
    fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent_fd)
    try:
        if _identity(os.fstat(fd)) != identity:
            raise ValueError
        entries[index] = (parent_fd, name, identity, True, fd)
    except BaseException as failure:
        try:
            os.close(fd)
        except BaseException as close_fault:
            failure = _first_fault(failure, close_fault)
        raise failure
    return fd


def _first_fault(earlier, later):
    """Select the earliest non-Exception; otherwise keep the earliest actual fault."""
    if earlier is None:
        return later
    if later is None:
        return earlier
    if not isinstance(earlier, Exception):
        return earlier
    if not isinstance(later, Exception):
        return later
    return earlier


def _cleanup(entries):
    """Remove only recorded names still bound to the inodes we created."""
    failed = False
    fault = None
    for _, _, _, is_dir, fd in entries:
        if is_dir and fd is not None:
            try:
                os.fchmod(fd, 0o700)
            except BaseException as failure:
                failed = True
                fault = _first_fault(fault, failure)
    for parent_fd, name, identity, is_dir, fd in reversed(entries):
        try:
            if not _same_name(parent_fd, name, identity):
                failed = True
                continue
            if is_dir:
                os.rmdir(name, dir_fd=parent_fd)
            else:
                os.unlink(name, dir_fd=parent_fd)
        except BaseException as failure:
            failed = True
            fault = _first_fault(fault, failure)
    for _, _, _, _, fd in reversed(entries):
        if fd is not None:
            try:
                os.close(fd)
            except BaseException as failure:
                failed = True
                fault = _first_fault(fault, failure)
    if failed and fault is not None:
        raise fault
    if failed:
        raise RuntimeError("staging cleanup failed") from None


@contextmanager
def _stage_at_deadline(manifest_bytes, artifact_root, definition, tokenizer_definition,
                       expected_inventory_id, *, parent=None, timeout=None, end=None,
                       observe_end_boundaries):
    """Shared owned staging context bound to one lazily admitted deadline."""
    try:
        if end is None:
            if (type(timeout) not in (int, float) or not math.isfinite(timeout)
                    or not 0 < timeout <= 120):
                raise ValueError
            deadline = time.monotonic() + timeout
        else:
            deadline = end
    except Exception:
        raise StagingRefused("staging refused") from None
    entries = []
    parent_fd = root = None
    local_failure = None
    try:
        try:
            def remaining():
                value = deadline - time.monotonic()
                if value <= 0:
                    raise ValueError
                return min(value, 30)

            space = embedding_space.admit(manifest_bytes, artifact_root, definition,
                                          tokenizer_definition, expected_inventory_id,
                                          timeout=remaining())
            if observe_end_boundaries:
                remaining()
            _, files, _, _ = artifacts._admit(manifest_bytes)
            if observe_end_boundaries:
                remaining()
            default = parent is None
            parent_path = tempfile.gettempdir() if default else parent
            parent_fd = _parent(parent_path, default=default)
            parent_path = Path(parent_path)
            # Random names are created exclusively relative to the pinned parent.
            for _ in range(10):
                name = "embedding-stage-" + secrets.token_hex(16)
                if observe_end_boundaries:
                    remaining()
                try:
                    os.mkdir(name, 0o700, dir_fd=parent_fd)
                    break
                except FileExistsError:
                    continue
            else:
                raise ValueError
            stage_fd = _record_directory(parent_fd, name, entries)
            os.fchmod(stage_fd, 0o700)
            stage_path = parent_path / name
            root = artifacts._root(artifact_root)
            dirs = {(): stage_fd}
            for item in files:
                remaining()
                parts = artifacts._path(item.path)
                for index in range(1, len(parts)):
                    key = tuple(parts[:index])
                    if key not in dirs:
                        pfd = dirs[key[:-1]]
                        os.mkdir(key[-1], 0o700, dir_fd=pfd)
                        fd = _record_directory(pfd, key[-1], entries)
                        os.fchmod(fd, 0o700)
                        dirs[key] = fd
                pfd = dirs[tuple(parts[:-1])]
                source_fd = artifacts._open_file(root, item.path)
                out = None
                file_failure = None
                try:
                    try:
                        before = os.fstat(source_fd)
                        exclusive = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
                        out = os.open(parts[-1], exclusive, 0o600, dir_fd=pfd)
                        try:
                            entries.append((pfd, parts[-1], _identity(os.fstat(out)), False, None))
                            os.fchmod(out, 0o600)
                            digest = hashlib.sha256()
                            count = 0
                            while True:
                                remaining()
                                chunk = os.read(source_fd, 65536)
                                if not chunk:
                                    break
                                count += len(chunk)
                                if count > item.size:
                                    raise ValueError
                                digest.update(chunk)
                                view = memoryview(chunk)
                                while view:
                                    remaining()
                                    written = os.write(out, view)
                                    if written <= 0:
                                        raise OSError
                                    view = view[written:]
                            after = os.fstat(source_fd)
                            if (count != item.size or digest.hexdigest() != item.sha256 or
                                    artifacts._signature(before) != artifacts._signature(after)):
                                raise ValueError
                            os.fchmod(out, 0o400)
                        finally:
                            if out is not None:
                                try:
                                    os.close(out)
                                except BaseException as failure:
                                    file_failure = _first_fault(file_failure, failure)
                    finally:
                        try:
                            os.close(source_fd)
                        except BaseException as failure:
                            file_failure = _first_fault(file_failure, failure)
                except BaseException as failure:
                    file_failure = _first_fault(failure, file_failure)
                    raise file_failure
                if file_failure is not None:
                    raise file_failure
            if not _path_matches(parent_path, parent_fd, name, stage_fd, default):
                raise ValueError
            staged_space = embedding_space.admit(
                manifest_bytes, stage_path, definition,
                replace(tokenizer_definition, artifact=stage_path / "tokenizer.json"),
                expected_inventory_id, timeout=remaining())
            if observe_end_boundaries:
                remaining()
            if (staged_space != space or
                    not _path_matches(parent_path, parent_fd, name, stage_fd, default)):
                raise ValueError
            for fd in reversed(list(dirs.values())):
                os.fchmod(fd, 0o500)
            remaining()
        except Exception:
            raise StagingRefused("staging refused") from None
        yield Staged(stage_path, manifest_bytes, staged_space)
    except BaseException as failure:
        local_failure = failure
    finally:
        release_fault = None
        try:
            _cleanup(entries)
        except BaseException as failure:
            release_fault = failure
        if root is not None:
            try:
                os.close(root)
            except BaseException as failure:
                release_fault = _first_fault(release_fault, failure)
        if parent_fd is not None:
            try:
                os.close(parent_fd)
            except BaseException as failure:
                release_fault = _first_fault(release_fault, failure)
    if local_failure is not None and not isinstance(local_failure, Exception):
        selected = local_failure
    elif release_fault is not None and not isinstance(release_fault, Exception):
        selected = release_fault
    elif local_failure is not None:
        selected = local_failure
    elif release_fault is not None:
        raise RuntimeError("staging cleanup failed") from None
    else:
        return
    if release_fault is not None and selected is not release_fault:
        # The note is best effort: its failure must not replace the primary.
        try:
            selected.add_note("staging cleanup failed")
        except BaseException:
            pass
    raise selected


def stage(manifest_bytes, artifact_root, definition, tokenizer_definition,
          expected_inventory_id, *, parent=None, timeout=120):
    """Yield a verified private copy for the lifetime of this context."""
    return _stage_at_deadline(manifest_bytes, artifact_root, definition,
                              tokenizer_definition, expected_inventory_id,
                              parent=parent, timeout=timeout,
                              observe_end_boundaries=False)


@contextmanager
def _stage_fixed_end(manifest_bytes, artifact_root, definition, tokenizer_definition,
                     expected_inventory_id, *, end, parent=None):
    """Yield a verified private copy bound to one admitted absolute monotonic end."""
    try:
        if type(end) is not float or not math.isfinite(end):
            raise ValueError
        if not 0 < end - time.monotonic() <= 120:
            raise ValueError
    except Exception:
        raise StagingRefused("staging refused") from None
    with _stage_at_deadline(manifest_bytes, artifact_root, definition, tokenizer_definition,
                            expected_inventory_id, parent=parent, end=end,
                            observe_end_boundaries=True) as staged:
        yield staged
