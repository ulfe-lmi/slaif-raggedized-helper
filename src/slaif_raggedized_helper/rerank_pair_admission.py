"""Bounded reranker pair admission over observed native counts.

The exact original query text and the selected rendered passage text are
bound to one pinned tokenizer artifact and its full definition, counted
under the native reranker_pair role with model-specific specials through
the ordinary isolated tokenizer session, and admitted only against the
trusted positive pair limit applied to the observed count. A passage's
index-time reserve is never an admission input: the runtime verifies the
actual pair, so an overlong pair yields a specific budget outcome, never a
silent cut or a reserve-based acceptance.

Outcomes are typed and content-safe:
- success: the exact ordered IDs with counted original inputs;
- PairOperationDeadline: the optional trusted monotonic operation end is
  elapsed or malformed at entry, or the exact end is reached before a
  pair is exposed or the admitted set is released; fixed words only.
- PairBudgetExceeded: distinct typed budget outcome naming the exact pair
  by ID and input digest together with the observed count and limit; the
  original values are preserved untouched for the caller;
- PairValidationError: invalid declaration or mismatched count, tokenizer
  identity or mode. An invalid observation type is refused without
  accessing attributes of a non-Count value.

The supplied sequence is sliced at most _MAX_BATCH + 1 elements and
frozen into one bounded ordered snapshot whose length is checked before
any worker starts, so every accepted pair is one of the declarations
validated at entry. Exact UTF-8 for the pair text, the
opaque pair ID and the tokenizer identity strings is validated before
the worker starts, mirroring the existing native_chunking checks. The
existing native session owns the total runtime bound, isolated worker
cleanup and scheduler cancellation: every refusal path closes the
session, and cancellation is propagated, never swallowed.

An optional trusted monotonic operation end clips the session's startup,
write, read and count deadlines to that same end and is re-verified
before each pair is exposed and before the admitted set is released, so
an elapsed or malformed end refuses with the fixed typed outcome before
the applicable process or native effect and no partial set is returned.
A native session refusal observed once the supplied end has actually
elapsed normalizes to that fixed typed outcome; unrelated native
failures keep the session refusal, cancellation is propagated, and the
final release check runs after the bounded cleanup.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import time
from dataclasses import dataclass

from . import native_tokenizers as native
from .tokenizer_session import Session

SERIALIZATION = 'utf8-json-v1;no-truncation;no-padding;special-tokens'
_MAX_BATCH = 4096
_MAX_CHARS = 100_000
_MAX_COUNT = 200_000
_REASONS = ('definition', 'limit', 'batch', 'pair', 'mode', 'input', 'count')


def _monotonic():
    """The same monotonic clock the session uses; tests substitute a script."""
    return time.monotonic()


class PairAdmissionError(ValueError):
    """Content-safe refusal; never includes source content or private paths."""


class PairBudgetExceeded(PairAdmissionError):
    """Observed pair count exceeds the trusted positive pair limit."""

    def __init__(self, index, pair_id, input_sha256, observed, limit):
        super().__init__('reranker pair budget exceeded')
        self.index = index
        self.pair_id = pair_id
        self.input_sha256 = input_sha256
        self.observed = observed
        self.limit = limit


class PairValidationError(PairAdmissionError):
    """Invalid declaration or mismatched count, tokenizer identity or mode."""

    def __init__(self, reason, index=None, pair_id=None):
        if reason not in _REASONS:
            raise PairAdmissionError('reranker pair validation refused')
        super().__init__('reranker pair validation refused')
        self.reason = reason
        self.index = index
        self.pair_id = pair_id


class PairOperationDeadline(PairAdmissionError):
    """Supplied monotonic operation end elapsed, malformed or reached."""

    def __init__(self):
        super().__init__('reranker pair operation deadline exceeded')


@dataclass(frozen=True)
class AdmittedPair:
    """One admitted pair: exact ordered ID, counted original inputs, full Count."""

    pair_id: str
    query: str
    passage: str
    count: native.Count


def definition_fingerprint(definition) -> str:
    """Version-1 definition identity, aligned with native_chunking's fingerprint."""
    body = {'version': 1, 'artifact_sha256': definition.sha256,
            'backend_version': definition.backend_version, 'role': definition.role,
            'model_revision': definition.model_revision,
            'preprocessing': definition.preprocessing, 'mode': 'pair',
            'serialization': SERIALIZATION}
    raw = json.dumps(body, ensure_ascii=True, sort_keys=True, separators=(',', ':'),
                     allow_nan=False).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()


def _input_digest(query, passage) -> str:
    # Exact session serialization; the array order (query first, passage second)
    # is significant.
    return hashlib.sha256(json.dumps([query, passage], ensure_ascii=True,
                                     separators=(',', ':')).encode('utf-8')).hexdigest()


def _operation_end_checked(operation_end):
    """Refuse an elapsed or malformed trusted monotonic end before any effect."""
    if type(operation_end) not in (int, float) or operation_end <= _monotonic():
        raise PairOperationDeadline
    try:
        end = float(operation_end)
    except OverflowError:
        raise PairOperationDeadline from None
    if not math.isfinite(end):
        raise PairOperationDeadline
    return end


def _validate(definition, limit, snapshot):
    if (type(definition) is not native.Definition or definition.role != 'reranker_pair'
            or definition.backend_version != '0.21.4' or type(definition.sha256) is not str
            or not re.fullmatch('[0-9a-f]{64}', definition.sha256)
            or any(type(x) is not str or not 1 <= len(x) <= 256
                   for x in (definition.model_revision, definition.preprocessing))):
        raise PairValidationError('definition')
    try:
        definition.model_revision.encode('utf-8', errors='strict')
        definition.preprocessing.encode('utf-8', errors='strict')
    except UnicodeEncodeError:
        raise PairValidationError('definition') from None
    if type(limit) is not int or not 1 <= limit <= _MAX_COUNT:
        raise PairValidationError('limit')
    seen = set()
    for item in snapshot:
        if type(item) is not tuple or len(item) != 3:
            raise PairValidationError('pair')
        pair_id, query, passage = item
        if (type(pair_id) is not str or not 1 <= len(pair_id) <= 256 or pair_id in seen
                or type(query) is not str or type(passage) is not str
                or len(query) + len(passage) > _MAX_CHARS):
            raise PairValidationError('pair')
        try:
            pair_id.encode('utf-8', errors='strict')
            query.encode('utf-8', errors='strict')
            passage.encode('utf-8', errors='strict')
        except UnicodeEncodeError:
            raise PairValidationError('pair') from None
        seen.add(pair_id)


def _mismatch_reason(count, definition, query, passage) -> str:
    # Only reached after the caller's type gate verified a native.Count with
    # an in-range integer count; an invalid observation type never reaches
    # the attribute access below.
    if (count.artifact_sha256, count.backend_version, count.role,
            count.model_revision, count.preprocessing) != (definition.sha256,
            definition.backend_version, definition.role, definition.model_revision,
            definition.preprocessing):
        return 'definition'
    if count.mode != 'pair' or count.serialization != SERIALIZATION:
        return 'mode'
    if count.input_sha256 != _input_digest(query, passage):
        return 'input'
    return 'count'


def admit_pairs(definition, runtime, limit, pairs, operation_end=None):
    """Bounded all-or-nothing admission of an ordered reranker pair sequence.

    ``pairs`` is an ordered sequence of ``(pair_id, query, passage)``. The
    sequence is sliced at most ``_MAX_BATCH + 1`` elements and frozen into
    one bounded ordered snapshot whose length is checked before any worker
    starts, so every accepted pair is one of the declarations validated at
    entry. On success returns the exact ordered IDs with counted original
    inputs; on budget overrun or validation mismatch it raises before any
    accepted set is returned. The owned native session is closed on every
    exit path.

    ``operation_end`` is an optional trusted end on the same monotonic
    clock the session uses. An elapsed or malformed end refuses with
    ``PairOperationDeadline`` before any worker or native effect; a valid
    end clips the session's startup, write, read and count deadlines to
    that same end, and the exact deadline is verified before exposing
    each pair and before releasing the admitted set, so admitting one
    pair before the end never grants another pair a fresh budget; the
    final release check runs after the bounded cleanup, and a native
    session refusal observed once the supplied end has actually elapsed
    normalizes to the fixed typed outcome while unrelated native
    failures and cancellation are preserved. Default callers omit it and
    are unchanged.
    """
    if type(pairs) not in (list, tuple):
        raise PairValidationError('batch')
    snapshot = tuple(pairs[:_MAX_BATCH + 1])
    if not 1 <= len(snapshot) <= _MAX_BATCH:
        raise PairValidationError('batch')
    _validate(definition, limit, snapshot)
    end = None
    if operation_end is not None:
        end = _operation_end_checked(operation_end)
    args = ((definition,), runtime) if end is None else ((definition,), runtime, end)
    admitted = []
    try:
        with Session(*args) as session:
            for index, (pair_id, query, passage) in enumerate(snapshot):
                if end is not None and _monotonic() >= end:
                    raise PairOperationDeadline
                count = session.count('reranker_pair', query, passage)
                if (type(count) is not native.Count or type(count.count) is not int
                        or not 0 <= count.count <= _MAX_COUNT):
                    raise PairValidationError('count', index, pair_id)
                expected = (definition.sha256, definition.backend_version,
                            definition.role, definition.model_revision,
                            definition.preprocessing, _input_digest(query, passage),
                            'pair', SERIALIZATION)
                if ((count.artifact_sha256, count.backend_version, count.role,
                     count.model_revision, count.preprocessing, count.input_sha256,
                     count.mode, count.serialization) != expected):
                    raise PairValidationError(_mismatch_reason(count, definition, query,
                                                               passage), index, pair_id)
                if count.count > limit:
                    raise PairBudgetExceeded(index, pair_id, count.input_sha256,
                                             count.count, limit)
                admitted.append(AdmittedPair(pair_id, query, passage, count))
    except native.TokenizerError:
        # A session refusal after the supplied end actually elapsed is the
        # typed deadline outcome; unrelated native failures are preserved.
        if end is not None and _monotonic() >= end:
            raise PairOperationDeadline from None
        raise
    if end is not None and _monotonic() >= end:
        raise PairOperationDeadline
    return tuple(admitted)


def admit_pair(definition, runtime, limit, pair_id, query, passage):
    """Admit one exact pair under the trusted positive limit."""
    return admit_pairs(definition, runtime, limit, ((pair_id, query, passage),))[0]
