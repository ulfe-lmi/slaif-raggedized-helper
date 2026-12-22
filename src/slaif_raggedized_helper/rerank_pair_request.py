"""Source-owned rerank pair request bridge over one retained projection.

Composes the reviewed retained candidate projection
(rerank_candidate_projection), the exact native pair admission
(rerank_pair_admission.admit_pairs over the pinned tokenizer definition
and its runtime) and the strict private wire carrier (rerank_wire) into
one bounded private preparation for the final normal path (architecture
14.3, 14.4 and 16.6): the caller retains the held pin and freshly observes
current authorization at the actual worker exposure and release; this
bridge only binds the retained candidates, the exact observed counts and
one trusted worker request, and never dispatches.

For every member of the bounded fused prefix the preparation builds one
deterministic unique opaque pair ID bound to its retained candidate and
the request, preserves the original query, the exact rendered UTF-8 bytes
and the ordered correspondence, and counts the exact admitted order
through the existing native pair entry. The strict wire request and its
exact bytes carry exactly that correspondence, the observed definition
identity and the protected expected model; the returned immutable source
associations retain the exact immutable retained candidate - original
chunk, source and scope bytes included - the ordered original evidence
and each full observed Count for later ranking.

The supplied finite deadline is one local monotonic budget with one
absolute end: the end is verified before the native pair admission
starts, the actual remaining duration is computed as late as practical
before the final bounded serialization and carried by the wire, and the
end is verified again at the actual final release, so a late result is
refused with no wire result and no association. The optional trusted
absolute end on that same monotonic clock is supplied by the trusted
composition, never by request data: an elapsed or malformed end refuses
before any pair count, and a finite later end can only reduce the
computed end, clipping the existing native admission deadline and the
carried wire duration; default callers omit it and are unchanged.

Outcomes are typed and content-safe: an empty projection is a distinct
interaction without any pair count or wire exposure, yet the existing
native declaration and limit validation still applies before any result;
unsupported input sizes are typed bounds; and no truncation, selective
dropping or fallback follows a budget error - the existing
PairBudgetExceeded and PairValidationError propagate before any wire
result is made available. Refusal diagnostics are fixed words: they
contain no query or passage value.  No socket, model scoring, result
ordering, policy acquisition, worker dispatch, public route, deployment
or device.  RERANK-01 NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import time
from dataclasses import dataclass

from . import native_tokenizers as native
from . import rerank_candidate_projection as projection
from . import rerank_pair_admission as admission
from . import rerank_wire as wire

# Opaque pair ID: 5 + 48 = 53 characters, below both the admission and
# the wire identity ceilings.
PAIR_ID_KIND = 'source-owned-rerank-pair-id-v1'
PAIR_ID_PREFIX = 'rpr1-'
PAIR_ID_DIGEST_CHARS = 48
# The wire ceilings are the exact authorized bounds for the carried
# values; the text ceiling is a character bound, not a native token limit.
_TEXT_CHARS = wire.MAX_TEXT_CHARS
_PAIRS = wire.MAX_PAIRS
_ID_CHARS = wire.MAX_ID_CHARS
_DEADLINE = wire.MAX_DEADLINE_SECONDS
_FINGERPRINT = re.compile(r'sha256:[0-9a-f]{64}\Z')


def _monotonic():
    """The one local monotonic clock the budget is charged against."""
    return time.monotonic()


class PairRequestError(ValueError):
    """Content-safe refusal; never includes query or passage values."""


@dataclass(frozen=True)
class SourceAssociation:
    """One admitted pair retaining its exact immutable retained candidate
    and the full observed Count, in order."""

    pair_id: str
    candidate: projection.RerankCandidate
    query_sha256: str
    passage_sha256: str
    input_sha256: str
    count: native.Count


@dataclass(frozen=True)
class SourceOwnedPairRequest:
    """One strict wire request with its exact bytes and source associations."""

    request: wire.RerankWireRequest
    request_bytes: bytes
    request_bytes_sha256: str
    projection_id: str
    question: str
    question_sha256: str
    definition_fingerprint: str
    model_fingerprint: str
    limit: int
    associations: tuple[SourceAssociation, ...]


@dataclass(frozen=True)
class EmptySourceOwnedPairRequest:
    """The empty projection interaction: no pair count, no wire exposure."""

    projection_id: str
    question: str
    question_sha256: str
    definition_fingerprint: str
    model_fingerprint: str
    request_id: str
    deadline_seconds: float
    limit: int


def _refuse(word):
    raise PairRequestError(word)


def _pair_id(request_id, projection_value, candidate):
    """One deterministic unique opaque ID bound to the candidate and request."""
    body = json.dumps({
        'kind': PAIR_ID_KIND,
        'request_id': request_id,
        'projection_id': projection_value.projection_id,
        'ordinal': candidate.ordinal,
        'partition_id': candidate.partition_id,
        'chunk_id': candidate.chunk_id,
        'revision_id': candidate.revision_id,
        'representation_id': candidate.representation_id,
        'rendered_sha256': hashlib.sha256(candidate.rendered_bytes).hexdigest(),
    }, ensure_ascii=True, sort_keys=True, separators=(',', ':')).encode('utf-8')
    return PAIR_ID_PREFIX + hashlib.sha256(body).hexdigest()[:PAIR_ID_DIGEST_CHARS]


def _encode_request(request):
    """The exact deterministic request bytes carried by the wire."""
    body = {
        'request_id': request.request_id,
        'model_fingerprint': request.model_fingerprint,
        'tokenizer_fingerprint': request.tokenizer_fingerprint,
        'deadline_seconds': request.deadline_seconds,
        'pairs': [
            {'pair_id': pair.pair_id, 'query': pair.query, 'passage': pair.passage}
            for pair in request.pairs
        ],
    }
    return json.dumps(body, ensure_ascii=True, sort_keys=True,
                      separators=(',', ':')).encode('utf-8')


def _verified_bytes(request):
    """The exact wire bytes, checked by the qualified parser against the
    request they were built from."""
    raw = _encode_request(request)
    try:
        wire.check_envelope(raw)
        decoded = wire.decode_request(raw)
    except wire.RerankWireError:
        _refuse('wire envelope refused')
    if decoded != request:
        _refuse('wire byte mismatch')
    return raw


def _gate(projection_value, definition, runtime, limit, request_id,
          model_fingerprint, deadline_seconds):
    # The request-definition linkage is validated before any pair count or
    # wire result; the fixed words carry no query or passage value.
    if type(projection_value) is not projection.RerankCandidateProjection:
        _refuse('projection identity refused')
    # The existing native declaration and limit validation, even for the
    # empty interaction: typed content-free refusal, no native count.
    admission._validate(definition, limit, ())
    if type(runtime) is not native.Runtime:
        _refuse('model definition refused')
    if type(request_id) is not str or not 1 <= len(request_id) <= _ID_CHARS:
        _refuse('request identity refused')
    try:
        request_id.encode('utf-8', errors='strict')
    except UnicodeEncodeError:
        _refuse('request identity refused')
    if (type(model_fingerprint) is not str
            or _FINGERPRINT.fullmatch(model_fingerprint) is None):
        _refuse('model definition refused')
    if type(deadline_seconds) is bool or type(deadline_seconds) not in (int, float):
        _refuse('deadline budget refused')
    # Bounded comparison before float normalization: an arbitrarily large
    # integer or a non-finite value refuses without OverflowError.
    if not 0 < deadline_seconds <= _DEADLINE:
        _refuse('deadline budget refused')
    if len(projection_value.candidates) > _PAIRS:
        _refuse('pair count refused')
    return float(deadline_seconds)


def build_source_owned_pair_request(projection_value, definition, runtime, limit,
                                    request_id, model_fingerprint, deadline_seconds,
                                    operation_end=None):
    """Bind one retained projection to one trusted worker request.

    ``projection_value`` is the nominal projection returned by the fixed
    retained-query composition; ``definition`` and ``runtime`` are the
    exact trusted tokenizer and its execution seam; ``limit`` the trusted
    positive pair limit; ``request_id`` the server-generated request
    identity; ``model_fingerprint`` the protected expected model identity
    and ``deadline_seconds`` the finite remaining budget.
    ``operation_end`` is the optional trusted absolute end on the same
    local monotonic clock, supplied by the trusted composition: an
    elapsed or malformed end refuses with the fixed words before any
    pair count, and a finite later end can only reduce the computed
    end, clipping the existing native admission deadline and the
    carried wire duration; default callers omit it and are unchanged.

    The supplied budget is one local monotonic budget charged by the
    pairing and the serialization; the strict wire request carries the
    actual remaining time, and a late result is refused. Returns a
    SourceOwnedPairRequest with the strict wire request, its exact bytes
    and the immutable ordered source associations, or the distinct
    EmptySourceOwnedPairRequest for an empty projection (no pair count,
    no wire exposure). The existing typed PairBudgetExceeded and
    PairValidationError propagate before any wire result is made
    available; no truncation, selective dropping or fallback follows.
    """
    budget = _gate(projection_value, definition, runtime, limit, request_id,
                   model_fingerprint, deadline_seconds)
    start = _monotonic()
    end = start + budget
    if operation_end is not None:
        # One trusted absolute end on the same monotonic clock: an
        # elapsed or malformed end refuses before any pair count, and
        # a finite later end can only reduce the computed end.
        if (type(operation_end) is bool
                or type(operation_end) not in (int, float)):
            _refuse('deadline budget refused')
        if operation_end <= start:
            _refuse('deadline budget refused')
        try:
            absolute = float(operation_end)
        except OverflowError:
            _refuse('deadline budget refused')
        if not math.isfinite(absolute):
            _refuse('deadline budget refused')
        end = min(end, absolute)
    definition_fp = admission.definition_fingerprint(definition)
    if not projection_value.candidates:
        # The distinct empty interaction: no pair count, no wire exposure;
        # the end is verified at the actual final release.
        deadline = end - _monotonic()
        if deadline <= 0:
            _refuse('deadline budget exceeded')
        return EmptySourceOwnedPairRequest(
            projection_value.projection_id, projection_value.question,
            projection_value.question_sha256, definition_fp, model_fingerprint,
            request_id, deadline, limit)
    question = projection_value.question
    if not 1 <= len(question) <= _TEXT_CHARS:
        _refuse('pair text refused')
    pairs = []
    for candidate in projection_value.candidates:
        try:
            passage = candidate.rendered_bytes.decode('utf-8', errors='strict')
        except UnicodeDecodeError:
            _refuse('pair text refused')
        if not 1 <= len(passage) <= _TEXT_CHARS:
            _refuse('pair text refused')
        pairs.append((_pair_id(request_id, projection_value, candidate),
                      question, passage))
    if _monotonic() >= end:
        _refuse('deadline budget exceeded')
    # The pairing: the exact admitted order through the existing native
    # pair entry; its typed bounds propagate before any wire result.
    # The trusted absolute end, when supplied, clips the native
    # admission to that same end.
    if operation_end is not None:
        admitted = admission.admit_pairs(definition, runtime, limit, pairs,
                                          operation_end=end)
    else:
        admitted = admission.admit_pairs(definition, runtime, limit, pairs)
    wire_pairs = tuple(wire.RerankWirePair(entry.pair_id, entry.query,
                                           entry.passage) for entry in admitted)
    # The carried remaining duration is computed as late as practical,
    # before the final bounded serialization.
    deadline = end - _monotonic()
    if deadline <= 0:
        _refuse('deadline budget exceeded')
    request = wire.RerankWireRequest(
        request_id, model_fingerprint, 'sha256:' + definition_fp, deadline,
        wire_pairs)
    raw = _verified_bytes(request)
    question_sha = hashlib.sha256(question.encode('utf-8')).hexdigest()
    associations = []
    for candidate, entry in zip(projection_value.candidates, admitted):
        associations.append(SourceAssociation(
            entry.pair_id, candidate, question_sha,
            hashlib.sha256(entry.passage.encode('utf-8')).hexdigest(),
            entry.count.input_sha256, entry.count))
    if _monotonic() >= end:
        _refuse('deadline budget exceeded')
    return SourceOwnedPairRequest(
        request, raw, hashlib.sha256(raw).hexdigest(),
        projection_value.projection_id, question, question_sha,
        definition_fp, model_fingerprint, limit, tuple(associations))
