"""Private, bounded reranker wire carrier (architecture 14.3, 14.4 and 16.6).

Isolated strict request/response types plus a bounded decode for the internal
rerank endpoint. The boundary is plain data: raw JSON bytes in, frozen
carriers out. There are no socket, process, runtime or device effects in this
module; the eventual transport owns the frame and applies
:func:`check_envelope` before any decode.

The admitted request carries the server-generated request identity, the
expected verified model and tokenizer definition fingerprints, the bounded
positive-finite remaining budget, and a bounded nonempty sequence of unique
pair IDs each with the exact authorized query and passage values. Extra
fields (device, model path, source URL or any other) are refused.

The response is bound to the exact admitted request. Positive execution has
exactly one finite score per submitted pair ID, an observed model identity
that matches the requested model definition fingerprint, and finite
nonnegative queue and compute timing; a matching reply whose observed model
differs from the requested definition still refuses. A distinct terminal
refusal carries only a bounded reason drawn from a fixed content-safe
vocabulary and cannot be confused with a score result, so response bytes
cannot supply a query or passage as a diagnostic.

Bounds cover raw bytes, decoded depth, counts, string lengths and integer
tokens. The raw byte envelope and the per-value character ceilings are
independent: a structurally admissible message can exceed the envelope, and
a message can fill the envelope without reaching the character ceiling.
Neither ceiling is a token limit; the configured wire text ceiling does not
establish a native token limit, and the qualified pair tokenizer budget is
enforced separately by the tokenizer seam. Duplicate decoded keys, extra or
malformed fields, duplicate pair IDs, non-finite numbers, bools in number
fields, a reply for another request and admitted text that is not exact
UTF-8 encodable after JSON escapes refuse before any domain result is
produced. Refusal diagnostics are fixed words: they contain no query or
passage value.

The existing ID-only :class:`~slaif_raggedized_helper.schema.RerankRequest`,
:class:`~slaif_raggedized_helper.schema.RerankResult` and
:func:`~slaif_raggedized_helper.schema.bind_rerank_scores` are reused
unchanged for pair-ID identity and the exact 1:1 score binding; this module
adds the wire evidence around them.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import math
import re
import types
from typing import Mapping

from .schema import (
    RerankBindingError,
    RerankPair,
    RerankRequest,
    RerankResult,
    bind_rerank_scores,
)

# Raw byte envelope the eventual transport applies before decoding. It is
# independent of the character ceilings: a structurally admissible message
# (512 pairs, 128-character IDs, 4096 characters per value) fits with room
# to spare, but the two ceilings bound different dimensions.
MAX_RAW_BYTES = 8 * 1024 * 1024
# Nesting of the wire messages is at most three (root, pair list, entry).
MAX_DEPTH = 8
# Same pair ceiling as the ID-only RerankRequest contract.
MAX_PAIRS = 512
# Same identity length as the ID-only RerankPair fields.
MAX_ID_CHARS = 128
# Per-value character ceiling for authorized text on the wire. A character
# bound only: it does not establish a native token limit, and the qualified
# pair tokenizer budget is enforced separately by the tokenizer seam.
MAX_TEXT_CHARS = 4096
# Bounded terminal refusal reason.
MAX_REASON_CHARS = 256
# Bounded positive-finite remaining budget.
MAX_DEADLINE_SECONDS = 3600.0
# Fixed content-safe vocabulary for parsed terminal refusals (architecture
# 14.3/14.4/16.6): the response bytes may carry only one of these words.
TERMINAL_REASONS = frozenset({
    "reranker unavailable",  # 14.4 reranker unavailable
    "model not warmed",      # 16.6 running process vs loaded/warmed model
    "deadline exceeded",     # 14.4 deadline exceeded
    "pair budget exceeded",  # 14.3 overlong question budget outcome
})
# Integer tokens stay below the exact float range (2**53).
MAX_INTEGER_TOKEN = 12

_FINGERPRINT = re.compile(r"sha256:[0-9a-f]{64}\Z")


class RerankWireError(ValueError):
    """Fixed-word terminal boundary refusal; carries no query or passage value."""


@dataclasses.dataclass(frozen=True)
class RerankWirePair:
    """One admitted pair: unique identity plus the exact authorized values."""

    pair_id: str
    query: str
    passage: str


@dataclasses.dataclass(frozen=True)
class RerankWireRequest:
    """Admitted internal rerank request (16.6 carrier shape)."""

    request_id: str
    model_fingerprint: str
    tokenizer_fingerprint: str
    deadline_seconds: float
    pairs: tuple[RerankWirePair, ...]

    @property
    def pair_ids(self) -> tuple[str, ...]:
        return tuple(pair.pair_id for pair in self.pairs)

    def id_only(self) -> RerankRequest:
        """ID-only view reusing the existing RerankPair identity fields.

        The query and passage identity fields are the exact SHA-256 hex
        digests of the authorized values; pair IDs pass through unchanged.
        """
        return RerankRequest(
            pairs=[
                RerankPair(
                    pair_id=pair.pair_id,
                    query_id=hashlib.sha256(pair.query.encode("utf-8")).hexdigest(),
                    passage_id=hashlib.sha256(pair.passage.encode("utf-8")).hexdigest(),
                )
                for pair in self.pairs
            ],
            deadline_seconds=self.deadline_seconds,
        )


@dataclasses.dataclass(frozen=True)
class RerankWireExecuted:
    """Positive execution bound to the admitted request: one finite score
    per pair ID, observed model identity, finite nonnegative timings.

    ``scores`` is a read-only mapping backed by fresh locally owned values:
    after exact pair binding the returned result cannot add, replace or
    delete a score.
    """

    request_id: str
    scores: Mapping[str, float]
    model_fingerprint: str
    queue_seconds: float
    compute_seconds: float

    def __post_init__(self):
        # Own the admitted values read-only; the frozen flag alone leaves a
        # plain dict field mutable in place.
        object.__setattr__(self, "scores",
                           types.MappingProxyType(dict(self.scores)))


@dataclasses.dataclass(frozen=True)
class RerankWireRefusal:
    """Distinct terminal refusal: a bounded reason, never a score result."""

    request_id: str
    reason: str


def check_envelope(raw: bytes, max_bytes: int = MAX_RAW_BYTES) -> None:
    """Bounded raw byte envelope; the transport applies this before decoding."""
    if type(raw) is not bytes or not 1 <= len(raw) <= max_bytes:
        raise RerankWireError("raw byte envelope bound exceeded")


def _object_pairs(pairs):
    """Build a decoded object while refusing duplicate decoded keys."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise RerankWireError("duplicate decoded key")
        result[key] = value
    return result


def _constant(_name):
    """No nonstandard JSON constant belongs to the wire subset."""
    raise RerankWireError("non-standard JSON constant")


def _int_token(token):
    if len(token) > MAX_INTEGER_TOKEN:
        raise RerankWireError("oversized integer token")
    return int(token)


def _float_token(token):
    value = float(token)
    if not math.isfinite(value):
        raise RerankWireError("non-finite JSON number")
    return value


def _depth_check(text):
    """Quote-aware decoded depth bound before the decoder descends."""
    depth = 0
    quoted = escaped = False
    for char in text:
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char in "[{":
            depth += 1
            if depth > MAX_DEPTH:
                raise RerankWireError("decoded depth limit exceeded")
        elif char in "]}":
            depth -= 1


def _text(value, low, high, what):
    if type(value) is not str or not low <= len(value) <= high:
        raise RerankWireError(f"malformed {what}")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        # JSON escapes can decode to text that is not exact UTF-8 encodable;
        # refuse before the value is admitted onto the carrier.
        raise RerankWireError("unencodable UTF-8 text") from None
    return value


def _fingerprint(value, what):
    if type(value) is not str or _FINGERPRINT.fullmatch(value) is None:
        raise RerankWireError(f"malformed {what}")
    return value


def _number(value, what):
    if type(value) is bool:
        raise RerankWireError(f"boolean is not a {what}")
    if type(value) not in (int, float):
        raise RerankWireError(f"malformed {what}")
    if not math.isfinite(value):
        raise RerankWireError(f"non-finite {what}")
    return float(value)


def _object(value, keys, what):
    if type(value) is not dict or set(value) != keys:
        raise RerankWireError(f"malformed {what}")


_REQUEST_KEYS = {"request_id", "model_fingerprint", "tokenizer_fingerprint",
                 "deadline_seconds", "pairs"}
_PAIR_KEYS = {"pair_id", "query", "passage"}
_EXECUTED_KEYS = {"request_id", "status", "scores", "model_fingerprint",
                  "queue_seconds", "compute_seconds"}
_REFUSED_KEYS = {"request_id", "status", "reason"}


def decode_request(raw: bytes) -> RerankWireRequest:
    """Bounded decode of the request bytes; refuse before any domain result."""
    try:
        check_envelope(raw)
        text = raw.decode("utf-8")
        _depth_check(text)
        root = json.loads(text, object_pairs_hook=_object_pairs,
                          parse_constant=_constant, parse_int=_int_token,
                          parse_float=_float_token)
        _object(root, _REQUEST_KEYS, "rerank request")
        request_id = _text(root["request_id"], 1, MAX_ID_CHARS, "request id")
        model_fingerprint = _fingerprint(root["model_fingerprint"],
                                         "model definition fingerprint")
        tokenizer_fingerprint = _fingerprint(root["tokenizer_fingerprint"],
                                             "tokenizer definition fingerprint")
        deadline_seconds = _number(root["deadline_seconds"], "deadline budget")
        if deadline_seconds <= 0:
            raise RerankWireError("non-positive deadline budget")
        if deadline_seconds > MAX_DEADLINE_SECONDS:
            raise RerankWireError("deadline budget exceeds bounded wire limit")
        entries = root["pairs"]
        if type(entries) is not list or not 1 <= len(entries) <= MAX_PAIRS:
            raise RerankWireError("malformed pair sequence")
        pairs = []
        seen = set()
        for entry in entries:
            _object(entry, _PAIR_KEYS, "pair entry")
            pair_id = _text(entry["pair_id"], 1, MAX_ID_CHARS, "pair id")
            if pair_id in seen:
                raise RerankWireError("duplicate pair id")
            seen.add(pair_id)
            query = _text(entry["query"], 1, MAX_TEXT_CHARS, "query value")
            passage = _text(entry["passage"], 1, MAX_TEXT_CHARS, "passage value")
            pairs.append(RerankWirePair(pair_id, query, passage))
        return RerankWireRequest(request_id, model_fingerprint,
                                 tokenizer_fingerprint, deadline_seconds,
                                 tuple(pairs))
    except RerankWireError:
        raise
    except Exception:
        raise RerankWireError("malformed rerank request") from None


def decode_response(raw: bytes, request: RerankWireRequest):
    """Bounded decode of the reply bound to the exact admitted request.

    Returns a :class:`RerankWireExecuted` (scores bound exactly to the
    admitted pair IDs through the existing 1:1 binding) or the distinct
    :class:`RerankWireRefusal`; a reply for another request refuses before
    any domain result is produced.
    """
    try:
        if type(request) is not RerankWireRequest:
            raise RerankWireError("missing admitted request")
        check_envelope(raw)
        text = raw.decode("utf-8")
        _depth_check(text)
        root = json.loads(text, object_pairs_hook=_object_pairs,
                          parse_constant=_constant, parse_int=_int_token,
                          parse_float=_float_token)
        if type(root) is not dict:
            raise RerankWireError("malformed rerank response")
        request_id = _text(root.get("request_id"), 1, MAX_ID_CHARS, "request id")
        if request_id != request.request_id:
            raise RerankWireError("reply for another request")
        status = root.get("status")
        if status == "executed":
            _object(root, _EXECUTED_KEYS, "rerank response")
            raw_scores = root["scores"]
            if type(raw_scores) is not dict or not raw_scores:
                raise RerankWireError("malformed score result")
            if len(raw_scores) > len(request.pairs):
                raise RerankWireError("score result exceeds admitted pair count")
            scores = {}
            for pair_id, score in raw_scores.items():
                _text(pair_id, 1, MAX_ID_CHARS, "score key")
                scores[pair_id] = _number(score, "score")
            model_fingerprint = _fingerprint(root["model_fingerprint"],
                                             "observed model fingerprint")
            if model_fingerprint != request.model_fingerprint:
                raise RerankWireError("observed model identity mismatch")
            queue_seconds = _number(root["queue_seconds"], "queue timing")
            if queue_seconds < 0:
                raise RerankWireError("negative queue timing")
            compute_seconds = _number(root["compute_seconds"], "compute timing")
            if compute_seconds < 0:
                raise RerankWireError("negative compute timing")
            result = RerankResult(scores=scores)
            try:
                bind_rerank_scores(request.id_only(), result)
            except RerankBindingError:
                raise RerankWireError(
                    "scores do not bind exactly to the admitted pair IDs") from None
            return RerankWireExecuted(request_id, scores, model_fingerprint,
                                      queue_seconds, compute_seconds)
        if status == "refused":
            _object(root, _REFUSED_KEYS, "rerank response")
            reason = _text(root["reason"], 1, MAX_REASON_CHARS, "refusal reason")
            if reason not in TERMINAL_REASONS:
                raise RerankWireError("unknown terminal refusal reason")
            return RerankWireRefusal(request_id, reason)
        raise RerankWireError("unknown execution status")
    except RerankWireError:
        raise
    except Exception:
        raise RerankWireError("malformed rerank response") from None
