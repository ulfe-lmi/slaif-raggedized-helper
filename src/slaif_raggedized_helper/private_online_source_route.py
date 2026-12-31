"""Bounded private content-free historical source span route result
over the already registered immutable source span (objective 014,
PAR-014-HISTORICAL-SOURCE-ROUTE-RESULT-A).

One private bounded join of the reviewed owned historical source
span composition, the reviewed strict source span wire and one new
content-free route result, bound by the trusted server's bounded
request identity, the trusted positive transport byte ceiling and one
original absolute monotonic end established before any work
(objective 014, 13.3, 15.2, 15.4 and 16.1-16.4 boundary, provenance
A/I).  The entry shares the private checked composition of the
reviewed transport-neutral owner entry
(``private_online_historical_source_owner.read_historical_source_span_owner``):
the one genuine initial source admission and the capture of the
exact original authorization under that end, the one actual
source-only pin lifetime over the exact admitted target with
context-managed cleanup through every exit, and the one terminal
observation after the actual close with the terminal identity,
stored-cutoff and strict-clock checks before and after the one
genuine recheck and the final monotonic cut immediately before
release.  Between the shared ownership and the shared terminal
observation the private route selects the reviewed source wire
(``private_online_source_wire.stage_source_span_wire``) and stages
the complete outward document of the exact released span under the
trusted byte ceiling, a wire oversize or a malformed nominal span
being the content-free failure that releases no partial payload,
with the original scope retained through the actual pin closure.

Every outcome is one fixed content-free value of the private
method-independent route result: the ordinary unknown, unavailable
and denied source outcomes, an authorization substituted at the
actual close, a drifted stored cutoff, an observed withdrawal and a
latched authority all have the same non-disclosing source result,
with the prospective source bytes absent; a definite observed
request timeout - the controller's own end observed as crossed
before any work, at the terminal cut or immediately before release -
uses the established fixed result; and a malformed trusted route
setup or a wire oversize has the content-free failure carrying the
exact admitted request identity when it passed bounded admission and
the fixed empty value otherwise.  The existing transport-neutral
owner entry is preserved unchanged for current callers and shares
this checked composition, and the request supplies no renderer or
custom policy callback: this work ends at the private
method-independent route result and does not change listener
configuration, header handling, address registration or the
selected-source owner.  A non-Exception interruption propagates by
identity through the owned cleanup, and the raw supplied wire bytes
and the bound request identity are cleared from this entry's own
retained frames on success and on every failure.
All synthetic and offline: no representative measurement, deployed
service, GPU, precision or installed-service qualification is
established.  Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

from . import citation_registry as cr
from . import private_citation_source as pcs
from . import private_online_historical_source_owner as hiso
from . import private_online_serving_stores as oss
from . import private_online_source_wire as ssw
from .private_policy_capture import _root_path_ok

__all__ = (
    "OnlineSourceRouteResult",
    "STATUS_DEADLINE_EXPIRED",
    "STATUS_ROUTE_FAILED",
    "STATUS_SOURCE_UNAVAILABLE",
    "STATUS_SUCCESS",
    "read_historical_source_route",
)

# The one fixed safe status of the released route result: a fixed
# content-free value, never request, policy or identity material.
STATUS_SUCCESS = "success"

# The same non-disclosing source result of the ordinary unknown,
# unavailable and denied source outcomes: the exact stable code of
# the established source span refusal wire row, never a source
# identity.
STATUS_SOURCE_UNAVAILABLE = "source-unavailable"

# The established fixed result of a definite observed request
# timeout: the exact stable code of the established deadline expiry
# wire row.
STATUS_DEADLINE_EXPIRED = "deadline-exceeded"

# The content-free failure of a malformed trusted route setup or a
# wire oversize: the exact stable code of the bounded generic route
# failure wire row, never inferring a more specific cause.
STATUS_ROUTE_FAILED = "route-internal"


@dataclass(frozen=True, slots=True, repr=False)
class OnlineSourceRouteResult:
    """The transport-neutral private method-independent route result:
    the exact admitted server request identity, the fixed safe status
    and either the complete staged source span bytes within the
    trusted transport byte ceiling or no bytes at all.  The
    representation is redacted: no payload, request or identity
    material is ever rendered."""

    request_id: str
    status: str
    payload: bytes

    def __repr__(self) -> str:
        return "OnlineSourceRouteResult(<redacted>)"


class _RouteFailed(Exception):
    """Internal cause: a malformed trusted route setup or a wire
    oversize; no partial payload is released."""


def _result(request_identity, status):
    # One fixed content-free route result: the exact admitted server
    # request identity when it passed bounded admission, the fixed
    # empty value otherwise, the fixed safe status and no bytes.
    return OnlineSourceRouteResult(
        request_id=request_identity if request_identity is not None
        else "",
        status=status,
        payload=b"",
    )


def _bounded_request_id(request_id):
    # The bounded strict UTF-8 server request identity, exactly as
    # the wire and the registry bound it.
    if (type(request_id) is not str
            or not 1 <= len(request_id) <= cr.MAX_REQUEST_ID):
        return False
    try:
        request_id.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        return False
    return True


def read_historical_source_route(address_owner, revision_id, span_id,
                                 originals, derived, store_root,
                                 reader, supplied, *, request_id,
                                 byte_ceiling, end, owners, grants,
                                 restrictions, template_id, policy,
                                 runtime=None, policy_observation=None):
    """Route one exact registered historical source span end to end.

    ``address_owner`` is the explicitly constructed runtime owner of
    the bounded server-owned address registry, ``revision_id`` and
    ``span_id`` the bounded pair of the original revision and the
    existing derived span ID of the already registered immutable
    source span, ``originals`` and ``derived`` the exact verified
    stores, ``store_root`` the configured root, ``reader`` the
    trusted operator-owned reader, ``supplied`` the exact
    supplied-policy wire bytes, ``request_id`` the bounded server
    request identity, ``byte_ceiling`` the trusted positive
    transport byte ceiling, ``end`` the one trusted-server
    established absolute ``time.monotonic()`` float established
    before any work, and ``owners``, ``grants``, ``restrictions``,
    ``template_id``, ``policy``, ``runtime`` and
    ``policy_observation`` the same approved stores and profile of
    the fixed enriched route.  The request supplies no renderer or
    custom policy callback.

    The absolute source deadline starts before lookup and remains
    the same through the composition: the bounded request identity
    is admitted before any work, the trusted positive transport byte
    ceiling is checked before any work, and the one original
    absolute end is checked by the shared composition before any
    namespace work, where the definite observed crossing of the end
    before any work uses the established fixed result and a positive
    remainder over the existing whole-request ceiling is the
    content-free failure.  The entry then runs the private checked
    composition of the reviewed transport-neutral owner entry: the
    one genuine initial source admission and the capture of the
    exact original authorization under the one original absolute
    end, the one actual source-only pin lifetime over the exact
    admitted target with context-managed cleanup through every
    exit, reading the exact literal span over that actual held pin,
    with the original scope retained through the actual pin
    closure.  Between the shared ownership and the shared terminal
    observation the reviewed source wire stages the complete outward
    document of the exact released span under the trusted byte
    ceiling, a wire oversize or a malformed nominal span being the
    content-free failure releasing no partial payload.  The shared
    terminal observation then runs after the actual close, checking
    the original nominal authorization and its stored cutoff before
    and after the one genuine terminal observation of the captured
    original under the original end with only the remaining end,
    keeping the final monotonic cut immediately before releasing the
    already complete route result: an authorization substituted at
    the actual close is never observed and never released under.
    Every ordinary failure is the same fixed non-disclosing source
    result with the prospective source bytes absent, a definite
    observed crossing of the one original end uses the established
    fixed result, and a malformed trusted route setup or a wire
    oversize has the content-free failure releasing no partial
    payload; the raw supplied wire bytes and the bound request
    identity are cleared from this entry's own retained frames on
    success and on every failure, and a non-Exception interruption
    object propagates by identity.
    """
    request_identity = None
    try:
        try:
            # The bounded strict UTF-8 server request identity is
            # admitted before any work exactly as the wire and the
            # registry bound it: a malformed identity is the
            # content-free failure carrying the fixed empty value.
            if _bounded_request_id(request_id):
                request_identity = request_id
            else:
                raise _RouteFailed()
            return _read_historical_source_route(
                address_owner, revision_id, span_id, originals,
                derived, store_root, reader, supplied, request_id,
                byte_ceiling, end, owners, grants, restrictions,
                template_id, policy, runtime, policy_observation)
        except hiso._HistoricalSourceDeadline:
            # A definite observed request timeout, where the
            # controller has that evidence: the established fixed
            # result.
            return _result(request_identity, STATUS_DEADLINE_EXPIRED)
        except (hiso._HistoricalSourceSetup, _RouteFailed):
            # A malformed trusted route setup or a wire oversize:
            # the content-free failure, no partial payload released.
            return _result(request_identity, STATUS_ROUTE_FAILED)
        except Exception:
            # Every ordinary unknown, unavailable and denied source
            # outcome, a substituted authorization, a drifted stored
            # cutoff, an observed withdrawal or a latched authority:
            # the same non-disclosing source result, with the
            # prospective source bytes absent; no caught cause or
            # context is retained, and a non-Exception BaseException
            # already propagated by identity through the outer span
            # and the established pin cleanup.
            return _result(request_identity, STATUS_SOURCE_UNAVAILABLE)
    finally:
        # The raw supplied wire bytes and the bound request identity
        # are cleared from this entry's own retained frame on success
        # and on every failure, without changing the fixed
        # content-free route results or the identity propagation of
        # a non-Exception BaseException.
        supplied = None
        request_identity = None


def read_historical_source_route_owned_pair(address_owner, revision_id,
                                            span_id, store_pair,
                                            original_root, derived_root,
                                            store_root, reader, supplied,
                                            *, request_id, byte_ceiling,
                                            end, owners, grants,
                                            restrictions, template_id,
                                            policy, runtime=None,
                                            policy_observation=None,
                                            store_custody=None, page_links=None):
    """Route one exact registered historical source span end to end
    over the caller's exact empty existing store pair.

    The same bounded private composition of the reviewed
    transport-neutral owner entry as the borrowed entry, where the
    trusted caller supplies the exact empty single-use
    ``private_online_serving_stores.ExistingStorePair`` owner it
    holds before setup, the approved original and derived roots
    separately from the retained publication root, and the same
    one original absolute end the pair holds: the accepted
    body-free request identity and the trusted positive transport
    byte ceiling are checked before any work, the existing address
    lookup and the one current authorization run before any store
    acquisition, the caller's exact empty pair then acquires
    exactly one fresh pair under the same original end, and the
    same exact handles are held through the historical pin, the
    catalog, the literal original read, the reply staging and the
    terminal policy observation.  The established pin cleanup
    precedes the pair cleanup, and the entry releases its scoped
    pair before releasing a usable result, observing the same
    original end after cleanup.

    ``address_owner`` is the explicitly constructed runtime owner
    of the bounded server-owned address registry, ``revision_id``
    and ``span_id`` the bounded pair of the original revision and
    the existing derived span ID, ``store_pair`` the exact empty
    caller-held single-use pair owner, ``original_root`` and
    ``derived_root`` the approved original and derived store roots
    distinct from the retained publication root, ``store_root``
    the configured root, ``reader`` the trusted operator-owned
    reader, ``supplied`` the exact supplied-policy wire bytes,
    ``request_id`` the bounded server request identity,
    ``byte_ceiling`` the trusted positive transport byte ceiling,
    ``end`` the one trusted-server established absolute
    ``time.monotonic()`` float established before any work, and
    ``owners``, ``grants``, ``restrictions``, ``template_id``,
    ``policy``, ``runtime`` and ``policy_observation`` the same
    approved stores and profile of the fixed enriched route.

    An exact initialized ``RetainedSpanStoreCustody`` is also
    supported with ``store_pair=None`` and the approved roots.
    The route reserves and attaches a fresh pair only after current
    source authorization. A pending or competing holder keeps the
    established source-unavailable result and retains its exact state.

    The optional trusted PageLinks context may select an image ID
    from the verified original span and its existing authorization.
    Linked staging also observes the HTTP body cap so the wire can
    return the plain span when the optional field cannot fit.
    The terminal policy observation and store settlement still
    govern delivery. An image request has its own authorization.

    Every outcome keeps the established fixed content-free result
    of the borrowed entry: the ordinary unknown, unavailable and
    denied source outcomes, a bounded store-acquisition refusal
    and a release fault that leaves the known-open state pending
    all have the same non-disclosing source result with the
    prospective source bytes absent, a definite observed crossing
    of the one original end - before any work, at the terminal
    cut, after the pair cleanup or immediately before release -
    uses the established fixed result, and a malformed trusted
    route setup, an empty-pair shape that is not the exact
    caller-held pair under the operation's original end, or a
    wire oversize has the content-free failure carrying the exact
    admitted request identity when it passed bounded admission
    and the fixed empty value otherwise.  The caller keeps the
    exact pair owner on every path, where a pending release
    leaves the known-open handle reachable for the supported
    retry; a non-Exception interruption propagates by identity
    through the independent pair cleanup, and the raw supplied
    wire bytes and the held observations are cleared from this
    entry's own retained frames on success and on every failure.
    """
    request_identity = None
    try:
        try:
            # The bounded strict UTF-8 server request identity is
            # admitted before any work exactly as the wire and the
            # registry bound it: a malformed identity is the
            # content-free failure carrying the fixed empty value.
            if _bounded_request_id(request_id):
                request_identity = request_id
            else:
                raise _RouteFailed()
            return _read_historical_source_route_owned_pair(
                address_owner, revision_id, span_id, store_pair,
                original_root, derived_root, store_root, reader,
                supplied, request_id, byte_ceiling, end, owners,
                grants, restrictions, template_id, policy, runtime,
                policy_observation, store_custody, page_links=page_links)
        except hiso._HistoricalSourceDeadline:
            # A definite observed request timeout, where the
            # controller has that evidence: the established fixed
            # result.
            return _result(request_identity, STATUS_DEADLINE_EXPIRED)
        except (hiso._HistoricalSourceSetup, _RouteFailed):
            # A malformed trusted route setup, an empty-pair
            # shape that is not the exact caller-held pair under
            # the operation's original end, or a wire oversize:
            # the content-free failure, no partial payload
            # released.
            return _result(request_identity, STATUS_ROUTE_FAILED)
        except Exception:
            # Every ordinary unknown, unavailable and denied
            # source outcome, a bounded store-acquisition refusal,
            # a substituted authorization, a drifted stored
            # cutoff, an observed withdrawal or a latched
            # authority: the same non-disclosing source result,
            # with the prospective source bytes absent; no caught
            # cause or context is retained, and a non-Exception
            # BaseException already propagated by identity
            # through the outer span, the established pin cleanup
            # and the independent pair cleanup.
            return _result(request_identity, STATUS_SOURCE_UNAVAILABLE)
    finally:
        # The raw supplied wire bytes and the bound request
        # identity are cleared from this entry's own retained
        # frame on success and on every failure, without changing
        # the fixed content-free route results or the identity
        # propagation of a non-Exception BaseException.
        supplied = None
        request_identity = page_links = None
        store_pair = store_custody = original_root = derived_root = store_root = None


def _read_historical_source_route(address_owner, revision_id, span_id,
                                  originals, derived, store_root,
                                  reader, supplied, request_id,
                                  byte_ceiling, end, owners, grants,
                                  restrictions, template_id, policy,
                                  runtime, policy_observation):
    try:
        # The trusted positive transport byte ceiling, a positive
        # int checked before any work: a malformed ceiling is the
        # content-free failure.
        if type(byte_ceiling) is not int or byte_ceiling < 1:
            raise _RouteFailed()
        # The private checked composition of the reviewed owned
        # historical source span, shared with the transport-neutral
        # owner entry: the one genuine initial source admission and
        # the capture of the exact original authorization under the
        # one original absolute end, then the one actual source-only
        # pin lifetime over the exact admitted target with
        # context-managed cleanup through every exit, reading the
        # exact literal span over that actual held pin.
        admission, authorization = hiso._admit_owned_historical_source(
            address_owner, revision_id, span_id, reader, supplied,
            end=end, restrictions=restrictions)
        span = hiso._open_owned_historical_source_span(
            admission, originals, derived, store_root,
            owners=owners, grants=grants, restrictions=restrictions,
            template_id=template_id, policy=policy, runtime=runtime,
            policy_observation=policy_observation,
        )
        # No resource ownership is transferred outward: the actual
        # pin close has just performed exactly once, with the
        # original scope retained through it under the one original
        # end.  The exact released span is the verified cited
        # original span: the reviewed borrowed historical source
        # opener's own fixed refusal - for example a drifted stored
        # end at its own terminal completion - is the ordinary
        # non-disclosing source result, with no wire staging.
        if type(span) is not pcs.CitedOriginalSpan:
            raise ValueError
        # The reviewed source wire now stages the complete outward
        # document of the exact released span under the trusted
        # byte ceiling, between the shared ownership and the shared
        # terminal observation: the private route selects the
        # existing finite wire projection directly, and a wire
        # oversize or a malformed nominal span is the content-free
        # failure releasing no partial payload.
        staged = ssw.stage_source_span_wire(span, request_id, byte_ceiling)
        if type(staged) is not ssw.SourceSpanWireStaged:
            raise _RouteFailed()
        result = OnlineSourceRouteResult(
            request_id=request_id,
            status=STATUS_SUCCESS,
            payload=staged.payload,
        )
        # The shared terminal observation after the actual close:
        # the original nominal authorization and its stored cutoff
        # checked before and after the one genuine terminal
        # observation of the captured original under the original
        # end with only the remaining end, keeping the final
        # monotonic cut immediately before releasing the already
        # complete route result.
        hiso._terminal_historical_source_release(
            admission, authorization, end)
        return result
    finally:
        # The raw supplied wire bytes are also cleared from this
        # frame's own retained state on success and on every failure,
        # including the preserved non-Exception interruption path,
        # where this frame can survive in the traceback.
        supplied = None


def _read_historical_source_route_owned_pair(address_owner, revision_id,
                                             span_id, store_pair,
                                             original_root, derived_root,
                                             store_root, reader, supplied,
                                             request_id, byte_ceiling, end,
                                             owners, grants, restrictions,
                                             template_id, policy, runtime,
                                             policy_observation, store_custody=None,
                                             *, page_links=None):
    acquired = reserved = False
    primary = None
    span = staged = result = image_id = None
    originals = derived = None
    admission = authorization = None
    try:
        # The trusted positive transport byte ceiling, a positive
        # int checked before any work: a malformed ceiling is the
        # content-free failure.
        if type(byte_ceiling) is not int or byte_ceiling < 1:
            raise _RouteFailed()
        if store_custody is None:
            if (type(store_pair) is not oss.ExistingStorePair
                    or store_pair._claimed
                    or store_pair.original is not None
                    or store_pair.derived is not None
                    or store_pair.end != end):
                raise _RouteFailed()
        elif (store_pair is not None
                or type(store_custody) is not oss.RetainedSpanStoreCustody
                or not store_custody._initialized()
                or not all(_root_path_ok(root) for root in
                           (original_root, derived_root, store_root))):
            raise _RouteFailed()
        # The existing address lookup and the one current
        # authorization under the same original end, before any
        # store acquisition: a bounded miss or denial performs no
        # store work at all.
        admission, authorization = hiso._admit_owned_historical_source(
            address_owner, revision_id, span_id, reader, supplied,
            end=end, restrictions=restrictions)
        if store_custody is not None:
            store_custody.reserve()
            reserved = True
            store_pair = oss.ExistingStorePair(end)
            store_custody.attach(store_pair)
        # Exactly one fresh pair under the same original end: the
        # caller's exact single-use owner acquires the two approved
        # roots only through the existing-only typed opens, with
        # the same end checked after each actual acquisition, so
        # an expired pair is never returned.
        store_pair.acquire(original_root, derived_root)
        acquired = True
        # The exact same handles are held through the historical
        # pin, the catalog, the literal original read, the reply
        # staging and the terminal policy observation.
        originals = store_pair.original
        derived = store_pair.derived
        span = hiso._open_owned_historical_source_span(
            admission, originals, derived, store_root,
            owners=owners, grants=grants, restrictions=restrictions,
            template_id=template_id, policy=policy, runtime=runtime,
            policy_observation=policy_observation,
        )
        # The actual pin close has just performed exactly once
        # under the same original end: the established pin cleanup
        # precedes the pair cleanup on every exit from here.
        if type(span) is not pcs.CitedOriginalSpan:
            raise ValueError
        if page_links is not None:
            from .private_online_page_links import PageLinks

            if type(page_links) is PageLinks:
                image_id = page_links.image_id_for(span, authorization, end=end)
        if image_id is None:
            staged = ssw.stage_source_span_wire(span, request_id, byte_ceiling)
        else:
            staged = ssw.stage_source_span_wire(
                span, request_id, min(byte_ceiling, page_links.body_cap_bytes), image_id=image_id,
            )
        if type(staged) is not ssw.SourceSpanWireStaged:
            raise _RouteFailed()
        result = OnlineSourceRouteResult(
            request_id=request_id,
            status=STATUS_SUCCESS,
            payload=staged.payload,
        )
        # The shared terminal observation after the actual close:
        # the original nominal authorization and its stored cutoff
        # checked before and after the one genuine terminal
        # observation of the captured original under the original
        # end with only the remaining end.
        hiso._terminal_historical_source_release(admission, authorization,
                                                 end)
        # The scoped pair is released before releasing the usable
        # result: the normal attempt is the one consumer attempt,
        # derived first, then original, each attempt independent,
        # and a pending close a faulting attempt leaves stays with
        # the caller's exact single-use owner for a supported
        # explicit retry, so no exceptional attempt follows it
        # from here.
        acquired = False
        store_pair.release()
    except BaseException as fault:
        primary = fault
        if acquired:
            try:
                store_pair.release()
            except BaseException as cleanup_fault:
                primary = oss._first_fault(primary, cleanup_fault)
    finally:
        if reserved:
            try:
                confirmed = store_custody.settle()
                if primary is None and not confirmed:
                    raise oss.StorePairError(oss._REFUSAL)
            except BaseException as settlement_fault:
                primary = oss._first_fault(primary, settlement_fault)
        supplied = originals = derived = None
        span = staged = admission = authorization = page_links = image_id = None
        store_pair = store_custody = original_root = derived_root = store_root = None
    try:
        if primary is not None:
            raise primary
        # The complete result stays local through cleanup and settlement
        # under the same original cutoff.
        if not time.monotonic() < end:
            raise hiso._HistoricalSourceDeadline()
        return result
    finally:
        primary = result = None
