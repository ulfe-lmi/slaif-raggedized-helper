"""Read-only reconciliation of a trusted operator's enriched pointer expectation."""

from enum import Enum
import os

from . import raw_snapshot_selection as selection


class SelectionObservation(Enum):
    """Bounded pointer observation or a failure to establish one."""

    PREVIOUS = "previous"
    TARGET = "target"
    UNEXPECTED = "unexpected"
    UNAVAILABLE = "unavailable"
    CLEANUP_PENDING = "cleanup_pending"


def _pointer_stamp(op):
    try:
        info = os.stat("current.json", dir_fd=op.root, follow_symlinks=False)
    except FileNotFoundError:
        return None
    return selection.reader._signature(info)


def compare_selection(
    store_root: str,
    *,
    expected_pointer_bytes: bytes | None,
    candidate_snapshot_id: str,
    expected_generation: int,
    end: float,
) -> SelectionObservation:
    """Compare exact enriched pointer bytes under the existing shared lock.

    The supervisor owns the permitted root and independently reviewed inputs.
    None explicitly expects absence in an established snapshot namespace.
    The original finite monotonic end bounds observation and clean release
    within the selector's existing deadline ceiling. A verdict describes the
    pointer at the locked observation. It conveys no mutation durability,
    authorship, approval, detached membership or cleanup status elsewhere.
    """
    operation = None
    result = SelectionObservation.UNAVAILABLE
    try:
        if not selection._startup_expectation(end, candidate_snapshot_id, expected_generation):
            return result
        if end - selection.time.monotonic() > 120.0:
            return result
        deadline_ms = selection._startup_deadline_ms(end)
        previous = (
            None if expected_pointer_bytes is None
            else selection.parse_enriched_pointer(expected_pointer_bytes)
        )
        if expected_generation != (1 if previous is None else previous.generation + 1):
            return result
        target = selection._encode_enriched(expected_generation, candidate_snapshot_id)

        def observe(op):
            nonlocal operation
            operation = op
            if not op.open(False):
                return SelectionObservation.UNAVAILABLE
            stamp = _pointer_stamp(op)
            pointer = op.pointer()
            op.namespace()
            again = op.pointer()
            op.namespace()
            op.deadline()
            if (
                pointer != again or stamp != _pointer_stamp(op)
                or (stamp is None) != (pointer is None)
            ):
                return SelectionObservation.UNAVAILABLE
            current = None if pointer is None else pointer.pointer_bytes
            if current == expected_pointer_bytes:
                return SelectionObservation.PREVIOUS
            if current == target:
                return SelectionObservation.TARGET
            return SelectionObservation.UNEXPECTED

        result = selection._run(
            store_root, deadline_ms, observe, kind=selection._ENRICHED_KIND, end=end,
        )
    except Exception:
        pass
    if operation is not None and (
        operation.owner.fds or operation.owner.unknown or operation in selection._pending
    ):
        return SelectionObservation.CLEANUP_PENDING
    return result
