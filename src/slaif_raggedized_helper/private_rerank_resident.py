"""Synchronous ownership of one caller-supplied private reranker."""

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from threading import Lock
from typing import Literal

from . import native_tokenizers as native
from . import rerank_pair_admission as admission
from .private_rerank_operation import (
    RerankDeviceCompletionError,
    _interruption,
    _settle_stopped,
    run_resident_rerank_operation,
)
from .private_rerank_warmup import warm_resident_reranker
from .rerank_local_transport import _FINGERPRINT, AdmittedWork, RerankLocalTransport
from .rerank_request_ownership import CLOSED, Refused, Request


class RerankResidentError(ValueError):
    """Content-free refusal from the resident lifecycle."""


def _completion_uncertain(error: BaseException) -> bool:
    return isinstance(error, RerankDeviceCompletionError) or isinstance(
        error.__cause__, RerankDeviceCompletionError,
    )


def _still_held(transport: RerankLocalTransport, request: Request) -> bool:
    owner = transport._owner
    with owner._lock:
        slot = owner._slots.get(request.operation)
        return (
            slot is not None
            and slot["request"] is request
            and request.operation in owner._inflight
        )


class RerankResident:
    """Serialize warmup, one acknowledged score, recovery and release.

    A concurrent action is refused immediately. Close reports busy as False
    and the other actions raise RerankResidentError.

    The caller exclusively controls the stable loaded bindings, physical
    lease, bounded completion observers and serving lifecycle. Wire this
    warm callback only into the bound transport's serving scope. Publish
    readiness only from current, successful observations.

    The external consumer holds each original handoff until start is
    acknowledged. A resident or operation refusal before claim leaves that
    admission with the consumer. It may present the exact untouched handoff
    later within its original end and serving scope. To abandon untouched
    work, it uses exact abnormal settlement for acknowledged running work
    or stop acknowledgement after cancellation or expiry and start
    acknowledgement. It must coordinate this with the sole consumer so
    the handoff cannot also enter scoring. A submitted operation with
    uncertain completion belongs to this resident until recovery.

    On uncertainty, including an interruption with a completion error as
    its cause, the caller withdraws serving readiness and stops feeding
    admissions. It invalidates any cached transport or serving observation
    and drains untouched work through the existing consumer and transport.
    Recovery checks physical completion before releasing the held slot.
    It leaves the resident cold. Serving again requires a fresh successful
    warm observation within the original startup end or a new resident
    after this one and its transport are released. Listener closure and
    transport observations supply no evidence of physical completion.
    """

    def __init__(
        self,
        *,
        model: object,
        framework: object,
        expected_model_fingerprint: str,
        definition: native.Definition,
        runtime: native.Runtime,
        pair_limit: int,
        batch_ceiling: int,
        startup_end: int | float,
        warm_query: str,
        warm_passage: str,
        confirm_device_completion: Callable[[], bool],
    ) -> None:
        if (type(expected_model_fingerprint) is not str
                or _FINGERPRINT.fullmatch(expected_model_fingerprint) is None):
            raise RerankResidentError("reranker resident identity refused")
        admission._validate(definition, pair_limit, ())
        self._model_fingerprint = expected_model_fingerprint
        self._tokenizer_fingerprint = "sha256:" + admission.definition_fingerprint(definition)
        self._definition = definition
        self._runtime = runtime
        self._pair_limit = pair_limit
        self._batch_ceiling = batch_ceiling
        self._startup_end = startup_end
        self._warm_query = warm_query
        self._warm_passage = warm_passage
        self._model = model
        self._framework = framework
        self._confirm = confirm_device_completion
        self._lock = Lock()
        self._transport: RerankLocalTransport | None = None
        self._pending: Request | Literal["warm"] | None = None
        self._warmed = False
        self._closed = False

    @contextmanager
    def _exclusive(self) -> Iterator[None]:
        if not self._lock.acquire(blocking=False):
            raise RerankResidentError("reranker resident busy")
        try:
            yield
        finally:
            self._lock.release()

    def bind(self, transport: RerankLocalTransport) -> None:
        """Bind once to the exact transport with the loaded identities."""
        with self._exclusive():
            if self._closed:
                raise RerankResidentError("reranker resident closed")
            if self._transport is not None:
                raise RerankResidentError("reranker resident already bound")
            if (type(transport) is not RerankLocalTransport or transport.status == CLOSED
                    or transport._model_fingerprint != self._model_fingerprint
                    or transport._tokenizer_fingerprint != self._tokenizer_fingerprint):
                raise RerankResidentError("reranker resident transport association refused")
            self._transport = transport

    def _serving_transport(self) -> RerankLocalTransport:
        if self._closed:
            raise RerankResidentError("reranker resident closed")
        if self._pending is not None:
            raise RerankResidentError("reranker resident completion held")
        transport = self._transport
        if transport is None or transport.status == CLOSED:
            raise RerankResidentError("reranker resident transport unavailable")
        return transport

    def warm(self) -> Literal[True]:
        """Observe a fresh maximum-shape warmup and return literal True."""
        with self._exclusive():
            transport = self._serving_transport()
            self._warmed = False
            try:
                warm_resident_reranker(
                    query=self._warm_query, passage=self._warm_passage,
                    definition=self._definition, runtime=self._runtime,
                    pair_limit=self._pair_limit, batch_ceiling=self._batch_ceiling,
                    operation_end=self._startup_end, model=self._model, framework=self._framework,
                    confirm_device_completion=self._confirm,
                )
            except BaseException as error:
                if _completion_uncertain(error):
                    self._pending = "warm"
                raise
            if transport.status == CLOSED:
                raise RerankResidentError("reranker resident transport unavailable")
            self._warmed = True
            return True

    def score(self, work: AdmittedWork) -> str | Refused:
        """Run the exact acknowledged handoff with the warmed bindings."""
        with self._exclusive():
            transport = self._serving_transport()
            if not self._warmed:
                raise RerankResidentError("reranker resident not warmed")
            try:
                return run_resident_rerank_operation(
                    transport, work, model=self._model, framework=self._framework,
                    expected_model_fingerprint=self._model_fingerprint,
                    definition=self._definition, runtime=self._runtime, pair_limit=self._pair_limit,
                    batch_size=self._batch_ceiling, confirm_device_completion=self._confirm,
                )
            except BaseException as error:
                if _completion_uncertain(error):
                    self._pending = work.request
                    self._warmed = False
                raise

    def recover(self, confirm_device_completion: Callable[[], bool]) -> bool:
        """Check fresh physical completion, then settle only the held operation.

        A false result leaves recovery pending. An interruption propagates
        with its original identity. With no pending work, recovery succeeds
        without invoking the observer or changing warmth.
        """
        with self._exclusive():
            pending = self._pending
            if pending is None:
                return True
            if not callable(confirm_device_completion):
                raise RerankResidentError("reranker recovery observer refused")
            try:
                if confirm_device_completion() is not True:
                    return False
            except BaseException as error:
                if _interruption(error):
                    raise
                return False
            if isinstance(pending, Request):
                transport = self._transport
                assert transport is not None
                if _still_held(transport, pending):
                    _settle_stopped(transport, pending)
                    if _still_held(transport, pending):
                        return False
            self._pending = None
            return True

    def close(self) -> bool:
        """Release resident references once idle and physically accounted for."""
        if not self._lock.acquire(blocking=False):
            return False
        try:
            if self._pending is not None:
                return False
            self._closed = True
            self._warmed = False
            self._transport = None
            self._model = None
            self._framework = None
            self._confirm = None
            self._warm_query = self._warm_passage = ""
            return True
        finally:
            self._lock.release()
