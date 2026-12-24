"""Private trusted current query-policy provider for the retained entry.

Prepares the ``authorization_provider`` consumed by the existing private
retained enriched query entry
(``raw_snapshot_query.search_retained_enriched_data`` and its bounded
projection / rerank variants): one trusted current query policy provider
that takes the factory-owned ``private_policy_request.PolicyRequestAdmission``
from the actual private policy reader, the already held genuine enriched
``raw_snapshot_pin.PinOwner`` and the effective immutable
``provenance_records.Restrictions`` supplied by the request-scope owner, and
yields, at every invoked query boundary, the existing
``raw_snapshot_query.QueryAuthority``.

The provider reuses the exact admission end, creator and selected policy of
the admission: no deadline argument, caller callback, selector, view bytes or
match DTO is accepted, and the absolute request end is never reset or
extended.  On every invoked boundary it reobserves the current selection
through the genuine ``recheck`` under the remaining original end, before and
again after the scope computation, so a changed, malformed, absent or latched
selection releases no authority.  It establishes the exact held
snapshot/core/question/operation binding: the invocation's
``raw_snapshot_query.QueryAdmission`` snapshot and core identities must equal
the held enriched pointer and its captured data (including the captured core
digest); the trusted question text passes the existing exact bounded query
text check before its bare sha256 identity is bound at preparation (only the
digest is retained), and the question digest must equal that exact trusted
request question identity at every invoked boundary; and the operation must
be the internal query's existing exact search operation: the ordinary
retained query always constructs that fixed internal operation, including
internally authorized answer retrieval, so a genuinely authorized
answer-only route runs the actual retained query rather than a fabricated
special internal operation label.  A second, non-reacquiring held capture
under the owner's own
nonblocking creator guard re-verifies the active in-memory enriched capture
each boundary - owner state, pin / pointer / bound-data types, snapshot
identity, core digest, the parsed enriched manifest's own snapshot ID, and
the captured membership bytes bound to the enriched manifest's
source-membership descriptor and re-admitted as exactly the retained record -
so a concurrently closed or reloaded pin, a foreign creator PID, a busy owner
and a detached or inconsistent membership record release no authority without
any snapshot reload.

The unavailable partitions are derived from the retained selected policy's
existing sorted document rules (the canonical ascending binary-search
``supplied_policy_eligibility._find_rule``) and the exact entries bound to
the checked canonical ``raw_snapshot_membership.EnrichedMembership`` bytes:
the pure in-memory re-admission of the captured membership bytes must be
exactly the retained record (a detached or inconsistent record refuses), and
each of those entries' exact canonical scope bytes is re-admitted through
``provenance_records.admit_record("Scope", ...)`` to obtain the document
identity, with the entry's exact ``(revision_id, source_scope_sha256)`` pair
required to be admitted by that document's rule; a missing rule, a missing
pair or an empty rule makes the complete entry partition unavailable, and the
admitted zero-row entries are included under this conservative membership
rule.  The established raw eligibility entry expects a raw ``Membership``;
this provider uses the genuine held ``EnrichedMembership`` with its canonical
scope and the same sorted document rule lookup.

The retained selected policy is re-admitted in memory as one bounded coherent
isolated snapshot through the genuine closed supplied-policy admission and
verified against the exact semantic identity bound by the original admission
before any of its document rules are used, and the admission's detached
nominal authority value is bound to that verified snapshot's exact admitted
principal grant through the existing bounded DTO admission and re-verified at
the final observation cut; the preparation likewise binds the operation
tuple to that exact selected-policy principal and requires the verified
reader grant covering search plus sources:read or answer plus sources:read,
so a source-only admission refuses without usable query authority.  The
grants come only from the admitted principal,
one coherent isolated grants snapshot serves both the authority value and the
opaque binding, a changed or invalid detached authority releases no
authority, and the provider cannot widen admission - it takes no grants and
the optional nominal source restrictions only narrow (an explicit empty
``Restrictions`` stays distinct from ``None``).  The observed stable policy
epoch is the bare sha256 identity of the selected policy; the genuine
recheck guarantees the selection is unchanged, so the epoch, the effective
restrictions and the authority hash are stable across the invoked boundaries.

The provider does no product behavior, pin acquisition, pin close, routing,
raw supplied bytes, status mapping or model work: it borrows the already
created in-memory enriched capture, performs no full ``PinOwner.check``
reload and no filesystem, index, encoding, scoring or publication work, and
the caller retains exclusive lifetime ownership.  Every ordinary failure is
one fixed input-free :class:`OnlineQueryAuthorityError` carrying no caught
cause or context; a non-Exception BaseException propagates by identity,
preserving interruption and cleanup semantics.  Synthetic tests only: no
write, no supplied_bytes provisioning, no current authority invocation, no
dispatch.  Baseline NOT_RUN.  DHA NONE.
"""

from __future__ import annotations

import hashlib
import json
import os
import time

from . import (
    provenance_records as records,
    query_embedding,
    raw_lexical_search,
    raw_snapshot_files,
    raw_snapshot_manifest,
    raw_snapshot_membership,
    supplied_policy,
)
from .private_policy_request import PolicyRequestAdmission
from .raw_snapshot_pin import PinData, PinOwner
from .raw_snapshot_query import QueryAdmission, QueryAuthority
from .raw_snapshot_selection import Pointer
from .supplied_policy_eligibility import _find_rule

__all__ = [
    "OnlineQueryAuthorityError",
    "prepare_online_query_authority",
]

_ERROR_MESSAGE = "private online query authority refused"
_MIN_DEADLINE_MS = 1
_MAX_DEADLINE_MS = 30000  # the accepted reader cap
_ENRICHED_MEMBERSHIP_SCHEMA = "slaif-enriched-source-membership-v1"


class OnlineQueryAuthorityError(ValueError):
    """Fixed, input-free private online-query-authority refusal."""

    def __init__(self):
        super().__init__(_ERROR_MESSAGE)


class _Refused(Exception):
    """Internal refusal marker; never escapes the public boundary."""

    def __init__(self) -> None:
        super().__init__()


def _remaining_ms(end) -> float:
    return (end - time.monotonic()) * 1000.0


def _still_within(end) -> None:
    # Refuse a late usable success after every phase.
    if time.monotonic() >= end:
        raise _Refused()


def _validated_restrictions(restrictions):
    # The existing authority bounder: an exact Restrictions DTO or None,
    # nothing wider; a ValueError refuses before any observation.  The
    # returned snapshot is the normalized narrowed-authority identity,
    # and an explicit empty Restrictions stays distinct from None.
    if restrictions is None:
        return None
    try:
        _grants, snapshot = raw_lexical_search._authority(None, restrictions)
    except Exception:
        raise _Refused() from None
    return snapshot


def _bounded_admission(value):
    # The existing bounded DTO admission for one authority value.
    try:
        snapshot, _ = raw_lexical_search._authority(value, None)
    except Exception:
        raise _Refused() from None
    return snapshot


def _admitted_principal_grants(policy, principal_id):
    # The exact admitted principal grant of the verified isolated policy
    # snapshot for the admitted principal ID: the anchor for the
    # admission's detached nominal authority value.
    if type(policy) is not supplied_policy.SuppliedPolicy:
        raise _Refused()
    for admitted in policy.principals:
        if admitted.principal_id == principal_id:
            return admitted.grants
    raise _Refused()


def _admitted_principal_operations(policy, principal_id):
    # The exact admitted operation tuple of the verified isolated policy
    # snapshot for the admitted principal ID: the anchor for the
    # preparation's usable query authority.
    if type(policy) is not supplied_policy.SuppliedPolicy:
        raise _Refused()
    for admitted in policy.principals:
        if admitted.principal_id == principal_id:
            return admitted.operations
    raise _Refused()


def _isolated_policy_snapshot(admission):
    # One bounded coherent in-memory isolated snapshot of the retained
    # selected policy: the genuine closed supplied-policy admission over
    # its principal and document rules, with the existing bounds and
    # canonical hash, verified against the exact semantic identity bound
    # by the original admission.  Its fresh re-admission of every exposed
    # nominal DTO is the only policy object this provider uses, so no
    # stored policy bytes are re-opened and no detached copy anchors
    # authority.
    try:
        principals = tuple(
            supplied_policy.PrincipalSpec(
                admitted.principal_id, admitted.verifier, admitted.operations, admitted.grants
            )
            for admitted in admission.policy.principals
        )
        documents = tuple(
            supplied_policy.DocumentRule(admitted.document_id, admitted.admitted)
            for admitted in admission.policy.documents
        )
        snapshot = supplied_policy.admit_policy(principals, documents)
    except Exception:
        raise _Refused() from None
    if snapshot.policy_id != admission.policy_id:
        raise _Refused()
    return snapshot


def _bound_grants(admission, anchor_snapshot):
    # Bind the detached nominal authority value to the selected policy's
    # admitted principal through the existing bounded DTO admission; a
    # changed or invalid detached value releases no authority, and the
    # bound snapshot is exactly the admitted principal grant (no widen).
    candidate = _bounded_admission(admission.grants)
    if candidate is None or candidate != anchor_snapshot:
        raise _Refused()
    return candidate


def _genuine_recheck(admission, end) -> None:
    # The genuine recheck under the remaining budget of the one absolute
    # deadline; the request end is never reset or extended by it.
    remaining_ms = _remaining_ms(end)
    if remaining_ms < _MIN_DEADLINE_MS:
        # The absolute request budget cannot cover the reader's 1 ms
        # minimum; refuse before the call.
        raise _Refused()
    if not admission.recheck(deadline_ms=min(int(remaining_ms), _MAX_DEADLINE_MS)):
        raise _Refused()


def _borrowed_owner(owner):
    # The extracted nonblocking custody entrance: the creator-PID check
    # and the owner's own nonblocking guard, shared with the pinned
    # eligibility and hybrid dispatch.  The caller owns the release on
    # every exit; a foreign creator PID and a busy owner are refused
    # nonblocking before any capture use.
    if owner.pid != os.getpid():
        raise _Refused()
    if not owner.guard.acquire(blocking=False):
        raise _Refused()


def _held_enriched_capture(owner):
    # The extracted non-reacquiring held verification of the active
    # in-memory enriched capture: called only while the caller already
    # holds the owner's guard, it never reacquires it, never reloads and
    # performs no I/O.  The capture is verified, never trusted: owner
    # state, pin / pointer / bound-data types, snapshot identity, core
    # digest, the parsed enriched manifest's own snapshot ID, the captured
    # enriched membership bytes bound to the manifest's source-membership
    # descriptor, and the pure in-memory re-admission of those exact
    # canonical bytes equal to the retained membership record all release
    # no authority.
    if owner.state != "ACTIVE" or owner.value is None:
        raise _Refused()
    value = owner.value
    if type(value) is not PinData:
        raise _Refused()
    pointer, data = value.pointer, value.data
    if type(pointer) is not Pointer or type(
        data
    ) is not raw_snapshot_files.BoundEnrichedSnapshotData:
        raise _Refused()
    if pointer.snapshot_id != data.snapshot_id:
        raise _Refused()
    core = data.core_bytes
    if type(core) is not bytes:
        raise _Refused()
    # Exact snapshot identity and core digest binding.
    if hashlib.sha256(core).hexdigest() != pointer.core_sha256:
        raise _Refused()
    # Pure in-memory manifest re-admission of the captured core; the
    # parsed manifest's own snapshot ID must bind to the capture.
    manifest = raw_snapshot_manifest._parse_enriched(core)
    if manifest.snapshot_id != data.snapshot_id:
        raise _Refused()
    membership = data.membership
    if type(membership) is not raw_snapshot_membership.EnrichedMembership:
        raise _Refused()
    membership_bytes = membership.membership_bytes
    if type(membership_bytes) is not bytes:
        raise _Refused()
    path = json.loads(core.decode("ascii"))["membership_path"]
    descriptor = next((f for f in manifest.files if f.path == path), None)
    if (
        descriptor is None
        or descriptor.role != "source_membership"
        or descriptor.schema != _ENRICHED_MEMBERSHIP_SCHEMA
        or descriptor.bytes != len(membership_bytes)
        or descriptor.sha256 != hashlib.sha256(membership_bytes).hexdigest()
    ):
        raise _Refused()
    # Bind the actual entries used to derive the unavailable partitions to
    # the checked canonical enriched membership bytes: the pure in-memory
    # re-admission of the exact canonical bytes must be exactly the
    # retained record, so a detached or inconsistent membership record
    # releases no authority; the admitted zero-row entries are retained.
    try:
        checked = raw_snapshot_membership._parse_enriched(membership_bytes)
    except Exception:
        raise _Refused() from None
    if checked != membership:
        raise _Refused()
    return pointer, data, checked.entries


def _unavailable_enriched(policy_snapshot, entries):
    # Real unavailable-partition derivation over the verified isolated
    # selected-policy snapshot and the exact entries bound to the checked
    # canonical enriched membership bytes: the same canonical scope
    # admission and the existing sorted document rule lookup as the
    # established raw eligibility entry, over the enriched entries.  A
    # missing rule, a missing pair or an empty rule makes the complete
    # entry partition unavailable, and the admitted zero-row entries are
    # included.
    unavailable = set()
    for entry in entries:
        scope = records.admit_record("Scope", entry.scope_bytes)
        rule = _find_rule(policy_snapshot.documents, scope.document_id)
        pair = (entry.revision_id, entry.source_scope_sha256)
        if rule is None or pair not in rule.admitted:
            unavailable.add(entry.partition_id)
    return tuple(sorted(unavailable))


def _authority_observation(
    admission, owner, query_admission, boundary, restrictions,
    question_sha,
):
    # One invoked query boundary: reobserve the current selection under
    # the remaining original end, establish the exact held
    # snapshot/core/question/operation binding, derive the unavailable
    # partitions from the retained selected policy and the exact entries
    # bound to the checked canonical retained membership bytes, reobserve
    # again after the computation and re-verify the grants at the final
    # cut, all under the owner's own nonblocking creator guard released
    # on every exit.  A current or timed refusal, a binding mismatch or a
    # changed authority releases no authority.
    if type(boundary) is not str or not boundary:
        raise _Refused()
    if type(query_admission) is not QueryAdmission:
        raise _Refused()
    end = admission._end
    _still_within(end)
    # One bounded coherent in-memory isolated snapshot of the retained
    # selected policy, verified against the exact semantic identity
    # bound by the original admission; the only policy object used for
    # the document rules in this observation.
    policy_snapshot = _isolated_policy_snapshot(admission)
    _still_within(end)
    # Bind the detached nominal authority value to the verified snapshot's
    # exact admitted principal grant: the complete immutable principal
    # anchor, compared again purely at the final observation cut.
    anchor_snapshot = _bounded_admission(
        _admitted_principal_grants(policy_snapshot, admission.principal_id)
    )
    grants = _bound_grants(admission, anchor_snapshot)
    _still_within(end)
    # Genuine current freshness before using any pin data.
    _genuine_recheck(admission, end)
    _still_within(end)
    _borrowed_owner(owner)
    try:
        pointer, data, entries = _held_enriched_capture(owner)
        # Exact held snapshot/core/question/operation binding for this
        # invocation.
        if (
            query_admission.snapshot_id != pointer.snapshot_id
            or query_admission.core_sha256 != pointer.core_sha256
            or query_admission.snapshot_id != data.snapshot_id
        ):
            raise _Refused()
        # The exact trusted request question identity bound at
        # preparation, and the internal query's existing exact search
        # operation: the ordinary retained query always constructs that
        # fixed internal operation, including internally authorized answer
        # retrieval.
        if query_admission.question_sha256 != question_sha:
            raise _Refused()
        if query_admission.operation != "search":
            raise _Refused()
        _still_within(end)
        unavailable = _unavailable_enriched(policy_snapshot, entries)
        _still_within(end)
        # Genuine current freshness again, under the same held guard,
        # before exposing the authority.
        _genuine_recheck(admission, end)
        _still_within(end)
        # Final observation cut: the detached authority value must still
        # agree with the selected policy's admitted principal, so a
        # changed authority can never bind under the same selected
        # identity and the provider can never widen admission.
        if _bound_grants(admission, grants) != grants:
            raise _Refused()
        _still_within(end)
        return QueryAuthority(admission.policy_id[7:], grants, restrictions, unavailable)
    finally:
        owner.guard.release()


def prepare_online_query_authority(admission, owner, *, question, restrictions=None):
    """Prepare the trusted current query policy provider for the retained entry.

    The exact admitted ``admission`` carries the retained current policy, the
    admitted principal grants and the one absolute creator-process request
    deadline; the exact borrowed ``owner`` carries the already created
    in-memory enriched pin capture; the exact trusted request ``question``
    text binds the question identity compared at every invoked boundary; and
    the optional nominal ``restrictions`` only narrow.  The provider takes no
    deadline, caller callback, selector, view bytes, match DTO or grants: it
    reuses the exact admission end, creator and selected policy, and the
    absolute request end is never reset or extended.  On preparation the
    factory-only entry verifies the admission and owner types, the exact
    trusted question text through the existing exact bounded query text
    check before its bare sha256 identity is hashed under the original end,
    the exact admitted operation tuple of the verified selected-policy
    principal with the verified reader grant covering search plus
    sources:read or answer plus sources:read (a source-only admission
    refuses at preparation, without a usable provider), the normalized
    restrictions, one bounded coherent isolated snapshot of the retained
    selected policy bound to its exact semantic identity, and the exact
    admitted principal grant bound to the admission's detached authority
    value, then establishes the exact held snapshot/core/membership binding
    under the owner's own nonblocking creator guard, refusing a malformed or
    inactive owner before any boundary.  At every invoked query boundary the
    provider reobserves the current selection through the genuine ``recheck``
    under the remaining original end before and again after the scope
    computation, re-verifies the active in-memory enriched capture and the
    invocation's exact snapshot/core/question/operation binding (the
    operation must be the internal query's existing exact search operation,
    since the ordinary retained query always constructs that fixed internal
    operation, including internally authorized answer retrieval), derives
    the unavailable partitions from the retained selected policy and the
    exact entries bound to the checked canonical retained membership bytes
    through the existing sorted document rule lookup, and re-verifies the
    grants at the final cut.  It returns the existing
    ``raw_snapshot_query.QueryAuthority`` with the admitted grants, the
    effective restrictions and the observed stable policy epoch, and it does
    no product behavior, pin acquisition or close, routing, raw supplied
    bytes, status mapping or model work.  No disallowed partition identity or
    source text appears in any ordinary error; a non-Exception BaseException
    propagates by identity.  Baseline NOT_RUN.  DHA NONE.
    """
    error = None
    provider = None
    try:
        try:
            if (
                type(admission) is not PolicyRequestAdmission
                or type(owner) is not PinOwner
            ):
                raise _Refused()
            # The exact trusted request question identity: the trusted
            # question text passes the existing exact bounded query text
            # check, under the original end, before its bare sha256
            # identity is bound here and compared at every invoked
            # boundary; only the digest is retained in the provider.
            _still_within(admission._end)
            try:
                query_embedding._query(question)
            except Exception:
                raise _Refused() from None
            question_sha = hashlib.sha256(question.encode("utf-8")).hexdigest()
            _still_within(admission._end)
            restrictions = _validated_restrictions(restrictions)
            _still_within(admission._end)
            # One bounded coherent in-memory isolated snapshot of the
            # retained selected policy, verified against the exact
            # semantic identity bound by the original admission.
            policy_snapshot = _isolated_policy_snapshot(admission)
            _still_within(admission._end)
            # The exact admitted operation tuple of the verified isolated
            # policy snapshot for the admitted principal, with the
            # verified reader grant covering search plus sources:read or
            # answer plus sources:read: a source-only admission refuses
            # at preparation, without a usable provider.
            admitted_operations = _admitted_principal_operations(
                policy_snapshot, admission.principal_id
            )
            if not (
                {"search", "sources:read"} <= set(admitted_operations)
                or {"answer", "sources:read"} <= set(admitted_operations)
            ):
                raise _Refused()
            _still_within(admission._end)
            # Bind the detached nominal authority value to the verified
            # snapshot's exact admitted principal grant; one coherent
            # isolated snapshot serves the authority and the opaque
            # binding, and is re-verified at every final observation cut.
            anchor_snapshot = _bounded_admission(
                _admitted_principal_grants(policy_snapshot, admission.principal_id)
            )
            _bound_grants(admission, anchor_snapshot)
            _still_within(admission._end)
            # Establish the exact held snapshot/core binding up front under
            # the owner's own nonblocking creator guard: a malformed,
            # inactive, busy or foreign-PID owner releases no authority
            # before the first boundary, and the guard is released on every
            # exit.
            _borrowed_owner(owner)
            try:
                _held_enriched_capture(owner)
            finally:
                owner.guard.release()
            _still_within(admission._end)

            def provider(boundary, query_admission):
                error = None
                try:
                    return _authority_observation(
                        admission,
                        owner,
                        query_admission,
                        boundary,
                        restrictions,
                        question_sha,
                    )
                except Exception:
                    error = OnlineQueryAuthorityError()
                if error is not None:
                    raise error

        except Exception:
            error = OnlineQueryAuthorityError()
        # Raised after the handler exits: no caught cause or context is
        # retained; a non-Exception BaseException already propagated by
        # identity through the outer span.
        if error is not None:
            raise error
        return provider
    finally:
        # The entry retains no caller-owned nominal authority beyond the
        # bound provider closure locals; clear them from this retained frame.
        error = None
        provider = None
