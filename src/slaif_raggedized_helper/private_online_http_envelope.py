"""Pure private HTTP envelope admission for the future normal serving
entry (objective 014).

Resolves the exact request method and bounded origin-form target to
one canonical route kind (health, readiness, search, answer, revision,
retained span or image, ARCH 16.1) before body parsing or any
downstream work.  The trusted transport supplies the exact method,
the bounded target and the observed fixed body-length declarations,
and the trusted transport configuration supplies the byte ceiling,
itself representable as a transport read length; this admission maps
them to one small frozen redacted envelope.
The retained-span shape is exactly the path the server-owned
citation path already emits (``citation_registry.source_path``):
the canonical revision identity (``sha256:`` plus 64 lowercase hex
characters) and the derived span identity (64 lowercase hex
characters) are preserved verbatim, so the later bounded
source-address read receives the exact original pair.  The path
shape grants no source or image authority: resource availability,
real authentication and source existence stay with the enclosing
route owner, and no root path, arbitrary selector, supplied_bytes,
policy, reader or dispatch is accepted here.

For the search and answer admission the envelope carries exactly one
explicit bounded fixed body length from the header declarations,
checked before any body read: the declaration count and the decimal
width are bounded before any inspection or conversion, the
width-bounded value is then compared safely against the trusted
ceiling, and the declaration stays a bounded length, never the body;
the downstream owner reads the exact declared length and passes the
bytes to the existing strict JSON body admission
(``admit_online_request_body``) under the same trusted ceiling.
The body-free routes admit with no body expectation, and a declared
nonempty body on one is a fixed content-free refusal.  Unknown or
invalid targets and unsupported methods have a finite content-free
result: every ordinary failure is one small bounded
``HTTPEnvelopeRefused`` with one fixed cause, and the refusal value
and representation carry no supplied header value, target fragment
or request data.  The trusted serving owner supplies the server
request ID and deadline separately: they are not envelope inputs,
and the admitted envelope carries neither.

This slice performs no body read, no application authorization, no
model dispatch, no readiness probing and no listener setup; the
existing request-owner shapes and finite wire refusals stay
byte-identical for the next composition.  Synthetic tests only.
Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import re
import sys
import types
from dataclasses import dataclass
from enum import Enum

__all__ = [
    "HTTPRouteKind",
    "AdmittedHTTPEnvelope",
    "HTTPEnvelopeRefused",
    "ENVELOPE_REFUSAL_REASONS",
    "KNOWN_METHODS",
    "ROUTE_METHODS",
    "BODY_ROUTES",
    "MAX_TARGET_LENGTH",
    "admit_http_envelope",
]


class HTTPRouteKind(str, Enum):
    """The canonical serving route kinds of ARCH 16.1.  The kind is
    established only by the exact admitted method and target shape;
    it is never a caller-supplied free string and it grants no
    source or image authority."""

    HEALTH = "health"
    READINESS = "readiness"
    SEARCH = "search"
    ANSWER = "answer"
    REVISION = "revision"
    RETAINED_SPAN = "retained-span"
    IMAGE = "image"


# The bounded origin-form target length: the exact canonical
# retained-span path (a 71- and a 64-character identity) sits well
# inside it, and the image identity segment is bounded by its own
# fixed shape below.
MAX_TARGET_LENGTH = 256

# The finite known transport methods: exact case-sensitive tokens.
KNOWN_METHODS = frozenset({"GET", "POST"})

# The one allowed method per canonical route kind (ARCH 16.1): a
# read-only owner mapping; a request can observe it, never replace
# it.
ROUTE_METHODS = types.MappingProxyType(
    {
        HTTPRouteKind.HEALTH: "GET",
        HTTPRouteKind.READINESS: "GET",
        HTTPRouteKind.SEARCH: "POST",
        HTTPRouteKind.ANSWER: "POST",
        HTTPRouteKind.REVISION: "GET",
        HTTPRouteKind.RETAINED_SPAN: "GET",
        HTTPRouteKind.IMAGE: "GET",
    }
)

# The route kinds whose admission carries one explicit fixed body
# length; every other kind admits with no body expectation.
BODY_ROUTES = frozenset({HTTPRouteKind.SEARCH, HTTPRouteKind.ANSWER})

# The fixed content-free cause vocabulary.  No supplied header
# value, target fragment, method or request data ever names a
# cause.
ENVELOPE_REFUSAL_REASONS = (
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

# The canonical source-admission identities, the same convention the
# citation registry and the source-address owner enforce: the
# revision is ``sha256:`` plus 64 lowercase hex characters, the
# derived span is 64 lowercase hex characters and the image identity
# is one bounded path-safe segment.
_CANONICAL_REVISION_RE = re.compile(r"sha256:[0-9a-f]{64}")
_SPAN_ID_RE = re.compile(r"[0-9a-f]{64}")
_IMAGE_ID_RE = re.compile(r"[A-Za-z0-9._~-]{1,128}")

# The supported transport read length: the platform signed integer
# maximum, the inclusive upper bound of the trusted configured
# ceiling.  The one explicit bounded fixed body length is a strict
# nonempty digit string, exactly as the transport declares it, with
# the accepted decimal width derived from that bound and enforced
# before the declaration is scanned or converted: a wider decimal is
# not a bounded transport length and never enters the scan or the
# integer conversion, and a value above the platform maximum exceeds
# every admitted ceiling.
_LENGTH_DECLARATION_RE = re.compile(r"[0-9]+")
_TRANSPORT_READ_MAX = sys.maxsize
_MAX_DECLARED_DIGITS = len(str(_TRANSPORT_READ_MAX))


class HTTPEnvelopeRefused(ValueError):
    """A content-free bounded refusal of the HTTP envelope admission.

    The outward value is the fixed safe message; the stable cause is
    the fixed vocabulary in ``reason``.  No supplied header value,
    target fragment, method, caller label or request data leaves the
    refusal, and it carries no original exception in its chain.
    """

    def __init__(self, reason):
        if reason not in ENVELOPE_REFUSAL_REASONS:
            raise ValueError("http envelope refused")
        super().__init__("http envelope refused")
        self.reason = reason


@dataclass(frozen=True, slots=True, repr=False)
class AdmittedHTTPEnvelope:
    """Bounded redacted success return: the canonical route kind,
    the exact admitted method, the exact bounded identifiers the
    target shape established (the retained-span pair preserved
    verbatim from the server-owned citation path) and the declared
    fixed body length of the search and answer admission, or no body
    expectation on the body-free routes.  The server request ID and
    deadline are supplied separately by the trusted serving owner
    and stay out of the envelope.  The representation is redacted:
    no supplied header value, target fragment or request data is
    ever rendered.
    """

    route: HTTPRouteKind
    method: str
    revision_id: str | None
    span_id: str | None
    image_id: str | None
    body_length: int | None

    def __repr__(self) -> str:
        return "AdmittedHTTPEnvelope(<redacted>)"


def _admit_ceiling(ceiling):
    # The trusted transport byte ceiling: exact int within the
    # supported transport read length range -- at least one byte and
    # no more than the platform read maximum, inclusive.  One fixed
    # content-free cause.
    if type(ceiling) is not int or not 1 <= ceiling <= _TRANSPORT_READ_MAX:
        raise HTTPEnvelopeRefused("body-ceiling")


def _admit_method(method):
    # The exact case-sensitive known transport method.  One fixed
    # content-free cause.
    if type(method) is not str or method not in KNOWN_METHODS:
        raise HTTPEnvelopeRefused("unknown-method")


def _admit_target_shape(target):
    # The bounded origin-form path: one exact str within the fixed
    # length bound, strictly UTF-8, one leading slash only, no
    # trailing slash, no query, fragment, escape, backslash or
    # space characters, and no noncanonical dot segment.  The
    # literal server-produced citation path stays admitted.  One
    # fixed content-free cause; the refusal is emitted after the
    # handler exits, retaining no decoding exception.
    if type(target) is not str or not 1 <= len(target) <= MAX_TARGET_LENGTH:
        raise HTTPEnvelopeRefused("malformed-target")
    encodable = True
    try:
        target.encode("utf-8", "strict")
    except UnicodeEncodeError:
        encodable = False
    if not encodable:
        # Emitted after the handler exits: no original exception is
        # retained.
        raise HTTPEnvelopeRefused("malformed-target")
    if (
        not target.startswith("/")
        or target.startswith("//")
        or target.endswith("/")
    ):
        raise HTTPEnvelopeRefused("malformed-target")
    for forbidden in ("?", "#", "%", "\\", " "):
        if forbidden in target:
            raise HTTPEnvelopeRefused("malformed-target")
    if not all(ch.isascii() and ch.isprintable() for ch in target):
        raise HTTPEnvelopeRefused("malformed-target")
    segments = target.split("/")
    if "." in segments or ".." in segments:
        raise HTTPEnvelopeRefused("malformed-target")
    return segments


def _resolve_route(segments):
    # The exact canonical route shapes (ARCH 16.1).  The revision
    # and span identities must already match the canonical
    # source-admission shapes: the path shape admits the shape, and
    # grants no resource authority.
    if segments == ["", "healthz"]:
        return HTTPRouteKind.HEALTH, None, None, None
    if segments == ["", "readyz"]:
        return HTTPRouteKind.READINESS, None, None, None
    if segments == ["", "v1", "search"]:
        return HTTPRouteKind.SEARCH, None, None, None
    if segments == ["", "v1", "answer"]:
        return HTTPRouteKind.ANSWER, None, None, None
    if (
        len(segments) == 4
        and segments[1:3] == ["v1", "sources"]
        and _CANONICAL_REVISION_RE.fullmatch(segments[3]) is not None
    ):
        return HTTPRouteKind.REVISION, segments[3], None, None
    if (
        len(segments) == 6
        and segments[1:3] == ["v1", "sources"]
        and _CANONICAL_REVISION_RE.fullmatch(segments[3]) is not None
        and segments[4] == "spans"
        and _SPAN_ID_RE.fullmatch(segments[5]) is not None
    ):
        return HTTPRouteKind.RETAINED_SPAN, segments[3], segments[5], None
    if (
        len(segments) == 4
        and segments[1:3] == ["v1", "images"]
        and _IMAGE_ID_RE.fullmatch(segments[3]) is not None
    ):
        return HTTPRouteKind.IMAGE, None, None, segments[3]
    raise HTTPEnvelopeRefused("unknown-route")


def _admit_body_framing(route, declarations, ceiling):
    # The declared fixed body length, checked before any body read.
    # The search and answer admission carries exactly one explicit
    # bounded declaration within the trusted ceiling; every other
    # kind admits with no body expectation, and a declared nonempty
    # body on one refuses.
    if type(declarations) is not tuple:
        if route in BODY_ROUTES:
            raise HTTPEnvelopeRefused("body-framing-ambiguous")
        raise HTTPEnvelopeRefused("unexpected-body")
    if route in BODY_ROUTES:
        # The declaration cardinality is determined before the
        # observation tuple is walked.
        if len(declarations) == 0:
            raise HTTPEnvelopeRefused("body-framing-missing")
        if len(declarations) != 1:
            raise HTTPEnvelopeRefused("body-framing-ambiguous")
        declaration = declarations[0]
        if type(declaration) is not str:
            raise HTTPEnvelopeRefused("body-framing-ambiguous")
        # The supported decimal width is enforced before the
        # declaration is scanned: an overwide decimal is not a
        # bounded transport length and never enters the scan or the
        # integer conversion.
        if len(declaration) > _MAX_DECLARED_DIGITS:
            raise HTTPEnvelopeRefused("body-framing-ambiguous")
        if _LENGTH_DECLARATION_RE.fullmatch(declaration) is None:
            raise HTTPEnvelopeRefused("body-framing-ambiguous")
        # The width-bounded conversion is exact and safe, and the
        # comparison against the trusted ceiling is definite.
        declared = int(declaration)
        if declared > ceiling:
            raise HTTPEnvelopeRefused("body-length-exceeds-cap")
        return declared
    # The body-free routes: the absence of body framing or exactly
    # one explicit empty-length declaration; anything else declares
    # a body where no body is expected.
    if declarations in ((), ("0",)):
        return None
    raise HTTPEnvelopeRefused("unexpected-body")


def admit_http_envelope(
    method, target, *, body_length_declarations, body_ceiling_bytes
):
    """Admit one pure HTTP envelope to its canonical route kind.

    The trusted transport supplies the exact method, the bounded
    origin-form target and the observed fixed body-length
    declarations, and the trusted transport configuration supplies
    the byte ceiling.  The admission runs the fixed phase order --
    the trusted ceiling, the known method, the bounded target
    shape, the canonical route shape, the route's one allowed method
    and the route's body framing -- and returns one small frozen
    redacted envelope.  The retained-span envelope preserves the
    exact original revision and span identifiers already emitted by
    the server-owned citation path; the path shape grants no source
    or image authority.  The search and answer envelope carries the
    one explicit bounded fixed body length declared before any body
    read, and the body-free envelopes carry no body expectation.
    Every ordinary failure is one fixed content-free cause, and the
    server request ID and deadline stay with the trusted serving
    owner.  No body is read, no authorization is applied and no
    downstream work is performed.
    """
    _admit_ceiling(body_ceiling_bytes)
    _admit_method(method)
    segments = _admit_target_shape(target)
    route, revision_id, span_id, image_id = _resolve_route(segments)
    if method != ROUTE_METHODS[route]:
        raise HTTPEnvelopeRefused("method-not-allowed")
    body_length = _admit_body_framing(
        route, body_length_declarations, body_ceiling_bytes
    )
    return AdmittedHTTPEnvelope(
        route=route,
        method=method,
        revision_id=revision_id,
        span_id=span_id,
        image_id=image_id,
        body_length=body_length,
    )
