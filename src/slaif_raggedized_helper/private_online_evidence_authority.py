"""Private trusted current evidence-authority provider for the normal
retained evidence owner (objective 014).

Prepares the ``authorization_provider`` consumed by the existing normal
retained evidence owner
(``private_evidence_pack.project_normal_evidence_pack`` and
``private_evidence_answer.compose_normal_evidence_answer`` with its
held-pack release guard): one trusted current evidence authority
provider that takes the exact existing
``private_online_operation_admission.OnlineOperationAdmission`` returned
by the genuine trusted online-operation fixed-end entry (the exact
admitted ``private_policy_request.PolicyRequestAdmission`` alongside
the immutable owner binding to the trusted route's exact required
operations), the already held genuine enriched
``raw_snapshot_pin.PinOwner`` and the optional nominal restrictions,
and yields, at every invoked protected stage, the existing
``source_evidence.ExcerptAuthority`` for the stage's explicit
document/revision/scope-checksum identity.  The provider takes no
detached required-operations argument, and a bare
``PolicyRequestAdmission`` is refused at preparation.

The provider reuses the reviewed query-authority machinery rather than
copying those routines: the extracted non-reacquiring held enriched
capture verification under the owner's own nonblocking creator guard,
the bounded coherent isolated snapshot of the retained selected policy
verified against the exact semantic identity bound by the original
admission, the verified selected principal's exact admitted grant and
operation bindings, the bounded DTO admission, and the genuine
``recheck`` under the remaining stage end. No
caller callback, selector, view bytes, required operations,
grants or match DTO is accepted, the absolute request end is never
reset or extended, and zero new policy admission cycles run.  The one
absolute request end is bound at preparation as the original finite
absolute end. Before dispatch, the answer route requires a keyword-only
``dispatch_end``, independently admitted as an exact finite positive
float at or before that captured end. Both policy rereads, the held and
scope checks, and the authority cutoff use the stage end. Other stages
use the captured end. A mismatched retained original end refuses before
work or at the final cut. The accepted narrowing is anchored at
preparation as an independently normalized snapshot never placed in an
ExcerptAuthority: the stable outward Restrictions must agree with that
anchor before protected work and again before placement in the
result, so a changed previously returned restriction value never
affects later authority.  Every current-policy freshness observation
is the admission's genuine ``recheck``, reobserved before any pin data
is used and again immediately before releasing each stage's
ExcerptAuthority, so a changed, malformed, absent or latched selection
releases no authority. The stage cutoff is checked after staging
each stage's ExcerptAuthority and before returning it.

The preparation binds the verified selected principal to the owning
route's exact required operations, admitted with the trusted route's
existing bounded operation admission: the answer owner's joined guarded
answer witness uses answer plus sources:read, and a source-only
admission admits no usable evidence provider for a search or answer
owner, refusing at preparation without a usable provider.  The two
supported exact trusted route tuples each bind the provider's exact
permitted protected stages - the search-plus-source route admits the
excerpt seam's read and return stages only, and the answer-plus-source
route those plus the release guard's exposure, completion and dispatch
stages. An unsupported tuple refuses at preparation before any
observation or held work, and a disallowed stage (or a selected
principal's broader admitted capabilities) releases no authority.
The grants come only from the admitted principal: the admission's
detached nominal authority value is bound at preparation to the
verified snapshot's
exact admitted principal grant and is the one stable checked authority
value every invoked stage releases as that same object, re-verified at
every stage's final observation cut by rebinding the current detached
value to the stage's independently validated selected-principal grant
snapshot and confirming the retained stable value still equals that
same independent anchor before release, under the same narrowed Grants
and Restrictions - no caller-supplied provider input can widen the
scope, and the optional nominal source restrictions only narrow (an
explicit empty ``Restrictions`` stays distinct from ``None``).

At every invoked stage the provider admits the existing held
snapshot/core ``source_evidence.ExcerptAdmission`` in the excerpt seam's
fixed operation and the explicit document/revision/scope-checksum group
carried by the actual protected stage within the route's exact
permitted stages - the excerpt seam's read and return stages and the
release guard's three stages form the closed literal
vocabulary, and a fabricated or disallowed stage releases no authority
before any observation or held work.  The raw canonical scope checksum
is bound to the exact approved membership
entry of the checked canonical retained enriched membership bytes: the
entry's exact revision and the sha256 of its exact canonical scope bytes
must equal the stage's explicit identity, the entry's separate retained
policy scope digest must be admitted by the current document rule of the
retained selected policy (the canonical ascending binary-search
``supplied_policy_eligibility._find_rule``), and the re-admitted bound
immutable scope must hold the existing reader allowance under the same
current narrowed Grants and Restrictions.  A second, non-reacquiring
held capture under the owner's own nonblocking creator guard re-verifies
the active in-memory enriched capture at every stage - owner state, pin
/ pointer / bound-data types, snapshot identity, core digest, the parsed
enriched manifest's own snapshot ID, and the captured membership bytes
bound to the enriched manifest's source-membership descriptor and
re-admitted as exactly the retained record - so a concurrently closed
or reloaded pin, a foreign creator PID, a busy owner and a detached or
inconsistent membership record release no authority without any
snapshot reload.  No material from another snapshot, a newer revision,
a borrowed document identity or a variant enters the selected
authority.

A bounded private preparation for the admitted answer route binds the
existing stage provider, the one stable checked Grants, the exact
normalized Restrictions (absent stays absent), the one real held owner
and the original finite absolute end into one scope view: the
preparation admits the exact answer route only - the search tuple and
every other tuple refuse at preparation, without a usable scope - and
reading the view creates no source-read permission, cache or detached
reusable authority: every read still runs the provider's genuine
guarded observation, and the only route authority remains the original
admitted answer operation and the borrowed held capture.  The view
binds the checked references the same validation captured in the
provider, taken from the one finite prepared result of the shared
bounded preparation - never the supplier's input objects, never a
re-read of the admission record and never an inspection of the
provider closure - and the original finite absolute end is checked
again after the view is staged and before the scope is returned.
Every ordinary failure of the preparation is one fixed input-free
:class:`OnlineEvidenceAuthorityError`, and a non-Exception
BaseException propagates by identity.

The provider does no product behavior, pin acquisition, pin close,
routing, raw supplied bytes, status mapping or model work: it borrows
the already created in-memory enriched capture, performs no full
``PinOwner.check`` reload and no filesystem, index, encoding, scoring or
publication work, and the caller retains exclusive lifetime ownership.
Every ordinary failure is one fixed input-free
:class:`OnlineEvidenceAuthorityError` carrying no caught cause or
context; a non-Exception BaseException propagates by identity,
preserving interruption and cleanup semantics.  Synthetic tests only:
no write, no raw supplied bytes provisioning, no current authority
invocation, no dispatch.  Baseline NOT_RUN.  DHA NONE.
"""

from __future__ import annotations

from dataclasses import dataclass

import hashlib
import math
import re

from . import (
    provenance_records as records,
    source_evidence as se,
)
from .private_online_operation_admission import (
    OnlineOperationAdmission,
    _operations_admitted,
)
from .private_online_query_authority import (
    _Refused,
    _admitted_principal_grants,
    _admitted_principal_operations,
    _bound_grants,
    _bounded_admission,
    _borrowed_owner,
    _genuine_recheck,
    _held_enriched_capture,
    _isolated_policy_snapshot,
    _still_within,
    _validated_restrictions,
)
from .private_policy_request import PolicyRequestAdmission
from .raw_snapshot_pin import PinOwner
from .source_evidence import ExcerptAdmission, ExcerptAuthority
from .supplied_policy_eligibility import _find_rule

__all__ = [
    "OnlineEvidenceAuthorityError",
    "prepare_online_evidence_authority",
]

_ERROR_MESSAGE = "private online evidence authority refused"
_NO_DISPATCH_END = object()

# The closed literal protected-stage vocabulary the normal evidence
# owner's actual consumers invoke: the excerpt seam's read and return
# stages and the release guard's three stages.
_PROTECTED_STAGES = (
    "before_exposure",
    "after_completion",
    "before_read",
    "before_return",
    "before_dispatch",
)

# The two supported exact required-operations tuples of the trusted
# route policy (the supplied-policy operation vocabulary), each bound
# to its exact permitted protected stages: the search-plus-source
# route admits the excerpt seam's read and return stages only, and the
# answer-plus-source route admits those plus the release guard's stages.
# A selected principal's broader
# admitted capabilities never widen the stages of the route prepared:
# the stage vocabulary is the route's, and an unsupported tuple or a
# disallowed stage refuses before any observation or held work.
_OPERATION_STAGE_ADMISSION = {
    ("search", "sources:read"): (
        "before_read",
        "before_return",
    ),
    ("answer", "sources:read"): (
        "before_read",
        "before_return",
        "before_exposure",
        "after_completion",
        "before_dispatch",
    ),
}


class OnlineEvidenceAuthorityError(ValueError):
    """Fixed, input-free private online-evidence-authority refusal."""

    def __init__(self):
        super().__init__(_ERROR_MESSAGE)


def _key_shapes(document_id, revision_id, scope_sha256):
    # The stage's explicit bounded identity shapes: the same exact
    # document, revision and scope-digest contracts the existing
    # authority observation admits, checked before any observation.
    return (
        type(document_id) is str
        and 1 <= len(document_id) <= 256
        and type(revision_id) is str
        and re.fullmatch(r"sha256:[0-9a-f]{64}", revision_id) is not None
        and type(scope_sha256) is str
        and re.fullmatch(r"[0-9a-f]{64}", scope_sha256) is not None
    )


def _admitted_stage_scope(
    policy_snapshot, entries, document_id, revision_id, scope_sha256,
    grants, restrictions,
):
    # The raw canonical scope checksum bound to the exact approved
    # membership entry of the checked canonical retained membership
    # bytes: the entry's exact revision and the sha256 of its exact
    # canonical scope bytes must equal the stage's explicit identity,
    # and the re-admitted bound scope must carry that exact document
    # and revision.  The entry's separate retained policy scope digest
    # is required by the current document rule of the retained selected
    # policy, and the bound scope must hold the existing reader
    # allowance under the same current narrowed Grants and
    # Restrictions.  A newer revision, a borrowed document identity, an
    # unbound checksum, a revoked pair or a disallowed scope releases
    # no authority.
    matched = 0
    scope = None
    for entry in entries:
        if entry.revision_id != revision_id:
            continue
        if hashlib.sha256(entry.scope_bytes).hexdigest() != scope_sha256:
            continue
        matched += 1
        candidate = records.admit_record("Scope", entry.scope_bytes)
        if (
            candidate.document_id != document_id
            or candidate.revision_id != revision_id
        ):
            raise _Refused()
        rule = _find_rule(policy_snapshot.documents, document_id)
        if rule is None:
            raise _Refused()
        if (entry.revision_id, entry.source_scope_sha256) not in rule.admitted:
            raise _Refused()
        if not records.reader_allows(candidate, grants, restrictions):
            raise _Refused()
        scope = candidate
    if matched == 0 or scope is None:
        raise _Refused()
    return scope


def _stage_observation(
    admission, owner, stage, excerpt_admission, key, restrictions,
    authority_grants, permitted_stages, original_end, restrictions_anchor,
    *, dispatch_end,
):
    # One invoked protected stage: reobserve the current selection under
    # the remaining stage end, establish the exact held
    # snapshot/core binding of the stage's ExcerptAdmission and the
    # admission of its explicit document/revision/scope-checksum group
    # from the checked canonical retained membership bytes, reobserve
    # the current selection again immediately before releasing the
    # stage's ExcerptAuthority and re-verify the one stable checked
    # authority value against the stage's independently validated
    # selected-principal grant anchor at the final cut, all under the
    # owner's own nonblocking creator guard released on every exit.
    # A current or timed refusal, a mismatched retained end, a changed
    # narrowing or a changed authority releases no authority.
    # The route's exact permitted stages: a fabricated stage, or a
    # guarded-answer lifecycle stage invoked under the search route
    # (even by a principal holding the answer capability), refuses
    # before any observation or held work.
    if type(stage) is not str or stage not in permitted_stages:
        raise _Refused()
    if stage == "before_dispatch":
        if (
            type(dispatch_end) is not float
            or not math.isfinite(dispatch_end)
            or not 0 < dispatch_end <= original_end
        ):
            raise _Refused()
        end = dispatch_end
    else:
        if dispatch_end is not _NO_DISPATCH_END:
            raise _Refused()
        end = original_end
    if type(excerpt_admission) is not ExcerptAdmission:
        raise _Refused()
    if type(key) is not tuple or len(key) != 3:
        raise _Refused()
    document_id, revision_id, scope_sha256 = key
    if not _key_shapes(document_id, revision_id, scope_sha256):
        raise _Refused()
    # The one absolute request end bound at preparation: a mismatched
    # retained end, or an outward narrowing that no longer agrees with
    # its independently normalized anchor, refuses before any
    # observation or held work.
    if admission._end != original_end:
        raise _Refused()
    if restrictions != restrictions_anchor:
        raise _Refused()
    _still_within(end)
    # One bounded coherent in-memory isolated snapshot of the retained
    # selected policy, verified against the exact semantic identity
    # bound by the original admission; the only policy object used for
    # the document rules in this observation.
    policy_snapshot = _isolated_policy_snapshot(admission)
    _still_within(end)
    # Bind the detached nominal authority value to the verified
    # snapshot's exact admitted principal grant: the complete immutable
    # principal anchor, compared against the one stable checked value
    # bound at preparation so a changed authority can never bind under
    # the same selected identity.
    anchor_snapshot = _bounded_admission(
        _admitted_principal_grants(policy_snapshot, admission.principal_id)
    )
    grants = _bound_grants(admission, anchor_snapshot)
    if grants != authority_grants:
        raise _Refused()
    _still_within(end)
    # Genuine current freshness before using any pin data.
    _genuine_recheck(admission, end)
    _still_within(end)
    _borrowed_owner(owner)
    try:
        pointer, data, entries = _held_enriched_capture(owner)
        # Exact held snapshot/core binding for this invocation: the
        # existing held snapshot/core ExcerptAdmission carried by the
        # actual protected stage, in the excerpt seam's fixed
        # operation - no material from another snapshot or a variant.
        if (
            excerpt_admission.snapshot_id != pointer.snapshot_id
            or excerpt_admission.core_sha256 != pointer.core_sha256
            or excerpt_admission.snapshot_id != data.snapshot_id
            or excerpt_admission.operation != "original_excerpt"
        ):
            raise _Refused()
        _still_within(end)
        # The raw canonical scope checksum bound to the exact approved
        # membership entry, with the entry's separate retained policy
        # scope digest for the current document rule and the existing
        # reader allowance under the same current narrowed Grants and
        # Restrictions.
        scope = _admitted_stage_scope(
            policy_snapshot, entries, document_id, revision_id,
            scope_sha256, grants, restrictions,
        )
        # The bound immutable provenance Scope is the observed
        # currently admitted one: the existing per-document admission
        # pair of the excerpt seam.
        se._per_document(scope, document_id, revision_id, scope_sha256)
        _still_within(end)
        # Genuine current freshness again, under the same held guard,
        # immediately before releasing this stage's ExcerptAuthority.
        _genuine_recheck(admission, end)
        _still_within(end)
        # Final observation cut: the current detached authority
        # value must still bind to this stage's independently
        # validated selected-principal grant snapshot, and the
        # retained stable value placed in the result must still
        # equal that same independent anchor, so a changed or
        # swapped authority can never bind under the same selected
        # identity and the provider can never widen admission.
        if _bound_grants(admission, anchor_snapshot) != anchor_snapshot:
            raise _Refused()
        if authority_grants != anchor_snapshot:
            raise _Refused()
        # The bound original end and the narrowing anchor must still
        # agree at the final cut, so a mismatched retained end or a
        # changed previously returned restriction value is never
        # placed in the released authority.
        if admission._end != original_end:
            raise _Refused()
        if restrictions != restrictions_anchor:
            raise _Refused()
        # The one stable checked authority value: every stage releases
        # the same bound object, not a re-derived copy.
        authority = ExcerptAuthority(
            authority_grants, restrictions, document_id, revision_id,
            scope_sha256,
        )
        # Check the cutoff after staging the authority.
        _still_within(end)
    finally:
        owner.guard.release()
    if stage == "before_dispatch":
        _still_within(end)
    return authority


@dataclass(frozen=True, slots=True)
class _PreparedAuthority:
    """The one finite prepared result of the shared bounded
    preparation: the exact stage provider callable and the checked
    references it actually binds - the one stable checked Grants, the
    normalized Restrictions snapshot (absent stays absent), the one
    real held owner and the original finite absolute end.  The
    provider-only entry returns only the callable; the answer-only
    entry takes the exact same captured references after its route
    and end checks, never re-reading the admission record and never
    inspecting the provider closure.
    """

    provider: object
    grants: records.Grants
    restrictions: records.Restrictions | None
    owner: PinOwner
    end: float


@dataclass(frozen=True, slots=True)
class _AnswerSupportScope:
    """The bounded private answer support scope for one admitted
    answer operation.

    The exact existing stage provider, the one stable checked Grants
    the provider releases at every stage, the exact normalized
    Restrictions snapshot (absent stays absent) the provider releases,
    the one real held owner and the original finite absolute end: the
    checked references are the ones the same validation captured in
    the provider, taken from the one finite prepared result of the
    shared bounded preparation - never the supplier's input objects,
    never a re-read of the admission record and never an inspection of
    the provider closure.  The scope is a
    view, not an
    authority: it creates no source-read permission, cache or detached
    reusable authority - every read still runs the provider's genuine
    guarded observation, and the only route authority remains the
    original admitted answer operation and the borrowed held capture.
    """

    provider: object
    grants: records.Grants
    restrictions: records.Restrictions | None
    owner: PinOwner
    end: float


def _prepare_answer_support_scope(operation, owner, *, restrictions=None):
    """Prepare the bounded private answer support scope.

    The exact existing ``operation`` must be the OnlineOperationAdmission
    of the admitted answer route - the exact answer plus sources:read
    tuple derived exclusively from the operation's exact required
    operations - and the exact borrowed ``owner`` carries the already
    created in-memory enriched pin capture; the search tuple and every
    other tuple, a bare ``PolicyRequestAdmission`` and a foreign owner
    refuse at preparation, without a usable scope.  The optional
    nominal ``restrictions`` only narrow, and the preserved entry's
    normalized snapshot of them (absent stays absent) is the exact
    normalized Restrictions the scope view carries, so the trusted
    request-owned contextual builder can consume the exact reference
    the provider releases.  The preparation runs the preserved
    entry's full genuine preparation - the bounded operation
    admission, the retained selected policy snapshot, the verified
    selected principal bound to the route's exact required operations,
    the stable checked Grants and the exact held
    snapshot/core/membership binding - under the same original end,
    and returns the one bounded scope view binding the existing stage
    provider, the one stable checked Grants, the exact normalized
    Restrictions (absent stays absent), the one real held owner and
    the original finite absolute end, all read from the same
    validation that captured the provider, with the same owner and
    original end, never re-read from the admission record and never
    inspected out of the provider closure.  The original finite
    absolute end is checked again after the view is staged and before
    the scope is returned, including equality with the same bound
    admission end.  Reading the view creates no source-read
    permission, cache or detached reusable authority, and the only
    route authority remains the original admitted answer operation and
    the borrowed held capture.  Every ordinary failure is one fixed
    input-free :class:`OnlineEvidenceAuthorityError` carrying no caught
    cause or context; a non-Exception BaseException propagates by
    identity.  Baseline NOT_RUN.  DHA NONE.
    """
    error = None
    scope = None
    try:
        try:
            if (
                type(operation) is not OnlineOperationAdmission
                or type(owner) is not PinOwner
            ):
                raise _Refused()
            admission = operation.admission
            if type(admission) is not PolicyRequestAdmission:
                raise _Refused()
            # The admitted answer route only: the exact answer tuple,
            # derived exclusively from the operation's exact required
            # operations; the search tuple and every other tuple
            # refuse at preparation, without a usable scope.
            route_operations = operation.required_operations
            if route_operations != ("answer", "sources:read"):
                raise _Refused()
            # The original finite absolute end bound before the scope
            # is returned: every stage observes and releases under
            # this captured end.
            original_end = admission._end
            _still_within(original_end)
            # The one finite prepared result of the shared bounded
            # preparation, taken after this entry's route and end
            # checks - the answer-only handoff of the checked
            # references the preparation actually binds in the
            # provider: never the supplier's input objects, never a
            # re-read of the admission record and never an inspection
            # of the provider closure.
            prepared = _prepare_bound_authority(
                operation, owner, restrictions=restrictions
            )
            # The same validation that captured the provider returned
            # the checked references it actually binds, with the same
            # real held owner and the same original finite absolute
            # end; the scope binds those captured references.
            if prepared.owner is not owner or prepared.end != original_end:
                raise _Refused()
            scope = _AnswerSupportScope(
                prepared.provider, prepared.grants, prepared.restrictions,
                prepared.owner, prepared.end,
            )
            # The bounded clock may reach the original end as the
            # prepared view is staged: check the same finite original
            # end again after staging and before the scope is
            # returned, including equality with the same bound
            # admission end.
            if admission._end != scope.end:
                raise _Refused()
            _still_within(scope.end)
            return scope
        except Exception:
            error = OnlineEvidenceAuthorityError()
        # Raised after the handler exits: no caught cause or context is
        # retained; a non-Exception BaseException already propagated by
        # identity through the outer span.
        if error is not None:
            raise error
    finally:
        # Clear the refusal locals from this retained frame.
        error = None
        scope = None


def _prepare_bound_authority(operation, owner, *, restrictions=None):
    """The shared bounded preparation of the trusted current
    evidence authority.

    The exact existing ``operation`` is the OnlineOperationAdmission
    returned by the genuine trusted online-operation fixed-end entry:
    it carries the exact admitted ``PolicyRequestAdmission`` (the
    retained current policy, the admitted principal grants and the one
    absolute creator-process request deadline) alongside the immutable
    owner binding to the trusted route's exact required operations,
    which is the sole source of the route tuple - the provider takes no
    detached required-operations argument, and a bare
    ``PolicyRequestAdmission`` is refused at preparation, without a
    usable provider.  The exact borrowed ``owner`` carries the already
    created in-memory enriched pin capture (the joined guarded answer
    witness uses answer plus sources:read); and the optional nominal
    ``restrictions`` only narrow. The provider takes no
    caller callback, selector, view bytes, match DTO or grants. It
    reuses the exact admission end, creator and selected policy, the
    absolute request end is never reset or extended, and zero new
    policy admission cycles run.  The one absolute request end is
    bound at preparation as the original finite absolute end.
    ``before_dispatch`` alone uses a supplied cutoff bounded by that
    end. The accepted narrowing is anchored as an independently
    normalized snapshot never placed in any ExcerptAuthority, so a
    mismatched retained end or a changed narrowing refuses before
    work or at the final cut.  On preparation the factory-only entry
    verifies the operation and owner types (a bare PolicyRequestAdmission
    or a foreign object refuses), derives the route tuple exclusively
    from the operation's exact required operations through the existing
    bounded operation admission and the trusted route map (a standalone
    source-read tuple refuses), the normalized restrictions and their
    independently normalized anchor, one bounded coherent isolated
    snapshot of the retained selected policy bound to its exact
    semantic identity,
    the verified selected principal bound to the owning route's exact
    required operations - a source-only admission admits no usable
    evidence provider for a search or answer owner and refuses at
    preparation, without a usable provider, and the two supported
    exact trusted route tuples each bind the provider's exact
    permitted protected stages - the search-plus-source route admits
    the excerpt seam's read and return stages only, the
    answer-plus-source route those plus the release guard's exposure,
    completion and dispatch stages. An unsupported tuple refuses
    before any observation or held work - and the admission's detached
    nominal authority value bound to the verified snapshot's
    exact admitted principal grant: that bound value is the one stable
    checked authority value every stage releases as the same object,
    re-verified at every final observation cut by rebinding the
    current detached value to the stage's independently validated
    selected-principal grant snapshot and confirming the retained
    stable value still equals that same independent anchor before
    release.  It then establishes
    the exact held snapshot/core/membership binding under the owner's
    own nonblocking creator guard, refusing a malformed or inactive
    owner before any stage.  At every invoked protected stage within
    the route's exact permitted stages (the excerpt seam's read and
    return stages and the release guard's three stages form
    the closed literal vocabulary, and a fabricated or disallowed
    stage refuses before any observation or held work) the provider
    reobserves the current selection through the genuine ``recheck``
    under the remaining stage end before using any pin data and
    again immediately before releasing the stage's ExcerptAuthority,
    re-verifies the active in-memory enriched capture, admits the
    stage's existing held snapshot/core ExcerptAdmission and explicit
    document/revision/scope-checksum group by binding the raw canonical
    scope checksum to the exact approved membership entry of the
    checked canonical retained membership bytes - the entry's separate
    retained policy scope digest required by the current document rule
    and the existing reader allowance under the same current narrowed
    Grants and Restrictions - and re-verifies the stable checked
    authority value against the stage's independent selected-principal
    grant anchor at the final cut, the stage cutoff checked
    after staging the ExcerptAuthority and before returning it.
    It returns the existing
    ``source_evidence.ExcerptAuthority`` with the stable checked
    grants, the effective restrictions and the stage's exact document
    identity, and it does no product behavior, pin acquisition or
    close, routing, raw supplied bytes, status mapping or model work.
    No disallowed document identity or source text appears in any
    ordinary error; a non-Exception BaseException propagates by
    identity.  Baseline NOT_RUN.  DHA NONE.
    """
    error = None
    provider = None
    try:
        try:
            if (
                type(operation) is not OnlineOperationAdmission
                or type(owner) is not PinOwner
            ):
                raise _Refused()
            # The exact admitted record of the operation: a bare
            # PolicyRequestAdmission is refused at preparation, without
            # a usable provider.
            admission = operation.admission
            if type(admission) is not PolicyRequestAdmission:
                raise _Refused()
            # The original finite absolute end bound before the
            # provider is returned: dispatch may only tighten it.
            # A mismatched retained end refuses before work or at
            # the final cut.
            original_end = admission._end
            # The route tuple derived exclusively from the operation's
            # exact required operations: the same bounded admission the
            # online operation owner applies (a standalone source-read
            # tuple refuses), and the two supported exact trusted route
            # tuples each bound to its exact permitted protected stages
            # (the route's stages - not the selected principal's
            # broader admitted capabilities - bound the provider's
            # stage vocabulary).  Both refuse at preparation before
            # any observation or held work.
            route_operations = operation.required_operations
            if (
                type(route_operations) is not tuple
                or not _operations_admitted(route_operations)
            ):
                raise _Refused()
            permitted_stages = _OPERATION_STAGE_ADMISSION.get(route_operations)
            if permitted_stages is None:
                raise _Refused()
            _still_within(original_end)
            restrictions = _validated_restrictions(restrictions)
            # The independently normalized anchor of the accepted
            # narrowing, never placed in any ExcerptAuthority: the
            # stable outward Restrictions must agree with it before
            # protected work and again before placement in the
            # result.
            restrictions_anchor = _validated_restrictions(restrictions)
            _still_within(original_end)
            # One bounded coherent isolated snapshot of the retained
            # selected policy, verified against the exact semantic
            # identity bound by the original admission.
            policy_snapshot = _isolated_policy_snapshot(admission)
            _still_within(original_end)
            # The verified selected principal bound to the owning
            # route's exact required operations: the admitted
            # principal's exact operation tuple must cover them, so a
            # source-only admission admits no usable evidence provider
            # for a search or answer owner and refuses at preparation,
            # without a usable provider.
            admitted_operations = _admitted_principal_operations(
                policy_snapshot, admission.principal_id
            )
            if not set(route_operations) <= set(admitted_operations):
                raise _Refused()
            _still_within(original_end)
            # One stable checked authority value: the admission's
            # detached nominal authority value, bound now to the
            # verified snapshot's exact admitted principal grant, and
            # released by every invoked stage as that same object,
            # re-verified at every final observation cut.
            authority_grants = admission.grants
            anchor_snapshot = _bounded_admission(
                _admitted_principal_grants(policy_snapshot, admission.principal_id)
            )
            if _bound_grants(admission, anchor_snapshot) != authority_grants:
                raise _Refused()
            _still_within(original_end)
            # Establish the exact held snapshot/core/membership binding
            # up front under the owner's own nonblocking creator guard:
            # a malformed, inactive, busy or foreign-PID owner releases
            # no authority before the first stage, and the guard is
            # released on every exit.
            _borrowed_owner(owner)
            try:
                _held_enriched_capture(owner)
            finally:
                owner.guard.release()
            _still_within(original_end)

            def provider(
                stage, excerpt_admission, key, *, dispatch_end=_NO_DISPATCH_END,
            ):
                error = None
                try:
                    return _stage_observation(
                        admission,
                        owner,
                        stage,
                        excerpt_admission,
                        key,
                        restrictions,
                        authority_grants,
                        permitted_stages,
                        original_end,
                        restrictions_anchor,
                        dispatch_end=dispatch_end,
                    )
                except Exception:
                    error = OnlineEvidenceAuthorityError()
                if error is not None:
                    raise error

        except Exception:
            error = OnlineEvidenceAuthorityError()
        # Raised after the handler exits: no caught cause or context is
        # retained; a non-Exception BaseException already propagated by
        # identity through the outer span.
        if error is not None:
            raise error
        return _PreparedAuthority(
            provider, authority_grants, restrictions, owner, original_end
        )
    finally:
        # The preparation retains the bound provider closure locals
        # (the admission, the owner, the narrowed restrictions and
        # their anchor, the captured original end and the one stable
        # checked authority value) and no caught refusal state; clear
        # the refusal locals from this retained frame.
        error = None
        provider = None


def prepare_online_evidence_authority(operation, owner, *, restrictions=None):
    """Prepare the trusted current evidence authority provider.

    The provider-only entry of the shared bounded preparation: it
    returns only the existing stage provider callable, and it
    accepts no caller callback, selector, view bytes, match
    DTO, grants or caller-supplied output slot - the checked
    references the preparation actually binds are handed off through
    the answer-only preparation only, after its route and end
    checks. Only the answer route's ``before_dispatch`` stage requires the
    keyword-only ``dispatch_end``. Every ordinary failure is one fixed input-free
    :class:`OnlineEvidenceAuthorityError` carrying no caught cause or
    context; a non-Exception BaseException propagates by identity.
    Baseline NOT_RUN.  DHA NONE.
    """
    return _prepare_bound_authority(
        operation, owner, restrictions=restrictions
    ).provider
