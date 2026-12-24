"""Private fixed-length body read from the serving owner's accepted
input stream under one fixed end (objective 014).

Reads exactly the declared bounded body of the search and answer
admission from the serving owner's already accepted input stream
(the accepted connected socket of the normal serving entry, ARCH
16.1-16.4 transport boundary and 19.5 fixed deadline discipline,
provenance A/I) under one absolute caller-owned monotonic end
pre-established by the trusted caller.  The existing admitted
envelope (``AdmittedHTTPEnvelope``) owns the declared length and is
re-admitted field for field before any comparison or I/O -- the
exact type, the canonical route kind, the exact admitted transport
method, the exact route-consistent address and body fields, and only
then the route's one allowed method -- the trusted configuration
supplies the already selected byte ceiling, and both are checked
before any read.  The body-free routes perform no body I/O at all:
no read, no timeout state change, no bytes.

The serving owner's input owner may already retain bytes of the
accepted input in its own user-space buffer: the exact bounded
retained prefix the owner already holds is admitted before any read,
the bounded read consumes only the declared part of it, and its
unconsumed suffix stays retained by the input owner.  The bounded
read collects exactly the declared bytes in finite chunks under the
existing ceiling, accounting for the retained prefix and for bytes
already buffered on the accepted input, and preserves the following
bytes the input owner already retains.  The supplied retained prefix
reference is cleared from the entry's own frame on every path,
including the body-free, malformed, expired and above-cap outcomes,
while the untouched parent-owned bytes stay with their owner.  The
actual bounded read and the final handoff are bound by the same
original end with no relative reset and no new read timer: the
owner's existing deadline/timeout state is observed once inside the
fixed refusal boundary, one owned actual nonblocking state
(socket.settimeout(0.0); the None state is blocking mode) is
established with restoration armed before it is changed, the exact
original end is checked after that setup, each transfer first waits
for poll-backed readiness under the current remaining original end,
so the accepted connected socket works across its supported
descriptor range, the end is rechecked after the readiness wait and
before the finite nonblocking transfer and upon every phase
completion, a readiness race that fails the nonblocking transfer is
one fixed read-refused outcome with the unread bytes still owned by
the stream, the owned
original state is restored once when changed (best effort even when
the setup or the restore faults after touching the state) before the
complete body can escape, and the end is re-observed after that
restore before the outward handoff; a slow setup or a readiness wait
therefore consumes budget and can never authorize a transfer beyond
the original end, a completion observed past that end releases no
usable body, and the late bytes the input owner already retains stay
withheld on the stream.  A short read, a read refusal, an ordinary
stream or cleanup failure, or a definite expiry leaves one small
fixed content-free ``FixedBodyReadRefused`` and no partially usable
bytes: no collected chunk, stream detail or original exception
escapes or is retained on the refusal or in its outward frame, and
the representation stays free of body content.
The accepted input keeps its ownership with the serving owner: the
stream is never closed, the owner's existing deadline/timeout state
is preserved after the bounded operation, and a non-Exception
BaseException propagates by identity after that local cleanup.  The
strict body parser (``admit_online_request_body``) remains the next
owner after a complete fixed-length read.

Boundaries: this scope accepts no destination, performs no header
parsing, dispatch, listener setup or direct connection, applies no
application authorization, performs no model work and makes no extra
read or retry; the existing envelope, body, typed and policy owners
stay byte-identical.  Synthetic tests only, over an actual
test-owned connected stream.  Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import math
import select
import selectors
import socket
import time

from .private_online_http_envelope import (
    AdmittedHTTPEnvelope,
    BODY_ROUTES,
    HTTPRouteKind,
    KNOWN_METHODS,
    ROUTE_METHODS,
    _CANONICAL_REVISION_RE,
    _IMAGE_ID_RE,
    _SPAN_ID_RE,
    _TRANSPORT_READ_MAX,
)
from .private_online_operation_admission import _DEADLINE_EXPIRED
from .private_policy_request import _MAX_DEADLINE_MS

__all__ = [
    "FixedBodyReadRefused",
    "FIXED_BODY_READ_REASONS",
    "read_fixed_online_body",
]

# The one fixed generic configured-input cause, the same convention
# as the reviewed fixed-end entries: a malformed or over-ceiling end
# and a foreign retained prefix never assert a more specific cause.
_REFUSED = "refused"

# The fixed content-free cause vocabulary.  No declared or configured
# value, stream detail, collected byte or original exception ever
# names a cause.
FIXED_BODY_READ_REASONS = (
    "envelope",
    "stream",
    "ceiling",
    "body-length-exceeds-cap",
    "short-read",
    "read-refused",
    _DEADLINE_EXPIRED,
    _REFUSED,
)

# One finite transport read chunk: the read loop never requests the
# declaration-sized remainder, so the exact platform-maximum
# declaration still reads in finite chunks under the existing
# ceiling, with no declaration-sized preallocation.
_READ_CHUNK = 65536


class FixedBodyReadRefused(ValueError):
    """A content-free fixed refusal of the bounded fixed-body read.

    The outward value is the fixed safe message; the stable cause is
    the fixed vocabulary in ``reason``.  A short read, a read refusal
    and a definite expiry carry no partially collected bytes, no
    stream detail and no original exception in their chain.
    """

    def __init__(self, reason):
        if reason not in FIXED_BODY_READ_REASONS:
            raise ValueError("fixed body read refused")
        super().__init__("fixed body read refused")
        self.reason = reason


class _EndCrossed(Exception):
    """Internal marker: a completion was observed past the one
    original end.  Never escapes the entry; it maps to the definite
    deadline refusal."""


class _ShortRead(Exception):
    """Internal marker: a definite end of stream before the declared
    length."""


class _ReadRefused(Exception):
    """Internal marker: the accepted stream refused a read."""


# The exact route-consistent address shape of the nominal envelope:
# which canonical identity fields each route kind may carry.
_ROUTE_ADDRESS = {
    HTTPRouteKind.HEALTH: (False, False, False),
    HTTPRouteKind.READINESS: (False, False, False),
    HTTPRouteKind.SEARCH: (False, False, False),
    HTTPRouteKind.ANSWER: (False, False, False),
    HTTPRouteKind.REVISION: (True, False, False),
    HTTPRouteKind.RETAINED_SPAN: (True, True, False),
    HTTPRouteKind.IMAGE: (False, False, True),
}

# The canonical identity shapes the envelope owner established, the
# same source-admission shapes re-admitted here field for field.
_ADDRESS_SHAPES = (_CANONICAL_REVISION_RE, _SPAN_ID_RE, _IMAGE_ID_RE)


def _admit_envelope(envelope):
    # The nominal envelope is re-admitted field for field before any
    # comparison or I/O, so a changed, inconsistent or foreign typed
    # value releases no private value and no ordinary exception: the
    # exact envelope type, the canonical route kind, the exact
    # admitted transport method, the exact route-consistent address
    # and body fields, and only then the comparison against the
    # route's one allowed method.  One fixed content-free cause.
    if type(envelope) is not AdmittedHTTPEnvelope:
        raise FixedBodyReadRefused("envelope")
    if type(envelope.route) is not HTTPRouteKind:
        raise FixedBodyReadRefused("envelope")
    # The primitive transport method is admitted before any
    # comparison against the route's allowed method.
    if type(envelope.method) is not str or envelope.method not in KNOWN_METHODS:
        raise FixedBodyReadRefused("envelope")
    # The exact route-consistent address fields: the presence the
    # route shape admits, and the canonical identity shape when the
    # field is carried.
    for value, present, shape in zip(
        (envelope.revision_id, envelope.span_id, envelope.image_id),
        _ROUTE_ADDRESS[envelope.route],
        _ADDRESS_SHAPES,
    ):
        if present:
            if type(value) is not str or shape.fullmatch(value) is None:
                raise FixedBodyReadRefused("envelope")
        elif value is not None:
            raise FixedBodyReadRefused("envelope")
    # The exact route-consistent body field.
    if envelope.route in BODY_ROUTES:
        if type(envelope.body_length) is not int or envelope.body_length < 0:
            raise FixedBodyReadRefused("envelope")
    elif envelope.body_length is not None:
        raise FixedBodyReadRefused("envelope")
    # Only then the comparison against the route's one allowed method.
    if envelope.method != ROUTE_METHODS[envelope.route]:
        raise FixedBodyReadRefused("envelope")


def _admit_stream(stream):
    # The serving owner's already accepted input stream: the exact
    # accepted connected socket, nothing else.  One fixed
    # content-free cause.
    if type(stream) is not socket.socket:
        raise FixedBodyReadRefused("stream")


def _admit_ceiling(ceiling):
    # The already selected trusted transport byte ceiling: exact int
    # within the supported transport read length range.  One fixed
    # content-free cause.
    if type(ceiling) is not int or not 1 <= ceiling <= _TRANSPORT_READ_MAX:
        raise FixedBodyReadRefused("ceiling")


def _admit_end(end):
    # The trusted exact finite float end and the remaining
    # whole-request ceiling, admitted before any read: one fixed
    # generic refused cause for a malformed or over-ceiling end, and
    # the fixed definite expiry refusal before any I/O for an end
    # already at or past the current monotonic time, so the internal
    # end-crossed marker never leaves the bounded read itself.
    if type(end) is not float or not math.isfinite(end):
        raise FixedBodyReadRefused(_REFUSED)
    if end - time.monotonic() > _MAX_DEADLINE_MS / 1000.0:
        raise FixedBodyReadRefused(_REFUSED)
    if end - time.monotonic() <= 0.0:
        raise FixedBodyReadRefused(_DEADLINE_EXPIRED)


def _admit_retained_prefix(prefix):
    # The input owner's already retained prefix of the accepted
    # input: the exact bounded retained bytes, nothing else.  One
    # fixed generic content-free cause for a foreign typed value.
    if type(prefix) is not bytes:
        raise FixedBodyReadRefused(_REFUSED)


def _still_within(end):
    # A completion observed past the one original end releases no
    # usable body.
    if time.monotonic() >= end:
        raise _EndCrossed()


def _read_bounded_body(stream, declared, end, body_ceiling_bytes, retained_prefix):
    # One bounded fixed-length read: the exact declared bytes in
    # finite chunks under the existing ceiling and the one original
    # end, or one fixed content-free refusal with no partially usable
    # bytes.  The owner's existing deadline/timeout state is observed
    # once inside the fixed refusal boundary; one owned actual
    # nonblocking state (the None state is blocking mode) is
    # established with restoration armed before it is changed, the end
    # is checked after the setup, and every transfer waits for
    # poll-backed readiness under the current remaining original end,
    # rechecking the end after the wait and before the finite
    # nonblocking transfer, so no new read timer is introduced, the
    # accepted connected socket works across its supported descriptor
    # range, and no transfer can be authorized beyond the original
    # end.  The owned
    # original state is restored once when changed, before the result
    # or refusal can escape (best effort even when the setup or the
    # restore faults after touching the state), and the collected
    # bytes and the observed stream state are cleared from this frame
    # on every path.
    previous_timeout = None
    refusal = None
    changed = False
    restored = False
    poller = None
    try:
        try:
            # The timeout-state observation inside the fixed refusal
            # boundary: its ordinary fault is one fixed content-free
            # refusal, never an ordinary escape.
            previous_timeout = stream.gettimeout()
            # Only the declared part of the owner's retained prefix
            # is consumed; its unconsumed suffix stays retained by
            # the input owner.
            taken = retained_prefix[:declared]
            remaining = declared - len(taken)
            chunks = []
            if taken:
                chunks.append(taken)
            chunk = None
            if remaining > 0:
                # One owned actual nonblocking state: the None state
                # is blocking mode, and the change is armed before it
                # can touch socket state, so an interruption or fault
                # during the setup still restores the owned original
                # state when possible.
                changed = True
                stream.settimeout(0.0)
                # The setup step may have consumed part of the
                # budget: the exact original end is checked after the
                # setup, before any readiness wait or transfer.
                _still_within(end)
                # The poll-backed readiness mechanism covers the
                # accepted connected socket across its supported
                # descriptor range, with one closed poller on every
                # path; an ordinary registration or poll fault is
                # one fixed content-free refusal.
                poller = selectors.PollSelector()
                poller.register(stream, select.POLLIN)
                while remaining > 0:
                    # An actual poll-backed readiness wait under the
                    # current remaining original end: no relative
                    # reset and no new read timer.
                    wait = end - time.monotonic()
                    if wait <= 0.0:
                        raise _EndCrossed()
                    events = poller.select(wait)
                    if not events:
                        raise _EndCrossed()
                    # The readiness wait may have consumed the
                    # remaining budget: the exact end is rechecked
                    # after the wait and before the finite
                    # nonblocking transfer.
                    _still_within(end)
                    try:
                        # One finite chunk under the existing ceiling
                        # and the remaining declared length: no
                        # declaration-sized read or preallocation.
                        chunk = stream.recv(
                            min(remaining, _READ_CHUNK, body_ceiling_bytes)
                        )
                    except BlockingIOError:
                        # A readiness race: that failed transfer is
                        # the one fixed content-free read-refused
                        # outcome, with no second transfer and the
                        # unread bytes still owned by the stream.
                        raise _ReadRefused()
                    except TimeoutError:
                        raise _EndCrossed()
                    except OSError:
                        raise _ReadRefused()
                    if not chunk:
                        raise _ShortRead()
                    chunks.append(chunk)
                    remaining -= len(chunk)
                    _still_within(end)
            body = b"".join(chunks)
            # The owner's existing deadline/timeout state is restored
            # once, when changed, before the result can escape, and
            # an ordinary restore failure is one fixed content-free
            # refusal.
            if changed:
                stream.settimeout(previous_timeout)
                restored = True
            return body
        except _EndCrossed:
            refusal = FixedBodyReadRefused(_DEADLINE_EXPIRED)
        except _ShortRead:
            refusal = FixedBodyReadRefused("short-read")
        except _ReadRefused:
            refusal = FixedBodyReadRefused("read-refused")
        except OSError:
            # An ordinary stream or cleanup failure anywhere in the
            # bounded read: one fixed content-free refusal.
            refusal = FixedBodyReadRefused("read-refused")
        # Raised after the handler exits: no caught cause or context
        # is retained, and no partially collected bytes escape.
        if refusal is not None:
            raise refusal
    finally:
        # The collected bytes and the observed stream state are
        # cleared from this frame on every path, and the owned
        # original state is restored once when changed on every path
        # not already restored above, keeping the cleanup under the
        # bounded refusal contract without masking an in-flight fixed
        # refusal or an identity-preserving interruption.
        chunks = None
        chunk = None
        taken = None
        events = None
        body = None
        retained_prefix = None
        if poller is not None:
            try:
                poller.close()
            except OSError:
                pass
        poller = None
        if changed and not restored:
            try:
                stream.settimeout(previous_timeout)
            except OSError:
                pass
        previous_timeout = None
        refusal = None


def read_fixed_online_body(
    stream, envelope, *, end, body_ceiling_bytes, retained_prefix=b""
):
    """Read exactly the declared bounded body under one exact end.

    The serving owner supplies the already accepted input stream, the
    existing admitted envelope and the exact bounded prefix its input
    owner already retains, the trusted configuration supplies the
    already selected byte ceiling, and the trusted caller supplies the
    original absolute monotonic end.  The admission runs the fixed
    phase order -- the re-admitted nominal envelope with its exact
    admitted method and route-consistent address and body fields, the
    accepted stream, the trusted ceiling, the exact finite end, the
    exact bounded retained prefix, the declared length against the
    ceiling before any read, and only then the bounded read in
    finite chunks -- and returns the exact declared bytes, or no body
    at all on the body-free routes.  The blocking read and the final
    handoff are bound by the same original end with no new read
    timer: one owned nonblocking state is established with
    restoration armed before it is changed, the end is checked after
    that setup, every transfer waits for poll-backed readiness under
    the current remaining original end and rechecks the end after the
    wait and before the finite nonblocking transfer, and a readiness
    race that fails the transfer is the fixed read-refused outcome,
    the owned original state
    is restored once when changed before the complete body can escape
    and the end is re-observed after that restore, the following bytes
    the input owner already retains are preserved, and the supplied
    retained prefix reference is cleared from this entry's frame on
    every path while the untouched parent-owned bytes stay with their
    owner.  Every ordinary failure is one fixed content-free cause
    with no partially usable bytes.  No body is parsed, no
    destination is accepted, no header is read and no downstream work
    is performed.
    """
    # The supplied retained prefix reference is cleared from this
    # entry's own frame on every path, including the body-free,
    # malformed, expired and above-cap outcomes, while the untouched
    # parent-owned bytes stay with their owner.
    result = None
    try:
        _admit_envelope(envelope)
        _admit_stream(stream)
        _admit_ceiling(body_ceiling_bytes)
        _admit_end(end)
        # The input owner's already retained prefix: the exact
        # bounded retained input, admitted before any read.
        _admit_retained_prefix(retained_prefix)
        # The body-free routes perform no body I/O at all: no read,
        # no timeout state change, no bytes.
        if envelope.route not in BODY_ROUTES:
            return None
        declared = envelope.body_length
        # The declared length and the trusted ceiling are checked
        # before any read.
        if declared > body_ceiling_bytes:
            raise FixedBodyReadRefused("body-length-exceeds-cap")
        result = _read_bounded_body(
            stream, declared, end, body_ceiling_bytes, retained_prefix
        )
        # The final handoff against the same original end,
        # re-observed after the bounded read's local restore: a
        # completion observed past that end releases no usable body.
        final_refusal = None
        try:
            _still_within(end)
        except _EndCrossed:
            final_refusal = FixedBodyReadRefused(_DEADLINE_EXPIRED)
        if final_refusal is not None:
            raise final_refusal
        return result
    finally:
        # The collected body reference and the supplied retained
        # prefix reference are cleared from this entry's own retained
        # frame on success and on every failure, without changing the
        # fixed content-free refusals or the identity propagation of
        # a non-Exception BaseException.
        result = None
        retained_prefix = None
