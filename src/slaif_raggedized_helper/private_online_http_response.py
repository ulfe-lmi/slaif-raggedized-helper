"""Bounded outward staging of the Architecture 16.1 and 16.4 HTTP
response head and body (objective 014).

One private bounded handoff between the reviewed response owners and
the later transport owner: it consumes one owned finite HTTP status,
one of the two owned content kinds, the already produced complete
response body and the trusted exact finite float request end, and
stages the one finite outward response - the exact head bytes and
the complete body value - or one fixed content-free refusal.  The
head is the exact HTTP/1.1 status line with the standard phrase of
the owned status, the Content-Type of the owned content kind, the
exact Content-Length in bytes of the complete body and the fixed
Connection: close policy line; the staged body is the supplied
complete body value itself, passed by identity for a document byte
value, so the byte count - not any character count - is the
declared length of a multibyte body.

The two owned content kinds keep their exact stage contract: the
minimal status-endpoint text/plain body is one of the canonical
bounded status tokens produced by the reviewed serving status
owner, and the JSON document body is the already produced complete
byte value of a reviewed response wire, staged without re-parsing.
The status-to-body combination is admitted by the exact owned pair:
liveness 200 keeps the alive token, readiness keeps ready on 200 and
the explicit stable 503 unavailable token, and every owned refusal
wire status keeps its JSON document, so the explicit 503 carries
only the exact owned profile-unavailable JSON document and every
other foreign combination is refused.

The separate private page PNG stage is documented by ``stage_page_png``.

Safety structure:

1. the trusted configured body cap is an ``int`` of at least one,
   received explicitly, and it is the first admission, before any
   status, kind, end or body work;
2. the status is an exact ``int`` of the finite owned set: the
   reviewed refusal wire statuses plus the one explicit 200 success
   and the one explicit 503 availability status, checked by exact
   type before equality, so a boolean, float, string or sequence is
   a foreign status;
3. the content kind is an exact ``str`` of the two owned kinds,
   checked by exact type before equality;
4. the trusted request end is admitted exactly as the reviewed
   fixed body read owner admits it: an exact finite float, not
   beyond the accepted whole-request deadline cap, and not already
   at or past the current monotonic time;
5. the body is admitted per kind: the minimal status body is one of
   the canonical bounded status tokens with exact strict UTF-8
   encoding, the JSON body is a non-empty exact ``bytes`` value, and
   the status-to-body combination is the exact owned pair, so a
   foreign token, an empty document or a foreign kind-and-status
   pair is refused; the 503 JSON body is the exact owned
   profile-unavailable document, verified as the exact owned
   document bytes;
6. the complete body's exact byte length is checked against the
   configured cap after admission, before any head is built;
7. the one final clock observation after the complete staged value
   is constructed and immediately before release crossing the same
   original end withholds the staged value: the definite expiry
   against the one original end is the fixed deadline refusal,
   mirroring the reviewed body read owner's completion check.

Every failure is one fixed content-free typed refusal: a foreign
status, content kind, body, combination, end or cap never releases
head or body bytes, and no input value, supplied text, key, path,
hash or lower-level exception context escapes.  The staging
performs no socket write, model work, header parsing, source read,
policy read or listener operation, and it mutates no returned
evidence; dispatch, delivery and normal socket cleanup remain
separate owners.  All synthetic and offline; no representative
measurement, deployed service, GPU, precision or installed-service
qualification is established.
Baseline NOT_RUN. DHA NONE.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass

from . import private_online_refusal_wire as wire
from . import private_online_serving_status as ss
from .private_online_operation_admission import _DEADLINE_EXPIRED
from .private_policy_request import _MAX_DEADLINE_MS

__all__ = (
    "CONTENT_JSON",
    "CONTENT_STATUS",
    "HTTPResponseStaged",
    "HTTPResponseStagingRefused",
    "KIND_REFUSED",
    "KIND_STAGED",
    "OWNED_CONTENT_KINDS",
    "OWNED_RESPONSE_STATUSES",
    "RESPONSE_STAGING_REASONS",
    "stage_http_response",
    "stage_page_png",
)

KIND_STAGED = "STAGED"
KIND_REFUSED = "REFUSED"

# The two owned content kinds: the JSON document of a reviewed
# response wire and the minimal status-endpoint body.
CONTENT_JSON = "application/json"
CONTENT_STATUS = "text/plain"
OWNED_CONTENT_KINDS = frozenset({CONTENT_JSON, CONTENT_STATUS})

_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

_STATUS_OK = 200
_STATUS_SERVICE_UNAVAILABLE = 503

# The finite owned response statuses: the reviewed refusal wire
# statuses plus the one explicit success and the one explicit
# availability status.
OWNED_RESPONSE_STATUSES = frozenset(
    wire.WIRE_STATUSES | {_STATUS_OK, _STATUS_SERVICE_UNAVAILABLE})

# The standard HTTP/1.1 reason phrase for every owned status; the
# exact head bytes are built only from this owned vocabulary.
_STATUS_PHRASES = {
    200: "OK",
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    413: "Request Entity Too Large",
    422: "Unprocessable Entity",
    429: "Too Many Requests",
    500: "Internal Server Error",
    502: "Bad Gateway",
    503: "Service Unavailable",
    504: "Gateway Timeout",
}

# The canonical bounded status tokens the reviewed serving status
# owner already exposes; the minimal status body is one of them.
_MINIMAL_STATUS_TOKENS = frozenset(
    {ss.LIVENESS_ALIVE, ss.READINESS_READY, ss.READINESS_UNAVAILABLE})

# The fixed content-free refusal vocabulary: no source content,
# input value, supplied text or path can supply a diagnostic.
REASON_STATUS = "status refused"
REASON_KIND = "content kind refused"
REASON_BODY = "body refused"
REASON_CAP = "body cap refused"
REASON_COMBINATION = "combination refused"
REASON_END = "end refused"

RESPONSE_STAGING_REASONS = (
    REASON_STATUS,
    REASON_KIND,
    REASON_BODY,
    REASON_CAP,
    REASON_COMBINATION,
    REASON_END,
    _DEADLINE_EXPIRED,
)


@dataclass(frozen=True, slots=True)
class HTTPResponseStaged:
    """One staged finite outward response: the exact head bytes and
    the complete body value, passed by identity."""

    kind: str
    status: int
    head: bytes
    body: bytes


@dataclass(frozen=True, slots=True)
class HTTPResponseStagingRefused:
    """The fixed content-free refusal: no staged head or body bytes
    and no input value, supplied text or lower-level exception."""

    kind: str
    reason: str


def _refused(reason):
    return HTTPResponseStagingRefused(KIND_REFUSED, reason)


def _admit_end(end):
    # The trusted exact finite float end and the remaining
    # whole-request ceiling, admitted before any staging: one fixed
    # generic refused cause for a malformed or over-ceiling end, and
    # the fixed definite expiry for an end already at or past the
    # current monotonic time, mirroring the reviewed body read
    # owner's end admission.
    if type(end) is not float or not math.isfinite(end):
        return REASON_END
    if end - time.monotonic() > _MAX_DEADLINE_MS / 1000.0:
        return REASON_END
    if end - time.monotonic() <= 0.0:
        return _DEADLINE_EXPIRED
    return None


def _body_bytes(status, content_kind, body):
    # The complete body as exact bytes, or one fixed refusal reason:
    # the minimal status body is one of the canonical bounded status
    # tokens in exact strict UTF-8, the JSON body is a non-empty
    # exact bytes value, and the status-to-body combination is the
    # exact owned pair; the 503 JSON body is the exact owned
    # profile-unavailable document.
    if content_kind == CONTENT_STATUS:
        if type(body) is not str or body not in _MINIMAL_STATUS_TOKENS:
            return None, REASON_BODY
        try:
            body_bytes = body.encode("utf-8", errors="strict")
        except UnicodeEncodeError:
            return None, REASON_BODY
        if status == _STATUS_SERVICE_UNAVAILABLE:
            if body != ss.READINESS_UNAVAILABLE:
                return None, REASON_COMBINATION
        elif status == _STATUS_OK:
            if body not in (ss.LIVENESS_ALIVE, ss.READINESS_READY):
                return None, REASON_COMBINATION
        else:
            return None, REASON_COMBINATION
        return body_bytes, None
    if type(body) is not bytes or not body:
        return None, REASON_BODY
    if status == _STATUS_SERVICE_UNAVAILABLE:
        # The one newly owned application refusal: the complete
        # bounded profile-unavailable document, verified as the
        # exact owned document bytes, so every other 503 JSON
        # combination stays refused.
        if not wire.verify_profile_unavailable_document(body):
            return None, REASON_COMBINATION
    return body, None


def _head(status, content_kind, length):
    # The exact finite head bytes: the HTTP/1.1 status line with the
    # standard phrase of the owned status, the owned content kind,
    # the exact byte length of the complete body and the fixed
    # Connection: close policy line.
    phrase = _STATUS_PHRASES[status]
    text = (f"HTTP/1.1 {status} {phrase}\r\n"
            f"Content-Type: {content_kind}\r\n"
            f"Content-Length: {length}\r\n"
            f"Connection: close\r\n"
            f"\r\n")
    return text.encode("utf-8", errors="strict")


def stage_http_response(status, content_kind, body, *, end, body_cap_bytes):
    """Stage the finite outward HTTP response head and complete body
    within the trusted configured body cap, or return the one fixed
    content-free refusal with no staged bytes.

    ``status`` is the owned finite HTTP status, ``content_kind`` one
    of the two owned content kinds, ``body`` the already produced
    complete response body (the minimal status token or the complete
    document bytes), ``end`` the trusted exact finite float request
    end and ``body_cap_bytes`` the trusted configured body cap, both
    received explicitly.  Returns the staged
    :class:`HTTPResponseStaged` - the exact head bytes with the
    fixed Connection: close policy line, and the complete body
    value passed by identity, the byte count of a multibyte body,
    within the cap and before the original end - or the fixed
    :class:`HTTPResponseStagingRefused` for a foreign status,
    content kind, body, combination, end or cap, or a final clock
    observation after construction and immediately before release
    crossing the same original end, all before any response bytes
    are released.
    """
    if type(body_cap_bytes) is not int or body_cap_bytes < 1:
        return _refused(REASON_CAP)
    if type(status) is not int or status not in OWNED_RESPONSE_STATUSES:
        return _refused(REASON_STATUS)
    if (type(content_kind) is not str
            or content_kind not in OWNED_CONTENT_KINDS):
        return _refused(REASON_KIND)
    end_refusal = _admit_end(end)
    if end_refusal is not None:
        return _refused(end_refusal)
    body_bytes, refusal = _body_bytes(status, content_kind, body)
    if refusal is not None:
        return _refused(refusal)
    if len(body_bytes) > body_cap_bytes:
        return _refused(REASON_CAP)
    head = _head(status, content_kind, len(body_bytes))
    staged = HTTPResponseStaged(KIND_STAGED, status, head, body_bytes)
    # The one final clock observation after the complete staged
    # value is constructed, immediately before release, crossing the
    # same original end withholds the staged value.
    if time.monotonic() >= end:
        return _refused(_DEADLINE_EXPIRED)
    return staged


def _page_png_head(length):
    return (b"HTTP/1.1 200 OK\r\n"
            b"Content-Type: image/png\r\n"
            + f"Content-Length: {length}\r\n".encode("ascii")
            + b"Cache-Control: private, no-store\r\n"
            b"X-Content-Type-Options: nosniff\r\n"
            b"Connection: close\r\n\r\n")


def stage_page_png(png, *, end, body_cap_bytes):
    """Stage an already authorized, trusted full PNG as a private HTTP response.

    The caller owns admission and PNG validity. The signature is a shape
    guard. The complete exact bytes are retained by identity within the
    positive integer byte cap. Pass the same original monotonic end to
    delivery. Expiry before admission or at final handoff returns a
    content-free refusal.
    """
    if type(body_cap_bytes) is not int or body_cap_bytes < 1:
        return _refused(REASON_CAP)
    end_refusal = _admit_end(end)
    if end_refusal is not None:
        return _refused(end_refusal)
    if type(png) is not bytes or not png:
        return _refused(REASON_BODY)
    if len(png) > body_cap_bytes:
        return _refused(REASON_CAP)
    if not png.startswith(_PNG_SIGNATURE):
        return _refused(REASON_BODY)
    staged = HTTPResponseStaged(
        KIND_STAGED, _STATUS_OK, _page_png_head(len(png)), png)
    if time.monotonic() >= end:
        return _refused(_DEADLINE_EXPIRED)
    return staged
