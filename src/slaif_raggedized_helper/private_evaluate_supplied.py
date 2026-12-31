"""Private trusted-file evaluate-supplied_bytes lifecycle adapter (objective 009, PAR-009).

One fixed private prerequisite for the actual current policy request
(ARCH 13.3-13.4/A23/A24 boundary, provenance H/A/E/I): one bounded
synthetic adapter that reads a trusted absolute file reference
internally and calls the genuine nominal fixed-end policy request,
returning only the nominal PolicyRequestAdmission.  The future operator
configuration owns the reference; this lane adds no config, CLI,
environment lookup, policy mutation, provider or public bytes return.

The exact nominal PolicyCaptureReader, the bounded approved absolute
reference under the existing absolute path limits, and the finite exact
float original end within the existing 30 s window and 1 ms floor are
all admitted before any filesystem work.  The compatible real/effective
owner check refuses a divergent uid pair before any work.  The bounded
no-follow path walk uses the trusted pre-existing 0700 containing
directory; the metadata probe requires a regular owned 0400 linked leaf
with one link and admitted size before leaf open.  The actual
descriptor identity is compared, the bounded read refuses overflow,
stability is verified, and the held parent is rechecked through its
actual absolute name and the linked leaf.  A final actual association
re-walks the authorized pathname on the same owner before any usable
result and requires the terminal directory to be the actual held
parent under the same nominal directory admission (exact owner and
0700 mode, compared as the held and re-walked identity including
owner and mode) and the linked leaf to be the exact observed leaf.
After the independent teardown, no known or pending ownership may
remain on any return path that reaches the policy call.  The same
cooperative end gates the real read work and the usable result.

All known descriptors close independently before any policy call; a
pending or uncertain close refuses usable output and the numeric
descriptor is never retried.  Ordinary failure is one fixed input-free
refusal raised after the handler exits; the first non-Exception
interruption propagates by identity.  The transient raw supplied bytes
reference is cleared from this entry's own retained frame on success
and on every failure (not a zeroization claim), and the identical end
object is passed to the actual policy call.

Synthetic hosted tests only: no live data, no service, no canonical
resource and no production hook.
"""

from __future__ import annotations

import math
import os
import stat
import time

from .private_policy_capture import PolicyCaptureReader, _root_path_ok
from .private_policy_request import _request_current_view_fixed_end
from .private_report_publication import _CHUNK
from .supplied_policy import (
    _SUPPLIED_BYTES_ALPHABET,
    _SUPPLIED_BYTES_MAX_BYTES,
    _SUPPLIED_BYTES_MIN_BYTES,
)

__all__ = ["EvaluateSuppliedError"]

_ERROR_MESSAGE = "private evaluate supplied_bytes refused"
_DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
_READ_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
_MAX_WINDOW_SECONDS = 30.0  # the existing whole-request ceiling
_MIN_FLOOR_SECONDS = 0.001  # the existing 1 ms reader floor

# Owners with uncertain closes remain reachable. A numeric descriptor is
# never retried.
_pending = []


class EvaluateSuppliedError(ValueError):
    """Fixed, input-free private evaluate-supplied_bytes refusal."""

    def __init__(self):
        super().__init__(_ERROR_MESSAGE)


class _Failure(Exception):
    """Internal refusal marker; never escapes a public boundary."""


def _check(value):
    if not value:
        raise _Failure()


def _tick(end):
    # Cooperative monotone checkpoint against the one pre-admitted end;
    # not a guaranteed kernel I/O timeout claim.
    if time.monotonic() >= end:
        raise _Failure()


def _signature(st):
    return (
        st.st_dev,
        st.st_ino,
        st.st_uid,
        st.st_mode,
        st.st_nlink,
        st.st_size,
        st.st_mtime_ns,
        st.st_ctime_ns,
    )


def _open(path, flags, *, parent=None):
    return os.open(path, flags, dir_fd=parent)


def _close(fd):
    os.close(fd)


class _Owner:
    # One finite descriptor owner: every open is counted, every close is
    # attempted once, and an uncertain close keeps the owner reachable in
    # the module-level pending list (truthful pending state).
    def __init__(self):
        self.pid = os.getpid()
        real = os.getuid()
        # Compatible real/effective owner checks: the trusted walk's
        # effective-uid predicates bind to the real owner only while the
        # process uids agree; a divergent pair refuses before any work.
        _check(os.geteuid() == real)
        self.uid = real
        self.fds = set()
        self.pending = set()

    def open(self, path, flags, *, parent=None):
        _check(os.getpid() == self.pid)
        fd = _open(path, flags, parent=parent)
        self.fds.add(fd)
        return fd

    def close(self, fd):
        _check(os.getpid() == self.pid and fd in self.fds)
        self.fds.remove(fd)
        self.pending.add(fd)
        try:
            _close(fd)
        except BaseException:
            if self not in _pending:
                _pending.append(self)
            raise
        self.pending.remove(fd)

    def finish_all(self):
        # Close every known descriptor independently, without a time
        # cut-off and without any retry of an uncertain numeric close;
        # the first fault is reported by the established priority.
        error = None
        for fd in tuple(self.fds):
            try:
                self.close(fd)
            except BaseException as exc:
                if error is None or isinstance(error, Exception) and not isinstance(exc, Exception):
                    error = exc
        return error


class _CloseScope:
    # A scoped close context around one acquired lifetime: the
    # operation inside the scope runs under its own handler, so the
    # primary for the close precedence is the operation's own handled
    # exception, never an unrelated caller's active exception inherited
    # across frames.
    def __init__(self):
        self.error = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc is not None:
            self.error = exc
        return False


def _finish(owner, fd, primary):
    # The same close protocol priority as the existing readers: an
    # active non-Exception interruption is never replaced by a cleanup
    # fault, and an active ordinary primary is never replaced either.
    # The primary is captured only from the current owned operation by
    # the scoped close context, never inherited from an unrelated
    # caller's active exception.
    try:
        owner.close(fd)
    except BaseException as exc:
        if primary is None or isinstance(primary, Exception) and not isinstance(exc, Exception):
            raise


def _identity(st):
    return st.st_dev, st.st_ino, st.st_uid, stat.S_IMODE(st.st_mode)


def _ancestor(st, uid):
    _check(stat.S_ISDIR(st.st_mode) and st.st_uid in (0, uid))
    _check(not (st.st_mode & 0o022) or (st.st_uid == 0 and st.st_mode & stat.S_ISVTX))


def _walk_parent(owner, parent, end):
    # Bounded no-follow walk from the filesystem root to the trusted
    # pre-existing 0700 containing directory: every opened component is
    # an admitted private ancestor, each step revalidates the linked
    # identity through its actual name, and the terminal directory is
    # exactly the trusted 0700 directory under the compatible owner.
    _tick(end)
    try:
        fd = owner.open("/", _DIR_FLAGS)
    except OSError:
        raise _Failure() from None
    _tick(end)
    _ancestor(os.fstat(fd), owner.uid)
    for part in parent[1:].split("/"):
        _tick(end)
        try:
            child = owner.open(part, _DIR_FLAGS, parent=fd)
        except OSError:
            raise _Failure() from None
        _tick(end)
        st = os.fstat(child)
        _tick(end)
        try:
            linked = os.stat(part, dir_fd=fd, follow_symlinks=False)
        except OSError:
            raise _Failure() from None
        _tick(end)
        _check(_identity(st) == _identity(linked))
        _ancestor(st, owner.uid)
        owner.close(fd)
        _tick(end)
        fd = child
    _tick(end)
    terminal = os.fstat(fd)
    _check(
        stat.S_ISDIR(terminal.st_mode)
        and terminal.st_uid == owner.uid
        and stat.S_IMODE(terminal.st_mode) == 0o700
    )
    return fd


def _probe_leaf(uid, parent_fd, name, end):
    # Metadata probe before leaf open: a regular owned 0400 linked leaf
    # with one link and admitted size; special files and every other
    # shape refuse before any open attempt.
    _tick(end)
    try:
        st = os.lstat(name, dir_fd=parent_fd)
    except OSError:
        raise _Failure() from None
    _check(
        stat.S_ISREG(st.st_mode)
        and st.st_uid == uid
        and stat.S_IMODE(st.st_mode) == 0o400
        and st.st_nlink == 1
        and _SUPPLIED_BYTES_MIN_BYTES <= st.st_size <= _SUPPLIED_BYTES_MAX_BYTES
    )
    return st


def _read_leaf(owner, parent, parent_fd, name, end):
    probe = _probe_leaf(owner.uid, parent_fd, name, end)
    _tick(end)
    chunks = None
    chunk = None
    scope = _CloseScope()
    try:
        fd = owner.open(name, _READ_FLAGS, parent=parent_fd)
    except OSError:
        raise _Failure() from None
    try:
        with scope:
            _tick(end)
            st = os.fstat(fd)
            # Compare the actual descriptor identity against the pre-probe
            # linked entry before any read work.
            _check((st.st_dev, st.st_ino) == (probe.st_dev, probe.st_ino))
            _check(
                stat.S_ISREG(st.st_mode)
                and st.st_uid == owner.uid
                and stat.S_IMODE(st.st_mode) == 0o400
                and st.st_nlink == 1
                and _SUPPLIED_BYTES_MIN_BYTES <= st.st_size <= _SUPPLIED_BYTES_MAX_BYTES
            )
            chunks = []
            remaining = st.st_size
            while remaining:
                _tick(end)
                chunk = os.read(fd, min(remaining, _CHUNK))
                _tick(end)
                _check(chunk)
                chunks.append(chunk)
                remaining -= len(chunk)
            # Bounded read with overflow refusal: the one-byte probe past
            # the admitted size must observe exact EOF.
            _check(not os.read(fd, 1))
            _check(_signature(st) == _signature(os.fstat(fd)))
            # Recheck the held parent through its actual absolute name and
            # the linked leaf after the read and the stability verification.
            entry = _probe_leaf(owner.uid, parent_fd, name, end)
            _check(_signature(st) == _signature(entry))
            # Final actual association before any usable result: the
            # authorized pathname must still name the actual held parent and
            # the exact observed leaf.  The bounded no-follow walk is reused
            # on the same owner, and the leaf observation is retained across
            # it; the new terminal descriptor closes before any policy call.
            _tick(end)
            held = os.fstat(parent_fd)
            terminal_fd = _walk_parent(owner, parent, end)
            _tick(end)
            terminal = os.fstat(terminal_fd)
            # Apply the current nominal directory admission to the actual
            # final observation, and compare the held and re-walked
            # identity including owner and mode before leaf acceptance.
            _check(
                stat.S_ISDIR(terminal.st_mode)
                and terminal.st_uid == owner.uid
                and stat.S_IMODE(terminal.st_mode) == 0o700
            )
            _check(_identity(terminal) == _identity(held))
            final_entry = _probe_leaf(owner.uid, terminal_fd, name, end)
            _check(_signature(final_entry) == _signature(st))
            _finish(owner, terminal_fd, scope.error)
            return b"".join(chunks)
    finally:
        # Each adapter-owned raw supplied bytes reference is cleared on
        # every leaf-helper exit, including non-Exception tracebacks,
        # without changing the fixed content-free refusal or the
        # identity propagation of a non-Exception BaseException.
        chunk = None
        chunks = None
        _finish(owner, fd, scope.error)


def _admit_bytes(data):
    # The existing matcher grammar on the exact read bytes: 43-256 exact
    # bytes, the existing alphabet, no transforms.  The helper-owned
    # reference is cleared on every exit, so a grammar-check
    # interruption cannot retain the raw supplied bytes in this frame.
    try:
        _check(type(data) is bytes)
        _check(_SUPPLIED_BYTES_MIN_BYTES <= len(data) <= _SUPPLIED_BYTES_MAX_BYTES)
        _check(all(byte in _SUPPLIED_BYTES_ALPHABET for byte in data))
    finally:
        data = None


def _admit_input(reader, reference, end):
    # Pre-filesystem admission: the exact nominal reader, the bounded
    # approved absolute reference under the existing absolute path
    # limits, and the finite exact float original end within the
    # existing 30 s window and 1 ms floor, all before any filesystem
    # work.
    _check(type(reader) is PolicyCaptureReader)
    _check(_root_path_ok(reference))
    _check(type(end) is float and math.isfinite(end))
    remaining = end - time.monotonic()
    _check(0.0 < remaining <= _MAX_WINDOW_SECONDS)
    _check(remaining >= _MIN_FLOOR_SECONDS)


def _evaluate_supplied_file_fixed_end(reader, reference, *, end):
    """One fixed private adapter for the future operator configuration.

    Reads the trusted absolute file reference internally under the
    pre-admitted cooperative end and calls the genuine nominal fixed-end
    policy request with the exact read bytes, returning only the nominal
    PolicyRequestAdmission.  The exact nominal reader, the bounded
    approved absolute reference and the finite exact float original end
    within the existing 30 s window and 1 ms floor are admitted before
    any filesystem work; a budget too short for the existing 1 ms floor
    refuses without filesystem work.  All known descriptors close
    independently before any policy call; a pending or uncertain close
    refuses usable output and the numeric descriptor is never retried,
    and after the independent teardown no known or pending ownership
    may remain on any return path that reaches the policy call.
    Ordinary failure is the one fixed input-free refusal raised after
    the handler exits; the first non-Exception interruption propagates
    by identity.  The transient raw supplied bytes reference is cleared
    from this entry's own retained frame on success and on every failure
    (not a zeroization claim), and the identical end object is passed to
    the actual policy call.
    """
    owner = None
    data = None
    error = None
    try:
        try:
            owner = _Owner()
            _admit_input(reader, reference, end)
            parent, name = reference.rsplit("/", 1)
            parent_fd = _walk_parent(owner, parent or "/", end)
            scope = _CloseScope()
            try:
                with scope:
                    data = _read_leaf(owner, parent or "/", parent_fd, name, end)
                    _admit_bytes(data)
            finally:
                _finish(owner, parent_fd, scope.error)
        except BaseException as exc:
            error = exc
        # Every known descriptor that survived the phases closes
        # independently before any policy call, without a time cut-off
        # and without any retry of an uncertain numeric close.
        cleanup_error = owner.finish_all() if owner is not None else None
        if cleanup_error is not None and (
            error is None
            or isinstance(error, Exception) and not isinstance(cleanup_error, Exception)
        ):
            error = cleanup_error
        if error is None and owner is not None and (owner.fds or owner.pending):
            # After the independent teardown, no known or pending
            # ownership may remain on any return path that reaches the
            # policy call: a retained owner refuses usable output.
            error = _Failure()
        if error is not None:
            if isinstance(error, Exception):
                raise EvaluateSuppliedError() from None
            raise error
        # The same cooperative end gates the usable result.
        if time.monotonic() >= end:
            raise EvaluateSuppliedError() from None
        return _request_current_view_fixed_end(reader, data, end=end)
    finally:
        # The transient raw supplied bytes reference is cleared from this
        # entry's own retained frame on success and on every failure,
        # without changing the fixed content-free error or the identity
        # propagation of a non-Exception BaseException.
        data = None
