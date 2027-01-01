"""Private trusted answer request route composition (objective 014).

One private bounded composition of the existing typed body/operation
admission (``private_online_route_admission.
_admit_online_route_request_fixed_end``) and the normal owned answer
(``private_online_answer_owner.
_execute_admitted_online_answer_owner``) into one trusted answer
request route (ARCH 13.3-13.4, 15.1-15.4 and 16.3-16.4 boundary,
provenance A/I), stopping at one transport-neutral private route
result.  The trusted server supplies the bounded request ID, the exact
original absolute monotonic end, the allowed body and result limits,
the existing ready serving resources (the approved loaded original and
derived stores and root, the expected selected pointer identity and
generation, the exact opened resident encoder, the prepared bound
composition, the evidence budgets, the verified gateway consumer with
its bounded deadline and output reserve, the reviewed contextual
builder's exact checked support references) and the trusted response
byte ceiling, and the explicitly constructed bounded server-owned
source address registry owner; the request supplies none of those.
The route keeps the private answer owner's cancellation and refusal
behavior: the admitted envelope's one original end binds every phase
with no relative reset, and the guarded enriched pin is still owned by
the answer owner.

The complete verified response bytes are staged through the existing
strict answer wire (``private_online_answer_wire.
stage_answer_response_wire``) under the trusted positive transport
byte ceiling, or refused there with its fixed content-free cause
before any response bytes are released, and the content-free route
result is validated before any receipt or new address is externally
observable.  For an answered result, the proposed addresses are the
exact ordered citation associations encoded in the staged response,
each bound to the exact approved projection of the same citation,
and the same live request and policy binding is confirmed after real
staging before the nominal guarded registry entry
(``private_online_source_address.
register_answer_citations_guarded_at_end``): the entry reuses the
established approved answer-to-pack join, the bounded registry lock
and the idempotent all-address commit, and its final genuine
authority observation still covers the exact original admission and
end after complete staging while all prospective new entries stay
hidden from readers by the existing registry lock - the exact
ownership and the remaining budget are re-evaluated immediately
before the observation, accounting for the policy reader's existing
inner floor and the owner lock's finite remaining budget, and the
fixed end is confirmed again before the response and entries are
published, while the genuine policy selection reader keeps its no
registry access and the finite lock order.  For the distinct
insufficient or bounded clarification-required result, the complete
distinct staged wire shape is released with no new addresses under
the same original policy and cutoff at the release decision.  The
exact server request identity and the exact original end supplied by
the trusted server are the original expected values, bound to the
trusted caller arguments as ordered: the factory envelope and the
exact factory-produced
nominal answer admission with its original route, exact request
object, operation and policy record are checked against those
exact supplied values before the
owned answer or staging, and every release is bound to the original
expected values.  Ordinary failure or expiry leaves prior addresses
intact and leaves all prospective new entries absent, and a
non-Exception cancellation rolls back prospective entries and
propagates by identity through the existing rollback, with no
caller-defined work while the registry lock is held.

Every ordinary failure is projected through the already established
refusal mapper (``private_online_refusal_wire.
project_route_refusal``) into its fixed content-free wire value: the
existing attributable route refusals keep their exact causes and
fixed wire rows. Both entries map exact required-worker absence to the
existing profile-unavailable refusal after the pin and any owned store
release and settlement, with captured bindings still valid and the
original end still live. The definite observed expiry of the original end
keeps the existing 504, the established typed provider failure keeps
its fixed 502 from its existing bounded outcome, and an ambiguous
policy, owner, staging or registry refusal uses the existing safe
generic route failure without inferring an authentication, scope or
backend cause.  No raw exception text, no request content, no policy
material and no partial public value enter the wire value; the raw
body and every supplied input are cleared from this route owner frame
on all exits, and a non-Exception BaseException propagates by
identity, preserving interruption and cleanup semantics.  The
deliverable is the transport-neutral route result: no public
listener, installed service activity or operational qualification is
added.

One bounded variant over the already admitted factory envelope
consumes the exact already admitted answer route envelope together
with the trusted matching server request ID and the original
absolute monotonic end, with no raw body or supplied
authentication input: the matching trusted request identity and
the exact original end are verified before any expensive work and
the exact bound input is preserved through the guarded release, no
second application admission, no additional policy capture and no
extra result stage occur after the accepted handoff, the original
authority observation already performed at handoff remains the
only raw application admission, the ordinary owned answer, the one
existing strict staging and the ordinary terminal current-policy
observation are the only work, a wrong or incomplete nominal
binding - a foreign envelope type, the search route, a missing or
foreign nominal request or operation, a non-primitive or
mismatched trusted request identity or original end, or a drifted
recorded policy end - yields the existing safe fixed refusal
without model work, and a definite observed expiry uses the
existing 504.  All synthetic and offline; the focused integration
witnesses are the only execution.  Baseline NOT_RUN.  DHA NONE.
"""

from __future__ import annotations

import json
import math
import time
from dataclasses import dataclass

from . import citation_registry as cr
from . import private_evidence_generation as pegen
from . import private_online_answer_owner as pao
from . import private_online_answer_result as ar
from . import private_online_answer_wire as paw
from . import private_online_operation_admission as pooa
from . import private_online_refusal_wire as prw
from . import private_online_request as online_request
from . import private_online_route_admission as pra
from . import private_online_serving_slots as sots
from . import private_online_serving_stores as ess
from . import private_online_source_address as osa
from . import private_policy_request as ppr
from .private_policy_capture import _root_path_ok
from .private_policy_request import _MAX_DEADLINE_MS

# The one fixed safe status of the released route result: a fixed
# content-free value, never request, policy or identity material.
STATUS_SUCCESS = "success"

# The existing safe generic route failure cause for an ambiguous
# owner, staging or registry refusal and a final-decision
# inconsistency: the mapper's one bounded generic 500 route row,
# never inferring an authentication, scope or backend cause.
_GENERIC_ROUTE = "route"


@dataclass(frozen=True, slots=True, repr=False)
class OnlineAnswerRouteResult:
    """The transport-neutral private route result: the correct server
    request identity, the fixed safe status and the complete staged
    response bytes within the trusted response byte ceiling.  The
    representation is redacted: no payload, request or identity
    material is ever rendered."""

    request_id: str
    status: str
    payload: bytes

    def __repr__(self) -> str:
        return "OnlineAnswerRouteResult(<redacted>)"


def _matches_answer_usage(usage, observation, request_identity):
    if type(usage) is not dict or set(usage) != set(paw._USAGE_KEYS):
        return False
    if observation is None:
        return usage == paw._usage_absent()
    if (type(observation) is not pegen.EvidenceUsageObservation
            or not observation.is_valid_for(request_identity)
            or usage["source"] != "gateway"):
        return False
    return all(
        type(usage[key]) is type(expected) and usage[key] == expected
        for key, expected in (("input_tokens", observation.input_tokens),
                              ("output_tokens", observation.output_tokens))
    )


def _matches_answer_timings(timings, query_timing, generation_timing,
                            request_identity, snapshot_id, stage_kind):
    """Compare the decoded wire values to the original owner observations."""
    if (type(timings) is not dict
            or set(timings) != {"retrieval", "reranking", "generation"}
            or not ar._admit_timings(
                query_timing, generation_timing, request_identity, snapshot_id, stage_kind)):
        return False
    for key, elapsed_ns in (
        ("retrieval", None if query_timing is None else query_timing.retrieval_ns),
        ("reranking", None if query_timing is None else query_timing.reranking_ns),
        ("generation", None if generation_timing is None else generation_timing.generation_ns),
    ):
        value = timings[key]
        if elapsed_ns is None:
            if value is not None:
                return False
        elif type(value) is not int or value != elapsed_ns // 1_000_000:
            return False
    return True


def _staged_answer_citation_ids(staged, byte_ceiling, request_identity,
                                expected_snapshot_id, handoff):
    """Bind the staged document to the approved answer independently
    of the wire stager, then return its ordered citation IDs."""
    candidate = handoff.candidate
    answer = handoff.answer
    observation = answer.answer.usage
    query_timing = handoff.query_timing
    generation_timing = answer.answer.generation_timing
    if (type(staged) is not paw.AnswerWireStaged
            or type(staged.kind) is not str
            or staged.kind != paw.KIND_STAGED
            or type(staged.payload) is not bytes
            or not 1 <= len(staged.payload) <= byte_ceiling
            or type(candidate) is not ar.AnswerResultCandidate
            or candidate.request_id != request_identity
            or answer.request_id != request_identity
            or candidate.snapshot_id != expected_snapshot_id
            or answer.snapshot_id != expected_snapshot_id
            or candidate.usage is not observation
            or candidate.query_timing is not query_timing
            or candidate.generation_timing is not generation_timing
            or candidate.stage_kind != answer.stage_kind
            or candidate.degradation_reason != answer.reason
            or type(candidate.citations) is not tuple
            or not 1 <= len(candidate.citations)):
        return None
    try:
        document = json.loads(
            staged.payload.decode("utf-8"),
            object_pairs_hook=_exact_document_fields,
        )
    except ValueError:
        return None
    reason = candidate.degradation_reason
    if (type(document) is not dict
            or set(document) != set(paw._TOP_KEYS)
            or document["request_id"] != request_identity
            or document["snapshot_id"] != expected_snapshot_id
            or document["status"] != paw.STATUS_ANSWERED
            or document["answer"] != answer.answer.answer
            or document["retrieval_mode"] != paw._retrieval_mode(candidate.stage_kind)
            or document["degraded"] is not (reason is not None)
            or document["limitations"] != ([reason] if reason is not None else [])
            or not _matches_answer_usage(document["usage"], observation, request_identity)
            or not _matches_answer_timings(
                document["timings_ms"], query_timing, generation_timing,
                request_identity, expected_snapshot_id, answer.stage_kind)):
        return None
    citations = document["citations"]
    if (type(citations) is not list
            or not 1 <= len(citations) <= cr.MAX_PROPOSAL
            or len(citations) != len(candidate.citations)):
        return None
    citation_ids = []
    for staged_citation, approved in zip(citations, candidate.citations):
        if (type(staged_citation) is not dict
                or set(staged_citation) != set(paw._CITATION_KEYS)):
            return None
        short_id = staged_citation.get("id")
        if (type(short_id) is not str
                or not 1 <= len(short_id) <= cr.MAX_REQUEST_ID):
            return None
        source_path = staged_citation.get("source_path")
        revision = staged_citation.get("document_revision")
        spans = staged_citation.get("source_spans")
        if (type(source_path) is not str
                or type(revision) is not str
                or type(spans) is not list
                or len(spans) != 1
                or type(spans[0]) is not dict
                or set(spans[0]) != set(paw._SPAN_KEYS)
                or type(spans[0].get("block_id")) is not str
                or type(spans[0].get("start")) is not int
                or type(spans[0].get("end")) is not int
                or short_id != approved.short_id
                or source_path != approved.source_path
                or revision != approved.revision_id
                or staged_citation["document_id"] != approved.document_id
                or staged_citation["title"] != approved.title
                or staged_citation["product_version"] != approved.version
                or spans[0]["block_id"] != approved.block_id
                or spans[0]["start"] != approved.start
                or spans[0]["end"] != approved.end):
            return None
        citation_ids.append(short_id)
    return tuple(citation_ids)


def _fixed_no_answer_limitations(document, expected_status):
    """The fixed no-answer limitation value bound to the
    candidate's own distinct status: the bounded clarification
    result carries exactly its fixed outward limitation label, and
    the distinct insufficient result carries no limitation or
    exactly one fixed observed insufficient reason from the
    strict answer wire, never the clarification label."""
    limitations = document.get("limitations")
    if expected_status == paw.STATUS_CLARIFICATION:
        return limitations == [ar.CLARIFICATION_LIMITATION]
    return (limitations == []
            or (type(limitations) is list and len(limitations) == 1
                and type(limitations[0]) is str
                and limitations[0] in paw._INSUFFICIENT_REASONS
                and limitations[0] != ar.CLARIFICATION_LIMITATION))


def _exact_document_fields(pairs):
    """Decode each object only when every member occurs once."""
    keys = tuple(key for key, _value in pairs)
    if len(keys) != len(set(keys)):
        raise ValueError("repeated field")
    return dict(pairs)


def _terminal_release(admission, staged, byte_ceiling,
                      request_identity, end, bound_request,
                      bound_operation, bound_record, bound_route,
                      expected_snapshot_id, expected_status):
    """The terminal release of the distinct insufficient result,
    immediately before the usable return: the complete staged result
    is validated - the complete bytes within the trusted ceiling,
    the matching original server request identity, the trusted
    held snapshot identity, the exact fixed top-level field set
    with exactly one occurrence of each field and the complete
    fixed no-answer document values, the
    candidate's own distinct successful no-answer status (the
    insufficient or the bounded clarification status) with its
    fixed limitation value, the null answer, the empty citations
    and retrieval mode, the null degradation flag and the fixed
    explicit-absence usage and timings objects - and
    then the same current admitted
    authority and original end are observed one last time, so the
    release decision uses the same original policy and cutoff.  The
    exact server request identity, the exact original end and the
    exact factory-produced admission with its original route, the
    nominal admitted answer request object, operation and policy
    record captured at entry bind the terminal observation to the
    original expected values supplied by the trusted caller, and
    the live envelope must still bind the original route and the
    exact captured request object, operation and record with the
    unchanged original end in its exact original float shape and
    identity immediately before the actual terminal observation
    and at the final decision immediately after
    it, so a changed bound input or a changed live envelope binding
    after entry receives the existing safe generic refusal before
    another policy observation, never the replacement value.  The
    one fresh remaining-duration sample immediately before the
    actual final recheck attributes the expiry and the
    whole-millisecond reader budget from the same observation, the
    definite observed crossing of the original end during the result
    construction refusing with the existing definite deadline cause
    without the terminal read, a positive duration below the reader
    floor or over the existing whole-request ceiling remaining the
    established generic refusal, the final strict clock check
    running after the real recheck, and a genuinely observed changed
    selection refusing with the existing safe generic route refusal
    while preserving the original read effects and latch; no address
    is registered on this distinct shape."""
    # Bound to the exact original deadline before the recheck: the
    # exact bound admission still carries the captured nominal
    # answer request object, the exact server request identity and
    # the captured original end, the live envelope still binds the
    # original route, the exact factory-produced operation and
    # policy record captured before the owned answer with its own
    # stored end unchanged, and the original deadline holds.
    if (type(end) is not float or not math.isfinite(end)
            or admission.route is not bound_route
            or admission.request is not bound_request
            or admission.operation is not bound_operation
            or admission.operation.admission is not bound_record
            or type(admission.end) is not float
            or admission.end != end
            or type(bound_record._end) is not float
            or bound_record._end != end
            or type(admission.request_id) is not str
            or admission.request_id != request_identity):
        # A changed bound input after entry: the existing safe
        # generic refusal, never the replacement value.
        raise pra.OnlineRouteRefused(pra._REFUSED)
    if not time.monotonic() < end:
        # A definite observed expiry at the terminal observation.
        raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
    # The complete result is staged and validated before the final
    # release observation: the complete bytes within the trusted
    # ceiling, the matching server request identity, the trusted
    # held snapshot identity, the exact fixed top-level field set
    # and the complete fixed no-answer document values, the
    # candidate's own distinct successful no-answer status (the
    # insufficient or the bounded clarification status) with its
    # fixed limitation value, the null answer, the empty citations
    # and retrieval mode, the null degradation flag and the fixed
    # explicit-absence usage and timings objects, so the released
    # result carries the correct identity and nothing beyond the
    # complete document.
    if (type(staged) is not paw.AnswerWireStaged
            or type(staged.kind) is not str
            or staged.kind != paw.KIND_STAGED
            or type(staged.payload) is not bytes
            or not 1 <= len(staged.payload) <= byte_ceiling):
        raise pra.OnlineRouteRefused(_GENERIC_ROUTE)
    try:
        # Exactly one occurrence of each field: a repeated field
        # collapses under the ordinary decode and refuses here
        # before the final policy observation and release.
        document = json.loads(
            staged.payload, object_pairs_hook=_exact_document_fields)
    except ValueError:
        document = None
    if (type(document) is not dict
            or set(document) != set(paw._TOP_KEYS)
            or type(document.get("request_id")) is not str
            or document["request_id"] != request_identity
            or type(document.get("snapshot_id")) is not str
            or document["snapshot_id"] != expected_snapshot_id
            or document.get("status") != expected_status
            or document.get("answer") is not None
            or document.get("citations") != []
            or document.get("retrieval_mode") is not None
            or document.get("degraded") is not None
            or document.get("usage") != paw._usage_absent()
            or document.get("timings_ms") != paw._timings_absent()
            or not _fixed_no_answer_limitations(
                document, expected_status)):
        raise pra.OnlineRouteRefused(_GENERIC_ROUTE)
    result = OnlineAnswerRouteResult(
        request_id=request_identity,
        status=STATUS_SUCCESS,
        payload=staged.payload,
    )
    # Immediately before the actual terminal observation, after the
    # complete result is staged: the live envelope must still bind
    # the original route and the exact captured request object,
    # operation and record with the unchanged original end in the
    # exact original float shape and the exact server request
    # identity, a changed live envelope binding refusing with the
    # existing safe generic refusal before another policy
    # observation, never the replacement value.
    if (admission.route is not bound_route
            or admission.request is not bound_request
            or admission.operation is not bound_operation
            or admission.operation.admission is not bound_record
            or type(admission.end) is not float
            or admission.end != end
            or type(bound_record._end) is not float
            or bound_record._end != end
            or type(admission.request_id) is not str
            or admission.request_id != request_identity):
        raise pra.OnlineRouteRefused(pra._REFUSED)
    # The one fresh remaining-duration sample, immediately before
    # the actual final recheck, after the complete result is
    # staged: it attributes the expiry and the whole-millisecond
    # reader budget from the same observation, a nonpositive
    # duration - the definite observed crossing of the original end
    # during the result construction - refusing with the existing
    # definite deadline cause without the terminal read.
    now = time.monotonic()
    if not now < end:
        raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
    remaining_ms = int((end - now) * 1000)
    if not 1 <= remaining_ms <= _MAX_DEADLINE_MS:
        # A positive duration below the reader's one millisecond
        # floor, or over the existing whole-request ceiling: the
        # established ambiguous observation refusal, never a
        # definite expiry, since the original end itself has not
        # crossed.
        raise pra.OnlineRouteRefused(pra._REFUSED)
    # The one final genuine recheck of the same current admitted
    # authority under the fresh remaining original end.
    rechecked = bound_record.recheck(deadline_ms=remaining_ms) is True
    # The final strict clock check after the complete result is
    # staged and validated and the final recheck has run: a definite
    # observed crossing of the original end uses the existing
    # definite deadline cause.
    if not time.monotonic() < end:
        raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
    if not rechecked:
        # An observed withdrawal, a latched record or an exhausted
        # observation end: the policy owner's one generic policy
        # refusal, no more specific cause inferred, with the
        # original read effects and latch preserved.
        raise pra.OnlineRouteRefused(pra._REFUSED)
    # The final decision immediately after the actual terminal
    # observation: the live envelope must still bind the original
    # route and the same exact captured request object, operation
    # and record with the unchanged original end and the exact
    # server request identity, and the record is not latched; the
    # final cut binds the same operation record after the
    # observation in the exact original float shape, so a changed
    # live operation record, a numerically equal integer end, or
    # a string subtype of the identical identity before the usable
    # return receives the existing safe generic refusal, never the
    # released result.
    if (admission.route is not bound_route
            or admission.request is not bound_request
            or admission.operation is not bound_operation
            or admission.operation.admission is not bound_record
            or bound_record._invalid is not False
            or type(bound_record._end) is not float
            or bound_record._end != end
            or type(admission.end) is not float
            or admission.end != end
            or type(admission.request_id) is not str
            or admission.request_id != request_identity):
        raise pra.OnlineRouteRefused(pra._REFUSED)
    return result


def _release_answered(admission, staged, citation_ids, handoff,
                      request_identity, end, bound_request,
                      bound_operation, bound_record, bound_route,
                      address_owner):
    """The answered release: the same live route, request and policy
    binding are confirmed after real staging, and the complete
    private result is constructed and validated before the nominal
    guarded registry entry, whose shared bounded transaction then
    commits the exact ordered associations proposed from the staged
    response - the final genuine authority observation covering the
    exact original admission and end after complete staging, the
    prospective new entries hidden from readers by the existing
    registry lock while the exact ownership and the remaining budget
    are re-evaluated immediately before the observation and the
    fixed end confirmed again before publication - and the released
    result carries the correct identity, the fixed safe status and
    the complete staged bytes and nothing beyond the complete
    document, its final successful return free of new fallible
    construction.  The definite crossing of the original end
    observed before the result construction, after it or by the
    guarded transaction keeps the existing definite deadline cause,
    and the other bounded registry refusals use the existing safe
    generic route failure, each with prior addresses intact and
    every prospective new entry absent."""
    # The same live route, request and policy binding, confirmed
    # after real staging before the result construction and the
    # nominal guarded registry entry: the original route, the exact
    # bound nominal answer request object, operation and policy
    # record with its stored original end, not latched, and the
    # original deadline holding.
    if (type(end) is not float or not math.isfinite(end)
            or admission.route is not bound_route
            or admission.request is not bound_request
            or admission.operation is not bound_operation
            or admission.operation.admission is not bound_record
            or bound_record._invalid is not False
            or type(bound_record._end) is not float
            or bound_record._end != end
            or type(admission.end) is not float
            or admission.end != end
            or type(admission.request_id) is not str
            or admission.request_id != request_identity):
        # A changed bound input after entry: the existing safe
        # generic refusal, never the replacement value.
        raise pra.OnlineRouteRefused(pra._REFUSED)
    if not time.monotonic() < end:
        # A definite observed expiry before the result construction.
        raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
    # The complete private result is constructed and validated
    # before the guarded owner may publish any entry.
    result = OnlineAnswerRouteResult(
        request_id=request_identity,
        status=STATUS_SUCCESS,
        payload=staged.payload,
    )
    if not time.monotonic() < end:
        # The original-end check after construction: a definite
        # observed crossing keeps the existing definite deadline
        # cause before the guarded entry.
        raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
    registered = osa.register_answer_citations_guarded_at_end(
        address_owner, handoff.answer.answer, handoff.pack,
        request_identity, admission, bound_operation,
        bound_record, citation_ids, end)
    if type(registered) is not osa.SourceAddressRegistration:
        # The bounded finite refusal mappings of the guarded
        # entry: the definite crossing of the original end keeps
        # the existing definite deadline cause, and the other
        # bounded refusals use the existing safe generic route
        # failure, with prior addresses intact and every
        # prospective new entry absent.
        if (type(registered) is osa.SourceAddressRefused
                and type(registered.reason) is str
                and registered.reason == osa.REASON_END):
            raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
        raise pra.OnlineRouteRefused(_GENERIC_ROUTE)
    # The final successful return is free of new fallible
    # construction.
    return result


def _execute_owned_answer_owner(
    store_pair, original_root, derived_root,
    admission, bound_route, bound_request, bound_operation,
    bound_record, request_identity, bound_end, store_root,
    encoder, *, composition, expected_snapshot_id,
    expected_generation, owners, grants, restrictions,
    template_id, policy, policy_observation, count, budget,
    count_sequence, generator, output_reserve,
    deadline_seconds, support_plan, annotation_owner, store_custody=None,
):
    """The static private owned mode of the shared answer tail:
    the exact caller-held existing store pair under the operation's
    original end is acquired after the readiness, slot and binding
    checks and feeds its exact handle objects to the one
    store-dependent answer owner call, with the pair closed derived
    then original after the real pin and the retained answer-owner
    observation and before any strict staging or address work,
    while the original slot stays held.

    The pair is the operation's exact nominal form: a foreign or
    already claimed explicit pair shape, a non-finite recorded end or
    a mismatched original end refuses with the existing safe generic
    route failure before any owned open. The custody form reserves and
    attaches one fresh pair before the first typed open. Its settlement
    confirmation belongs to that reservation even if a later retry
    detaches the same pair. The one acquisition runs
    under the same alias-clearing boundary as the owned work: it
    keeps the pair's own fixed content-free refusal and its
    existing partial rollback, with the caller-held known-open
    state retained for the supported later retry: the consumer
    release belongs only after the successful acquisition, so a
    failed acquisition keeps exactly the pair's own lower rollback
    attempt with the same pending handle attached for the explicit
    caller retry, and a bounded acquisition interruption leaves
    the original interruption identity while clearing this
    helper's owning aliases.  The
    captured live binding is re-verified across the
    acquisition-to-owner cut, and a drifted binding refuses with
    the existing safe generic route failure after the pair
    cleanup.  After the owner returns or interrupts, every held
    close is attempted independently in reverse order, even across
    a non-Exception interruption: an earlier non-Exception
    interruption stays primary by identity, otherwise the first
    cleanup interruption propagates by identity even if the
    original end has crossed, and an ordinary pending-close fault
    keeps the existing safe generic route failure and the
    caller-owned pending state. A clean handoff passes both closes and
    settlement before it can return. The success path retains its strict
    post-release clock check. The shared route tail checks the captured
    bindings and original end together for attributable query refusals.
    These cuts occur before strict staging or registry work. The
    retained owning local references are cleared from this frame
    on every exit, so no escaping interruption traceback frame
    retains them.
    """
    primary = None
    cleanup_fault = None
    handoff = None
    acquired = reserved = False
    confirmed = True
    try:
        if store_custody is not None:
            store_custody.reserve()
            reserved = True
            store_pair = ess.ExistingStorePair(bound_end)
            store_custody.attach(store_pair)
        elif (type(store_pair) is not ess.ExistingStorePair
                or store_pair._claimed
                or type(store_pair.end) is not float
                or not math.isfinite(store_pair.end)
                or store_pair.end != bound_end):
            raise pra.OnlineRouteRefused(_GENERIC_ROUTE)
        # The single acquisition onto the exact caller-held pair
        # under the same original end, with the pair's own partial
        # rollback: its fixed content-free refusal keeps the
        # caller-held known-open state for the supported later
        # retry and the existing safe generic route failure, with
        # no answer work, and a bounded acquisition interruption
        # keeps its identity across the alias-clearing cleanup
        # below.
        try:
            store_pair.acquire(original_root, derived_root)
        except ess.StorePairError:
            raise pra.OnlineRouteRefused(_GENERIC_ROUTE) from None
        acquired = True
        # The captured live binding re-verified across the
        # acquisition-to-owner cut: a drifted binding keeps the
        # existing safe generic route failure, with the pair
        # cleanup below.
        if not sots._live_binding_held(
                admission, bound_route, bound_request,
                bound_operation, bound_record, request_identity,
                bound_end):
            raise pra.OnlineRouteRefused(_GENERIC_ROUTE)
        # The one store-dependent answer owner call over the exact
        # pair handle objects under the same original end: the real
        # pin, the ranked originals and the guarded support all
        # consume these exact handle objects, and the pin is closed
        # by its own owner before this call returns.
        handoff = pao._execute_admitted_online_answer_owner(
            admission,
            store_pair.original,
            store_pair.derived,
            store_root,
            encoder,
            composition=composition,
            expected_snapshot_id=expected_snapshot_id,
            expected_generation=expected_generation,
            owners=owners,
            grants=grants,
            restrictions=restrictions,
            template_id=template_id,
            policy=policy,
            policy_observation=policy_observation,
            count=count,
            budget=budget,
            count_sequence=count_sequence,
            generator=generator,
            output_reserve=output_reserve,
            deadline_seconds=deadline_seconds,
            support_plan=support_plan,
            annotation_owner=annotation_owner,
        )
    except BaseException as exc:
        primary = exc
        raise
    finally:
        # The consumer release belongs only after the successful
        # acquisition, closing the caller-held pair derived then
        # original after the real pin and the retained
        # answer-owner observation while the original slot is
        # still held: the pair already owns the partial rollback
        # for the failed-acquisition state, so no second lower
        # rollback attempt runs here, and every held close is
        # attempted independently in reverse order, even across a
        # non-Exception interruption, with the pair's fixed
        # content-free refusal for an ordinary pending close and
        # the first actual interruption keeping its identity.
        if acquired:
            try:
                store_pair.release()
            except BaseException as exc:
                cleanup_fault = exc
        if reserved:
            try:
                confirmed = store_custody.settle()
            except BaseException as exc:
                cleanup_fault = ess._first_fault(cleanup_fault, exc)
        # The newly retained owning local references are cleared
        # from this frame on every exit, so no escaping
        # interruption traceback frame retains them; the clean
        # success handoff stays for the return, and the original
        # end stays for the strict post-release clock read.
        store_pair = None
        store_custody = None
        original_root = None
        derived_root = None
        admission = None
        bound_route = None
        bound_request = None
        bound_operation = None
        bound_record = None
        request_identity = None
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
        # The cleanup precedence: an earlier non-Exception
        # interruption stays primary by identity, and otherwise
        # the first cleanup interruption propagates by identity
        # even if the original end has crossed.
        if (cleanup_fault is not None
                and not isinstance(cleanup_fault, Exception)
                and (primary is None
                     or isinstance(primary, Exception))):
            raise cleanup_fault
    # The ordinary pending-close fault keeps the existing safe
    # generic route failure and the caller-owned pending state,
    # with no staging or address work.
    if cleanup_fault is not None or confirmed is not True:
        raise pra.OnlineRouteRefused(_GENERIC_ROUTE)
    # The shared tail checks an attributable query refusal's binding and
    # original end together after cleanup. Other handoffs retain this
    # post-release deadline check before staging or registry work.
    if (type(handoff) not in (pao._AnswerRerankWorkerUnavailable, pao._AnswerScopeUnavailable)
            and not time.monotonic() < bound_end):
        raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
    return handoff


def _release_admitted_online_answer(
    admission, request_identity, bound_end,
    originals, derived, store_root, encoder,
    composition, expected_snapshot_id, expected_generation,
    owners, grants, restrictions, template_id, policy,
    policy_observation, count, budget, count_sequence,
    generator, output_reserve, deadline_seconds,
    support_plan, annotation_owner, address_owner, byte_ceiling,
    store_pair=None, original_root=None, derived_root=None, store_custody=None,
):
    """The shared processing tail of both answer route entries
    after the admitted envelope is bound: the exact admitted
    typed answer request, route, operation and policy record are
    captured before the owned answer, the normal owned answer over
    the admitted envelope, the one existing strict answer staging
    under the trusted response byte ceiling and the guarded
    release - the answered result over the exact ordered
    associations proposed from the staged response through the
    nominal guarded registry entry, or the distinct successful
    no-answer shape released with no new addresses - bound to the
    exact bound input captured at entry, the only work of either
    entry after its own admission: no second application
    admission, no additional policy capture and no extra result
    stage.  The one admitted resource form is decided before
    either owner work: exactly the complete borrowed stores
    with no owned form or role roots, or the complete owned pair or
    initialized custody holder with its two approved role roots and
    empty borrowed handles. Every mixed or partial form is the existing safe
    generic route refusal before the borrowed owner entry or the
    owned pair acquisition.  An ambiguous staging refusal, a
    staged association that differs from the approved one, the
    definite observed
    expiry of the original end, the established typed provider
    failure, or any other ordinary failure of the owned answer or
    of the release maps to its fixed content-free wire value
    through the already established refusal mapper: the existing
    attributable route refusals keep their exact causes, the
    definite observed expiry keeps the existing 504, the
    established typed provider failure keeps its fixed 502, exact current
    query scope unavailability yields its fixed 503, and an
    ambiguous policy, owner, staging or registry refusal uses the
    existing safe generic route failure without inferring an
    authentication, scope or backend cause.  The bound envelope
    fields captured here and every supplied input are cleared from
    this frame on all exits, and a non-Exception BaseException
    propagates by identity, preserving interruption and cleanup
    semantics."""
    result = None
    refusal = None
    handoff = None
    staged = None
    bound_request = None
    bound_operation = None
    bound_record = None
    bound_route = None
    try:
        borrowed_form = (store_pair is None and store_custody is None
                         and original_root is None and derived_root is None
                         and originals is not None and derived is not None)
        explicit_pair = (store_pair is not None and store_custody is None
                         and original_root is not None and derived_root is not None)
        custody_form = (store_pair is None
                        and type(store_custody) is ess.AnswerStoreCustody
                        and store_custody._initialized()
                        and all(_root_path_ok(root) for root in
                                (original_root, derived_root, store_root)))
        owned_form = originals is None and derived is None and (explicit_pair or custody_form)
        if not (owned_form or borrowed_form):
            raise pra.OnlineRouteRefused(_GENERIC_ROUTE)
        # The exact admitted typed answer request, route,
        # operation and policy record captured before the owned
        # answer: the live envelope must still bind them
        # immediately before and after every release
        # observation.
        bound_request = admission.request
        bound_operation = admission.operation
        bound_record = admission.operation.admission
        bound_route = admission.route
        # The normal owned answer over the admitted envelope: no
        # second application admission, no additional policy
        # capture and no extra result stage after the accepted
        # handoff.  The static private owned mode acquires the
        # exact caller-held pair under the same original end and
        # feeds its exact handle objects to this one store-
        # dependent owner call, with the pair closed derived then
        # original before any staging or address work; the
        # borrowed stores pass through on their own admitted form.
        if borrowed_form:
            handoff = pao._execute_admitted_online_answer_owner(
                admission,
                originals,
                derived,
                store_root,
                encoder,
                composition=composition,
                expected_snapshot_id=expected_snapshot_id,
                expected_generation=expected_generation,
                owners=owners,
                grants=grants,
                restrictions=restrictions,
                template_id=template_id,
                policy=policy,
                policy_observation=policy_observation,
                count=count,
                budget=budget,
                count_sequence=count_sequence,
                generator=generator,
                output_reserve=output_reserve,
                deadline_seconds=deadline_seconds,
                support_plan=support_plan,
                annotation_owner=annotation_owner,
            )
        else:
            handoff = _execute_owned_answer_owner(
                store_pair, original_root, derived_root,
                admission, bound_route, bound_request,
                bound_operation, bound_record, request_identity,
                bound_end, store_root, encoder,
                composition=composition,
                expected_snapshot_id=expected_snapshot_id,
                expected_generation=expected_generation,
                owners=owners,
                grants=grants,
                restrictions=restrictions,
                template_id=template_id,
                policy=policy,
                policy_observation=policy_observation,
                count=count,
                budget=budget,
                count_sequence=count_sequence,
                generator=generator,
                output_reserve=output_reserve,
                deadline_seconds=deadline_seconds,
                support_plan=support_plan,
                annotation_owner=annotation_owner,
                store_custody=store_custody,
            )
        if type(handoff) in (pao._AnswerRerankWorkerUnavailable, pao._AnswerScopeUnavailable):
            def binding_held():
                return (
                    type(admission.request_id) is str
                    and type(admission.end) is float
                    and type(bound_record._end) is float
                    and (type(handoff) is pao._AnswerRerankWorkerUnavailable
                         or sots._envelope_admitted(admission))
                    and sots._live_binding_held(
                        admission, bound_route, bound_request, bound_operation,
                        bound_record, request_identity, bound_end,
                    )
                )

            if not binding_held():
                raise pra.OnlineRouteRefused(_GENERIC_ROUTE)
            now = time.monotonic()
            if now >= bound_end:
                raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
            if type(handoff) is pao._AnswerRerankWorkerUnavailable:
                return prw.make_profile_unavailable_refusal(request_identity)
            # Scope unavailability describes the selected publication. Recheck
            # that publication after any owned store release, before exposing
            # the fixed refusal under the originally admitted request ID.
            remaining_ms = int((bound_end - now) * 1000)
            if (type(handoff.request_id) is not str or handoff.request_id != request_identity
                    or not 1 <= remaining_ms <= _MAX_DEADLINE_MS):
                raise pra.OnlineRouteRefused(_GENERIC_ROUTE)
            rechecked = bound_record.recheck(deadline_ms=remaining_ms) is True
            if time.monotonic() >= bound_end:
                raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
            if not rechecked or not binding_held():
                raise pra.OnlineRouteRefused(_GENERIC_ROUTE)
            return prw.make_scope_unavailable_refusal(request_identity)
        if type(handoff) is pao.AnswerOwnerHandoff:
            # Stage the complete verified response bytes through
            # the existing strict answer wire under the trusted
            # response byte ceiling.
            staged = paw.stage_answer_response_wire(
                handoff.candidate, byte_ceiling)
            if type(staged) is not paw.AnswerWireStaged:
                # An ambiguous staging refusal: the existing
                # safe generic route failure, no inferred cause
                # and no staged bytes.
                refusal = pra.OnlineRouteRefused(_GENERIC_ROUTE)
            else:
                # The proposed addresses are the exact ordered
                # associations encoded in the staged response,
                # each bound to the exact approved projection,
                # before any receipt or new address is
                # observable.
                citation_ids = _staged_answer_citation_ids(
                    staged, byte_ceiling, request_identity,
                    expected_snapshot_id, handoff)
                if citation_ids is None:
                    # A staged byte value that is not the
                    # complete answer document of the trusted
                    # ceiling carrying the matching server
                    # request identity: the existing safe
                    # generic route failure, before any receipt
                    # or new address is observable.
                    refusal = pra.OnlineRouteRefused(
                        _GENERIC_ROUTE)
                else:
                    # The answered release: the same live
                    # request and policy binding confirmed after
                    # real staging, and the nominal guarded
                    # registry entry over the exact ordered
                    # associations.
                    result = _release_answered(
                        admission, staged, citation_ids,
                        handoff, request_identity, bound_end,
                        bound_request, bound_operation,
                        bound_record, bound_route,
                        address_owner)
        elif type(handoff) is ar.InsufficientResultCandidate:
            # The distinct successful no-answer shape: staged
            # through the same strict answer wire and released
            # with no new addresses under the same original
            # policy and cutoff at the release decision.
            staged = paw.stage_answer_response_wire(
                handoff, byte_ceiling)
            if type(staged) is not paw.AnswerWireStaged:
                # An ambiguous staging refusal: the existing
                # safe generic route failure, no inferred cause
                # and no staged bytes.
                refusal = pra.OnlineRouteRefused(_GENERIC_ROUTE)
            else:
                result = _terminal_release(
                    admission, staged, byte_ceiling,
                    request_identity, bound_end, bound_request,
                    bound_operation, bound_record, bound_route,
                    expected_snapshot_id,
                    paw.STATUS_CLARIFICATION
                    if handoff.reason == ar.CLARIFICATION_LIMITATION
                    else paw.STATUS_INSUFFICIENT)
        elif type(handoff) is ar.ProviderFailureCandidate:
            # The established typed provider failure keeps its
            # fixed refusal projection, mapped only from its
            # existing bounded outcome.
            refusal = pegen.EvidenceProviderFailure(handoff.reason)
        else:
            # A projected refusal or any other ordinary owned
            # outcome: the existing safe generic route failure,
            # no inferred cause and no released partial public
            # value.
            refusal = pra.OnlineRouteRefused(_GENERIC_ROUTE)
        # Project the attributable refusal through the already
        # established shared mapper over the trusted server
        # request identity; a non-Exception BaseException has
        # already propagated by identity through the outer span.
        if refusal is not None:
            return prw.project_route_refusal(refusal, request_identity)
        return result
    finally:
        # The bound envelope fields captured here and every
        # supplied input are cleared from this frame on success
        # and on every failure, without changing the fixed
        # content-free wire values or the identity propagation of
        # a non-Exception BaseException, where this frame can
        # survive in the traceback.
        admission = None
        result = None
        refusal = None
        handoff = None
        staged = None
        bound_request = None
        bound_operation = None
        bound_record = None
        bound_route = None
        request_identity = None
        bound_end = None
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
        store_pair = None
        store_custody = None
        original_root = None
        derived_root = None


def _execute_admitted_online_answer_route(
    raw, request_id, *, route, end, reader, supplied_bytes,
    body_ceiling_bytes, max_result_count,
    supported_retrieval_modes, supported_response_languages,
    originals, derived, store_root, encoder,
    composition, expected_snapshot_id, expected_generation,
    owners, grants, restrictions, template_id, policy,
    policy_observation, count, budget, count_sequence,
    generator, output_reserve, deadline_seconds,
    support_plan, annotation_owner, address_owner, byte_ceiling,
):
    """One trusted answer request route: the existing typed
    body/operation admission and the normal owned answer, staged
    through the existing strict answer wire and committed through
    the nominal guarded registry entry for the answered case,
    releasing one transport-neutral private route result or one
    fixed content-free wire value through the already established
    refusal mapper.

    The trusted server supplies the bounded request ID, the exact
    original absolute monotonic end, the allowed body and result
    limits, the existing ready serving resources, the explicitly
    constructed bounded source address registry owner and the
    trusted response byte ceiling; the request supplies none of the
    stores, encoder, composition, pointer, generation, end, budget,
    consumer, registry owner or ceiling.  The exact factory-produced
    answer envelope binds the route's exact request ID, the
    original route, the nominal admitted answer request object,
    the selected operation and the original end through every
    phase, and the complete verified
    response is staged only after the owned answer closure.  The
    exact server request identity and the exact original end
    supplied by the trusted server are the original expected values,
    bound to the trusted caller arguments as ordered: the factory
    envelope and the exact factory-produced admission, nominal
    admitted answer request object, operation and policy record are
    checked against those exact supplied values before the owned
    answer or staging, and every release is bound to the original
    expected values.  For an answered result, the proposed
    addresses are the exact ordered associations encoded in the
    staged response, each bound to the exact approved projection,
    the same live request and policy binding is confirmed after
    real staging, and the nominal guarded registry entry commits
    the exact complete address batch under the original end with
    its final genuine authority observation after complete
    staging; for the distinct insufficient result, the
    complete distinct staged wire shape is released with no new
    addresses under the same original policy and cutoff at the
    release decision.  Every ordinary failure is one fixed
    content-free wire value: the existing attributable route
    refusals keep their exact causes, a definite observed expiry
    uses the existing 504, the established typed provider failure
    keeps its fixed 502, and an ambiguous policy, owner, staging or
    registry refusal uses the existing safe generic route failure
    without inferring an authentication, scope or backend cause; a
    non-Exception BaseException propagates by identity.  The raw
    body and every supplied input are cleared from this route owner
    frame on all exits.  The result is the transport-neutral route
    result and nothing beyond it.
    """
    result = None
    refusal = None
    request_identity = None
    bound_end = None
    try:
        try:
            admission = pra._admit_online_route_request_fixed_end(
                raw, request_id, route=route, end=end,
                reader=reader, supplied_bytes=supplied_bytes,
                body_ceiling_bytes=body_ceiling_bytes,
                max_result_count=max_result_count,
                supported_retrieval_modes=supported_retrieval_modes,
                supported_response_languages=supported_response_languages,
            )
            # The caller's trusted request ID, nominal answer
            # admission and its exact request object, bound
            # operation, policy record and its stored original end
            # are bound to the trusted caller arguments as ordered,
            # before any work: the factory envelope must carry the
            # exact supplied identity and end, and the terminal
            # releases are bound to the original expected values
            # and never a replacement.
            if (type(admission) is not pra.OnlineRouteAdmission
                    or type(admission.request)
                    is not online_request.OnlineAnswerRequest
                    or admission.route is not route
                    or admission.request_id != request_id
                    or admission.end != end
                    or admission.operation.admission._end != end):
                # The factory envelope not carrying the exact
                # supplied identity and end: the existing safe
                # generic refusal, no downstream work.
                raise pra.OnlineRouteRefused(pra._REFUSED)
            request_identity = request_id
            bound_end = end
            # The shared processing tail after the admitted
            # envelope is bound: the normal owned answer, the one
            # existing strict staging and the guarded release
            # bound to the exact bound input captured at entry.
            result = _release_admitted_online_answer(
                admission, request_identity, bound_end,
                originals, derived, store_root, encoder,
                composition, expected_snapshot_id,
                expected_generation, owners, grants,
                restrictions, template_id, policy,
                policy_observation, count, budget,
                count_sequence, generator, output_reserve,
                deadline_seconds, support_plan, annotation_owner,
                address_owner, byte_ceiling)
        except pra.OnlineRouteRefused as exc:
            # The existing attributable route refusal with its fixed
            # cause: the shared mapper projects it to its fixed wire
            # value, the definite deadline expiry keeping 504.
            refusal = exc
        except pao.OnlineAnswerOwnerError:
            # An ambiguous owner refusal: the existing safe generic
            # route failure, no inferred cause and no released
            # partial public value.
            refusal = pra.OnlineRouteRefused(_GENERIC_ROUTE)
        except Exception:
            # Any other ordinary phase failure: the existing safe
            # generic route failure, no original exception retained.
            refusal = pra.OnlineRouteRefused(_GENERIC_ROUTE)
        # Project the attributable refusal through the already
        # established shared mapper over the trusted caller's
        # request identity; a non-Exception BaseException has
        # already propagated by identity through the outer span.
        if refusal is not None:
            return prw.project_route_refusal(refusal, request_id)
        return result
    finally:
        # The raw body and every supplied input are cleared from
        # this route owner frame on success and on every failure,
        # without changing the fixed content-free wire values or the
        # identity propagation of a non-Exception BaseException,
        # where this frame can survive in the traceback.
        raw = None
        supplied_bytes = None
        reader = None
        request_identity = None
        bound_end = None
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
        body_ceiling_bytes = None
        max_result_count = None
        supported_retrieval_modes = None
        supported_response_languages = None
        byte_ceiling = None




def _execute_admitted_online_answer_route_admitted(
    route_admission, request_id, *, end,
    originals, derived, store_root, encoder,
    composition, expected_snapshot_id, expected_generation,
    owners, grants, restrictions, template_id, policy,
    policy_observation, count, budget, count_sequence,
    generator, output_reserve, deadline_seconds,
    support_plan, annotation_owner, address_owner, byte_ceiling,
    store_pair=None, original_root=None, derived_root=None, store_custody=None,
):
    """One trusted answer request route over the already admitted
    factory envelope: the matching trusted server request
    identity and the exact original absolute monotonic end are
    verified before any expensive work, the exact ANSWER route
    and the exact bound nominal typed answer request and
    operation are required before any model work, and the
    admitted envelope is preserved unchanged through the normal
    owned answer, the one existing strict answer staging and the
    guarded release, which runs the final existing policy and
    clock checks bound to the exact bound input captured at
    entry, the live envelope's exact admitted typed request,
    route, operation and policy record re-verified immediately
    before and immediately after every release observation.
    No second application admission, no additional policy
    capture and no extra result stage occur after the accepted
    handoff: the original authority observation already
    performed at handoff remains the only raw application
    admission, this entry has no raw body or supplied
    authentication input, and the ordinary owned answer, the one
    existing staging and the ordinary terminal current-policy
    observation are the only work.  A wrong or incomplete
    nominal binding - a foreign envelope type, the search route,
    a missing or foreign nominal request, operation or policy
    record, a non-primitive or mismatched trusted request
    identity or original end, or a drifted recorded policy end -
    yields the existing safe fixed refusal without model work,
    a malformed or over-ceiling end keeps the established
    generic refusal, and a definite observed expiry uses the
    existing 504.  Every
    ordinary failure is one fixed content-free wire value
    through the already established refusal mapper: the existing
    attributable route refusals keep their exact causes and
    fixed wire rows, the established typed provider failure
    keeps its fixed 502, and an ambiguous owner, staging or
    registry refusal uses the existing safe generic route
    failure without inferring an authentication, scope or
    backend cause.  The exact route/request/operation/record
    identity keeps the same meaning through release.  The
    supplied admission and every trusted input are cleared from
    this route owner frame on all exits, and a non-Exception
    BaseException propagates by identity, preserving
    interruption and cleanup semantics.  The deliverable is the
    same transport-neutral route result: no public listener,
    installed service activity or operational qualification is
    added.
    """
    result = None
    refusal = None
    request_identity = None
    bound_end = None
    try:
        try:
            admission = route_admission
            # The exact bound nominal envelope before any
            # expensive work: the existing safe fixed refusal for
            # a wrong or incomplete nominal binding, with no
            # model work.
            if type(admission) is not pra.OnlineRouteAdmission:
                raise pra.OnlineRouteRefused(pra._REFUSED)
            # The trusted server request identity under the
            # existing bounded ID shape, verified before the
            # match against the bound value.
            if (type(request_id) is not str
                    or not 1 <= len(request_id) <= cr.MAX_REQUEST_ID):
                raise pra.OnlineRouteRefused("request-id")
            encodable = True
            try:
                request_id.encode("utf-8", "strict")
            except UnicodeEncodeError:
                encodable = False
            if not encodable:
                # Emitted after the handler exits: no original
                # exception is retained.
                raise pra.OnlineRouteRefused("request-id")
            # The trusted exact finite float end and the remaining
            # whole-request ceiling, verified before any work: a
            # malformed or over-ceiling end keeps the established
            # generic refusal, and a definite observed expiry
            # keeps the existing 504.
            if type(end) is not float or not math.isfinite(end):
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if end - time.monotonic() > _MAX_DEADLINE_MS / 1000.0:
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if end - time.monotonic() <= 0.0:
                # A definite observed expiry before any work.
                raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)
            # The trusted answer route only: the search route is
            # outside this scope, and a missing nominal route
            # keeps the existing safe fixed refusal.
            if (getattr(admission, "route", None)
                    is not pra.OnlineRoute.ANSWER):
                raise pra.OnlineRouteRefused(pra._REFUSED)
            # The exact nominal typed answer request and
            # operation before success: a missing or foreign
            # request or operation keeps the existing safe fixed
            # refusal.
            if (type(getattr(admission, "request", None))
                    is not online_request.OnlineAnswerRequest):
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if (type(getattr(admission, "operation", None))
                    is not pooa.OnlineOperationAdmission):
                raise pra.OnlineRouteRefused(pra._REFUSED)
            # The nominal policy record checked before observing
            # its fields: a foreign recorded policy keeps the
            # existing safe fixed refusal.
            if (type(admission.operation.admission)
                    is not ppr.PolicyRequestAdmission):
                raise pra.OnlineRouteRefused(pra._REFUSED)
            # The matching request identity and original end,
            # verified before any expensive work: the exact
            # trusted identity and end primitives are required
            # before their comparisons, the bound envelope's
            # identity and end and the recorded policy end carry
            # the exact supplied values, and the release is bound
            # to the original expected values and never a
            # replacement.
            if type(admission.request_id) is not str:
                # The exact trusted identity primitive before
                # any comparison: a non-primitive identity keeps
                # the existing safe fixed refusal.
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if admission.request_id != request_id:
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if type(admission.end) is not float:
                # The exact trusted end primitive before any
                # comparison: a non-primitive end keeps the
                # existing safe fixed refusal.
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if admission.end != end:
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if type(admission.operation.admission._end) is not float:
                raise pra.OnlineRouteRefused(pra._REFUSED)
            if admission.operation.admission._end != end:
                # A drifted recorded policy end: the existing
                # safe fixed refusal, no downstream work.
                raise pra.OnlineRouteRefused(pra._REFUSED)
            request_identity = request_id
            bound_end = end
            # The shared processing tail after the admitted
            # envelope is bound: the normal owned answer over the
            # already admitted envelope, the one existing strict
            # staging and the guarded release bound to the exact
            # bound input captured at entry - no second
            # application admission, no additional policy capture
            # and no extra result stage after the accepted
            # handoff.
            result = _release_admitted_online_answer(
                admission, request_identity, bound_end,
                originals, derived, store_root, encoder,
                composition, expected_snapshot_id,
                expected_generation, owners, grants,
                restrictions, template_id, policy,
                policy_observation, count, budget,
                count_sequence, generator, output_reserve,
                deadline_seconds, support_plan, annotation_owner,
                address_owner, byte_ceiling,
                store_pair, original_root, derived_root, store_custody)
        except pra.OnlineRouteRefused as exc:
            # The existing attributable route refusal with its
            # fixed cause: the shared mapper projects it to its
            # fixed wire value, the definite deadline expiry
            # keeping 504.
            refusal = exc
        except pao.OnlineAnswerOwnerError:
            # An ambiguous owner refusal: the existing safe
            # generic route failure, no inferred cause and no
            # released partial public value.
            refusal = pra.OnlineRouteRefused(_GENERIC_ROUTE)
        except Exception:
            # Any other ordinary phase failure: the existing safe
            # generic route failure, no original exception
            # retained.
            refusal = pra.OnlineRouteRefused(_GENERIC_ROUTE)
        # Project the attributable refusal through the already
        # established shared mapper over the trusted caller's
        # request identity; a non-Exception BaseException has
        # already propagated by identity through the outer span.
        if refusal is not None:
            return prw.project_route_refusal(refusal, request_id)
        return result
    finally:
        # The supplied admission and every trusted input are
        # cleared from this route owner frame on success and on
        # every failure, without changing the fixed content-free
        # wire values or the identity propagation of a
        # non-Exception BaseException, where this frame can
        # survive in the traceback.
        route_admission = None
        admission = None
        request_identity = None
        bound_end = None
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
        store_pair = None
        store_custody = None
        original_root = None
        derived_root = None
