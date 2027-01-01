"""Bounded local original admission; see docs/parallel/source-admission-api.md."""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import stat
import tempfile
import threading
import time
import unicodedata
from pathlib import Path
from typing import Callable, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StrictInt,
    ValidationError,
    field_validator,
)

from .schema import fingerprint

MAX_MANIFEST = 256_000
MAX_ENTRIES = 128
MAX_ORIGINAL = 64 * 1024 * 1024
MAX_RECORD = 16_384
HEX = re.compile(r"^[0-9a-f]{64}$")


class AdmissionError(ValueError):
    """A deliberately input-free admission failure."""


class StrictRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class Source(StrictRecord):
    logical_id: str = Field(min_length=1, max_length=256)
    relative_path: str = Field(min_length=1, max_length=1024)
    display_uri: str = Field(min_length=1, max_length=1024)
    corpus: str = Field(min_length=1, max_length=256)
    access_labels: tuple[str, ...] = Field(max_length=64)
    processing_approved: StrictBool
    redistribution_rights: Literal["allowed", "prohibited", "unknown"]
    media_type: Literal["text/plain", "text/markdown", "application/pdf"]
    size: StrictInt = Field(ge=0, le=MAX_ORIGINAL)
    sha256: str
    title: str | None = Field(default=None, max_length=256)
    language: str | None = Field(default=None, max_length=64)
    product: str | None = Field(default=None, max_length=256)
    version: str | None = Field(default=None, max_length=256)
    date: str | None = Field(default=None, max_length=64)
    authority: str | None = Field(default=None, max_length=256)

    @field_validator("sha256")
    @classmethod
    def digest_valid(cls, value: str) -> str:
        if not HEX.fullmatch(value):
            raise ValueError("invalid digest")
        return value

    @field_validator("relative_path")
    @classmethod
    def path_valid(cls, value: str) -> str:
        if (
            value.startswith("/")
            or any(x in ("", ".", "..") for x in value.split("/"))
            or "\x00" in value
        ):
            raise ValueError("invalid relative path")
        return value

    @field_validator("access_labels", mode="before")
    @classmethod
    def labels_tuple(cls, value: object) -> object:
        return tuple(value) if type(value) is list else value

    @field_validator("access_labels")
    @classmethod
    def labels_valid(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        if any(not label or len(label) > 256 for label in value) or len(set(value)) != len(value):
            raise ValueError("invalid labels")
        return tuple(sorted(value))


class Manifest(StrictRecord):
    @field_validator("schema_version", mode="before", check_fields=False)
    @classmethod
    def version_is_integer(cls, value: object) -> object:
        if type(value) is not int:
            raise ValueError("invalid schema version")
        return value

    schema_version: Literal[1]
    sources: list[Source] = Field(min_length=1, max_length=MAX_ENTRIES)


class Revision(StrictRecord):
    @field_validator("schema_version", mode="before", check_fields=False)
    @classmethod
    def version_is_integer(cls, value: object) -> object:
        if type(value) is not int:
            raise ValueError("invalid schema version")
        return value

    schema_version: Literal[1]
    revision_id: str
    source: Source
    blob: str


def parse_manifest(data: bytes) -> Manifest:
    try:
        if len(data) > MAX_MANIFEST:
            raise ValueError
        if type(data) is not bytes:
            raise ValueError
        obj = json.loads(
            data.decode("utf-8"), object_pairs_hook=_unique, parse_constant=_invalid_constant
        )
        _valid_unicode(obj)
        return Manifest.model_validate(obj)
    except (ValueError, TypeError, ValidationError, UnicodeError, RecursionError):
        raise AdmissionError("invalid manifest") from None


def _invalid_constant(value: str) -> None:
    raise ValueError("invalid JSON number")


def _valid_unicode(value: object) -> None:
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, str):
            item.encode("utf-8")
        elif isinstance(item, dict):
            stack.extend(item.keys())
            stack.extend(item.values())
        elif isinstance(item, list):
            stack.extend(item)


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError
        result[key] = value
    return result


def _identity(source: Source) -> str:
    return fingerprint({"version": 1, "kind": "source-revision", "source": source.model_dump()})


def _open_source(
    root_fd: int, path: str, hook: Callable[[str], None]
) -> tuple[int, list[int], list[tuple[int, str, int]]]:
    """Transfer the checked leaf and traversal descriptors on success.

    The caller retains the root. On failure each acquired descriptor is
    closed once. The first interruption takes priority over an ordinary
    acquisition error. Ordinary cleanup faults leave that error in flight.
    """
    # Independently enforce the boundary even if a caller bypasses model validation.
    try:
        Source.path_valid(path)
    except (ValueError, AttributeError, TypeError):
        raise AdmissionError("invalid source") from None

    # Reserve the tracking slot before each acquisition.
    owned = [-1]
    links: list[tuple[int, str, int]] = []
    try:
        owned[0] = os.dup(root_fd)
        parts = path.split("/")
        for part in parts[:-1]:
            parent = owned[-1]
            owned.append(-1)
            owned[-1] = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            links.append((parent, part, owned[-1]))
            hook("directory_opened")
        parent = owned[-1]
        owned.append(-1)
        owned[-1] = os.open(
            parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent,
        )
        leaf = owned[-1]
        if not stat.S_ISREG(os.fstat(leaf).st_mode):
            raise AdmissionError("source unavailable")
        return leaf, owned[:-1], links
    except BaseException as primary:
        interruption = None
        for fd in reversed(owned):
            if fd >= 0:
                try:
                    os.close(fd)
                except BaseException as cleanup:
                    if (
                        isinstance(primary, Exception)
                        and not isinstance(cleanup, Exception)
                        and interruption is None
                    ):
                        interruption = cleanup
        if interruption is not None:
            raise interruption from None
        raise


def _check_links(links: list[tuple[int, str, int]]) -> None:
    for parent, name, fd in links:
        actual = os.stat(name, dir_fd=parent, follow_symlinks=False)
        opened = os.fstat(fd)
        if not stat.S_ISDIR(actual.st_mode) or (actual.st_dev, actual.st_ino) != (
            opened.st_dev,
            opened.st_ino,
        ):
            raise AdmissionError("source changed")


def _changed(before: os.stat_result, after: os.stat_result) -> bool:
    # Reading may update atime; identity, mode, size and nanosecond change times matter.
    return any(
        getattr(before, field) != getattr(after, field)
        for field in ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    )


class OriginalStore:
    """A store in a private, operator-controlled local POSIX directory."""

    @classmethod
    def _open_existing(cls, root: str, *, end: float) -> "OriginalStore":
        """Open an already-created store through the fixed existing-only path.

        Only the exact ``OriginalStore`` class with a compatible
        real/effective UID may open it.  ``root`` must be a trusted bounded
        absolute directory, and ``end`` the exact finite absolute
        ``time.monotonic()`` float cutoff under the adjacent 120-second
        ceiling: it is reasserted at every namespace check, bounded read
        start, parse/digest safe release and read cleanup (a polling clock,
        never a kernel I/O timeout).  Only a pre-existing 0700 private layout
        whose admitted absolute path still names the held root with the exact
        held inode associations is accepted.  The returned exact nominal type
        creates nothing and admits no mutation; every refusal or partial
        acquisition leaves a fixed content-free error and no owned descriptor
        behind.
        """
        from . import raw_snapshot_directory as ds

        owner = ds._Owner()
        error = None
        try:
            ds._check(cls is OriginalStore)
            ds._check(os.getuid() == os.geteuid())
            ds._check(type(root) is str)
            ds._check(type(end) is float)
            ds._check(math.isfinite(end))
            now = time.monotonic()
            ds._check(now < end <= now + 120)
            store = object.__new__(cls)
            store.root = Path(root)
            store.fault = lambda _: None
            store._fd = -1
            store._existing = True
            store._closed = False
            store._pending = False
            store._pid = os.getpid()
            store._end = end
            store._owner = owner
            store._read_guard = threading.Lock()
            store._root_fd = -1
            store._children = {}
            store._root_sig = None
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
            children = {}
            for name in ("blobs", "revisions"):
                fd = owner.open(name, ds._DIR, parent=root_fd)
                ds._private(os.fstat(fd), 0o700, True)
                ds._linked(root_fd, name, fd)
                ds._check(time.monotonic() < end)
                children[name] = fd
            store._root_fd = root_fd
            store._children = children
            store._root_sig = ds._signature(os.fstat(root_fd))
            # Setup completion: the admitted absolute path must still name the held
            # root, and both held children must still be linked with the exact 0700
            # owner/mode admitted during setup, repeated after the real final root
            # observation before the object returns.
            store._root_path_identity()
            for name in ("blobs", "revisions"):
                ds._private(os.fstat(children[name]), 0o700, True)
                ds._linked(root_fd, name, children[name])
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
                raise AdmissionError("store unavailable") from None
            raise error
        return store

    def __init__(self, root: Path, *, fault: Callable[[str], None] | None = None):
        self.root = Path(root)
        self.fault = fault or (lambda _: None)
        self._fd = -1
        self._existing = False
        try:
            self.root.mkdir(mode=0o700, parents=False, exist_ok=True)
            self._fd = os.open(self.root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            for name in ("blobs", "revisions"):
                try:
                    os.mkdir(name, 0o700, dir_fd=self._fd)
                    os.fsync(self._fd)
                except FileExistsError:
                    pass
                fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=self._fd)
                os.close(fd)
        except OSError:
            if self._fd >= 0:
                os.close(self._fd)
            raise AdmissionError("store unavailable") from None

    def close(self) -> None:
        if self._existing:
            self._close_existing()
            return
        os.close(self._fd)

    def _close_existing(self) -> None:
        """Release every held custody descriptor exactly once, by the creator.

        A clean close returns only when every known-owned descriptor closed
        cleanly and no older or newly raised close remains unknown; any such
        uncertainty is reported pending on the first and repeat pass, a
        non-Exception interruption keeps its identity, and a repeat never
        touches a descriptor.
        """
        if os.getpid() != self._pid:
            raise AdmissionError("store close refused") from None
        if not self._read_guard.acquire(blocking=False):
            raise AdmissionError("store busy") from None
        try:
            if self._closed:
                if self._pending:
                    raise AdmissionError("store close pending") from None
                return
            self._closed = True
            error = self._owner.cleanup()
            self._pending = bool(self._owner.unknown)
            if error is not None and not isinstance(error, Exception):
                raise error
            if self._pending:
                raise AdmissionError("store close pending") from None
            if error is not None:
                raise AdmissionError("store close refused") from None
        finally:
            self._read_guard.release()

    def _dir(self, name: str) -> int:
        return os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=self._fd)

    def _held_dir(self, name: str) -> int:
        from . import raw_snapshot_directory as ds

        fd = self._children[name]
        ds._check(os.getpid() == self._pid and not self._closed)
        ds._check(time.monotonic() < self._end)
        ds._check(ds._signature(os.fstat(self._root_fd)) == self._root_sig)
        ds._linked(self._root_fd, name, fd)
        ds._private(os.fstat(fd), 0o700, True)
        return fd

    @staticmethod
    def _bounded_read(fd: int, limit: int, end: float | None = None) -> bytes:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_size > limit:
            raise AdmissionError("invalid stored object")
        result = bytearray()
        while len(result) <= limit:
            if end is not None and time.monotonic() >= end:
                raise ValueError
            chunk = os.read(fd, min(65536, limit + 1 - len(result)))
            if not chunk:
                break
            result.extend(chunk)
        if len(result) > limit or len(result) != st.st_size or _changed(st, os.fstat(fd)):
            raise AdmissionError("invalid stored object")
        return bytes(result)

    def _read(self, directory: str, name: str, limit: int) -> bytes:
        if self._existing:
            return self._read_held(directory, name, limit)
        d = self._dir(directory)
        try:
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=d)
            try:
                return self._bounded_read(fd, limit)
            finally:
                os.close(fd)
        finally:
            os.close(d)

    def _root_path_identity(self) -> None:
        # A fresh no-follow path walk is a temporary metadata observation, not a
        # second logical store open: every walked fd this attempt owns is
        # released through the owner on all exits, and a latched unknown blocks
        # the next temporary open before any number can be reused.
        from . import raw_snapshot_directory as ds

        ds._check(os.getpid() == self._pid and not self._closed)
        ds._check(time.monotonic() < self._end)
        ds._check(not self._owner.unknown)
        before = set(self._owner.fds)
        # The actual operation primary is tracked explicitly: an active
        # unrelated caller exception is not this operation's error and cannot
        # stand in for it.
        primary = None
        try:
            fresh = ds._root(self._owner, str(self.root))
            held = os.fstat(self._root_fd)
            actual = os.fstat(fresh)
            ds._check((actual.st_dev, actual.st_ino) == (held.st_dev, held.st_ino))
            # Both actual root observations must still name the exact private
            # 0700 directory owned by this caller; a late mode or owner change
            # refuses.
            ds._private(held, 0o700, True)
            ds._private(actual, 0o700, True)
        except BaseException as exc:
            primary = exc
            raise
        finally:
            # Scoped temporary custody follows the owner cleanup priority: every
            # newly known temporary is attempted once (never an unknown number,
            # never an open), and the complete old held set is untouched. The
            # close is attempted on the owner directly and the finally
            # arbitrates the actual operation primary against the
            # independently attempted closes, preserving the first local
            # non-Exception by identity; a usable return requires exactly the
            # old held set with no unknown reservation.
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

    def _read_held(self, directory: str, name: str, limit: int) -> bytes:
        from . import raw_snapshot_directory as ds

        self._root_path_identity()
        d = self._held_dir(directory)
        ds._check(time.monotonic() < self._end)
        ds._check(not self._owner.unknown)
        fd = self._owner.open(name, ds._FILE, parent=d)
        # The read primary is tracked explicitly: an active unrelated caller
        # exception is not this operation's error and cannot stand in for it.
        primary = None
        close_error = None
        try:
            data = self._bounded_read(fd, limit, self._end)
            ds._check(ds._signature(os.fstat(self._root_fd)) == self._root_sig)
            ds._linked(d, name, fd)
        except BaseException as exc:
            primary = exc
            raise
        finally:
            # The held-file close is this operation's own custody work,
            # arbitrated against the tracked read primary so the first local
            # non-Exception keeps its identity.
            try:
                self._owner.close(fd)
            except BaseException as exc:
                close_error = exc
            if close_error is not None and (
                primary is None
                or isinstance(primary, Exception) and not isinstance(close_error, Exception)
            ):
                raise close_error
        self._root_path_identity()
        ds._linked(self._root_fd, directory, d)
        ds._private(os.fstat(d), 0o700, True)
        ds._check(time.monotonic() < self._end)
        return data

    def _publish(self, directory: str, name: str, data: bytes) -> None:
        if self._existing:
            raise AdmissionError("store unavailable") from None
        d = self._dir(directory)
        temp = None
        try:
            # The root is private; random staging names are never source-controlled.
            fd, temp_path = tempfile.mkstemp(prefix=".stage-", dir=self.root / directory)
            temp = os.path.basename(temp_path)
            try:
                with os.fdopen(fd, "wb") as stream:
                    stream.write(data)
                    stream.flush()
                    os.fsync(stream.fileno())
                self.fault("before_" + directory + "_publish")
                try:
                    os.link(temp, name, src_dir_fd=d, dst_dir_fd=d, follow_symlinks=False)
                    os.fsync(d)
                except FileExistsError:
                    if self._read(directory, name, len(data)) != data:
                        raise AdmissionError("immutable object conflict")
            finally:
                if temp is not None:
                    os.unlink(temp, dir_fd=d)
                    os.fsync(d)
        finally:
            os.close(d)

    def admit(self, approved_root: Path, source: Source) -> Revision:
        if self._existing:
            raise AdmissionError("store unavailable") from None
        try:
            # Pydantic model_copy/model_construct can bypass validators. Bind a fresh,
            # validated primitive snapshot before opening even the approved root.
            if type(source) is not Source:
                raise AdmissionError("invalid source")
            source = Source.model_validate(
                {name: getattr(source, name) for name in Source.model_fields}
            )
            if not source.processing_approved:
                raise AdmissionError("processing not approved")
            root = os.open(approved_root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                fd, dirs, links = _open_source(root, source.relative_path, self.fault)
                try:
                    before = os.fstat(fd)
                    if before.st_size != source.size:
                        raise AdmissionError("source size mismatch")
                    data = bytearray()
                    while len(data) <= source.size:
                        self.fault("before_read")
                        chunk = os.read(fd, min(65536, source.size + 1 - len(data)))
                        if not chunk:
                            break
                        data.extend(chunk)
                    _check_links(links)
                    after = os.fstat(fd)
                    if (
                        _changed(before, after)
                        or len(data) != source.size
                        or hashlib.sha256(data).hexdigest() != source.sha256
                    ):
                        raise AdmissionError("source changed or digest mismatch")
                finally:
                    os.close(fd)
                    for directory in dirs:
                        os.close(directory)
            finally:
                os.close(root)
            revision = Revision(
                schema_version=1, revision_id=_identity(source), source=source, blob=source.sha256
            )
            self._publish("blobs", source.sha256, bytes(data))
            self.fault("after_blob_publish")
            encoded = json.dumps(
                revision.model_dump(), sort_keys=True, separators=(",", ":"), ensure_ascii=True
            ).encode()
            if len(encoded) > MAX_RECORD:
                raise AdmissionError("record too large")
            self._publish("revisions", revision.revision_id.removeprefix("sha256:"), encoded)
            return self.inspect(revision.revision_id)
        except AdmissionError:
            raise
        except (OSError, ValueError, TypeError, AttributeError, ValidationError):
            raise AdmissionError("admission failed") from None

    def inspect(self, revision_id: str) -> Revision:
        return self._verified_original(revision_id)[0]

    def read_original(self, revision_id: str) -> bytes:
        """Return bytes verified against the controlled revision and blob descriptors."""
        return self._verified_original(revision_id)[1]

    def read_verified(self, revision_id: str, *, max_bytes: int) -> tuple[Revision, bytes]:
        """Read a revision and its verified bytes within a caller-selected cap."""
        if type(max_bytes) is not int or not 0 <= max_bytes <= MAX_ORIGINAL:
            raise AdmissionError("invalid read limit")
        return self._verified_original(revision_id, max_bytes=max_bytes)

    def _verified_original(
        self, revision_id: str, *, max_bytes: int = MAX_ORIGINAL
    ) -> tuple[Revision, bytes]:
        if self._existing:
            if os.getpid() != self._pid:
                raise AdmissionError("invalid stored revision") from None
            if not self._read_guard.acquire(blocking=False):
                raise AdmissionError("store busy") from None
            refused = False
            result = None
            try:
                result = self._verified_original_core(revision_id, max_bytes=max_bytes)
            except Exception:
                # Normalize the ordinary read failure outside its handler so the
                # fixed refusal carries no path-bearing context; a non-Exception
                # interruption keeps its identity through the finally.
                refused = True
            finally:
                self._read_guard.release()
            if refused:
                raise AdmissionError("invalid stored revision") from None
            return result
        return self._verified_original_core(revision_id, max_bytes=max_bytes)

    def _verified_original_core(
        self, revision_id: str, *, max_bytes: int = MAX_ORIGINAL
    ) -> tuple[Revision, bytes]:
        try:
            if not revision_id.startswith("sha256:") or not HEX.fullmatch(revision_id[7:]):
                raise ValueError
            raw = self._read("revisions", revision_id[7:], MAX_RECORD)
            record = Revision.model_validate(json.loads(raw, object_pairs_hook=_unique))
            if (
                record.revision_id != revision_id
                or _identity(record.source) != revision_id
                or record.blob != record.source.sha256
            ):
                raise ValueError
            if record.source.size > max_bytes:
                raise ValueError
            blob = self._read("blobs", record.blob, max_bytes)
            if len(blob) != record.source.size or hashlib.sha256(blob).hexdigest() != record.blob:
                raise ValueError
            if self._existing:
                from . import raw_snapshot_directory as ds

                ds._check(time.monotonic() < self._end)
                self._root_path_identity()
                for name in ("blobs", "revisions"):
                    child = self._children[name]
                    ds._linked(self._root_fd, name, child)
                    ds._private(os.fstat(child), 0o700, True)
                ds._check(time.monotonic() < self._end)
            return record, blob
        except (
            OSError,
            ValueError,
            TypeError,
            AttributeError,
            ValidationError,
            UnicodeError,
            RecursionError,
        ):
            raise AdmissionError("invalid stored revision") from None
