"""Optional operator preparation of one isolated CPU query encoder."""

from __future__ import annotations

import os
import threading
import time
from typing import TYPE_CHECKING

from . import private_evaluate_encoder_input as encoder_input
from .isolated_cpu_embedding import IsolatedCPUEmbeddingSession
from .query_embedding import ResidentQueryEncoder

if TYPE_CHECKING:
    from .private_online_serving_encoder import ServingResidentEncoder

__all__ = ["ServingEncoderWarmup", "ServingEncoderWarmupError"]


class ServingEncoderWarmupError(ValueError):
    """Content-free refusal of a warmup operation."""

    def __init__(self):
        super().__init__("private serving encoder warmup unavailable")


class ServingEncoderWarmup:
    """Single-use, same-process owner of an exclusively held encoder.

    The caller prepares the encoder before serving startup and calls
    :meth:`close` in a finally block, including after interrupted preparation
    or a refused handoff. A pending close stays with this owner for retry.
    Once the exact serving owner receives the encoder, its ordinary release
    settles the lifetime and this owner's close is inert.
    """

    def __init__(self):
        self._pid = os.getpid()
        self._lock = threading.Lock()
        self._used = False
        self._encoder = None
        self._reference = None
        self._record = None

    def _operation(self, operation, *args):
        try:
            if os.getpid() == self._pid and self._lock.acquire(blocking=False):
                try:
                    operation(*args)
                finally:
                    self._lock.release()
                return
        except Exception:
            pass
        args = ()
        raise ServingEncoderWarmupError() from None

    def warm(self, encoder_declaration: str, *, read_end: float) -> None:
        """Read approved inputs by read_end, then start the standalone encoder.

        The original monotonic read end is at most 30 seconds ahead. The
        subsequent cold load uses the ordinary standalone staging, tokenizer
        and worker bounds during operator preparation, outside serving startup.
        """
        self._operation(self._warm, encoder_declaration, read_end)

    def _warm(self, encoder_declaration, read_end):
        if self._used:
            raise ServingEncoderWarmupError()
        self._used = True
        if type(encoder_declaration) is not str:
            raise ServingEncoderWarmupError()
        record = encoder_input.load_approved(encoder_declaration, read_end)
        encoder_input._load_end(read_end)
        declaration = record.declaration
        self._encoder = ResidentQueryEncoder(
            record.manifest,
            declaration.artifact_root,
            declaration.definition,
            declaration.tokenizer_definition,
            declaration.inventory_id,
            declaration.tokenizer_runtime,
            declaration.cpu_runtime,
            worker_policy=declaration.worker_policy,
        )
        self._encoder.__enter__()
        self._reference = encoder_declaration
        self._record = record

    def transfer_to(self, resident: ServingResidentEncoder) -> None:
        """Attach the open encoder to an exact serving owner at its claim seam.

        The caller holds the destination exclusively at the claim. Its
        original startup end covers a fresh read and live state checks. A
        refusal before attachment leaves cleanup with the warm owner.
        """
        self._operation(self._transfer, resident)

    def _transfer(self, resident):
        from .private_online_serving_encoder import ServingResidentEncoder

        if (
            self._record is None
            or type(resident) is not ServingResidentEncoder
            or not self._claimed_destination(resident)
        ):
            raise ServingEncoderWarmupError()

        end = resident.end
        fresh = encoder_input.load_approved(resident.encoder_declaration, end)
        if fresh != self._record:
            raise ServingEncoderWarmupError()
        encoder_input._load_end(end)

        encoder = self._encoder
        if type(encoder) is not ResidentQueryEncoder:
            raise ServingEncoderWarmupError()
        encoder._acquire()
        try:
            session = encoder.cleanup_owner
            if encoder._state != "open" or type(session) is not IsolatedCPUEmbeddingSession:
                raise ServingEncoderWarmupError()
            session._acquire()
            try:
                self._attach(resident, end, encoder, session)
            finally:
                session._lock.release()
        finally:
            encoder._lock.release()

    def _claimed_destination(self, resident):
        return (
            resident._claimed is True
            and resident.encoder is None
            and type(resident.encoder_declaration) is str
            and resident.encoder_declaration == self._reference
        )

    def _attach(self, resident, end, encoder, session):
        if session._state != "open" or session._stage is None or session._stage_failed:
            raise ServingEncoderWarmupError()
        encoder._check()
        worker = session._worker
        tokenizer = session._tokenizer
        if worker is None or tokenizer is None:
            raise ServingEncoderWarmupError()
        worker_child = worker._child
        tokenizer_child = tokenizer._child
        if (
            worker_child is None
            or tokenizer_child is None
            or tokenizer_child.poll() is not None
            or worker_child.poll() is not None
            or worker._child is not worker_child
            or time.monotonic() >= worker._deadline
            or resident.end is not end
            or not self._claimed_destination(resident)
        ):
            raise ServingEncoderWarmupError()
        encoder_input._load_end(end)

        # The destination field is the handoff point, including when an
        # interruption is observed immediately after the field is written.
        try:
            resident.encoder = encoder
        finally:
            if resident.encoder is encoder:
                self._encoder = self._reference = self._record = None

    def close(self) -> None:
        """Settle an unused or held owner, preserving interruptions and pending close."""
        self._operation(self._close)

    def _close(self):
        self._used = True
        self._record = self._reference = None
        if self._encoder is not None:
            self._encoder.close()
            self._encoder = None
