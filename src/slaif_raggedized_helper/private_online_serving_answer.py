"""Bounded private serving answer operation (objective 014,
PAR-014-SERVING-ACCEPTED-ANSWER-OPERATION-A).

Joins the accepted input owner's exact answer handoff
(``private_online_serving_input.ServingInputHandoff``) to one bounded
serving operation (``private_online_serving_slots.
admit_serving_operation``) and the already-admitted guarded answer
entry (``private_online_answer_route.
_execute_admitted_online_answer_route_admitted``) (ARCH 13.3-13.4,
15.2-15.4 and 16.3-16.4 boundary and 19.5 fixed deadline discipline,
provenance A/I), stopping at the complete existing transport-neutral
answer route result or the existing finite refusal of the owning
phase.  The existing typed input and application admission carry the
same envelope, answer request, server request identity, policy record
and original end, and no second application admission, no additional
policy capture and no extra result stage occur after the accepted
handoff: the original authority observation already performed at
input handoff remains the only raw application admission.

The operation re-admits the complete exact answer handoff field for
field before any slot or answer work, observing every exact input
member, so an unobserved inner member releases no slot and no
ordinary attribute fault: the nominal typed handoff, the exact
finite float original end, the exact admitted envelope of the exact
answer route kind bound field for field by the existing envelope
checker with its exact admitted transport method and its exact
integer declared body length, the exact admitted route outcome of
the exact answer route with its exact nominal typed answer request,
the bounded server request identity primitive, the exact bound
policy operation admission and the original recorded end equal to
the handoff's original end, the integer consumed prefix count
consistent with the declared body length and the exact remaining
retained bytes beyond that prefix, and the exact converted supplied
form or its absence.  A perturbed phase handoff or result -- a
non-integer declaration, an inconsistent transport method, an
inconsistent consumed prefix with retained bytes or an unobserved
member -- never asserts a more specific cause than the owning input
phase's one fixed generic refusal, re-issued by this entry after its
own frame cleanup, with no slot and no answer work.  The exact admitted route, request,
operation, policy record, identity and original end are captured at
that re-admission as the original bindings and must survive the slot
cut: the slot owner's own live-binding check re-verifies them after
the cut and before any answer work, so a changed recorded identity or
drifted binding observed across the cut keeps the owning input
phase's one fixed generic refusal, with the cut's slot released and
no answer work.  The existing slot owner observes those same
bindings and owns the capacity decision at its one admission cut,
with its one genuine current-validity recheck under the fresh
remaining original budget, and this operation returns its existing
finite refusal (the full-pool limit for the enclosing 429 projection,
the definite expiry against the one original end or the one generic
refused cause) unchanged when the cut admits no slot, before any
answer work.  The slot is held through the actual owned answer and
its cleanup and is released exactly once after them, through one
owned release: after the entry returns with the complete existing
answered or insufficient result or its existing fixed
content-free wire row, and after a non-Exception BaseException has
propagated by identity, with the release bound to the pool's actual
live allocated handle identity; a primary is recorded within this
operation's own exception boundary, so an exception already in
flight on the caller never stands in for one, and an ordinary
fault reported by the release itself never replaces the primary
interruption propagating by identity or a fixed refusal already
decided, so the primary interruption stays primary through that
one owned release.

The already-admitted guarded answer entry runs over the exact
admitted envelope, the handoff's server request identity and the same
original end: the existing owned answer, the one existing strict
staging and the guarded release under the trusted response byte
ceiling are its only work, and the existing guarded citation registry
entry stays the only owner of the verified citation batch; this
operation adds no registration, no staging, no response bytes and no
public callable beyond the one operation entry.  The supplied
handoff, its admitted bindings and every trusted input are cleared
from this entry's own frame on every exit, even when the slot
release reports a fault, and a non-Exception BaseException
propagates by identity after the slot release and that local
cleanup, preserving interruption and cleanup semantics.

Boundaries: the enclosing transport composition owns subsequent HTTP
framing and socket delivery, the 429/504 wire projection of the slot
outcomes, the accepted input socket and the configuration surfaces;
the reviewed input owner, slot owner, answer route, owned answer and
guarded registry owners stay byte-identical.  Retrieval, model
dispatch, response staging and production remain outside this scope.
Synthetic local verification: the owned socket-pair input and the
cached synthetic fixtures are the only execution.  Preserve operator
resources, existing service settings, source stores and release
limits.  Baseline NOT_RUN.  DHA NONE.
"""

from __future__ import annotations

import time

from . import private_online_answer_route as par
from . import private_online_http_body_read as hbr
from . import private_online_http_envelope as hpe
from . import private_online_operation_admission as pooa
from . import private_online_refusal_wire as prw
from . import private_online_request as por
from . import private_online_request_body as rob
from . import private_online_route_admission as pra
from . import private_online_serving_input as sio
from . import private_online_serving_slots as sots
from . import private_policy_request as ppr
from . import raw_snapshot_query as query

__all__ = [
    "execute_online_serving_answer",
]


def _bind_answer_handoff(handoff):
    # The accepted input owner's exact answer handoff is re-admitted
    # field for field before any slot or answer work, observing every
    # exact input member, so a changed, inconsistent or malformed
    # typed value releases no slot and no ordinary exception: the
    # exact finite float original end, the exact admitted envelope of
    # the exact answer route kind bound field for field by the
    # existing envelope checker with its exact admitted transport
    # method and its exact integer declared body length, the exact
    # admitted route outcome of the exact answer route with its exact
    # nominal typed answer request, the bounded server request
    # identity primitive, the exact bound policy operation admission
    # and the original recorded end equal to the handoff's original
    # end, the integer consumed prefix count consistent with the
    # declared body length and the exact remaining retained bytes
    # beyond that prefix, and the exact converted supplied form or
    # its absence.  Every observed inner member stays inside this
    # one guard, so an unobserved member releases no ordinary
    # attribute fault.  One fixed generic cause of the owning input
    # phase.
    record = None
    fault = False
    envelope_fault = False
    try:
        if type(handoff) is not sio.ServingInputHandoff:
            raise sio.ServingInputRefused(sio._REFUSED)
        envelope = handoff.envelope
        end_field = handoff.end
        route_admission = handoff.route_admission
        consumed = handoff.consumed_prefix_bytes
        supplied_form = handoff.supplied_form
        unconsumed = handoff.unconsumed_suffix
        if type(end_field) is not float:
            raise sio.ServingInputRefused(sio._REFUSED)
        if type(envelope) is not hpe.AdmittedHTTPEnvelope:
            raise sio.ServingInputRefused(sio._REFUSED)
        if envelope.route is not hpe.HTTPRouteKind.ANSWER:
            raise sio.ServingInputRefused(sio._REFUSED)
        # The complete envelope is bound by the existing checker,
        # field for field: the exact admitted transport method
        # against the route's one allowed method and the exact
        # route-consistent address and body fields, re-issued as
        # the owning input phase's one fixed generic refusal.
        try:
            hbr._admit_envelope(envelope)
        except Exception:
            envelope_fault = True
        if envelope_fault:
            raise sio.ServingInputRefused(sio._REFUSED)
        body_length = envelope.body_length
        if type(body_length) is not int:
            raise sio.ServingInputRefused(sio._REFUSED)
        if type(consumed) is not int or consumed < 0:
            raise sio.ServingInputRefused(sio._REFUSED)
        if type(unconsumed) is not bytes:
            raise sio.ServingInputRefused(sio._REFUSED)
        if supplied_form is not None and type(supplied_form) is not bytes:
            raise sio.ServingInputRefused(sio._REFUSED)
        if type(route_admission) is not pra.OnlineRouteAdmission:
            raise sio.ServingInputRefused(sio._REFUSED)
        if route_admission.route is not rob.OnlineRoute.ANSWER:
            raise sio.ServingInputRefused(sio._REFUSED)
        if type(route_admission.end) is not float:
            raise sio.ServingInputRefused(sio._REFUSED)
        if route_admission.end != end_field:
            raise sio.ServingInputRefused(sio._REFUSED)
        if type(route_admission.request_id) is not str:
            raise sio.ServingInputRefused(sio._REFUSED)
        if type(route_admission.request) is not por.OnlineAnswerRequest:
            raise sio.ServingInputRefused(sio._REFUSED)
        if type(route_admission.operation) is not pooa.OnlineOperationAdmission:
            raise sio.ServingInputRefused(sio._REFUSED)
        record = route_admission.operation.admission
        if type(record) is not ppr.PolicyRequestAdmission:
            raise sio.ServingInputRefused(sio._REFUSED)
        if type(record._end) is not float:
            raise sio.ServingInputRefused(sio._REFUSED)
        if record._end != end_field:
            raise sio.ServingInputRefused(sio._REFUSED)
        # The consumed prefix count is consistent with the declared
        # body length and the exact retained bytes beyond it: the
        # admitted declared part of the buffered suffix, with nothing
        # inconsistent retained for the enclosing owner.
        if consumed != min(body_length, consumed + len(unconsumed)):
            raise sio.ServingInputRefused(sio._REFUSED)
        return route_admission
    except AttributeError:
        fault = True
    finally:
        # The admitted handoff and its observed owned fields are
        # cleared from this helper's retained frame on every path,
        # including its fixed refusal exits.
        handoff = None
        envelope = None
        end_field = None
        route_admission = None
        consumed = None
        supplied_form = None
        unconsumed = None
        body_length = None
        record = None
        envelope_fault = None
    if fault:
        # An unobserved inner member keeps the owning input phase's
        # one fixed generic refusal, without a retained chain.
        raise sio.ServingInputRefused(sio._REFUSED)


def execute_online_serving_answer(
    input_handoff, *, pool,
    originals, derived, store_root, encoder,
    composition, expected_snapshot_id, expected_generation,
    owners, grants, restrictions, template_id, policy,
    policy_observation, count, budget, count_sequence,
    generator, output_reserve, deadline_seconds,
    support_plan, annotation_owner, address_owner, byte_ceiling,
):
    """Compose one bounded serving answer operation under the exact
    accepted input handoff.

    The trusted serving owner supplies the accepted input owner's
    exact answer handoff and the operator-configured serving
    operation pool, and the trusted caller supplies the existing
    ready serving resources the already-admitted answer entry
    requires: the approved loaded original and derived stores and
    root, the expected selected pointer identity and generation, the
    exact opened resident encoder, the prepared rerank runtime or
    borrowed request composition,
    the evidence budgets, the verified gateway consumer with its
    bounded deadline and output reserve, the reviewed contextual
    builder's exact checked support references and the trusted
    response byte ceiling, alongside the explicitly constructed
    bounded server-owned source address registry owner.  The exact
    admitted envelope, the handoff's server request identity and the
    same original end feed the already-admitted entry, the existing
    slot owner observes the same bindings and owns the capacity
    decision. The prepared runtime is bound to the request inside
    that slot, under the same end. The deliverable is the complete
    existing answered or insufficient result, the entry's existing
    fixed content-free wire row, or the existing finite refusal
    of the owning phase.
    """
    admission = None
    route = request = operation = record = None
    request_id = bound_end = None
    slot = None
    result = None
    primary = None
    try:
        # The complete exact accepted input owner's answer handoff
        # before any slot or answer work: the owning input phase's
        # one fixed generic refusal otherwise, issued after this
        # frame is cleaned on every exit.
        admission = _bind_answer_handoff(input_handoff)
        # The original bindings the existing slot owner observes:
        # the exact admitted route, request, operation, policy
        # record, identity and original end, captured now and
        # re-verified across the slot cut.
        route = admission.route
        request = admission.request
        operation = admission.operation
        record = operation.admission
        request_id = admission.request_id
        bound_end = admission.end
        # The existing slot owner observes the same bindings and owns
        # the capacity decision at its one admission cut; its
        # existing finite refusal stays the owning slot phase's.
        slot = sots.admit_serving_operation(admission, pool)
        if type(slot) is not sots.ServingOperationSlot:
            # No slot held, no answer work; the enclosing transport
            # owns the 429/504 projection of the outcome.
            result = slot
        elif not sots._live_binding_held(
                admission, route, request, operation, record,
                request_id, bound_end):
            # The captured original bindings must survive the slot
            # cut: the slot owner's own live-binding check, after
            # the cut and before any answer work; a changed
            # recorded identity or drifted binding keeps the owning
            # input phase's one fixed generic refusal, with the
            # cut's slot released below and no answer work.
            raise sio.ServingInputRefused(sio._REFUSED)
        else:
            if type(composition) is query.RetainedRerankRuntime:
                if not time.monotonic() < bound_end:
                    raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
                try:
                    composition = query._bind_retained_rerank_composition(
                        composition, request_id, bound_end)
                except query.PinnedQueryError:
                    composition = None
                if not time.monotonic() < bound_end:
                    raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
                if type(composition) is not query.RetainedRerankComposition:
                    result = prw.project_route_refusal(
                        pra.OnlineRouteRefused(par._GENERIC_ROUTE), request_id)
                elif not sots._live_binding_held(
                        admission, route, request, operation, record,
                        request_id, bound_end):
                    raise sio.ServingInputRefused(sio._REFUSED)
            if result is None:
                # The guarded answer entry uses the admitted envelope,
                # server request identity and original end.
                result = par._execute_admitted_online_answer_route_admitted(
                    admission, request_id, end=bound_end,
                    originals=originals, derived=derived,
                    store_root=store_root,
                    encoder=encoder, composition=composition,
                    expected_snapshot_id=expected_snapshot_id,
                    expected_generation=expected_generation,
                    owners=owners,
                    grants=grants, restrictions=restrictions,
                    template_id=template_id, policy=policy,
                    policy_observation=policy_observation, count=count,
                    budget=budget, count_sequence=count_sequence,
                    generator=generator, output_reserve=output_reserve,
                    deadline_seconds=deadline_seconds,
                    support_plan=support_plan,
                    annotation_owner=annotation_owner,
                    address_owner=address_owner,
                    byte_ceiling=byte_ceiling)
    except BaseException as exc:
        # The operation's primary, recorded within its own
        # exception boundary: an exception already in flight on
        # the caller never stands in for one.
        primary = exc
    release_fault = None
    # The slot is held through the actual owned answer and its
    # cleanup and is released exactly once after them, through one
    # owned release: after the entry returns on success or with its
    # fixed wire row, and after a non-Exception BaseException has
    # propagated by identity.  The release is bound to the pool's
    # actual live allocated handle identity and is a no-op for a
    # copied, unregistered or stale handle.
    if slot is not None and type(slot) is sots.ServingOperationSlot:
        try:
            slot.release()
        except BaseException as exc:
            # A primary recorded within this operation's own
            # exception boundary stays primary: an ordinary fault
            # or an interruption reported by the release itself
            # never replaces it.
            if primary is None:
                release_fault = exc
    # The supplied handoff, its admitted bindings and every trusted
    # input are cleared from this entry's own frame on success and
    # on every failure, even when the slot release reports a fault,
    # without changing the fixed content-free refusals or the
    # identity propagation of a non-Exception BaseException, where
    # this frame can survive in the traceback.
    input_handoff = None
    admission = None
    route = None
    request = None
    operation = None
    record = None
    request_id = None
    bound_end = None
    slot = None
    pool = None
    originals = None
    derived = None
    store_root = None
    encoder = None
    composition = None
    expected_snapshot_id = None
    expected_generation = None
    owners = None
    grants = None
    restrictions = None
    template_id = None
    policy = None
    policy_observation = None
    count = None
    budget = None
    count_sequence = None
    generator = None
    output_reserve = None
    deadline_seconds = None
    support_plan = None
    annotation_owner = None
    address_owner = None
    byte_ceiling = None
    if release_fault is not None:
        raise release_fault
    if primary is not None:
        raise primary
    return result


def _execute_online_serving_answer_store_pair(
    input_handoff, *, pool, store_pair, original_root,
    derived_root, store_root, encoder,
    composition, expected_snapshot_id, expected_generation,
    owners, grants, restrictions, template_id, policy,
    policy_observation, count, budget, count_sequence,
    generator, output_reserve, deadline_seconds,
    support_plan, annotation_owner, address_owner, byte_ceiling, store_custody=None,
):
    """Compose one bounded serving answer operation over the
    accepted input handoff and the exact caller-held existing
    store pair or independent answer custody holder.

    The trusted serving owner supplies the accepted input
    owner's exact answer handoff and the operator-configured
    serving operation pool, and the trusted caller supplies the
    same ready serving resources the already-admitted answer
    entry requires without its borrowed store handles: the
    caller's exact empty existing store pair bound to the
    accepted operation's original end or an independent custody holder
    with the pair absent, the two approved role-
    specific original and derived roots, the publication root,
    the expected selected pointer identity and generation, the
    exact opened resident encoder, the prepared rerank runtime
    or borrowed request composition, the evidence budgets, the
    verified gateway consumer with its bounded deadline and
    output reserve, the reviewed contextual builder's exact
    checked support references and the trusted response byte
    ceiling, alongside the explicitly constructed bounded
    server-owned source address registry owner.  The existing
    input, slot and runtime phases run unchanged: the complete
    exact handoff is re-admitted field for field before any
    slot or answer work, the same bindings are observed and
    the one current-policy-rechecked slot is admitted before
    any answer work, and the optional prepared runtime is bound
    under the same end.  The already-admitted guarded answer
    entry receives the admitted envelope, the handoff's server
    request identity and the same original end together with
    the concrete owned form: the static private owned mode
    acquires the exact caller-held pair after the readiness,
    slot and binding checks and feeds its exact handle objects
    to the one store-dependent answer owner call, closing
    derived then original after the real pin and the retained
    answer-owner observation and before any strict staging or
    address work, while this operation holds the slot and
    releases it exactly once after the entry returns.  The
    deliverable is the same complete existing answered or
    insufficient result, the entry's existing fixed content-
    free wire row, or the existing finite refusal of the owning
    phase, and the supplied handoff, its admitted bindings and
    every trusted input are cleared from this entry's own frame
    on every exit, the pair object itself staying caller-held
    for its supported later retry.
    """
    admission = None
    route = request = operation = record = None
    request_id = bound_end = None
    slot = None
    result = None
    primary = None
    try:
        # The complete exact accepted input owner's answer handoff
        # before any slot or answer work: the owning input phase's
        # one fixed generic refusal otherwise, issued after this
        # frame is cleaned on every exit.
        admission = _bind_answer_handoff(input_handoff)
        # The original bindings the existing slot owner observes:
        # the exact admitted route, request, operation, policy
        # record, identity and original end, captured now and
        # re-verified across the slot cut.
        route = admission.route
        request = admission.request
        operation = admission.operation
        record = operation.admission
        request_id = admission.request_id
        bound_end = admission.end
        # The existing slot owner observes the same bindings and owns
        # the capacity decision at its one admission cut; its
        # existing finite refusal stays the owning slot phase's.
        slot = sots.admit_serving_operation(admission, pool)
        if type(slot) is not sots.ServingOperationSlot:
            # No slot held, no owned open and no answer work; the
            # enclosing transport owns the 429/504 projection of
            # the outcome and the caller retains the exact empty
            # pair.
            result = slot
        elif not sots._live_binding_held(
                admission, route, request, operation, record,
                request_id, bound_end):
            # The captured original bindings must survive the slot
            # cut: the slot owner's own live-binding check, after
            # the cut and before any answer work; a changed
            # recorded identity or drifted binding keeps the owning
            # input phase's one fixed generic refusal, with the
            # cut's slot released below and no answer work.
            raise sio.ServingInputRefused(sio._REFUSED)
        else:
            if type(composition) is query.RetainedRerankRuntime:
                if not time.monotonic() < bound_end:
                    raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
                try:
                    composition = query._bind_retained_rerank_composition(
                        composition, request_id, bound_end)
                except query.PinnedQueryError:
                    composition = None
                if not time.monotonic() < bound_end:
                    raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
                if type(composition) is not query.RetainedRerankComposition:
                    result = prw.project_route_refusal(
                        pra.OnlineRouteRefused(par._GENERIC_ROUTE), request_id)
                elif not sots._live_binding_held(
                        admission, route, request, operation, record,
                        request_id, bound_end):
                    raise sio.ServingInputRefused(sio._REFUSED)
            if result is None:
                # The guarded answer entry uses the admitted
                # envelope, server request identity and original
                # end together with the concrete owned form: no
                # borrowed store handles, the exact caller-held
                # pair and its two approved role-specific roots.
                result = par._execute_admitted_online_answer_route_admitted(
                    admission, request_id, end=bound_end,
                    originals=None, derived=None,
                    store_root=store_root,
                    encoder=encoder, composition=composition,
                    expected_snapshot_id=expected_snapshot_id,
                    expected_generation=expected_generation,
                    owners=owners,
                    grants=grants, restrictions=restrictions,
                    template_id=template_id, policy=policy,
                    policy_observation=policy_observation, count=count,
                    budget=budget, count_sequence=count_sequence,
                    generator=generator, output_reserve=output_reserve,
                    deadline_seconds=deadline_seconds,
                    support_plan=support_plan,
                    annotation_owner=annotation_owner,
                    address_owner=address_owner,
                    byte_ceiling=byte_ceiling,
                    store_pair=store_pair,
                    original_root=original_root,
                    derived_root=derived_root,
                    store_custody=store_custody)
    except BaseException as exc:
        # The operation's primary, recorded within its own
        # exception boundary: an exception already in flight on
        # the caller never stands in for one.
        primary = exc
    release_fault = None
    # The slot is held through the actual owned answer and its
    # cleanup and is released exactly once after them, through one
    # owned release: after the entry returns on success or with its
    # fixed wire row, and after a non-Exception BaseException has
    # propagated by identity.  The release is bound to the pool's
    # actual live allocated handle identity and is a no-op for a
    # copied, unregistered or stale handle.
    if slot is not None and type(slot) is sots.ServingOperationSlot:
        try:
            slot.release()
        except BaseException as exc:
            # A primary recorded within this operation's own
            # exception boundary stays primary: an ordinary fault
            # or an interruption reported by the release itself
            # never replaces it.
            if primary is None:
                release_fault = exc
    # The supplied handoff, its admitted bindings, the caller-held
    # pair and every trusted input are cleared from this entry's
    # own frame on success and on every failure, even when the slot
    # release reports a fault, without changing the fixed
    # content-free refusals or the identity propagation of a
    # non-Exception BaseException, where this frame can survive in
    # the traceback.
    input_handoff = None
    admission = None
    route = None
    request = None
    operation = None
    record = None
    request_id = None
    bound_end = None
    slot = None
    pool = None
    store_pair = None
    store_custody = None
    original_root = None
    derived_root = None
    store_root = None
    encoder = None
    composition = None
    expected_snapshot_id = None
    expected_generation = None
    owners = None
    grants = None
    restrictions = None
    template_id = None
    policy = None
    policy_observation = None
    count = None
    budget = None
    count_sequence = None
    generator = None
    output_reserve = None
    deadline_seconds = None
    support_plan = None
    annotation_owner = None
    address_owner = None
    byte_ceiling = None
    if release_fault is not None:
        raise release_fault
    if primary is not None:
        raise primary
    return result
