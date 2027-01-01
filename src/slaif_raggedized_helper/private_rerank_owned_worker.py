"""Assemble and retain one cold private worker under its assigned device lease."""

import hashlib
import os
from collections.abc import Callable
from concurrent.futures import CancelledError
from functools import partial, wraps
from importlib import metadata
from pathlib import Path
from threading import Lock, current_thread

from . import native_tokenizers as native
from . import rerank_pair_admission as admission
from .embedding_artifacts import _digest
from .gpu_device_lease import DeviceLease
from .gpu_embedding_backend import _device
from .private_rerank_handoff import _MAX_WAIT_SECONDS
from .private_rerank_placement import (
    RerankPlacementOwner,
    _check_binding,
    _check_startup,
    _synchronize,
)
from .private_rerank_resident import RerankResident
from .private_rerank_worker import PrivateRerankWorker
from .rerank_local_transport import _validate_private_root
from .rerank_request_ownership import CLOSED
from .schema import ModelLock
from .tokenizer_session import _MAX_PAIR_IDS

_REFUSAL = "owned reranker worker refused"


class RerankOwnedWorkerError(ValueError):
    """Content-free refusal to assemble, recover or release the owned worker."""


def _exclusive(action):
    @wraps(action)
    def invoke(self, *args, **kwargs):
        if not self._action.acquire(blocking=False):
            raise RerankOwnedWorkerError(_REFUSAL)
        try:
            return action(self, *args, **kwargs)
        except (CancelledError, InterruptedError):
            raise
        except Exception:
            pass
        finally:
            self._action.release()
        raise RerankOwnedWorkerError(_REFUSAL) from None

    return invoke


def _check_native_inputs(definition: native.Definition, runtime: native.Runtime) -> None:
    if type(runtime) is not native.Runtime:
        raise ValueError
    # This is the package root used by classifier staging. The isolated pair
    # tokenizer has its own package root and uses its own backend version.
    framework_packages = Path(metadata.distribution("torch").locate_file("")).resolve(strict=True)
    native_packages = Path(runtime.packages).resolve(strict=True)
    if (native_packages.is_relative_to(framework_packages)
            or framework_packages.is_relative_to(native_packages)):
        raise ValueError
    native._argv(runtime, definition.artifact, definition.artifact)
    artifact = native._read_artifact(definition.artifact, native.Policy().max_artifact_bytes)
    if hashlib.sha256(artifact).hexdigest() != definition.sha256:
        raise ValueError


def _confirm_device_completion(framework: object, lease: DeviceLease, uuid: str) -> bool:
    _check_binding(lease, uuid)
    _device(framework, uuid)
    _check_binding(lease, uuid)
    _synchronize(framework)
    _check_binding(lease, uuid)
    _device(framework, uuid)
    _check_binding(lease, uuid)
    return True


class RerankOwnedWorker:
    """Caller-held owner for one assembly attempt, recovery and explicit cleanup.

    Create and retain this owner before assembly, including through refusal
    or interruption. The trusted caller supplies the approved immutable
    classifier files, model lock, separate native pair artifact and runtime,
    and synthetic warmup texts. Keep those paths and package inventories
    stable. Use the classifier's locked offline process with trusted imports,
    a stable UUID mapping and exclusive device activity under the exact live
    lease. Keep the private socket root stable and exclusive to this worker.

    Assembly creates a cold, unopened worker. Its return is a borrow for the
    caller's coordinated serving lifetime. After the process loop exits,
    use drain_and_cleanup() on the consumer thread. For separately driven
    lifecycles, recover() checks bound completion and cleanup() closes
    quiesced resources after the caller accounts for earlier deliveries.
    Retain the owner and lease while settlement needs retry. Successful
    cleanup releases this owner's references.
    Drop any external references and confirm remaining process and physical
    device release conditions before releasing the lease, including allocator
    memory that outlives these references.
    """

    __slots__ = ("_action", "_attempted", "_placement", "_resident", "_worker", "_confirm")

    def __init__(self) -> None:
        self._action = Lock()
        self._attempted = False
        self._placement = RerankPlacementOwner()
        self._resident: RerankResident | None = None
        self._worker: PrivateRerankWorker | None = None
        self._confirm: Callable[[], bool] | None = None

    @_exclusive
    def assemble(
        self,
        directory: str | os.PathLike[str],
        lock: ModelLock,
        *,
        config_sha256: str,
        lease: DeviceLease,
        expected_device_uuid: str,
        end: int | float,
        private_root: str | Path,
        authorized_uid: int,
        definition: native.Definition,
        expected_tokenizer_fingerprint: str,
        runtime: native.Runtime,
        pair_limit: int,
        batch_ceiling: int,
        warm_query: str,
        warm_passage: str,
    ) -> PrivateRerankWorker:
        """Attempt one cold assembly and release the borrow before the original end."""
        if self._attempted:
            raise ValueError
        self._attempted = True
        if (type(lease) is not DeviceLease or type(expected_device_uuid) is not str
                or len(expected_device_uuid) != 40):
            raise ValueError
        admission._operation_end_checked(end)
        _check_startup(lease, expected_device_uuid, end)

        root = _validate_private_root(private_root).absolute()
        if (type(authorized_uid) is not int or not 0 <= authorized_uid < 2**32
                or type(batch_ceiling) is not int or batch_ceiling not in (1, 2, 4, 8)
                or type(pair_limit) is not int or not 1 <= pair_limit <= _MAX_PAIR_IDS):
            raise ValueError
        admission._validate(definition, pair_limit, (("warmup", warm_query, warm_passage),))
        if not warm_query or not warm_passage:
            raise ValueError
        if (type(lock) is not ModelLock
                or not _digest(lock.revision, 40)
                or lock.revision != lock.tokenizer_revision
                or lock.revision != definition.model_revision):
            raise ValueError
        tokenizer_fingerprint = "sha256:" + admission.definition_fingerprint(definition)
        if (type(expected_tokenizer_fingerprint) is not str
                or tokenizer_fingerprint != expected_tokenizer_fingerprint):
            raise ValueError
        _check_native_inputs(definition, runtime)
        _check_startup(lease, expected_device_uuid, end)

        placed = self._placement.place(
            directory, lock, config_sha256=config_sha256, lease=lease,
            expected_device_uuid=expected_device_uuid, end=end,
        )
        self._confirm = partial(
            _confirm_device_completion, placed.torch, lease, expected_device_uuid,
        )
        self._resident = RerankResident(
            model=placed.model, framework=placed.torch,
            expected_model_fingerprint=placed.model_fingerprint, definition=definition,
            runtime=runtime, pair_limit=pair_limit, batch_ceiling=batch_ceiling,
            startup_end=end, warm_query=warm_query, warm_passage=warm_passage,
            confirm_device_completion=self._confirm,
        )
        self._worker = PrivateRerankWorker(
            root, authorized_uid, resident=self._resident,
            model_fingerprint=placed.model_fingerprint,
            tokenizer_fingerprint=tokenizer_fingerprint,
        )
        self._resident = None
        _check_startup(lease, expected_device_uuid, end)
        _device(placed.torch, expected_device_uuid)
        _check_startup(lease, expected_device_uuid, end)
        return self._worker

    @_exclusive
    def recover(self) -> bool:
        """Confirm and settle held work on the original device, even after expiry."""
        return self._recover()

    def _recover(self) -> bool:
        if self._worker is None or self._confirm is None:
            raise ValueError
        return self._worker.recover(self._confirm)

    @_exclusive
    def drain_and_cleanup(self, wait_seconds: int | float) -> bool:
        """Withdraw admission and try terminal settlement after the loop exits.

        Call on the same thread that ran serve_private_rerank_process, after
        it returns or unwinds and with all other actions on the borrow
        quiesced. Coordinate earlier replies with their clients and stop
        initiating client exchanges. A bound handoff consumer remains the
        sole consumer throughout drain.

        A built-in number from zero through 60 seconds bounds the wait for
        one handoff. Physical confirmation and the existing close operations
        have their own synchronous costs. Only confirmed worker and placement
        cleanup returns True. On False, let earlier acknowledgements, replies
        or busy close operations settle, or restore the original conditions
        for completion confirmation, then retry. Retain the same thread,
        owner and live lease through an incomplete result or exception.
        Separate process and physical release checks still apply to the lease.
        """
        if type(wait_seconds) not in (int, float) or not 0 <= wait_seconds <= _MAX_WAIT_SECONDS:
            raise ValueError

        worker = self._worker
        if worker is not None:
            consumer = worker._handoff._consumer
            if consumer is not None and consumer is not current_thread():
                raise ValueError

        self._attempted = True
        if worker is not None:
            worker.begin_drain()
            if worker._action.locked() or self._recover() is not True:
                return False
            if worker._opened:
                worker.run_turn(wait_seconds)
                # Keep the listener for replies produced by recovery or this
                # turn. A transport already closing owns its remaining joins.
                transport = worker._transport
                if transport.status != CLOSED and transport.connections:
                    return False
        return self._cleanup()

    @_exclusive
    def cleanup(self) -> bool:
        """Close the worker or resident before confirming placement cleanup."""
        return self._cleanup()

    def _cleanup(self) -> bool:
        if self._worker is not None:
            if self._worker.close() is not True:
                return False
            self._worker = None
            self._resident = None
        elif self._resident is not None:
            if self._resident.close() is not True:
                return False
            self._resident = None
        self._confirm = None
        self._placement.cleanup()
        return True
