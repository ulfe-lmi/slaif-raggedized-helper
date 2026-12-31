"""Private bounded delivery of the staged HTTP response head and
body onto the serving owner's accepted stream (objective 014).

Delivers the exact complete response head and body of one reviewed
staged response (``HTTPResponseStaged`` from the verified response
stage) onto the serving owner's already accepted connected stream
(the accepted connected socket of the normal serving entry, ARCH
16.1-16.4 transport boundary and 19.5 fixed deadline discipline,
provenance A/I) under one absolute caller-owned monotonic end
pre-established by the trusted caller before any response work.
The owner takes no destination and creates no connection: the
nominated connected socket is re-admitted field for field before
the first write, and the bounded nonblocking sends run under
poll-backed write readiness and the remaining original end, so the
accepted connected socket works across its supported descriptor
range with no new write timer.  The submitted byte order is
preserved exactly - the exact staged head bytes first, then the
complete staged body bytes - and a short send advances by its
actual accepted count.

The delivery reports one complete transport outcome only after
every staged byte is accepted and a final observation is within
the original end.  A short write advances by its actual count and
the exact suffix is never restarted from the beginning: after a
partial delivery, a timeout or a transport failure the accepted
prefix is never resent, no transfer is retried and no second
outcome follows.  Every failure of the bounded delivery is one
finite content-free incomplete outcome that establishes a
close-only connection for the enclosing owner: the socket is never
closed here, and the enclosing owner retains socket closure and
request-slot cleanup.  The first accepted byte begins the
irrevocable wire delivery boundary, which the incomplete outcome
records as its boundary flag.  The owner's existing
deadline/timeout state is observed once, one owned actual
nonblocking state (the None state is blocking mode) is
established with restoration armed before it is changed, and the
owned original state is restored once when changed with one
owned attempt even when the setup or the restore faults after
touching the state, before any outward outcome.  A non-Exception
BaseException propagates by identity after that local cleanup,
preserving the owned system interruption and cleanup semantics.

Safety structure:

1. the exact private staged output is re-admitted field for field
   before the first write: the exact staged type, the staged kind,
   the owned exact status, the exact head bytes with the exact
   status line, the owned content kind, the exact Content-Length of
   the complete body and the fixed Connection: close policy line
   terminating the head, and the complete staged body bytes, whose
   exact finite byte lengths are the staged sizes;
2. the nominated connected socket is the exact accepted connected
   socket: the exact socket type, a connected peer and the
   owner's existing deadline/timeout state observed once inside
   the fixed refusal boundary, so a foreign or unconnected stream
   releases no write and its ordinary state-observation fault is
   one fixed content-free refusal;
3. the trusted configured send size is an ``int`` of at least one
   within the supported transport range, received explicitly, so
   each finite transfer copies at most one bounded chunk and no
   staged-size preallocation grows with the response;
4. the trusted request end is admitted exactly as the reviewed
   fixed body read owner admits it: an exact finite float, not
   beyond the accepted whole-request deadline cap, and not already
   at or past the current monotonic time, so a definite expiry
   before the first write is the fixed deadline refusal;
5. the exact original end is checked after the owned nonblocking
   setup, each transfer first waits for poll-backed write
   readiness under the current remaining original end with no
   relative reset, the end is rechecked after the readiness wait
   and before the finite nonblocking send, and the end is
   rechecked upon the transfer's completion, so a slow setup or a
   readiness wait consumes budget and can never authorize a
   transfer beyond the original end;
6. the prospective complete value is constructed before the one
   final clock observation after every staged byte is accepted
   and the timeout restore, which is the last act before the
   outward release, crossing the same original end withholds the
   complete outcome and is the finite incomplete deadline outcome.

Every pre-first-write verification failure is one fixed
content-free refusal and no staged byte is written and no socket
state is changed on it; every failure of the bounded delivery is
one finite content-free incomplete outcome with the closed cause
vocabulary and the boundary flag.  No staged byte, supplied text,
key, path, hash or lower-level exception context escapes on either
outward value, and the representation stays free of response
content.  The delivery performs no destination acceptance, no
connection creation, no model work, no source work, no policy
work, no listener operation, no retry and no cleanup of the
nominated stream; the verified response stage, the trusted route
release and the admission-slot owner keep their original scopes.
Synthetic tests only, over one locally owned connected socket
pair; no listener, public exposure, deployed service, GPU,
precision or installed-service qualification is established.
Baseline NOT_RUN. DHA NONE.
"""
from __future__ import annotations

import math
import selectors
import socket
import sys
import time
from dataclasses import dataclass

from .private_online_http_response import (
    HTTPResponseStaged,
    KIND_STAGED,
    OWNED_CONTENT_KINDS,
    OWNED_RESPONSE_STATUSES,
    _PNG_SIGNATURE,
    _STATUS_OK,
    _STATUS_PHRASES,
    _page_png_head,
)
from .private_online_operation_admission import _DEADLINE_EXPIRED
from .private_policy_request import _MAX_DEADLINE_MS

__all__ = (
    "DELIVERY_INCOMPLETE_REASONS",
    "DELIVERY_REFUSAL_REASONS",
    "HTTPResponseDeliveryComplete",
    "HTTPResponseDeliveryIncomplete",
    "HTTPResponseDeliveryRefused",
    "KIND_COMPLETE",
    "KIND_INCOMPLETE",
    "KIND_REFUSED",
    "REASON_CHUNK",
    "REASON_END",
    "REASON_SEND_FAULTED",
    "REASON_SEND_REFUSED",
    "REASON_STAGED",
    "REASON_STREAM",
    "deliver_staged_http_response",
)

KIND_COMPLETE = "COMPLETE"
KIND_INCOMPLETE = "INCOMPLETE"
KIND_REFUSED = "REFUSED"

# The fixed content-free cause vocabulary.  No staged byte,
# supplied text, stream detail or original exception ever names a
# cause.
REASON_STAGED = "staged"
REASON_STREAM = "stream"
REASON_CHUNK = "chunk"
REASON_END = "end"
REASON_SEND_REFUSED = "send-refused"
REASON_SEND_FAULTED = "send-faulted"

DELIVERY_REFUSAL_REASONS = (
    REASON_STAGED,
    REASON_STREAM,
    REASON_CHUNK,
    REASON_END,
    _DEADLINE_EXPIRED,
)

DELIVERY_INCOMPLETE_REASONS = (
    REASON_SEND_REFUSED,
    REASON_SEND_FAULTED,
    _DEADLINE_EXPIRED,
)

# The exact owned content-kind head lines the re-admission admits,
# built once from the reviewed response stage's owned vocabulary.
_OWNED_KIND_LINES = frozenset(
    b"Content-Type: " + kind.encode("utf-8", "strict")
    for kind in OWNED_CONTENT_KINDS
)

# One finite transport send chunk: the send loop never requests the
# staged-size remainder, so the exact configured response still
# sends in finite chunks under the existing ceiling, and each
# transfer copies at most one bounded chunk.
_SEND_CHUNK = 65536

# The supported transport send size range, mirroring the reviewed
# fixed body read owner's transport read range.
_TRANSPORT_WRITE_MAX = sys.maxsize


class _Refused(Exception):
    """Internal marker: a pre-first-write verification failure.
    Never escapes the entry; it maps to the one fixed content-free
    refusal."""

    def __init__(self, reason):
        super().__init__()
        self.reason = reason


class _EndCrossed(Exception):
    """Internal marker: a completion was observed past the one
    original end.  Never escapes the bounded delivery; it maps to
    the definite deadline incomplete outcome."""


class _SendRefused(Exception):
    """Internal marker: the accepted stream refused a send despite
    reported readiness (a readiness race)."""


class _SendFaulted(Exception):
    """Internal marker: an ordinary transport fault on the
    accepted stream during the bounded delivery."""


@dataclass(frozen=True, slots=True)
class HTTPResponseDeliveryComplete:
    """One complete transport outcome: every staged byte was
    accepted and the final observation was within the original
    end.  The nominated stream stays with the enclosing owner,
    which performs its normal completion handling under its own
    scope."""

    kind: str

    def __post_init__(self):
        if self.kind != KIND_COMPLETE:
            raise ValueError("complete delivery outcome")


@dataclass(frozen=True, slots=True)
class HTTPResponseDeliveryIncomplete:
    """One finite incomplete transport outcome: the bounded
    delivery did not complete within the original end.  It
    establishes a close-only connection for the enclosing owner,
    which retains socket closure and request-slot cleanup; no
    accepted prefix is ever resent.  ``boundary`` records whether
    the first accepted byte began the irrevocable wire delivery
    boundary."""

    kind: str
    reason: str
    boundary: bool

    def __post_init__(self):
        if self.kind != KIND_INCOMPLETE:
            raise ValueError("incomplete delivery outcome")
        if self.reason not in DELIVERY_INCOMPLETE_REASONS:
            raise ValueError("incomplete delivery outcome")
        if type(self.boundary) is not bool:
            raise ValueError("incomplete delivery outcome")


@dataclass(frozen=True, slots=True)
class HTTPResponseDeliveryRefused:
    """The fixed content-free refusal before the first write: a
    foreign staged output, a foreign nominated stream, a foreign
    configured send size or a foreign or expired end.  No staged
    byte was written and no socket state was changed, so the
    nominated stream stays exactly as observed."""

    kind: str
    reason: str

    def __post_init__(self):
        if self.kind != KIND_REFUSED:
            raise ValueError("refused delivery outcome")
        if self.reason not in DELIVERY_REFUSAL_REASONS:
            raise ValueError("refused delivery outcome")


def _refused(reason):
    return _Refused(reason)


def _complete():
    return HTTPResponseDeliveryComplete(KIND_COMPLETE)


def _incomplete(reason, boundary):
    return HTTPResponseDeliveryIncomplete(KIND_INCOMPLETE, reason, boundary)


def _admit_staged(staged):
    # The exact private staged output is re-admitted field for
    # field before the first write, so a changed or foreign typed
    # value releases no write: the exact staged type, the staged
    # kind, the owned exact status, the exact head bytes for that
    # status, content kind and body length, and the complete staged
    # body bytes.  One fixed content-free cause.
    if type(staged) is not HTTPResponseStaged:
        raise _refused(REASON_STAGED)
    if staged.kind != KIND_STAGED:
        raise _refused(REASON_STAGED)
    if (type(staged.status) is not int
            or staged.status not in OWNED_RESPONSE_STATUSES):
        raise _refused(REASON_STAGED)
    if type(staged.head) is not bytes or not staged.head:
        raise _refused(REASON_STAGED)
    if type(staged.body) is not bytes:
        raise _refused(REASON_STAGED)
    if (staged.status == _STATUS_OK
            and staged.head == _page_png_head(len(staged.body))):
        if not staged.body.startswith(_PNG_SIGNATURE):
            raise _refused(REASON_STAGED)
        return
    _admit_head(staged.head, staged.status, len(staged.body))


def _admit_head(head, status, body_length):
    # The exact finite head shape the verified response stage
    # constructs: the HTTP/1.1 status line with the standard phrase
    # of the owned status, the owned content kind, the exact
    # Content-Length in bytes of the complete body, the fixed
    # Connection: close policy line and the blank terminator.  One
    # fixed content-free cause.
    rows = head.split(b"\r\n")
    if len(rows) != 6:
        raise _refused(REASON_STAGED)
    status_line = (
        f"HTTP/1.1 {status} {_STATUS_PHRASES[status]}"
    ).encode("utf-8", "strict")
    if rows[0] != status_line:
        raise _refused(REASON_STAGED)
    if rows[1] not in _OWNED_KIND_LINES:
        raise _refused(REASON_STAGED)
    length_line = f"Content-Length: {body_length}".encode("utf-8", "strict")
    if rows[2] != length_line:
        raise _refused(REASON_STAGED)
    if rows[3] != b"Connection: close":
        raise _refused(REASON_STAGED)
    if rows[4] != b"" or rows[5] != b"":
        raise _refused(REASON_STAGED)


def _admit_stream(stream):
    # The serving owner's nominated connected socket: the exact
    # accepted connected socket, nothing else, with the owner's
    # existing deadline/timeout state observed once inside the
    # fixed refusal boundary.  A foreign type, an unconnected
    # stream or an ordinary state-observation fault is one fixed
    # content-free cause, with no state changed.
    if type(stream) is not socket.socket:
        raise _refused(REASON_STREAM)
    try:
        stream.getpeername()
        return stream.gettimeout()
    except OSError:
        raise _refused(REASON_STREAM)


def _admit_chunk(send_chunk_bytes):
    # The trusted configured send size: exact int within the
    # supported transport range.  One fixed content-free cause.
    if (type(send_chunk_bytes) is not int
            or not 1 <= send_chunk_bytes <= _TRANSPORT_WRITE_MAX):
        raise _refused(REASON_CHUNK)


def _admit_end(end):
    # The trusted exact finite float end and the remaining
    # whole-request ceiling, admitted before any write: one fixed
    # generic refused cause for a malformed or over-ceiling end,
    # and the fixed definite expiry for an end already at or past
    # the current monotonic time, mirroring the reviewed fixed body
    # read owner's end admission.
    if type(end) is not float or not math.isfinite(end):
        raise _refused(REASON_END)
    if end - time.monotonic() > _MAX_DEADLINE_MS / 1000.0:
        raise _refused(REASON_END)
    if end - time.monotonic() <= 0.0:
        raise _refused(_DEADLINE_EXPIRED)


def _still_within(end):
    # A completion observed past the one original end releases no
    # complete outcome.
    if time.monotonic() >= end:
        raise _EndCrossed()


def _deliver_bounded(staged, stream, previous_timeout, end, send_chunk_bytes):
    # One bounded delivery of the exact staged head and body: the
    # complete finite value in finite nonblocking chunks under the
    # configured send size and the one original end, or one finite
    # content-free incomplete outcome with the boundary flag.  The
    # owned actual nonblocking state is established with
    # restoration armed before it is changed, the end is checked
    # after the setup, and every transfer waits for poll-backed
    # write readiness under the current remaining original end,
    # rechecking the end after the wait and before the finite
    # nonblocking send and upon the transfer's completion, so no
    # new write timer is introduced and no transfer can be
    # authorized beyond the original end.  The accepted prefix is
    # never restarted: the offset advances by each actual accepted
    # count, and after a partial delivery, a timeout or a transport
    # failure no second outcome follows.  The owned original state
    # is restored once when changed before the outcome can escape
    # with one owned attempt even when the setup or the restore
    # faults after touching the state, and the staged bytes and
    # the observed stream state are cleared from this frame on
    # every path.
    boundary = False
    changed = False
    restored = False
    poller = None
    payload = None
    events = None
    try:
        payload = staged.head + staged.body
        try:
            # One owned actual nonblocking state: the None state is
            # blocking mode, and the change is armed before it can
            # touch socket state, so an interruption or fault
            # during the setup still restores the owned original
            # state when possible.
            changed = True
            stream.settimeout(0.0)
            # The setup step may have consumed part of the budget:
            # the exact original end is checked after the setup,
            # before any readiness wait or transfer.
            _still_within(end)
            # The poll-backed write readiness mechanism covers the
            # accepted connected socket across its supported
            # descriptor range, with one closed poller on every
            # path; an ordinary registration fault is one finite
            # content-free incomplete outcome.
            poller = selectors.PollSelector()
            poller.register(stream, selectors.EVENT_WRITE)
            sent = 0
            total = len(payload)
            while sent < total:
                # An actual poll-backed write readiness wait under
                # the current remaining original end: no relative
                # reset and no new write timer.
                wait = end - time.monotonic()
                if wait <= 0.0:
                    raise _EndCrossed()
                events = poller.select(wait)
                if not events:
                    raise _EndCrossed()
                # The readiness wait may have consumed the
                # remaining budget: the exact end is rechecked
                # after the wait and before the finite nonblocking
                # transfer.
                _still_within(end)
                try:
                    # One finite chunk under the configured send
                    # size and the remaining staged length: no
                    # staged-size send or preallocation, and the
                    # accepted prefix is never restarted.
                    limit = min(total - sent, _SEND_CHUNK, send_chunk_bytes)
                    count = stream.send(payload[sent:sent + limit])
                except BlockingIOError:
                    # A readiness race: that failed transfer is the
                    # one finite content-free incomplete outcome
                    # with no second transfer.
                    raise _SendRefused()
                except TimeoutError:
                    raise _EndCrossed()
                except OSError:
                    raise _SendFaulted()
                if count < 1:
                    raise _SendFaulted()
                sent += count
                boundary = True
                _still_within(end)
            # The owner's existing deadline/timeout state is
            # restored once, when changed, before the outcome can
            # escape: one owned attempt armed before it can touch
            # socket state, so an ordinary restore fault is one
            # finite content-free incomplete outcome with no
            # second attempt on any path, and an interruption
            # during the attempt propagates by identity after that
            # one attempt.
            if changed:
                restored = True
                stream.settimeout(previous_timeout)
            return boundary
        except _EndCrossed:
            return _incomplete(_DEADLINE_EXPIRED, boundary)
        except _SendRefused:
            return _incomplete(REASON_SEND_REFUSED, boundary)
        except _SendFaulted:
            return _incomplete(REASON_SEND_FAULTED, boundary)
        except OSError:
            # An ordinary stream or cleanup fault anywhere in the
            # bounded delivery: one finite content-free incomplete
            # outcome.
            return _incomplete(REASON_SEND_FAULTED, boundary)
    finally:
        # The staged bytes and the observed stream state are
        # cleared from this frame on every path, and the owned
        # original state is restored once when changed on every
        # path whose one owned attempt was never made above,
        # keeping the cleanup under the bounded delivery contract
        # without masking an in-flight incomplete outcome or an
        # identity-preserving interruption.
        payload = None
        events = None
        if poller is not None:
            try:
                poller.close()
            except OSError:
                pass
        poller = None
        if changed and not restored:
            # This cleanup attempt is the one owned restore for a
            # path that failed or interrupted before the
            # success-path attempt was ever armed.
            try:
                stream.settimeout(previous_timeout)
            except OSError:
                pass
        previous_timeout = None


def deliver_staged_http_response(staged, stream, *, end, send_chunk_bytes):
    """Deliver the exact staged response head and body under one
    exact end, or report one fixed content-free outcome.

    The serving owner supplies the reviewed staged response
    (``HTTPResponseStaged`` from the verified response stage) and
    the already accepted connected socket. The dedicated page PNG
    frame also requires the exact fixed headers and PNG signature. The trusted
    configuration supplies the configured send size, and the
    trusted caller supplies the original absolute monotonic end.
    The admission runs the fixed phase order - the exact private
    staged output re-admitted field for field, the nominated
    connected socket with its existing timeout state observed
    once, the trusted configured send size and the exact finite
    end - and only then the bounded delivery: one owned actual
    nonblocking state is established with restoration armed before
    it is changed, the end is checked after the setup, every
    transfer waits for poll-backed write readiness under the
    current remaining original end and rechecks the end after the
    wait and before the finite nonblocking send, a short send
    advances by its actual accepted count and the accepted prefix
    is never restarted after a partial delivery, a timeout or a
    transport failure, the owned original state is restored once
    when changed before any outward outcome with one owned attempt
    even when the setup or the restore faults after touching the
    state, the prospective complete value is constructed before
    the one final clock observation after every staged byte is
    accepted and the restore, which is the last act before the
    outward release, and that observation crossing the same
    original end withholds the complete outcome.  The outward
    value is the one complete transport outcome, one finite
    content-free incomplete outcome that establishes a close-only
    connection for the enclosing owner, or one fixed content-free
    refusal before the first write with the nominated stream left
    exactly as observed.  The nominated stream is never closed
    here: the enclosing owner retains socket closure and
    request-slot cleanup.  No destination is accepted, no
    connection is created, no model, source or policy work is
    performed, and a non-Exception BaseException propagates by
    identity after the local cleanup.
    """
    try:
        _admit_staged(staged)
        previous_timeout = _admit_stream(stream)
        _admit_chunk(send_chunk_bytes)
        _admit_end(end)
        delivered = _deliver_bounded(
            staged, stream, previous_timeout, end, send_chunk_bytes)
        if type(delivered) is HTTPResponseDeliveryIncomplete:
            # One finite incomplete outcome: it stands as reported
            # and no final observation is made.
            return delivered
        boundary = delivered
        # The prospective complete value is constructed before the
        # final handoff against the same original end, so the one
        # final clock observation re-observed after the bounded
        # delivery's local restore is the last act before the
        # outward release: a completion observed past that end
        # releases no complete outcome.
        complete = _complete()
        try:
            _still_within(end)
        except _EndCrossed:
            return _incomplete(_DEADLINE_EXPIRED, boundary)
        return complete
    except _Refused as refused:
        return HTTPResponseDeliveryRefused(KIND_REFUSED, refused.reason)
    finally:
        # The supplied references are cleared from this entry's
        # own retained frame on every outcome, without changing the
        # fixed content-free outcomes or the identity propagation
        # of a non-Exception BaseException.
        staged = None
        stream = None
        end = None
        send_chunk_bytes = None
