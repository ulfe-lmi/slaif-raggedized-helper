"""Bounded outward staging of the explicit 16.3 complete answer JSON
over the reviewed private answer result candidate.

One private bounded handoff between the reviewed answer result
projector (``private_online_answer_result``) and the later transport
owner: it consumes the already projected candidate - the trusted
server request and the immutable snapshot identity already bound by
the projector - and stages one complete strict UTF-8 JSON document of
the explicit 16.3 field set, or one bounded fixed content-free
refusal.  The answered output keeps the actual validated text and the
ordered server citation associations: each citation carries its
short ID, the admitted document and immutable revision, the bounded
title and the genuine version association, the original offsets as
the exact native block span and the existing server-owned source
path for its exact revision and original span.  The approved private stage
enters the document as the established external application
retrieval label of the reviewed search result owner, with the
coherent degradation information: the fixed RRF-only degradation
reason only for the fixed RRF-only stage, and the fixed successful
status labels.  The insufficient
outcome keeps its distinct successful no-answer shape: the fixed
insufficient status, an explicitly absent answer, no citations and no
fabricated evidence, with the fixed observed reason only as a
limitation.  The typed upstream provider failure is not staged here:
it remains eligible for the already reviewed fixed refusal
projection.

The answered candidate carries the checked same-request Gateway
token observations when available. Each count retains its exact
value, including zero, or explicit absence (null). No-answer
outcomes carry explicit absence for usage, and all outcomes carry
checked stage timings with explicit absence for unavailable intervals.

Safety structure:

1. the trusted positive transport byte ceiling is an ``int`` of at
   least one, received explicitly;
2. the candidate is re-admitted field for field with exact types and
   without any encoding work: the exact projected candidate shape and
   string kind, the bounded request identity, the canonical snapshot
   identity, the bounded answer text, the released citation tuple
   and its allocated short-ID domain, bounded identifiers, offsets
   and the source-path reference bound to the citation revision,
   the approved private stage with its exact string or absent
   degradation combination, and the fixed insufficient string or
   absent reason with the exact empty citation tuple;
3. the byte ceiling guards the pre-encoding work: the aggregate
   lower bound over the fixed top-level, citation, span, usage and
   timings structure and the nominal field sizes is checked before
   any source text or citation list is materialized, so an
   overlarge admitted candidate refuses without the list work;
4. the admitted text fields then receive their exact strict UTF-8
   admission, the standard compact ``json`` encoding (compact
   separators, strict UTF-8 text, no ASCII escaping, NaN and
   Infinity disabled) materializes the admitted document, with any
   ordinary encoding error yielding one fixed content-free refusal
   and the complete encoded document within the ceiling.

This scope performs no registry change, source read, model process
or route publication: the final owner stages the successful wire
result before committing all matching source addresses, under the
original end and current terminal authority.  All synthetic and
offline.  Baseline NOT_RUN. DHA NONE.
"""

import json
import re
from dataclasses import dataclass

from . import citation_registry as cr
from . import private_evidence_generation as pegen
from . import private_online_answer_result as ar
from . import private_online_search_result as sres
from . import rerank_result_ordering as ordering

__all__ = ("AnswerWireRefused", "AnswerWireStaged",
           "stage_answer_response_wire")

KIND_STAGED = "STAGED"
KIND_REFUSED = "REFUSED"

# The fixed content-free refusal reasons: a fixed input-free
# vocabulary, so candidate bytes cannot supply a diagnostic.
REASON_CANDIDATE = "answer candidate refused"
REASON_STAGE = "answer stage refused"
REASON_TEXT = "answer text refused"
REASON_CEILING = "answer ceiling refused"

# The fixed 16.3 successful status labels.
STATUS_ANSWERED = "answered"
STATUS_INSUFFICIENT = "insufficient_evidence"
STATUS_CLARIFICATION = "clarification_required"

# The fixed observed insufficient-evidence reasons of the reviewed
# pack owner and guarded consumer, plus the fixed outward limitation
# label of the bounded clarification-required outcome.
_INSUFFICIENT_REASONS = frozenset({
    "span insufficient", "ceiling exceeded", "bound insufficient",
    "insufficient-evidence", "unresolved_referent",
})

# The established fixed stage label and degradation reason
# combinations of the reviewed retained rerank stage.
_STAGE_REASONS = {
    ordering.KIND_RERANKED: frozenset(),
    ordering.KIND_RRF_ONLY: frozenset(
        {"reranker unavailable", "deadline exceeded"}),
}

# The canonical retained snapshot identity.
_SNAPSHOT_ID_RE = re.compile(r"sha256:[0-9a-f]{64}")

# The existing server-owned source reference: one fixed prefix over
# the exact immutable revision and the bounded 64-hex span ID, with
# the embedded canonical revision captured for the citation binding.
_SOURCE_PATH_RE = re.compile(
    r"/v1/sources/(sha256:[0-9a-f]{64})/spans/[0-9a-f]{64}")

# The allocated short-ID domain of the reviewed citation proposal:
# the exact labels E1 through E16, the reviewed proposal bound.
_SHORT_ID_RE = re.compile(r"E([1-9][0-9]?)")

_TOP_KEYS = ("request_id", "snapshot_id", "status", "answer",
             "citations", "retrieval_mode", "degraded", "limitations",
             "usage", "timings_ms")
_CITATION_KEYS = ("id", "document_id", "document_revision", "title",
                  "product_version", "source_spans", "source_path")
_SPAN_KEYS = ("block_id", "start", "end")
_USAGE_KEYS = ("source", "input_tokens", "output_tokens")
_TIMING_KEYS = ("retrieval", "reranking", "generation")


def _object_floor(keys):
    """The exact structural byte size of one JSON object holding
    ``keys`` with the smallest possible values: the quotes and
    colons of the fixed key names, the separators and the braces."""
    return 2 + sum(len(key) + 3 for key in keys) + (len(keys) - 1)


_TOP_FLOOR = _object_floor(_TOP_KEYS)
_CITATION_FLOOR = _object_floor(_CITATION_KEYS)
_SPAN_FLOOR = _object_floor(_SPAN_KEYS)
_USAGE_FLOOR = _object_floor(_USAGE_KEYS)
_TIMING_FLOOR = _object_floor(_TIMING_KEYS)
# The fixed objects with one null value per key.
_ABSENT_USAGE_SIZE = _USAGE_FLOOR + 3 * 4
_ABSENT_TIMING_SIZE = _TIMING_FLOOR + 3 * 4


@dataclass(frozen=True, slots=True)
class AnswerWireStaged:
    """One staged outward byte value: the complete strict UTF-8 JSON
    document of the 16.3 answer result, within the trusted transport
    byte ceiling."""

    kind: str
    payload: bytes


@dataclass(frozen=True, slots=True)
class AnswerWireRefused:
    """The bounded fixed content-free refusal: no staged bytes and no
    candidate value, key, path or text content."""

    kind: str
    reason: str


def _refused(reason):
    return AnswerWireRefused(KIND_REFUSED, reason)


def _int_digits_lb(value):
    """A lower bound on the decimal digit count of a non-negative
    int from its bit length, without converting the integer: the
    fraction 0.30102 lies strictly below log10(2), so the bound
    never exceeds the true digit count."""
    if value < 10:
        return 1
    return (value.bit_length() - 1) * 30102 // 100000 + 1


def _nominal_size(value):
    """A lower bound on the encoded size of one nominal value,
    computable without materializing it: each string character
    encodes to at least one strict UTF-8 byte, each integer
    contributes its bracketed decimal digit count and each absent
    observation its exact null; a malformed nominal value
    contributes nothing here, and the detailed admission rejects its
    shape."""
    if value is None:
        return 4
    if type(value) is bool:
        return 4 if value else 5
    if type(value) is int:
        if value < 0:
            return _int_digits_lb(-value) + 1
        return _int_digits_lb(value)
    if type(value) is str:
        return 2 + len(value)
    return 0


def _bounded_str(value, limit):
    # The bounded string shape admission, without any exception
    # flow; the dedicated strict UTF-8 phase owns the encoding
    # outcomes of every admitted text field.
    return type(value) is str and 1 <= len(value) <= limit


def _admitted_short_id(short_id):
    # The existing allocated short-ID domain against the current
    # registry bound: only the exact labels E1 through
    # E<MAX_PROPOSAL>, in their canonical form.
    if type(short_id) is not str:
        return False
    match = _SHORT_ID_RE.fullmatch(short_id)
    if match is None:
        return False
    return 1 <= int(match.group(1)) <= cr.MAX_PROPOSAL


def _admit_binding(candidate, reason):
    if type(candidate.request_id) is not str \
            or not 1 <= len(candidate.request_id) <= cr.MAX_REQUEST_ID:
        return reason
    if type(candidate.snapshot_id) is not str \
            or _SNAPSHOT_ID_RE.fullmatch(candidate.snapshot_id) is None:
        return reason
    return None


def _admit_citation(citation):
    # The field-for-field exact-type re-admission of one released
    # citation candidate, before any decoding or encoding work.
    if type(citation) is not ar.AnswerCitationCandidate:
        return REASON_CANDIDATE
    if not _admitted_short_id(citation.short_id):
        return REASON_CANDIDATE
    if not _bounded_str(citation.document_id, cr.MAX_DOCUMENT_ID):
        return REASON_CANDIDATE
    if type(citation.revision_id) is not str \
            or _SNAPSHOT_ID_RE.fullmatch(citation.revision_id) is None:
        return REASON_CANDIDATE
    if not _bounded_str(citation.title, 256):
        return REASON_CANDIDATE
    if citation.version is not None \
            and not _bounded_str(citation.version, 256):
        return REASON_CANDIDATE
    if not _bounded_str(citation.block_id, cr.MAX_BLOCK_ID):
        return REASON_CANDIDATE
    start = citation.start
    end = citation.end
    if type(start) is not int or type(end) is not int:
        return REASON_CANDIDATE
    if not 0 <= start < end <= cr.MAX_BLOCK_CHARS:
        return REASON_CANDIDATE
    match = _SOURCE_PATH_RE.fullmatch(citation.source_path) \
        if type(citation.source_path) is str else None
    if match is None or match.group(1) != citation.revision_id:
        return REASON_CANDIDATE
    return None


def _admit(candidate):
    # The field-for-field exact-type re-admission of the projected
    # candidate, before any decoding or encoding work.
    if type(candidate) is ar.AnswerResultCandidate:
        if type(candidate.kind) is not str \
                or candidate.kind != ar.KIND_ANSWERED:
            return REASON_CANDIDATE
        reason = _admit_binding(candidate, REASON_CANDIDATE)
        if reason is not None:
            return reason
        usage = candidate.usage
        if usage is not None and (
            type(usage) is not pegen.EvidenceUsageObservation
            or not usage.is_valid_for(candidate.request_id)
        ):
            return REASON_CANDIDATE
        if type(candidate.answer) is not str \
                or not 1 <= len(candidate.answer) \
                <= pegen.MAX_ANSWER_CHARS:
            return REASON_CANDIDATE
        citations = candidate.citations
        if type(citations) is not tuple \
                or not 1 <= len(citations) <= cr.MAX_PROPOSAL:
            return REASON_CANDIDATE
        for citation in citations:
            reason = _admit_citation(citation)
            if reason is not None:
                return reason
        stage_kind = candidate.stage_kind
        if (type(stage_kind) is not str
                or stage_kind not in _STAGE_REASONS):
            return REASON_STAGE
        reason = candidate.degradation_reason
        if reason is None:
            if stage_kind != ordering.KIND_RERANKED:
                return REASON_STAGE
        elif type(reason) is not str \
                or reason not in _STAGE_REASONS[stage_kind]:
            return REASON_STAGE
        if not ar._admit_timings(
                candidate.query_timing, candidate.generation_timing,
                candidate.request_id, candidate.snapshot_id, stage_kind):
            return REASON_CANDIDATE
        return None
    if type(candidate) is ar.InsufficientResultCandidate:
        if type(candidate.kind) is not str \
                or candidate.kind != ar.KIND_INSUFFICIENT:
            return REASON_CANDIDATE
        reason = _admit_binding(candidate, REASON_CANDIDATE)
        if reason is not None:
            return reason
        if candidate.reason is not None \
                and (type(candidate.reason) is not str
                     or candidate.reason not in _INSUFFICIENT_REASONS):
            return REASON_CANDIDATE
        # The distinct successful no-answer shape: the exact empty
        # citation tuple and no fabricated evidence.
        if type(candidate.citations) is not tuple \
                or len(candidate.citations) != 0:
            return REASON_CANDIDATE
        return None
    # The typed upstream provider failure and the projected refusal
    # are not staged here: they remain eligible for the already
    # reviewed fixed refusal projection.
    return REASON_CANDIDATE


def _citation_size(citation):
    # The bounded encoded size of one citation object and its exact
    # single native span, computable without materializing the list.
    version = citation.version
    return (
        _CITATION_FLOOR
        + (2 + len(citation.short_id))
        + (2 + len(citation.document_id))
        + (2 + len(citation.revision_id))
        + _nominal_size(citation.title)
        + _nominal_size(version)
        + 2 + _SPAN_FLOOR + (2 + len(citation.block_id))
        + _nominal_size(citation.start)
        + _nominal_size(citation.end)
        + (2 + len(citation.source_path))
    )


def _preflight(candidate, byte_ceiling):
    # The finite structural lower bound, proven before any source
    # text or citation list is materialized: the fixed object and
    # array floors plus the nominal admitted field sizes, with the
    # exact usage and timings sizes and the fixed
    # status and stage sizes.
    if type(candidate) is ar.AnswerResultCandidate:
        citations = candidate.citations
        size = (
            _TOP_FLOOR
            + (2 + len(candidate.request_id))
            + (2 + len(candidate.snapshot_id))
            + (2 + len(STATUS_ANSWERED))
            + (2 + len(candidate.answer))
            + 2 + (len(citations) - 1)
            + sum(_citation_size(citation) for citation in citations)
            + (2 + len(_retrieval_mode(candidate.stage_kind)))
            + _nominal_size(
                candidate.stage_kind == ordering.KIND_RRF_ONLY)
            + 2
            + sum(
                2 + len(limitation)
                for limitation in (
                    (candidate.degradation_reason,)
                    if candidate.degradation_reason is not None else ())
            )
            + _usage_size(candidate.usage)
            + _TIMING_FLOOR + sum(
                4 if elapsed is None else len(str(elapsed))
                for elapsed in _elapsed_milliseconds(candidate)
            )
        )
    else:
        reason = candidate.reason
        status = (STATUS_CLARIFICATION
                  if reason == ar.CLARIFICATION_LIMITATION
                  else STATUS_INSUFFICIENT)
        size = (
            _TOP_FLOOR
            + (2 + len(candidate.request_id))
            + (2 + len(candidate.snapshot_id))
            + (2 + len(status))
            + 4
            + 2
            + 4
            + 4
            + 2
            + sum(
                2 + len(limitation)
                for limitation in ((reason,) if reason is not None else ())
            )
            + _ABSENT_USAGE_SIZE
            + _ABSENT_TIMING_SIZE
        )
    return size <= byte_ceiling


def _usage_absent():
    return {"source": None, "input_tokens": None,
            "output_tokens": None}


def _usage_size(usage):
    if usage is None:
        return _ABSENT_USAGE_SIZE
    # Admission bounds each decimal conversion to at most 19 digits.
    return _USAGE_FLOOR + len('"gateway"') + sum(
        4 if count is None else len(str(count))
        for count in (usage.input_tokens, usage.output_tokens)
    )


def _timings_absent():
    # The explicit absence of the unavailable stage observations:
    # no estimate and no timing from another operation.
    return {"retrieval": None, "reranking": None, "generation": None}


def _elapsed_milliseconds(candidate):
    """Truncate the admitted nanosecond observations to whole milliseconds."""
    query_timing = candidate.query_timing
    generation_timing = candidate.generation_timing
    return (
        None if query_timing is None else query_timing.retrieval_ns // 1_000_000,
        None if query_timing is None or query_timing.reranking_ns is None
        else query_timing.reranking_ns // 1_000_000,
        None if generation_timing is None else generation_timing.generation_ns // 1_000_000,
    )


def _retrieval_mode(stage_kind):
    # The established external application retrieval label of the
    # reviewed search result owner for the approved private stage.
    if stage_kind == ordering.KIND_RERANKED:
        return sres.MODE_RERANKED
    return sres.MODE_RRF_ONLY


def _payload(candidate):
    if type(candidate) is ar.AnswerResultCandidate:
        citations = [
            {
                "id": citation.short_id,
                "document_id": citation.document_id,
                "document_revision": citation.revision_id,
                "title": citation.title,
                "product_version": citation.version,
                "source_spans": [{
                    "block_id": citation.block_id,
                    "start": citation.start,
                    "end": citation.end,
                }],
                "source_path": citation.source_path,
            }
            for citation in candidate.citations
        ]
        reason = candidate.degradation_reason
        usage = candidate.usage
        return {
            "request_id": candidate.request_id,
            "snapshot_id": candidate.snapshot_id,
            "status": STATUS_ANSWERED,
            "answer": candidate.answer,
            "citations": citations,
            "retrieval_mode": _retrieval_mode(candidate.stage_kind),
            "degraded": candidate.stage_kind == ordering.KIND_RRF_ONLY,
            "limitations": [reason] if reason is not None else [],
            "usage": _usage_absent() if usage is None else {
                "source": "gateway",
                "input_tokens": usage.input_tokens,
                "output_tokens": usage.output_tokens,
            },
            "timings_ms": dict(zip(_TIMING_KEYS, _elapsed_milliseconds(candidate), strict=True)),
        }
    reason = candidate.reason
    status = (STATUS_CLARIFICATION
              if reason == ar.CLARIFICATION_LIMITATION
              else STATUS_INSUFFICIENT)
    return {
        "request_id": candidate.request_id,
        "snapshot_id": candidate.snapshot_id,
        "status": status,
        "answer": None,
        "citations": [],
        "retrieval_mode": None,
        "degraded": None,
        "limitations": [reason] if reason is not None else [],
        "usage": _usage_absent(),
        "timings_ms": _timings_absent(),
    }


def stage_answer_response_wire(candidate, byte_ceiling):
    """Stage the outward 16.3 JSON document of the projected answer
    result within the trusted positive transport byte ceiling, or
    return the one bounded fixed content-free refusal with no staged
    bytes.

    ``candidate`` is the already projected reviewed private answer
    result candidate - the answered candidate with its actual
    validated text and ordered server citation associations, or the
    insufficient candidate with its distinct successful no-answer
    shape - and ``byte_ceiling`` the trusted positive transport
    byte ceiling received explicitly.  Returns the staged
    :class:`AnswerWireStaged` - one finite byte value, the complete
    strict UTF-8 JSON document of the explicit 16.3 field set - or
    the fixed :class:`AnswerWireRefused` for a malformed candidate,
    an unapproved stage or degradation combination, an unavailable
    text field, a provider failure or projected refusal, an encoding
    failure or a document that cannot stay within the ceiling, all
    before any candidate bytes are released.
    """
    if type(byte_ceiling) is not int or byte_ceiling < 1:
        return _refused(REASON_CEILING)
    reason = _admit(candidate)
    if reason is not None:
        return _refused(reason)
    if not _preflight(candidate, byte_ceiling):
        return _refused(REASON_CEILING)
    # The admitted text fields receive their exact strict UTF-8
    # admission only now, before the document is materialized.
    try:
        candidate.request_id.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        return _refused(REASON_TEXT)
    if type(candidate) is ar.AnswerResultCandidate:
        try:
            candidate.answer.encode("utf-8", errors="strict")
        except UnicodeEncodeError:
            return _refused(REASON_TEXT)
    if type(candidate) is ar.AnswerResultCandidate:
        for citation in candidate.citations:
            for value in (citation.short_id, citation.document_id,
                          citation.title, citation.block_id,
                          citation.source_path):
                try:
                    value.encode("utf-8", errors="strict")
                except UnicodeEncodeError:
                    return _refused(REASON_TEXT)
            if citation.version is not None:
                try:
                    citation.version.encode("utf-8", errors="strict")
                except UnicodeEncodeError:
                    return _refused(REASON_TEXT)
    try:
        encoded = json.dumps(
            _payload(candidate), ensure_ascii=False,
            separators=(",", ":"), allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError):
        return _refused(REASON_TEXT)
    if len(encoded) > byte_ceiling:
        return _refused(REASON_CEILING)
    return AnswerWireStaged(KIND_STAGED, encoded)
