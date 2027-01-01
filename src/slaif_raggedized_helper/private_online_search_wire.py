"""Bounded outward staging of the Architecture 16.2 public search
response JSON over the reviewed private search response projection.

One private bounded handoff between the reviewed search response
projector (``private_online_search_result``) and the later transport
owner: it consumes the already validated outward
``SearchResponse`` - the trusted server request identity, the retained
snapshot identity, the successful status, the fixed retrieval-mode
label, the authorized fixed degradation reason and the bounded
observed worker timings and retained query durations over ordered
public hits - and stages one finite outward JSON document of the explicit 16.2 field
set, or one fixed content-free refusal.  The retrieval mode, the
degraded flag and the authorized degradation reason keep their exact
stage contract at the top level of the response, and the two actual
observed rerank queue and compute values are grouped in the bounded
``timings_ms`` object under the separate names ``rerank_queue_ms``
and ``rerank_compute_ms``, each the exact millisecond product of the
reported seconds observation; an unavailable observation carries no
measured value (null). The object then carries ``retrieval_ms`` and
``reranking_ms`` as bounded whole milliseconds or null. The staged
bytes are the strict UTF-8 encoding of the compact JSON text: original excerpts serialize as
strict UTF-8 text with the exact code points, the hits and their
source anchors stay ordered, every present score keeps its exact
measured value including a genuine zero, and an absent score is
null.  The distinct empty successful interaction keeps the
successful no-hit shape and the authorized RRF-only stage keeps its
fixed labeled mode with its authorized fixed reason and no rerank
score or worker observations.

Safety structure:

1. the trusted positive transport byte ceiling is an ``int`` of at
   least one, received explicitly;
2. the DTO is re-admitted field for field with exact types and
   without any encoding work: the fixed ``SearchResponse`` shape,
   the exact kind and status types before equality, the bounded
   request identity shape, the non-empty snapshot shape, one of the
   three fixed retrieval-mode labels with its exact degraded flag,
   authorized fixed reason, observed or absent worker timings whose
   millisecond products stay finite and hit-list meaning (an
   unsupported stage refuses);
3. the byte ceiling guards the pre-encoding work: the aggregate
   lower bound is the first check after that nominal shape
   admission - the fixed count floors reject an overlarge hit tuple
   and nested span tuple before any exhaustive type or field work,
   the walk checks the exact hit and span types before accessing
   their fields, and the cumulative floor over the top-level, hit
   and span structure and the raw byte and text sizes, including
   the final result and each final element, is checked before any
   text is encoded, any excerpt decoded or the document
   materialized; integer work is bounded before conversion, so a
   large nominal offset refuses without any unbounded or
   limit-checked integer-to-string conversion;
4. the admitted text fields then receive their exact strict UTF-8
   admission, the anchored source spans and the finite scores their
   exact admission, and the standard compact ``json`` encoding
   (compact separators, strict UTF-8 text, no ASCII escaping, NaN
   and Infinity disabled) materializes the admitted document, with
   any ordinary encoding error yielding one fixed content-free
   refusal and the complete encoded response within the ceiling.

Every failure before the staged bytes is one fixed content-free
typed refusal: a malformed DTO, an unsupported stage, invalid UTF-8,
a detached source field, a non-finite score or an encoding failure
never releases response bytes, and no input value, key, path, hash,
excerpt or traceback context escapes.  The staging is
transport-neutral and read-only: it owns no transport, socket,
worker, pin, policy observation, source read, ranking, score
re-derivation or new time instrumentation, and it mutates no
returned evidence.  All synthetic and offline; no representative
measurement, deployed service, GPU, precision or installed-service
qualification is established.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass

from . import private_online_search_result as sor

__all__ = (
    "SearchWireRefused",
    "SearchWireStaged",
    "stage_search_response_wire",
)

KIND_STAGED = "STAGED"
KIND_REFUSED = "REFUSED"

# The fixed content-free refusal vocabulary: no source content, input
# value, key or path can supply a diagnostic.
REASON_RESPONSE = "response refused"
REASON_STAGE = "stage refused"
REASON_TEXT = "text refused"
REASON_SOURCE = "source field refused"
REASON_SCORE = "score refused"
REASON_CEILING = "byte ceiling refused"

# The authorized fixed RRF-only degradation reason vocabulary the
# reviewed projector already exposes for the explicit operator
# degradation (Architecture 14.4).
_AUTHORIZED_RRF_REASONS = frozenset(
    {"reranker unavailable", "deadline exceeded"})

# The explicit finite outward field set in its fixed order; the
# structural floor constants below derive from these exact key names.
_TOP_KEYS = ("request_id", "snapshot_id", "status", "retrieval_mode",
             "degraded", "degradation_reason", "timings_ms", "hits")
_TIMING_KEYS = ("rerank_queue_ms", "rerank_compute_ms", "retrieval_ms", "reranking_ms")
_HIT_KEYS = ("chunk_id", "document_id", "document_revision", "title",
             "excerpt", "source_spans", "dense_score", "lexical_score",
             "fused_score", "rerank_score")
_SPAN_KEYS = ("block_id", "start", "end", "anchor")


def _object_floor(keys):
    """The exact structural byte size of one JSON object holding
    ``keys`` with the smallest possible values: the quotes and
    colons of the fixed key names, the separators and the braces."""
    return 2 + sum(len(key) + 3 for key in keys) + (len(keys) - 1)


_TOP_FLOOR = _object_floor(_TOP_KEYS)
_TIMING_FLOOR = _object_floor(_TIMING_KEYS)
_HIT_FLOOR = _object_floor(_HIT_KEYS)
_SPAN_FLOOR = _object_floor(_SPAN_KEYS)


@dataclass(frozen=True, slots=True)
class SearchWireStaged:
    """One staged outward byte value: the strict UTF-8 JSON document
    of the validated response, complete and within the trusted
    transport byte ceiling."""

    kind: str
    payload: bytes


@dataclass(frozen=True, slots=True)
class SearchWireRefused:
    """The fixed content-free refusal: no staged bytes and no input
    value, key, path or excerpt content."""

    kind: str
    reason: str


def _refused(reason):
    return SearchWireRefused(KIND_REFUSED, reason)


def _finite_float(value):
    return type(value) is float and math.isfinite(value)


def _int_digits_lb(value):
    """A lower bound on the decimal digit count of a non-negative
    int from its bit length, without converting the integer: the
    fraction 0.30102 lies strictly below log10(2), so the bound
    never exceeds the true digit count."""
    if value < 10:
        return 1
    return (value.bit_length() - 1) * 30102 // 100000 + 1


def _int_fits(value, ceiling):
    """True when the decimal encoding of a non-negative int needs at
    most ``ceiling`` bytes, checked with bounded work: the digit
    count is bracketed from the bit length, and only the narrow
    ambiguous band near the ceiling compares against the exact power
    of ten, whose magnitude matches the value itself."""
    if value < 10:
        return 1 <= ceiling
    bits = value.bit_length()
    if (bits - 1) * 30102 // 100000 + 1 > ceiling:
        return False
    if bits * 302 // 1000 + 1 <= ceiling:
        return True
    return value < 10 ** ceiling


def _nominal_size(value):
    """A lower bound on the encoded size of one nominal value,
    computable without materializing it: each string character
    encodes to at least one strict UTF-8 byte, each integer
    contributes its bracketed decimal digit count and each float its
    exact repr length; a malformed nominal value contributes nothing
    here, and the detailed admission rejects its shape."""
    if value is None:
        return 4
    if type(value) is bool:
        return 4 if value else 5
    if type(value) is int:
        if value < 0:
            return _int_digits_lb(-value) + 1
        return _int_digits_lb(value)
    if type(value) is float:
        return len(repr(value))
    if type(value) is str:
        return 2 + len(value)
    return 0


def _text_field(value):
    """One bounded text field: a non-empty strict UTF-8 str; a
    non-str or empty value is the malformed DTO and a non-encodable
    str is the invalid UTF-8."""
    if type(value) is not str or not value:
        return REASON_RESPONSE
    try:
        value.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        return REASON_TEXT
    return None


def _stage_refusal(response, hit_count):
    """The fixed stage contract over the three fixed labels: the
    exact degraded flag, the authorized fixed reason, the observed or
    absent worker timings with finite millisecond products, the
    bounded retained query durations, and the hit-list meaning."""
    mode = response.retrieval_mode
    if type(mode) is not str or mode not in (
            sor.MODE_RERANKED, sor.MODE_RRF_ONLY, sor.MODE_EMPTY
    ):
        return REASON_STAGE
    if type(response.degraded) is not bool:
        return REASON_STAGE
    retrieval = response.retrieval_ms
    reranking = response.reranking_ms
    if retrieval is None:
        if reranking is not None:
            return REASON_STAGE
    elif (
        type(retrieval) is not int
        or not 0 <= retrieval <= sor._MAX_QUERY_DURATION_MS
        or (reranking is not None) != (mode == sor.MODE_RERANKED)
        or (
            reranking is not None
            and (
                type(reranking) is not int
                or not 0 <= reranking <= sor._MAX_QUERY_DURATION_MS - retrieval
            )
        )
    ):
        return REASON_STAGE
    queue = response.rerank_queue_seconds
    compute = response.rerank_compute_seconds
    if mode == sor.MODE_RERANKED:
        if (
            response.degraded
            or response.degradation_reason is not None
            or not _finite_float(queue) or queue < 0.0
            or not _finite_float(compute) or compute < 0.0
            or not math.isfinite(queue * 1000.0)
            or not math.isfinite(compute * 1000.0)
            or hit_count == 0
        ):
            return REASON_STAGE
        return None
    if mode == sor.MODE_RRF_ONLY:
        reason = response.degradation_reason
        if (
            not response.degraded
            or type(reason) is not str
            or reason not in _AUTHORIZED_RRF_REASONS
            or queue is not None
            or compute is not None
            or hit_count == 0
        ):
            return REASON_STAGE
        return None
    if (
        response.degraded
        or response.degradation_reason is not None
        or queue is not None
        or compute is not None
        or hit_count != 0
    ):
        return REASON_STAGE
    return None


def _span_detached(span, byte_ceiling):
    """One detached source field: the wrong shape, an empty or
    non-strict-UTF-8 identity, an unanchored offset pair, or an
    offset whose decimal form cannot stay within the ceiling."""
    if type(span) is not sor.SearchSourceSpan:
        return REASON_SOURCE
    for value in (span.block_id, span.anchor):
        if type(value) is not str or not value:
            return REASON_SOURCE
        try:
            value.encode("utf-8", errors="strict")
        except UnicodeEncodeError:
            return REASON_TEXT
    if (
        type(span.start) is not int or type(span.end) is not int
        or not 0 <= span.start < span.end
    ):
        return REASON_SOURCE
    if not _int_fits(span.start, byte_ceiling) \
            or not _int_fits(span.end, byte_ceiling):
        return REASON_CEILING
    return None


def _hit_refusal(hit, byte_ceiling, mode):
    """One fixed refusal reason for a public hit, or None when the
    hit is admitted: the bounded identity fields, the non-empty
    strict UTF-8 excerpt, the anchored source spans and the finite
    scores of the stage."""
    if type(hit) is not sor.SearchHit:
        return REASON_RESPONSE
    for value in (hit.chunk_id, hit.document_id, hit.document_revision,
                  hit.title):
        reason = _text_field(value)
        if reason is not None:
            return reason
    if type(hit.excerpt) is not bytes or not hit.excerpt:
        return REASON_RESPONSE
    try:
        hit.excerpt.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        return REASON_TEXT
    if type(hit.source_spans) is not tuple or not hit.source_spans:
        return REASON_SOURCE
    for span in hit.source_spans:
        reason = _span_detached(span, byte_ceiling)
        if reason is not None:
            return reason
    if (
        (hit.dense_score is not None
         and not _finite_float(hit.dense_score))
        or (hit.lexical_score is not None
            and not _finite_float(hit.lexical_score))
        or not _finite_float(hit.fused_score)
        or hit.fused_score <= 0.0
    ):
        return REASON_SCORE
    if mode == sor.MODE_RERANKED:
        if not _finite_float(hit.rerank_score):
            return REASON_SCORE
    elif hit.rerank_score is not None:
        # The authorized RRF-only stage carries no rerank score.
        return REASON_SCORE
    return None


def _preflight(response, byte_ceiling):
    """The aggregate lower-bound admission pass, the first check
    after the cheap nominal shape admission: the fixed count floors
    reject an overlarge hit tuple and nested span tuple before any
    exhaustive type or field work, the exact hit and span types are
    checked before their fields are measured, and the cumulative
    floor over the top-level, hit and span structure and the raw
    byte and text sizes, including the final result and each final
    element, is checked before any text is encoded, any excerpt
    decoded or the document materialized.  Returns REASON_CEILING
    when the nominal document cannot fit, REASON_RESPONSE for a
    malformed hit and REASON_SOURCE for a malformed span, else
    None."""
    size = _TOP_FLOOR + _TIMING_FLOOR
    size += _nominal_size(response.request_id)
    size += _nominal_size(response.snapshot_id)
    size += _nominal_size(response.status)
    size += _nominal_size(response.retrieval_mode)
    size += _nominal_size(response.degraded)
    size += _nominal_size(response.degradation_reason)
    queue = response.rerank_queue_seconds
    compute = response.rerank_compute_seconds
    size += _nominal_size(
        queue * 1000.0 if queue is not None else None)
    size += _nominal_size(
        compute * 1000.0 if compute is not None else None)
    size += _nominal_size(response.retrieval_ms)
    size += _nominal_size(response.reranking_ms)
    size += 2
    if size + len(response.hits) * _HIT_FLOOR > byte_ceiling:
        return REASON_CEILING
    for hit in response.hits:
        if type(hit) is not sor.SearchHit:
            return REASON_RESPONSE
        size += _HIT_FLOOR
        size += _nominal_size(hit.chunk_id)
        size += _nominal_size(hit.document_id)
        size += _nominal_size(hit.document_revision)
        size += _nominal_size(hit.title)
        excerpt = hit.excerpt
        if type(excerpt) is bytes:
            size += 2 + len(excerpt)
        size += 2
        spans = hit.source_spans
        if type(spans) is tuple:
            if size + len(spans) * _SPAN_FLOOR > byte_ceiling:
                return REASON_CEILING
            for span in spans:
                if type(span) is not sor.SearchSourceSpan:
                    return REASON_SOURCE
                size += _SPAN_FLOOR
                size += _nominal_size(span.block_id)
                size += _nominal_size(span.start)
                size += _nominal_size(span.end)
                size += _nominal_size(span.anchor)
                if size > byte_ceiling:
                    return REASON_CEILING
        size += _nominal_size(hit.dense_score)
        size += _nominal_size(hit.lexical_score)
        size += _nominal_size(hit.fused_score)
        size += _nominal_size(hit.rerank_score)
        if size > byte_ceiling:
            return REASON_CEILING
    if size > byte_ceiling:
        return REASON_CEILING
    return None


def _payload(response):
    """The exact finite outward document in fixed field order: the
    mode and the degradation contract at the top level, the observed
    worker values as the exact millisecond products in the bounded
    timings_ms object, and an unavailable observation as None."""
    hits = []
    for hit in response.hits:
        hits.append({
            "chunk_id": hit.chunk_id,
            "document_id": hit.document_id,
            "document_revision": hit.document_revision,
            "title": hit.title,
            "excerpt": hit.excerpt.decode("utf-8", errors="strict"),
            "source_spans": [
                {"block_id": span.block_id, "start": span.start,
                 "end": span.end, "anchor": span.anchor}
                for span in hit.source_spans
            ],
            "dense_score": hit.dense_score,
            "lexical_score": hit.lexical_score,
            "fused_score": hit.fused_score,
            "rerank_score": hit.rerank_score,
        })
    queue = response.rerank_queue_seconds
    compute = response.rerank_compute_seconds
    return {
        "request_id": response.request_id,
        "snapshot_id": response.snapshot_id,
        "status": response.status,
        "retrieval_mode": response.retrieval_mode,
        "degraded": response.degraded,
        "degradation_reason": response.degradation_reason,
        "timings_ms": {
            "rerank_queue_ms": (
                queue * 1000.0 if queue is not None else None),
            "rerank_compute_ms": (
                compute * 1000.0 if compute is not None else None),
            "retrieval_ms": response.retrieval_ms,
            "reranking_ms": response.reranking_ms,
        },
        "hits": hits,
    }


def stage_search_response_wire(response, byte_ceiling):
    """Stage the outward 16.2 JSON document of the validated
    ``SearchResponse`` within the trusted positive transport byte
    ceiling, or return the one fixed content-free refusal with no
    staged bytes.

    ``response`` is the already validated outward projection of the
    reviewed search response projector and ``byte_ceiling`` the
    trusted positive transport byte ceiling received explicitly.
    Returns the staged :class:`SearchWireStaged` - one finite byte
    value, the complete strict UTF-8 JSON document of the explicit
    finite outward field set, the retrieval mode and the degradation
    contract at the top level, the observed rerank queue and compute
    values in milliseconds under the separate names in the bounded
    timings_ms object, the original excerpts as strict UTF-8 text
    with the exact code points, the ordered hits and anchored source
    spans, every present score including a genuine zero and the
    absent scores as null, and the authorized degradation reason
    only within the fixed stage contract - or the fixed
    :class:`SearchWireRefused` for a malformed DTO, an unsupported
    stage, invalid UTF-8, a detached source field, a non-finite
    score, an encoding failure or a document that cannot stay within
    the ceiling, all before any response bytes are released.
    """
    if type(byte_ceiling) is not int or byte_ceiling < 1:
        return _refused(REASON_CEILING)
    if type(response) is not sor.SearchResponse:
        return _refused(REASON_RESPONSE)
    if type(response.kind) is not str \
            or response.kind != sor.KIND_RESPONSE:
        return _refused(REASON_RESPONSE)
    request_id = response.request_id
    if type(request_id) is not str or not 1 <= len(request_id) <= 128:
        return _refused(REASON_RESPONSE)
    if type(response.snapshot_id) is not str \
            or not response.snapshot_id:
        return _refused(REASON_RESPONSE)
    if type(response.status) is not str \
            or response.status != sor.STATUS_SUCCESS:
        return _refused(REASON_RESPONSE)
    if type(response.hits) is not tuple:
        return _refused(REASON_RESPONSE)
    reason = _stage_refusal(response, len(response.hits))
    if reason is not None:
        return _refused(reason)
    reason = _preflight(response, byte_ceiling)
    if reason is not None:
        return _refused(reason)
    # The admitted document is bounded within the ceiling: the text
    # fields receive their exact strict UTF-8 admission only now.
    try:
        request_id.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        return _refused(REASON_TEXT)
    reason = _text_field(response.snapshot_id)
    if reason is not None:
        return _refused(reason)
    for hit in response.hits:
        reason = _hit_refusal(hit, byte_ceiling, response.retrieval_mode)
        if reason is not None:
            return _refused(reason)
    payload = _payload(response)
    try:
        encoded = json.dumps(
            payload, ensure_ascii=False, separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError):
        return _refused(REASON_TEXT)
    if len(encoded) > byte_ceiling:
        return _refused(REASON_CEILING)
    return SearchWireStaged(KIND_STAGED, encoded)
