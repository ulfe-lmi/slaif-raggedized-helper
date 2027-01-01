"""Publish immutable, private snapshot DATA; this does not grant authority.

The public raw entry validates the supplied complete raw core with the
raw whole-file entry, publishes the exact core bytes under the derived
name and freshly re-reads the detached directory.  The fixed private
enriched entry (``publish_enriched_directory``) accepts only the
canonical enriched staged core with validation state unproven and a
null validator fingerprint, establishes the fresh original, owner,
ordered projection and file evidence with the actual enriched
whole-file gate before any snapshot namespace mutation, then derives
the canonical final core - the exact same descriptors, source and
representation declarations with the explicitly versioned enriched
verification-policy fingerprint in passed state - and its distinct
final snapshot ID, leaving any synthetic or unqualified runtime
declaration unchanged.  Both entries share the one private filesystem
transaction: the stage ownership, the validation of bytes and
signatures, the namespace locks and link rechecks, the no-replace
rename, the flushes, the cleanup and the truthful uncertain-
publication error semantics, and both freshly re-read the exact final
directory through the fixed family read entries.  The result is
bounded verified data only: no publication authority, no selection,
no pin and no current query authority is granted.  DHA NONE.
"""

import ctypes
import errno
import fcntl
import hashlib
import json
import math
import os
import secrets
import stat
import threading
import time
import unicodedata
from dataclasses import dataclass

from . import raw_snapshot_directory as reader, raw_snapshot_files, raw_snapshot_manifest

# The explicitly versioned enriched verification-policy fingerprint
# bound into the final core: the actual fixed structural whole-file
# route and the fixed existing-COMPLETE current-owner route, both
# fixed in raw_snapshot_files.validate_enriched_files.
ENRICHED_VERIFICATION_POLICY_VERSION = "slaif-enriched-snapshot-verification-policy-v1"
_ENRICHED_VERIFICATION_POLICY = (
    ENRICHED_VERIFICATION_POLICY_VERSION,
    ("structural", "raw_snapshot_files.validate_enriched_files"),
    ("fresh_source", "raw_snapshot_membership._validate_enriched"),
    ("current_owner", "enriched_snapshot_partitions.load_verified_enriched_partition"),
)
ENRICHED_VERIFICATION_FINGERPRINT = hashlib.sha256(
    json.dumps(
        _ENRICHED_VERIFICATION_POLICY,
        sort_keys=True,
        ensure_ascii=True,
        separators=(",", ":"),
    ).encode("ascii")
).hexdigest()


class PublicationError(ValueError):
    """Content-free refusal; a candidate may exist after a rename attempt."""

    def __init__(self, snapshot_id=None, publication_may_exist=False):
        super().__init__("snapshot publication refused")
        self.snapshot_id = snapshot_id
        self.publication_may_exist = publication_may_exist


class CleanupPendingError(RuntimeError):
    """Unknown close outcomes remain pending and cannot be retried."""


@dataclass(frozen=True, slots=True)
class Publication:
    snapshot_id: str
    created: bool
    data: raw_snapshot_files.BoundSnapshotData | raw_snapshot_files.BoundEnrichedSnapshotData


# Keep owners with uncertain cleanup reachable; do not retry uncertain descriptor closes.
_pending = []


def _rename_noreplace(parent, old, new):
    libc = ctypes.CDLL(None, use_errno=True)
    try:
        call = libc.renameat2
    except AttributeError:
        raise OSError(errno.ENOSYS, "no atomic no-replace primitive") from None
    call.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
    call.restype = ctypes.c_int
    if call(parent, os.fsencode(old), parent, os.fsencode(new), 1) != 0:
        code = ctypes.get_errno()
        raise OSError(code, "atomic publication refused")


def _path_check(path):
    reader._check(
        type(path) is str
        and path.startswith("/")
        and path != "/"
        and len(path.encode("utf-8")) <= 4096
        and all(unicodedata.category(c) != "Cc" for c in path)
        and all(p not in ("", ".", "..") for p in path[1:].split("/"))
    )


def _identity(st):
    return st.st_dev, st.st_ino


class _Operation:
    def __init__(self):
        self.owner = reader._Owner()
        self.end: float | None = None
        self.pid = os.getpid()
        self.root = None
        self.parent = None
        self.temp = None
        self.target = None
        self.created = []
        self.rename_attempted = False
        self.published = False
        self.guard = threading.Lock()
        self.guard.acquire()

    def observe_end(self):
        if self.end is not None:
            reader._check(time.monotonic() < self.end)

    def linked(self, parent, name, fd):
        reader._check(
            _identity(os.stat(name, dir_fd=parent, follow_symlinks=False))
            == _identity(os.fstat(fd))
        )

    def cleanup_tree(self):
        if self.temp is None or self.published:
            return
        reader._check(os.getpid() == self.pid)
        # Only delete entries that still name the exact inodes created by this operation.
        try:
            self.linked(self.parent, self.temp, self.target)
        except FileNotFoundError:
            if not self.rename_attempted:
                raise
            # The rename may have succeeded. Never follow or remove its final name.
            self.temp = None
            return
        for parent, name, fd, _ in self.created:
            self.linked(parent, name, fd)
        os.fchmod(self.target, 0o700)
        for _, _, fd, isdir in self.created:
            if isdir:
                os.fchmod(fd, 0o700)
        while self.created:
            parent, name, fd, isdir = self.created[-1]
            self.linked(parent, name, fd)
            if isdir:
                os.rmdir(name, dir_fd=parent)
            else:
                os.unlink(name, dir_fd=parent)
            self.created.pop()
        self.linked(self.parent, self.temp, self.target)
        os.rmdir(self.temp, dir_fd=self.parent)
        self.temp = None

    def retry_cleanup(self):
        """Retry known creator-owned resources; report an unknown close as pending."""
        reader._check(os.getpid() == self.pid and self in _pending)
        guard = self.guard
        reader._check(guard.acquire(blocking=False))
        try:
            reader._check(self in _pending)
            error = self.cleanup()
            if error is not None:
                if not isinstance(error, Exception):
                    raise error
                return error
            if self.owner.unknown:
                return CleanupPendingError("descriptor close outcome unknown")
            _pending.remove(self)
            return None
        finally:
            guard.release()

    def cleanup(self):
        error = None
        try:
            self.cleanup_tree()
        except BaseException as exc:
            error = exc
            if self not in _pending:
                _pending.append(self)
        if error is not None:
            return error
        other = self.owner.cleanup()
        if other is not None and (
            error is None or isinstance(error, Exception) and not isinstance(other, Exception)
        ):
            error = other
        if self.owner.unknown and self not in _pending:
            _pending.append(self)
        return error


def _stage(op, core, files):
    op.observe_end()
    parent = op.parent
    name = ".tmp-" + secrets.token_hex(24)
    os.mkdir(name, 0o700, dir_fd=parent)
    op.temp = name
    op.target = op.owner.open(name, reader._DIR, parent=parent)
    op.linked(parent, name, op.target)
    dirs = {"": op.target}
    for path, data in ((".core.json", core), *files):
        op.observe_end()
        parts = path.split("/")
        for i in range(1, len(parts)):
            prefix = "/".join(parts[:i])
            if prefix not in dirs:
                up = dirs["/".join(parts[: i - 1])]
                os.mkdir(parts[i - 1], 0o700, dir_fd=up)
                fd = op.owner.open(parts[i - 1], reader._DIR, parent=up)
                op.created.append((up, parts[i - 1], fd, True))
                op.linked(up, parts[i - 1], fd)
                dirs[prefix] = fd
        up = dirs["/".join(parts[:-1])]
        fd = op.owner.open(
            parts[-1],
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC,
            parent=up,
        )
        op.created.append((up, parts[-1], fd, False))
        reader._check(stat.S_ISREG(os.fstat(fd).st_mode) and os.fstat(fd).st_nlink == 1)
        view = memoryview(data)
        while view:
            op.observe_end()
            n = os.write(fd, view[:1048576])
            reader._check(n > 0)
            view = view[n:]
        os.fchmod(fd, 0o400)
        os.fsync(fd)
        reader._private(os.fstat(fd), 0o400, False)
        reader._check(os.fstat(fd).st_size == len(data))
        op.linked(up, parts[-1], fd)
    for fd in reversed(tuple(dirs.values())):
        op.observe_end()
        os.fchmod(fd, 0o500)
        os.fsync(fd)
    return dirs


def _finalize_raw(core_bytes):
    return core_bytes, "sha256:" + hashlib.sha256(core_bytes).hexdigest()


def _raw_candidate(core_bytes):
    return (
        "sha256:" + hashlib.sha256(core_bytes).hexdigest()
        if type(core_bytes) is bytes and len(core_bytes) <= 262144
        else None
    )


def _check_staged_enriched(core_bytes):
    # The canonical staged enriched manifest and its exact unproven/null
    # validation field are checked before any live owner verification.
    staged = raw_snapshot_manifest._parse_enriched(core_bytes)
    obj = json.loads(core_bytes)
    reader._check(obj["validation"] == {"state": "unproven", "validator_fingerprint": None})
    return staged, obj


def _finalize_enriched(core_bytes):
    # The canonical final core keeps the exact same descriptors, source
    # and representation declarations and changes only the validation
    # field to the passed state with the explicitly versioned
    # verification-policy fingerprint, deriving a distinct final snapshot
    # ID from its bytes; it follows the successful whole-file
    # verification of the staged candidate.
    staged, obj = _check_staged_enriched(core_bytes)
    obj["validation"] = {
        "state": "passed",
        "validator_fingerprint": ENRICHED_VERIFICATION_FINGERPRINT,
    }
    final_core = json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode(
        "ascii"
    )
    final = raw_snapshot_manifest._parse_enriched(final_core)
    reader._check(
        final.snapshot_id != staged.snapshot_id
        and final.files == staged.files
        and final.partitions == staged.partitions
        and final.active_revisions == staged.active_revisions
        and final.withdrawn_revisions == staged.withdrawn_revisions
    )
    return final_core, final.snapshot_id


def _enriched_candidate(core_bytes):
    if not (type(core_bytes) is bytes and len(core_bytes) <= 262144):
        return None
    try:
        return _finalize_enriched(core_bytes)[1]
    except Exception:
        return None


def _publish(
    op,
    originals,
    derived,
    store_root,
    core_bytes,
    files,
    *,
    validate,
    finalize,
    parse_core,
    reopen,
):
    # The actual original-backed validation precedes any filesystem mutation.
    op.observe_end()
    expected = validate(originals, derived, core_bytes, files)
    op.observe_end()
    publish_core, snapshot_id = finalize(core_bytes)
    manifest = parse_core(publish_core)
    paths = {d.path for d in manifest.files} | {".core.json"}
    dirs = {"/".join(p.split("/")[:i]) for p in paths for i in range(1, len(p.split("/")))}
    reader._check(len(paths) == len(files) + 1 and not paths & dirs and len(paths | dirs) <= 1033)
    _path_check(store_root)
    op.root = reader._root(op.owner, store_root)
    op.observe_end()
    try:
        os.mkdir("snapshots", 0o700, dir_fd=op.root)
    except FileExistsError:
        pass
    else:
        os.fsync(op.root)
    op.parent = op.owner.open("snapshots", reader._DIR, parent=op.root)
    reader._private(os.fstat(op.parent), 0o700, True)
    op.linked(op.root, "snapshots", op.parent)
    # Serialize cooperating writers so their private staging does not invalidate the
    # reader's namespace-stability proof. Non-cooperating changes still refuse.
    deadline = time.monotonic() + 30
    if op.end is not None:
        deadline = min(deadline, op.end)
    while True:
        if op.end is not None:
            reader._check(time.monotonic() < deadline)
        try:
            fcntl.flock(op.parent, fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except BlockingIOError:
            now = time.monotonic()
            reader._check(now < deadline)
            time.sleep(0.01 if op.end is None else min(0.01, deadline - now))
    op.observe_end()
    op.linked(op.root, "snapshots", op.parent)
    os.fsync(op.root)
    _stage(op, publish_core, files)
    op.observe_end()
    before = reader._walk(op.owner, op.target, paths, dirs, op.observe_end)
    for path, expected_bytes in ((".core.json", publish_core), *files):
        op.observe_end()
        parent, name = reader._relative_parent(op.owner, op.target, path)
        try:
            blob, signature = reader._read(
                op.owner, parent, name, len(expected_bytes), len(expected_bytes)
            )
            reader._check(blob == expected_bytes and signature == before[path])
        finally:
            if parent != op.target:
                op.owner.close(parent)
    op.observe_end()
    reader._check(reader._walk(op.owner, op.target, paths, dirs, op.observe_end) == before)
    op.linked(op.parent, op.temp, op.target)
    op.linked(op.root, "snapshots", op.parent)
    fresh = reader._root(op.owner, store_root)
    reader._check(_identity(os.fstat(fresh)) == _identity(os.fstat(op.root)))
    op.owner.close(fresh)
    op.observe_end()
    op.rename_attempted = True
    try:
        _rename_noreplace(op.parent, op.temp, snapshot_id[7:])
    except OSError as exc:
        if exc.errno != errno.EEXIST:
            raise
        op.cleanup_tree()
        created = False
    else:
        op.published = True
        os.fsync(op.parent)
        created = True
    op.linked(op.root, "snapshots", op.parent)
    fresh = reader._root(op.owner, store_root)
    reader._check(_identity(os.fstat(fresh)) == _identity(os.fstat(op.root)))
    op.owner.close(fresh)
    data = reopen(originals, derived, store_root, snapshot_id)
    reader._check(data.core_bytes == publish_core and data.snapshot_id == snapshot_id)
    reader._check(
        (data.row_map, data.membership, data.partitions)
        == (expected.row_map, expected.membership, expected.partitions)
    )
    op.linked(op.root, "snapshots", op.parent)
    reader._private(os.fstat(op.parent), 0o700, True)
    fresh = reader._root(op.owner, store_root)
    reader._check(_identity(os.fstat(fresh)) == _identity(os.fstat(op.root)))
    op.owner.close(fresh)
    if created:
        op.linked(op.parent, snapshot_id[7:], op.target)
    return Publication(snapshot_id, created, data)


def _transact(
    originals,
    derived,
    store_root,
    core_bytes,
    files,
    *,
    validate,
    finalize,
    parse_core,
    reopen,
    candidate,
    end=None,
):
    op = _Operation()
    op.end = end
    result = None
    error = None
    try:
        result = _publish(
            op,
            originals,
            derived,
            store_root,
            core_bytes,
            files,
            validate=validate,
            finalize=finalize,
            parse_core=parse_core,
            reopen=reopen,
        )
    except BaseException as exc:
        error = exc
    guard = op.guard
    try:
        cleanup = op.cleanup()
    finally:
        guard.release()
    if cleanup is not None and (
        error is None or isinstance(error, Exception) and not isinstance(cleanup, Exception)
    ):
        error = cleanup
    if error is None:
        try:
            # Finish post-rename sync, fresh validation and cleanup before reporting lateness.
            op.observe_end()
        except Exception as exc:
            error = exc
    if error is not None:
        if isinstance(error, Exception):
            raise PublicationError(candidate(core_bytes), op.rename_attempted) from None
        raise error
    return result


def publish_directory(originals, derived, store_root, core_bytes, files):
    """Validate source, publish once, and freshly read detached snapshot DATA."""
    return _transact(
        originals,
        derived,
        store_root,
        core_bytes,
        files,
        validate=raw_snapshot_files.validate_files,
        finalize=_finalize_raw,
        parse_core=raw_snapshot_manifest.parse,
        reopen=reader.load_directory,
        candidate=_raw_candidate,
    )


def publish_enriched_directory(
    originals,
    derived,
    store_root,
    core_bytes,
    files,
    *,
    owners,
    grants,
    restrictions,
    template_id,
    policy,
    runtime=None,
    policy_observation=None,
    end=None,
):
    """Validate the staged enriched candidate, publish the final core once, and
    freshly re-read the exact final directory against live COMPLETE owners.

    An optional finite float absolute monotonic end is observed cooperatively. A late
    observation following the rename attempt retains publication uncertainty.
    """
    if end is not None and (type(end) is not float or not math.isfinite(end)):
        raise PublicationError()

    def evidence(origins, derived_store, staged, payloads):
        # The staged-core shape and state gate is the first step of the
        # validation, before any live owner verification.
        _check_staged_enriched(staged)
        return raw_snapshot_files.validate_enriched_files(
            origins,
            derived_store,
            staged,
            payloads,
            owners=owners,
            grants=grants,
            restrictions=restrictions,
            template_id=template_id,
            policy=policy,
            runtime=runtime,
            policy_observation=policy_observation,
        )

    def reopen(origins, derived_store, root, snapshot_id):
        return reader.load_enriched_directory(
            origins,
            derived_store,
            root,
            snapshot_id,
            owners=owners,
            grants=grants,
            restrictions=restrictions,
            template_id=template_id,
            policy=policy,
            runtime=runtime,
            policy_observation=policy_observation,
        )

    return _transact(
        originals,
        derived,
        store_root,
        core_bytes,
        files,
        validate=evidence,
        finalize=_finalize_enriched,
        parse_core=raw_snapshot_manifest._parse_enriched,
        reopen=reopen,
        candidate=_enriched_candidate,
        end=end,
    )
