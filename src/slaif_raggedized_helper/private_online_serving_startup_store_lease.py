"""Temporary existing-only startup store lease for one bounded observation.

The private configured serving entry borrows two already-created
private stores and one already-open nominal resident encoder for the
reviewed startup snapshot observation, while the normal startup path
acquires them under the trusted original startup end.  This module
adds the missing private composition: the trusted caller already
holds the exact opened resident encoder owner and an empty
single-use existing-store pair owner under the one original finite
absolute startup end, and the composition acquires the two approved
store roots onto that exact pair, observes the exact selected
snapshot and current policy through the existing reviewed startup
observer over those same held store objects and the exact
caller-owned encoder, and closes the temporary pair before making
any observation usable.  The caller retains independent encoder
ownership and the same store pair owner for any supported pending
close retry; the composition introduces no new general resource
owner, typed bundle, configuration loader, readiness projector or
listener entry, and both configured-entry files keep their separate
startup status review.

Safety structure:

1. the nominal boundary is bound before any pair method: the pair
   is admitted by exact type, the one original finite startup end is
   captured from the admitted pair before acquisition, and a foreign
   pair keeps the one fixed content-free observation refusal with
   zero pair work; the captured original end spans the observer, the
   final post-cleanup recheck and the held-end requirement, so a
   crossed end or a bounded end change during cleanup cannot release
   a readiness;
2. the acquisition phase defers entirely to the store pair owner:
   the pair admits its original finite end within the existing
   shared 30-second ceiling before either typed open, opens the
   approved original and derived stores through their existing-only
   owners, and the owner's fixed content-free refusal or first
   actual interruption propagates unchanged with the owner's
   existing rollback; the composition performs no open of its own
   and never returns an acquired pair;
3. the observation phase invokes the existing reviewed startup
   snapshot and policy observer over the exact held store objects,
   the exact caller-owned open encoder and the captured original
   end, so the one current policy capture, the one semantic
   admission, the one selected snapshot load and the one final
   policy reread all run under the single original end with zero
   query encoding;
4. only the established nominal outcome shapes are retained: the
   typed observer refusal passes through unchanged, a ready
   observation escapes only after the in-time clean release, and a
   foreign observer outcome normalizes to the one fixed
   content-free observation refusal after owned cleanup;
5. the cleanup phase closes the temporary pair after every observer
   outcome: a clean release closes derived and original in order,
   an ordinary release fault keeps the store owner's fixed
   content-free refusal with the exact pending owner left reachable
   for a supported caller retry, and the first actual interruption
   keeps its identity over every cleanup fault;
6. a usable observation escapes only after an in-time clean
   release: the captured original end is rechecked after cleanup and
   the exact original pair end is required still held, a crossed or
   changed end withholds the previously constructed readiness under
   the existing fixed observation refusal, and an ordinary release
   fault withholds a ready observation the same way, so a pending
   close never becomes a readiness result;
7. the refusal account stays the existing closed vocabulary: an
   out-of-contract ordinary observer escape normalizes to the
   existing one fixed content-free observation refusal, when the
   observation and cleanup phases fail together the earlier
   phase's ordinary outcome takes precedence, and no policy
   payload, wire byte, root path or lower-level error text is
   retained;
8. the lease frame keeps no trusted input or handle reference on
   every exit, including escaping acquisition, observer or cleanup
   interruptions: one unconditional finally clears the pair, the
   approved roots, the reader, the expected identity, the
   publication root, the encoder, the captured end and the loader
   context before the outward value or fault leaves the frame;
9. the caller always keeps the independent encoder ownership: the
   composition never closes, acquires or otherwise mutates the
   encoder, and every startup outcome leaves the exact open encoder
   available for the caller's own release last.

All synthetic and offline; no representative measurement, deployed
service, GPU, precision or installed-service qualification is
established.  Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

from . import private_online_revision_binding as bindings
from . import private_online_serving_policy_observation as pso
from . import private_online_serving_stores as stores
from .private_online_serving_status import SnapshotObservation

__all__ = ["lease_startup_observation"]


def _refused():
    # The existing one fixed content-free observation refusal.
    return pso.PrivatePolicyObservationRefusal(
        pso.KIND_REFUSED, pso.REASON_OBSERVATION
    )


def lease_startup_observation(
    pair,
    original_root,
    derived_root,
    reader,
    expected_snapshot_id,
    expected_generation,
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
):
    """Lease the temporary existing-only stores for one startup observation.

    ``pair`` is the caller's empty single-use existing-store pair
    owner holding the one original finite absolute startup end,
    ``original_root`` and ``derived_root`` the approved existing
    store roots, ``reader`` the existing trusted
    PolicyCaptureReader, ``expected_snapshot_id`` and
    ``expected_generation`` the expected selected enriched snapshot
    identity and generation, ``store_root`` the snapshot
    publication root, ``encoder`` the exact caller-owned open
    resident encoder, and the remaining keyword arguments the
    existing explicit enriched loader context.  The exact nominal
    pair is admitted before any of its methods, the pair is
    acquired with the approved roots, the exact selected snapshot
    and current policy are observed over the held store objects and
    the exact encoder under the same original end, and the
    temporary pair is closed before any usable observation
    escapes.  Returns the exact existing bounded
    SnapshotObservation after an in-time clean release, or the
    existing one fixed content-free observation refusal; the store
    owner's fixed refusal or first actual interruption propagates
    from the acquisition or cleanup phases.  The caller retains the
    pair owner for any supported pending close retry and the
    independent encoder ownership, which the lease never closes.
    """
    try:
        # Phase 1: the exact nominal pair is admitted before any
        # pair method, and the one original finite startup end is
        # captured from the admitted pair before acquisition: a
        # foreign pair keeps the one fixed content-free observation
        # refusal with zero pair work.
        if type(pair) is not stores.ExistingStorePair:
            return _refused()
        end = pair.end
        # Phase 2: the acquisition defers entirely to the store pair
        # owner: its fixed content-free refusal or first actual
        # interruption propagates unchanged with the owner's existing
        # rollback, and the composition performs no open of its own.
        pair.acquire(original_root, derived_root)
        # Phase 3: the exact selected snapshot and current policy
        # over the held store objects and the exact caller-owned
        # encoder under the captured original end.
        observation = None
        interrupted = None
        try:
            observation = pso.observe_startup_snapshot_policy(
                reader,
                expected_snapshot_id,
                expected_generation,
                pair.original,
                pair.derived,
                store_root,
                encoder,
                owners=owners,
                grants=grants,
                restrictions=restrictions,
                template_id=template_id,
                policy=policy,
                runtime=runtime,
                policy_observation=policy_observation,
                end=end,
            )
        except BaseException as exc:
            if isinstance(exc, Exception):
                # An out-of-contract ordinary observer escape keeps
                # the existing one fixed content-free observation
                # refusal.
                observation = _refused()
            else:
                interrupted = exc
        else:
            # Only the established nominal outcome shapes are
            # retained: a foreign observer outcome normalizes to the
            # one fixed content-free observation refusal.
            if (
                type(observation) is not SnapshotObservation
                and type(observation)
                is not pso.PrivatePolicyObservationRefusal
            ):
                observation = _refused()
        if not _release_pair(
            pair, isinstance(observation, pso.PrivatePolicyObservationRefusal), interrupted,
        ):
            return observation
        # Phase 4: only after an in-time clean release does the
        # matched observation escape: the captured original end is
        # rechecked after cleanup and the exact original pair end is
        # required still held, so a crossed or changed end withholds
        # the readiness.
        if time.monotonic() >= end or pair.end is not end:
            return _refused()
        return observation
    finally:
        # The one unconditional cleanup clears the lease frame's
        # trusted input and handle references on every exit.
        pair = None
        original_root = None
        derived_root = None
        reader = None
        expected_snapshot_id = None
        expected_generation = None
        store_root = None
        encoder = None
        end = None
        owners = None
        grants = None
        restrictions = None
        template_id = None
        policy = None
        runtime = None
        policy_observation = None

        observation = None
        interrupted = None


def _release_pair(pair, earlier_refusal, interruption):
    """Release once and preserve the first interruption or the earlier ordinary refusal."""
    release_fault = None
    try:
        try:
            pair.release()
        except BaseException as exc:
            release_fault = exc
        if interruption is not None:
            raise interruption
        if release_fault is None:
            return True
        if earlier_refusal and isinstance(release_fault, Exception):
            return False
        raise release_fault
    finally:
        pair = None
        interruption = None
        release_fault = None


@dataclass(frozen=True, repr=False, slots=True)
class _StartupSourceBindingOptions:
    aggregate_read_cap: int


def _lease_startup_source_bindings(
    pair, original_root, derived_root, reader, expected_snapshot_id, expected_generation,
    store_root, encoder, *, options, owners, grants, restrictions, template_id, policy,
    runtime=None, policy_observation=None,
):
    """Prepare the full binding map, release the pair and confirm current startup inputs.

    The exact caller-owned pair and resident encoder have their original
    lifetimes. The post-release pointer and policy observations are sequential
    checks under the same end.
    """
    stage = None
    interruption = None
    result = None
    try:
        if type(options) is not _StartupSourceBindingOptions or (
            not bindings._valid_aggregate_read_cap(getattr(options, "aggregate_read_cap", None))
        ):
            return _refused()
        if type(pair) is not stores.ExistingStorePair:
            return _refused()
        end = pair.end
        # Acquisition owns its partial rollback. Once it succeeds the shared
        # release accounts for both independent closes.
        pair.acquire(original_root, derived_root)
        try:
            stage = pso._stage_startup_source_bindings(
                reader, expected_snapshot_id, expected_generation, pair.original,
                pair.derived, store_root, encoder, owners=owners, grants=grants,
                restrictions=restrictions, template_id=template_id, policy=policy,
                runtime=runtime, policy_observation=policy_observation,
                aggregate_read_cap=options.aggregate_read_cap, end=end,
            )
            if type(stage) not in (
                pso._StartupSourceBindingStage, pso.PrivatePolicyObservationRefusal,
            ):
                stage = _refused()
        except Exception:
            stage = _refused()
        except BaseException as exc:
            interruption = exc
        earlier_refusal = type(stage) is pso.PrivatePolicyObservationRefusal
        if not _release_pair(pair, earlier_refusal, interruption) or earlier_refusal:
            return stage
        try:
            if time.monotonic() >= end or pair.end is not end:
                return _refused()
            result = pso._finish_startup_source_bindings(reader, store_root, stage, end)
            if type(result) is not pso._StartupSourceBindingResult:
                return _refused()
            if time.monotonic() >= end or pair.end is not end:
                return _refused()
            return result
        except Exception:
            return _refused()
    finally:
        pair = None
        original_root = None
        derived_root = None
        reader = None
        expected_snapshot_id = None
        expected_generation = None
        store_root = None
        encoder = None
        options = None
        owners = None
        grants = None
        restrictions = None
        template_id = None
        policy = None
        runtime = None
        policy_observation = None
        end = None
        stage = None
        interruption = None
        result = None
