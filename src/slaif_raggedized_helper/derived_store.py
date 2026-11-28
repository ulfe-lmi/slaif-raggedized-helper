"""Private immutable content container; metadata semantics are deliberately opaque."""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import secrets
import stat
import time
import threading
import unicodedata
from functools import wraps
from dataclasses import dataclass
from types import MappingProxyType

MAX_METADATA = 262144
MAX_MANIFEST = 524288
MAX_MEMBER = 64 * 1024 * 1024
MAX_TOTAL = 96 * 1024 * 1024
HEX = re.compile(r"[0-9a-f]{64}\Z")
NAME = re.compile(r"[a-z][a-z0-9_]{0,31}\Z")
FORMAT = "slaif-derived-container-v1"


class StoreError(ValueError):
    """Input-free failure of admission, integrity, or storage."""


@dataclass(frozen=True)
class Member:
    name: str
    data: bytes


@dataclass(frozen=True)
class Snapshot:
    manifest: bytes
    metadata: object
    members: tuple[Member, ...]


def _pairs(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError
        result[k] = v
    return result


def _parse(data):
    obj = json.loads(
        data.decode("utf-8"),
        object_pairs_hook=_pairs,
        parse_constant=lambda _: (_ for _ in ()).throw(ValueError()),
    )
    stack = [(obj, 0)]
    nodes = 0
    while stack:
        value, depth = stack.pop()
        nodes += 1
        if nodes > 20000 or depth > 32:
            raise ValueError
        if type(value) is str:
            value.encode("utf-8")
        elif type(value) is int:
            if value.bit_length() > 430:
                raise ValueError
        elif type(value) is float:
            if not math.isfinite(value):
                raise ValueError
        elif type(value) is list:
            if nodes + len(stack) + len(value) > 20000:
                raise ValueError
            stack.extend((v, depth + 1) for v in value)
        elif type(value) is dict:
            if nodes + len(stack) + 2 * len(value) > 20000:
                raise ValueError
            stack.extend((v, depth + 1) for v in value.values())
            stack.extend((k, depth + 1) for k in value)
        elif value is not None and type(value) is not bool:
            raise ValueError
    return obj


def _encode(obj):
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def _freeze(value):
    if type(value) is dict:
        return MappingProxyType({k: _freeze(v) for k, v in value.items()})
    if type(value) is list:
        return tuple(_freeze(v) for v in value)
    return value


def _changed(a, b):
    return any(
        getattr(a, x) != getattr(b, x)
        for x in ("st_dev", "st_ino", "st_mode", "st_uid", "st_size", "st_mtime_ns", "st_ctime_ns")
    )


def _secure(st, directory=False):
    return (
        st.st_uid == os.geteuid()
        and stat.S_IMODE(st.st_mode) == (0o700 if directory else 0o600)
        and (stat.S_ISDIR(st.st_mode) if directory else stat.S_ISREG(st.st_mode))
    )


def _open_operation(method):
    @wraps(method)
    def guarded(self, *args, **kwargs):
        with self._lock:
            if self._closed:
                raise StoreError("store unavailable")
            return method(self, *args, **kwargs)

    return guarded


class Store:
    def __init__(self, root):
        self._fds = []
        self._lock = threading.RLock()
        self._existing = False
        self._closed = True
        try:
            fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            self._fds.append(fd)
            if not _secure(os.fstat(fd), True):
                raise ValueError
            for name in ("derived", "v1"):
                fd = self._directory(fd, name)
            self._objects = self._directory(fd, "objects")
            self._manifests = self._directory(fd, "manifests")
            self._closed = False
        except (OSError, ValueError, TypeError):
            self.close()
            raise StoreError("store unavailable") from None

    def _directory(self, parent, name):
        if self._existing:
            raise StoreError("store unavailable") from None
        try:
            os.mkdir(name, 0o700, dir_fd=parent)
            os.fsync(parent)
        except FileExistsError:
            pass
        fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
        self._fds.append(fd)
        if not _secure(os.fstat(fd), True):
            raise ValueError
        return fd

    def close(self):
        if self._existing:
            self._close_existing()
            return
        with self._lock:
            self._closed = True
            while self._fds:
                os.close(self._fds.pop())

    def _close_existing(self):
        """Release every held custody descriptor exactly once, by the creator.

        A clean close returns only when every known-owned descriptor closed
        cleanly and no older or newly raised close remains unknown; any such
        uncertainty is reported pending on the first and repeat pass, a
        non-Exception interruption keeps its identity, and a repeat never
        touches a descriptor.
        """
        if os.getpid() != self._pid:
            raise StoreError("store close refused") from None
        if not self._read_guard.acquire(blocking=False):
            raise StoreError("store busy") from None
        try:
            if self._closed:
                if self._pending:
                    raise StoreError("store close pending") from None
                return
            self._closed = True
            error = self._owner.cleanup()
            self._pending = bool(self._owner.unknown)
            if error is not None and not isinstance(error, Exception):
                raise error
            if self._pending:
                raise StoreError("store close pending") from None
            if error is not None:
                raise StoreError("store close refused") from None
        finally:
            self._read_guard.release()

    def __enter__(self):
        return self

    def __exit__(self, typ, value, tb):
        if not self._existing:
            self.close()
            return
        # First-interruption priority for the new path: an earlier
        # interruption from the with body keeps its identity over a later
        # close error, while a close-only failure still propagates.
        try:
            self.close()
        except BaseException as exc:
            if value is None or isinstance(value, Exception) and not isinstance(exc, Exception):
                raise
        return False

    @classmethod
    def _open_existing(cls, root, *, end):
        """Open an already-created private store through the existing-only path.

        Only the exact ``Store`` class with a compatible real/effective
        owner may open it.  ``root`` must be a trusted bounded absolute
        directory, and ``end`` the exact finite absolute
        ``time.monotonic()`` float cutoff under the existing 30-second load
        ceiling: it is reasserted at every namespace check, bounded read,
        hash step and release (a polling clock, never a kernel I/O
        timeout).  Only a pre-existing 0700 private layout whose admitted
        absolute path still names the held root with the exact held child
        associations is accepted.  Setup completion, every data open and
        the verified release recheck the complete held chain: the fresh
        root identity, every held child association and the real 0700
        private mode of every held directory.  The returned exact nominal
        type creates
        nothing and admits no mutation; every refusal or partial
        acquisition leaves a fixed content-free error and no owned
        descriptor behind.
        """
        from . import raw_snapshot_directory as ds

        owner = ds._Owner()
        error = None
        try:
            ds._check(cls is Store)
            ds._check(os.getuid() == os.geteuid())
            ds._check(type(root) is str)
            ds._check(type(end) is float)
            ds._check(math.isfinite(end))
            now = time.monotonic()
            ds._check(now < end <= now + 30)
            store = object.__new__(cls)
            store._fds = []
            store._lock = threading.RLock()
            store._closed = False
            store._objects = -1
            store._manifests = -1
            store._existing = True
            store._pending = False
            store._pid = os.getpid()
            store._end = end
            store._owner = owner
            store._read_guard = threading.Lock()
            store._root = root
            store._root_fd = -1
            store._derived_fd = -1
            store._v1_fd = -1
            ds._check(
                root.startswith("/")
                and root != "/"
                and len(root.encode("utf-8")) <= 4096
                and all(unicodedata.category(c) != "Cc" for c in root)
                and all(part not in ("", ".", "..") for part in root[1:].split("/"))
                and len(root[1:].split("/")) <= 64
            )
            ds._check(time.monotonic() < end)
            root_fd = ds._root(owner, root)
            ds._check(time.monotonic() < end)
            derived_fd = owner.open("derived", ds._DIR, parent=root_fd)
            ds._private(os.fstat(derived_fd), 0o700, True)
            ds._linked(root_fd, "derived", derived_fd)
            ds._check(time.monotonic() < end)
            v1_fd = owner.open("v1", ds._DIR, parent=derived_fd)
            ds._private(os.fstat(v1_fd), 0o700, True)
            ds._linked(derived_fd, "v1", v1_fd)
            ds._check(time.monotonic() < end)
            objects_fd = owner.open("objects", ds._DIR, parent=v1_fd)
            ds._private(os.fstat(objects_fd), 0o700, True)
            ds._linked(v1_fd, "objects", objects_fd)
            ds._check(time.monotonic() < end)
            manifests_fd = owner.open("manifests", ds._DIR, parent=v1_fd)
            ds._private(os.fstat(manifests_fd), 0o700, True)
            ds._linked(v1_fd, "manifests", manifests_fd)
            ds._check(time.monotonic() < end)
            store._root_fd = root_fd
            store._derived_fd = derived_fd
            store._v1_fd = v1_fd
            store._objects = objects_fd
            store._manifests = manifests_fd
            # Setup completion: after the descriptor fields are populated,
            # the shared full held-tree verification - fresh root
            # identity, every held child association and the real 0700
            # private mode of every held directory - must hold before the
            # object is returned.
            store._held_tree(store._manifests)
            ds._check(time.monotonic() < end)
        except BaseException as exc:
            error = exc
        if error is not None:
            cleanup = owner.cleanup()
            if (
                cleanup is not None
                and isinstance(error, Exception)
                and not isinstance(cleanup, Exception)
            ):
                error = cleanup
            if isinstance(error, Exception):
                raise StoreError("store unavailable") from None
            raise error
        return store

    @staticmethod
    def _deadline(end):
        if time.monotonic() > end:
            raise ValueError

    def _hash(self, data, end):
        digest = hashlib.sha256()
        view = memoryview(data)
        for offset in range(0, len(view), 65536):
            self._deadline(end)
            digest.update(view[offset : offset + 65536])
        self._deadline(end)
        return digest.hexdigest()

    def _root_path_identity(self):
        # A fresh no-follow path walk is a temporary metadata observation,
        # not a second logical store open: every walked fd this attempt owns
        # is released through the owner on all exits by one small scoped
        # custody loop following the owner cleanup priority - every newly
        # known temporary is attempted exactly once (never an unknown
        # number, never an open after unknown), the first failure is kept
        # with non-Exception identity preferred, and the complete old held
        # set is untouched on all exits. The actual operation primary is
        # tracked explicitly - a caller's unrelated active exception never
        # stands in for it - and a later close interruption outranks it
        # only when that primary is absent or ordinary, while a usable
        # return requires exactly the old held set with no pending
        # reservation.
        from . import raw_snapshot_directory as ds

        ds._check(os.getpid() == self._pid and not self._closed)
        ds._check(time.monotonic() < self._end)
        ds._check(not self._owner.unknown)
        before = set(self._owner.fds)
        # The actual operation primary is tracked explicitly: an active
        # unrelated caller exception is not this operation's error and
        # cannot stand in for it.
        primary = None
        try:
            fresh = ds._root(self._owner, self._root)
            held = os.fstat(self._root_fd)
            actual = os.fstat(fresh)
            ds._check((actual.st_dev, actual.st_ino) == (held.st_dev, held.st_ino))
        except BaseException as exc:
            primary = exc
            raise
        finally:
            # Scoped temporary custody follows the owner cleanup priority:
            # the close is attempted on the owner directly and the finally
            # arbitrates the actual operation primary against the
            # independently attempted closes, preserving the first local
            # non-Exception by identity.
            error = None
            for fd in sorted(self._owner.fds - before):
                try:
                    self._owner.close(fd)
                except BaseException as exc:
                    if (
                        error is None
                        or isinstance(error, Exception) and not isinstance(exc, Exception)
                    ):
                        error = exc
            if error is not None and (
                primary is None
                or isinstance(primary, Exception) and not isinstance(error, Exception)
            ):
                raise error
            if primary is None and error is None:
                ds._check(self._owner.fds == before and not self._owner.unknown)

    def _held_associations(self):
        from . import raw_snapshot_directory as ds

        ds._linked(self._root_fd, "derived", self._derived_fd)
        ds._linked(self._derived_fd, "v1", self._v1_fd)
        ds._linked(self._v1_fd, "objects", self._objects)
        ds._linked(self._v1_fd, "manifests", self._manifests)

    def _held_tree(self, directory):
        """Verify the complete held custody chain before any data name.

        The admitted absolute path must still name the held root, every
        held child association (root-to-derived, derived-to-v1,
        v1-to-objects, v1-to-manifests) must hold against the held
        descriptors, and every held directory must still be the real
        private 0700 owned directory.
        """
        from . import raw_snapshot_directory as ds

        self._root_path_identity()
        self._held_associations()
        for fd in (self._root_fd, self._derived_fd, self._v1_fd, self._objects, self._manifests):
            ds._private(os.fstat(fd), 0o700, True)
        if directory not in (self._objects, self._manifests):
            raise ValueError
        ds._check(time.monotonic() < self._end)
        return directory

    def _read_held(self, directory, name, limit, end):
        from . import raw_snapshot_directory as ds

        # The existing stable-read retry rule: discard any changed attempt
        # completely; only a fresh, stable and secure descriptor may supply
        # bytes to the caller's size and digest checks.  Every attempt
        # first re-verifies the complete held chain - the fresh root
        # identity, every held child association and the real 0700 private
        # mode of every held directory - before a data name is opened.
        for _ in range(4):
            ds._check(time.monotonic() < end)
            ds._check(not self._owner.unknown)
            d = self._held_tree(directory)
            ds._check(time.monotonic() < end)
            held_before = set(self._owner.fds)
            fd = self._owner.open(name, ds._FILE, parent=d)
            # The actual read primary is tracked explicitly: an active
            # unrelated caller exception is not this operation's error and
            # cannot stand in for it.
            primary = None
            stable = False
            try:
                before = os.fstat(fd)
                if _secure(before) and before.st_size <= limit:
                    chunks = []
                    count = 0
                    while True:
                        ds._check(time.monotonic() < end)
                        chunk = os.read(fd, min(65536, limit + 1 - count))
                        if not chunk:
                            break
                        chunks.append(chunk)
                        count += len(chunk)
                        if count > limit:
                            raise ValueError
                    if count == before.st_size and not _changed(before, os.fstat(fd)):
                        stable = True
                        return b"".join(chunks)
            except BaseException as exc:
                primary = exc
                raise
            finally:
                # The held-file close is this operation's own custody work,
                # arbitrated against the tracked read primary so the first
                # local non-Exception keeps its identity; a usable return
                # requires the unchanged held inventory and no pending
                # reservation.
                close_error = None
                try:
                    self._owner.close(fd)
                except BaseException as exc:
                    close_error = exc
                if close_error is not None and (
                    primary is None
                    or isinstance(primary, Exception)
                    and not isinstance(close_error, Exception)
                ):
                    raise close_error
                if primary is None and close_error is None and stable:
                    ds._check(self._owner.fds == held_before and not self._owner.unknown)
        raise ValueError

    def _read(self, directory, name, limit, end):
        if self._existing:
            return self._read_held(directory, name, limit, end)
        # A competing publisher's stage unlink changes the final inode's ctime.
        # Discard any changed attempt completely; only a fresh, stable and secure
        # descriptor may supply bytes to the caller's size and digest checks.
        for _ in range(4):
            self._deadline(end)
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
            try:
                before = os.fstat(fd)
                if not _secure(before) or before.st_size > limit:
                    raise ValueError
                chunks = []
                count = 0
                while True:
                    self._deadline(end)
                    chunk = os.read(fd, min(65536, limit + 1 - count))
                    if not chunk:
                        break
                    chunks.append(chunk)
                    count += len(chunk)
                    if count > limit:
                        raise ValueError
                if count != before.st_size:
                    raise ValueError
                if not _changed(before, os.fstat(fd)):
                    return b"".join(chunks)
            finally:
                os.close(fd)
        raise ValueError

    def _put(self, directory, digest, data, end):
        if self._existing:
            raise StoreError("store unavailable") from None
        stage = ".stage-" + secrets.token_hex(16)
        fd = os.open(
            stage, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=directory
        )
        try:
            try:
                if not _secure(os.fstat(fd)):
                    raise ValueError
                view = memoryview(data)
                while view:
                    self._deadline(end)
                    count = os.write(fd, view[:65536])
                    if not count:
                        raise ValueError
                    view = view[count:]
                os.fsync(fd)
            finally:
                os.close(fd)
            self._deadline(end)
            try:
                os.link(
                    stage, digest, src_dir_fd=directory, dst_dir_fd=directory, follow_symlinks=False
                )
            except FileExistsError:
                existing = self._read(directory, digest, len(data), end)
                if len(existing) != len(data) or self._hash(existing, end) != digest:
                    raise ValueError
            os.fsync(directory)
        finally:
            os.unlink(stage, dir_fd=directory)
            os.fsync(directory)

    def publish(self, metadata_json_bytes, members):
        if self._existing:
            return self._publish_existing()
        return self._publish_legacy(metadata_json_bytes, members)

    def _publish_existing(self):
        # Existing custody admits no mutation.  The fixed refusal is
        # enforced after the creator gate and under the borrowed
        # nonblocking guard - which also enforces the closed state -
        # before any effect, and never through the legacy lock.
        if os.getpid() != self._pid:
            raise StoreError("store unavailable") from None
        if not self._read_guard.acquire(blocking=False):
            raise StoreError("store busy") from None
        try:
            if self._closed:
                raise StoreError("store unavailable") from None
            raise StoreError("store unavailable") from None
        finally:
            self._read_guard.release()

    @_open_operation
    def _publish_legacy(self, metadata_json_bytes, members):
        end = time.monotonic() + 30
        try:
            if type(metadata_json_bytes) is not bytes or len(metadata_json_bytes) > MAX_METADATA:
                raise ValueError
            if type(members) is not tuple or len(members) > 16:
                raise ValueError
            total = 0
            names = set()
            for member in members:
                if (
                    type(member) is not Member
                    or type(member.name) is not str
                    or type(member.data) is not bytes
                ):
                    raise ValueError
                if (
                    not NAME.fullmatch(member.name)
                    or member.name in names
                    or len(member.data) > MAX_MEMBER
                ):
                    raise ValueError
                names.add(member.name)
                total += len(member.data)
            if total > MAX_TOTAL:
                raise ValueError
            metadata = _parse(metadata_json_bytes)
            if type(metadata) is not dict or len(_encode(metadata)) > MAX_METADATA:
                raise ValueError
            records = []
            for member in members:
                self._deadline(end)
                digest = self._hash(member.data, end)
                records.append({"name": member.name, "sha256": digest, "bytes": len(member.data)})
            manifest = _encode({"format": FORMAT, "metadata": metadata, "members": records})
            if len(manifest) > MAX_MANIFEST:
                raise ValueError
            _parse(manifest)
            for member, record in zip(members, records, strict=True):
                self._put(self._objects, record["sha256"], member.data, end)
            digest = self._hash(manifest, end)
            self._put(self._manifests, digest, manifest, end)
            self._deadline(end)
            return digest
        except (
            OSError,
            ValueError,
            TypeError,
            AttributeError,
            UnicodeError,
            RecursionError,
            OverflowError,
        ):
            raise StoreError("publication failed") from None

    def load(self, container_id):
        if self._existing:
            # The existing branch runs without the legacy lock: creator
            # gate first, then the borrowed nonblocking guard, which
            # enforces the closed state alongside reads and close.
            if os.getpid() != self._pid:
                raise StoreError("invalid container") from None
            if not self._read_guard.acquire(blocking=False):
                raise StoreError("store busy") from None
            refused = False
            result = None
            try:
                if self._closed:
                    raise StoreError("store unavailable") from None
                try:
                    result = self._load_core(container_id, end=self._end)
                except Exception:
                    # Normalize the ordinary read failure outside its
                    # handler so the fixed refusal carries no raw context;
                    # a non-Exception interruption keeps its identity.
                    refused = True
            finally:
                self._read_guard.release()
            if refused:
                raise StoreError("invalid container") from None
            return result
        return self._load_legacy(container_id)

    @_open_operation
    def _load_legacy(self, container_id):
        return self._load_core(container_id, end=time.monotonic() + 30)

    def _load_core(self, container_id, end):
        try:
            if type(container_id) is not str or not HEX.fullmatch(container_id):
                raise ValueError
            raw = self._read(self._manifests, container_id, MAX_MANIFEST, end)
            if self._hash(raw, end) != container_id:
                raise ValueError
            obj = _parse(raw)
            if (
                type(obj) is not dict
                or set(obj) != {"format", "metadata", "members"}
                or obj["format"] != FORMAT
                or type(obj["metadata"]) is not dict
                or type(obj["members"]) is not list
                or len(obj["members"]) > 16
                or len(_encode(obj["metadata"])) > MAX_METADATA
                or _encode(obj) != raw
            ):
                raise ValueError
            total = 0
            names = set()
            for record in obj["members"]:
                if type(record) is not dict or set(record) != {"name", "sha256", "bytes"}:
                    raise ValueError
                name, digest, size = record["name"], record["sha256"], record["bytes"]
                if (
                    type(name) is not str
                    or not NAME.fullmatch(name)
                    or name in names
                    or type(digest) is not str
                    or not HEX.fullmatch(digest)
                    or type(size) is not int
                    or not 0 <= size <= MAX_MEMBER
                ):
                    raise ValueError
                names.add(name)
                total += size
            if total > MAX_TOTAL:
                raise ValueError
            members = []
            for record in obj["members"]:
                data = self._read(self._objects, record["sha256"], record["bytes"], end)
                if len(data) != record["bytes"] or self._hash(data, end) != record["sha256"]:
                    raise ValueError
                members.append(Member(record["name"], data))
            snapshot = Snapshot(raw, _freeze(obj["metadata"]), tuple(members))
            self._deadline(end)
            if self._existing:
                from . import raw_snapshot_directory as ds

                ds._check(time.monotonic() < end)
                # Verified release repeats the same complete held-chain
                # check under the same end.
                self._held_tree(self._manifests)
                ds._check(time.monotonic() < end)
            return snapshot
        except (
            OSError,
            ValueError,
            TypeError,
            AttributeError,
            UnicodeError,
            RecursionError,
            OverflowError,
        ):
            raise StoreError("invalid container") from None
