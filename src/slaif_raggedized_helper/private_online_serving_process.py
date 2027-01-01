"""Private bounded serving process composition (objective 014,
PAR-014-PRIVATE-SERVING-PROCESS-A).

One private bounded composition of the reviewed private listener
bootstrap and the reviewed one-turn serving owner (ARCH 13.1,
16.1-16.4, 19.4-19.5 and 20.1-20.3 boundary, provenance A/E/I): the
caller supplies the exact private listener configuration fields, the
explicit positive finite accept wait duration, the finite operation
duration, the trusted stop state and the already acquired route
resources, and the process owns the listener lifetime - it starts
one listener under the reviewed bootstrap owner, serves serial
bounded turns through the existing turn owner, observes the
trusted stop state before opening
each accept wait, and closes the listener exactly once at
termination.  The existing bootstrap and one-turn owners retain their
current responsibilities: the bootstrap owner keeps the exact typed
setup and its own partial-setup cleanup, and the turn owner keeps the
accept end admission, the accepted operation end made from the
trusted duration after peer handoff, the server request identity and
the connected owner's single terminal close.  The process keeps no
request text, supplied byte, policy material, identity detail, owner
diagnostic or transport state: a completed or refused turn leaves
only its existing redacted account, and the process account is
bounded and content-free - the stopped class, or one fixed
content-free cause.  All synthetic and offline; the focused
integration witnesses are the only execution.  Baseline NOT_RUN.
DHA NONE.

Safety structure:

1. the exact loopback host literal, the exact integer port in the
   owned range, the exact integer backlog in the owned bound, the
   exact positive finite float accept wait duration, the exact
   positive finite float operation duration and the exact callable
   trusted stop state are
   admitted field for field before any socket work, so a malformed
   configuration produces zero listener bootstrap, zero wait and one
   fixed content-free startup refusal;
2. the process bootstraps its one listener under the reviewed owner,
   which retains its own partial-setup cleanup: the fixed typed
   bootstrap fault is admitted around the bootstrap only, and there
   keeps one fixed content-free startup refusal with no live
   listener and no wait;
3. each accept wait starts with one fresh absolute accept end -
   the configured wait duration over one fresh exact monotonic
   sample at that wait - and the existing turn chooses the accepted
   operation end after peer handoff from the separate configured
   operation duration, so the wait end and the operation end stay
   distinct per ask and the two serial asks carry distinct server
   request identities and
   distinct accept ends;
4. the trusted stop state is observed before opening each accept
   wait, including the first: a stop already observed at entry, or a
   stop observed after any completed or refused turn, ends the
   process with no further accept, leaving only the existing
   redacted turn accounts behind;
5. each turn account is admitted as the exact finite turn account
   before its fixed kind and reason are inspected: a served turn
   or the turn's timed-out no-peer wait ends with the process
   continuing after the next trusted stop observation, and the
   turn's ordinary failed accept refusal or the turn's foreign
   account ends the process without another attempt, keeping one
   fixed content-free runtime refusal after the one owned
   listener close;
6. an ordinary fault after the listener is live, including the
   bootstrap owner's typed fault raised after startup, keeps the
   one fixed content-free process refusal after the one owned
   listener close, with the peer cleanup left to its existing
   connected owner; a non-Exception interruption propagates by
   identity across the one owned listener close, an ordinary
   cleanup fault never replaces the in-flight fixed result or
   interruption, and a cleanup interruption over an in-flight
   ordinary fault keeps its own identity;
7. the caller-supplied route resources, including the existing
   operation admission slots and the live source scopes, reach the
   turn unchanged on every ask.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass

from . import private_online_listener as pol
from . import private_online_serving_turn as turn
from .private_online_serving_stop import _ServingStopLatch

__all__ = (
    "PROCESS_OUTCOME_KINDS",
    "PROCESS_REFUSAL_REASONS",
    "KIND_STOPPED",
    "KIND_REFUSED",
    "REASON_STARTUP",
    "REASON_RUNTIME",
    "PrivateServingProcessOutcome",
    "serve_private_serving_process",
)

# The bounded account vocabulary of the process: the stopped class
# after the trusted stop state ends the turn loop, and the refused
# process with one fixed content-free cause.
KIND_STOPPED = "stopped"
KIND_REFUSED = "refused"
PROCESS_OUTCOME_KINDS = (KIND_STOPPED, KIND_REFUSED)

# The process's fixed content-free startup refusal: any malformed
# configuration field, or the bootstrap owner's fixed typed fault,
# refused before or without a live listener and before any wait.
REASON_STARTUP = "process startup refused"

# The process's fixed content-free runtime refusal: an ordinary
# fault after the listener is live, including the bootstrap
# owner's typed fault raised after startup, the turn's ordinary
# failed accept refusal or the turn's foreign account, kept
# inside the bounded account after the
# one owned listener close.
REASON_RUNTIME = "process runtime fault refused"
PROCESS_REFUSAL_REASONS = (REASON_STARTUP, REASON_RUNTIME)


@dataclass(frozen=True, slots=True, repr=False)
class PrivateServingProcessOutcome:
    """Bounded redacted account of the process: the fixed stopped
    class, or the fixed refused class with one fixed content-free
    cause.  No request text, supplied byte, policy material,
    identity detail, owner diagnostic or transport state is ever
    rendered or retained."""

    kind: str
    reason: str | None

    def __post_init__(self):
        if type(self.kind) is not str \
                or self.kind not in PROCESS_OUTCOME_KINDS:
            raise ValueError("serving process outcome")
        if self.kind == KIND_STOPPED:
            if self.reason is not None:
                raise ValueError("serving process outcome")
        else:
            if type(self.reason) is not str \
                    or self.reason not in PROCESS_REFUSAL_REASONS:
                raise ValueError("serving process outcome")

    def __repr__(self) -> str:
        return "PrivateServingProcessOutcome(<redacted>)"


def _admit_setup(host, port, backlog, accept_wait_seconds,
                 operation_duration_seconds, stop_requested):
    # Every caller-supplied setup field is re-admitted field for
    # field before any socket work, with the one fixed content-free
    # startup cause: the exact loopback literal, the exact integer
    # port in the owned range, the exact integer backlog in the
    # owned bound, the exact positive finite float accept wait
    # duration, the exact positive finite float operation duration
    # and the exact callable trusted stop state.
    if type(host) is not str or host != pol.EXACT_LOOPBACK_HOST:
        return REASON_STARTUP
    if type(port) is not int or not pol.PORT_MIN <= port <= pol.PORT_MAX:
        return REASON_STARTUP
    if type(backlog) is not int \
            or not pol.BACKLOG_MIN <= backlog <= pol.BACKLOG_MAX:
        return REASON_STARTUP
    if type(accept_wait_seconds) is not float \
            or not math.isfinite(accept_wait_seconds) \
            or accept_wait_seconds <= 0:
        return REASON_STARTUP
    if type(operation_duration_seconds) is not float \
            or not math.isfinite(operation_duration_seconds) \
            or operation_duration_seconds <= 0:
        return REASON_STARTUP
    if not callable(stop_requested):
        return REASON_STARTUP
    return None


def _close_listener_once(listener, failure):
    # Exactly one owned close of the process listener at
    # termination, owed only where the bootstrap succeeded: an
    # ordinary cleanup fault never replaces the in-flight fixed
    # result or interruption, a cleanup fault with no in-flight
    # failure keeps its own identity, a primary non-Exception
    # interruption keeps its original identity over the cleanup's,
    # and a cleanup interruption over an in-flight ordinary failure
    # keeps its own identity.
    if listener is None:
        return
    try:
        listener.close()
    except BaseException as cleanup_fault:
        if isinstance(cleanup_fault, Exception):
            return
        if failure is None:
            raise cleanup_fault
        if not isinstance(failure, Exception):
            raise failure
        raise cleanup_fault


def serve_private_serving_process(
    host, port, backlog, *, accept_wait_seconds, operation_duration_seconds,
    stop_requested,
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
) -> PrivateServingProcessOutcome:
    """Serve serial private listener turns until the trusted stop.

    The checked stop latch also gates the provisional peer handoff.
    Other trusted callbacks are polled before each accept wait.

    ``host``, ``port`` and ``backlog`` are the exact private
    listener configuration fields the process re-admits before any
    socket work, ``accept_wait_seconds`` the explicit positive
    finite accept wait duration, with one fresh absolute accept
    end over one fresh exact monotonic sample at each accept wait,
    ``operation_duration_seconds`` the finite operation duration kept
    separate for every accepted operation, ``stop_requested`` the
    trusted zero-argument stop state observed before each accept
    wait, and the trusted caller supplies every already acquired
    route resource the turn owner requires.  The process starts one
    listener under the reviewed bootstrap owner, serves serial
    bounded turns through the existing turn owner, observes the
    trusted stop state before opening each accept wait, and closes
    the listener exactly once at termination.  A served turn or
    the turn's timed-out no-peer wait continues after the next
    trusted stop observation, the turn's ordinary failed accept
    refusal and a foreign turn account end the process without
    another attempt, a completed
    or refused turn leaves only its existing redacted account, an
    ordinary fault after the listener is live keeps the one fixed
    content-free refusal after the one owned close, and a
    non-Exception interruption propagates by identity across the one
    owned close.  Returns the one bounded redacted account: the
    stopped class, or the refused process with one fixed
    content-free cause.
    The independent search, answer and span holders and their typed
    serving-store roots forward unchanged. Their references clear from
    this frame through failure and interruption.
    The supervisor owns the borrowed scan profile and its resources
    through each accepted operation end. The optional profile forwards
    unchanged to the turn owner.
    """
    try:
        fault = _admit_setup(host, port, backlog, accept_wait_seconds,
                             operation_duration_seconds, stop_requested)
        if fault is not None:
            store_custody = store_roots = answer_store_custody = span_store_custody = None
            page_records = None
            return PrivateServingProcessOutcome(KIND_REFUSED, fault)
        try:
            listener = pol.bootstrap_private_listener(host, port, backlog)
        except pol.ListenerBootstrapError:
            # The reviewed bootstrap owner's fixed typed fault,
            # admitted around the bootstrap only: its own partial
            # setup cleanup is retained by that owner, so the process
            # keeps one fixed content-free startup refusal with no
            # live listener to close and no wait opened.
            # The new custody references clear from this frame on
            # this failure exit.
            store_custody = store_roots = answer_store_custody = span_store_custody = None
            page_records = None
            return PrivateServingProcessOutcome(KIND_REFUSED, REASON_STARTUP)
        except BaseException:
            # The non-Exception interruption of the bootstrap keeps
            # its identity across this span: the new custody
            # references clear from this frame on that exit too.
            store_custody = store_roots = answer_store_custody = span_store_custody = None
            page_records = None
            raise
        failed_turn = False
        try:
            handoff_stop = (
                {"stop_at_handoff": stop_requested}
                if type(stop_requested) is _ServingStopLatch else {}
            )
            while True:
                if stop_requested():
                    break
                accept_end = time.monotonic() + accept_wait_seconds
                result = turn.serve_private_serving_turn(
                    listener, accept_end=accept_end,
                    operation_duration_seconds=operation_duration_seconds,
                    head_bound_bytes=head_bound_bytes,
                    read_bound_bytes=read_bound_bytes,
                    body_ceiling_bytes=body_ceiling_bytes,
                    body_cap_bytes=body_cap_bytes,
                    send_chunk_bytes=send_chunk_bytes,
                    max_result_count=max_result_count,
                    supported_retrieval_modes=supported_retrieval_modes,
                    supported_response_languages=supported_response_languages,
                    slots=slots, originals=originals, derived=derived,
                    store_root=store_root, encoder=encoder,
                    composition=composition,
                    expected_snapshot_id=expected_snapshot_id,
                    expected_generation=expected_generation,
                    owners=owners, grants=grants, restrictions=restrictions,
                    template_id=template_id, policy=policy,
                    policy_observation=policy_observation,
                    default_result_count=default_result_count,
                    count=count, budget=budget,
                    count_sequence=count_sequence,
                    generator=generator, output_reserve=output_reserve,
                    deadline_seconds=deadline_seconds,
                    support_plan=support_plan,
                    annotation_owner=annotation_owner,
                    address_owner=address_owner, byte_ceiling=byte_ceiling,
                    revision_bindings=revision_bindings, reader=reader,
                    runtime=runtime, selection=selection,
                    snapshot=snapshot, status_policy=status_policy,
                    gateway=gateway, profile=profile, fallback=fallback,
                    store_custody=store_custody, store_roots=store_roots,
                    answer_store_custody=answer_store_custody,
                    span_store_custody=span_store_custody,
                    **({"page_records": page_records} if page_records is not None else {}),
                    **({"scan_profile": scan_profile} if scan_profile is not None else {}),
                    **handoff_stop,
                )
                if (type(result) is turn.PrivateServingTurnOutcome
                        and result.kind == turn.KIND_REFUSED
                        and result.reason == turn.REASON_STOP_AT_HANDOFF
                        and handoff_stop and stop_requested()):
                    break
                if type(result) is not turn.PrivateServingTurnOutcome \
                        or (result.kind == turn.KIND_REFUSED
                            and result.reason != turn.REASON_NO_PEER):
                    # The turn's foreign account, or the turn's
                    # ordinary failed accept refusal: the process ends
                    # without another attempt, leaving the account
                    # behind without inspecting any foreign field and
                    # owing the one owned listener close.
                    failed_turn = True
                    break
        except Exception:
            # An ordinary fault after the listener is live, including
            # the bootstrap owner's typed fault raised after startup:
            # the one owned close keeps the fixed content-free refusal
            # with no field, value or fault context, and the peer
            # cleanup stays with its existing connected owner.
            _close_listener_once(listener, None)
            return PrivateServingProcessOutcome(KIND_REFUSED, REASON_RUNTIME)
        except BaseException as failure:
            # The one owned close keeps the in-flight interruption
            # identity.
            _close_listener_once(listener, failure)
            raise
        finally:
            # The new custody references clear from this frame
            # through failure and interruption: the ordinary runtime
            # fault, the failed turn account, the trusted stop and
            # the in-flight non-Exception interruption all exit
            # through this one owned span.
            store_custody = store_roots = answer_store_custody = span_store_custody = None
            page_records = None
        _close_listener_once(listener, None)
        if failed_turn:
            return PrivateServingProcessOutcome(KIND_REFUSED, REASON_RUNTIME)
        return PrivateServingProcessOutcome(KIND_STOPPED, None)
    finally:
        scan_profile = None
