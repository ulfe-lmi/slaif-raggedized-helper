"""Bounded request-ownership lifecycle: admission, deadlines, scoped
cancellation, terminal release and the running/warmed readiness split.

The first implementation proof is centered on three interactions: the
completion-versus-deadline case, the concurrent cancel/finish/close case,
and bounded retirement of completed payloads.  A bounded two-thread event
fixture then observes concurrent transitions settling one terminal outcome
with exactly one release, the start/effect handoff across a blocked start,
eviction-safe re-admission through the per-admission operation handle, and
retained state that stays bounded across all owners and terminal records.
"""

from __future__ import annotations

import asyncio
from concurrent.futures import CancelledError, ThreadPoolExecutor
import math
from pathlib import Path
import sys
import threading
import time

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from slaif_raggedized_helper.rerank_request_ownership import (  # noqa: E402
    CANCELLED,
    CLOSED,
    EXPIRED,
    FAILED,
    PENDING,
    RUNNING,
    STARTING,
    SUCCESS,
    OwnershipError,
    RerankRequestOwner,
    Refused,
    clip_deadline,
)


class FakeClock:
    """A controllable monotonic clock."""

    def __init__(self, now: float = 1000.0) -> None:
        self.now = now

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class FakeCollaborator:
    """A controlled collaborator standing in for the future process."""

    def __init__(self, warm_ok: bool = True) -> None:
        self.warm_ok = warm_ok
        self.started: list[tuple[str, float]] = []
        self.cancelled: list[str] = []
        self.cancel_seen_states: list[str] = []
        self.warm_calls = 0
        self.stops = 0
        self.owner: RerankRequestOwner | None = None

    def start(self, request) -> None:
        self.started.append((request.request_id, request.deadline))

    def cancel(self, request) -> None:
        self.cancelled.append(request.request_id)
        if self.owner is not None:
            self.cancel_seen_states.append(self.owner.state(request.operation))

    def warm(self) -> None:
        self.warm_calls += 1
        if not self.warm_ok:
            raise RuntimeError("warm failed")

    def stop(self) -> None:
        self.stops += 1


def make_owner(
    max_pending: int = 2,
    max_inflight: int = 1,
    lifetime_seconds: float | None = None,
    warm_ok: bool = True,
    max_retained_results: int = 16,
    max_retained_owners: int = 16,
    max_terminal_records: int = 128,
) -> tuple[RerankRequestOwner, FakeClock, FakeCollaborator]:
    clock = FakeClock()
    col = FakeCollaborator(warm_ok=warm_ok)
    owner = RerankRequestOwner(
        max_pending=max_pending,
        max_inflight=max_inflight,
        clock=clock,
        collaborator=col,
        lifetime_seconds=lifetime_seconds,
        max_retained_results=max_retained_results,
        max_retained_owners=max_retained_owners,
        max_terminal_records=max_terminal_records,
    )
    return owner, clock, col


def _run_bounded_pair(a, b, timeout: float = 5.0) -> None:
    """Bounded two-thread event fixture: two actors overlap via a barrier."""
    barrier = threading.Barrier(2)

    def overlapped(fn):
        def run() -> None:
            barrier.wait(timeout=timeout)
            fn()

        return run

    threads = [
        threading.Thread(target=overlapped(a)),
        threading.Thread(target=overlapped(b)),
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=timeout)
    assert not any(thread.is_alive() for thread in threads)


def is_refused(value, reason: str) -> bool:
    return isinstance(value, Refused) and value.reason == reason


# --------------------------------------------------------------------- #
# First implementation proof: three interactions
# --------------------------------------------------------------------- #


def test_completion_checked_against_original_deadline_without_expiry_tick():
    """A completion after the original deadline is refused even when the
    expiry tick has not run; the outcome settles as EXPIRED and the slot
    stays owned by the exact operation until it actually stops."""
    owner, clock, _col = make_owner(max_pending=2, max_inflight=2)
    req1 = owner.admit("A", "r1", 5)  # deadline 1005
    req2 = owner.admit("A", "r2", 50)  # deadline 1050
    assert owner.dispatch() == "r1"
    assert owner.dispatch() == "r2"
    # Control: a completion before its original deadline succeeds without
    # any tick.
    clock.advance(4)  # t = 1004
    assert owner.finish("A", req2.operation, "early").state == "success"
    assert owner.results("A") == {"r2": "early"}
    # Past r1's original deadline, with no expiry tick having run: the
    # completion re-checks the deadline and refuses it.
    clock.advance(1)  # t = 1005
    assert owner.state(req1.operation) == RUNNING
    assert is_refused(owner.finish("A", req1.operation, "late"), "expired")
    assert owner.state(req1.operation) == EXPIRED
    assert owner.results("A") == {"r2": "early"}
    # The in-flight reservation is released exactly once, when the exact
    # work stops.
    assert owner.inflight_count == 1
    assert owner.stop_ack(req1.operation) is None
    assert owner.inflight_count == 0
    assert is_refused(owner.stop_ack(req1.operation), "terminal")
    assert owner.state(req1.operation) == EXPIRED


def test_concurrent_cancel_finish_close_settles_one_outcome_releases_once():
    """Concurrent terminal events settle one terminal outcome; the
    in-flight reservation is released exactly once when the exact work
    stops, and repeated close stops the collaborator exactly once."""
    owner, _clock, col = make_owner(max_pending=2, max_inflight=2)
    req1 = owner.admit("A", "r1", 10)
    req2 = owner.admit("A", "r2", 10)
    assert owner.dispatch() == "r1"
    assert owner.dispatch() == "r2"
    # The cancel settles r1's outcome first; a concurrent finish and a late
    # abnormal event are both refused and cannot change it.
    assert owner.cancel("A", req1.operation).state == CANCELLED
    assert is_refused(owner.finish("A", req1.operation, "x"), "terminal")
    assert is_refused(owner.abnormal(req1.operation), "terminal")
    assert owner.state(req1.operation) == CANCELLED
    assert owner.inflight_count == 2
    # The reservation is released exactly once, when the exact work stops.
    assert owner.stop_ack(req1.operation) is None
    assert owner.inflight_count == 1
    assert is_refused(owner.stop_ack(req1.operation), "terminal")
    assert owner.state(req1.operation) == CANCELLED
    # r2 completes normally and a late cancel on it is refused.
    assert owner.finish("A", req2.operation, "y").state == "success"
    assert is_refused(owner.cancel("A", req2.operation), "terminal")
    assert is_refused(owner.stop_ack(req2.operation), "terminal")
    assert owner.results("A") == {"r2": "y"}
    # Terminal release refuses while nothing changed, then completes; the
    # collaborator's stop is invoked exactly once across repeated close.
    assert owner.close() is None
    assert owner.close() is None
    assert col.stops == 1
    assert owner.status == "closed"
    assert owner.results("A") == {"r2": "y"}


def test_payload_history_retired_through_bounded_ownership():
    """Sequential work retires the oldest completed payloads through the
    bounded ownership state; the retained history never exceeds the bound
    and is never mixed between owners."""
    owner, _clock, _col = make_owner(max_pending=1, max_inflight=1, max_retained_results=2)
    for index in range(5):
        request_id = f"r{index}"
        req = owner.admit("A", request_id, 10)
        assert req.deadline == 1010.0
        assert owner.dispatch() == request_id
        assert owner.finish("A", req.operation, f"payload-{index}").state == "success"
    # The bounded ownership state retains only the two newest payloads.
    assert owner.results("A") == {"r3": "payload-3", "r4": "payload-4"}
    assert owner.retired("A") == 3
    assert owner.results("B") == {}
    assert owner.retired("B") == 0
    # The bound is per owner identity, not a shared queue.
    req_b = owner.admit("B", "r5", 10)
    assert not isinstance(req_b, Refused)
    assert owner.dispatch() == "r5"
    assert owner.finish("B", req_b.operation, "payload-b").state == "success"
    assert owner.results("B") == {"r5": "payload-b"}
    assert owner.results("A") == {"r3": "payload-3", "r4": "payload-4"}


@pytest.mark.parametrize("bad", [0, -1, True, "16"])
def test_owner_refuses_invalid_retained_bound(bad):
    clock = FakeClock()
    col = FakeCollaborator()
    with pytest.raises(OwnershipError):
        RerankRequestOwner(
            max_pending=1,
            max_inflight=1,
            clock=clock,
            collaborator=col,
            max_retained_results=bad,
        )


@pytest.mark.parametrize(
    "kwargs",
    [
        {"max_retained_owners": 0},
        {"max_retained_owners": True},
        {"max_terminal_records": -1},
        {"max_terminal_records": "128"},
    ],
)
def test_owner_refuses_invalid_cross_owner_bounds(kwargs):
    with pytest.raises(OwnershipError):
        make_owner(**kwargs)


# --------------------------------------------------------------------- #
# Requirement 1: separate pending/in-flight accounting at admission
# --------------------------------------------------------------------- #


def test_admission_accounts_pending_and_inflight_separately():
    owner, _clock, col = make_owner(max_pending=2, max_inflight=1)
    req1 = owner.admit("A", "r1", 10)
    assert req1.deadline == 1010.0
    assert (owner.pending_count, owner.inflight_count) == (1, 0)
    owner.admit("A", "r2", 10)
    assert (owner.pending_count, owner.inflight_count) == (2, 0)
    # Pending bound reached: refused, queue and accounting intact.
    assert is_refused(owner.admit("B", "r3", 10), "pending_full")
    assert owner.queue == ("r1", "r2")
    assert (owner.pending_count, owner.inflight_count) == (2, 0)
    # Explicit transition: the head pending entry becomes in-flight.
    assert owner.dispatch() == "r1"
    assert col.started == [("r1", 1010.0)]
    assert (owner.pending_count, owner.inflight_count) == (1, 1)
    # In-flight bound reached: r2 stays pending, a new admission is refused.
    assert is_refused(owner.admit("B", "r3", 10), "inflight_full")
    assert owner.queue == ("r2",)
    assert owner.finish("A", req1.operation, "ok-r1").state == "success"
    assert (owner.pending_count, owner.inflight_count) == (1, 0)
    # With an in-flight slot free the same admission is now accepted.
    assert owner.admit("B", "r3", 10).deadline == 1010.0
    assert (owner.pending_count, owner.inflight_count) == (2, 0)
    assert is_refused(owner.admit("B", "r4", 10), "pending_full")


def test_saturation_refusal_leaves_queue_and_accounting_intact():
    owner, _clock, col = make_owner(max_pending=1, max_inflight=1)
    req1 = owner.admit("A", "r1", 10)
    assert is_refused(owner.admit("A", "r2", 10), "pending_full")
    assert owner.queue == ("r1",)
    assert owner.state(req1.operation) == PENDING
    assert (owner.pending_count, owner.inflight_count) == (1, 0)
    assert col.started == []
    # The refused admission left no trace anywhere.
    assert is_refused(owner.state("op-9999999999"), "unknown")


# --------------------------------------------------------------------- #
# Admission shapes, duplicates and deadline clipping
# --------------------------------------------------------------------- #


@pytest.mark.parametrize(
    "kwargs",
    [
        {"owner": "", "request_id": "r1", "budget": 10},
        {"owner": "A", "request_id": "", "budget": 10},
        {"owner": "A", "request_id": 1, "budget": 10},
        {"owner": "A", "request_id": "r1", "budget": 0},
        {"owner": "A", "request_id": "r1", "budget": -1},
        {"owner": "A", "request_id": "r1", "budget": math.nan},
        {"owner": "A", "request_id": "r1", "budget": math.inf},
        {"owner": "A", "request_id": "r1", "budget": True},
    ],
)
def test_admit_refuses_invalid_shapes(kwargs):
    owner, _clock, _col = make_owner()
    with pytest.raises(OwnershipError):
        owner.admit(**kwargs)


def test_admit_refuses_duplicate_live_and_terminal_ids():
    owner, _clock, _col = make_owner(max_pending=3)
    req1 = owner.admit("A", "r1", 10)
    assert is_refused(owner.admit("A", "r1", 10), "duplicate")
    assert is_refused(owner.admit("B", "r1", 10), "duplicate")
    owner.dispatch()
    assert owner.finish("A", req1.operation, "x").state == "success"
    # The admitted identity stays consumed while the terminal record is
    # observable: no re-admission after terminal.
    assert is_refused(owner.admit("A", "r1", 10), "duplicate")


def test_deadline_derives_once_from_shorter_budget_and_never_extends():
    owner, clock, col = make_owner(max_pending=4, lifetime_seconds=5)
    # At t = 1000 the owner lifetime ends at 1005.
    req1 = owner.admit("A", "r1", 3)
    assert req1.deadline == 1003.0
    # The owner lifetime clips the longer request budget.
    req2 = owner.admit("A", "r2", 10)
    assert req2.deadline == 1005.0
    assert owner.admit("A", "r3", 10).deadline == 1005.0
    assert owner.dispatch() == "r1"
    # Before the derived deadline r1 is still live.
    clock.advance(2)
    assert owner.process_deadlines() == ()
    assert owner.state(req1.operation) == RUNNING
    # At exactly the once-derived deadline r1 expires: the deadline did not
    # extend while r1 was pending or running.
    clock.advance(1.5)
    assert owner.process_deadlines() == (req1.operation,)
    assert owner.state(req1.operation) == EXPIRED
    assert owner.stop_ack(req1.operation) is None
    # The next dispatch starts r2 with the same once-derived clipped
    # deadline (1005), not the unclipped request budget (1010).
    assert req2.deadline == 1005.0
    assert owner.dispatch() == "r2"
    assert col.started == [("r1", 1003.0), ("r2", 1005.0)]
    assert owner.finish("A", req2.operation, "x").state == "success"
    assert owner.results("A") == {"r2": "x"}


def test_clip_deadline_only_shortens():
    assert clip_deadline(10.0, 5.0) == 15.0
    assert clip_deadline(10.0, 5.0, 12.0) == 12.0
    assert clip_deadline(10.0, 1.0, 12.0) == 11.0
    # A later owner end never extends the derived deadline.
    assert clip_deadline(10.0, 5.0, 20.0) == 15.0


def test_admit_refused_when_no_budget_remains():
    owner, clock, _col = make_owner(max_pending=2, lifetime_seconds=5)
    clock.advance(5)  # the owner lifetime is exhausted at t = 1005
    assert is_refused(owner.admit("A", "r1", 10), "expired_at_admit")


# --------------------------------------------------------------------- #
# Requirement 2: queue expiry, running expiry, late results
# --------------------------------------------------------------------- #


def test_queue_expiry_releases_pending_slot_before_dispatch():
    owner, clock, col = make_owner(max_pending=2, max_inflight=2)
    req1 = owner.admit("A", "r1", 50)  # deadline 1050
    req2 = owner.admit("A", "r2", 5)  # deadline 1005
    assert owner.dispatch() == "r1"
    assert col.started == [("r1", 1050.0)]
    clock.advance(10)  # t = 1010: only the pending r2 has expired
    assert owner.process_deadlines() == (req2.operation,)
    # The pending slot was released before dispatch and r2 never started.
    assert (owner.pending_count, owner.inflight_count) == (0, 1)
    assert owner.state(req2.operation) == EXPIRED
    assert owner.dispatch() is None
    assert col.started == [("r1", 1050.0)]
    # A new admission fits into the released pending slot.
    assert owner.admit("A", "r3", 50).deadline == 1060.0
    assert (owner.pending_count, owner.inflight_count) == (1, 1)
    assert owner.finish("A", req1.operation, "done").state == "success"
    assert owner.dispatch() == "r3"
    assert col.started == [("r1", 1050.0), ("r3", 1060.0)]


def test_expiry_while_running_terminates_result_and_holds_slot_until_stopped():
    owner, clock, _col = make_owner(max_pending=1, max_inflight=1)
    req1 = owner.admit("A", "r1", 5)
    owner.dispatch()
    assert (owner.pending_count, owner.inflight_count) == (0, 1)
    clock.advance(10)
    assert owner.process_deadlines() == (req1.operation,)
    # The caller result is terminal, but the in-flight slot stays owned by
    # the exact operation until it has actually stopped.
    assert owner.state(req1.operation) == EXPIRED
    assert owner.inflight_count == 1
    assert is_refused(owner.finish("A", req1.operation, "late"), "terminal")
    assert owner.results("A") == {}
    assert owner.stop_ack(req1.operation) is None
    assert owner.inflight_count == 0
    assert owner.state(req1.operation) == EXPIRED


def test_late_result_cannot_change_terminal_or_cross_identity():
    owner, clock, _col = make_owner(max_pending=2, max_inflight=2)
    req1 = owner.admit("A", "r1", 5)
    req2 = owner.admit("A", "r2", 50)
    assert owner.dispatch() == "r1"
    assert owner.dispatch() == "r2"
    clock.advance(10)  # t = 1010: past r1's deadline, no tick has run
    # A late result for the expired identity: refused and discarded, the
    # terminal outcome settled by the completion deadline re-check.
    assert is_refused(owner.finish("A", req1.operation, "late-A"), "expired")
    assert owner.state(req1.operation) == EXPIRED
    assert owner.results("A") == {}
    # A foreign owner cannot claim the terminal identity either.
    assert is_refused(owner.finish("B", req1.operation, "late-B"), "foreign")
    assert owner.results("B") == {}
    # The other live identity still receives exactly its own result.
    assert owner.finish("A", req2.operation, "ok-r2").state == "success"
    assert owner.results("A") == {"r2": "ok-r2"}
    assert owner.results("B") == {}
    # A result naming an unknown operation is refused content-free.
    assert is_refused(owner.finish("A", "op-9999999999", "x"), "unknown")


# --------------------------------------------------------------------- #
# Requirement 3: owner-scoped cancellation
# --------------------------------------------------------------------- #


def test_owner_scoped_cancel_pending_removes_only_that_entry():
    owner, _clock, col = make_owner(max_pending=3, max_inflight=1)
    req1 = owner.admit("A", "r1", 10)
    req2 = owner.admit("A", "r2", 10)
    assert owner.cancel("A", req1.operation).state == CANCELLED
    assert owner.state(req1.operation) == CANCELLED
    assert owner.state(req2.operation) == PENDING
    assert owner.queue == ("r2",)
    assert (owner.pending_count, owner.inflight_count) == (1, 0)
    assert col.cancelled == []


def test_running_cancel_observable_and_release_after_quiescence():
    owner, _clock, col = make_owner(max_pending=1, max_inflight=1)
    req1 = owner.admit("A", "r1", 10)
    owner.dispatch()
    assert owner.cancel("A", req1.operation).state == CANCELLED
    # Observable to the controlled collaborator; the slot is held until the
    # operation reports quiescence.
    assert col.cancelled == ["r1"]
    assert owner.state(req1.operation) == CANCELLED
    assert owner.inflight_count == 1
    assert is_refused(owner.finish("A", req1.operation, "late"), "terminal")
    assert owner.stop_ack(req1.operation) is None
    assert owner.inflight_count == 0
    assert owner.state(req1.operation) == CANCELLED


def test_foreign_cancel_refused_and_request_untouched():
    owner, _clock, col = make_owner(max_pending=2, max_inflight=2)
    req1 = owner.admit("A", "r1", 10)
    req2 = owner.admit("A", "r2", 10)
    assert owner.dispatch() == "r1"
    assert owner.dispatch() == "r2"
    # Independent refused foreign cancellation (requirement 4).
    assert is_refused(owner.cancel("B", req1.operation), "foreign")
    assert is_refused(owner.cancel("B", req2.operation), "foreign")
    assert col.cancelled == []
    assert (owner.state(req1.operation), owner.state(req2.operation)) == (RUNNING, RUNNING)
    # Both requests still complete for their own owner.
    assert owner.finish("A", req1.operation, "x").state == "success"
    assert owner.finish("A", req2.operation, "y").state == "success"
    assert owner.results("A") == {"r1": "x", "r2": "y"}


# --------------------------------------------------------------------- #
# Close ordering
# --------------------------------------------------------------------- #


def test_close_refused_while_inflight_then_completes_after_terminal():
    owner, _clock, col = make_owner(max_pending=2, max_inflight=1)
    req1 = owner.admit("A", "r1", 10)
    req2 = owner.admit("A", "r2", 10)
    owner.dispatch()
    # In flight: terminal release is refused and nothing is released.
    assert is_refused(owner.close(), "busy")
    assert col.stops == 0
    assert owner.status == "running"
    # After the exact operation terminates, close completes and the pending
    # entry is terminal CLOSED.
    assert owner.finish("A", req1.operation, "x").state == "success"
    assert owner.inflight_count == 0
    assert owner.close() is None
    assert col.stops == 1
    assert owner.state(req2.operation) == CLOSED
    assert owner.pending_count == 0
    assert owner.status == "closed"


def test_admission_after_close_refused():
    owner, _clock, _col = make_owner()
    assert owner.close() is None
    assert is_refused(owner.admit("A", "r1", 10), "closed")


# --------------------------------------------------------------------- #
# Requirement 4: running vs warmed readiness, truthful on failures
# --------------------------------------------------------------------- #


def test_running_and_warmed_readiness_are_distinct():
    owner, _clock, col = make_owner()
    assert owner.status == "running"
    assert owner.readiness() is False
    assert owner.warm() is None
    assert col.warm_calls == 1
    assert owner.status == "warmed"
    assert owner.readiness() is True
    # A second warm keeps the truthful warmed state.
    assert owner.warm() is None
    assert owner.status == "warmed"
    assert owner.readiness() is True


def test_warm_failure_abnormal_and_close_preserve_truthful_readiness():
    # (a) Controlled warm failure: readiness never becomes true.
    failed, _clock, fcol = make_owner(warm_ok=False)
    assert is_refused(failed.warm(), "warm_failed")
    assert fcol.warm_calls == 1
    assert failed.status == "running"
    assert failed.readiness() is False
    # (b) Abnormal operation termination on a warmed collaborator: the
    # request is terminal FAILED with its slot released, while readiness
    # truthfully stays true because the collaborator itself is still
    # running and warmed.
    owner, _clock, col = make_owner(max_inflight=1)
    assert owner.warm() is None
    req1 = owner.admit("A", "r1", 10)
    owner.dispatch()
    assert owner.abnormal(req1.operation).state == FAILED
    assert owner.inflight_count == 0
    assert owner.results("A") == {}
    assert owner.status == "warmed"
    assert owner.readiness() is True
    # A result for the abnormally terminated identity is still refused.
    assert is_refused(owner.finish("A", req1.operation, "late"), "terminal")
    # (c) Close clears readiness.
    assert owner.close() is None
    assert owner.status == "closed"
    assert owner.readiness() is False


# --------------------------------------------------------------------- #
# Concurrent transitions: one terminal outcome, one release, total bound
# --------------------------------------------------------------------- #


def test_two_thread_cancel_finish_settles_one_terminal_and_releases_once():
    owner, _clock, col = make_owner(max_pending=2, max_inflight=2)
    col.owner = owner
    req = owner.admit("A", "r1", 50)
    col.operation = req.operation
    assert owner.dispatch() == "r1"
    assert owner.state(req.operation) == RUNNING
    outcomes: dict[str, object] = {}

    def racer_cancel() -> None:
        outcomes["cancel"] = owner.cancel("A", req.operation)

    def racer_finish() -> None:
        outcomes["finish"] = owner.finish("A", req.operation, "x")

    _run_bounded_pair(racer_cancel, racer_finish)
    cancel_outcome = outcomes["cancel"]
    finish_outcome = outcomes["finish"]
    # Exactly one terminal outcome; the other actor is refused terminal.
    assert is_refused(cancel_outcome, "terminal") + is_refused(finish_outcome, "terminal") == 1
    # The external cancel effect runs only for the winning cancel, and it
    # observes the terminal state already established.
    if is_refused(cancel_outcome, "terminal"):
        assert col.cancelled == []
    else:
        assert col.cancelled == ["r1"]
        assert col.cancel_seen_states == [CANCELLED]
    assert owner.state(req.operation) in (SUCCESS, CANCELLED)
    # The in-flight reservation is released exactly once when the exact
    # work stops.
    if owner.state(req.operation) == SUCCESS:
        assert owner.inflight_count == 0
        assert is_refused(owner.stop_ack(req.operation), "terminal")
    else:
        assert owner.inflight_count == 1
        assert owner.stop_ack(req.operation) is None
        assert owner.inflight_count == 0
        assert is_refused(owner.stop_ack(req.operation), "terminal")


def test_two_thread_competing_close_stops_exactly_once():
    owner, _clock, col = make_owner(max_pending=2, max_inflight=1)
    req = owner.admit("A", "r1", 50)
    assert owner.dispatch() == "r1"
    outcomes: dict[str, object] = {}
    # In flight: both competing closes are refused and stop is untouched.
    _run_bounded_pair(
        lambda: outcomes.__setitem__("a", owner.close()),
        lambda: outcomes.__setitem__("b", owner.close()),
    )
    assert is_refused(outcomes["a"], "busy") and is_refused(outcomes["b"], "busy")
    assert col.stops == 0
    assert owner.status == "running"
    # After the exact work stops, competing closes settle once: the
    # collaborator stop is invoked exactly once.
    assert owner.finish("A", req.operation, "done").state == "success"
    _run_bounded_pair(
        lambda: outcomes.__setitem__("c", owner.close()),
        lambda: outcomes.__setitem__("d", owner.close()),
    )
    # The loser may observe the in-flight stop effect (busy) or the
    # settled close (no-op); the stop is invoked exactly once either way.
    for key in ("c", "d"):
        assert outcomes[key] is None or is_refused(outcomes[key], "busy")
    assert col.stops == 1
    assert owner.status == "closed"
    assert owner.state(req.operation) == SUCCESS


def test_warmed_status_rechecked_after_abnormal_and_failed_rewarm():
    owner, _clock, col = make_owner(max_pending=1, max_inflight=1)
    assert owner.warm() is None
    assert (owner.status, owner.readiness()) == ("warmed", True)
    req = owner.admit("A", "r1", 50)
    assert owner.dispatch() == "r1"
    # Abnormal operation termination: the collaborator itself is still
    # running and warmed, so the split stays truthful.
    assert owner.abnormal(req.operation).state == FAILED
    assert (owner.status, owner.readiness()) == ("warmed", True)
    # A failed later warm attempt drops readiness truthfully.
    col.warm_ok = False
    assert is_refused(owner.warm(), "warm_failed")
    assert (owner.status, owner.readiness()) == ("running", False)
    # A successful re-warm restores it.
    col.warm_ok = True
    assert owner.warm() is None
    assert (owner.status, owner.readiness()) == ("warmed", True)


@pytest.mark.parametrize(
    "interruption",
    [KeyboardInterrupt, SystemExit, asyncio.CancelledError, CancelledError, InterruptedError],
    ids=["keyboard", "system-exit", "async-cancel", "future-cancel", "interrupted-io"],
)
def test_interrupted_rewarm_preserves_identity_and_clears_readiness(interruption):
    owner, _clock, col = make_owner()
    ordinary_warm = col.warm
    error = interruption()
    observed = []
    assert owner.warm() is None
    assert (owner.status, owner.readiness()) == ("warmed", True)

    def interrupted_warm() -> None:
        observed.append((owner.status, owner.readiness(), owner.close()))
        raise error

    col.warm = interrupted_warm
    with pytest.raises(interruption) as caught:
        owner.warm()
    assert caught.value is error
    [(status, readiness, close)] = observed
    assert (status, readiness) == ("running", False)
    assert is_refused(close, "busy")
    assert col.stops == 0
    assert (owner.status, owner.readiness()) == ("running", False)

    col.warm = ordinary_warm
    assert owner.warm() is None
    assert (owner.status, owner.readiness()) == ("warmed", True)
    assert owner.close() is None
    assert owner.close() is None
    assert col.stops == 1
    assert is_refused(owner.warm(), "closed")
    assert col.warm_calls == 2
    assert (owner.status, owner.readiness()) == ("closed", False)


@pytest.mark.parametrize("newer_succeeds", [False, True], ids=["newer-fails", "newer-succeeds"])
def test_latest_started_warm_owns_readiness_when_an_older_attempt_finishes_last(newer_succeeds):
    owner, _clock, col = make_owner()
    ordinary_warm = col.warm
    entered = threading.Event()
    release = threading.Event()
    assert owner.warm() is None

    def older_warm() -> None:
        entered.set()
        if not release.wait(timeout=5):
            pytest.fail("older warm callback did not receive its release")
        if newer_succeeds:
            raise RuntimeError("older warm failed")

    col.warm = older_warm
    with ThreadPoolExecutor(max_workers=1) as pool:
        older = pool.submit(owner.warm)
        try:
            assert entered.wait(timeout=5)
            assert (owner.status, owner.readiness()) == ("running", False)
            assert is_refused(owner.close(), "busy")
            col.warm = ordinary_warm
            col.warm_ok = newer_succeeds
            newer = owner.warm()
            if newer_succeeds:
                assert newer is None
            else:
                assert is_refused(newer, "warm_failed")
            expected = ("warmed", True) if newer_succeeds else ("running", False)
            assert (owner.status, owner.readiness()) == expected
            assert is_refused(owner.close(), "busy")
            assert col.stops == 0
        finally:
            release.set()
        result = older.result(timeout=5)
    if newer_succeeds:
        assert is_refused(result, "warm_failed")
    else:
        assert result is None
    assert (owner.status, owner.readiness()) == expected

    col.warm_ok = True
    assert owner.warm() is None
    assert (owner.status, owner.readiness()) == ("warmed", True)
    assert owner.close() is None
    assert col.stops == 1


def test_total_retention_bounded_across_owners():
    owner, _clock, _col = make_owner(
        max_pending=1,
        max_inflight=1,
        max_retained_results=2,
        max_retained_owners=2,
    )
    for owner_id in ("A", "B", "C", "D"):
        request_id = f"r-{owner_id}"
        req = owner.admit(owner_id, request_id, 10)
        assert not isinstance(req, Refused)
        assert owner.dispatch() == request_id
        assert owner.finish(owner_id, req.operation, f"p-{owner_id}").state == "success"
    # The oldest owners' bounded state is retired to hold the total bound.
    assert owner.results("A") == {}
    assert owner.retired("A") == 0
    assert owner.results("B") == {}
    assert owner.retired("B") == 0
    assert owner.results("C") == {"r-C": "p-C"}
    assert owner.results("D") == {"r-D": "p-D"}


def test_terminal_records_bounded_and_late_results_still_refused():
    owner, _clock, _col = make_owner(max_pending=1, max_inflight=1, max_terminal_records=3)
    ops = []
    for index in range(5):
        request_id = f"r{index}"
        req = owner.admit("A", request_id, 50)
        ops.append(req.operation)
        assert owner.dispatch() == request_id
        assert owner.finish("A", req.operation, "done").state == "success"
    # Only the newest terminal records remain observable.
    assert is_refused(owner.state(ops[0]), "unknown")
    assert is_refused(owner.state(ops[1]), "unknown")
    assert owner.state(ops[2]) == SUCCESS
    assert owner.state(ops[4]) == SUCCESS
    # Late results for evicted and retained terminal operations are both
    # refused, content-free.
    assert is_refused(owner.finish("A", ops[0], "late"), "unknown")
    assert is_refused(owner.finish("A", ops[4], "late"), "terminal")


# --------------------------------------------------------------------- #
# Start and effect handoffs across a blocked start
# --------------------------------------------------------------------- #


def test_blocked_start_defers_cancel_effect_until_start_acknowledged():
    owner, _clock, col = make_owner(max_pending=1, max_inflight=1)
    release = threading.Event()

    def blocking_start(request):
        col.started.append((request.request_id, request.deadline))
        release.wait(timeout=5)

    col.start = blocking_start
    req = owner.admit("A", "r1", 50)
    dispatcher = threading.Thread(target=owner.dispatch)
    dispatcher.start()
    deadline = time.monotonic() + 5
    while not col.started and time.monotonic() < deadline:
        time.sleep(0.01)
    assert col.started == [("r1", 1050.0)]
    assert owner.state(req.operation) == STARTING
    # Cancel lands while the start is in flight: the outcome settles, the
    # single collaborator effect is deferred, and the slot is not released.
    assert owner.cancel("A", req.operation).state == CANCELLED
    assert col.cancelled == []
    assert owner.inflight_count == 1
    # Close cannot race the outstanding start, and a late result cannot
    # land on a start that has not been acknowledged.
    assert is_refused(owner.close(), "busy")
    assert is_refused(owner.finish("A", req.operation, "late"), "terminal")
    # The start is acknowledged: exactly one actual cancel is issued.
    release.set()
    dispatcher.join(timeout=5)
    assert not dispatcher.is_alive()
    assert col.cancelled == ["r1"]
    assert owner.state(req.operation) == CANCELLED
    assert owner.inflight_count == 1
    # Quiescence releases exactly once.
    assert owner.stop_ack(req.operation) is None
    assert owner.inflight_count == 0
    assert is_refused(owner.stop_ack(req.operation), "terminal")


def test_evicted_operation_cannot_affect_readmitted_same_id():
    owner, _clock, _col = make_owner(max_pending=1, max_inflight=1, max_terminal_records=2)
    op1 = owner.admit("A", "r1", 50)
    assert owner.dispatch() == "r1"
    assert owner.finish("A", op1.operation, "p1").state == "success"
    op2 = owner.admit("A", "r2", 50)
    assert owner.dispatch() == "r2"
    assert owner.finish("A", op2.operation, "p2").state == "success"
    op3 = owner.admit("A", "r3", 50)
    assert owner.dispatch() == "r3"
    assert owner.finish("A", op3.operation, "p3").state == "success"
    # op1's terminal record has left the bounded window; the same owner and
    # request ID may now be admitted again as a new operation.
    req4 = owner.admit("A", "r1", 50)
    assert not isinstance(req4, Refused)
    op4 = req4.operation
    assert op4 != op1.operation
    assert is_refused(owner.state(op1.operation), "unknown")
    # Late completion and quiescence for the evicted operation are refused
    # and cannot touch the new operation.
    assert is_refused(owner.finish("A", op1.operation, "late"), "unknown")
    assert is_refused(owner.stop_ack(op1.operation), "unknown")
    assert owner.state(op4) == PENDING
    assert owner.dispatch() == "r1"
    assert owner.finish("A", op4, "p4").state == "success"
    # The new operation's payload replaces the evicted one under the same
    # request ID, retired through the bounded ownership state.
    assert owner.results("A") == {"r1": "p4", "r2": "p2", "r3": "p3"}
    assert owner.retired("A") == 1


def test_late_warm_holds_close_busy_then_settles_readiness():
    owner, _clock, col = make_owner(max_pending=1, max_inflight=1)
    release = threading.Event()

    def blocking_warm() -> None:
        col.warm_calls += 1
        release.wait(timeout=5)

    col.warm = blocking_warm
    warmer = threading.Thread(target=owner.warm)
    warmer.start()
    deadline = time.monotonic() + 5
    while col.warm_calls != 1 and time.monotonic() < deadline:
        time.sleep(0.01)
    # While the warm is in flight close is busy.
    assert is_refused(owner.close(), "busy")
    assert col.stops == 0
    # The warm settles late; it cannot report readiness after teardown,
    # and the busy close succeeds on retry.
    release.set()
    warmer.join(timeout=5)
    assert not warmer.is_alive()
    assert owner.close() is None
    assert col.stops == 1
    assert owner.status == "closed"
    assert owner.readiness() is False


def test_blocked_cancel_holds_close_busy_until_effect_returns():
    owner, _clock, col = make_owner(max_pending=1, max_inflight=1)
    release = threading.Event()

    def blocking_cancel(request):
        col.cancelled.append(request.request_id)
        release.wait(timeout=5)

    col.cancel = blocking_cancel
    req = owner.admit("A", "r1", 50)
    assert owner.dispatch() == "r1"
    outcomes: dict[str, object] = {}

    def racer_cancel() -> None:
        outcomes["cancel"] = owner.cancel("A", req.operation)

    canceller = threading.Thread(target=racer_cancel)
    canceller.start()
    deadline = time.monotonic() + 5
    while not col.cancelled and time.monotonic() < deadline:
        time.sleep(0.01)
    assert col.cancelled == ["r1"]
    assert owner.state(req.operation) == CANCELLED
    # The exact quiescence callback arrives while the cancel effect is
    # still outstanding: the reservation releases, but close stays busy.
    assert owner.stop_ack(req.operation) is None
    assert owner.inflight_count == 0
    assert is_refused(owner.close(), "busy")
    assert col.stops == 0
    # The cancel effect returns; close then completes with exactly one stop.
    release.set()
    canceller.join(timeout=5)
    assert not canceller.is_alive()
    assert outcomes["cancel"].state == CANCELLED
    assert owner.close() is None
    assert col.stops == 1
    assert owner.status == "closed"


# --------------------------------------------------------------------- #
# Requirement 5: one causal progression over overlapping admitted requests
# --------------------------------------------------------------------- #


def test_causal_progression_overlapping_requests_controlled_clock():
    owner, clock, col = make_owner(max_pending=2, max_inflight=2)
    transitions: list[tuple[str, str]] = []

    def observe(label: str) -> None:
        transitions.append((label, owner.status))

    # Admission of overlapping requests at t = 1000.
    assert owner.warm() is None
    observe("warmed")
    req1 = owner.admit("A", "r1", 20)  # deadline 1020
    req2 = owner.admit("A", "r2", 10)  # deadline 1010
    observe("admitted-two")
    # Independent refused foreign cancellation before any dispatch.
    assert is_refused(owner.cancel("B", req2.operation), "foreign")
    assert owner.dispatch() == "r1"
    # t = 1010: r2's pending deadline passes; its slot is released before
    # any further dispatch.
    clock.advance(10)
    assert owner.process_deadlines() == (req2.operation,)
    assert owner.state(req2.operation) == EXPIRED
    observe("r2-expired-pending")
    # A third overlapping admission fills the pending slot.
    req3 = owner.admit("A", "r3", 20)
    assert req3.deadline == 1030.0
    assert owner.dispatch() == "r3"
    assert col.started == [("r1", 1020.0), ("r3", 1030.0)]
    # t = 1020: r1 expires while running; the slot stays with the operation.
    clock.advance(10)
    assert owner.process_deadlines() == (req1.operation,)
    assert owner.state(req1.operation) == EXPIRED
    assert owner.inflight_count == 2
    assert is_refused(owner.finish("A", req1.operation, "late"), "terminal")
    assert owner.stop_ack(req1.operation) is None
    assert owner.inflight_count == 1
    observe("r1-expired-running")
    # Cancel r3 while running: observable, released after quiescence.
    assert owner.cancel("A", req3.operation).state == CANCELLED
    assert col.cancelled == ["r3"]
    assert owner.stop_ack(req3.operation) is None
    # State transition on error: r4 starts and dies abnormally.
    req4 = owner.admit("A", "r4", 5)
    assert req4.deadline == 1025.0
    assert owner.dispatch() == "r4"
    assert owner.abnormal(req4.operation).state == FAILED
    assert owner.inflight_count == 0
    observe("r4-failed")
    # Terminal release completes; readiness is truthful at the end.
    assert owner.close() is None
    assert col.stops == 1
    assert owner.readiness() is False
    observe("closed")
    assert transitions == [
        ("warmed", "warmed"),
        ("admitted-two", "warmed"),
        ("r2-expired-pending", "warmed"),
        ("r1-expired-running", "warmed"),
        ("r4-failed", "warmed"),
        ("closed", "closed"),
    ]
    assert owner.results("A") == {}
