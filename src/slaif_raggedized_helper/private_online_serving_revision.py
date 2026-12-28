"""Private serving document-revision route over the body-free serving
input and the reviewed metadata owner (objective 014,
PAR-014-SERVING-REVISION-INPUT-A).

One private bounded join of the genuine body-free document-revision
serving input (the reviewed ``private_online_serving_input`` handoff
over the serving owner's one already accepted owned socket) and the
reviewed metadata owner
(``private_online_revision_metadata._compose_revision_metadata_fixed_end``),
bound by the trusted request owner's one original absolute
``time.monotonic()`` end established before any work (13.2-13.4, 15.2
and 16.1-16.4 boundary, provenance A/I; LOCAL_CANDIDATE for numeric
014).  The trusted configuration supplies a finite lookup of already
verified revision bindings, filled from original provenance under
operator preparation, the trusted operator-owned reader and the
trusted positive byte ceiling, and the trusted caller supplies the
server request identity and the one original absolute end.  One
request can select only the exact immutable revision from its
admitted envelope: the input owner's exact nominal handoff is
verified before the lookup or any later work, the envelope must be
the admitted body-free document-revision route carrying the canonical
sha256 revision, zero body work, no route admission and zero
consumed prefix, the handoff's end must be the same exact original
end, the envelope must carry the route's one allowed method, and
the finite lookup is keyed by that exact canonical
revision, so the exact key selects the one verified binding and an
absent key is the unknown original revision.  No original data is
read during the request's binding lookup: the lookup is the finite
trusted mapping alone.

The whole-request end bound is observed before the lookup, exactly
as the reviewed metadata owner bounds it: the definite observed
crossing of the one original end, with the setup otherwise
admitted, uses the established fixed result, and the unknown
original revision keeps the existing no-payload source result only
while the original end remains unobserved, while a remaining budget
beyond the existing whole-request ceiling keeps the content-free
failure, the two kept distinct.

The input owner supplies the exact converted supplied form (or its
absence) and the unchanged original end, and the current
request-specific authorization and terminal release remain with the
reviewed metadata owner, which the entry delegates to once with the
selected verified binding, the trusted reader, the exact converted
form, the trusted byte ceiling, the same exact original end, the
exact admitted revision and the optional caller-owned restrictions.
The metadata owner's bounded redacted route result is released
unchanged: the complete four-field metadata document on success, the
same non-disclosing source result on the unknown original revision,
the current denial and the absent supplied form, the established
fixed result on a definite observed crossing of the one original
end, observed before the lookup, and the content-free failure on a
malformed trusted setup - the wrong input route, an inconsistent
method, a mismatched or incomplete handoff, an unrelated, ambiguous
or incomplete lookup value, all kept away from the metadata owner -
carrying the exact admitted request identity when it passed bounded
admission and the fixed empty value otherwise.  The delegated phase
handoff is verified before creating outward state: the exact
nominal type, the exact result primitives, the fixed safe status,
the exact returned identity and the status-to-payload binding
under the trusted byte ceiling - the complete staged document on
success, no bytes on every other status.  A
non-Exception interruption propagates by identity, and the raw
supplied bytes, the handoff aliases and the bound request identity
are cleared from this entry's own retained frames on success and on
every failure.  The entry adds no route dispatch, no listener, no
delivery and no new result type: the enclosing transport composition
still owns HTTP stage and delivery.  All synthetic and offline: no
live store, deployment, service or model work is performed.
Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import math
import time

from . import citation_registry as cr
from . import private_citation_source as pcs
from . import private_online_http_envelope as hpe
from . import private_online_revision_binding as prv
from . import private_online_revision_metadata as prvm
from . import private_online_source_route as ors
from . import private_online_serving_input as sio
from . import private_policy_capture as capture
from . import private_source_read as psr
from . import source_admission as sa
from .provenance_records import Restrictions, Scope

__all__ = ["route_online_serving_revision"]

# The fixed safe status vocabulary of the released route result,
# exactly as the reviewed metadata owner releases it.
_ROUTE_STATUSES = (
    ors.STATUS_SUCCESS,
    ors.STATUS_SOURCE_UNAVAILABLE,
    ors.STATUS_DEADLINE_EXPIRED,
    ors.STATUS_ROUTE_FAILED,
)


class _ServingRevisionSetup(ValueError):
    """Internal cause: a malformed trusted serving revision setup -
    the bounded request identity, a mismatched or incomplete input
    handoff, the wrong input route, the trusted reader, byte
    ceiling, end or restrictions, or an unrelated, ambiguous or
    incomplete lookup value; no partial payload is released and the
    metadata owner is never reached."""


class _ServingRevisionUnknown(ValueError):
    """Internal cause: the exact admitted revision is absent from
    the finite trusted lookup: the unknown original revision, which
    keeps the existing no-payload source result."""


class _ServingRevisionDeadline(ValueError):
    """Internal cause: a definite observed crossing of the one
    original end before the lookup; the controller has that
    evidence."""


def _bounded_request_id(request_id):
    # The bounded strict UTF-8 server request identity, exactly as
    # the wire and the registry bound it.
    if type(request_id) is not str or not 1 <= len(request_id) <= cr.MAX_REQUEST_ID:
        return False
    try:
        request_id.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        return False
    return True


def _admit_serving_revision_input(
    handoff, revision_bindings, reader, byte_ceiling, end, restrictions
):
    # The trusted serving revision setup is admitted before the
    # lookup or any later work: the exact nominal input handoff with
    # its observable owned fields, the complete admitted body-free
    # document-revision envelope - the canonical sha256 revision
    # under the route's one allowed method, zero body work, no
    # route admission and zero consumed prefix - the same exact
    # original end, the finite trusted lookup keyed by that exact
    # canonical revision with its exact verified binding value, the
    # trusted operator-owned reader, the trusted positive byte
    # ceiling and the exact caller-owned restrictions type.  The
    # definite observed crossing of the one original end is
    # observed before the lookup, the absent key is the unknown
    # original revision, and an unrelated, ambiguous or incomplete
    # lookup value keeps the fixed setup cause away from the
    # metadata owner.  One fixed safe cause per ordinary failure;
    # no partial payload is released.
    owned = fields = None
    envelope = handoff_end = route_admission = consumed = form = suffix = None
    revision = scope = binding = None
    try:
        if type(handoff) is not sio.ServingInputHandoff:
            raise _ServingRevisionSetup()
        try:
            owned = (
                handoff.envelope,
                handoff.end,
                handoff.route_admission,
                handoff.consumed_prefix_bytes,
                handoff.supplied_form,
                handoff.unconsumed_suffix,
            )
        except AttributeError:
            raise _ServingRevisionSetup()
        envelope, handoff_end, route_admission, consumed, form, suffix = owned
        if type(envelope) is not hpe.AdmittedHTTPEnvelope:
            raise _ServingRevisionSetup()
        try:
            fields = (
                envelope.route,
                envelope.method,
                envelope.revision_id,
                envelope.span_id,
                envelope.image_id,
                envelope.body_length,
            )
        except AttributeError:
            raise _ServingRevisionSetup()
        route, method, revision_id, span_id, image_id, body_length = fields
        # The complete body-free envelope check: the wrong input
        # route, an inconsistent method for the admitted route, a
        # body-bearing envelope, a route admission on the body-free
        # route or a perturbed consumed prefix keeps the fixed setup
        # cause.
        if route is not hpe.HTTPRouteKind.REVISION:
            raise _ServingRevisionSetup()
        if type(method) is not str or method != hpe.ROUTE_METHODS[route]:
            raise _ServingRevisionSetup()
        if body_length is not None or route_admission is not None:
            raise _ServingRevisionSetup()
        if type(consumed) is not int or consumed != 0:
            raise _ServingRevisionSetup()
        if span_id is not None or image_id is not None:
            raise _ServingRevisionSetup()
        # The exact admitted body-free document-revision route
        # carrying the canonical sha256 revision, the same exact
        # original end and the exact converted supplied form (or its
        # absence) carried for the later metadata owner.
        if (
            type(revision_id) is not str
            or psr._REVISION_ID_RE.fullmatch(revision_id) is None
        ):
            raise _ServingRevisionSetup()
        if type(handoff_end) is not float or not math.isfinite(handoff_end):
            raise _ServingRevisionSetup()
        if type(end) is not float or not math.isfinite(end):
            raise _ServingRevisionSetup()
        if handoff_end != end:
            raise _ServingRevisionSetup()
        if type(suffix) is not bytes:
            raise _ServingRevisionSetup()
        if form is not None and type(form) is not bytes:
            raise _ServingRevisionSetup()
        # The finite trusted lookup of already verified revision
        # bindings, the trusted operator-owned reader, the trusted
        # positive byte ceiling and the exact caller-owned
        # restrictions type.
        if type(revision_bindings) is not dict:
            raise _ServingRevisionSetup()
        if type(reader) is not capture.PolicyCaptureReader:
            raise _ServingRevisionSetup()
        if type(byte_ceiling) is not int or byte_ceiling < 1:
            raise _ServingRevisionSetup()
        if restrictions is not None and type(restrictions) is not Restrictions:
            raise _ServingRevisionSetup()
        # The whole-request end bound, observed before the lookup
        # and after every setup shape check, exactly as the reviewed
        # metadata owner bounds it: the definite observed crossing
        # of the one original end keeps the deadline cause - the
        # controller's own end is already crossed, and the lookup
        # and the metadata owner are never reached - while a
        # remaining budget beyond the existing whole-request ceiling
        # keeps the fixed setup cause, the two kept distinct.
        remaining = end - time.monotonic()
        if remaining <= 0.0:
            raise _ServingRevisionDeadline()
        if not remaining <= pcs._MAX_DEADLINE_MS / 1000.0:
            raise _ServingRevisionSetup()
        if revision_id not in revision_bindings:
            raise _ServingRevisionUnknown()
        binding = revision_bindings[revision_id]
        if binding is None:
            raise _ServingRevisionSetup()
        if type(binding) is not prv.RevisionBinding:
            raise _ServingRevisionSetup()
        try:
            owned_binding = (binding.revision, binding.scope)
        except AttributeError:
            raise _ServingRevisionSetup()
        revision, scope = owned_binding
        if type(revision) is not sa.Revision or type(scope) is not Scope:
            raise _ServingRevisionSetup()
        if revision.revision_id != revision_id or scope.revision_id != revision_id:
            raise _ServingRevisionSetup()
        return binding, form, revision_id
    finally:
        # The input handoff aliases, the collected owned fields and
        # the selected binding are cleared from this helper's
        # retained frame on every path, including its fixed refusal
        # exits and the preserved non-Exception interruption path,
        # where this frame can survive in the traceback.
        handoff = None
        revision_bindings = None
        owned = None
        fields = None
        envelope = None
        handoff_end = None
        route_admission = None
        consumed = None
        form = None
        suffix = None
        revision = None
        scope = None
        binding = None


def route_online_serving_revision(
    handoff, revision_bindings, reader, byte_ceiling, *, request_id, end,
    restrictions=None,
):
    """Route one admitted body-free document-revision serving input
    through the bounded lookup and the reviewed metadata owner under
    the trusted request owner's one original absolute end.

    ``handoff`` is the reviewed input owner's exact nominal
    body-free document-revision serving input handoff,
    ``revision_bindings`` the finite trusted lookup of already
    verified revision bindings filled from original provenance under
    operator preparation, ``reader`` the trusted operator-owned
    reader, ``byte_ceiling`` the trusted positive byte ceiling,
    ``request_id`` the bounded server request identity, ``end`` the
    one trusted absolute ``time.monotonic()`` float established
    before any work and required to be the same exact original end
    the input owner carries, and ``restrictions`` the optional
    caller-owned nominal restrictions.  One request can select only
    the exact immutable revision from its admitted envelope, and no
    original data is read during the request's binding lookup.

    The bounded request identity is admitted before any work,
    exactly as the wire and the registry bound it, and bound before
    later refusals.  The input owner supplies the exact converted
    supplied form (or its absence) and the unchanged original end,
    and the current request-specific authorization and terminal
    release remain with the reviewed metadata owner, which releases
    its bounded redacted route result unchanged: the complete
    four-field metadata document on success, the same non-disclosing
    source result on the unknown original revision, the current
    denial and the absent supplied form, the established fixed
result on a definite observed crossing of the one original end -
the whole-request end bound, observed before the lookup - and
the content-free failure on a malformed trusted setup - the wrong
input route, an inconsistent method, a mismatched or incomplete
handoff, an unrelated, ambiguous or incomplete lookup value, a
remaining budget beyond the existing whole-request ceiling, all
kept away from the metadata owner - carrying the exact admitted
request identity when it passed bounded admission and the fixed
empty value otherwise.  The delegated phase handoff is verified
before creating outward state: the exact nominal type, the exact
result primitives, the fixed safe status, the exact returned
identity and the status-to-payload binding under the trusted byte
ceiling - the complete staged document on success, no bytes on
every other status.  The raw supplied bytes, the handoff aliases
and the bound request identity are cleared from this entry's
own retained frame on success and on every failure, and a
non-Exception interruption object propagates by identity.  The
enclosing transport composition still owns HTTP stage and
delivery.
    """
    request_identity = None
    binding = form = result = None
    expected_revision = None
    try:
        try:
            # The bounded strict UTF-8 server request identity is
            # admitted before any work exactly as the wire and the
            # registry bound it, and bound before later refusals: a
            # malformed identity is the content-free failure
            # carrying the fixed empty value.
            if _bounded_request_id(request_id):
                request_identity = request_id
            else:
                raise _ServingRevisionSetup()
            # The trusted serving revision setup is admitted before
            # the lookup or any later work, with the exact key of
            # the finite trusted lookup selected from the admitted
            # envelope alone.
            binding, form, expected_revision = _admit_serving_revision_input(
                handoff, revision_bindings, reader, byte_ceiling, end,
                restrictions,
            )
            # The one genuine delegated composition under the same
            # exact original end: the current request-specific
            # authorization and the terminal release remain with the
            # reviewed metadata owner.
            result = prvm._compose_revision_metadata_fixed_end(
                binding, reader, form,
                request_id=request_id,
                byte_ceiling=byte_ceiling,
                end=end,
                expected_revision=expected_revision,
                restrictions=restrictions,
            )
            # The delegated phase handoff is verified before
            # creating outward state: the exact nominal type, the
            # exact result primitives, the fixed safe status, the
            # exact returned identity and the status-to-payload
            # binding under the trusted byte ceiling.
            if type(result) is not ors.OnlineSourceRouteResult:
                raise _ServingRevisionSetup()
            if type(result.status) is not str:
                raise _ServingRevisionSetup()
            if result.status not in _ROUTE_STATUSES:
                raise _ServingRevisionSetup()
            if type(result.request_id) is not str:
                raise _ServingRevisionSetup()
            if result.request_id != request_identity:
                raise _ServingRevisionSetup()
            if type(result.payload) is not bytes:
                raise _ServingRevisionSetup()
            if result.status == ors.STATUS_SUCCESS and (
                not result.payload or len(result.payload) > byte_ceiling
            ):
                raise _ServingRevisionSetup()
            if result.status != ors.STATUS_SUCCESS and result.payload:
                raise _ServingRevisionSetup()
            return result
        except _ServingRevisionDeadline:
            # A definite observed request timeout before the
            # lookup, where the controller has that evidence: the
            # established fixed result.
            return ors._result(request_identity, ors.STATUS_DEADLINE_EXPIRED)
        except _ServingRevisionUnknown:
            # The exact admitted revision is absent from the finite
            # trusted lookup: the unknown original revision keeps
            # the existing no-payload source result.
            return ors._result(request_identity, ors.STATUS_SOURCE_UNAVAILABLE)
        except _ServingRevisionSetup:
            # A malformed trusted serving revision setup - the
            # wrong input route, a mismatched or incomplete
            # handoff, an unrelated, ambiguous or incomplete lookup
            # value or a malformed trusted input - the content-free
            # failure, no partial payload released and the metadata
            # owner never reached.
            return ors._result(request_identity, ors.STATUS_ROUTE_FAILED)
        except Exception:
            # The reviewed metadata owner releases its fixed result
            # on every ordinary failure and propagates a
            # non-Exception interruption by identity, so any other
            # ordinary failure is this entry's own setup boundary:
            # the content-free failure, no partial payload released.
            return ors._result(request_identity, ors.STATUS_ROUTE_FAILED)
    finally:
        # The input handoff aliases, the selected binding, the
        # converted supplied form, the prospective return and the
        # bound request identity are cleared from this entry's own
        # retained frame on success and on every failure, without
        # changing the fixed content-free route results or the
        # identity propagation of a non-Exception BaseException.
        handoff = None
        revision_bindings = None
        binding = None
        form = None
        expected_revision = None
        result = None
        request_identity = None
