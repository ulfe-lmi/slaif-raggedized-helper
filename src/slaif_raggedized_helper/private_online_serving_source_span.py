"""Bounded private serving retained source span input owner
(objective 014, PAR-014-SERVING-RETAINED-SOURCE-INPUT-A).

Connects the genuine body-free retained-span serving input to the
existing historical source route under the original absolute end.
The input is the exact accepted serving input handoff of the
reviewed ``private_online_serving_input.read_online_serving_input``
over the canonical retained-span route kind, and the existing
historical source route is the reviewed
``private_online_source_route.read_historical_source_route``,
whose private checked composition performs the current
source-read admission over the retained snapshot and the
original-byte proof, keeps the one actual source-only pin lifetime
with context-managed cleanup through every exit, and stages the
complete outward document through the reviewed bounded span wire,
whose terminal observation is the output authority.  The
operation uses the exact canonical revision and span IDs the
admitted envelope preserved verbatim from the server-owned
citation path and the input owner's exact converted supplied form
(or its absence), and passes the same revision, span, trusted
server request identity and original absolute end to the existing
route, so no second application admission, no additional policy
capture and no extra result stage occur at this boundary.

The input boundary precedes any source work: the exact accepted
serving input handoff type, the exact admitted envelope, the
canonical retained-span route kind, the canonical revision and
span identity shapes, the exact body-free shape (no declared body
length, no application route outcome, the exact zero consumed
prefix count, the exact retained unconsumed suffix bytes still
owned by the enclosing owner), the exact converted supplied form
(or its absence) under its exact primitive and the same original
absolute end (exact finite float on both the trusted caller and
the handoff) are admitted before the existing route is called,
and one fixed safe refusal of the established serving-operation
cause keeps every foreign, incomplete, mismatched or
inconsistent input away from the source dispatch.  The trusted
server request identity and the trusted positive transport byte
ceiling are admitted by the existing route before any source
work, and its established definite deadline and malformed trusted
setup results are preserved unchanged, as are its non-disclosing
source result, its content-free failure and its complete staged
success payload.

No resource ownership is transferred at this boundary: the
existing route keeps its own source lifetime, and the input
owner keeps its ownership of the following bytes - the operation
reads no stream, consumes no buffered byte and closes nothing,
and the remaining buffered bytes stay with the handoff for the
enclosing owner.  The accepted input handoff, the admitted
envelope, the bound identities, the converted supplied form and
the prospective result are cleared from this entry's own
retained frame on success and on every failure, without
changing the established results or the identity propagation of
a non-Exception BaseException.

The private owned-pair entry
(``read_online_serving_source_span_owned_pair``) connects the
same genuine body-free retained-span serving input to the
private owned-pair composition of the existing historical
source route
(``private_online_source_route.
read_historical_source_route_owned_pair``): the trusted caller
supplies the exact empty single-use store pair owner it holds
before setup, the approved original and derived roots
separately from the retained publication root and the same
original absolute end, and the shared input boundary admits the
exact accepted handoff before the route performs the current
source-read admission, acquires exactly one fresh pair under
the same end and releases its scoped pair before releasing a
usable result, keeping the established fixed results of the
borrowed entry and preserving the existing borrowed entry and
its published function signature unchanged.  All synthetic and
offline: the broader revision view, images, transport framing
and response delivery have separate owners.  Baseline NOT_RUN.
DHA NONE.
"""

from __future__ import annotations

import math
import re

from . import private_online_http_envelope as hpe
from . import private_online_route_admission as pra
from . import private_online_source_route as psor
from . import private_online_serving_input as psi

__all__ = ("read_online_serving_source_span",)

# The canonical source-admission identities, the same convention
# the citation registry, the source-address owner and the
# envelope enforce: the revision is ``sha256:`` plus 64 lowercase
# hex characters and the derived span is 64 lowercase hex
# characters.
_CANONICAL_REVISION_RE = re.compile(r"sha256:[0-9a-f]{64}")
_SPAN_ID_RE = re.compile(r"[0-9a-f]{64}")


def _refuse():
    # One fixed safe refusal of the established serving-operation
    # cause: a foreign, incomplete, mismatched or inconsistent
    # accepted input releases no source work and no more specific
    # cause.
    return pra.OnlineRouteRefused(pra._REFUSED)


def _bind_body_free_span_input(handoff, end):
    # The exact accepted serving input handoff of the canonical
    # retained-span route kind under the exact body-free shape,
    # admitted before any source work: the exact handoff type, the
    # exact admitted envelope, the canonical revision and span
    # identity shapes, no declared body length, no application
    # route outcome, the exact zero consumed prefix count, the
    # exact retained unconsumed suffix bytes still owned by the
    # enclosing owner, the exact converted supplied form (or its
    # absence) under its exact primitive and the same original
    # absolute end the trusted caller established.  Every other
    # observation keeps the one fixed safe cause.
    bound = envelope = env_bound = None
    end_field = route_admission = consumed = suffix = None
    supplied = route = method = revision_id = span_id = None
    image_id = body_length = None
    try:
        if type(handoff) is not psi.ServingInputHandoff:
            raise _refuse()
        # Every owned member of the handoff must be observable: a
        # removed slot member releases no source work.
        try:
            bound = (
                handoff.envelope,
                handoff.end,
                handoff.route_admission,
                handoff.consumed_prefix_bytes,
                handoff.supplied_form,
                handoff.unconsumed_suffix,
            )
        except AttributeError:
            bound = None
        if bound is None:
            raise _refuse()
        (
            envelope, end_field, route_admission, consumed,
            supplied, suffix,
        ) = bound
        if type(envelope) is not hpe.AdmittedHTTPEnvelope:
            raise _refuse()
        # Every owned member of the admitted envelope must be
        # observable: a removed slot member releases no source
        # work.
        try:
            env_bound = (
                envelope.route,
                envelope.method,
                envelope.revision_id,
                envelope.span_id,
                envelope.image_id,
                envelope.body_length,
            )
        except AttributeError:
            env_bound = None
        if env_bound is None:
            raise _refuse()
        (
            route, method, revision_id, span_id, image_id,
            body_length,
        ) = env_bound
        if route is not hpe.HTTPRouteKind.RETAINED_SPAN:
            raise _refuse()
        # The exact admitted method of the canonical retained-span
        # route: the same fixed mapping the envelope admission
        # enforces for the complete route shape.
        if (
            type(method) is not str
            or method != hpe.ROUTE_METHODS[hpe.HTTPRouteKind.RETAINED_SPAN]
        ):
            raise _refuse()
        if (
            type(revision_id) is not str
            or _CANONICAL_REVISION_RE.fullmatch(revision_id) is None
            or type(span_id) is not str
            or _SPAN_ID_RE.fullmatch(span_id) is None
        ):
            raise _refuse()
        if image_id is not None:
            raise _refuse()
        if body_length is not None:
            raise _refuse()
        if route_admission is not None:
            raise _refuse()
        if type(consumed) is not int or consumed != 0:
            raise _refuse()
        if type(suffix) is not bytes:
            raise _refuse()
        if supplied is not None and type(supplied) is not bytes:
            raise _refuse()
        if type(end_field) is not float or not math.isfinite(end_field):
            raise _refuse()
        if type(end) is not float or not math.isfinite(end):
            raise _refuse()
        if end_field != end:
            raise _refuse()
        return envelope, revision_id, span_id, supplied
    finally:
        # The admitted envelope, its observed owned fields and the
        # exact converted supplied form are cleared from this
        # helper's retained frame on every path, including its
        # fixed refusal exits.
        handoff = None
        bound = None
        envelope = None
        env_bound = None
        end_field = None
        route_admission = None
        consumed = None
        suffix = None
        supplied = None
        route = None
        method = None
        revision_id = None
        span_id = None
        image_id = None
        body_length = None


def read_online_serving_source_span(
    handoff, address_owner, originals, derived, store_root, reader,
    *, request_id, byte_ceiling, end, owners, grants, restrictions,
    template_id, policy, runtime=None, policy_observation=None,
):
    """Connect one genuine body-free retained-span serving input
    to the existing historical source route under one exact
    absolute caller-owned end.

    ``handoff`` is the exact accepted serving input handoff of the
    reviewed private serving input owner over the canonical
    retained-span route kind, ``address_owner`` the explicitly
    constructed runtime owner of the bounded server-owned address
    registry, ``originals`` and ``derived`` the exact verified
    stores, ``store_root`` the configured root, ``reader`` the
    trusted operator-owned reader, ``request_id`` the trusted
    server request identity, ``byte_ceiling`` the trusted positive
    transport byte ceiling, ``end`` the one trusted-server
    established absolute ``time.monotonic()`` float established
    before any work, and ``owners``, ``grants``,
    ``restrictions``, ``template_id``, ``policy``, ``runtime``
    and ``policy_observation`` the same approved stores and
    profile of the fixed enriched route.

    The input boundary precedes any source work: the exact
    accepted input form, the canonical retained-span route kind,
    the exact canonical revision and span IDs the admitted
    envelope preserved, the exact body-free shape and the exact
    converted supplied form (or its absence) are admitted before
    the existing route is called, one fixed safe refusal keeping
    every foreign, incomplete, mismatched or inconsistent input
    away from the source dispatch.  The operation then passes the
    same revision, span, server request identity and original end
    to the existing historical source route, which performs the
    current source-read admission over the retained snapshot and
    the original-byte proof and keeps its own source lifetime,
    its terminal check and its bounded span wire as the output
    authority.  The input owner's ownership of the following
    bytes is preserved: the operation reads no stream, consumes
    no buffered byte and closes nothing, and the remaining
    buffered bytes stay with the handoff for the enclosing
    owner.  The accepted input handoff, the admitted envelope,
    the bound identities, the converted supplied form and the
    prospective result are cleared from this entry's own
    retained frame on success and on every failure, and a
    non-Exception interruption object propagates by identity.
    """
    _envelope = None
    revision_id = span_id = None
    supplied = None
    result = None
    try:
        (
            _envelope, revision_id, span_id, supplied
        ) = _bind_body_free_span_input(handoff, end)
        # The existing historical source route over the exact
        # registered span: the current source-read admission over
        # the retained snapshot and the original-byte proof, the
        # one actual source-only pin lifetime, the bounded span
        # wire and the terminal observation all stay with its
        # reviewed composition, and its established fixed results
        # are preserved unchanged.
        result = psor.read_historical_source_route(
            address_owner, revision_id, span_id, originals, derived,
            store_root, reader, supplied,
            request_id=request_id, byte_ceiling=byte_ceiling,
            end=end, owners=owners, grants=grants,
            restrictions=restrictions, template_id=template_id,
            policy=policy, runtime=runtime,
            policy_observation=policy_observation,
        )
        return result
    finally:
        # The accepted input handoff, the admitted envelope, the
        # bound identities, the exact converted supplied form and
        # the prospective result are cleared from this entry's
        # own retained frame on success and on every failure,
        # without changing the established results or the
        # identity propagation of a non-Exception BaseException.
        handoff = None
        _envelope = None
        revision_id = None
        span_id = None
        supplied = None
        result = None


def read_online_serving_source_span_owned_pair(
    handoff, address_owner, store_pair, original_root, derived_root,
    store_root, reader,
    *, request_id, byte_ceiling, end, owners, grants, restrictions,
    template_id, policy, runtime=None, policy_observation=None,
    store_custody=None, page_links=None,
):
    """Connect one genuine body-free retained-span serving input
    to the private owned-pair composition of the existing
    historical source route under one exact absolute
    caller-owned end.

    ``handoff`` is the exact accepted serving input handoff of
    the reviewed private serving input owner over the canonical
    retained-span route kind, ``address_owner`` the explicitly
    constructed runtime owner of the bounded server-owned address
    registry, ``store_pair`` the exact empty caller-held
    single-use ``ExistingStorePair`` owner held before setup, or
    ``None`` with an exact caller-held ``RetainedSpanStoreCustody``,
    ``original_root`` and ``derived_root`` the approved original
    and derived store roots distinct from the retained
    publication root, ``store_root`` the configured root,
    ``reader`` the trusted operator-owned reader, ``request_id``
    the trusted server request identity, ``byte_ceiling`` the
    trusted positive transport byte ceiling, ``end`` the one
    trusted-server established absolute ``time.monotonic()``
    float established before any work, and ``owners``,
    ``grants``, ``restrictions``, ``template_id``, ``policy``,
    ``runtime`` and ``policy_observation`` the same approved
    stores and profile of the fixed enriched route. The optional
    trusted page discovery context is forwarded unchanged to the
    owned route under the same end.

    The input boundary precedes any source work: the shared
    exact accepted input form, the canonical retained-span route
    kind, the exact canonical revision and span IDs the admitted
    envelope preserved, the exact body-free shape and the exact
    converted supplied form (or its absence) are admitted before
    the owned-pair route is called, one fixed safe refusal
    keeping every foreign, incomplete, mismatched or
    inconsistent input away from the source dispatch.  The
    operation then passes the same revision, span, server
    request identity and original end to the private owned-pair
    route, which performs the current source-read admission over
    the retained snapshot and the original-byte proof before any
    store acquisition, acquires exactly one fresh pair under the
    same end onto the caller's exact empty owner, keeps the one
    actual source-only pin lifetime, its terminal check and its
    bounded span wire as the output authority, and releases its
    scoped pair before releasing a usable result, observing the
    same original end after cleanup.  The input owner's
    ownership of the following bytes is preserved: the operation
    reads no stream, consumes no buffered byte and closes
    nothing, and the remaining buffered bytes stay with the
    handoff for the enclosing owner.  The accepted input
    handoff, the admitted envelope, the bound identities, the
    converted supplied form and the prospective result are
    cleared from this entry's own retained frame on success and
    on every failure, and a non-Exception interruption object
    propagates by identity.
    """
    _envelope = None
    revision_id = span_id = None
    supplied = None
    result = None
    try:
        (
            _envelope, revision_id, span_id, supplied
        ) = _bind_body_free_span_input(handoff, end)
        # The private owned-pair composition of the existing
        # historical source route over the exact registered span:
        # the current source-read admission over the retained
        # snapshot and the original-byte proof before any store
        # acquisition, exactly one fresh pair under the same
        # original end, the one actual source-only pin lifetime,
        # the bounded span wire and the terminal observation all
        # stay with its reviewed composition, and its
        # established fixed results are preserved unchanged.
        result = psor.read_historical_source_route_owned_pair(
            address_owner, revision_id, span_id, store_pair,
            original_root, derived_root, store_root, reader,
            supplied,
            request_id=request_id, byte_ceiling=byte_ceiling,
            end=end, owners=owners, grants=grants,
            restrictions=restrictions, template_id=template_id,
            policy=policy, runtime=runtime,
            policy_observation=policy_observation, store_custody=store_custody,
            page_links=page_links,
        )
        return result
    finally:
        # The accepted input handoff, the admitted envelope, the
        # bound identities, the exact converted supplied form and
        # the prospective result are cleared from this entry's
        # own retained frame on success and on every failure,
        # without changing the established results or the
        # identity propagation of a non-Exception BaseException.
        handoff = None
        _envelope = None
        revision_id = None
        span_id = None
        supplied = None
        result = page_links = None
        store_pair = store_custody = original_root = derived_root = store_root = None
