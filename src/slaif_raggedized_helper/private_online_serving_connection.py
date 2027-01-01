"""Private bounded per-connection serving entry (objective 014,
PAR-014-SERVING-CONNECTION-A, extended by
PAR-014-SERVING-CURRENT-READINESS-A).

One private bounded composition of the reviewed serving layers over
the serving owner's one already accepted private connected stream
under one trusted operation end (ARCH 13.1-13.4, 15.4, 16.1-16.4
and 19.5 boundary, provenance A/I): the existing input owner reads
one request, the admitted envelope selects one already reviewed
status, search, answer, revision or retained-span owner, the
existing status stage remains the output of the status owner,
the search arm forwards this entry's existing trusted serving
observations to the owned search owner, whose pre-slot readiness
decision over the admitted input's own retained policy
publication epoch, the trusted expected search snapshot identity
and the separately trusted serving observations decides the
combined readiness before any slot or query work, keeping the
exact fixed unavailable application response on the refused or
unavailable readiness, the answer arm decides the combined
readiness over the admitted input's own retained policy
publication epoch and the separately trusted serving observations
before any slot, query or model work, keeping the exact fixed
unavailable application response on the refused or unavailable
readiness, the common response stage frames
the existing content outcomes and finite refusals, the existing
delivery owner writes the one
response, and the connection owner accounts for the complete,
incomplete or withheld outcome and closes the accepted stream once
across every exit.  The enclosing listener and the operator
resource selection are separate scopes: no listener is started, no
second HTTP parser is introduced, no caller destination is
accepted and no live service is configured in this slice.

The trusted serving caller supplies the already accepted private
connected stream, the trusted operation end, the server request
identity, the selected bounded stage configuration and every
route dependency: the reviewed serving operation slots for the
search and answer owners, the trusted existing search and answer
resources, the trusted retained-span and revision dependencies and
the existing status observations; the readiness policy input is
this entry's own trusted reader slot, handed off to the reviewed
status route for every admitted status request - the exact trusted
policy capture reader observed once per readiness operation by the
reviewed current policy observation owner under the same admitted
original end, and an absent or invalid reader keeping the route's
fixed unavailable handling with the policy input absent - while the
status route's direct projection interface of the exact trusted
policy observation is retained for the trusted direct caller.  The
connection owner dispatches
only by the fixed route enum the admitted envelope carries, with
the original request identity and the same caller-owned end
throughout, including on exceptions; it acquires no operation
slot, replaces no admission and restarts no delivery.  The known
image route can release a server-selected original citation page through
the reviewed page reader. Without caller-held page records it keeps the
fixed unavailable response with zero page work.

The entry returns the one bounded redacted account: the complete
delivery of the one response, the finite incomplete delivery that
establishes a close-only connection without restarting the
accepted prefix, or the withheld response where the stage or the
delivery released no usable bytes.  Every ordinary failure is one
fixed content-free account: the existing typed refusals of the
input and route owners are projected by the already established
shared projection and delivered as their finite rows, and a
non-Exception interruption propagates by identity after the
accepted stream is closed exactly once.  The complete result
stays content-free at this private boundary: no request text,
supplied byte, policy material, identity detail, owner diagnostic
or transport state leaves the account.  All synthetic and
offline; the focused integration witnesses are the only execution.
Baseline NOT_RUN.  DHA NONE.

Safety structure:

1. the accepted stream is admitted as the exact connected socket
   type before any work, so the owned single close never touches a
   foreign object, and the trusted end primitive and the bounded
   request identity are admitted before any work with the fixed
   setup accounts;
2. the existing input owner reads one request under the one
   caller-owned end and never closes the stream, and the admitted
   envelope's fixed route enum is the only dispatch source, with
   the exact nominal handoff re-admitted before any comparison;
3. the status route already returns the existing stage type and is
   delivered without another stage call, and this entry's own
   trusted reader slot is handed off to the status route as the
   readiness policy input for every admitted status request - the
   exact trusted policy capture reader observed once per readiness
   operation by the reviewed current policy observation owner under
   the same admitted original end, and an absent or invalid reader
   keeping the route's fixed unavailable handling with the policy
   input absent - the answer arm first invokes the existing bound
   answer handoff admission as the authoritative accepted handoff
   check - its returned route admission already binds the exact
   admitted envelope, the consumed prefix count and the retained
   bytes beyond it, the typed answer request and the retained
   policy record's fixed end - then keeps the connected server's
   request identity and original end comparison and the minimal
   exact nominal epoch checks before its publication epoch is
   read, the inconsistent accepted handoff - including the
   changed consumed prefix count and the unobserved member -
   keeping the existing fixed input-phase refusal with no
   retained exception context, and decides the combined readiness
   over the admitted input's own retained policy publication
   epoch, the separately trusted serving observations, the exact
   expected answer snapshot identity and the selected mode, the
   exact nominal readiness result type checked before any status
   observation and the exact built-in string equal in value to
   the reviewed ready constant required before release, the
   refused or unavailable readiness - the well-formed unavailable
   projection, the missing or malformed trusted readiness, the
   partially initialized trusted observation, the incomplete
   nominal readiness result and the foreign readiness-shaped
   result with its property unobserved - keeping the exact fixed
   unavailable application response with zero slot, query or
   model work, and the definite crossing of the same original end
   after the readiness evaluation is fully complete keeping the
   existing definite deadline account - the
   search arm forwards this entry's existing trusted serving
   observations to the owned search owner, whose pre-slot
   readiness decision over the admitted input's own retained
   policy publication epoch, the trusted expected search snapshot
   identity and the separately trusted serving observations keeps
   the exact fixed unavailable application response with zero
   slot or query work on the refused or unavailable readiness -
   the well-formed unavailable projection, the missing or
   malformed trusted readiness, the partially initialized trusted
   observation, the mode outside the ordinary online mode and the
   incomplete nominal readiness result - and the definite
   crossing of the same original end after the readiness
   evaluation keeps the existing definite deadline account - the
   other route arms pass their existing transport-neutral result or
   typed refusal to the common response stage with the same request
   identity and end, and the image arm stages the existing finite
   ready-for-delivery row when no approved page can be staged;
4. every ordinary refusal - the typed input and route refusals of
   any phase and the generic route failure of an ordinary phase
   fault - is staged through the common response stage and
   delivered as its fixed content-free row, while a non-Exception
   interruption propagates by identity;
5. the same caller-owned end feeds the input, the stage and the
   delivery, including on exceptions, and the existing delivery
   semantics own the bounded transfer: one response, no restart of
   an accepted prefix, no second transfer after a fault;
6. the connection owner closes the accepted stream exactly once
   across every exit - terminal success, refusal, ordinary
   failure and interruption - with one owned close attempt and no
   transport fault replacing the account.
"""
from __future__ import annotations

import math
from contextlib import nullcontext
import socket
import time
from dataclasses import dataclass

from . import private_dispatch_peer as pdp
from . import private_online_http_envelope as hpe
from . import private_online_http_response as phr
from . import private_online_http_response_delivery as phrd
from . import private_online_page_read as popr
from . import private_online_refusal_wire as prw
from . import private_online_revision_binding as prv
from . import private_online_route_admission as pra
from . import private_online_serving_annotation_authority as psaa
from . import private_online_serving_answer as psoa
from . import private_online_serving_current_recheck as pscr
from . import private_online_serving_input as psin
from . import private_online_serving_response as psrv
from . import private_online_serving_revision as psor
from . import private_online_serving_search as pssr
from . import private_online_serving_source_span as pssp
from . import private_online_serving_status as pss
from . import private_online_serving_status_route as psst
from . import private_online_serving_stores as oss
from . import private_policy_capture as ppc
from . import policy_selection as psl
from .config import ServingStoreRootsConfig
from .private_online_serving_pages import ServingPages
from .private_online_serving_plan import ServingPlanReference
from .provenance_records import Restrictions, Scope
from .source_admission import OriginalStore, Revision
from .source_evidence import _json

__all__ = (
    "CONNECTION_OUTCOME_KINDS",
    "CONNECTION_REASONS",
    "CONNECTION_SETUP_REASONS",
    "KIND_COMPLETE",
    "KIND_INCOMPLETE",
    "KIND_WITHHELD",
    "OnlineServingConnectionOutcome",
    "serve_online_serving_connection",
)

# The bounded account vocabulary of the one response per accepted
# stream: the complete delivery, the finite incomplete delivery
# that establishes a close-only connection, and the withheld
# response where no usable bytes were staged or written.
KIND_COMPLETE = "complete"
KIND_INCOMPLETE = "incomplete"
KIND_WITHHELD = "withheld"
CONNECTION_OUTCOME_KINDS = (
    KIND_COMPLETE,
    KIND_INCOMPLETE,
    KIND_WITHHELD,
)

# The entry's own fixed content-free setup causes: the accepted
# stream type, the trusted end primitive and the bounded request
# identity, each refused before any work with no field, no prefix
# and no usable value.
REASON_STREAM = "connection stream refused"
REASON_END = "connection end refused"
REASON_REQUEST_ID = "connection request identity refused"
CONNECTION_SETUP_REASONS = (
    REASON_STREAM,
    REASON_END,
    REASON_REQUEST_ID,
)

# The fixed bounded outcome cause: one owning phase released a
# result whose cause this entry cannot attribute to one of the
# exact existing phase vocabularies, so the account keeps the
# phase's boundedness with no field, no value and no owner
# diagnostic.
REASON_OUTCOME = "connection outcome refused"

# The fixed content-free causes the account may carry: the entry's
# setup and bounded outcome causes plus the exact existing serving
# route response, stage and delivery cause vocabularies, nothing
# else.
CONNECTION_REASONS = (
    (REASON_OUTCOME,)
    + CONNECTION_SETUP_REASONS
    + psrv.SERVING_ROUTE_RESPONSE_REASONS
    + phrd.DELIVERY_INCOMPLETE_REASONS
    + phrd.DELIVERY_REFUSAL_REASONS
)

# The existing finite ready-for-delivery row of the non-disclosing
# unavailable result: the one private-resource unavailable 404 the
# established wire vocabulary admits, field-free.
_IMAGE_ROW = (404, "source-unavailable", "resource unavailable")


@dataclass(frozen=True, slots=True, repr=False)
class OnlineServingConnectionOutcome:
    """Bounded redacted account of the one response per accepted
    stream: the fixed complete, incomplete or withheld class and,
    on the two non-complete classes, the one fixed content-free
    cause the owning phase released.  No request text, supplied
    byte, identity detail, owner diagnostic or transport state is
    ever rendered or retained."""

    kind: str
    reason: str | None

    def __post_init__(self):
        if type(self.kind) is not str \
                or self.kind not in CONNECTION_OUTCOME_KINDS:
            raise ValueError("serving connection outcome")
        if self.kind == KIND_COMPLETE:
            if self.reason is not None:
                raise ValueError("serving connection outcome")
        elif type(self.reason) is not str \
                or self.reason not in CONNECTION_REASONS:
            raise ValueError("serving connection outcome")

    def __repr__(self) -> str:
        return "OnlineServingConnectionOutcome(<redacted>)"


def _complete():
    return OnlineServingConnectionOutcome(KIND_COMPLETE, None)


def _incomplete(reason):
    return OnlineServingConnectionOutcome(KIND_INCOMPLETE, reason)


def _withheld(reason):
    return OnlineServingConnectionOutcome(KIND_WITHHELD, reason)


def _phase_reason(phase):
    # The one fixed cause the account may carry: the owning
    # phase's own fixed cause when the exact owned failure type
    # released a cause in the account's exact cause vocabulary,
    # the fixed bounded outcome cause for every other value.  The
    # owned types are admitted before any reason field is read, so
    # no foreign attribute is ever observed and no foreign reason
    # field is ever rendered or retained.
    if type(phase) is not phr.HTTPResponseStagingRefused \
            and type(phase) is not phrd.HTTPResponseDeliveryIncomplete \
            and type(phase) is not phrd.HTTPResponseDeliveryRefused:
        return REASON_OUTCOME
    reason = getattr(phase, "reason", None)
    if type(reason) is str and reason in CONNECTION_REASONS:
        return reason
    return REASON_OUTCOME


def _admit_setup(end, request_id):
    # The trusted end primitive and the bounded request identity,
    # admitted before any work: the exact finite float end and the
    # same bounded strict UTF-8 identity the refusal wire admits,
    # each with its one fixed content-free setup cause.
    if type(end) is not float or not math.isfinite(end):
        return REASON_END
    if not prw._admit_request_id(request_id):
        return REASON_REQUEST_ID
    return None


def _answer_readiness_gate(handoff, request_id, end, expected_snapshot_id,
                           selection, snapshot, gateway, profile, fallback):
    # The combined readiness decision of the answer arm before any
    # slot, query or model work.  The existing bound answer
    # handoff admission is invoked as the authoritative accepted
    # handoff check: its returned route admission already binds
    # the exact admitted envelope, the consumed prefix count and
    # the retained bytes beyond it, the typed answer request and
    # the retained policy record's fixed original end - zero
    # policy capture at this boundary.  Over it, the connected
    # server's request identity and original end are compared and
    # the minimal exact nominal epoch checks apply, the retained
    # policy selection's exact type and the exact nominal
    # selected-publication generation shape the reviewed selection
    # owner admits, before the publication epoch is read.  The
    # inconsistent accepted handoff - including the changed
    # consumed prefix count and the unobserved member - keeps the
    # existing fixed input-phase refusal with no retained
    # exception context.  The separately trusted serving
    # observations are projected through the existing readiness
    # projection over the retained epoch, the exact expected
    # answer snapshot identity must agree with the selected
    # readiness snapshot, and the selected mode must allow
    # ordinary online answers.  The exact nominal readiness
    # result type is checked before any status observation - a
    # foreign readiness-shaped result keeps the fixed unavailable
    # response without a property read - and the exact built-in
    # string equal in value to the reviewed ready constant is
    # required before release.  The refused or unavailable
    # readiness - the well-formed unavailable projection, the
    # missing or malformed trusted readiness, the partially
    # initialized trusted observation, the incomplete nominal
    # readiness result and the definite crossing of the same
    # original end after the readiness evaluation is fully
    # complete - keeps the fixed unavailable application
    # response, with no cause, context or diagnostic escaping the
    # gate.
    fault = False
    try:
        # The authoritative accepted handoff check: the existing
        # bound answer handoff admission, field for field.
        admission = psoa._bind_answer_handoff(handoff)
        if type(admission.request_id) is not str \
                or admission.request_id != request_id:
            raise psin.ServingInputRefused(psin._REFUSED)
        if type(admission.end) is not float \
                or not math.isfinite(admission.end) \
                or admission.end != end:
            raise psin.ServingInputRefused(psin._REFUSED)
        operation = getattr(admission, "operation", None)
        record = getattr(operation, "admission", None)
        selection_record = getattr(record, "selection", None)
        if type(selection_record) is not psl.PolicySelection:
            raise psin.ServingInputRefused(psin._REFUSED)
    except AttributeError:
        # An unobserved accepted-handoff member keeps the
        # existing application input refusal.
        fault = True
    if fault:
        # The one fixed generic cause of the owning input phase,
        # raised with no retained exception context.
        raise psin.ServingInputRefused(psin._REFUSED)
    generation = getattr(selection_record, "generation", None)
    # The exact nominal selected-publication generation shape the
    # reviewed selection owner admits.
    if type(generation) is not int or generation < 1:
        return True
    try:
        if type(selection) is not pss.ServingStatusSelection:
            return True
        if type(selection.serving_mode) is not str \
                or selection.serving_mode not in pss.ANSWER_SERVING_MODES:
            return True
        if type(expected_snapshot_id) is not str \
                or expected_snapshot_id != selection.snapshot_id:
            return True
        outcome = pss.project_readiness(
            selection, snapshot=snapshot,
            policy=pss.PolicyObservation(generation, True),
            gateway=gateway, profile=profile, fallback=fallback)
        # The exact nominal readiness result before any member is
        # observed: a foreign readiness-shaped result keeps the
        # fixed unavailable response without a property read.
        if type(outcome) is not pss.ReadinessOutcome:
            return True
        status = outcome.status
    except Exception:
        # A missing or malformed trusted readiness observation, a
        # partially initialized trusted observation, or an
        # incomplete projection: the fixed unavailable
        # application response, no observation detail.
        return True
    if type(status) is not str or status != pss.READINESS_READY:
        # The exact built-in string equal in value to the
        # reviewed ready constant, validated before release.
        return True
    # The same original end, checked immediately before dispatch,
    # after the readiness evaluation is fully complete.
    if time.monotonic() >= end:
        return True
    return False


def _matching_store_roots(roots, store_root):
    """Select the nominal role block bound to the trusted publication root."""
    try:
        if type(roots) is not ServingStoreRootsConfig or type(store_root) is not str:
            return None
        snapshot_root = getattr(roots, "snapshots", None)
        if type(snapshot_root) is not str or snapshot_root != store_root:
            return None
        return roots
    finally:
        roots = None


def _checked_plan_is_current(policy_observation, policy, store_root,
                             expected_snapshot_id, expected_generation, composition, end):
    if type(policy_observation) is not psaa._BoundAnnotationPolicyObservation:
        return True
    try:
        references = policy_observation._current_references
        if references is None:
            return True
        if type(references) is not tuple or len(references) != 2:
            return False
        gateway, rerank = references
        if type(gateway) is not ServingPlanReference or type(rerank) is not ServingPlanReference:
            return False
        pins = pscr.ServingCurrentPins(gateway.path, gateway.sha256, rerank.path, rerank.sha256)
        return pscr.recheck_serving_current(
            pins, policy_observation=policy_observation, policy=policy,
            store_root=store_root, expected_snapshot_id=expected_snapshot_id,
            expected_generation=expected_generation, composition=composition, end=end,
        ) is True
    except Exception:
        return False


def _stage_image(handoff, end, *, page_records, revision_bindings, reader,
                 originals, store_roots, store_root, restrictions, byte_ceiling, body_cap_bytes):
    """Stage only the approved page of the held original under the request end."""
    record = binding = png = page_options = None
    try:
        if (
            type(revision_bindings) is not dict
            or type(reader) is not ppc.PolicyCaptureReader
            or (restrictions is not None and type(restrictions) is not Restrictions)
            or type(byte_ceiling) is not int
            or byte_ceiling < 1
            or type(body_cap_bytes) is not int
            or body_cap_bytes < 1
            or type(handoff.supplied_form) is not bytes
            or time.monotonic() >= end
        ):
            return None
        image_id = handoff.envelope.image_id
        if type(image_id) is not str:
            return None
        page_options = {}
        if type(page_records) is ServingPages and originals is None:
            roots = _matching_store_roots(store_roots, store_root)
            if roots is None:
                return None
            record = page_records.inventory.lookup(image_id)
            page_options = dict(
                original_root=roots.originals, page_store_custody=page_records.custody,
            )
        elif type(page_records) is dict and type(originals) is OriginalStore:
            record = page_records.get(image_id)
        else:
            return None
        if type(record) is not popr.OriginalPageReadRecord or type(record.revision) is not Revision:
            return None
        binding = revision_bindings.get(record.revision.revision_id)
        if (
            type(binding) is not prv.RevisionBinding
            or type(binding.revision) is not Revision
            or type(binding.scope) is not Scope
            or binding.revision != record.revision
            or type(record.scope_bytes) is not bytes
            or _json(binding.scope.model_dump(mode="json")) != record.scope_bytes
            or not 0 < binding.revision.source.size <= byte_ceiling
        ):
            return None
        png = popr.read_original_page(
            image_id, handoff.supplied_form, reader, restrictions=restrictions,
            end=end, originals=originals, record=record, max_bytes=body_cap_bytes,
            **page_options,
        )
        if png is not None:
            staged = phr.stage_page_png(png, end=end, body_cap_bytes=body_cap_bytes)
            if type(staged) is phr.HTTPResponseStaged and staged.kind == phr.KIND_STAGED:
                return staged
        return None
    except Exception:
        return None
    finally:
        handoff = page_records = revision_bindings = record = binding = png = page_options = None


def _dispatch(handoff, request_id, end, *, max_result_count,
              body_cap_bytes, slots, originals, derived, store_root,
              encoder, composition, expected_snapshot_id,
              expected_generation, owners, grants, restrictions,
              template_id, policy, policy_observation,
              default_result_count, count, budget, count_sequence,
              generator, output_reserve, deadline_seconds,
              support_plan, annotation_owner, address_owner,
              byte_ceiling, reader, revision_bindings, runtime,
              selection, snapshot, status_policy, gateway, profile,
              fallback, store_custody, store_roots, answer_store_custody,
              span_store_custody, page_records=None, peer=None, scan_profile=None):
    # The exact nominal handoff re-admitted before any comparison:
    # the exact accepted input handoff type, the exact admitted
    # envelope with its fixed route enum, and the same exact
    # original end the caller owns.  A foreign, incomplete or
    # changed binding keeps the existing fixed safe refusal, which
    # the enclosing entry stages and delivers.  Every arm stages
    # its owner result through the common response stage, except
    # the status arm whose existing status stage is the output of
    # the status owner, and the local handoff, envelope and result
    # references clear on every exit so no interruption frame
    # retains the accepted input handoff.
    envelope = None
    result = None
    try:
        if type(handoff) is not psin.ServingInputHandoff:
            raise pra.OnlineRouteRefused(pra._REFUSED)
        envelope = getattr(handoff, "envelope", None)
        if type(envelope) is not hpe.AdmittedHTTPEnvelope:
            raise pra.OnlineRouteRefused(pra._REFUSED)
        if type(getattr(handoff, "end", None)) is not float:
            raise pra.OnlineRouteRefused(pra._REFUSED)
        if handoff.end != end:
            raise pra.OnlineRouteRefused(pra._REFUSED)
        route = envelope.route
        if scan_profile is not None:
            from .private_visual_dispatch import VisualDispatch, _stage_visual_dispatch

            if type(scan_profile) is VisualDispatch:
                observation = (pdp._observe_peer(request_id, peer)
                               if route is hpe.HTTPRouteKind.ANSWER else nullcontext())
                with observation:
                    return _stage_visual_dispatch(
                        handoff, request_id, end, visual=scan_profile, stage_image=_stage_image,
                        native_absent=all(value is None for value in (
                            originals, derived, selection, snapshot, composition, encoder,
                            generator,
                            expected_snapshot_id, expected_generation, gateway, profile, fallback,
                            annotation_owner, address_owner, store_custody, answer_store_custody,
                            span_store_custody,
                        )),
                        slots=slots, reader=reader, store_roots=store_roots, store_root=store_root,
                        page_records=page_records, revision_bindings=revision_bindings,
                        restrictions=restrictions, byte_ceiling=byte_ceiling,
                        body_cap_bytes=body_cap_bytes,
                    )
        if (
            (route is hpe.HTTPRouteKind.READINESS
             or route is hpe.HTTPRouteKind.SEARCH
             or route is hpe.HTTPRouteKind.ANSWER)
            and selection is not None and snapshot is not None
            and not _checked_plan_is_current(
                policy_observation, policy, store_root, expected_snapshot_id,
                expected_generation, composition, end,
            )
        ):
            selection = snapshot = None
        if route is hpe.HTTPRouteKind.SEARCH:
            # The reviewed serving search operation over the
            # exact admitted envelope and the
            # operator-configured slots: the connected entry
            # forwards this entry's existing trusted serving
            # observations - the server's ordinary online
            # selection, the snapshot, gateway and profile
            # observations and the configured fallback - whose
            # pre-slot readiness decision over the admitted
            # input's own retained policy publication epoch, the
            # trusted expected search snapshot identity and the
            # separately trusted serving observations runs before
            # the slot cut, keeping the exact fixed
            # profile-unavailable application response on the
            # refused or unavailable readiness and the definite
            # crossing of the same original end after the
            # readiness evaluation keeping the existing definite
            # deadline account, each with zero slot or query
            # work; the owner releases its own slot, the
            # connection acquires no second one, and the owner's
            # existing transport-neutral result is framed by the
            # common response stage.
            result = pssr._execute_connected_serving_search_operation(
                handoff, request_id, end=end, slots=slots,
                originals=None if store_custody is not None else originals,
                derived=None if store_custody is not None else derived,
                store_root=store_root, encoder=encoder,
                composition=composition,
                expected_snapshot_id=expected_snapshot_id,
                expected_generation=expected_generation,
                owners=owners, grants=grants,
                restrictions=restrictions,
                template_id=template_id, policy=policy,
                policy_observation=psaa._bind_operation_policy_observation(
                    policy_observation, end),
                default_result_count=default_result_count,
                max_result_count=max_result_count,
                byte_ceiling=byte_ceiling,
                selection=selection, snapshot=snapshot,
                gateway=gateway, profile=profile,
                fallback=fallback,
                store_custody=store_custody,
                store_roots=(store_roots
                             if store_custody is not None or (
                                 answer_store_custody is None and span_store_custody is None
                             ) else None))
            return psrv.stage_serving_route_response(
                request_id, result, end=end,
                body_ceiling_bytes=body_cap_bytes)
        if route is hpe.HTTPRouteKind.ANSWER:
            # The reviewed serving answer operation over the exact
            # admitted envelope and the same operator-configured
            # pool: the combined readiness gate decides first -
            # the existing bound answer handoff admission invoked
            # as the authoritative accepted handoff check, whose
            # returned route admission already binds the exact
            # admitted envelope, the consumed prefix count and
            # the retained bytes beyond it, the typed answer
            # request and the retained policy record's fixed end,
            # then the connected server's request identity and
            # original end comparison and the minimal exact
            # nominal epoch checks - the inconsistent accepted
            # handoff - including the changed consumed prefix
            # count and the unobserved member - keeping the
            # existing fixed input-phase refusal with no retained
            # exception context - over the separately trusted
            # serving observations, the exact expected answer
            # snapshot identity and the selected mode; the exact
            # nominal readiness result type is checked before any
            # status observation and the exact built-in string
            # equal in value to the reviewed ready constant is
            # required before release, and the refused or
            # unavailable readiness - the well-formed unavailable
            # projection, the missing or malformed trusted
            # readiness, the partially initialized trusted
            # observation, the incomplete nominal readiness result
            # and the foreign readiness-shaped result with its
            # property unobserved - keeps the exact fixed
            # unavailable application response through the common
            # response stage, and the definite crossing of the
            # same original end after the readiness evaluation
            # keeps the existing definite deadline account, each
            # with zero slot, query or model work.
            if _answer_readiness_gate(
                    handoff, request_id, end, expected_snapshot_id,
                    selection, snapshot, gateway, profile, fallback):
                return psrv.stage_serving_route_response(
                    request_id,
                    prw.make_profile_unavailable_refusal(request_id),
                    end=end, body_ceiling_bytes=body_cap_bytes)
            if scan_profile is not None:
                from .private_scan_profile import (
                    ScanProfile,
                    stage_owned_profile_answer,
                    stage_profile_answer,
                )

                try:
                    route_matches = (
                        type(scan_profile) is ScanProfile
                        and pss.nominal_route_evidence(scan_profile.config.route).route_identity
                        == selection.route_identity
                    )
                except (AttributeError, pss.ServingStatusError):
                    route_matches = False
                if not route_matches:
                    return psrv.stage_serving_route_response(
                        request_id,
                        prw.make_profile_unavailable_refusal(request_id),
                        end=end, body_ceiling_bytes=body_cap_bytes)
                if (store_custody is None and answer_store_custody is None
                        and span_store_custody is None):
                    with pdp._observe_peer(request_id, peer):
                        return stage_profile_answer(
                            handoff, scan_profile=scan_profile, reader=reader,
                            request_id=request_id, restrictions=restrictions, end=end,
                            pool=slots, originals=originals, page_records=page_records,
                            revision_bindings=revision_bindings, byte_ceiling=byte_ceiling,
                            body_cap_bytes=body_cap_bytes,
                        )
                store_roots = _matching_store_roots(store_roots, store_root)
                if not (
                    originals is None and derived is None and store_roots is not None
                    and type(page_records) is ServingPages
                    and getattr(page_records, "inventory", None)
                    is getattr(scan_profile, "inventory", None)
                    and type(store_custody) is oss.SearchStoreCustody
                    and store_custody._initialized()
                    and type(answer_store_custody) is oss.AnswerStoreCustody
                    and answer_store_custody._initialized()
                    and type(span_store_custody) is oss.RetainedSpanStoreCustody
                    and span_store_custody._initialized()
                ):
                    raise pra.OnlineRouteRefused(pra._REFUSED)
                with pdp._observe_peer(request_id, peer):
                    return stage_owned_profile_answer(
                        handoff, scan_profile=scan_profile, reader=reader,
                        request_id=request_id, restrictions=restrictions, end=end,
                        pool=slots, store_roots=store_roots, store_root=store_root,
                        page_records=page_records, revision_bindings=revision_bindings,
                        byte_ceiling=byte_ceiling, body_cap_bytes=body_cap_bytes,
                    )
            # The owner releases its own slot, and the owner's
            # existing transport-neutral result is framed by the
            # common response stage. Both configured ceilings bind the
            # answer bytes before the owner can publish citation addresses.
            # Keep a malformed ceiling for the existing exact-type refusal.
            if type(byte_ceiling) is int:
                byte_ceiling = (min(byte_ceiling, body_cap_bytes)
                                if type(body_cap_bytes) is int else body_cap_bytes)
            if answer_store_custody is None:
                answer_entry = psoa.execute_online_serving_answer
                answer_stores = dict(originals=originals, derived=derived)
            else:
                answer_entry = psoa._execute_online_serving_answer_store_pair
                store_roots = _matching_store_roots(store_roots, store_root)
                answer_stores = dict(
                    store_pair=None, store_custody=answer_store_custody,
                    original_root=getattr(store_roots, "originals", None),
                    derived_root=getattr(store_roots, "derived", None),
                )
            with pdp._observe_peer(request_id, peer):
                result = answer_entry(
                    handoff, pool=slots, store_root=store_root,
                    encoder=encoder, composition=composition,
                    expected_snapshot_id=expected_snapshot_id,
                    expected_generation=expected_generation,
                    owners=owners, grants=grants,
                    restrictions=restrictions,
                    template_id=template_id, policy=policy,
                    policy_observation=psaa._bind_operation_policy_observation(
                        policy_observation, end),
                    count=count,
                    budget=budget, count_sequence=count_sequence,
                    generator=generator, output_reserve=output_reserve,
                    deadline_seconds=deadline_seconds,
                    support_plan=support_plan,
                    annotation_owner=annotation_owner,
                    address_owner=address_owner, byte_ceiling=byte_ceiling,
                    **answer_stores)
            return psrv.stage_serving_route_response(
                request_id, result, end=end,
                body_ceiling_bytes=body_cap_bytes)
        if route is hpe.HTTPRouteKind.REVISION:
            # The reviewed document-revision route over the finite
            # trusted lookup and the reviewed metadata owner, the
            # owner result framed by the common response stage.
            result = psor.route_online_serving_revision(
                handoff, revision_bindings, reader, byte_ceiling,
                request_id=request_id, end=end,
                restrictions=restrictions)
            return psrv.stage_serving_route_response(
                request_id, result, end=end,
                body_ceiling_bytes=body_cap_bytes)
        if route is hpe.HTTPRouteKind.RETAINED_SPAN:
            # The reviewed retained-span route over the exact
            # registered span and the existing historical source
            # route: no operation slot at this boundary, the owner
            # result framed by the common response stage.
            if span_store_custody is None:
                span_entry = pssp.read_online_serving_source_span
                span_stores = (originals, derived)
                span_options = {}
            else:
                span_entry = pssp.read_online_serving_source_span_owned_pair
                store_roots = _matching_store_roots(store_roots, store_root)
                span_stores = (
                    None, getattr(store_roots, "originals", None),
                    getattr(store_roots, "derived", None),
                )
                span_options = {"store_custody": span_store_custody}
                if (store_roots is not None and originals is None
                        and type(span_store_custody) is oss.RetainedSpanStoreCustody
                        and span_store_custody._initialized()
                        and type(page_records) is ServingPages):
                    # The reviewed page discovery dependency is only needed
                    # for configured owned spans. It supplies metadata, not
                    # authority or a page store acquisition.
                    from .private_online_page_links import PageLinks

                    span_options["page_links"] = PageLinks(
                        page_records, revision_bindings, byte_ceiling, body_cap_bytes,
                    )
            result = span_entry(
                handoff, address_owner, *span_stores, store_root, reader,
                request_id=request_id, byte_ceiling=byte_ceiling, end=end,
                owners=owners, grants=grants, restrictions=restrictions,
                template_id=template_id, policy=policy, runtime=runtime,
                policy_observation=psaa._bind_operation_policy_observation(
                    policy_observation, end),
                **span_options)
            return psrv.stage_serving_route_response(
                request_id, result, end=end,
                body_ceiling_bytes=body_cap_bytes)
        if route is hpe.HTTPRouteKind.IMAGE:
            staged_page = _stage_image(
                handoff, end, page_records=page_records, revision_bindings=revision_bindings,
                reader=reader, originals=originals, store_roots=store_roots, store_root=store_root,
                restrictions=restrictions, byte_ceiling=byte_ceiling, body_cap_bytes=body_cap_bytes,
            )
            if staged_page is not None:
                return staged_page
            return psrv.stage_serving_route_response(
                request_id,
                prw.RouteRefusalWire(*_IMAGE_ROW, request_id, None),
                end=end, body_ceiling_bytes=body_cap_bytes)
        # The two owned status routes: the direct status entry
        # keeps the health route and every readiness request with
        # the supplied startup pair, and the exact readiness
        # request with the exactly absent startup pair - the
        # trusted startup selection and the snapshot both absent,
        # as forwarded by the configured entry after a crossed or
        # spent startup end - takes the distinct private connected
        # status entry over the same admitted status and
        # policy-observation body.  In both the existing status
        # stage is the output of the status owner, delivered without
        # another stage call.  The readiness policy input is this
        # entry's own trusted reader slot, handed off for every
        # admitted status request: the exact trusted policy capture
        # reader observed once per readiness operation by the
        # reviewed current policy observation owner under the same
        # admitted original end, and an absent or invalid reader
        # keeping the route's fixed unavailable handling with the
        # policy input absent.  The exactly absent readiness pair
        # keeps the route's existing plain status 503 over the
        # existing unavailable status body after that one
        # observation, with zero readiness projection.
        if (route is hpe.HTTPRouteKind.READINESS
                and selection is None and snapshot is None):
            status_entry = psst.serve_connected_status_route
        else:
            status_entry = psst.serve_status_route
        return status_entry(
            handoff, end=end, body_cap_bytes=body_cap_bytes,
            selection=selection, snapshot=snapshot,
            policy=(reader if type(reader) is ppc.PolicyCaptureReader
                    else None), gateway=gateway, profile=profile,
            fallback=fallback)
    finally:
        handoff = None
        envelope = None
        result = None
        answer_entry = answer_stores = None
        span_entry = span_stores = span_options = None
        peer = None
        store_custody = store_roots = answer_store_custody = span_store_custody = None
        page_records = scan_profile = None


def serve_online_serving_connection(
    stream, *, end, request_id,
    head_bound_bytes, read_bound_bytes, body_ceiling_bytes,
    body_cap_bytes, send_chunk_bytes, max_result_count,
    supported_retrieval_modes, supported_response_languages,
    slots, originals, derived, store_root, encoder,
    composition, expected_snapshot_id, expected_generation,
    owners, grants, restrictions, template_id, policy,
    policy_observation, default_result_count,
    count, budget, count_sequence, generator, output_reserve,
    deadline_seconds, support_plan, annotation_owner,
    address_owner, byte_ceiling, revision_bindings, reader,
    runtime=None, selection=None, snapshot=None,
    status_policy=None, gateway=None, profile=None, fallback=None,
    store_custody=None, store_roots=None, answer_store_custody=None,
    span_store_custody=None, page_records=None, scan_profile=None,
):
    """Serve one already accepted private connected stream under
    one trusted operation end, closing it exactly once.

    ``stream`` is the already accepted private connected stream of
    the serving owner, ``end`` the trusted operation end and
    ``request_id`` the server request identity, all received
    explicitly.  The trusted configuration supplies the bounded
    stage settings - the finite head bound, the finite read bound,
    the request body ceiling, the response body cap and the
    configured send size - and the selected request limits, and
    the trusted caller supplies every route dependency: the
    reviewed serving operation slots for the search and answer
    owners, the trusted existing search and answer resources, the
    trusted retained-span and revision dependencies and the
    existing status observations.  The existing input owner reads
    one request and never closes the stream; the admitted
    envelope's fixed route enum selects the one already reviewed
    status, search, answer, revision or retained-span owner, or
    an original citation page selected from the optional trusted page_records
    dictionary with an exact borrowed OriginalStore, or from the private
    ServingPages pair with originals=None and trusted store roots matched to
    store_root. The owned page read settles its original store before release.
    The image route defaults to its fixed unavailable row. The
    status route's existing stage type is delivered without
    another stage call, the other arms' existing results and typed
    refusals are framed by the common response stage, and the
    existing delivery owner writes the one response with the same
    caller-owned end.  Returns the one bounded redacted account -
    the complete delivery, the finite incomplete delivery that
    establishes a close-only connection without restarting the
    accepted prefix, or the withheld response where no usable
    bytes were staged or written - and the accepted stream is
    closed exactly once across every exit, including on a
    non-Exception interruption, which propagates by identity.
    Search, answer and retained-span dispatch bind the approved
    annotation observer to this operation's original end. Other
    callbacks pass through by identity. The caller supplies the
    approved fields and startup observer, and each downstream
    owner decides when to make its checked observations.
    The independent search, answer and span holders use the approved
    store roots only on their configured branches. Each lower owner
    decides reservation, typed acquisition and pending-pair cleanup.
    Borrowed store handles remain available to each route without its
    configured holder. Custody references clear through interruption.
    A trusted ``scan_profile`` opts the ready ANSWER arm into supervised
    visual-only staging with borrowed stores or the configured store holders
    and serving pages. The request cannot select this profile. Its stage
    goes directly to the existing response delivery, with no native fallback
    or listener change. An exact visual dispatch in the same slot instead
    selects the supervised visual-only routes before native dispatch, using
    the matching reader and owned page bindings.
    Answer staging scopes Gateway peer observation to the accepted request.
    """
    if type(stream) is not socket.socket:
        # A foreign stream is never owned by this entry: the fixed
        # setup account with no close attempted on an object the
        # connection does not own.
        scan_profile = None
        return _withheld(REASON_STREAM)
    handoff = None
    staged = None
    delivered = None
    primary = None
    try:
        # The trusted setup admission inside the owned cleanup
        # span, before any work: the fixed setup account on a
        # fault, no input read and no stage bytes, and the one
        # owned close still owed on the accepted stream.
        setup_fault = _admit_setup(end, request_id)
        if setup_fault is not None:
            return _withheld(setup_fault)
        try:
            # The existing input owner over the one accepted
            # stream under the same caller-owned end: one request,
            # no close, the typed application refusal propagating
            # unchanged.
            handoff = psin.read_online_serving_input(
                stream,
                end=end,
                head_bound_bytes=head_bound_bytes,
                read_bound_bytes=read_bound_bytes,
                body_ceiling_bytes=body_ceiling_bytes,
                request_id=request_id,
                reader=reader,
                max_result_count=max_result_count,
                supported_retrieval_modes=supported_retrieval_modes,
                supported_response_languages=supported_response_languages,
            )
            # A terminal peer failure after admitted input withholds the
            # request before any route work. A write half-close remains valid.
            if (type(handoff) is psin.ServingInputHandoff
                    and not pdp._peer_available(stream)):
                return _withheld(phrd.REASON_STREAM)
            staged = _dispatch(
                handoff, request_id, end,
                max_result_count=max_result_count,
                body_cap_bytes=body_cap_bytes, slots=slots,
                originals=originals, derived=derived,
                store_root=store_root, encoder=encoder,
                composition=composition,
                expected_snapshot_id=expected_snapshot_id,
                expected_generation=expected_generation,
                owners=owners, grants=grants,
                restrictions=restrictions, template_id=template_id,
                policy=policy,
                policy_observation=policy_observation,
                default_result_count=default_result_count,
                count=count, budget=budget,
                count_sequence=count_sequence, generator=generator,
                output_reserve=output_reserve,
                deadline_seconds=deadline_seconds,
                support_plan=support_plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner, byte_ceiling=byte_ceiling,
                reader=reader, revision_bindings=revision_bindings,
                runtime=runtime, selection=selection,
                snapshot=snapshot, status_policy=status_policy,
                gateway=gateway, profile=profile, fallback=fallback,
                store_custody=store_custody, store_roots=store_roots,
                answer_store_custody=answer_store_custody,
                span_store_custody=span_store_custody, page_records=page_records,
                peer=stream,
                **({} if scan_profile is None else {"scan_profile": scan_profile}))
        except (psin.ServingInputRefused, pra.OnlineRouteRefused) \
                as refusal:
            # The existing typed refusal of any phase - the input
            # owner's re-issued fixed refusals and the typed
            # application refusal, the route owner's propagated
            # typed refusal and this entry's fixed safe refusal on
            # a changed nominal handoff - projected by the already
            # established shared projection into its finite row.
            staged = psrv.stage_serving_route_response(
                request_id, refusal, end=end,
                body_ceiling_bytes=body_cap_bytes)
        except Exception:
            # An ordinary phase fault with no attributable typed
            # refusal: the existing generic route failure, no
            # original exception retained.
            staged = psrv.stage_serving_route_response(
                request_id, pra.OnlineRouteRefused("route"),
                end=end, body_ceiling_bytes=body_cap_bytes)
        if type(staged) is not phr.HTTPResponseStaged:
            # The stage released no usable bytes: the withheld
            # account under the bounded cause the owning phase
            # released, with nothing written to the accepted
            # stream.
            return _withheld(_phase_reason(staged))
        delivered = phrd.deliver_staged_http_response(
            staged, stream, end=end, send_chunk_bytes=send_chunk_bytes)
        if type(delivered) is phrd.HTTPResponseDeliveryComplete:
            return _complete()
        if type(delivered) is phrd.HTTPResponseDeliveryIncomplete:
            # One finite incomplete outcome: close-only, no
            # restart of the accepted prefix, the bounded cause.
            return _incomplete(_phase_reason(delivered))
        return _withheld(_phase_reason(delivered))
    except BaseException as exc:
        # The primary of the one response per accepted stream,
        # recorded within the entry's own exception boundary: an
        # exception already in flight on the caller never stands
        # in for one.
        primary = exc
    finally:
        # The accepted input handoff and every staged or delivered
        # phase result clear from the entry frame on every exit, so
        # no interruption frame retains the accepted input
        # handoff, and the accepted stream is then closed exactly
        # once across every exit - terminal success, refusal,
        # ordinary failure and interruption - with one owned close
        # attempt.
        handoff = None
        staged = None
        delivered = None
        store_custody = store_roots = answer_store_custody = span_store_custody = None
        page_records = scan_profile = None
        try:
            stream.close()
        except OSError:
            # An ordinary transport fault never replaces the
            # account or the primary.
            pass
        except BaseException:
            if primary is None:
                # No primary recorded within the entry's own
                # exception boundary: the interruption reported by
                # the close itself propagates by identity.
                raise
            # A primary recorded within the entry's own exception
            # boundary stays primary: an interruption reported by
            # the close itself never replaces it.
    if primary is not None:
        raise primary
