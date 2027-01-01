"""One private offline snapshot selection under a pinned supervisor approval.

The trusted supervisor owns immutable inputs and exclusive offline custody.
A false result after the transition has attempted replacement calls for
separate read-only reconciliation. The original owner retains cleanup
custody and never replays selection.
"""

import os
import threading

from . import private_online_serving_candidate as candidate
from .context_command_input import _check_end
from .private_online_serving_plan import ApprovedServingPlan, read_approved_serving_plan
from .private_online_serving_stores import ExistingStorePair, _StorePairCustody, _first_fault
from .private_selection_approval import SelectionApproval, _valid_snapshot, read_selection_approval
from .private_selection_policy import SelectionPolicyHold
from .private_snapshot_transition import EnrichedTransition


class OfflineSelection:
    """Single-use coordinator retaining the exact transition and store owners."""

    def __init__(self, end: float):
        try:
            _check_end(end)
        except Exception:
            end = None
        self._end = end
        self._pid = os.getpid()
        self._guard = threading.Lock()
        self._used = False
        self._hold = self._pair = self._transition = None

    @property
    def attempted(self) -> bool:
        """Whether the selector entered the replacement boundary."""
        return self._transition is not None and self._transition.attempted

    @property
    def cleanup_pending(self) -> bool:
        """Whether any of this operation's owners still holds unresolved cleanup."""
        return (
            (self._hold is not None and self._hold.cleanup_pending)
            or (self._pair is not None and not _StorePairCustody._confirmed_clean(self._pair))
            or (self._transition is not None and self._transition.cleanup_pending)
        )

    def apply(
        self, action: str, candidate_snapshot_id: str, *, path: str, expected_sha256: str,
    ) -> bool:
        """Apply one exact activation or rollback approval under the original end."""
        if os.getpid() != self._pid or not self._guard.acquire(blocking=False):
            return False
        try:
            if self._used:
                return False
            self._used = True
            return self._apply(action, candidate_snapshot_id, path, expected_sha256)
        except Exception:
            return False
        finally:
            self._guard.release()

    def _apply(self, action, snapshot_id, path, pin):
        end = self._end
        _check_end(end)
        if type(action) is not str or action not in ("activate", "rollback"):
            return False
        if not _valid_snapshot(snapshot_id):
            return False
        approval = read_selection_approval(path, pin, end)
        if (
            type(approval) is not SelectionApproval or approval.action != action
            or approval.candidate_snapshot_id != snapshot_id
        ):
            return False

        def check_end():
            _check_end(end)
            if self._end is not end:
                raise ValueError

        plan = read_approved_serving_plan(approval.plan_path, approval.plan_sha256, end)
        if type(plan) is not ApprovedServingPlan:
            return False
        check_end()

        def pins_current():
            check_end()
            fresh = read_selection_approval(path, pin, end)
            if type(fresh) is not SelectionApproval or fresh != approval:
                return False
            current_plan = read_approved_serving_plan(approval.plan_path, approval.plan_sha256, end)
            check_end()
            return type(current_plan) is ApprovedServingPlan and current_plan == plan

        self._pair = pair = ExistingStorePair(end)
        self._transition = transition = EnrichedTransition(end)
        self._hold = hold = SelectionPolicyHold(end)

        def prepared_operation(current, eligible):
            if current() is not True or not pins_current():
                return False
            entered = confirmed = rejected = False
            borrowing = True
            thread = threading.current_thread()

            def select(
                originals, derived, snapshot_root, *, owners, grants, restrictions,
                template_id, policy, runtime, policy_observation, approved,
            ):
                nonlocal entered, confirmed, rejected
                if (
                    not borrowing or threading.current_thread() is not thread
                    or os.getpid() != self._pid or entered
                ):
                    rejected = True
                    return False
                entered = True
                if (
                    pair.end is not end or pair._claimed is not True
                    or originals is None or originals is not pair.original
                    or derived is None or derived is not pair.derived
                    or type(snapshot_root) is not str or snapshot_root != approval.snapshot_root
                    or not callable(approved)
                ):
                    return False

                selecting = True

                def transition_approved():
                    if (
                        not selecting or not borrowing or threading.current_thread() is not thread
                        or os.getpid() != self._pid
                    ):
                        return False
                    check_end()
                    return (
                        approved() is True and current() is True and pins_current()
                        and pair.original is originals and pair.derived is derived
                        and pair.end is end and not originals._closed and not derived._closed
                        and not originals._pending and not derived._pending
                    )

                try:
                    confirmed = transition.select(
                        originals, derived, snapshot_root,
                        candidate_snapshot_id=snapshot_id,
                        expected_generation=approval.expected_generation,
                        expected_pointer_bytes=approval.expected_pointer_bytes,
                        owners=owners, grants=grants, restrictions=restrictions,
                        template_id=template_id, policy=policy, runtime=runtime,
                        policy_observation=policy_observation, approved=transition_approved,
                        eligible=eligible,
                    ) is True
                finally:
                    selecting = False

                return confirmed

            try:
                released = candidate._with_serving_candidate(
                    approval.plan_path, approval.plan_sha256, candidate_snapshot_id=snapshot_id,
                    expected_generation=approval.expected_generation, pair=pair,
                    snapshot_root=approval.snapshot_root, policy_root=approval.policy_root,
                    operation=select,
                ) is True
            finally:
                borrowing = False
            fresh = pins_current()
            return (
                released and entered and confirmed and not rejected and fresh
                and current() is True and transition.attempted
                and not transition.cleanup_pending and _StorePairCustody._confirmed_clean(pair)
            )

        result = hold.run(
            approval.policy_root, generation=approval.policy_generation,
            wire_sha256=approval.policy_wire_sha256, operation=prepared_operation,
        )
        check_end()
        return result is True and self.attempted and not self.cleanup_pending

    def retry_cleanup(self) -> bool:
        """Retry only known unresolved owner cleanup while quiescent."""
        if os.getpid() != self._pid or not self._guard.acquire(blocking=False):
            return False
        try:
            if not self._used:
                return False
            transition_fault = pair_fault = None
            if self._transition is not None and self._transition.cleanup_pending:
                try:
                    self._transition.retry_cleanup()
                except BaseException as exc:
                    transition_fault = exc
            pair = self._pair
            if pair is not None and any(
                store is not None and not store._closed for store in (pair.original, pair.derived)
            ):
                try:
                    pair.release()
                except BaseException as exc:
                    pair_fault = exc
            fault = _first_fault(transition_fault, pair_fault)
            if fault is not None and not isinstance(fault, Exception):
                raise fault from None
            return fault is None and not self.cleanup_pending
        finally:
            self._guard.release()
