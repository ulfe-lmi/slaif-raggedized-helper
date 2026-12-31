"""Operation-scoped native encoding for a private resident reranker."""

from collections.abc import Callable, Iterator
from concurrent.futures import CancelledError
from contextlib import contextmanager
from dataclasses import fields

from . import native_tokenizers as native
from . import rerank_pair_admission as admission
from .private_rerank_forward import forward_rerank_batch
from .private_rerank_scoring import (
    RerankScoringError,
    ScoringPair,
    _check_work,
    _observe_live,
)
from .rerank_local_transport import AdmittedWork
from .tokenizer_session import Session, _MAX_PAIR_IDS


@contextmanager
def native_rerank_scorer(
    work: AdmittedWork,
    *,
    model,
    framework,
    definition: native.Definition,
    runtime: native.Runtime,
    pair_limit: int,
    batch_ceiling: int,
    is_cancelled: Callable[[], bool],
) -> Iterator[Callable[[tuple[ScoringPair, ...]], tuple[tuple[str, float], ...]]]:
    """Supply `score_batch` for one synchronous `score_admitted_work` call.

    The resident caller supplies independently admitted, stable model,
    framework and tokenizer bindings and uses the same work, definition,
    runtime, limits and cancellation observer in both calls. The tokenizer
    subprocess opens on the first batch and uses the original monotonic end.
    The caller retains physical device custody until all dispatched device
    work has completed, including after expiry, failure or interruption.
    The tokenizer cleanup only accounts for the tokenizer subprocess.
    """
    _check_work(work)
    if (type(runtime) is not native.Runtime or type(pair_limit) is not int
            or not 1 <= pair_limit <= _MAX_PAIR_IDS or type(batch_ceiling) is not int
            or batch_ceiling not in (1, 2, 4, 8) or not callable(is_cancelled)):
        raise RerankScoringError("reranker native scoring configuration refused")
    admission._validate(definition, pair_limit, ())
    end = admission._operation_end_checked(work.request.deadline)
    pairs = work.wire.pairs
    session = None
    next_pair = 0
    available = True

    def close() -> None:
        nonlocal available, session
        available = False
        owned, session = session, None
        if owned is not None:
            try:
                owned.close()
            except (CancelledError, InterruptedError):
                raise
            except Exception:
                pass
            else:
                return
            raise RerankScoringError("reranker native scoring cleanup refused")

    def close_after_failure() -> None:
        try:
            close()
        except Exception:
            # The primary failure or interruption retains its identity.
            pass

    def score_batch(batch: tuple[ScoringPair, ...]) -> tuple[tuple[str, float], ...]:
        nonlocal available, next_pair, session
        if not available:
            raise RerankScoringError("reranker native scoring context closed")
        available = False
        try:
            _observe_live(end, is_cancelled)
            if type(batch) is not tuple or not 1 <= len(batch) <= batch_ceiling:
                raise RerankScoringError("reranker native batch refused")
            stop = next_pair + len(batch)
            if stop > len(pairs) or any(
                type(pair) is not ScoringPair
                or any(type(text) is not str for text in (pair.pair_id, pair.query, pair.passage))
                or (pair.pair_id, pair.query, pair.passage)
                != (expected.pair_id, expected.query, expected.passage)
                for pair, expected in zip(batch, pairs[next_pair:stop], strict=True)
            ):
                raise RerankScoringError("reranker native batch association refused")
            if session is None:
                session = Session((definition,), runtime, operation_end=end)

            sequences = []
            for pair in batch:
                _observe_live(end, is_cancelled)
                encoded = session._encode_reranker_pair(pair.query, pair.passage, limit=pair_limit)
                # The session checks the exact input digest and pinned native
                # definition, and constructs the count from the actual encoding.
                count = pair.count
                if (type(count) is not native.Count
                        or any(type(getattr(count, field.name))
                               is not type(getattr(encoded.count, field.name))
                               for field in fields(native.Count))
                        or count != encoded.count
                        or type(encoded.ids) is not tuple
                        or not 1 <= len(encoded.ids) == count.count <= pair_limit):
                    raise RerankScoringError("reranker native count association refused")
                sequences.append(encoded.ids)

            _observe_live(end, is_cancelled)
            scores = forward_rerank_batch(
                model, framework, tuple(sequences), operation_end=end, batch_ceiling=batch_ceiling,
            )
            result = tuple(zip((pair.pair_id for pair in batch), scores, strict=True))
            if stop == len(pairs):
                close()
            _observe_live(end, is_cancelled)
        except BaseException:
            close_after_failure()
            raise

        next_pair = stop
        available = stop < len(pairs)
        return result

    try:
        yield score_batch
    except BaseException:
        close_after_failure()
        raise
    else:
        close()
