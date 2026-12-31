"""Own one acknowledged scoring invocation for the private local transport."""

from __future__ import annotations

from collections.abc import Callable
from concurrent.futures import CancelledError
from contextlib import AbstractContextManager, nullcontext
from threading import Lock
from weakref import WeakKeyDictionary

from . import native_tokenizers as native
from .private_rerank_native_scoring import native_rerank_scorer
from .private_rerank_scoring import ScoringPair, score_admitted_work
from .rerank_local_transport import _OPERATION, AdmittedWork, RerankLocalTransport
from .rerank_request_ownership import CANCELLED, EXPIRED, RUNNING, Outcome, Refused, Request
from .rerank_wire import RerankWireRequest

_active_lock = Lock()
_active: WeakKeyDictionary[RerankLocalTransport, set[str]] = WeakKeyDictionary()
_BatchScorer = Callable[[tuple[ScoringPair, ...]], tuple[tuple[str, int | float], ...]]


class RerankOperationError(ValueError):
    """Content-free refusal before accepting responsibility for the work."""


class RerankDeviceCompletionError(RuntimeError):
    """The resident owner must recover an operation whose device work may remain."""

    def __init__(self) -> None:
        super().__init__("reranker device completion unconfirmed")


def _claim(transport: RerankLocalTransport, work: AdmittedWork) -> float | None:
    if (type(transport) is not RerankLocalTransport or type(work) is not AdmittedWork
            or type(work.request) is not Request or type(work.wire) is not RerankWireRequest
            or type(work.operation) is not str or _OPERATION.fullmatch(work.operation) is None):
        raise RerankOperationError("reranker operation association refused")
    owner = transport._owner
    operation = work.operation
    # The transport uses this lock order when attaching wire data. Check both
    # constituent objects because the operation counter is local to each owner.
    with _active_lock, transport._ops_lock, owner._lock:
        entry = transport._ops.get(operation)
        slot = owner._slots.get(operation)
        if (slot is None or slot["request"] is not work.request
                or (entry is not None and entry.wire_request is not work.wire)):
            raise RerankOperationError("reranker operation association refused")
        if (not slot["started"] or operation not in owner._inflight
                or slot["state"] not in (RUNNING, EXPIRED, CANCELLED)):
            raise RerankOperationError("reranker operation start unacknowledged")
        claims = _active.get(transport)
        if claims is not None and operation in claims:
            raise RerankOperationError("reranker operation already claimed")
        # Discovery can prune terminal wire data before the worker gets the
        # handoff. The owner's exact acknowledged request still identifies
        # the slot for stop acknowledgement, with no scoring or delivery.
        registered = None
        if slot["state"] == RUNNING:
            if entry is None:
                raise RerankOperationError("reranker operation association refused")
            registered = entry.created
        if claims is None:
            claims = _active[transport] = set()
        # A resident owner may have recovered and settled earlier held slots.
        claims.intersection_update(owner._inflight)
        claims.add(operation)
        return registered


def _settle_stopped(transport: RerankLocalTransport, request: Request) -> str | Refused:
    operation = request.operation
    state = transport.state(operation)
    if state == RUNNING:
        if transport._clock() >= request.deadline:
            # The same monotonic clock is used by finish. Past the original
            # end it can only expire this operation or preserve its terminal
            # outcome. This avoids a deadline tick across unrelated slots.
            transport._owner.finish(request.owner, operation, None)
        else:
            outcome = transport.abnormal(operation)
            if isinstance(outcome, Outcome):
                return outcome.state
        state = transport.state(operation)
    if state in (EXPIRED, CANCELLED):
        transport.stop_ack(operation)
    return state


def run_scored_operation(
    transport: RerankLocalTransport,
    work: AdmittedWork,
    *,
    expected_model_fingerprint: str,
    definition: native.Definition,
    runtime: native.Runtime,
    pair_limit: int,
    batch_size: int,
    score_batch: _BatchScorer,
) -> str | Refused:
    """Run one collaborator handoff and return the transport owner's state.

    The trusted collaborator supplies its original handoff after start
    acknowledgement. Scoring requires the live wire association. After a
    cancellation or expiry prunes that association, the original acknowledged
    owner request permits only stop acknowledgement.
    The transport clock must be monotonic in the scorer's clock domain.
    The trusted batch callable must be quiescent when it returns or raises.
    This invocation has sole settlement responsibility after claiming the
    work. If the handoff is refused, responsibility stays with the caller.

    Queue time runs from transport registration to scoring entry. It
    includes the acknowledged handoff delay. Compute time covers the
    synchronous scoring call, including native pair admission. An owner
    record that has already aged out can return its ordinary state refusal.
    """
    return _run_scored_operation(
        transport, work, expected_model_fingerprint=expected_model_fingerprint,
        definition=definition, runtime=runtime, pair_limit=pair_limit, batch_size=batch_size,
        open_batches=lambda _: nullcontext(score_batch),
    )


def run_resident_rerank_operation(
    transport: RerankLocalTransport,
    work: AdmittedWork,
    *,
    model: object,
    framework: object,
    expected_model_fingerprint: str,
    definition: native.Definition,
    runtime: native.Runtime,
    pair_limit: int,
    batch_size: int,
    confirm_device_completion: Callable[[], bool],
) -> str | Refused:
    """Score one acknowledged handoff with the trusted resident bindings.

    The resident owner supplies the exact admitted model, framework and pinned
    tokenizer bindings, under its device ownership for this entire call.
    After any attempted native batch, the confirmation callback runs once,
    after the scoring context exits. It returns literal True only when all
    device work this operation could have dispatched is physically complete,
    including transfers and work on any streams used during a failed batch.
    It must still account for work after the request is cancelled or expires.
    The owner supplies its own bounded device recovery policy.

    Failure to confirm withholds scores and keeps the claim and slot held.
    RerankDeviceCompletionError reaches the resident owner directly, or as the
    cause of an interruption that retains its identity. The owner must confirm
    quiescence through recovery before settling the exact slot via its existing
    abnormal or stop acknowledgement path. The operation must not be rescored.
    Successful completion time is included in the observed compute time.
    """
    if not callable(confirm_device_completion):
        raise RerankOperationError("reranker device completion callback refused")

    def open_batches(is_cancelled: Callable[[], bool]) -> AbstractContextManager[_BatchScorer]:
        return native_rerank_scorer(
            work, model=model, framework=framework, definition=definition, runtime=runtime,
            pair_limit=pair_limit, batch_ceiling=batch_size, is_cancelled=is_cancelled,
        )

    return _run_scored_operation(
        transport, work, expected_model_fingerprint=expected_model_fingerprint,
        definition=definition, runtime=runtime, pair_limit=pair_limit, batch_size=batch_size,
        open_batches=open_batches, confirm_device_completion=confirm_device_completion,
    )


def _interruption(error: BaseException) -> bool:
    return isinstance(error, (CancelledError, InterruptedError)) or not isinstance(error, Exception)


def _confirm_device_completion(
    confirm: Callable[[], bool], scoring_interruption: BaseException | None,
) -> None:
    interruption = scoring_interruption
    try:
        if confirm() is True:
            return
    except BaseException as error:
        if interruption is None and _interruption(error):
            interruption = error
    failure = RerankDeviceCompletionError()
    if interruption is not None:
        raise interruption from failure
    raise failure from None


def _run_scored_operation(
    transport: RerankLocalTransport,
    work: AdmittedWork,
    *,
    expected_model_fingerprint: str,
    definition: native.Definition,
    runtime: native.Runtime,
    pair_limit: int,
    batch_size: int,
    open_batches: Callable[[Callable[[], bool]], AbstractContextManager[_BatchScorer]],
    confirm_device_completion: Callable[[], bool] | None = None,
) -> str | Refused:
    registered = _claim(transport, work)
    request = work.request
    operation = request.operation
    device_pending = False

    def is_cancelled() -> bool:
        return transport.state(operation) != RUNNING

    try:
        if registered is not None:
            started = transport._clock()
            scoring_interruption = None
            try:
                with open_batches(is_cancelled) as score_batch:
                    def score_resident_batch(batch: tuple[ScoringPair, ...]):
                        nonlocal device_pending
                        # The batch may dispatch before the forward step raises.
                        device_pending = True
                        return score_batch(batch)

                    scored = score_admitted_work(
                        work, expected_model_fingerprint=expected_model_fingerprint,
                        definition=definition, runtime=runtime, pair_limit=pair_limit,
                        batch_size=batch_size, is_cancelled=is_cancelled,
                        score_batch=score_batch if confirm_device_completion is None
                        else score_resident_batch,
                    )
            except BaseException as error:
                if _interruption(error):
                    scoring_interruption = error
                raise
            finally:
                if device_pending:
                    assert confirm_device_completion is not None
                    _confirm_device_completion(confirm_device_completion, scoring_interruption)
                    device_pending = False
            finished = transport._clock()
            if (finished < request.deadline
                    and (confirm_device_completion is None or not is_cancelled())):
                delivery = transport.submit_result(
                    operation, dict(scored.scores), started - registered, finished - started,
                )
                if isinstance(delivery, Outcome):
                    return delivery.state
    except (CancelledError, InterruptedError):
        raise
    except Exception:
        if device_pending:
            raise
        # The owner supplies the bounded failure status. Callback internals
        # and validation details stay private.
        pass
    finally:
        if not device_pending:
            try:
                terminal = _settle_stopped(transport, request)
            finally:
                with _active_lock:
                    claims = _active.get(transport)
                    if claims is not None:
                        claims.discard(operation)
                        if not claims:
                            del _active[transport]
    return terminal
