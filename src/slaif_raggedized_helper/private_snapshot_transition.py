"""Single-use enriched selection under externally held offline authority."""

import os
import threading
import time

from . import raw_snapshot_directory as directory
from . import raw_snapshot_selection as selection


class EnrichedTransition:
    """Hold one transition and its cleanup custody for the original absolute end.

    The supervisor holds the approved scope quiescent through confirmation.
    The approval and policy witnesses observe that scope. Writer exclusion
    for the pointer itself comes from the existing selector lock.

    The original and derived stores are borrowed. A false result with
    attempted true, or an interruption after attempted becomes true, leaves
    the current pointer uncertain to the caller. Reconciliation belongs to
    a separate authorized operation.
    """

    def __init__(self, end):
        self._end = end
        self._pid = os.getpid()
        self._guard = threading.Lock()
        self._used = False
        self._operation = None
        self._directories = []

    @property
    def attempted(self):
        """Whether the selector entered the atomic replacement boundary."""
        return self._operation is not None and self._operation.attempted

    @property
    def cleanup_pending(self):
        """Whether owned staging or descriptor custody remains unresolved."""
        op = self._operation
        if op is not None and (op.temp is not None or op.owner.fds or op.owner.unknown):
            return True
        return any(owner.fds or owner.unknown for owner in self._directories)

    def _retain_operation(self, operation):
        self._operation = operation

    def _new_directory_owner(self, end):
        owner = directory._Owner(end=end)
        self._directories.append(owner)
        return owner

    def select(
        self, originals, derived, store_root, *,
        candidate_snapshot_id, expected_generation, expected_pointer_bytes, owners,
        grants, restrictions, template_id, policy, runtime, policy_observation, approved,
        eligible=None,
    ):
        """Select the pinned destination once and confirm it with clean custody.

        An optional trusted eligibility witness receives the exact validated
        enriched membership before staging and again on readback. The caller
        holds its policy scope through selection. Both decisions must be
        exactly True. None retains selection with the existing witnesses.
        """
        if os.getpid() != self._pid or not self._guard.acquire(blocking=False):
            return False
        try:
            if self._used:
                return False
            self._used = True
            end = self._end
            directory._check(
                selection._startup_expectation(end, candidate_snapshot_id, expected_generation)
                and callable(approved) and callable(policy_observation) and type(policy) is str
                and (eligible is None or callable(eligible))
            )
            previous = (
                0 if expected_pointer_bytes is None
                else selection.parse_enriched_pointer(expected_pointer_bytes).generation
            )
            directory._check(expected_generation == previous + 1)

            def check_end():
                directory._check(self._end is end and time.monotonic() < end)

            def observe_policy():
                check_end()
                value = policy_observation()
                check_end()
                directory._check(type(value) is str and value == policy)
                return value

            def authorize():
                check_end()
                approval = approved()
                check_end()
                directory._check(approval is True)
                observe_policy()

            def check_expected(current):
                actual = None if current is None else current.pointer_bytes
                directory._check(actual == expected_pointer_bytes)

            def select_locked(op):
                selection._select(
                    op, originals, derived, candidate_snapshot_id, expected_pointer_bytes,
                    parse=selection.parse_enriched_pointer, encode=selection._encode_enriched,
                    check_expected=check_expected, verify_current=False, authorize=authorize,
                )

            authorize()
            load_validated = selection._enriched_directory(
                owners, grants, restrictions, template_id, policy, runtime, observe_policy,
                new_owner=lambda: self._new_directory_owner(end),
            )

            def load_eligible(originals, derived, root, snapshot_id):
                data = load_validated(originals, derived, root, snapshot_id)
                check_end()
                decision = eligible(data.membership)
                check_end()
                directory._check(decision is True)
                return data

            try:
                selection._run(
                    store_root, 30000, select_locked, kind=selection._ENRICHED_KIND,
                    directory=load_validated if eligible is None else load_eligible,
                    end=end, retain=self._retain_operation,
                )
            finally:
                if self._operation is not None:
                    # The quiescent operation owns cleanup state. Its loader and
                    # the borrowed validation scope have finished their lifetime.
                    self._operation.directory = None
            check_end()
            return not self.cleanup_pending
        except Exception:
            return False
        finally:
            self._guard.release()

    def retry_cleanup(self):
        """Retry known owned cleanup while quiescent in the creating process.

        Unknown closes remain unresolved. Cleanup never repeats selection.
        A clean consumed operation needs no further cleanup.
        """
        if os.getpid() != self._pid or not self._guard.acquire(blocking=False):
            return False
        try:
            if not self._used:
                return False
            interruption = None
            op = self._operation
            if op is not None and (op.temp is not None or op.owner.fds):
                try:
                    op.retry_cleanup()
                except Exception:
                    pass
                except BaseException as exc:
                    interruption = exc
            for owner in self._directories:
                if owner.fds:
                    fault = owner.cleanup()
                    if (
                        interruption is None
                        and fault is not None
                        and not isinstance(fault, Exception)
                    ):
                        interruption = fault
            if interruption is not None:
                raise interruption
            return not self.cleanup_pending
        finally:
            self._guard.release()
