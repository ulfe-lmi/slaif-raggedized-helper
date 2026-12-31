"""Bounded current policy and startup snapshot observation for the
private serving owners (objective 014,
PAR-014-SERVING-CURRENT-POLICY-OBSERVATION-A and
PAR-014-SERVING-STARTUP-SNAPSHOT-POLICY-A).

One private bounded observation between the reviewed private policy
capture reader and the reviewed serving status projection: it
receives the existing trusted PolicyCaptureReader and one trusted
finite absolute observation end, captures the actual selected policy
through the reader's reviewed observe-semantic-parse-payload capture,
uses the existing semantic policy parser over the captured wire
bytes, and re-observes the same source record through the reader
before release.  It returns the exact existing redacted
PolicyObservation whose epoch is the observed policy publication
generation and whose readiness represents the admitted policy at
that observation; the one fixed content-free observation refusal
keeps every other bounded cause.  Current request authority remains
with the ordinary input owner, and the snapshot publication
generation, model observations and status selection remain their
existing distinct projection inputs, outside this owner.

A second private bounded startup observation associates the two
reviewed facts before the startup status producer can supply the
existing SnapshotObservation: it receives the same trusted
PolicyCaptureReader, the expected selected enriched snapshot
identity and generation, the borrowed caller-owned open resident
CPU encoder, the existing approved source and derived stores and
the existing explicit enriched loader context, and one trusted
finite absolute observation end that spans the whole work.  It
obtains the exact current policy selection through the existing
capture and semantic policy admission path, invokes the reviewed
selected enriched observation under the same end, re-observes the
policy through the same trusted reader and compares the exact
captured selection bytes and generation, and then releases the
exact existing bounded SnapshotObservation with the observed
policy epoch, the checked snapshot identity and the ready flag;
the final original-end check follows result construction, and the
same one fixed content-free observation refusal keeps every other
bounded cause.  The operation returns one point-in-time trusted
startup observation: current readiness reobservation, the full
serving selection, the worker incarnation, the gateway live
qualification and the operator entry remain separate.

Safety structure:

1. the observation end is bound before any reader work: the exact
   finite float, not already at or past the current monotonic time,
   so a foreign or spent end keeps the one fixed content-free
   observation refusal with zero reader work;
2. the reader is the exact reviewed PolicyCaptureReader type, bound
   by exact type before any operation;
3. the one fixed finite budget: each reader call budget is computed
   from the original remaining duration, the accepted reader cap is
   applied before any whole-millisecond conversion, and the budget
   refuses before the call below the reader's 1 ms minimum, so no
   reader operation outlives the accepted cap and no overflow-prone
   conversion is reached for a large finite end;
4. only then the capture of the actual selected policy through the
   reader's reviewed capture, whose fixed typed capture refusal
   keeps the owner's one fixed content-free observation refusal and
   whose non-Exception interruptions preserve their original
   identity;
5. the existing semantic policy parser over the captured wire
   bytes, between the capture and the exact final selection reread:
   its fixed typed wire refusal keeps the one fixed content-free
   cause, and the reader's reviewed cleanup and semantic admission
   stay with the reader;
6. the final reread re-observes the same source record through the
   reader's plain selection observation before release, with a
   crossing observed at the capture, the semantic admission or the
   reread boundary refusing before any observation release;
7. the observed record's exact publication generation and exact
   selection bytes must hold through the reread; the result is
   constructed, and the final clock observation runs immediately
   before the outward release after constructing the result, so no
   observation is released after the cutoff; and
8. the refusal account is the owner's own one fixed content-free
   observation refusal: a single fixed reason for every refusal
   cause, no policy payload, wire byte, root path or lower-level
   error text retained, and a partially initialized nominal refusal
   - a foreign field value or a missing slot - stays content-free
   in its outward representation.

The owner performs no model work, no write, no listener operation
and no status projection; the released observation carries only the
publication generation and the readiness flag.  All synthetic and
offline; no representative measurement, deployed service, GPU,
precision or installed-service qualification is established.
Baseline NOT_RUN. DHA NONE.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass

from . import private_online_revision_binding as bindings
from . import private_online_serving_status as pss
from . import private_policy_capture as ppc
from . import raw_snapshot_selection as rss
from . import supplied_policy_wire as wire
from .private_policy_request import _MAX_DEADLINE_MS
from .source_admission import AdmissionError

__all__ = [
    "OBSERVATION_OUTCOME_KINDS",
    "OBSERVATION_REFUSAL_REASONS",
    "KIND_REFUSED",
    "REASON_OBSERVATION",
    "PrivatePolicyObservationRefusal",
    "observe_current_serving_policy",
]

# The owner's closed fixed outward vocabulary: one outcome kind and
# one refusal reason for every refusal cause.
KIND_REFUSED = "refused"
REASON_OBSERVATION = "current policy observation refused"

OBSERVATION_OUTCOME_KINDS = frozenset({KIND_REFUSED})
OBSERVATION_REFUSAL_REASONS = frozenset({REASON_OBSERVATION})

# Attribute presence is checked before any use: a partially
# initialized nominal refusal maps to the fixed content-free
# representation before any unset slot is used.
_MISSING = object()


@dataclass(frozen=True, slots=True, repr=False)
class PrivatePolicyObservationRefusal:
    """The owner's one fixed content-free observation refusal: no
    policy payload, wire byte, root path or lower-level error text,
    and no caught cause or context retained."""

    kind: str
    reason: str

    def __repr__(self) -> str:
        # Only the owner's closed fixed vocabulary is admitted to the
        # outward representation; a partially initialized nominal
        # refusal - a foreign field value or a missing slot - stays
        # content-free.
        kind = getattr(self, "kind", _MISSING)
        reason = getattr(self, "reason", _MISSING)
        if (
            kind is not _MISSING
            and type(kind) is str
            and kind in OBSERVATION_OUTCOME_KINDS
            and reason is not _MISSING
            and type(reason) is str
            and reason in OBSERVATION_REFUSAL_REASONS
        ):
            return (
                "PrivatePolicyObservationRefusal(kind="
                + repr(kind)
                + ", reason="
                + repr(reason)
                + ")"
            )
        return (
            "PrivatePolicyObservationRefusal(kind=<non-admitted>, "
            "reason=<non-admitted>)"
        )


def _refused():
    # The one fixed content-free cause for every refusal cause,
    # emitted without any caught cause or context.
    return PrivatePolicyObservationRefusal(KIND_REFUSED, REASON_OBSERVATION)


def _admit_end(end):
    # The trusted exact finite float absolute observation end, bound
    # before any reader work: a foreign end and a spent end alike
    # keep the one fixed content-free cause with zero reader work.
    if type(end) is not float or not math.isfinite(end):
        return _refused()
    if end <= time.monotonic():
        return _refused()
    return None


def _budget(end):
    # The one fixed finite budget of one reader call: computed from
    # the original remaining duration, the accepted reader cap
    # applied before any whole-millisecond conversion, and refused
    # before the call when the remaining budget cannot cover the
    # reader's 1 ms minimum.
    remaining_ms = (end - time.monotonic()) * 1000.0
    if remaining_ms < 1:
        return None
    if remaining_ms >= _MAX_DEADLINE_MS:
        return _MAX_DEADLINE_MS
    return int(remaining_ms)


def _still_within(end):
    # Refuse a late usable success after every phase.
    if time.monotonic() >= end:
        return _refused()
    return None


def observe_current_serving_policy(reader, *, end):
    """Observe the actual selected policy for one private serving owner.

    ``reader`` is the existing trusted PolicyCaptureReader over its
    operator-owned root and ``end`` the one trusted finite absolute
    monotonic observation end, both received explicitly.  Returns the
    exact existing redacted PolicyObservation whose epoch is the
    observed policy publication generation and whose readiness
    represents the admitted policy at that observation, or the owner's
    one fixed content-free observation refusal, with no policy
    payload, wire byte, root path or lower-level error text retained.
    """
    refused = _admit_end(end)
    if refused is not None:
        return refused
    if type(reader) is not ppc.PolicyCaptureReader:
        return _refused()
    budget = _budget(end)
    if budget is None:
        return _refused()
    try:
        captured = reader.capture(deadline_ms=budget)
    except ppc.PolicyCaptureError:
        return _refused()
    refused = _still_within(end)
    if refused is not None:
        return refused
    # The existing semantic policy parser over the captured wire
    # bytes, between the capture and the exact final selection
    # reread.
    try:
        wire.admit_policy_bytes(captured.wire_bytes)
    except wire.PolicyWireError:
        return _refused()
    refused = _still_within(end)
    if refused is not None:
        return refused
    budget = _budget(end)
    if budget is None:
        return _refused()
    try:
        final = reader.read_selection(deadline_ms=budget)
    except ppc.PolicyCaptureError:
        return _refused()
    refused = _still_within(end)
    if refused is not None:
        return refused
    # The observed record must hold through the reread: the exact
    # publication generation and the exact selection bytes.
    if (
        final.generation != captured.selection.generation
        or final.selection_bytes != captured.selection.selection_bytes
    ):
        return _refused()
    result = pss.PolicyObservation(captured.selection.generation, True)
    # The final clock observation runs immediately before the
    # outward release, after constructing the result: no
    # observation is released after the cutoff.
    if time.monotonic() >= end:
        return _refused()
    return result


def observe_startup_snapshot_policy(
    reader,
    expected_snapshot_id,
    expected_generation,
    originals,
    derived,
    store_root,
    encoder,
    *,
    owners,
    grants,
    restrictions,
    template_id,
    policy,
    runtime=None,
    policy_observation=None,
    end,
):
    """Observe the actual selected snapshot and current policy for startup.

    ``reader`` is the existing trusted PolicyCaptureReader over its
    operator-owned root, ``expected_snapshot_id`` and
    ``expected_generation`` the expected selected enriched snapshot
    identity and generation, ``originals`` and ``derived`` the
    existing approved source and derived stores, ``store_root`` the
    snapshot publication root, ``encoder`` the exact caller-owned
    open resident CPU encoder, and the remaining keyword arguments
    the existing explicit enriched loader context; ``end`` is the
    one trusted finite absolute monotonic observation end,
    received explicitly.  One trusted absolute observation end
    spans the work: the exact current policy selection is obtained
    through the existing capture and semantic policy admission
    path, the reviewed selected enriched observation is invoked
    under the same end, and the policy is re-observed through the
    same trusted reader before the bounded SnapshotObservation is
    released, with the observed policy epoch, the checked snapshot
    identity and the ready flag.  The final original-end check
    follows result construction.  Returns the exact existing
    bounded SnapshotObservation or the owner's one fixed
    content-free observation refusal, with no policy payload, wire
    byte, root path or lower-level error text retained.  The
    borrowed stores and encoder stay caller-owned; no encoding,
    query dispatch, model work, publication mutation or encoder
    close occurs.
    """
    initial = _capture_startup_policy_selection(reader, end)
    if type(initial) is PrivatePolicyObservationRefusal:
        return initial
    # The reviewed selected enriched observation under the same
    # original absolute end: the checked snapshot identity and
    # generation with the borrowed encoder left caller-owned.
    try:
        confirmed = rss.observe_selected_enriched_startup(
            end,
            expected_snapshot_id,
            expected_generation,
            originals,
            derived,
            store_root,
            encoder,
            owners=owners,
            grants=grants,
            restrictions=restrictions,
            template_id=template_id,
            policy=policy,
            runtime=runtime,
            policy_observation=policy_observation,
        )
    except rss.SelectionError:
        return _refused()
    refused = _still_within(end)
    if refused is not None:
        return refused
    if not _startup_policy_selection_matches(reader, initial, end):
        return _refused()
    result = pss.SnapshotObservation(confirmed.snapshot_id, initial.generation, True)
    # The final clock observation runs immediately before the
    # outward release, after constructing the result: no
    # observation is released after the cutoff.
    if time.monotonic() >= end:
        return _refused()
    return result


def _capture_startup_policy_selection(reader, end):
    captured = None
    try:
        refused = _admit_end(end)
        if refused is not None:
            return refused
        if type(reader) is not ppc.PolicyCaptureReader:
            return _refused()
        budget = _budget(end)
        if budget is None:
            return _refused()
        try:
            captured = reader.capture(deadline_ms=budget)
        except ppc.PolicyCaptureError:
            return _refused()
        refused = _still_within(end)
        if refused is not None:
            return refused
        try:
            wire.admit_policy_bytes(captured.wire_bytes)
        except wire.PolicyWireError:
            return _refused()
        refused = _still_within(end)
        if refused is not None:
            return refused
        return captured.selection
    finally:
        captured = None
        reader = None
        end = None


def _startup_policy_selection_matches(reader, initial, end):
    final = None
    try:
        budget = _budget(end)
        if budget is None:
            return False
        try:
            final = reader.read_selection(deadline_ms=budget)
        except ppc.PolicyCaptureError:
            return False
        return (
            _still_within(end) is None
            and final.generation == initial.generation
            and final.selection_bytes == initial.selection_bytes
        )
    finally:
        reader = None
        initial = None
        final = None
        end = None


@dataclass(frozen=True, repr=False, slots=True)
class _StartupSourceBindingStage:
    snapshot_id: str
    generation: int
    policy_selection: ppc.PolicySelection
    revision_bindings: dict[str, bindings.RevisionBinding]


@dataclass(frozen=True, repr=False, slots=True)
class _StartupSourceBindingResult:
    snapshot: pss.SnapshotObservation
    revision_bindings: dict[str, bindings.RevisionBinding]


def _stage_startup_source_bindings(
    reader, expected_snapshot_id, expected_generation, originals, derived, store_root, encoder,
    *, owners, grants, restrictions, template_id, policy, runtime, policy_observation,
    aggregate_read_cap, end,
):
    """Capture current policy and prepare the verified roster using the held originals."""
    initial = None
    view = None
    prepared = None
    try:
        initial = _capture_startup_policy_selection(reader, end)
        if type(initial) is PrivatePolicyObservationRefusal:
            return initial
        try:
            view = rss.observe_selected_enriched_startup_source_view(
                end, expected_snapshot_id, expected_generation, originals, derived,
                store_root, encoder, owners=owners, grants=grants, restrictions=restrictions,
                template_id=template_id, policy=policy, runtime=runtime,
                policy_observation=policy_observation,
            )
            prepared = bindings._prepare_held_revision_bindings(
                originals, view, expected_snapshot_id, expected_generation,
                aggregate_read_cap=aggregate_read_cap, end=end,
            )
        except (rss.SelectionError, AdmissionError):
            return _refused()
        return _StartupSourceBindingStage(view.snapshot_id, view.generation, initial, prepared)
    finally:
        reader = None
        expected_snapshot_id = None
        expected_generation = None
        originals = None
        derived = None
        store_root = None
        encoder = None
        owners = None
        grants = None
        restrictions = None
        template_id = None
        policy = None
        runtime = None
        policy_observation = None
        aggregate_read_cap = None
        end = None
        initial = None
        view = None
        prepared = None


def _finish_startup_source_bindings(reader, store_root, stage, end):
    """Confirm selection and current policy after the caller has released the pair."""
    try:
        try:
            rss._confirm_selected_enriched_startup_pointer(
                end, stage.snapshot_id, stage.generation, store_root,
            )
        except rss.SelectionError:
            return _refused()
        if not _startup_policy_selection_matches(reader, stage.policy_selection, end):
            return _refused()
        snapshot = pss.SnapshotObservation(
            stage.snapshot_id, stage.policy_selection.generation, True,
        )
        return _StartupSourceBindingResult(snapshot, stage.revision_bindings)
    finally:
        reader = None
        store_root = None
        stage = None
        end = None
