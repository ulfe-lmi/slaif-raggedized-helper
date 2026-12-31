"""Bounded typed search and answer request admission (014).

Runs immediately after the reviewed transport-neutral body parser: it
accepts the exact ``AdmittedOnlineRequestBody`` produced by the trusted
route plus the server-selected configured inputs, and returns immutable
validated search or answer request data for the future request owner.
The question passes the retained query boundary (exact UTF-8, 8192 code
points and 32768 bytes at the query boundary); the answer history passes
the retained 013 conversational input ceilings (at most 32 labeled
items, per-item and labeled form within the 200000 input-character
ceiling, and the 64-item total bound), preserving question text and
history order unchanged. The result count is finite, positive and within
the configured bound; corpus, product and version narrowing filters and
the retrieval mode are exact optional selections over closed bounded
shapes; a requested response language is an explicit bounded supported
code and an omitted one is kept as the question-language default for
the future invocation. Every failure is one fixed stable content-free
reason with only allowed schema field names: no raw request value, no
caller label beyond the fixed schema and no original parser detail
leaves the refusal, and the refusal retains no original exception.
Admitted text must be strictly UTF-8 encodable, so an escaped
non-scalar code unit that the wire decoded as strict UTF-8 is refused
through the field's stable reason; the closed top-level route shape is
rechecked at this entry because the parsed candidate is a mutable dict,
so a post-parser mutation or a hand-built malformed candidate is
refused with the fixed body refusal before any field read. No
principal scope, transport, configuration loading, generation
rendering or external status mapping is performed, and no admitted
value or extra field selects a trusted collaborator, store, scope or
generator parameter.
"""

from __future__ import annotations

from dataclasses import dataclass

from .private_online_request_body import (
    AdmittedOnlineRequestBody,
    OnlineRoute,
    ROUTE_FIELDS,
)
from .schema import MAX_INPUT_CHARS, MAX_INPUT_ITEMS

__all__ = [
    "OnlineRequestShapeRefused",
    "REQUEST_SHAPE_REASONS",
    "FIELD_NAMES",
    "OnlineSearchRequest",
    "OnlineAnswerRequest",
    "admit_online_request",
]

# The retained query boundary (query_embedding._query): exact UTF-8
# within 8192 code points and 32768 bytes, non-empty, not whitespace.
MAX_QUESTION_CHARS = 8192
MAX_QUESTION_UTF8_BYTES = 32768
# The retained 013 direct conversational history limit.
MAX_HISTORY_ITEMS = 32
HISTORY_ROLES = ("user", "assistant")

# The allowed outward field labels: the fixed route schema only.
FIELD_NAMES = (
    ROUTE_FIELDS[OnlineRoute.SEARCH] | ROUTE_FIELDS[OnlineRoute.ANSWER]
)

# The fixed content-free cause vocabulary: one stable reason per
# refusal, never a raw value or parser detail.
REQUEST_SHAPE_REASONS = (
    "body",
    "config",
    "question",
    "corpus_ids",
    "product",
    "product_version",
    "limit",
    "retrieval_mode",
    "history",
    "response_language",
)


class OnlineRequestShapeRefused(ValueError):
    """A content-free bounded refusal of the typed request admission.

    The outward value is the fixed safe message; the stable cause is the
    fixed vocabulary in ``reason`` and ``field`` is at most one allowed
    schema field name. No raw request value, caller label or parser
    detail is echoed, and the refusal retains no original exception.
    """

    def __init__(self, reason, field=None):
        if reason not in REQUEST_SHAPE_REASONS:
            raise ValueError("online request shape refused")
        if field is not None and field not in FIELD_NAMES:
            raise ValueError("online request shape refused")
        super().__init__("online request shape refused")
        self.reason = reason
        self.field = field


@dataclass(frozen=True, slots=True)
class OnlineSearchRequest:
    """The immutable validated search request for the future owner."""

    route: OnlineRoute
    question: str
    corpus_ids: tuple[str, ...] | None
    product: str | None
    product_version: str | None
    limit: int | None
    retrieval_mode: str | None


@dataclass(frozen=True, slots=True)
class OnlineAnswerRequest:
    """The immutable validated answer request for the future owner.

    ``history`` preserves the admitted order as (role, text) pairs;
    ``response_language`` is the explicit bounded supported code, or
    ``None`` for the question-language default of the future invocation.
    """

    route: OnlineRoute
    question: str
    corpus_ids: tuple[str, ...] | None
    product: str | None
    product_version: str | None
    limit: int | None
    retrieval_mode: str | None
    history: tuple[tuple[str, str], ...] | None
    response_language: str | None


def _utf8_encodable(text):
    try:
        text.encode("utf-8", "strict")
    except UnicodeEncodeError:
        return False
    return True


def _admit_configured(max_result_count, supported_retrieval_modes,
                      supported_response_languages):
    if type(max_result_count) is not int or max_result_count < 1:
        raise OnlineRequestShapeRefused("config")
    for supported in (supported_retrieval_modes, supported_response_languages):
        if type(supported) is not frozenset or not supported or not all(
                type(code) is str and 1 <= len(code) <= MAX_INPUT_CHARS
                and _utf8_encodable(code) for code in supported):
            raise OnlineRequestShapeRefused("config")


def _admit_question(question):
    if (type(question) is not str or not question or question.isspace()
            or len(question) > MAX_QUESTION_CHARS):
        raise OnlineRequestShapeRefused("question", "question")
    try:
        encoded = question.encode("utf-8", "strict")
    except UnicodeEncodeError:
        encoded = None
    # The refusal is emitted after the handler exits, so no original
    # exception or raw fragment is retained.
    if encoded is None or len(encoded) > MAX_QUESTION_UTF8_BYTES:
        raise OnlineRequestShapeRefused("question", "question")
    return question


def _admit_narrowing(value, field):
    if (type(value) is not str or not 1 <= len(value) <= MAX_INPUT_CHARS
            or not _utf8_encodable(value)):
        raise OnlineRequestShapeRefused(field, field)
    return value


def _admit_corpus_ids(value):
    if type(value) is not list or not 1 <= len(value) <= MAX_INPUT_ITEMS:
        raise OnlineRequestShapeRefused("corpus_ids", "corpus_ids")
    for entry in value:
        if (type(entry) is not str or not 1 <= len(entry) <= MAX_INPUT_CHARS
                or not _utf8_encodable(entry)):
            raise OnlineRequestShapeRefused("corpus_ids", "corpus_ids")
    return tuple(value)


def _admit_limit(value, max_result_count):
    if type(value) is not int or not 1 <= value <= max_result_count:
        raise OnlineRequestShapeRefused("limit", "limit")
    return value


def _admit_supported(value, supported, field):
    if type(value) is not str or value not in supported:
        raise OnlineRequestShapeRefused(field, field)
    return value


def _admit_history(value):
    if type(value) is not list or len(value) > MAX_HISTORY_ITEMS:
        raise OnlineRequestShapeRefused("history", "history")
    entries = []
    for item in value:
        if (type(item) is not list or len(item) != 2
                or type(item[0]) is not str or item[0] not in HISTORY_ROLES
                or type(item[1]) is not str
                or not 1 <= len(item[1]) <= MAX_INPUT_CHARS
                or not _utf8_encodable(item[1])):
            raise OnlineRequestShapeRefused("history", "history")
        # The labeled item is the bounded form the later render carries.
        labeled = f"[history:{item[0]}] {item[1]}"
        if not 1 <= len(labeled) <= MAX_INPUT_CHARS:
            raise OnlineRequestShapeRefused("history", "history")
        entries.append((item[0], item[1]))
    if 1 + len(entries) + 1 > MAX_INPUT_ITEMS:
        raise OnlineRequestShapeRefused("history", "history")
    return tuple(entries)


def admit_online_request(body, *, max_result_count,
                         supported_retrieval_modes,
                         supported_response_languages):
    """Admit one trusted admitted body as bounded typed request data.

    Accepts the exact parsed form produced by the trusted route (the
    reviewed body parser), validates every field at the retained
    ceilings against the configured inputs, and returns the immutable
    search or answer request. Omitted optional fields stay ``None`` so
    the future owner keeps the configured defaults, including the
    question-language response default. Every failure is one fixed
    stable reason with only allowed field names and no raw values.
    """
    _admit_configured(max_result_count, supported_retrieval_modes,
                      supported_response_languages)
    if (type(body) is not AdmittedOnlineRequestBody
            or type(body.route) is not OnlineRoute):
        raise OnlineRequestShapeRefused("body")
    payload = body.payload
    # The parsed candidate is a mutable dict: a post-parser mutation or
    # a hand-built malformed candidate is refused before any field read.
    if type(payload) is not dict:
        raise OnlineRequestShapeRefused("body")
    for key in payload:
        if key not in ROUTE_FIELDS[body.route]:
            raise OnlineRequestShapeRefused("body")
    question = _admit_question(payload.get("question"))
    corpus_ids = (
        _admit_corpus_ids(payload["corpus_ids"]) if "corpus_ids" in payload
        else None)
    product = (_admit_narrowing(payload["product"], "product")
               if "product" in payload else None)
    product_version = (_admit_narrowing(payload["product_version"],
                                        "product_version")
                       if "product_version" in payload else None)
    limit = (_admit_limit(payload["limit"], max_result_count)
             if "limit" in payload else None)
    retrieval_mode = (
        _admit_supported(payload["retrieval_mode"],
                         supported_retrieval_modes, "retrieval_mode")
        if "retrieval_mode" in payload else None)
    shared = dict(
        route=body.route, question=question, corpus_ids=corpus_ids,
        product=product, product_version=product_version, limit=limit,
        retrieval_mode=retrieval_mode)
    if body.route is OnlineRoute.SEARCH:
        return OnlineSearchRequest(**shared)
    history = _admit_history(payload["history"]) if "history" in payload else None
    response_language = (
        _admit_supported(payload["response_language"],
                         supported_response_languages, "response_language")
        if "response_language" in payload else None)
    return OnlineAnswerRequest(**shared, history=history,
                               response_language=response_language)
