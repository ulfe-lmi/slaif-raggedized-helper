"""Private bounded one-turn serving composition (objective 014,
PAR-014-PRIVATE-SERVING-TURN-A).

One private bounded composition of the reviewed private listener
accept owner and the reviewed private per-connection serving entry
(ARCH 13.1, 16.1-16.4, 19.5 and 20.1-20.3 boundary, provenance
A/E/I): the caller supplies the already bound private loopback
listener, its separate accept end, a positive finite operation
duration and every trusted route resource, and the turn takes one
accepted peer, determines one server request identity and one
absolute operation end, and gives the connected owner exactly one
responsibility for terminal closure.  The existing accept owner
retains the listener timeout, the caller retains the listener
lifetime, and the runtime keeps any accepted peer locally owned
until the trusted setup completes and the connected owner takes
ownership.  The turn starts no second accept, no second delivery
and no slot acquisition under the same request, and no enclosing
listener is started or closed at this boundary.  Its outcome is
bounded and content-free: the connection account on a served peer,
or one fixed content-free cause on a refused turn.  All synthetic
and offline; the focused integration witnesses are the only
execution.  Baseline NOT_RUN.  DHA NONE.

Safety structure:

1. the positive finite operation duration is admitted as an exact
   float before any work, and the accept owner re-admits the
   caller-owned loopback listening socket and the separate trusted
   accept end before any wait, so a foreign or spent accept end
   keeps the accept owner's fixed content-free refusal with no
   wait and no timeout mutation;
2. the accept owner's fixed timeout result on a timed-out wait, and
   its fixed content-free refusal on an ordinary setup or accept
   fault - the provisional peer already withheld and closed exactly
   once by the accept owner - keep the turn refused with zero
   connected operations, and a non-Exception interruption
   propagates by identity across the accept owner's one owned
   cleanup;
3. the accepted operation starts with one new absolute end made
   from the trusted duration and the exact clock sample for that
   operation, so the listener wait end and the accepted operation
   end stay separate, and one server-generated request identity is
   determined for the same operation;
4. between the accept handoff and the connected owner's ownership
   the provisional peer stays locally owned by the turn: an
   ordinary trusted setup fault closes it exactly once and keeps
   one fixed content-free turn refusal, and a non-Exception
   interruption before the ownership transfer closes it exactly
   once and keeps its original identity; after the transfer the
   connected owner alone closes the accepted peer exactly once
   across every exit, and the turn closes no peer, acquires no
   operation slot, restarts no delivery and starts no second
   accept under the same request;
5. the same operation end and the server request identity reach the
   input, the route, the stage and the delivery, and a
   client-supplied identity field carries no authority at this
   boundary; the turn's account carries the redacted connection
   account on a served peer and no request text, supplied byte,
   policy material, identity detail, owner diagnostic or transport
   state.
"""
from __future__ import annotations

import logging
import math
import re
import time
import uuid
from contextlib import ExitStack
from dataclasses import dataclass

from . import private_online_listener as pol
from . import private_online_serving_connection as conn
from .model_clients.guarded_completion import _GuardedCompletionScope, _UnknownCompletion
from .private_online_serving_stop import _ServingStopLatch
from .schema import CompletionOutcome

_LOGGER = logging.getLogger(__name__)

__all__ = (
    "TURN_OUTCOME_KINDS",
    "TURN_REFUSAL_REASONS",
    "KIND_SERVED",
    "KIND_REFUSED",
    "REASON_DURATION",
    "REASON_NO_PEER",
    "REASON_ACCEPT_REFUSED",
    "REASON_STOP_AT_HANDOFF",
    "PrivateServingTurnOutcome",
    "serve_private_serving_turn",
)

# The bounded account vocabulary of the one turn: the served peer
# carrying the redacted connection account, and the refused turn
# with no peer and no connected operation.
KIND_SERVED = "served"
KIND_REFUSED = "refused"
TURN_OUTCOME_KINDS = (KIND_SERVED, KIND_REFUSED)

# The turn's own fixed content-free setup cause: the positive
# finite operation duration, refused before any work with no field
# and no value.
REASON_DURATION = "turn operation duration refused"

# The turn's fixed content-free refusal causes after the setup
# admission: the accept owner's timed-out wait with no peer, and
# the fixed content-free refusal of any foreign, spent or faulty
# accept step, including the turn's own ordinary trusted setup
# fault under the provisional peer.
REASON_NO_PEER = "turn peer unavailable"
REASON_ACCEPT_REFUSED = "turn accept refused"
REASON_STOP_AT_HANDOFF = "turn stopped at handoff"
TURN_REFUSAL_REASONS = (
    REASON_DURATION, REASON_NO_PEER, REASON_ACCEPT_REFUSED, REASON_STOP_AT_HANDOFF,
)


@dataclass(frozen=True, slots=True, repr=False)
class PrivateServingTurnOutcome:
    """Bounded redacted account of the one listener turn: the fixed
    served class carrying the exact redacted connection account, or
    the fixed refused class with one fixed content-free cause.  No
    request text, supplied byte, policy material, identity detail,
    owner diagnostic or transport state is ever rendered or
    retained."""

    kind: str
    reason: str | None
    connection: conn.OnlineServingConnectionOutcome | None

    def __post_init__(self):
        if type(self.kind) is not str \
                or self.kind not in TURN_OUTCOME_KINDS:
            raise ValueError("serving turn outcome")
        if self.kind == KIND_SERVED:
            if self.reason is not None:
                raise ValueError("serving turn outcome")
            if type(self.connection) is not conn.OnlineServingConnectionOutcome:
                raise ValueError("serving turn outcome")
        else:
            if self.connection is not None:
                raise ValueError("serving turn outcome")
            if type(self.reason) is not str \
                    or self.reason not in TURN_REFUSAL_REASONS:
                raise ValueError("serving turn outcome")

    def __repr__(self) -> str:
        return "PrivateServingTurnOutcome(<redacted>)"


def _admit_duration(duration):
    # The trusted operation duration, admitted before any work: the
    # exact positive finite float, with its one fixed content-free
    # setup cause.
    if type(duration) is not float \
            or not math.isfinite(duration) or duration <= 0:
        return REASON_DURATION
    return None


def _rollback_peer_once(peer, failure):
    # Exactly one cleanup of the provisional peer between the
    # accept handoff and the connected owner's ownership transfer:
    # an ordinary cleanup fault never replaces the in-flight fixed
    # failure or interruption, a primary non-Exception interruption
    # keeps its original identity over the cleanup's, and a cleanup
    # interruption over an in-flight ordinary failure keeps its own
    # identity.
    try:
        peer.close()
    except BaseException as cleanup_fault:
        if isinstance(cleanup_fault, Exception):
            return
        if failure is not None and not isinstance(failure, Exception):
            raise failure
        raise cleanup_fault


def _report_unknown_completion(scope, request_id, *, interrupted):
    try:
        observation = scope.observation
        if (type(observation) is _UnknownCompletion
                and observation.outcome is CompletionOutcome.UNKNOWN_COMPLETION
                and observation.request_id == request_id
                and re.fullmatch(r"[0-9a-f]{32}", request_id)):
            _LOGGER.warning("guarded generation completion unknown request_id=%s", request_id)
    except Exception:
        # Operational logging is best effort after the connected owner finishes.
        pass
    except BaseException:
        if not interrupted:
            raise


def serve_private_serving_turn(
    listener, *, accept_end, operation_duration_seconds,
    head_bound_bytes, read_bound_bytes, body_ceiling_bytes,
    body_cap_bytes, send_chunk_bytes, max_result_count,
    supported_retrieval_modes, supported_response_languages,
    slots, originals, derived, store_root, encoder, composition,
    expected_snapshot_id, expected_generation, owners, grants,
    restrictions, template_id, policy, policy_observation,
    default_result_count, count, budget, count_sequence,
    generator, output_reserve, deadline_seconds, support_plan,
    annotation_owner, address_owner, byte_ceiling,
    revision_bindings, reader,
    runtime=None, selection=None, snapshot=None, status_policy=None,
    gateway=None, profile=None, fallback=None,
    store_custody=None, store_roots=None, answer_store_custody=None,
    span_store_custody=None, page_records=None, scan_profile=None,
    stop_at_handoff: _ServingStopLatch | None = None,
) -> PrivateServingTurnOutcome:
    """Serve one private listener turn under one trusted accept end.

    ``listener`` is the already bound private loopback listening
    socket the caller owns, ``accept_end`` the separate trusted
    finite absolute monotonic end governing the listener wait only,
    ``operation_duration_seconds`` the positive finite duration of
    the accepted operation, and the trusted caller supplies every
    route resource the connected owner requires.  The accept owner
    re-admits the listener and the accept end before any wait and
    takes exactly one peer; on a served peer the turn determines
    one server-generated request identity and one absolute
    operation end made from the trusted duration and the exact
    clock sample for that operation, then gives the connected owner
    exactly one responsibility for terminal closure.  The accepted
    stream is never closed by the turn after the ownership
    transfer, the listener stays caller-owned on every outcome with
    its exact original timeout state retained by the accept owner,
    an ordinary trusted setup fault before the ownership transfer
    keeps one fixed content-free refusal after the one owned close
    that is owed, and a non-Exception interruption propagates by
    identity after the one owned cleanup that is owed.  Returns the
    one bounded redacted account: the served peer carrying the
    redacted connection account, or the refused turn with one fixed
    content-free cause and zero connected operations.
    The optional checked stop latch is observed after accepting a
    provisional peer and before allocating its operation or identity.
    A latched stop closes that peer and returns a distinct refusal.
    A clear observation admits the peer under the original operation
    duration. Later stop observations apply to subsequent turns.

    The independent search, answer and span holders and their typed
    serving-store roots forward unchanged. Their references clear from
    this frame through failure and interruption.
    The supervisor owns the borrowed scan profile and its resources
    through each accepted operation end. The optional profile forwards
    unchanged to the connected owner.

    The private operational logger attempts one WARNING after the
    synchronous connection unwinds when its one-use guarded answer scope
    recorded matching unknown completion. The warning carries only the
    fixed disposition and the server-generated lowercase 32-hex request ID.
    Generation and charging remain possible. The warning cannot settle
    billing or justify replay, and collection depends on the existing
    logging setup. Ordinary logging faults leave delivery and the redacted
    account intact. A primary interruption retains its identity.
    """
    try:
        fault = _admit_duration(operation_duration_seconds)
        if fault is not None:
            store_custody = store_roots = answer_store_custody = span_store_custody = None
            page_records = None
            return PrivateServingTurnOutcome(KIND_REFUSED, fault, None)
        if stop_at_handoff is not None and type(stop_at_handoff) is not _ServingStopLatch:
            return PrivateServingTurnOutcome(KIND_REFUSED, REASON_ACCEPT_REFUSED, None)
        try:
            accept = pol.accept_private_peer(listener, accept_end)
        except pol.PrivatePeerAcceptError:
            # The accept owner's fixed content-free refusal: the
            # provisional peer is already withheld and closed exactly
            # once where one was taken, no connected operation runs and
            # the listener stays caller-owned with its exact original
            # timeout state.
            # The new custody references clear from this frame on this
            # failure exit.
            store_custody = store_roots = answer_store_custody = span_store_custody = None
            page_records = None
            return PrivateServingTurnOutcome(KIND_REFUSED, REASON_ACCEPT_REFUSED, None)
        except BaseException:
            # The non-Exception interruption of the accept keeps its
            # identity across this span: the new custody references
            # clear from this frame on that exit too.
            store_custody = store_roots = answer_store_custody = span_store_custody = None
            page_records = None
            raise
        if accept.outcome == pol.PEER_ACCEPT_TIMEOUT:
            # The fixed timeout result, admitted by value with no
            # peer: zero connected
            # operations, the queued peers still available and the
            # listener usable under its exact original timeout state.
            return PrivateServingTurnOutcome(KIND_REFUSED, REASON_NO_PEER, None)
        peer = accept.peer
        try:
            stopped = stop_at_handoff is not None and stop_at_handoff()
            if not stopped:
                # The accepted operation starts with one new absolute end
                # made from the trusted duration and the exact clock sample
                # for that operation: the listener wait end and the accepted
                # operation end stay separate, and one server-generated
                # request identity is determined for the same operation.
                operation_end = time.monotonic() + operation_duration_seconds
                request_id = uuid.uuid4().hex
                scope = _GuardedCompletionScope(request_id)
                activation = ExitStack()
                activation.enter_context(scope.activate())
        except Exception as failure:
            # An ordinary trusted setup fault under the provisional
            # peer: the turn closes it exactly once and keeps the one
            # fixed content-free refusal with no field, value or fault
            # context.
            # The new custody references clear from this frame on this
            # failure exit.
            store_custody = store_roots = answer_store_custody = span_store_custody = None
            page_records = None
            _rollback_peer_once(peer, failure)
            return PrivateServingTurnOutcome(
                KIND_REFUSED, REASON_ACCEPT_REFUSED, None)
        except BaseException as failure:
            # The provisional peer stays locally owned until the
            # connected owner takes ownership: the one owned close keeps
            # the in-flight interruption identity, and the new custody
            # references clear from this frame on that exit too.
            store_custody = store_roots = answer_store_custody = span_store_custody = None
            page_records = None
            _rollback_peer_once(peer, failure)
            raise
        if stopped:
            store_custody = store_roots = answer_store_custody = span_store_custody = None
            page_records = None
            _rollback_peer_once(peer, None)
            return PrivateServingTurnOutcome(KIND_REFUSED, REASON_STOP_AT_HANDOFF, None)

        interrupted = False
        try:
            connection = conn.serve_online_serving_connection(
                peer, end=operation_end, request_id=request_id,
                head_bound_bytes=head_bound_bytes,
                read_bound_bytes=read_bound_bytes,
                body_ceiling_bytes=body_ceiling_bytes,
                body_cap_bytes=body_cap_bytes,
                send_chunk_bytes=send_chunk_bytes,
                max_result_count=max_result_count,
                supported_retrieval_modes=supported_retrieval_modes,
                supported_response_languages=supported_response_languages,
                slots=slots, originals=originals, derived=derived,
                store_root=store_root, encoder=encoder, composition=composition,
                expected_snapshot_id=expected_snapshot_id,
                expected_generation=expected_generation,
                owners=owners, grants=grants, restrictions=restrictions,
                template_id=template_id, policy=policy,
                policy_observation=policy_observation,
                default_result_count=default_result_count,
                count=count, budget=budget, count_sequence=count_sequence,
                generator=generator, output_reserve=output_reserve,
                deadline_seconds=deadline_seconds, support_plan=support_plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner, byte_ceiling=byte_ceiling,
                revision_bindings=revision_bindings, reader=reader,
                runtime=runtime, selection=selection, snapshot=snapshot,
                status_policy=status_policy, gateway=gateway, profile=profile,
                fallback=fallback,
                store_custody=store_custody, store_roots=store_roots,
                answer_store_custody=answer_store_custody,
                span_store_custody=span_store_custody,
                **({"page_records": page_records} if page_records is not None else {}),
                **({"scan_profile": scan_profile} if scan_profile is not None else {}),
            )
        except BaseException as failure:
            interrupted = not isinstance(failure, Exception)
            raise
        finally:
            # The new custody references clear from this frame on
            # every exit of the connected owner span: the served
            # return, the ordinary phase fault and the in-flight
            # interruption that keeps its identity.
            store_custody = store_roots = answer_store_custody = span_store_custody = None
            page_records = None
            try:
                activation.close()
            except BaseException:
                if not interrupted:
                    interrupted = True
                    raise
            finally:
                _report_unknown_completion(scope, request_id, interrupted=interrupted)
        return PrivateServingTurnOutcome(KIND_SERVED, None, connection)
    finally:
        scan_profile = None
