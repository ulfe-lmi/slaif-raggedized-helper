"""Score one admitted private rerank operation with a resident local callable.

Run after the transport has acknowledged the collaborator's start. The
transport owner retains result delivery, timing and quiescence. This operation
uses the original owner's monotonic end for admission and cooperative batch
checks. A running batch may finish after cancellation or expiry, in which
case its output and every earlier score are withheld.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Mapping
from concurrent.futures import CancelledError
from dataclasses import dataclass, field
from sys import float_info
from time import monotonic as _monotonic
from types import MappingProxyType

from . import native_tokenizers as native
from . import rerank_pair_admission as admission
from . import rerank_wire as wire
from .rerank_local_transport import _OPERATION, AdmittedWork
from .rerank_request_ownership import Request

_UID = re.compile(r"uid:(0|[1-9][0-9]{0,9})")


class RerankScoringError(ValueError):
    """Fixed, content-free refusal from private scoring."""


class RerankScoringCancelled(RerankScoringError):
    """Cancellation was observed for the admitted operation."""

    def __init__(self) -> None:
        super().__init__("reranker scoring cancelled")


@dataclass(frozen=True, slots=True)
class ScoringPair:
    """The native-admitted ID, original texts and complete count observation."""

    pair_id: str = field(repr=False)
    query: str = field(repr=False)
    passage: str = field(repr=False)
    count: native.Count = field(repr=False)


@dataclass(frozen=True, slots=True)
class ScoredWork:
    """A complete association for the transport owner, with scores in pair order."""

    request: Request = field(repr=False)
    model_fingerprint: str = field(repr=False)
    tokenizer_fingerprint: str = field(repr=False)
    scores: Mapping[str, float] = field(repr=False)


def _check_work(work: AdmittedWork) -> None:
    if (type(work) is not AdmittedWork or type(work.request) is not Request
            or type(work.wire) is not wire.RerankWireRequest):
        raise RerankScoringError("reranker work refused")
    request, declared = work.request, work.wire
    owner = _UID.fullmatch(request.owner) if type(request.owner) is str else None
    wire._text(declared.request_id, 1, wire.MAX_ID_CHARS, "request id")
    if (owner is None or int(owner[1]) >= 2**32
            or type(request.operation) is not str or _OPERATION.fullmatch(request.operation) is None
            or type(request.request_id) is not str or len(request.request_id) > wire.MAX_ID_CHARS
            or request.request_id != declared.request_id):
        raise RerankScoringError("reranker work association refused")
    if (type(declared.deadline_seconds) not in (int, float)
            or not 0 < declared.deadline_seconds <= wire.MAX_DEADLINE_SECONDS
            or type(declared.pairs) is not tuple or not 1 <= len(declared.pairs) <= wire.MAX_PAIRS):
        raise wire.RerankWireError("malformed rerank request")
    # The transport owns the raw byte envelope. At the worker boundary the
    # typed carrier exposes only the decoded fields and their declared bounds.
    for pair in declared.pairs:
        if type(pair) is not wire.RerankWirePair:
            raise wire.RerankWireError("malformed pair sequence")
        wire._text(pair.pair_id, 1, wire.MAX_ID_CHARS, "pair id")
        wire._text(pair.query, 1, wire.MAX_TEXT_CHARS, "query value")
        wire._text(pair.passage, 1, wire.MAX_TEXT_CHARS, "passage value")


def _observe_end(end: float) -> None:
    if _monotonic() >= end:
        raise admission.PairOperationDeadline


def _observe_live(end: float, is_cancelled: Callable[[], bool]) -> None:
    _observe_end(end)
    try:
        cancelled = is_cancelled()
    except (CancelledError, InterruptedError):
        raise
    except Exception:
        cancelled = None
    _observe_end(end)
    if type(cancelled) is not bool:
        raise RerankScoringError("reranker cancellation observation refused")
    if cancelled:
        raise RerankScoringCancelled


def _finite_score(value: int | float) -> float:
    if type(value) in (int, float):
        try:
            converted = float(value)
        except OverflowError:
            converted = math.inf
        if math.isfinite(converted):
            return converted
    raise RerankScoringError("reranker score refused")


def _batch_scores(batch: tuple[ScoringPair, ...], rows: object) -> dict[str, float]:
    if type(rows) is not tuple or len(rows) != len(batch):
        raise RerankScoringError("reranker score association refused")
    expected = {pair.pair_id for pair in batch}
    scores = {}
    for row in rows:
        if type(row) is not tuple or len(row) != 2:
            raise RerankScoringError("reranker score association refused")
        pair_id, value = row
        if (type(pair_id) is not str or not 1 <= len(pair_id) <= wire.MAX_ID_CHARS
                or pair_id not in expected or pair_id in scores):
            raise RerankScoringError("reranker score association refused")
        scores[pair_id] = _finite_score(value)
    return {pair.pair_id: scores[pair.pair_id] for pair in batch}


def score_admitted_work(
    work: AdmittedWork,
    *,
    expected_model_fingerprint: str,
    definition: native.Definition,
    runtime: native.Runtime,
    pair_limit: int,
    batch_size: int,
    is_cancelled: Callable[[], bool],
    score_batch: Callable[[tuple[ScoringPair, ...]], tuple[tuple[str, int | float], ...]],
) -> ScoredWork:
    """Admit all pairs under ``work.deadline`` before calling ``score_batch``.

    Each call gets one nonempty immutable tuple of up to ``batch_size`` pairs
    in wire order. The callable returns a tuple of exact ``(pair_id, score)``
    tuples in any order, with exactly one finite built-in int or float per ID.
    ``is_cancelled`` is a zero-argument observer scoped to this work by the
    caller and returns an exact bool. Both callbacks run synchronously. The
    transport owner can pass ``result.request.operation`` and
    ``dict(result.scores)`` to its existing result delivery with its timings.
    """
    _check_work(work)
    request, declared = work.request, work.wire
    if (type(batch_size) is not int or batch_size not in (1, 2, 4, 8)
            or type(runtime) is not native.Runtime
            or not callable(is_cancelled) or not callable(score_batch)):
        raise RerankScoringError("reranker scoring configuration refused")
    admission._validate(definition, pair_limit, ())
    wire._fingerprint(expected_model_fingerprint, "model definition fingerprint")
    tokenizer_fingerprint = "sha256:" + admission.definition_fingerprint(definition)
    if (type(declared.model_fingerprint) is not str
            or declared.model_fingerprint != expected_model_fingerprint
            or type(declared.tokenizer_fingerprint) is not str
            or declared.tokenizer_fingerprint != tokenizer_fingerprint):
        raise RerankScoringError("reranker scoring identity mismatch")

    end = request.deadline
    if type(end) not in (int, float) or not 0 < end <= float_info.max:
        raise admission.PairOperationDeadline
    if end > _monotonic() + declared.deadline_seconds:
        raise RerankScoringError("reranker work association refused")
    _observe_live(end, is_cancelled)
    pairs = tuple((pair.pair_id, pair.query, pair.passage) for pair in declared.pairs)
    admitted = admission.admit_pairs(definition, runtime, pair_limit, pairs, operation_end=end)

    scores = {}
    for start in range(0, len(admitted), batch_size):
        batch = tuple(
            ScoringPair(pair.pair_id, pair.query, pair.passage, pair.count)
            for pair in admitted[start:start + batch_size]
        )
        _observe_live(end, is_cancelled)
        try:
            rows = score_batch(batch)
        except (CancelledError, InterruptedError):
            raise
        except Exception:
            rows = None
        _observe_live(end, is_cancelled)
        if rows is None:
            raise RerankScoringError("reranker batch scoring refused")
        scores.update(_batch_scores(batch, rows))

    completed = ScoredWork(request, expected_model_fingerprint, tokenizer_fingerprint,
                           MappingProxyType(scores))
    _observe_live(end, is_cancelled)
    return completed
