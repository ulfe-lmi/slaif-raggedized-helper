"""Private bounded rerank local-transport composition (architecture 14.3,
14.4 and 16.6; objective 012).

This module composes the two reviewed 012 donor components into one private
Unix-domain transport with no domain logic:

- the wire donor (rerank_wire) supplies the strict request/response carrier,
  the bounded raw byte envelope and the caller-side reply correlation;
- the ownership donor (rerank_request_ownership) supplies the bounded
  pending/in-flight accounting, the one never-extended deadline, the
  terminal outcomes, the owner-scoped cancellation and the quiescence.

One transport component owns the socket location and lifetime (a 0600
socket file inside the caller-owned 0700 private root, stale-socket refusal
before bind; close actually releases the owned threads: the bounded-poll
accept loop is joined and the accepted handlers are bounded-drained before
the socket file is unlinked under ownership), the accepted-connection budget
(a finite cap on simultaneously accepted connections and handler slots; a
handler slot that cannot be started degrades to a content-free refusal
without stopping the accept loop), the verified local peer (the SO_PEERCRED
uid bound on every accepted connection before any request bytes are
parsed), the frame bounds (the raw
byte envelope bounded from the declared length before the body is read, a
bounded header phase, and the reply bounded from the admitted pair IDs
before release), and the client round trip (a small caller over one owned
AF_UNIX socket per exchange, each blocking phase clipped to the remaining
budget of the single end immediately before the I/O).

One single wall-clock deadline spans the round trip on both ends: each
accepted connection computes one end from the connection deadline, and the
header, body, result and write phases all consume that same end (the socket
timeout shrinks to the remaining budget on every read and the reply is
suppressed when the budget is spent); each client call computes one end
from its remaining-budget input and enforces it across the whole exchange
(the socket timeout is the absolute end clipped immediately before the
blocking I/O, with no relative floor, and the single end is enforced at
every received chunk).  The reply is bounded
while receiving: the client applies the specific route limit (readiness,
cancel, operations) or the exact pair-count-derived limit (rerank result)
to the bytes
as they arrive, and refuses an over-limit reply instead of buffering it.

Job accounting, terminal outcomes, scoped cancellation and quiescence are
delegated unchanged to the ownership component.  The originally admitted
identity and fixed deadline govern both: admission refuses a request that
does not name the loaded model and tokenizer identity block, and the
per-request budget is the shorter of the wire deadline and the connection's
remaining deadline (minus the bounded reply write window, so a
deadline-ended reply still fits inside the connection's single end), which
the ownership component further clips by its lifetime.  The admission and
the registration of the per-operation wire binding are one atomic step at
the transport boundary, so the admitted work is never visible to a start
effect before its binding is observable.

Peer binding is identity, never payload: the accepted connection supplies
the locally verified owner identity (the SO_PEERCRED uid), and the
declared-owner header must equal it.  A peer identity supplied as body text
confers no ownership; the wire carrier has no owner field and its decoder
refuses extra fields.  Cancellation preserves the ownership donor's exact
per-admission operation binding across connections: the cancel route takes
the operation handle together with the request ID, cross-checks the
correspondence against the admitted operation of that verified owner, and
delegates to the ownership component's scoped cancel by operation; a
delayed cancel for a previous operation therefore refuses (unknown or
terminal) and can never cancel another admitted operation that reuses the
request ID.  Cancellation and unavailable outcomes stay distinct at the
ownership level (the exact terminal state remains observable); the normal
route applies only the approved fixed-vocabulary degradation to the reply
bytes.  Refusals are fixed content-safe words that carry no query or
passage value, and the domain reply stays the wire carrier only.

Callers can opt into listener continuity for a trusted local worker.
Private ``GET /internal/v1/checked-readiness`` adds only
``listener_lifetime`` to the readiness object. The first warmed observation
binds the client to that lifetime. Private ``POST /internal/v1/checked-rerank``
keeps the scoring body and requires one matching ``Rerank-Lifetime`` header
before admission. The marker is fresh per listener and non-authoritative.
For a well-formed scoring request with matching fingerprints, a changed
listener refuses before admission with HTTP 503 and the fixed body
``{"error":"identity mismatch"}``. Ordinary fingerprint mismatch uses HTTP
400. The bound client recognizes the exact 503 body on its checked scoring
exchange as a private typed refusal under the original end, with no retry.
The checked forms retain the peer and owner checks. Continuity is separate
from authentication and model qualification.

The verified owner also discovers the exact live in-flight cancellation
identities through the bounded operations route: the reply is the
``{"operations": {operation: request ID}}`` map of the live admitted
operations (entry-capped and byte-capped), and the client refuses a reply
outside that exact shape.  The client's single end is clipped to the
shorter per-call budget (the request's own deadline for rerank) as well as
its retained budget, so the wait ends at the request end too.

The controlled collaborator contract is the ownership component's nominal
contract, enriched at the transport boundary: ``start(work)`` and
``cancel(work)`` receive an :class:`AdmittedWork` handle carrying the
nominal Request value unchanged (owner, request ID, one deadline, the
immutable per-admission operation handle) plus the immutable admitted wire
request for that exact operation, so the actual collaborator start can
    observe the original query and ordered passage values.  ``warm()`` and
    ``stop()`` take no arguments.  The start effect is a bounded accept:
    the ownership component acknowledges the start after the effect returns
    and refuses a result delivery whose start has not been acknowledged
    (busy, the terminal outcome unchanged), so the actual work of one
    accepted operation belongs to a worker started after the accept rather
    than to the start effect itself.  The worker side delivers a result
    through
:meth:`RerankLocalTransport.submit_result`, which is validated against the
admitted pair IDs before the owner commits, and reports quiescence through
:meth:`RerankLocalTransport.stop_ack` when the exact work has actually
stopped; an abnormal termination of the exact work is reported through
:meth:`RerankLocalTransport.abnormal`, which settles the operation at the
owner without delivery.  Readiness reports the same loaded state the
handler uses, so a
warm failure degrades it truthfully; an active listener alone establishes
process reachability, not readiness.  This module starts no process, loads
no model, and issues no remote call; RERANK-01 stays NOT_RUN and DHA is
NONE.
"""

from __future__ import annotations

import dataclasses
import errno
import json
import math
import os
import re
import secrets
import select
import socket
import stat
import struct
import threading
import time
from contextlib import contextmanager
from pathlib import Path

from .rerank_request_ownership import (
    CANCELLED,
    EXPIRED,
    PENDING,
    RUNNING,
    STARTING,
    SUCCESS,
    Outcome,
    RerankRequestOwner,
    Refused,
    Request,
)
from .rerank_wire import (
    MAX_RAW_BYTES,
    RerankWireExecuted,
    RerankWireRefusal,
    RerankWireRequest,
    RerankWireError,
    check_envelope,
    decode_request,
    decode_response,
)

# Socket file name inside the dedicated owner-private directory.
RERANK_SOCKET_NAME = "rerank.sock"
# The internal routes; nothing else is served.
READINESS_PATH = "/internal/v1/readiness"
RERANK_PATH = "/internal/v1/rerank"
CANCEL_PATH = "/internal/v1/cancel"
OPERATIONS_PATH = "/internal/v1/operations"
_CHECKED_READINESS_PATH = "/internal/v1/checked-readiness"
_CHECKED_RERANK_PATH = "/internal/v1/checked-rerank"

# Bounded header phase.
_MAX_REQUEST_LINE = 256
_MAX_HEADER_LINE = 128
_MAX_HEADER_BYTES = 8192
_MAX_HEADERS = 64
# Bounded cancel body and its bounded drain on oversize.
_CANCEL_BODY_MAX = 512
_CANCEL_DRAIN_EXTRA = 1024
# Bounded drain prefix for an oversize rerank body before the refusal.
_RERANK_DRAIN_EXTRA = 65536
# Fixed overhead of the reply envelope beyond the admitted pair IDs
# (request ID up to the ASCII-escaped ceiling, the identity block, the two
# timings, keys and separators).
_REPLY_OVERHEAD = 1024
# Per admitted pair ID worst case in the ASCII-escaped reply (quotes,
# colon, the escaped ID at the 6-byte-per-character ceiling, the finite
# score at the 24-character double representation, comma).
_REPLY_PER_ID = 30
_REPLY_PER_ID_CHAR = 6
# Per-route reply limits the client applies while receiving.
_READINESS_REPLY_LIMIT = 1024
_CANCEL_REPLY_LIMIT = 512
_ERROR_BODY_LIMIT = 256
# Bounded discovery reply: the verified owner's live in-flight
# cancellation identities, entry-capped and byte-capped.
_OPERATIONS_REPLY_LIMIT = 4096
_OPERATIONS_MAX_ENTRIES = 64
# A bounded write window reserved at admission, so a deadline-ended
# refusal reply still fits inside the connection's single end.
_REPLY_WRITE_RESERVE = 0.1
# A delivered-but-unconsumed result entry is prunable after this many
# connection deadlines (the owning connection has long since bounded out).
_OPS_STALE_FACTOR = 2.0
# Bounded join of live accepted handles at close.
_CLOSE_JOIN_SECONDS = 5.0
# Bounded accept poll: the loop observes close without relying on a
# blocked accept being woken by the listener close.
_ACCEPT_POLL_SECONDS = 0.05
# Cooperative tick of the bounded result wait.
_WAIT_TICK_SECONDS = 0.01
# Bounded safety wait for the already-committed SUCCESS payload.
_RESULT_WAIT_SECONDS = 1.0

_LIVE_STATES = (PENDING, STARTING, RUNNING)

_FINGERPRINT = re.compile(r"sha256:[0-9a-f]{64}\Z")
_LISTENER_LIFETIME = re.compile(r"[0-9a-f]{32}\Z")
_IDENTITY_MISMATCH_BODY = b'{"error":"identity mismatch"}'
# The exact per-admission operation handle shape issued by the ownership
# donor (immutable, opaque, one per admission).
_OPERATION = re.compile(r"op-[0-9]{10}\Z")

_PHRASES = {
    200: "OK",
    400: "Bad Request",
    403: "Forbidden",
    404: "Not Found",
    409: "Conflict",
    500: "Internal Server Error",
    503: "Service Unavailable",
}

# Ownership admission refusal -> (status, fixed content-safe word).
_ADMIT_REJECTIONS = {
    "closed": (503, "worker closed"),
    "duplicate": (409, "request duplicate"),
    "expired_at_admit": (400, "deadline exceeded"),
    "pending_full": (503, "admission refused"),
    "inflight_full": (503, "admission refused"),
}

# Ownership cancel refusal -> (status, fixed content-safe word).
_CANCEL_REJECTIONS = {
    "unknown": (404, "operation unknown"),
    "foreign": (409, "operation foreign"),
    "terminal": (409, "operation terminal"),
    "busy": (409, "operation busy"),
}

# Every transport-level error word the server may emit. The client refuses
# anything outside this vocabulary.
_SERVER_ERROR_WORDS = frozenset(
    {
        "peer not verified",
        "missing owner declaration",
        "owner mismatch",
        "frame bound exceeded",
        "malformed request",
        "identity mismatch",
        "deadline exceeded",
        "admission refused",
        "request duplicate",
        "worker closed",
        "operation unknown",
        "operation foreign",
        "operation mismatch",
        "operation terminal",
        "operation busy",
        "operation cancelled",
        "route unknown",
        "reply bound exceeded",
    }
)


class RerankTransportError(ValueError):
    """Content-free transport boundary refusal; fixed words only."""


class RerankTransportRefusal(Exception):
    """A transport-level refusal observed by the caller.

    Carries one fixed content-safe word from the server vocabulary (or the
    connection-level words "connect refused" / "reply interrupted" /
    "deadline exceeded" / "reply bound exceeded"); it never carries a query
    or passage value.
    """

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


class _RerankWorkerConnectUnavailable(RerankTransportRefusal):
    """The local socket was absent or refused the connection before send."""

    def __init__(self) -> None:
        super().__init__("connect refused")


class _RerankWorkerListenerChanged(RerankTransportRefusal):
    """Checked scoring observed a different listener before admission."""

    def __init__(self) -> None:
        super().__init__("identity mismatch")


@dataclasses.dataclass(frozen=True)
class RerankReadiness:
    """The bounded readiness observation plus the verified identity block."""

    status: str
    model_fingerprint: str
    tokenizer_fingerprint: str


@dataclasses.dataclass(frozen=True)
class AdmittedWork:
    """The nominal ownership Request value plus the admitted wire request.

    The controlled collaborator's start/cancel effects receive this handle
    at the transport boundary: the nominal fields (``owner``,
    ``request_id``, ``deadline``, ``operation``) pass through the ownership
    donor's Request value unchanged, and ``wire`` is the immutable admitted
    wire request for that exact operation (the original query and ordered
    passage values) while the operation is observable in the transport's
    bounded window.  The per-admission operation binding is therefore
    visible to the actual collaborator start.
    """

    request: Request
    wire: "RerankWireRequest | None"

    @property
    def owner(self) -> str:
        return self.request.owner

    @property
    def request_id(self) -> str:
        return self.request.request_id

    @property
    def deadline(self) -> float:
        return self.request.deadline

    @property
    def operation(self) -> str:
        return self.request.operation


class _OpEntry:
    """One admitted operation as tracked by the transport (bounded)."""

    __slots__ = ("owner", "request_id", "wire_request", "created", "event", "result", "done")

    def __init__(
        self, owner: str, request_id: str, wire_request: RerankWireRequest, created: float
    ) -> None:
        self.owner = owner
        self.request_id = request_id
        self.wire_request = wire_request
        self.created = created
        self.event = threading.Event()
        self.result = None
        self.done = False


class _BoundedCollaborator:
    """The collaborator boundary: nominal contract plus wire binding.

    The ownership donor calls start(request) and cancel(request) with the
    exact admitted Request value; this wrapper passes that value through
    unchanged inside an :class:`AdmittedWork` enriched with the immutable
    admitted wire request for the exact operation.  warm/stop pass through
    unmodified.
    """

    def __init__(self, transport: "RerankLocalTransport", collaborator) -> None:
        self._transport = transport
        self._col = collaborator

    def _wrap(self, request: Request) -> AdmittedWork:
        wire = None
        with self._transport._ops_lock:
            entry = self._transport._ops.get(request.operation)
            if entry is not None:
                wire = entry.wire_request
        return AdmittedWork(request, wire)

    def start(self, request: Request) -> None:
        self._col.start(self._wrap(request))

    def cancel(self, request: Request) -> None:
        self._col.cancel(self._wrap(request))

    def warm(self) -> None:
        self._col.warm()

    def stop(self) -> None:
        self._col.stop()


class _Eof(Exception):
    """The peer closed, or the single connection deadline was spent."""


class _FrameBound(Exception):
    """A bounded header read exceeded its ceiling."""


class _ConnReader:
    """Bounded buffered reads over one accepted connection.

    Every read consumes the connection's single wall-clock end: the socket
    timeout shrinks to the remaining budget on each read, and a spent
    budget ends the connection content-free (no partial reply).
    """

    def __init__(self, conn: socket.socket, end: float) -> None:
        self._conn = conn
        self._buf = b""
        self._end = end

    def _fill(self) -> None:
        remaining = self._end - time.monotonic()
        if remaining <= 0:
            raise _Eof()
        try:
            self._conn.settimeout(remaining)
            chunk = self._conn.recv(4096)
        except OSError:
            raise _Eof() from None
        if not chunk:
            raise _Eof()
        self._buf += chunk

    def read_line(self, max_line: int) -> bytes:
        while True:
            index = self._buf.find(b"\n")
            if index != -1:
                line, self._buf = self._buf[:index], self._buf[index + 1 :]
                if line.endswith(b"\r"):
                    line = line[:-1]
                if len(line) > max_line:
                    raise _FrameBound()
                return line
            self._fill()

    def read_exact(self, count: int) -> bytes:
        while len(self._buf) < count:
            self._fill()
        out, self._buf = self._buf[:count], self._buf[count:]
        return out

    def drain(self, count: int) -> None:
        """Discard up to ``count`` buffered or incoming bytes (bounded)."""
        remaining = count
        while remaining > 0:
            if self._buf:
                take = min(len(self._buf), remaining)
                self._buf = self._buf[take:]
                remaining -= take
                continue
            self._fill()


class _ClientReader:
    """Bounded buffered reads for one private client exchange.

    Every read consumes the exchange's single wall-clock end: the socket
    timeout is clipped to the remaining budget immediately before each
    recv, so no phase inherits the initial relative duration.  A spent
    budget or a timed-out read is the deadline refusal; a peer close or
    another I/O fault is the reply-interrupted refusal.
    """

    def __init__(self, conn: socket.socket, end: float) -> None:
        self._conn = conn
        self._end = end
        self._buf = b""

    def _fill(self) -> None:
        remaining = self._end - time.monotonic()
        if remaining <= 0:
            raise RerankTransportRefusal("deadline exceeded")
        self._conn.settimeout(remaining)
        try:
            chunk = self._conn.recv(4096)
        except socket.timeout:
            raise RerankTransportRefusal("deadline exceeded") from None
        except OSError:
            raise RerankTransportRefusal("reply interrupted") from None
        if not chunk:
            raise RerankTransportRefusal("reply interrupted")
        self._buf += chunk

    def read_line(self, max_line: int) -> bytes:
        while True:
            index = self._buf.find(b"\n")
            if index != -1:
                line, self._buf = self._buf[:index], self._buf[index + 1 :]
                if line.endswith(b"\r"):
                    line = line[:-1]
                if len(line) > max_line:
                    raise RerankTransportRefusal("reply interrupted")
                return line
            self._fill()

    def read_exact(self, count: int) -> bytes:
        while len(self._buf) < count:
            self._fill()
        out, self._buf = self._buf[:count], self._buf[count:]
        return out


def _object_pairs_hook(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate decoded key")
        result[key] = value
    return result


def _validate_private_root(private_root: object) -> Path:
    if type(private_root) is not str and not isinstance(private_root, Path):
        raise RerankTransportError("private root refused")
    path = Path(private_root)
    try:
        st = path.lstat()
    except OSError:
        raise RerankTransportError("private root refused") from None
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
        raise RerankTransportError("private root refused")
    if st.st_uid != os.getuid() or (st.st_mode & 0o777) != 0o700:
        raise RerankTransportError("private root refused")
    return path


def _is_safe_header_token(value: str) -> bool:
    """Strict sane token syntax for direct header construction.

    ASCII printable non-space characters only: no control byte, no space
    and no non-ASCII value can reach the request framing (the former HTTP
    library validated its own request framing).
    """
    return all(0x21 <= ord(char) <= 0x7E for char in value)


def _validate_private_path(path: object) -> str:
    """The bounded private path value for the owned socket exchange.

    A framing-safe token under a bounded length, rooted at one slash: any
    unsupported control or non-ASCII value is a typed fixed-word refusal
    before I/O.
    """
    if (
        type(path) is not str
        or not 1 <= len(path) <= 128
        or not path.startswith("/")
        or not _is_safe_header_token(path)
    ):
        raise RerankTransportError("path refused")
    return path


def _reply_cap(pair_ids) -> int:
    return _REPLY_OVERHEAD + sum(
        _REPLY_PER_ID + _REPLY_PER_ID_CHAR * len(pair_id) for pair_id in pair_ids
    )


def _refused_payload(request_id: str, reason: str) -> dict:
    return {"request_id": request_id, "status": "refused", "reason": reason}


def encode_request(request: RerankWireRequest) -> bytes:
    """Canonical byte encoding of one admitted wire request (client side).

    Bounded by the raw byte envelope before anything is sent; the server
    re-bounds from the declared length independently.
    """
    if type(request) is not RerankWireRequest:
        raise RerankTransportError("request carrier refused")
    payload = {
        "request_id": request.request_id,
        "model_fingerprint": request.model_fingerprint,
        "tokenizer_fingerprint": request.tokenizer_fingerprint,
        "deadline_seconds": request.deadline_seconds,
        "pairs": [
            {"pair_id": pair.pair_id, "query": pair.query, "passage": pair.passage}
            for pair in request.pairs
        ],
    }
    raw = json.dumps(payload, separators=(",", ":"), ensure_ascii=True).encode("ascii")
    check_envelope(raw)
    return raw


class RerankLocalTransport:
    """One private AF_UNIX rerank transport over a controlled collaborator.

    ``private_root`` is the caller-owned 0700 directory the socket lives in
    (no symlink, verified at construction and never re-resolved); the socket
    path is its single basename ``rerank.sock``.  ``authorized_uid`` is the
    single authorized principal (a trusted constructor input); every accepted
    connection is bound to it through SO_PEERCRED before any request bytes
    are parsed, and the declared-owner header must equal ``uid:<that uid>``.
    ``collaborator`` is the controlled worker stand-in with the ownership
    component's nominal contract, enriched at the boundary into
    :class:`AdmittedWork` handles (see the module docstring).  The model and
    tokenizer fingerprints are the loaded identity block; a request naming
    anything else is refused at admission.

    One component owns socket location, lifetime, the accepted-connection
    budget, the verified local peer, the frame bounds, the bounded
    operations discovery route and the client round trip; the ownership
    component owns pending and running accounting, terminal outcomes,
    scoped cancellation, abnormal termination and quiescence.  Connection
    accounting (``connections``) and queue accounting (``pending_count``,
    ``inflight_count``, ``queue``) are both observable and distinct.
    """

    def __init__(
        self,
        private_root,
        authorized_uid,
        collaborator,
        *,
        model_fingerprint,
        tokenizer_fingerprint,
        clock,
        max_pending: int = 4,
        max_inflight: int = 2,
        max_connections: int = 4,
        connection_deadline_seconds: float = 30.0,
        max_terminal_records: int = 128,
        open_fault=None,
    ) -> None:
        root = _validate_private_root(private_root)
        if (
            type(authorized_uid) is not int
            or isinstance(authorized_uid, bool)
            or not 0 <= authorized_uid < 2**32
        ):
            raise RerankTransportError("authorized principal refused")
        for fingerprint in (model_fingerprint, tokenizer_fingerprint):
            if type(fingerprint) is not str or _FINGERPRINT.fullmatch(fingerprint) is None:
                raise RerankTransportError("identity block refused")
        if not callable(clock):
            raise RerankTransportError("clock refused")
        for name in ("start", "cancel", "warm", "stop"):
            if not callable(getattr(collaborator, name, None)):
                raise RerankTransportError("collaborator refused")
        for value in (max_pending, max_inflight, max_connections, max_terminal_records):
            if type(value) is not int or value < 1:
                raise RerankTransportError("bound refused")
        if (
            type(connection_deadline_seconds) is bool
            or type(connection_deadline_seconds) not in (int, float)
            or not math.isfinite(float(connection_deadline_seconds))
            or float(connection_deadline_seconds) <= 0
        ):
            raise RerankTransportError("deadline bound refused")
        if open_fault is not None and not callable(open_fault):
            raise RerankTransportError("open fault refused")
        self._root = root
        self._socket_path = root / RERANK_SOCKET_NAME
        self._authorized_uid = authorized_uid
        self._owner_identity = f"uid:{authorized_uid}"
        self._model_fingerprint = model_fingerprint
        self._tokenizer_fingerprint = tokenizer_fingerprint
        self._clock = clock
        self._connection_deadline = float(connection_deadline_seconds)
        self._max_connections = max_connections
        # In-progress setup tracking: None when no open is in flight;
        # "pending" from the setup claim until the bind's exact identity
        # is captured; then the (device, inode) tuple the in-progress
        # open owns.  A close that wins the post-bind window sees this
        # instead of the published lifecycle.
        self._setup_identity = None
        # Distinct from a never-opened instance: set when a post-bind
        # setup failure left the bound path with no recorded identity
        # (the identity observation itself failed), so a close on this
        # object stays not-released until absence of that path can be
        # confirmed.
        self._unresolved_bound_path = False
        # Bounded local setup fault hook (test-only): called with a phase
        # name inside open() after the socket is bound, before the
        # lifecycle publication, so a close that wins that window can be
        # witnessed deterministically.
        self._open_fault = open_fault
        self._lock = threading.Lock()
        self._ops_lock = threading.Lock()
        # Live accepted connections keyed by slot or handler thread.
        self._handlers: dict = {}
        # Admitted operations keyed by operation handle (bounded, pruned).
        self._ops: dict = {}
        self._listener = None
        self._listener_lifetime: str | None = None
        self._accept_thread = None
        self._closed = False
        self._closing = False
        self._released = False
        # The exact (device, inode) captured at the bind: the cleanup
        # ownership retained through any setup failure until close
        # verifies the path release.
        self._socket_identity = None
        # The collaborator boundary enriches the nominal Request value with
        # the admitted wire request for the exact operation.
        self._owner = RerankRequestOwner(
            max_pending=max_pending,
            max_inflight=max_inflight,
            clock=clock,
            collaborator=_BoundedCollaborator(self, collaborator),
            max_terminal_records=max_terminal_records,
        )

    # ------------------------------------------------------------------ #
    # Socket lifetime
    # ------------------------------------------------------------------ #

    def open(self) -> "RerankLocalTransport":
        """Bind the 0600 socket and start the bounded accept loop.

        Refuses a stale socket file before bind; one transport is one
        listener for its whole life.

        The setup is claimed before the socket exists: the exact identity
        (device/inode) is captured immediately after bind and, at the same
        locked step, tracked as the in-progress setup and recorded as the
        cleanup ownership retained through any setup failure until close
        verifies the path release, so a close that wins the post-bind
        window sees that the partial path/FD is still owned by this open
        and reports not-released.  The lifecycle publication is
        serialized: the terminal state is re-checked and the running
        listener and accept thread are published under one lock.
        A close that completed inside that window is not published; the
        owned partial listener is rolled back by its tracked identity so
        no stale path or thread remains and a retry can reuse the path.
        Any exception from the bounded setup hook rolls back the owned
        partial listener the same way.
        """
        with self._lock:
            if self._closed or self._closing:
                raise RerankTransportError("listener busy")
            if self._listener is not None:
                raise RerankTransportError("listener busy")
            if self._setup_identity is not None:
                raise RerankTransportError("listener busy")
            self._setup_identity = "pending"
        try:
            if self._socket_path.exists() or self._socket_path.is_symlink():
                raise RerankTransportError("stale socket")
            listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            bound = False
            identity = None
            try:
                listener.bind(str(self._socket_path))
                bound = True
                st = os.lstat(str(self._socket_path))
                # The exact inode is captured immediately after bind; the
                # locked step below records it as the in-progress setup
                # and as the cleanup ownership.
                identity = (st.st_dev, st.st_ino)
                with self._lock:
                    self._setup_identity = identity
                    # The same locked step records the captured inode as
                    # the cleanup ownership: it is retained through
                    # listener, hook or thread-start failure until close
                    # verifies the path release, so every failure branch
                    # leaves the same owned cleanup state.  A bind that
                    # captured its exact inode establishes fresh
                    # ownership: a prior unresolved bound path from a
                    # failed identity observation is cleared.
                    self._socket_identity = identity
                    self._unresolved_bound_path = False
                os.chmod(str(self._socket_path), 0o600)
                listener.listen(16)
                listener_lifetime = secrets.token_hex(16)
            except OSError:
                self._quiet_close(listener)
                if bound:
                    # A post-bind setup step failed: only the exact
                    # recorded identity may be removed.  The captured
                    # identity is already the retained cleanup ownership,
                    # so when this first known rollback cannot remove it
                    # a following close retries the exact inode instead
                    # of reporting released.  When the identity
                    # observation itself failed, the cleanup state is
                    # unknown and the content-safe refusal stays: the
                    # path is left for the next open's stale-socket
                    # refusal (no UID-only unlink of a socket we cannot
                    # attribute), and the unresolved bound path is
                    # retained on this object.
                    if identity is not None:
                        self._unlink_by_identity(identity)
                    else:
                        with self._lock:
                            self._unresolved_bound_path = True
                raise RerankTransportError("stale socket") from None
            if self._open_fault is not None:
                # Bounded local setup fault hook (test-only), inside the
                # window after bind but before the lifecycle publication;
                # any exception it raises rolls back the owned partial
                # listener by its tracked identity.
                try:
                    self._open_fault("bound")
                except Exception:
                    self._quiet_close(listener)
                    self._unlink_by_identity(identity)
                    raise
            thread = threading.Thread(target=self._accept_loop, daemon=True)
            with self._lock:
                # Serialize the lifecycle publication: re-check the
                # terminal state and publish the running listener and
                # accept thread atomically (the tracked identity is
                # already the cleanup ownership from capture); a close
                # that won this window is rolled back.
                if self._closed or self._closing or self._listener is not None:
                    lost = True
                else:
                    lost = False
                    self._listener = listener
                    self._listener_lifetime = listener_lifetime
                    self._accept_thread = thread
                    try:
                        thread.start()
                    except (RuntimeError, MemoryError, OSError):
                        # A handler slot that cannot be started rolls back
                        # the partial publication; the captured identity
                        # stays the cleanup ownership.
                        self._accept_thread = None
                        self._listener = None
                        self._listener_lifetime = None
                        lost = True
            if lost:
                # Roll back the owned partial listener by its tracked
                # device/inode.
                self._quiet_close(listener)
                self._unlink_by_identity(identity)
                raise RerankTransportError("listener busy")
            return self
        finally:
            with self._lock:
                self._setup_identity = None

    def begin_drain(self) -> None:
        """Permanently withdraw readiness and admission for this transport.

        While listening, readiness reports running and the private operation
        routes remain available. Earlier admissions can still dispatch, and
        the transport and owner retain their normal deadline, cancellation
        and reply handling. The external worker settles acknowledged device
        work through result, failure or stop acknowledgement, keeps device
        custody through any uncertainty, and decides when to close.
        """
        self._owner.begin_drain()

    def close(self) -> bool:
        """Terminal release; refuses while the owner still holds work.

        Closes the owner (stop exactly once); a busy refusal keeps the
        running listener and leaves the terminal cleanup retryable.
        Ordinary close settles pending work as closed. Explicit drain keeps
        close busy while pending work remains. On a non-busy close the
        transport stops accepting (the bounded-poll accept loop observes
        the terminal flag and is joined),
        shuts down the registered handles, closes the listener, and
        bounded-drains the handler threads (including ones registered
        late).  The exact created socket file is unlinked under ownership
        only when every owned thread has actually stopped; if a join budget
        expires with a live actor remaining, the cleanup stays retryable and
        close reports not-released.  A close that wins the in-progress
        open's post-bind window cannot yet release the owned partial
        path/FD: it reports not-released, and the open's failure rollback
        completes the release.  A close on an object whose post-bind
        identity observation failed retains the unresolved bound path: it
        stays not-released while that path still exists or cannot be
        observed, and becomes True after confirmed absence.  True is
        published only after the owned path is gone (or no longer carries
        the tracked identity) and every owned thread has stopped.
        Returns False while the owner reports busy or
        the release is incomplete, True when released (and on a repeated
        close after release).
        """
        with self._lock:
            if self._released:
                return True
            if self._closing:
                return False
            self._closing = True
        outcome = self._owner.close()
        if isinstance(outcome, Refused):
            # Busy refusal: keep the running listener; the terminal
            # cleanup stays retryable.
            with self._lock:
                self._closing = False
            return False
        with self._lock:
            self._closed = True
            live = list(self._handlers.items())
        for _handle, conn in live:
            if _is_socket(conn):
                try:
                    conn.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
        released = self._release_owned_threads()
        if not released:
            # Incomplete terminal cleanup: retryable on the next close;
            # the socket file stays in place until the exact identity is
            # released.
            with self._lock:
                self._closing = False
            return False
        with self._lock:
            setup = self._setup_identity
            unresolved = self._unresolved_bound_path
        if setup is not None:
            # An in-progress open still owns the partial path/FD: its
            # failure rollback releases it.  This close cannot yet release
            # it, so report not-released and leave the terminal cleanup
            # retryable after the rollback completes.
            with self._lock:
                self._closing = False
            return False
        if unresolved:
            # A post-bind identity-observation failure left the bound path
            # unresolved on this object: no recorded identity may be
            # removed, so this close cannot release the path while it
            # still exists or cannot be observed, and publishes True only
            # after confirmed absence.
            try:
                self._socket_path.lstat()
            except FileNotFoundError:
                with self._lock:
                    self._unresolved_bound_path = False
                    self._released = True
                    self._closing = False
                return True
            except Exception:
                # Not observable: the cleanup stays retryable.
                with self._lock:
                    self._closing = False
                return False
            with self._lock:
                self._closing = False
            return False
        self._remove_socket()
        if not self._path_released():
            # The owned path is still in place: the release is not
            # published and the terminal cleanup stays retryable.
            with self._lock:
                self._closing = False
            return False
        with self._lock:
            self._released = True
            self._closing = False
        return True

    def _path_released(self) -> bool:
        """True when this transport no longer owns the socket path.

        No recorded identity owns no path; a recorded one has released
        the path when absence is confirmed (lstat ENOENT) or the file no
        longer carries the tracked device/inode.  Any other metadata
        failure leaves the release unconfirmed: the cleanup stays
        retryable.
        """
        identity = self._socket_identity
        if identity is None:
            return True
        try:
            st = self._socket_path.lstat()
        except FileNotFoundError:
            return True
        except Exception:
            # Neither an ordinary non-absence metadata failure nor any
            # other failure mode is proof of absence.
            return False
        return (st.st_dev, st.st_ino) != identity

    def _release_owned_threads(self) -> bool:
        """Join the accept loop and bounded-drain the handler threads.

        True only when every owned thread has actually stopped within the
        bounded budget; a live actor at the budget end keeps the cleanup
        retryable.
        """
        listener = self._listener
        if listener is not None:
            try:
                listener.close()
            except OSError:
                pass
        accept_thread = self._accept_thread
        end = time.monotonic() + _CLOSE_JOIN_SECONDS
        if accept_thread is not None:
            accept_thread.join(max(0.0, end - time.monotonic()))
        while True:
            with self._lock:
                threads = [
                    handle
                    for handle, _conn in self._handlers.items()
                    if isinstance(handle, threading.Thread)
                ]
            for handle in threads:
                handle.join(max(0.0, end - time.monotonic()))
            with self._lock:
                alive = [
                    handle
                    for handle, _conn in self._handlers.items()
                    if isinstance(handle, threading.Thread) and handle.is_alive()
                ]
            if not alive:
                return accept_thread is None or not accept_thread.is_alive()
            if time.monotonic() >= end:
                return False

    def _remove_socket(self) -> None:
        """Unlink the exact socket file this transport created.

        Requires a recorded non-None identity that matches the file on disk
        before removal, so a never-opened instance (or one holding a stale
        identity) can never remove another live instance's socket file that
        shares the fixture path.
        """
        self._unlink_by_identity(self._socket_identity)

    def _unlink_by_identity(self, identity) -> None:
        """Unlink the socket file only when it matches the tracked identity.

        ``identity`` must be non-None and the on-disk file's device/inode
        must equal it; anything else is left untouched.
        """
        if identity is None:
            return
        try:
            st = self._socket_path.lstat()
        except OSError:
            return
        if (st.st_dev, st.st_ino) != identity:
            return
        if stat.S_ISSOCK(st.st_mode) and st.st_uid == os.getuid():
            try:
                self._socket_path.unlink()
            except OSError:
                pass

    # ------------------------------------------------------------------ #
    # Accept loop and bounded admission
    # ------------------------------------------------------------------ #

    def _accept_loop(self) -> None:
        listener = self._listener
        while True:
            with self._lock:
                # The loop exits only on the terminal flag: a close busy
                # refusal clears _closing and keeps the listener running.
                stopping = self._closed
            if stopping:
                return
            try:
                ready, _write, _err = select.select([listener], [], [], _ACCEPT_POLL_SECONDS)
            except OSError:
                return
            if not ready:
                continue
            try:
                conn, _ = listener.accept()
            except OSError:
                return
            slot = object()
            refused = False
            with self._lock:
                if self._closed or self._closing or len(self._handlers) >= self._max_connections:
                    refused = True
                else:
                    self._handlers[slot] = conn
            if refused:
                self._quiet_close(conn)
                continue
            try:
                thread = threading.Thread(target=self._serve, args=(conn, slot), daemon=True)
                thread.start()
            except (RuntimeError, MemoryError, OSError):
                # A handler slot that cannot be started degrades to a
                # content-free refusal; the accept loop keeps running.
                with self._lock:
                    self._handlers.pop(slot, None)
                self._quiet_close(conn)
                continue

    def _serve(self, conn: socket.socket, slot: object) -> None:
        me = threading.current_thread()
        with self._lock:
            self._handlers[me] = conn
            self._handlers.pop(slot, None)
            stopping = self._closed or self._closing
        if stopping:
            # Registered after close began: release the slot and the
            # connection without processing.
            with self._lock:
                self._handlers.pop(me, None)
            self._quiet_close(conn)
            return
        try:
            # One single wall-clock end for this connection: the header,
            # body, result and write phases all consume it.
            end = self._clock() + self._connection_deadline
            self._handle_connection(conn, end)
        except Exception:
            # Bounded: any failure closes the connection without a reply.
            pass
        finally:
            self._quiet_close(conn)
            with self._lock:
                self._handlers.pop(me, None)

    @staticmethod
    def _quiet_close(conn) -> None:
        try:
            conn.close()
        except OSError:
            pass

    # ------------------------------------------------------------------ #
    # Per-connection handling
    # ------------------------------------------------------------------ #

    def _handle_connection(self, conn: socket.socket, end: float) -> None:
        try:
            cred = conn.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12)
            _peer_pid, peer_uid, _peer_gid = struct.unpack("3i", cred)
        except OSError:
            return
        if peer_uid != self._authorized_uid:
            self._send_error(conn, 403, "peer not verified", end)
            return
        reader = _ConnReader(conn, end)
        try:
            request_line = reader.read_line(_MAX_REQUEST_LINE)
        except (_Eof, _FrameBound):
            return
        parts = request_line.split(b" ")
        if len(parts) != 3 or parts[2] != b"HTTP/1.1":
            self._send_error(conn, 400, "malformed request", end)
            return
        method = parts[0].decode("ascii", "replace")
        path = parts[1].decode("ascii", "replace")
        checked_rerank = method == "POST" and path == _CHECKED_RERANK_PATH
        headers = {}
        lifetime_headers = []
        owner_declared = None
        header_count = 0
        header_bytes = 0
        while True:
            try:
                line = reader.read_line(_MAX_HEADER_LINE)
            except (_Eof, _FrameBound):
                return
            if line == b"":
                break
            header_count += 1
            header_bytes += len(line) + 2
            if header_count > _MAX_HEADERS or header_bytes > _MAX_HEADER_BYTES:
                self._send_error(conn, 400, "frame bound exceeded", end)
                return
            key, sep, value = line.partition(b":")
            if not sep or not key.strip():
                self._send_error(conn, 400, "malformed request", end)
                return
            lowered = key.strip().decode("ascii", "replace").lower()
            if lowered == "rerank-owner":
                if owner_declared is not None:
                    self._send_error(conn, 400, "frame bound exceeded", end)
                    return
                owner_declared = value.strip().decode("ascii", "replace")
            if checked_rerank and lowered == "rerank-lifetime":
                lifetime_headers.append(
                    value.strip(b" \t").decode("ascii", "replace") if key == key.strip() else ""
                )
            headers[lowered] = value.strip().decode("ascii", "replace")
        if owner_declared is None:
            self._send_error(conn, 400, "missing owner declaration", end)
            return
        if owner_declared != self._owner_identity:
            self._send_error(conn, 403, "owner mismatch", end)
            return
        if method == "GET" and path in (READINESS_PATH, _CHECKED_READINESS_PATH):
            self._handle_readiness(conn, end, checked=path == _CHECKED_READINESS_PATH)
        elif method == "GET" and path == OPERATIONS_PATH:
            self._handle_operations(conn, end)
        elif method == "POST" and path == RERANK_PATH:
            self._handle_rerank(conn, reader, headers, end)
        elif checked_rerank:
            self._handle_rerank(conn, reader, headers, end, lifetime_headers=lifetime_headers)
        elif method == "POST" and path == CANCEL_PATH:
            self._handle_cancel(conn, reader, headers, end)
        else:
            self._send_error(conn, 404, "route unknown", end)

    def _content_length(self, conn, headers, end) -> int | None:
        if headers.get("transfer-encoding") is not None:
            self._send_error(conn, 400, "frame bound exceeded", end)
            return None
        raw = headers.get("content-length")
        if raw is None or not raw.isdigit() or not raw:
            self._send_error(conn, 400, "malformed request", end)
            return None
        length = int(raw)
        if length < 1:
            self._send_error(conn, 400, "malformed request", end)
            return None
        return length

    def _handle_readiness(self, conn: socket.socket, end: float, *, checked: bool) -> None:
        payload = {
            "model_fingerprint": self._model_fingerprint,
            "status": self._owner.status,
            "tokenizer_fingerprint": self._tokenizer_fingerprint,
        }
        if checked:
            payload["listener_lifetime"] = self._listener_lifetime
        body = json.dumps(payload, separators=(",", ":"), sort_keys=True, ensure_ascii=True).encode(
            "ascii"
        )
        self._send(conn, 200, body, end)

    def _handle_operations(self, conn: socket.socket, end: float) -> None:
        # The verified owner's bounded discovery of the exact live
        # in-flight cancellation identities: entry-capped and
        # byte-capped, nothing else observable here.
        with self._ops_lock:
            self._prune_ops_locked()
            live = []
            for operation, entry in self._ops.items():
                state = self._owner.state(operation)
                if isinstance(state, str) and state in _LIVE_STATES:
                    live.append((operation, entry.request_id))
        if len(live) > _OPERATIONS_MAX_ENTRIES:
            self._send_error(conn, 400, "reply bound exceeded", end)
            return
        payload = {"operations": dict(sorted(live))}
        body = json.dumps(payload, separators=(",", ":"), sort_keys=True, ensure_ascii=True).encode(
            "ascii"
        )
        if len(body) > _OPERATIONS_REPLY_LIMIT:
            self._send_error(conn, 400, "reply bound exceeded", end)
            return
        self._send(conn, 200, body, end)

    def _handle_rerank(self, conn, reader, headers, end, *, lifetime_headers=None) -> None:
        length = self._content_length(conn, headers, end)
        if length is None:
            return
        if length > MAX_RAW_BYTES:
            try:
                reader.drain(min(length, MAX_RAW_BYTES + _RERANK_DRAIN_EXTRA))
            except (_Eof, _FrameBound):
                pass
            self._send_error(conn, 400, "frame bound exceeded", end)
            return
        try:
            raw = reader.read_exact(length)
        except (_Eof, _FrameBound):
            return
        listener_changed = False
        if lifetime_headers is not None:
            if (
                len(lifetime_headers) != 1
                or _LISTENER_LIFETIME.fullmatch(lifetime_headers[0]) is None
            ):
                self._send_error(conn, 400, "malformed request", end)
                return
            listener_changed = lifetime_headers[0] != self._listener_lifetime
        try:
            wire_request = decode_request(raw)
        except RerankWireError:
            # Keep the existing refusal word when both checks fail.
            word = "identity mismatch" if listener_changed else "malformed request"
            self._send_error(conn, 400, word, end)
            return
        if (
            wire_request.model_fingerprint != self._model_fingerprint
            or wire_request.tokenizer_fingerprint != self._tokenizer_fingerprint
        ):
            self._send_error(conn, 400, "identity mismatch", end)
            return
        if listener_changed:
            self._send(conn, 503, _IDENTITY_MISMATCH_BODY, end)
            return
        budget = min(wire_request.deadline_seconds, end - self._clock() - _REPLY_WRITE_RESERVE)
        if budget <= 0:
            self._send_error(conn, 400, "deadline exceeded", end)
            return
        with self._lock:
            shut = self._closed or self._closing
        if shut:
            self._send_error(conn, 503, "worker closed", end)
            return
        # The admission, the per-operation wire binding registration and
        # the bounded prune are one atomic step under the transport
        # operations lock, so the admitted work is never visible to a
        # dispatch (and its start effect, which reads the binding) before
        # the binding is registered.  The ownership donor never takes this
        # lock under its own, so the order stays safe.
        operation = None
        entry = None
        with self._ops_lock:
            admitted = self._owner.admit(self._owner_identity, wire_request.request_id, budget)
            if not isinstance(admitted, Refused):
                operation = admitted.operation
                entry = _OpEntry(
                    self._owner_identity, wire_request.request_id, wire_request, self._clock()
                )
                self._ops[operation] = entry
                self._prune_ops_locked()
        if operation is None:
            code, word = _ADMIT_REJECTIONS.get(admitted.reason, (500, "malformed request"))
            self._send_error(conn, code, word, end)
            return
        self._owner.dispatch()
        state = self._wait_terminal(operation, end)
        if state == SUCCESS:
            result = self._take_result(operation, entry, end)
            if result is None:
                self._send_error(conn, 500, "operation busy", end)
                return
            payload = {
                "request_id": wire_request.request_id,
                "status": "executed",
                "scores": result["scores"],
                "model_fingerprint": self._model_fingerprint,
                "queue_seconds": result["queue_seconds"],
                "compute_seconds": result["compute_seconds"],
            }
        elif state == EXPIRED:
            payload = _refused_payload(wire_request.request_id, "deadline exceeded")
        elif state == CANCELLED:
            # A scoped cancellation is a bounded typed transport refusal,
            # kept distinct from the closed wire terminal reasons so the
            # next normal composition never degrades it into an RRF
            # fallback; it carries no output.
            self._send_error(conn, 409, "operation cancelled", end)
            return
        else:
            payload = _refused_payload(wire_request.request_id, "reranker unavailable")
        body = json.dumps(payload, separators=(",", ":"), sort_keys=True, ensure_ascii=True).encode(
            "ascii"
        )
        if len(body) > _reply_cap(wire_request.pair_ids):
            self._send_error(conn, 500, "reply bound exceeded", end)
            return
        self._send(conn, 200, body, end)

    def _handle_cancel(self, conn, reader, headers, end) -> None:
        length = self._content_length(conn, headers, end)
        if length is None:
            return
        if length > _CANCEL_BODY_MAX:
            try:
                reader.drain(min(length, _CANCEL_BODY_MAX + _CANCEL_DRAIN_EXTRA))
            except (_Eof, _FrameBound):
                pass
            self._send_error(conn, 400, "frame bound exceeded", end)
            return
        try:
            raw = reader.read_exact(length)
        except (_Eof, _FrameBound):
            return
        try:
            root = json.loads(raw.decode("utf-8"), object_pairs_hook=_object_pairs_hook)
        except Exception:
            self._send_error(conn, 400, "malformed request", end)
            return
        if type(root) is not dict or set(root) != {"operation", "request_id"}:
            self._send_error(conn, 400, "malformed request", end)
            return
        operation = root["operation"]
        if type(operation) is not str or _OPERATION.fullmatch(operation) is None:
            self._send_error(conn, 400, "malformed request", end)
            return
        request_id = root["request_id"]
        if type(request_id) is not str or not 1 <= len(request_id) <= 128:
            self._send_error(conn, 400, "malformed request", end)
            return
        # The exact per-admission operation binding is preserved across
        # connections: the operation must be a live admitted operation of
        # this verified owner whose request ID matches the declaration.
        # A delayed cancel for a previous operation refuses here or at the
        # owner (unknown or terminal) and never reaches a re-admitted
        # operation that reuses the request ID.
        with self._ops_lock:
            self._prune_ops_locked()
            entry = self._ops.get(operation)
        if entry is None:
            self._send_error(conn, 404, "operation unknown", end)
            return
        if entry.request_id != request_id:
            self._send_error(conn, 409, "operation mismatch", end)
            return
        outcome = self._owner.cancel(self._owner_identity, operation)
        if isinstance(outcome, Refused):
            code, word = _CANCEL_REJECTIONS.get(outcome.reason, (404, "operation unknown"))
            self._send_error(conn, code, word, end)
            return
        body = json.dumps(
            {"status": "cancelled", "operation": operation, "request_id": request_id},
            separators=(",", ":"),
        ).encode("ascii")
        self._send(conn, 200, body, end)

    def _wait_terminal(self, operation: str, end: float) -> str:
        """Bounded cooperative wait: tick deadlines, dispatch, observe.

        The result phase consumes the connection's single wall-clock end.
        """
        while True:
            self._owner.process_deadlines()
            self._owner.dispatch()
            state = self._owner.state(operation)
            if not isinstance(state, str) or state not in _LIVE_STATES:
                return state
            if self._clock() >= end:
                return state
            time.sleep(_WAIT_TICK_SECONDS)

    def _take_result(self, operation: str, entry: _OpEntry, end: float):
        result = entry.result
        if result is None:
            # Clip the bounded safety wait to the accepted
            # operation/connection end so the release never extends past
            # the single wall-clock end.
            remaining = end - self._clock()
            entry.event.wait(min(_RESULT_WAIT_SECONDS, max(0.0, remaining)))
            result = entry.result
        with self._ops_lock:
            entry.done = True
        return result

    def _prune_ops_locked(self) -> None:
        now = self._clock()
        stale_after = _OPS_STALE_FACTOR * self._connection_deadline
        for operation in list(self._ops):
            entry = self._ops[operation]
            if entry.done:
                del self._ops[operation]
                continue
            state = self._owner.state(operation)
            if isinstance(state, str) and state not in _LIVE_STATES:
                if state != SUCCESS or now - entry.created > stale_after:
                    del self._ops[operation]

    @staticmethod
    def _send(conn: socket.socket, code: int, body: bytes, end: float) -> None:
        # The write phase consumes the single connection deadline: a spent
        # budget sends nothing (no partial reply), and the socket timeout
        # shrinks to the remaining budget.
        remaining = end - time.monotonic()
        if remaining <= 0:
            return
        head = (
            f"HTTP/1.1 {code} {_PHRASES[code]}\r\n"
            f"Content-Length: {len(body)}\r\n"
            f"Connection: close\r\n\r\n"
        ).encode("ascii")
        try:
            conn.settimeout(remaining)
            conn.sendall(head + body)
        except OSError:
            pass

    def _send_error(self, conn: socket.socket, code: int, word: str, end: float) -> None:
        body = json.dumps({"error": word}, separators=(",", ":")).encode("ascii")
        self._send(conn, code, body, end)

    # ------------------------------------------------------------------ #
    # Worker-side callbacks
    # ------------------------------------------------------------------ #

    def warm(self) -> bool:
        """Report callback success for this attempt; use readiness for current state.

        After drain starts, new attempts return False without calling the
        collaborator. An already started callback may still succeed and
        return True while the transport remains unready.
        """
        return self._owner.warm() is None

    def submit_result(self, operation: str, scores, queue_seconds: float, compute_seconds: float):
        """Worker-side delivery for one admitted operation.

        Validates before the owner commits: the score keys must be exactly
        the admitted pair IDs, every score finite, every timing finite and
        nonnegative.  The payload is committed through the ownership
        component's finish (which re-checks the original deadline); a
        refusal leaves the terminal outcome unchanged.
        """
        if type(operation) is not str or _OPERATION.fullmatch(operation) is None:
            raise RerankTransportError("operation refused")
        if type(scores) is not dict or not scores:
            raise RerankTransportError("score set refused")
        for pair_id, value in scores.items():
            if type(pair_id) is not str or not 1 <= len(pair_id) <= 128:
                raise RerankTransportError("score set refused")
            if (
                type(value) is bool
                or type(value) not in (int, float)
                or not math.isfinite(float(value))
            ):
                raise RerankTransportError("non-finite score")
        for value in (queue_seconds, compute_seconds):
            if (
                type(value) is bool
                or type(value) not in (int, float)
                or not math.isfinite(float(value))
                or float(value) < 0
            ):
                raise RerankTransportError("timing refused")
        with self._ops_lock:
            entry = self._ops.get(operation)
            if entry is None:
                raise RerankTransportError("operation unknown")
            if entry.done:
                raise RerankTransportError("operation terminal")
            if set(scores) != set(entry.wire_request.pair_ids):
                raise RerankTransportError("score set mismatch")
        payload = {
            "scores": {pair_id: float(value) for pair_id, value in scores.items()},
            "queue_seconds": float(queue_seconds),
            "compute_seconds": float(compute_seconds),
        }
        outcome = self._owner.finish(self._owner_identity, operation, payload)
        if isinstance(outcome, Outcome):
            entry.result = payload
            entry.event.set()
        return outcome

    def stop_ack(self, operation: str):
        """Quiescence for the exact operation: the work has actually stopped."""
        if type(operation) is not str or _OPERATION.fullmatch(operation) is None:
            raise RerankTransportError("operation refused")
        return self._owner.stop_ack(operation)

    def abnormal(self, operation: str):
        """Abnormal termination of the exact operation: the work stopped.

        Forwards to the ownership component, which settles the operation
        FAILED with the in-flight slot released, or refuses (a start still
        in flight, or an identity already terminal).
        """
        if type(operation) is not str or _OPERATION.fullmatch(operation) is None:
            raise RerankTransportError("operation refused")
        return self._owner.abnormal(operation)

    # ------------------------------------------------------------------ #
    # Observables: connection accounting and delegated queue accounting
    # ------------------------------------------------------------------ #

    @property
    def socket_path(self) -> Path:
        return self._socket_path

    @property
    def connections(self) -> int:
        """Live accepted connections and handler slots (socket accounting)."""
        with self._lock:
            return len(self._handlers)

    @property
    def owned_threads(self) -> int:
        """Alive owned threads: the accept loop plus registered handlers."""
        count = 1 if (self._accept_thread is not None and self._accept_thread.is_alive()) else 0
        with self._lock:
            count += sum(
                1
                for handle, _conn in self._handlers.items()
                if isinstance(handle, threading.Thread) and handle.is_alive()
            )
        return count

    @property
    def pending_count(self) -> int:
        return self._owner.pending_count

    @property
    def inflight_count(self) -> int:
        return self._owner.inflight_count

    @property
    def queue(self) -> tuple:
        return self._owner.queue

    def live_operations(self) -> tuple:
        """(operation, request ID) of the live admitted operations, in
        admission order.  The verified owner's discovery of the exact
        per-admission operation handles for scoped cancellation."""
        with self._ops_lock:
            self._prune_ops_locked()
            out = []
            for operation, entry in self._ops.items():
                state = self._owner.state(operation)
                if isinstance(state, str) and state in _LIVE_STATES:
                    out.append((operation, entry.request_id))
            return tuple(out)

    def state(self, operation: str):
        return self._owner.state(operation)

    @property
    def status(self) -> str:
        """running / warmed / closed, from the same loaded state the handler uses."""
        return self._owner.status

    def readiness(self) -> bool:
        return self._owner.readiness()

    def results(self, owner: str) -> dict:
        return self._owner.results(owner)

    def retired(self, owner: str) -> int:
        return self._owner.retired(owner)


def _is_socket(value) -> bool:
    return isinstance(value, socket.socket)


class RerankLocalClient:
    """Bounded caller over the owned private socket exchange.

    ``deadline_seconds`` is the client-facing remaining-budget input
    (retained for normal retained-query composition): one single absolute
    wall-clock end is computed from it per call before any request
    encoding or I/O, clipped to the shorter per-call budget (the request's
    own deadline for rerank) and narrowed only by the trusted internal
    absolute end, and spans the whole round trip.  Each blocking phase
    (connect, the request write, the response header, the bounded raw
    body) clips the socket timeout to the remaining budget immediately
    before the I/O, so no phase inherits the initial relative duration
    and the phased exchange ends at one end rather than at a per-phase
    sum.  The reply is bounded while receiving: the specific route limit
    (readiness, cancel, operations, transport errors) or the exact
    pair-count-derived limit (rerank result) is applied to the declared
    length before the body is read, and an over-limit reply is refused
    instead of buffered.
    ``declared_owner`` defaults to this
    process's verified uid string; a different declaration is refused by
    the server against the SO_PEERCRED-verified peer.  Each reply is
    correlated to the exact admitted request through the wire donor's
    bounded decode.

    The private fixed-end readiness entry (``_readiness_fixed_end``)
    serves a startup owner that holds a trusted external absolute end:
    the end enters before request encoding and I/O, the one selected
    readiness GET, bounded decode and expected model and tokenizer
    definition fingerprints are reused, the retained client cap can make
    the exchange end earlier than the operation end, and the release
    check follows construction of the complete observation.  The
    existing relative ``readiness()`` entry retains its caller contract.

    With ``require_listener_continuity=True``, both readiness entries use
    the checked route and retain the first warmed lifetime. Scoring uses
    that lifetime in one checked exchange and refuses before I/O until
    bound. The same absolute end also bounds access to the retained
    lifetime. Each refusal ends the checked call.
    """

    def __init__(
        self,
        private_root,
        *,
        expected_model_fingerprint,
        expected_tokenizer_fingerprint,
        deadline_seconds: float = 10.0,
        declared_owner: str | None = None,
        require_listener_continuity: bool = False,
    ) -> None:
        root = _validate_private_root(private_root)
        if (
            type(deadline_seconds) is bool
            or type(deadline_seconds) not in (int, float)
            or not math.isfinite(float(deadline_seconds))
            or float(deadline_seconds) <= 0
        ):
            raise RerankTransportError("deadline bound refused")
        for fingerprint in (expected_model_fingerprint, expected_tokenizer_fingerprint):
            if type(fingerprint) is not str or _FINGERPRINT.fullmatch(fingerprint) is None:
                raise RerankTransportError("identity block refused")
        if declared_owner is None:
            declared_owner = f"uid:{os.getuid()}"
        elif (
            type(declared_owner) is not str
            or not 1 <= len(declared_owner) <= 128
            or not _is_safe_header_token(declared_owner)
        ):
            raise RerankTransportError("owner declaration refused")
        if type(require_listener_continuity) is not bool:
            raise RerankTransportError("listener continuity refused")
        self._socket_path = root / RERANK_SOCKET_NAME
        self._deadline = float(deadline_seconds)
        self._expected_model = expected_model_fingerprint
        self._expected_tokenizer = expected_tokenizer_fingerprint
        self._declared_owner = declared_owner
        self._require_listener_continuity = require_listener_continuity
        self._listener_lifetime: str | None = None
        self._lifetime_lock = threading.Lock()
        # No persistent owned resources: each exchange opens and closes
        # its own AF_UNIX socket under the single end.

    def _refusal_word(self, body: bytes) -> str:
        if len(body) <= _ERROR_BODY_LIMIT:
            try:
                root = json.loads(body.decode("utf-8"), object_pairs_hook=_object_pairs_hook)
                word = root.get("error") if type(root) is dict else None
                if type(word) is str and word in _SERVER_ERROR_WORDS:
                    return word
            except Exception:
                pass
        return "reply interrupted"

    def _exchange_end(self, budget: float | None, operation_end: float | None) -> float:
        """One single absolute wall-clock end for one exchange.

        The shorter of the client's retained budget and the optional
        per-call budget (the request's own deadline for rerank), further
        narrowed (never extended) by the trusted internal absolute
        ``operation_end`` when supplied (wall-clock based, independent of
        the wire input).  Computed before request encoding and I/O, so the
        trusted absolute clip starts before request encoding and the whole
        exchange lives under one end.
        """
        span = float(budget) if budget is not None else self._deadline
        end = time.monotonic() + min(self._deadline, span)
        if operation_end is not None:
            if (
                type(operation_end) is bool
                or type(operation_end) not in (int, float)
                or not math.isfinite(float(operation_end))
            ):
                raise RerankTransportError("operation end refused")
            # Trusted internal absolute clip: narrows only.
            end = min(end, float(operation_end))
        if end - time.monotonic() <= 0:
            raise RerankTransportRefusal("deadline exceeded")
        return end

    def _socket_exchange(
        self,
        method: str,
        path: str,
        body: bytes,
        limit: int,
        end: float,
        *,
        listener_lifetime: str | None = None,
    ) -> tuple[int, bytes]:
        """One bounded private exchange under the single absolute end.

        One socket is opened for the exchange; every blocking phase
        (connect, the request write, the response header, the bounded raw
        body) clips the socket timeout to the remaining budget
        immediately before the I/O, so no phase inherits the initial
        relative duration.  The approved private framing is kept, and the
        raw body is bounded from the declared length before the body is
        read (the error limit applies to a non-200 reply).
        """
        conn = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            self._connect(conn, end)
            lifetime_header = (
                f"Rerank-Lifetime: {listener_lifetime}\r\n" if listener_lifetime is not None else ""
            )
            head = (
                f"{method} {path} HTTP/1.1\r\n"
                f"Rerank-Owner: {self._declared_owner}\r\n"
                f"{lifetime_header}"
                f"Content-Length: {len(body)}\r\n"
                f"Connection: close\r\n\r\n"
            ).encode("ascii")
            self._send_all(conn, head + body, end)
            reader = _ClientReader(conn, end)
            status, content_length = self._read_status(reader)
            body_limit = _ERROR_BODY_LIMIT if status != 200 else limit
            raw = self._read_body(reader, content_length, body_limit, end)
        finally:
            conn.close()
        return status, raw

    def _connect(self, conn: socket.socket, end: float) -> None:
        remaining = end - time.monotonic()
        if remaining <= 0:
            raise RerankTransportRefusal("deadline exceeded")
        conn.settimeout(remaining)
        try:
            conn.connect(str(self._socket_path))
        except socket.timeout:
            raise RerankTransportRefusal("deadline exceeded") from None
        except OSError as exc:
            if exc.errno in (errno.ENOENT, errno.ECONNREFUSED):
                raise _RerankWorkerConnectUnavailable() from None
            raise RerankTransportRefusal("connect refused") from None

    def _send_all(self, conn: socket.socket, payload: bytes, end: float) -> None:
        remaining = end - time.monotonic()
        if remaining <= 0:
            raise RerankTransportRefusal("deadline exceeded")
        conn.settimeout(remaining)
        try:
            conn.sendall(payload)
        except socket.timeout:
            raise RerankTransportRefusal("deadline exceeded") from None
        except OSError:
            raise RerankTransportRefusal("reply interrupted") from None

    def _read_status(self, reader: _ClientReader) -> tuple[int, int]:
        line = reader.read_line(_MAX_HEADER_LINE)
        parts = line.split(b" ", 2)
        if (
            len(parts) != 3
            or parts[0] != b"HTTP/1.1"
            or len(parts[1]) != 3
            or not parts[1].isdigit()
        ):
            raise RerankTransportRefusal("reply interrupted")
        status = int(parts[1])
        content_length = None
        header_count = 0
        header_bytes = 0
        while True:
            line = reader.read_line(_MAX_HEADER_LINE)
            if line == b"":
                break
            header_count += 1
            header_bytes += len(line) + 2
            if header_count > _MAX_HEADERS or header_bytes > _MAX_HEADER_BYTES:
                raise RerankTransportRefusal("reply interrupted")
            key, sep, value = line.partition(b":")
            if not sep or not key.strip():
                raise RerankTransportRefusal("reply interrupted")
            if key.strip().decode("ascii", "replace").lower() == "content-length":
                raw = value.strip().decode("ascii", "replace")
                if content_length is not None or not raw.isdigit() or not raw:
                    raise RerankTransportRefusal("reply interrupted")
                content_length = int(raw)
        if content_length is None:
            raise RerankTransportRefusal("reply interrupted")
        return status, content_length

    def _read_body(
        self, reader: _ClientReader, content_length: int, limit: int, end: float
    ) -> bytes:
        if content_length > limit:
            raise RerankTransportRefusal("reply bound exceeded")
        raw = reader.read_exact(content_length)
        if time.monotonic() >= end:
            raise RerankTransportRefusal("deadline exceeded")
        return raw

    def _release_check(self, end: float) -> None:
        """Typed expiry after the reply is decoded: the release (return) is
        clipped to the same single absolute end, not just the receive."""
        if time.monotonic() >= end:
            raise RerankTransportRefusal("deadline exceeded")

    @contextmanager
    def _lifetime_before(self, end: float):
        remaining = end - time.monotonic()
        if remaining <= 0 or not self._lifetime_lock.acquire(
            timeout=min(remaining, threading.TIMEOUT_MAX)
        ):
            raise RerankTransportRefusal("deadline exceeded")
        try:
            self._release_check(end)
            yield
        finally:
            self._lifetime_lock.release()

    def _exchange(
        self,
        method: str,
        path: str,
        body: bytes,
        limit: int,
        end: float,
        *,
        listener_lifetime: str | None = None,
    ) -> tuple[bytes, float]:
        """One bounded round trip under the single absolute end.

        Returns ``(raw_body, end)`` on success (the end is exposed so the
        caller can clip its post-decode release to the same end); a
        non-200 reply raises the fixed content-safe refusal word.
        """
        if listener_lifetime is None:
            status, raw = self._socket_exchange(method, path, body, limit, end)
        else:
            status, raw = self._socket_exchange(
                method, path, body, limit, end, listener_lifetime=listener_lifetime
            )
        if (
            status == 503
            and raw == _IDENTITY_MISMATCH_BODY
            and method == "POST"
            and path == _CHECKED_RERANK_PATH
            and listener_lifetime is not None
        ):
            self._release_check(end)
            raise _RerankWorkerListenerChanged()
        if status != 200:
            raise RerankTransportRefusal(self._refusal_word(raw))
        return raw, end

    def bound_reply(self, raw: bytes, request: RerankWireRequest | None) -> None:
        """Apply the route- or pair-count-derived reply limit to received
        reply bytes (the same limit applied while receiving)."""
        limit = _reply_cap(request.pair_ids) if request is not None else _READINESS_REPLY_LIMIT
        if len(raw) > limit:
            raise RerankTransportRefusal("reply bound exceeded")

    def _readiness_value(self, raw: bytes) -> tuple[RerankReadiness, str | None]:
        """The bounded decode of the readiness reply into the observation.

        The reply must have the wire status, both expected definition
        fingerprints and, on the checked route, a well-formed lifetime.
        """
        try:
            root = json.loads(raw.decode("utf-8"), object_pairs_hook=_object_pairs_hook)
        except Exception:
            raise RerankTransportRefusal("reply interrupted") from None
        expected = {"status", "model_fingerprint", "tokenizer_fingerprint"}
        if self._require_listener_continuity:
            expected.add("listener_lifetime")
        if type(root) is not dict or set(root) != expected:
            raise RerankTransportRefusal("reply interrupted")
        status = root["status"]
        if type(status) is not str or not 1 <= len(status) <= 32:
            raise RerankTransportRefusal("reply interrupted")
        if (
            root["model_fingerprint"] != self._expected_model
            or root["tokenizer_fingerprint"] != self._expected_tokenizer
        ):
            raise RerankTransportRefusal("identity mismatch")
        lifetime = None
        if self._require_listener_continuity:
            lifetime = root["listener_lifetime"]
            if type(lifetime) is not str or _LISTENER_LIFETIME.fullmatch(lifetime) is None:
                raise RerankTransportRefusal("reply interrupted")
        value = RerankReadiness(status, root["model_fingerprint"], root["tokenizer_fingerprint"])
        return value, lifetime

    def _readiness_at(self, end: float) -> RerankReadiness:
        path = _CHECKED_READINESS_PATH if self._require_listener_continuity else READINESS_PATH
        raw, _ = self._exchange("GET", path, b"", _READINESS_REPLY_LIMIT, end)
        value, lifetime = self._readiness_value(raw)
        if lifetime is None:
            self._release_check(end)
        else:
            with self._lifetime_before(end):
                if self._listener_lifetime is None:
                    if value.status == "warmed":
                        self._listener_lifetime = lifetime
                elif self._listener_lifetime != lifetime:
                    raise RerankTransportRefusal("identity mismatch")
        return value

    def readiness(self) -> RerankReadiness:
        """The bounded readiness observation; an identity mismatch refuses."""
        return self._readiness_at(self._exchange_end(None, None))

    def _readiness_fixed_end(self, operation_end: float) -> RerankReadiness:
        """The private fixed-end readiness observation for a startup owner.

        The trusted external absolute ``operation_end`` enters before
        request encoding and I/O: the single end is the client's retained
        budget clipped (never extended) by it, so the retained client cap
        can make the exchange end earlier than the operation end.  The
        same readiness route, bounded decode and expected model and
        tokenizer definition fingerprints apply; the release check
        follows construction of the complete RerankReadiness value, so
        the outward observation is clipped to that same single absolute
        end.  The existing relative ``readiness()`` entry retains its
        caller contract.
        """
        if (
            operation_end is None
            or type(operation_end) is bool
            or type(operation_end) not in (int, float)
        ):
            raise RerankTransportError("operation end refused")
        try:
            end_value = float(operation_end)
        except OverflowError:
            raise RerankTransportError("operation end refused") from None
        if not math.isfinite(end_value):
            raise RerankTransportError("operation end refused")
        return self._readiness_at(self._exchange_end(None, operation_end))

    def rerank(
        self,
        request: RerankWireRequest,
        operation_end: float | None = None,
    ) -> "RerankWireExecuted | RerankWireRefusal":
        """One bounded round trip; the reply must bind the exact request.

        The reply is received under the exact pair-count-derived limit for
        this admitted request.

        ``operation_end`` is a trusted internal absolute monotonic end that
        only narrows the single end (independent of the wire input), so a
        pending normal composition can retain the caller's deadline; when
        omitted the public behavior is unchanged.  The end is established
        before request encoding, so the trusted absolute clip starts before
        request encoding.
        """
        end = self._exchange_end(request.deadline_seconds, operation_end)
        path = RERANK_PATH
        exchange_options = {}
        if self._require_listener_continuity:
            with self._lifetime_before(end):
                lifetime = self._listener_lifetime
            if lifetime is None:
                raise RerankTransportRefusal("admission refused")
            path = _CHECKED_RERANK_PATH
            exchange_options["listener_lifetime"] = lifetime
        raw = encode_request(request)
        body, _ = self._exchange(
            "POST",
            path,
            raw,
            _reply_cap(request.pair_ids),
            end,
            **exchange_options,
        )
        decoded = decode_response(body, request)
        self._release_check(end)
        return decoded

    def cancel(self, request_id: str, operation: str) -> None:
        """Owner-scoped cancel bound to the exact per-admission operation.

        The operation handle and the request ID must correspond to one
        admitted operation of this verified owner; a delayed cancel for a
        previous operation refuses and never cancels a re-admitted
        operation that reuses the request ID.
        """
        if type(request_id) is not str or not 1 <= len(request_id) <= 128:
            raise RerankTransportError("request id refused")
        if type(operation) is not str or _OPERATION.fullmatch(operation) is None:
            raise RerankTransportError("operation refused")
        body = json.dumps(
            {"operation": operation, "request_id": request_id}, separators=(",", ":")
        ).encode("ascii")
        end = self._exchange_end(None, None)
        raw, _ = self._exchange("POST", CANCEL_PATH, body, _CANCEL_REPLY_LIMIT, end)
        try:
            root = json.loads(raw.decode("utf-8"), object_pairs_hook=_object_pairs_hook)
        except Exception:
            raise RerankTransportRefusal("reply interrupted") from None
        if (
            type(root) is not dict
            or set(root) != {"status", "operation", "request_id"}
            or root.get("status") != "cancelled"
            or root.get("operation") != operation
            or root.get("request_id") != request_id
        ):
            raise RerankTransportRefusal("reply interrupted")
        self._release_check(end)

    def live_operations(self) -> dict:
        """The verified owner's live in-flight cancellation identities.

        One bounded discovery round trip: the reply must be exactly
        ``{"operations": {operation: request ID}}`` with the exact
        per-admission operation shapes; anything else refuses.
        """
        end = self._exchange_end(None, None)
        raw, _ = self._exchange("GET", OPERATIONS_PATH, b"", _OPERATIONS_REPLY_LIMIT, end)
        try:
            root = json.loads(raw.decode("utf-8"), object_pairs_hook=_object_pairs_hook)
        except Exception:
            raise RerankTransportRefusal("reply interrupted") from None
        if type(root) is not dict or set(root) != {"operations"}:
            raise RerankTransportRefusal("reply interrupted")
        operations = root["operations"]
        if type(operations) is not dict:
            raise RerankTransportRefusal("reply interrupted")
        discovered = {}
        for operation, request_id in operations.items():
            if type(operation) is not str or _OPERATION.fullmatch(operation) is None:
                raise RerankTransportRefusal("reply interrupted")
            if type(request_id) is not str or not 1 <= len(request_id) <= 128:
                raise RerankTransportRefusal("reply interrupted")
            discovered[operation] = request_id
        self._release_check(end)
        return discovered

    def verify_reply(
        self, raw: bytes, request: RerankWireRequest
    ) -> "RerankWireExecuted | RerankWireRefusal":
        """The caller-side bounded correlation; another request's reply refuses."""
        return decode_response(raw, request)

    def raw_exchange(self, path: str, body: bytes) -> tuple[int, bytes]:
        """One bounded framed exchange returning (status, body) verbatim."""
        path = _validate_private_path(path)
        end = self._exchange_end(None, None)
        return self._socket_exchange("POST", path, body, MAX_RAW_BYTES, end)

    def close(self) -> None:
        # No persistent owned resources: each exchange opens and closes
        # its own socket under the single end.
        pass
