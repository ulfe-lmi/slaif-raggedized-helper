"""Hold the installed reader policy against cooperating publication writers.

The trusted supervisor owns the reviewed inputs and exclusive offline custody
of everything outside this policy-root lock. The synchronous operation may
take the snapshot lock only after this hold. The hold verifies current policy
and whole-membership eligibility for selection. It grants no per-user access,
and holds no global publication slot.
"""

from collections.abc import Callable
import math
import os
import re
import threading
import time

from . import raw_snapshot_membership as snapshot_membership
from .policy_selection import _MAX_GENERATION
from .private_online_query_authority import _unavailable_enriched
from .private_online_serving_stores import _first_fault
from .private_policy_capture import (
    PolicyCaptureReader, _SELECTION_NAME, _probe_entry, _root_path_ok,
)
from .private_report_publication import (
    _Slot, _cleanup, _file_signature, _lock, _namespace, _tick, _walk,
)
from .qualification.parity_io import _depth_check
from .raw_snapshot_membership import EnrichedMembership, Membership
from .supplied_policy_eligibility import _check_dto_agreement, unavailable_partitions
from .supplied_policy_wire import admit_policy_bytes


def _check_enriched_agreement(checked, membership):
    if type(membership) is not EnrichedMembership:
        raise ValueError
    raw = membership.membership_bytes
    if type(raw) is not bytes:
        raise ValueError
    _check_dto_agreement(checked, membership, raw)
    references = membership.references
    if type(references) is not tuple or len(references) != len(checked.references):
        raise ValueError
    for reference in references:
        if (
            type(reference) is not snapshot_membership.OwnerReference
            or type(reference.ordinal) is not int
            or type(reference.job_id) is not str
            or type(reference.plan_sha256) is not str
            or type(reference.member_sha256) is not str
        ):
            raise ValueError
    if references != checked.references:
        raise ValueError


def _enriched_partitions(policy, membership, end):
    raw = membership.membership_bytes
    if type(raw) is not bytes or not 1 <= len(raw) <= snapshot_membership._LIMIT:
        raise ValueError
    _depth_check(raw.decode("ascii"))
    _tick(end)
    checked = snapshot_membership._parse_enriched(raw)
    _check_enriched_agreement(checked, membership)
    _tick(end)
    partitions = _unavailable_enriched(policy, checked.entries)
    _tick(end)
    _check_enriched_agreement(checked, membership)
    return partitions


def _valid_end(end):
    return type(end) is float and math.isfinite(end) and 0 < end - time.monotonic() <= 30.0


def _call_with_witnesses(operation, probe):
    thread = threading.current_thread()
    pid = os.getpid()
    guard = threading.Lock()
    refused = False
    interrupted = None

    def witness(check_eligibility, membership):
        nonlocal refused, interrupted
        if os.getpid() != pid:
            return False
        with guard:
            if probe is None:
                return False
            if threading.current_thread() is not thread or refused:
                refused = True
                return False
        try:
            accepted = probe(check_eligibility, membership) is True
        except Exception:
            accepted = False
        except BaseException as exc:
            with guard:
                refused = True
                interrupted = exc
            raise
        with guard:
            refused = refused or not accepted
            return not refused

    def current():
        return witness(False, None)

    def eligible(membership):
        return witness(True, membership)

    try:
        if not current():
            return False
        try:
            accepted = operation(current, eligible) is True
        finally:
            if interrupted is not None:
                raise interrupted from None
        final = current()
        with guard:
            probe = None
            return accepted and final and not refused
    finally:
        with guard:
            probe = interrupted = None


def _under_lock(slot, root, generation, pin, end, operation):
    reader = PolicyCaptureReader(root)
    parts = reader._parts
    slot.root = _walk(slot, parts, end)
    _lock(slot, end)
    _namespace(slot, parts, end)
    selected, selected_signature = reader._observe_selection(slot, slot.root, end)
    if selected.generation != generation or selected.wire_sha256 != pin:
        return False
    name = selected.wire_sha256 + ".bin"
    wire, payload_signature = reader._read_payload(slot, slot.root, end, name, selected)
    _tick(end)
    policy = admit_policy_bytes(wire)
    del wire

    def matches():
        _namespace(slot, parts, end)
        observed, signature = reader._observe_selection(slot, slot.root, end)
        _namespace(slot, parts, end)
        entry = _probe_entry(slot.root, name, end)
        pointer = _probe_entry(slot.root, _SELECTION_NAME, end)
        _tick(end)
        return (
            observed == selected and signature == selected_signature
            and _file_signature(pointer) == selected_signature
            and _file_signature(entry) == payload_signature
        )

    def probe(check_eligibility, membership):
        if not matches():
            return False
        if not check_eligibility:
            return True
        if type(membership) is EnrichedMembership:
            partitions = _enriched_partitions(policy, membership, end)
        else:
            partitions = unavailable_partitions(policy, membership)
        return matches() and type(partitions) is tuple and not partitions

    return _call_with_witnesses(operation, probe)


class SelectionPolicyHold:
    """One-shot custody under the caller's original monotonic end.

    Retain the object through success, refusal or interruption. An unresolved
    descriptor remains in its local slot. Ambiguous numbers are never retried.
    """

    def __init__(self, end: float):
        self._end = end if _valid_end(end) else None
        self._creator = os.getpid()
        self._guard = threading.Lock()
        self._used = False
        self._retained_slot = None

    @property
    def cleanup_pending(self) -> bool:
        return self._retained_slot is not None

    def run(
        self,
        root: str,
        *,
        generation: int,
        wire_sha256: str,
        operation: Callable[
            [Callable[[], bool], Callable[[Membership | EnrichedMembership], bool]], bool,
        ],
    ) -> bool:
        """Run once with scoped currentness and all-partitions eligibility witnesses."""
        if os.getpid() != self._creator or not self._guard.acquire(blocking=False):
            return False
        try:
            if self._used:
                return False
            self._used = True
            return self._run_once(root, generation, wire_sha256, operation)
        finally:
            self._guard.release()

    def _run_once(self, root, generation, pin, operation):
        end = self._end
        slot = failure = cleanup_fault = None
        accepted = clean = False
        try:
            if (
                not _valid_end(end) or not _root_path_ok(root)
                or type(generation) is not int or not 1 <= generation <= _MAX_GENERATION
                or type(pin) is not str or re.fullmatch(r"[0-9a-f]{64}", pin) is None
                or not callable(operation) or os.getuid() != os.geteuid()
            ):
                return False
            slot = _Slot()
            accepted = _under_lock(slot, root, generation, pin, end, operation)
        except BaseException as exc:
            failure = exc
        finally:
            if slot is not None:
                try:
                    clean, cleanup_fault = _cleanup(slot, float("inf"))
                except BaseException as exc:
                    cleanup_fault = exc
                if not clean:
                    self._retained_slot = slot
        fault = _first_fault(failure, cleanup_fault)
        if fault is not None and not isinstance(fault, Exception):
            raise fault from None
        if fault is not None or not accepted or not clean:
            return False
        try:
            _tick(end)
        except Exception:
            return False
        return True
