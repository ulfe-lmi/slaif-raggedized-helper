"""Transport-neutral bounded decoding of the online request body (014).

Admits one raw request body as a single strict-UTF-8 JSON object whose
top-level field names are drawn from the fixed route schema of the trusted
route (search or answer). The serving-profile byte ceiling is applied before
any decode or parse, so a body larger than the exact accepted ceiling never
enters the decoder. The slice ends at the admitted bounded parsed object:
raw values are carried only in the parsed candidate for later typed
admission. No route, listener, supplied_bytes, policy, pin, encoder or dispatch
work is performed, and no raw request content, caller field label or parser
detail leaves the bounded content-free refusal.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from enum import Enum

__all__ = [
    "OnlineRoute",
    "AdmittedOnlineRequestBody",
    "OnlineRequestRefused",
    "REQUEST_BODY_REASONS",
    "SEARCH_FIELDS",
    "ANSWER_FIELDS",
    "ROUTE_FIELDS",
    "AUTHORITY_FIELDS",
    "admit_online_request_body",
]


class OnlineRoute(str, Enum):
    """The trusted route identity: the configured route selects the
    operation. It is never a caller-supplied free string."""

    SEARCH = "search"
    ANSWER = "answer"


# The fixed route schema: the per-route supported top-level field names,
# retaining the optional narrowing fields of Architecture 16.2-16.3 for
# later typed validation. A top-level field label may be reported only from
# this schema; the caller's raw labels never are.
SEARCH_FIELDS = frozenset(
    {
        "question",
        "corpus_ids",
        "product",
        "product_version",
        "limit",
        "retrieval_mode",
    }
)
ANSWER_FIELDS = SEARCH_FIELDS | frozenset({"history", "response_language"})
ROUTE_FIELDS = {
    OnlineRoute.SEARCH: SEARCH_FIELDS,
    OnlineRoute.ANSWER: ANSWER_FIELDS,
}

# Authority-bearing top-level fields the client never supplies (16.3): a
# fixed reserved set matched before any generic surplus-field refusal.
AUTHORITY_FIELDS = frozenset(
    {
        "system_prompt",
        "instructions",
        "source_paths",
        "access_labels",
        "generator_destination",
        "previous_conversation",
    }
)

# The fixed content-free cause vocabulary. An outward refusal carries only
# one of these stable reasons, never raw request content or a field label.
REQUEST_BODY_REASONS = (
    "route",
    "ceiling",
    "raw",
    "body-too-large",
    "utf-8",
    "malformed",
    "not-object",
    "duplicate-key",
    "authority-field",
    "unknown-field",
)


class OnlineRequestRefused(ValueError):
    """A content-free bounded refusal of the online request body.

    The outward value is the fixed safe message; the stable cause is the
    fixed vocabulary in ``reason``. No raw request content, caller field
    label or parser detail is echoed, and the refusal carries no original
    exception in its chain.
    """

    def __init__(self, reason):
        if reason not in REQUEST_BODY_REASONS:
            raise ValueError("online request body refused")
        super().__init__("online request body refused")
        self.reason = reason


@dataclass(frozen=True, slots=True)
class AdmittedOnlineRequestBody:
    """The admitted bounded parsed object (transport-neutral).

    ``route`` is the trusted route, ``body_bytes`` is the exact admitted
    byte count, and ``payload`` is the parsed candidate whose raw values
    are carried only for later typed admission.
    """

    route: OnlineRoute
    body_bytes: int
    payload: dict


class _DuplicateKey(ValueError):
    """Internal: a repeated key was seen while building one object."""


def _admit_route(route):
    if type(route) is not OnlineRoute:
        raise OnlineRequestRefused("route")


def _admit_ceiling(ceiling):
    if type(ceiling) is not int or ceiling < 1:
        raise OnlineRequestRefused("ceiling")


def _reject_duplicates(pairs):
    doc = {}
    for key, value in pairs:
        if key in doc:
            raise _DuplicateKey
        doc[key] = value
    return doc


def _strict_parse(text):
    def _constant(_name):
        # RFC 8259 strict: no NaN/Infinity literals.
        raise ValueError("nonstandard constant")

    return json.loads(
        text, object_pairs_hook=_reject_duplicates, parse_constant=_constant
    )


def _admit_field_names(route, doc):
    schema = ROUTE_FIELDS[route]
    for key in doc:
        if key in schema:
            continue
        if key in AUTHORITY_FIELDS:
            raise OnlineRequestRefused("authority-field")
        raise OnlineRequestRefused("unknown-field")


def admit_online_request_body(
    raw, *, route, body_ceiling_bytes
) -> AdmittedOnlineRequestBody:
    """Admit one raw request body as a bounded single JSON object.

    Applies the serving-profile byte ceiling before decoding, decodes
    strict UTF-8, parses exactly one strict JSON object with the per-route
    supported top-level field names, and returns the admitted parsed
    candidate. Every failure is a fixed content-free refusal; the byte
    ceiling is applied before the decoder, so an oversized body is never
    parsed, and no original decode or parse exception is retained.
    """
    _admit_route(route)
    _admit_ceiling(body_ceiling_bytes)
    if type(raw) is not bytes:
        raise OnlineRequestRefused("raw")
    # The byte ceiling is applied before any decode or parse: a body
    # larger than the exact accepted ceiling never enters the decoder.
    if len(raw) > body_ceiling_bytes:
        raise OnlineRequestRefused("body-too-large")
    # Strict UTF-8 decode; the refusal is emitted after the handler exits
    # so no original exception (byte, position or raw fragment) is kept.
    text = None
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = None
    if text is None:
        raise OnlineRequestRefused("utf-8")
    # Exactly one strict JSON object; the refusal is likewise emitted after
    # the handler exits, retaining no parser detail or repeated key.
    doc = None
    parse_reason = None
    try:
        doc = _strict_parse(text)
    except _DuplicateKey:
        parse_reason = "duplicate-key"
    except (ValueError, RecursionError):
        parse_reason = "malformed"
    if parse_reason is not None:
        raise OnlineRequestRefused(parse_reason)
    if type(doc) is not dict:
        raise OnlineRequestRefused("not-object")
    _admit_field_names(route, doc)
    return AdmittedOnlineRequestBody(
        route=route, body_bytes=len(raw), payload=doc
    )
