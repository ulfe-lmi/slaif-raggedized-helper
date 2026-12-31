"""Synchronous maximum-shape warmup of a caller-owned resident reranker."""

from collections.abc import Callable

from . import native_tokenizers as native
from . import rerank_pair_admission as admission
from .private_rerank_forward import _check_end, forward_rerank_batch
from .private_rerank_operation import _confirm_device_completion, _interruption
from .tokenizer_session import Session, _MAX_PAIR_IDS, _PairEncoding


class RerankWarmupError(ValueError):
    """Content-free refusal to warm the resident model."""


def _encode_fixture(
    query: str, passage: str, definition: native.Definition, runtime: native.Runtime,
    pair_limit: int, end: float,
) -> _PairEncoding:
    session = Session((definition,), runtime, operation_end=end)
    interruption = None
    try:
        return session._encode_reranker_pair(query, passage, limit=pair_limit)
    except BaseException as error:
        if _interruption(error):
            interruption = error
        raise
    finally:
        try:
            session.close()
        except BaseException as error:
            if interruption is not None:
                raise interruption from None
            if _interruption(error):
                raise
            raise RerankWarmupError("reranker warmup tokenizer cleanup refused") from None


def warm_resident_reranker(
    *,
    query: str,
    passage: str,
    definition: native.Definition,
    runtime: native.Runtime,
    pair_limit: int,
    batch_ceiling: int,
    operation_end: int | float,
    model: object,
    framework: object,
    confirm_device_completion: Callable[[], bool],
) -> None:
    """Warm the loaded model with one trusted synthetic pair at the approved maximum.

    The resident caller supplies the original synthetic texts and stable admitted
    definition, runtime, model and framework bindings. It owns the startup end,
    device, serialization and recovery. The call closes its isolated tokenizer
    session before attempting device work and discards the raw forward scores.

    After any attempted forward, the observer must return literal True only if
    all possible device work is physically complete, even after expiry or
    interruption. RerankDeviceCompletionError, including as the cause of an
    interruption, requires the caller to retain device custody until recovery
    confirms physical completion. The resident warm callback must account for
    this signal before propagating it to a readiness owner that translates
    failures. Normal return describes this warmup only.
    """
    end = admission._operation_end_checked(operation_end)
    if (type(runtime) is not native.Runtime
            or type(pair_limit) is not int or not 1 <= pair_limit <= _MAX_PAIR_IDS
            or type(batch_ceiling) is not int or batch_ceiling not in (1, 2, 4, 8)
            or not callable(confirm_device_completion)):
        raise RerankWarmupError("reranker warmup configuration refused")
    admission._validate(definition, pair_limit, ())
    if (type(query) is not str or type(passage) is not str or not query or not passage
            or len(query) + len(passage) > admission._MAX_CHARS):
        raise RerankWarmupError("reranker warmup fixture refused")
    try:
        query.encode("utf-8")
        passage.encode("utf-8")
    except UnicodeEncodeError:
        raise RerankWarmupError("reranker warmup fixture refused") from None

    _check_end(end)
    encoded = _encode_fixture(query, passage, definition, runtime, pair_limit, end)
    # The session binds the encoding to the exact input and definition and
    # validates the returned IDs. Both the count and width must fill the limit.
    if encoded.count.count != pair_limit or len(encoded.ids) != pair_limit:
        raise RerankWarmupError("reranker warmup pair shape refused")
    sequences = (encoded.ids,) * batch_ceiling
    _check_end(end)

    interruption = None
    try:
        forward_rerank_batch(
            model, framework, sequences, operation_end=end, batch_ceiling=batch_ceiling,
        )
    except BaseException as error:
        if _interruption(error):
            interruption = error
        raise
    finally:
        _confirm_device_completion(confirm_device_completion, interruption)
    _check_end(end)
