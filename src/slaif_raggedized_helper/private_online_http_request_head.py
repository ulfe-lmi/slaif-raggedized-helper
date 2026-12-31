"""Bounded private HTTP/1.1 request-head read from the serving
owner's accepted input stream under one fixed end (objective 014).

Reads exactly one bounded HTTP/1.1 request head -- the request
line, the field lines and the one empty CRLF terminator -- from the
serving owner's already accepted input stream (the accepted
connected socket of the normal serving entry, ARCH 16.1-16.4
transport boundary and 19.5 fixed deadline discipline, provenance
A/I) under one absolute caller-owned monotonic end pre-established
by the trusted caller, and supplies the already reviewed pure
envelope (``admit_http_envelope``) with a redacted private handoff
of the exact admitted request input form and the already buffered
suffix for the next owner (``handoff_accepted_request``).  The
trusted owner supplies the exact absolute monotonic end, the finite
head bound, the finite read bound and the trusted body ceiling, and
all of them are admitted before any I/O.

The approved HTTP-facing input form is strict and documented here:
the whole head is strict ASCII; the request line is exactly
``METHOD SP TARGET SP HTTP/1.1`` with single spaces and no other
whitespace; every field line is exactly ``NAME ": " VALUE`` where
the name is one bounded nonempty token over the
``!#$%&'*+-.^_`|~0-9A-Za-z`` character set and the value is
exactly one leading space plus a nonempty rest with no double
leading space, no trailing space or tab, no tab and no character
outside space or 0x21-0x7E; the head ends with exactly one empty
CRLF terminator and an interior blank line is malformed.  The
method, the origin-form target and the route-specific body framing
are not decided here: they are re-admitted by the envelope owner,
which keeps the existing route and fixed body-framing decisions,
and its fixed refusal is re-issued by this entry under the entry's
own fixed safe message.  The field names are compared
case-insensitively only for the head's own bounded decisions: a
``transfer-encoding`` field refuses (the unsupported transfer
framing), a ``connection`` or ``expect`` field refuses (the
unsupported continuation semantics), an ``authorization`` field
appears at most once (its admitted value is the exact ASCII bytes,
and its absence is forwarded as absent to the established later
policy admission on the protected routes), and every
``content-length`` occurrence is collected in order with its
multiplicity preserved for the envelope owner's route-specific body
framing decision.  Every other field is syntactically admitted and
otherwise ignored.

The bounded head read mirrors the reviewed fixed-body read: the
owner's existing deadline/timeout state is observed once inside the
fixed refusal boundary, one owned actual nonblocking state
(``socket.settimeout(0.0)``; the ``None`` state is blocking mode)
is established with restoration armed before it is changed, the
exact original end is checked after that setup, each transfer first
waits for poll-backed readiness under the current remaining
original end, the end is rechecked after the readiness wait, after
each finite read before classifying its bytes or EOF, and after
each finite nonblocking transfer, the finite head and read bounds
are admitted within the supported transport read length range
before any stream state change, and the configured finite head cap
is enforced before unbounded accumulation while every read requests
only the finite chunk under both configured bounds and the internal
transport chunk limit, the reviewed fixed-body reader's bounded
per-receive discipline.  A head of exactly the cap including the
terminator is admitted, and a terminated head beyond the cap is
oversized.  A
partial head at a definite end of stream, a head beyond the cap, a
readiness race that fails the nonblocking transfer, an ordinary
stream or cleanup failure, or a definite expiry leaves one small
fixed content-free ``HTTPRequestHeadRefused`` and releases no
field, no prefix and no usable head: no collected byte, no parsed
field, no authorization value and no original exception escapes or
is retained on the refusal or in its outward frame, and the
representation stays redacted.  The head bytes, the parsed form,
the authorization value, the envelope and the result are cleared
from this entry's own frame on every path, and the supplied byte
payload stays private, transient and redacted.

The accepted input keeps its ownership with the serving owner: the
stream is never closed, the owner's existing deadline/timeout state
is preserved (restored to its prior setting with one owned attempt
when changed, best effort even when the setup or the restoration
faults after touching the state, and a faulted restoration is never
retried), and a non-Exception BaseException
propagates by identity after that local cleanup.  The head phase
does not verify identities, does not read a declared body beyond
the head terminator, does not run a route and does not write a
response; the exact body prefix that follows the head terminator
stays with the input owner and is carried in the handoff as the
already buffered suffix.  The liveness, source, answer and search
routes stay in the already reviewed envelope owner.

Boundaries: this scope accepts no destination, performs no
dispatch, listener setup or direct connection, applies no
application authorization, performs no model work and makes no
extra read or retry; the existing envelope, body, typed and policy
owners stay byte-identical.  Synthetic tests only, over an actual
test-owned connected stream.  Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import math
import re
import select
import selectors
import socket
import time
from dataclasses import dataclass

from .private_online_http_envelope import (
    AdmittedHTTPEnvelope,
    HTTPEnvelopeRefused,
    admit_http_envelope,
    _TRANSPORT_READ_MAX,
)
from .private_online_operation_admission import _DEADLINE_EXPIRED
from .private_policy_request import _MAX_DEADLINE_MS

__all__ = [
    "HTTPRequestInput",
    "HTTPRequestHeadHandoff",
    "HTTPRequestHeadRefused",
    "HTTP_REQUEST_HEAD_REASONS",
    "read_online_http_request_head",
]

# The one fixed generic configured-input cause, the same convention
# as the reviewed fixed-end entries: a malformed or over-ceiling
# end never asserts a more specific cause.
_REFUSED = "refused"

# The fixed content-free cause vocabulary: the head's own causes,
# the definite expiry (the established deadline cause of the
# composed owners), the composed envelope owner's causes re-issued
# under this entry's fixed safe message, and the one fixed generic
# cause.  No collected head byte, parsed field or configured value
# ever names a cause.
HTTP_REQUEST_HEAD_REASONS = (
    "stream",
    "bound",
    _REFUSED,
    _DEADLINE_EXPIRED,
    "head-incomplete",
    "head-oversized",
    "request-line",
    "field-syntax",
    "transfer-framing",
    "continuation",
    "authorization",
    "read-refused",
    "body-ceiling",
    "unknown-method",
    "malformed-target",
    "unknown-route",
    "method-not-allowed",
    "body-framing-missing",
    "body-framing-ambiguous",
    "body-length-exceeds-cap",
    "unexpected-body",
)

# The one head terminator: the empty CRLF line that ends the head.
_HEAD_TERMINATOR = b"\r\n\r\n"

# One finite transport read chunk: the read loop never requests the
# configured-bound-sized remainder, so the largest admitted transport
# bounds still read in finite chunks under the existing head cap,
# with no bound-sized preallocation.
_READ_CHUNK = 65536

# The approved field-name token: the HTTP field-name character set,
# one bounded nonempty token.
_FIELD_NAME_RE = re.compile(r"[!#$%&'*+\-.^_`|~0-9A-Za-z]+")


class HTTPRequestHeadRefused(ValueError):
    """A content-free bounded refusal of the request-head read.

    The outward value is the fixed safe message; the stable cause is
    the fixed vocabulary in ``reason``.  A partial or expired head,
    a malformed head and a read refusal carry no collected byte, no
    parsed field, no authorization value, no stream detail and no
    original exception in their chain.
    """

    def __init__(self, reason):
        if reason not in HTTP_REQUEST_HEAD_REASONS:
            raise ValueError("http request head refused")
        super().__init__("http request head refused")
        self.reason = reason


class _EndCrossed(Exception):
    """Internal marker: a completion was observed past the one
    original end.  Never escapes the entry; it maps to the definite
    deadline refusal."""


class _HeadIncomplete(Exception):
    """Internal marker: a definite end of stream before the head
    terminator."""


class _HeadOversized(Exception):
    """Internal marker: the head reached the finite head cap without
    the terminator, or the terminated head exceeds the cap."""


class _ReadRefused(Exception):
    """Internal marker: the accepted stream refused a read."""


@dataclass(frozen=True, slots=True, repr=False)
class HTTPRequestInput:
    """The exact admitted request input form for the next owner: the
    observed method, the observed origin-form target and the
    observed fixed body-length declarations in order with their
    multiplicity preserved.  The representation is redacted: no
    supplied header value, target fragment or request data is ever
    rendered.
    """

    method: str
    target: str
    body_length_declarations: tuple

    def __repr__(self) -> str:
        return "HTTPRequestInput(<redacted>)"


@dataclass(frozen=True, slots=True, repr=False)
class HTTPRequestHeadHandoff:
    """The redacted private handoff of one admitted head for the
    next owner: the nominal admitted envelope, the exact admitted
    request input form, the admitted authorization value (or its
    absence), the exact buffered suffix that follows the head
    terminator and the same original end.  The representation is
    redacted: the authorization value, the buffered suffix and every
    request-data field are never rendered.
    """

    envelope: AdmittedHTTPEnvelope
    request_input: HTTPRequestInput
    authorization: bytes | None
    buffered_suffix: bytes
    end: float

    def __repr__(self) -> str:
        return "HTTPRequestHeadHandoff(<redacted>)"


def _admit_stream(stream):
    # The serving owner's already accepted input stream: the exact
    # accepted connected socket, nothing else.  One fixed
    # content-free cause.
    if type(stream) is not socket.socket:
        raise HTTPRequestHeadRefused("stream")


def _admit_bound(head_bound_bytes, read_bound_bytes):
    # The configured finite head cap and the finite read chunk:
    # exact ints within the supported transport read length range,
    # nothing else, admitted before any stream state change or
    # read.  One fixed content-free cause.
    if (
        type(head_bound_bytes) is not int
        or not 1 <= head_bound_bytes <= _TRANSPORT_READ_MAX
    ):
        raise HTTPRequestHeadRefused("bound")
    if (
        type(read_bound_bytes) is not int
        or not 1 <= read_bound_bytes <= _TRANSPORT_READ_MAX
    ):
        raise HTTPRequestHeadRefused("bound")


def _admit_ceiling(ceiling):
    # The already selected trusted transport byte ceiling: exact int
    # within the supported transport read length range.  One fixed
    # content-free cause.
    if type(ceiling) is not int or not 1 <= ceiling <= _TRANSPORT_READ_MAX:
        raise HTTPRequestHeadRefused("body-ceiling")


def _admit_end(end):
    # The trusted exact finite float end and the remaining
    # whole-request ceiling, admitted before any I/O: one fixed
    # generic refused cause for a malformed or over-ceiling end, and
    # the fixed definite expiry refusal before any I/O for an end
    # already at or past the current monotonic time, so the internal
    # end-crossed marker never leaves the bounded read itself.
    if type(end) is not float or not math.isfinite(end):
        raise HTTPRequestHeadRefused(_REFUSED)
    if end - time.monotonic() > _MAX_DEADLINE_MS / 1000.0:
        raise HTTPRequestHeadRefused(_REFUSED)
    if end - time.monotonic() <= 0.0:
        raise HTTPRequestHeadRefused(_DEADLINE_EXPIRED)


def _still_within(end):
    # A completion observed past the one original end releases no
    # usable head.
    if time.monotonic() >= end:
        raise _EndCrossed()


def _check_end(end):
    # The original end re-observed at an entry phase boundary: a
    # completion observed past the one original end is the one fixed
    # definite deadline refusal, constructed after the caught handler
    # exits so no caught marker is retained on the outward refusal.
    crossed = False
    try:
        _still_within(end)
    except _EndCrossed:
        crossed = True
    if crossed:
        raise HTTPRequestHeadRefused(_DEADLINE_EXPIRED)


def _read_head(stream, end, head_bound_bytes, read_bound_bytes):
    # One bounded head read: the request head up to and including
    # the one head terminator, in finite bounded chunks under the
    # one original end, or one fixed content-free refusal with no
    # usable head.  The owner's existing deadline/timeout state is
    # observed once inside the fixed refusal boundary; one owned
    # actual nonblocking state (the None state is blocking mode) is
    # established with restoration armed before it is changed, the
    # end is checked after the setup, and every transfer waits for
    # poll-backed readiness under the current remaining original
    # end, rechecking the end after the wait and before the finite
    # nonblocking transfer, so no new read timer is introduced, the
    # accepted connected socket works across its supported
    # descriptor range, and no transfer can be authorized beyond
    # the original end.  The configured finite head cap is enforced
    # before unbounded accumulation: a head of exactly the cap
    # including the terminator is admitted, and a terminated head
    # beyond the cap is oversized.  The owned original state is
    # restored with one owned attempt when changed, before the
    # result can escape (best effort even when the setup or the
    # restoration faults after touching the state, and a faulted
    # restoration is never retried), and the collected bytes and the
    # observed stream state are cleared from this frame on every
    # path.
    previous_timeout = None
    refusal = None
    changed = False
    restore_attempted = False
    poller = None
    buffer = []
    chunk = None
    data = None
    head = None
    suffix = None
    try:
        try:
            # The timeout-state observation inside the fixed refusal
            # boundary: its ordinary fault is one fixed content-free
            # refusal, never an ordinary escape.
            previous_timeout = stream.gettimeout()
            # One owned actual nonblocking state: the None state is
            # blocking mode, and the change is armed before it can
            # touch socket state, so an interruption or fault during
            # the setup still restores the owned original state when
            # possible.
            changed = True
            stream.settimeout(0.0)
            # The setup step may have consumed part of the budget:
            # the exact original end is checked after the setup,
            # before any readiness wait or transfer.
            _still_within(end)
            # The poll-backed readiness mechanism covers the
            # accepted connected socket across its supported
            # descriptor range, with one closed poller on every
            # path; an ordinary registration or poll fault is one
            # fixed content-free refusal.
            poller = selectors.PollSelector()
            poller.register(stream, select.POLLIN)
            while True:
                # An actual poll-backed readiness wait under the
                # current remaining original end: no relative reset
                # and no new read timer.
                wait = end - time.monotonic()
                if wait <= 0.0:
                    raise _EndCrossed()
                events = poller.select(wait)
                if not events:
                    raise _EndCrossed()
                # The readiness wait may have consumed the remaining
                # budget: the exact end is rechecked after the wait
                # and before the finite nonblocking transfer.
                _still_within(end)
                try:
                    # One finite chunk under both configured
                    # bounds and the internal transport chunk
                    # limit: no bound-sized or unbounded read or
                    # preallocation.
                    chunk = stream.recv(
                        min(read_bound_bytes, head_bound_bytes, _READ_CHUNK)
                    )
                except BlockingIOError:
                    # A readiness race: that failed transfer is the
                    # one fixed content-free read-refused outcome,
                    # with no second transfer and the unread bytes
                    # still owned by the stream.
                    raise _ReadRefused()
                except TimeoutError:
                    raise _EndCrossed()
                except OSError:
                    raise _ReadRefused()
                # The finite read may have completed at the original
                # end: the exact end is re-observed after the read
                # and before classifying its bytes or EOF, so a real
                # EOF observed at the end is the definite deadline
                # refusal, not the incomplete-head cause.
                _still_within(end)
                if not chunk:
                    raise _HeadIncomplete()
                buffer.append(chunk)
                data = b"".join(buffer)
                index = data.find(_HEAD_TERMINATOR)
                if index >= 0:
                    head = data[: index + 4]
                    # The configured finite head cap, inclusive: a
                    # head of exactly the cap including the
                    # terminator is admitted, and a terminated head
                    # beyond the cap is oversized.
                    if len(head) > head_bound_bytes:
                        raise _HeadOversized()
                    suffix = data[index + 4 :]
                    # The owner's existing deadline/timeout state is
                    # restored once, when changed, before the result
                    # can escape: one owned restoration attempt,
                    # armed before it can touch the state, so a
                    # scoped fault after the state is touched is not
                    # retried, and an ordinary restore failure is one
                    # fixed content-free refusal.
                    if changed:
                        restore_attempted = True
                        stream.settimeout(previous_timeout)
                    return head, suffix
                # The cap is enforced before unbounded accumulation:
                # at the cap without the terminator the completed
                # head can only grow past it.
                if len(data) >= head_bound_bytes:
                    raise _HeadOversized()
                _still_within(end)
        except _EndCrossed:
            refusal = HTTPRequestHeadRefused(_DEADLINE_EXPIRED)
        except _HeadIncomplete:
            refusal = HTTPRequestHeadRefused("head-incomplete")
        except _HeadOversized:
            refusal = HTTPRequestHeadRefused("head-oversized")
        except _ReadRefused:
            refusal = HTTPRequestHeadRefused("read-refused")
        except OSError:
            # An ordinary stream or cleanup failure anywhere in the
            # bounded read: one fixed content-free refusal.
            refusal = HTTPRequestHeadRefused("read-refused")
        # Raised after the handler exits: no caught cause or context
        # is retained, and no partially collected head escapes.
        if refusal is not None:
            raise refusal
    finally:
        # The collected bytes and the observed stream state are
        # cleared from this frame on every path, and the owned
        # original state is restored once when changed on every path
        # not already restored above, keeping the cleanup under the
        # bounded refusal contract without masking an in-flight fixed
        # refusal or an identity-preserving interruption.
        buffer = None
        chunk = None
        data = None
        head = None
        suffix = None
        events = None
        if poller is not None:
            try:
                poller.close()
            except OSError:
                pass
        poller = None
        if changed and not restore_attempted:
            try:
                stream.settimeout(previous_timeout)
            except OSError:
                pass
        previous_timeout = None
        refusal = None


def _admit_field_value(value):
    # The approved field value: exactly one leading space plus a
    # nonempty rest with no double leading space, no trailing space
    # or tab, no tab and every character a space or 0x21-0x7E.
    if len(value) < 2 or value[0] != " ":
        return False
    rest = value[1:]
    if not rest or rest[0] == " " or rest[-1] in " \t":
        return False
    for ch in rest:
        code = ord(ch)
        if code != 32 and not 33 <= code <= 126:
            return False
    return True


def _parse_head(head):
    # The pure strict HTTP/1.1 head parse: the approved input form,
    # the head's own bounded decisions and the observations the
    # envelope owner re-admits.  One fixed content-free cause per
    # malformed shape, and the parsed form is cleared from this
    # frame on every path.
    decoded = lines = parts = field = None
    name = value = method = target = None
    declarations = []
    authorization = None
    undecodable = False
    try:
        try:
            decoded = head.decode("ascii", "strict")
        except UnicodeDecodeError:
            undecodable = True
        # Constructed after the caught handler exits: no original
        # exception is retained on the outward refusal.
        if undecodable:
            raise HTTPRequestHeadRefused("field-syntax")
        lines = decoded.split("\r\n")
        # The one empty CRLF terminator: the last two split elements
        # are exactly the two empty pieces of the terminator pair.
        if len(lines) < 3 or lines[-1] != "" or lines[-2] != "":
            raise HTTPRequestHeadRefused("field-syntax")
        parts = lines[0].split(" ")
        if len(parts) != 3 or not all(parts) or parts[2] != "HTTP/1.1":
            raise HTTPRequestHeadRefused("request-line")
        method, target = parts[0], parts[1]
        for field in lines[1:-2]:
            name, sep, value = field.partition(":")
            if sep != ":" or _FIELD_NAME_RE.fullmatch(name) is None:
                raise HTTPRequestHeadRefused("field-syntax")
            if not _admit_field_value(value):
                raise HTTPRequestHeadRefused("field-syntax")
            # The field names are compared case-insensitively only
            # for the head's own bounded decisions.
            lowered = name.lower()
            if lowered == "transfer-encoding":
                raise HTTPRequestHeadRefused("transfer-framing")
            if lowered in ("connection", "expect"):
                raise HTTPRequestHeadRefused("continuation")
            if lowered == "authorization":
                if authorization is not None:
                    raise HTTPRequestHeadRefused("authorization")
                # The admitted value is the exact ASCII bytes of the
                # value rest: the one leading space is field syntax,
                # not part of the value.
                authorization = value[1:].encode("ascii")
            elif lowered == "content-length":
                # Every occurrence in order: the multiplicity is
                # preserved for the envelope owner's route-specific
                # body framing decision, and the declaration is the
                # observed value rest, the one leading space being
                # field syntax, not part of the declaration.
                declarations.append(value[1:])
        return method, target, tuple(declarations), authorization
    finally:
        head = None
        undecodable = False
        decoded = None
        lines = None
        parts = None
        field = None
        name = None
        value = None
        method = None
        target = None
        declarations = None
        authorization = None


def read_online_http_request_head(
    stream, *, end, head_bound_bytes, read_bound_bytes, body_ceiling_bytes
):
    """Read one bounded HTTP/1.1 request head under one exact end.

    The serving owner supplies the already accepted input stream,
    the trusted configuration supplies the finite head bound, the
    finite read bound and the already selected byte ceiling, and the
    trusted caller supplies the original absolute monotonic end.
    The admission runs the fixed phase order -- the accepted
    stream, the finite head and read bounds, the trusted ceiling,
    the exact finite end, and only then the bounded head read in
    finite bounded chunks -- and returns the nominal admitted
    envelope with the redacted private handoff of the exact
    admitted request input form and the already buffered suffix for
    the next owner.  The method, the origin-form target and the
    observed fixed body-length declarations with their multiplicity
    preserved are re-admitted by the envelope owner, whose fixed
    refusal is re-issued under this entry's own fixed safe message,
    and the head phase does not verify identities, does not read a
    declared body beyond the head terminator, does not run a route
    and does not write a response.  The blocking read and the final
    handoff are bound by the same original end with no new read
    timer: one owned nonblocking state is established with
    restoration armed before it is changed, the end is checked after
    that setup, every transfer waits for poll-backed readiness under
    the current remaining original end and rechecks the end after
    the wait, after each finite read before classifying its bytes or
    EOF, and before the finite nonblocking transfer, the configured
    finite head cap is enforced before unbounded accumulation, the
    owned original state is restored to its prior setting with one
    owned attempt when changed before the complete head can escape,
    and the end is re-observed at each phase boundary and before the
    usable result is released, and the supplied byte
    payload stays private, transient and redacted.  Every ordinary
    failure is one fixed content-free cause with no field, no
    prefix and no usable head released.  The stream is never
    closed, and a non-Exception BaseException propagates by
    identity after the local cleanup.
    """
    # The head bytes, the parsed form, the authorization value, the
    # envelope and the result are cleared from this entry's own
    # retained frame on success and on every failure, without
    # changing the fixed content-free refusals or the identity
    # propagation of a non-Exception BaseException.
    result = None
    head = suffix = None
    method = target = None
    declarations = authorization = None
    envelope = None
    try:
        _admit_stream(stream)
        _admit_bound(head_bound_bytes, read_bound_bytes)
        _admit_ceiling(body_ceiling_bytes)
        _admit_end(end)
        head, suffix = _read_head(
            stream, end, head_bound_bytes, read_bound_bytes
        )
        # A completion observed past the one original end releases
        # no usable head.
        _check_end(end)
        method, target, declarations, authorization = _parse_head(head)
        envelope_refusal = None
        try:
            envelope = admit_http_envelope(
                method,
                target,
                body_length_declarations=declarations,
                body_ceiling_bytes=body_ceiling_bytes,
            )
        except HTTPEnvelopeRefused as refused:
            # The composed envelope owner's fixed content-free cause
            # re-issued after the caught handler exits under this
            # entry's own fixed safe message; no original exception
            # is retained on the outward refusal.
            envelope_refusal = refused.reason
        if envelope_refusal is not None:
            raise HTTPRequestHeadRefused(envelope_refusal)
        _check_end(end)
        result = HTTPRequestHeadHandoff(
            envelope=envelope,
            request_input=HTTPRequestInput(
                method=method,
                target=target,
                body_length_declarations=declarations,
            ),
            authorization=authorization,
            buffered_suffix=suffix,
            end=end,
        )
        # The final original-end check before the usable result is
        # released: a completion observed past that end releases no
        # usable handoff.
        _check_end(end)
        return result
    finally:
        result = None
        head = None
        suffix = None
        method = None
        target = None
        declarations = None
        authorization = None
        envelope = None
        envelope_refusal = None
