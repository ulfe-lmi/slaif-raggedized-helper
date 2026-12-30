"""One private placement of the verified CPU classifier on its assigned device."""

import math
import os
import threading
import time
from concurrent.futures import CancelledError
from dataclasses import dataclass, field
from types import ModuleType

from . import gpu_embedding_backend, private_rerank_classifier, private_rerank_forward
from .gpu_device_lease import DeviceLease
from .schema import ModelLock

_DEVICE = "cuda:0"
_REFUSAL = "reranker placement refused"


class RerankPlacementRefused(ValueError):
    """Placement or cleanup could not be completed."""


@dataclass(frozen=True, slots=True)
class PlacedRerankClassifier:
    """The confirmed private model and its verified artifact identity."""

    model: object = field(repr=False)
    torch: ModuleType = field(repr=False)
    model_fingerprint: str = field(repr=False)


@dataclass(slots=True, repr=False)
class _HeldPlacement:
    loaded: private_rerank_classifier.LoadedRerankClassifier
    lease: DeviceLease
    uuid: str
    end: int | float
    transfer_result: object = None


def _check_binding(lease, uuid):
    if os.environ.get("CUDA_VISIBLE_DEVICES") != uuid:
        raise ValueError
    private_rerank_classifier._verify_lease(lease, uuid)


def _check_startup(lease, uuid, end):
    if not time.monotonic() < end:
        raise ValueError
    _check_binding(lease, uuid)
    if not time.monotonic() < end:
        raise ValueError


def _synchronize(torch):
    if torch.cuda.synchronize(_DEVICE) is not None:
        raise ValueError


class RerankPlacementOwner:
    """Caller-held owner for one placement attempt and explicit cleanup.

    Create and retain the owner before calling place(). Keep the exact live
    lease, the immutable staging inputs and the isolated offline runtime
    required by load_rerank_classifier(). Keep the process's device mapping
    stable and reserve its CUDA activity for this caller. The startup end
    gates work and result release. Synchronous framework calls can outlive it.

    After a possible transfer, keep the owner and physical lease through any
    failure or interruption. Before cleanup, quiesce device users and release
    every downstream reference to the placement, model and framework. A
    failed cleanup leaves the binding held for later confirmation. Keep the
    lease until cleanup succeeds and any separate runtime and physical release
    obligations are satisfied. Dropping these references establishes no
    allocator or device memory reclamation.
    """

    __slots__ = ("_lock", "_attempted", "_held")

    def __init__(self):
        self._lock = threading.Lock()
        self._attempted = False
        self._held = None

    def place(
        self, directory: str | os.PathLike[str], lock: ModelLock, *, config_sha256: str,
        lease: DeviceLease, expected_device_uuid: str, end: int | float,
    ) -> PlacedRerankClassifier:
        """Stage internally and publish only after confirmed CUDA completion."""
        if not self._lock.acquire(blocking=False):
            raise RerankPlacementRefused(_REFUSAL)
        try:
            if self._attempted:
                raise ValueError
            self._attempted = True
            return self._place(directory, lock, config_sha256, lease, expected_device_uuid, end)
        except (CancelledError, InterruptedError):
            raise
        except Exception:
            pass
        finally:
            self._lock.release()
        raise RerankPlacementRefused(_REFUSAL) from None

    def _place(self, directory, lock, config_sha256, lease, uuid, end):
        if (type(lease) is not DeviceLease or type(uuid) is not str or len(uuid) != 40
                or type(end) not in (int, float) or not math.isfinite(end)):
            raise ValueError
        _check_startup(lease, uuid, end)
        loaded = private_rerank_classifier.load_rerank_classifier(
            directory, lock, config_sha256=config_sha256,
            lease=lease, expected_device_uuid=uuid, end=end,
        )
        _check_startup(lease, uuid, end)
        model, torch = loaded.model, loaded.torch
        gpu_embedding_backend._device(torch, uuid)
        _check_startup(lease, uuid, end)

        held = self._held = _HeldPlacement(loaded, lease, uuid, end)
        held.transfer_result = model.to(device=_DEVICE, dtype=torch.float16)
        if held.transfer_result is not model:
            raise ValueError
        _check_startup(held.lease, held.uuid, held.end)
        private_rerank_forward._model_dimensions(model, torch)
        _check_startup(held.lease, held.uuid, held.end)
        _synchronize(torch)
        _check_startup(held.lease, held.uuid, held.end)
        gpu_embedding_backend._device(torch, held.uuid)
        placement = PlacedRerankClassifier(model, torch, loaded.artifacts.model_fingerprint)
        _check_startup(held.lease, held.uuid, held.end)
        return placement

    def cleanup(self) -> None:
        """Confirm device completion and drop held references, even after expiry."""
        if not self._lock.acquire(blocking=False):
            raise RerankPlacementRefused(_REFUSAL)
        try:
            held = self._held
            if held is None:
                return
            torch, lease, uuid = held.loaded.torch, held.lease, held.uuid
            _check_binding(lease, uuid)
            gpu_embedding_backend._device(torch, uuid)
            _check_binding(lease, uuid)
            _synchronize(torch)
            _check_binding(lease, uuid)
            gpu_embedding_backend._device(torch, uuid)
            _check_binding(lease, uuid)
            self._held = None
            return
        except (CancelledError, InterruptedError):
            raise
        except Exception:
            pass
        finally:
            self._lock.release()
        raise RerankPlacementRefused(_REFUSAL) from None
