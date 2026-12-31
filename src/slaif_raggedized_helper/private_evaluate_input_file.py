"""Checked private input reads for named evaluation and serving declarations.

This module is under construction and does not expose a product interface.

``read`` admits one exact private kind (``declaration``, ``plan``,
``dataset``, ``encoder_declaration``, ``embedding_manifest``,
``config``), one exact lexical absolute file reference under the
existing bounded root grammar
and the exact finite float original monotonic end with positive remaining
time within 30 seconds, all before any filesystem work, and returns the
exact raw bytes of the admitted leaf.  The existing parser later supplies
semantic admission; this reader owns only the physical bytes.

``read_serving_declaration`` owns the separate serving declaration read
with a fixed 16,384-byte cap and its own fixed refusal.

Safety structure:

1. exact kind admission against the six actual caps - 65,536
   (declaration), 8,388,608 (plan), 16,777,216 (dataset), 65,536
   (encoder_declaration), 262,144 (embedding_manifest) and 262,144
   (config) bytes, inclusive, with a minimum of one byte (the actual
   current 16 MiB dataset contract supersedes the prior tentative
   value; the encoder_declaration cap matches the named declaration raw
   bound, the embedding_manifest cap matches the actual embedding
   artifact admission envelope and the config cap matches the bounded
   operator configuration envelope) - the existing bounded absolute
   reference grammar
   (``private_policy_capture._root_path_ok``) and the exact finite float
   original end with 0 < remaining <= 30 seconds, checked before any
   filesystem work;
2. the existing bounded no-follow parent walk
   (``private_report_publication._walk``) operating through a small local
   adapter over one ``raw_snapshot_directory._Owner``, without the
   publisher registry or any mutation scope, ending at the trusted 0700
   containing directory;
3. the probe before actual leaf open: one linked (no-follow) observation
   of an owned regular file with the exact compatible real/effective
   owner, mode 0400 or 0600, one link and the admitted size;
4. the actual opened leaf shows the same checked identity and full
   signature as the probe;
5. the bounded read (at most 1 MiB per read, no more than the admitted
   size) and one EOF observation under the identical original end; the
   cooperative deadline checks make no native I/O interruption claim;
6. before releasing any bytes, the actual held parent and the rewalked
   parent are verified for mode, owner and identity and the final linked
   leaf signature equals the probe, so actual late changes and late work
   refuse;
7. every known descriptor closes independently and exactly once (the
   owned ``_Owner`` cleanup) before usable release, and any actual
   unknown or known remaining inventory refuses; a real close reporting
   uncertainty keeps the owner reachable in the module pending list and
   the descriptor is never retried;
8. the current operation's actual first non-Exception keeps its identity
   through a later close fault, even under unrelated caller recovery; the
   primary is never inferred from inherited ``sys.exception()`` and no
   mutation authority is reused;
9. the identical original end is observed after cleanup and before any
   usable return, so actual late work at the final release refuses with
   the fixed ordinary refusal while cleanup was still attempted, and a
   fault at that terminal observation is applied only after the
   completed payload is cleared, with the fixed ordinary refusal for an
   ordinary fault and the actual non-Exception identity otherwise;
10. the ordinary fixed input-free refusal is raised outside the local
   handler with explicit cause and context suppression, and the
   transient owned bytes references are cleared from the retained helper
   frames (including the completed payload in the post-read
   verification frame and the outer failed-result path) after failure.
"""

import math
import os
import stat
import time

from .private_policy_capture import _root_path_ok
from .private_report_publication import _file_signature, _identity, _tick, _walk
from .raw_snapshot_directory import _FILE, _Owner

__all__ = ("InputFileError", "read")

_MESSAGE = "private named evaluate input file refused"
_SERVING_MESSAGE = "private serving declaration file refused"

_KIND_CAPS = {
    "declaration": 65536,
    "plan": 8388608,
    "dataset": 16777216,
    "encoder_declaration": 65536,
    "embedding_manifest": 262144,
    "config": 262144,
}

_CHUNK = 1048576
_SERVING_DECLARATION_CAP = 16384


class InputFileError(ValueError):
    """Content-free refusal of one bounded named input file read."""

    __slots__ = ()

    def __init__(self):
        super().__init__(_MESSAGE)


class ServingDeclarationFileError(ValueError):
    """Content-free refusal of one checked serving declaration file."""

    __slots__ = ()

    def __init__(self):
        super().__init__(_SERVING_MESSAGE)


class _Slot:
    """The small local adapter: the walk's slot interface over one _Owner.

    The directory opens of the walk never use the mode argument; it is
    accepted for the slot interface and ignored, keeping the adapter
    without publisher registry or mutation scope.
    """

    def __init__(self, owner):
        self.owner = owner

    def opened(self, name, flags, mode=0o777, *, parent=None):
        return self.owner.open(name, flags, parent=parent)

    def close(self, fd):
        self.owner.close(fd)


def _admit(path, end):
    # Admission only: the existing bounded absolute reference grammar
    # and the exact finite original end with positive remaining time
    # within 30 seconds.
    if not _root_path_ok(path):
        raise ValueError
    if type(end) is not float or not math.isfinite(end):
        raise ValueError
    remaining = end - time.monotonic()
    if not 0 < remaining <= 30.0:
        raise ValueError


def _directory_ok(st):
    if not stat.S_ISDIR(st.st_mode):
        raise ValueError
    if st.st_uid != os.geteuid() or stat.S_IMODE(st.st_mode) != 0o700:
        raise ValueError


def _leaf_ok(st, cap):
    if not stat.S_ISREG(st.st_mode):
        raise ValueError
    # The exact compatible real/effective owner: the leaf owner must equal
    # the real uid, and the real and effective uids must agree.
    real = os.getuid()
    if st.st_uid != real or real != os.geteuid():
        raise ValueError
    if stat.S_IMODE(st.st_mode) not in (0o400, 0o600):
        raise ValueError
    if st.st_nlink != 1:
        raise ValueError
    if not 1 <= st.st_size <= cap:
        raise ValueError


def _bounded_read(fd, size, end):
    # Bounded read under the identical original end: at most 1 MiB per
    # read and no more than the admitted size, then one EOF observation.
    # Cooperative deadline checks only; no native I/O interruption claim.
    chunks = []
    chunk = None
    remaining = size
    try:
        while remaining:
            _tick(end)
            chunk = os.read(fd, min(remaining, _CHUNK))
            if not chunk:
                raise ValueError
            chunks.append(chunk)
            remaining -= len(chunk)
        _tick(end)
        if os.read(fd, 1):
            raise ValueError
        return b"".join(chunks)
    except BaseException:
        # Clear the transient owned bytes references from this retained
        # helper frame after failure.
        chunks.clear()
        chunk = None
        raise


def _read(owner, path, cap, end):
    parts = path[1:].split("/")
    name = parts[-1]
    parent_parts = parts[:-1]
    slot = _Slot(owner)
    data = None
    try:
        parent_fd = _walk(slot, parent_parts, end)
        _tick(end)
        held = os.fstat(parent_fd)
        held_sig = _file_signature(held)
        # Probe before actual leaf open.
        _tick(end)
        probed = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
        _tick(end)
        _leaf_ok(probed, cap)
        probed_sig = _file_signature(probed)
        fd = owner.open(name, _FILE, parent=parent_fd)
        _tick(end)
        opened = os.fstat(fd)
        _tick(end)
        if _file_signature(opened) != probed_sig:
            raise ValueError
        data = _bounded_read(fd, opened.st_size, end)
        # Late-change gate before releasing any bytes: the actual held
        # parent and the rewalked parent mode, owner and identity, and
        # the final linked leaf signature.  Actual late work refuses at
        # the identical original end.
        _tick(end)
        rechecked = os.fstat(parent_fd)
        _tick(end)
        _directory_ok(rechecked)
        if _file_signature(rechecked) != held_sig:
            raise ValueError
        rewalk_fd = _walk(slot, parent_parts, end)
        _tick(end)
        rewalked = os.fstat(rewalk_fd)
        _tick(end)
        if _identity(rewalked) != _identity(held):
            raise ValueError
        _tick(end)
        linked = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
        _tick(end)
        if _file_signature(linked) != probed_sig:
            raise ValueError
        return data
    except BaseException:
        # Clear the adapter-owned completed payload reference from this
        # retained post-read verification frame before propagation.
        data = None
        raise


def read(kind, path, end):
    """Read the exact raw bytes of one admitted named evaluate input file.

    Admits the exact kind, path and end before any filesystem work, reads
    the admitted leaf under the identical original end and verifies the
    held and rewalked parent and the final linked leaf signature before
    releasing any bytes.  Every ordinary failure raises the fixed
    content-free :class:`InputFileError` with explicit cause and context
    suppression; ``BaseException`` subclasses keep their identity
    unchanged, even under unrelated caller recovery.
    """
    if type(kind) is not str or kind not in _KIND_CAPS:
        raise InputFileError() from None
    return _read_checked(path, end, _KIND_CAPS[kind], InputFileError)


def read_serving_declaration(path, end):
    """Read one approved serving declaration under the original end."""
    return _read_checked(path, end, _SERVING_DECLARATION_CAP, ServingDeclarationFileError)


def _read_checked(path, end, cap, refusal):
    """Share checked read and release while keeping each entry's refusal."""
    owner = _Owner()
    result = None
    error = None
    try:
        _admit(path, end)
        result = _read(owner, path, cap, end)
    except BaseException as exc:
        error = exc
    # Cleanup is always attempted, even after the original end has passed.
    cleanup = owner.cleanup()
    if cleanup is not None and (
        error is None or isinstance(error, Exception) and not isinstance(cleanup, Exception)
    ):
        error = cleanup
    # The identical original end is observed after cleanup and before any
    # usable return: actual late work refuses.  The observation and any
    # fault at the observation run under the guarded failed-result path,
    # so the completed payload is cleared before the fixed ordinary
    # refusal or the actual non-Exception identity propagates.
    if error is None:
        try:
            expired = time.monotonic() >= end
        except BaseException as exc:
            result = None
            error = exc
        else:
            if expired:
                result = None
                error = refusal()
    if error is None and (owner.fds or owner.unknown):
        error = refusal()
    if error is not None:
        # Clear the outer failed-result path's owned payload reference
        # from this retained frame before propagation.
        result = None
        if isinstance(error, Exception):
            raise refusal() from None
        raise error
    return result
