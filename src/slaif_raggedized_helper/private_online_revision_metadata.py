"""Private document-revision result over the verified original revision
binding and the fixed-end source-only authorization (objective 014,
PAR-014-SOURCE-REVISION-METADATA-A).

One private bounded composition of the reviewed operator-prepared
canonical revision binding
(``private_online_revision_binding.RevisionBinding``) and the reviewed
fixed-end source-only authorization
(``private_source_read._authorize_source_read_fixed_end``), bound by
the trusted request owner's one original absolute ``time.monotonic()``
end established before any work (13.2-13.4, 15.2 and 16.1-16.4
boundary, provenance A/I; LOCAL_CANDIDATE for numeric 014).  The
trusted request owner supplies the same absolute end, the server
request identity, the expected immutable revision, the trusted positive
byte ceiling, the trusted operator-owned reader and the optional
nominal restrictions; the binding's original provenance Scope is bound
through the existing canonical scope serialization, and the fixed-end
source authority owns the fresh grants, restrictions and current
per-document admission.  The exact original descriptor and its exact
original Scope are bound to the expected revision before the fresh
authorization: the existing provenance catalog's complete descriptor
validation verifies the canonical descriptor, the source identity and
the matching original Scope, and the staged media type is taken only
from the admitted finite descriptor.  The same captured binding is
kept by identity through the stage and across the genuine terminal
observation, and rechecked before the final clock and release, so a
substituted descriptor or Scope at any point before release is one
fixed ordinary source refusal.  The bounded document is complete
before the single terminal observation of that original
authorization, under the same original end, and the complete result
is staged before that observation and released only after it and the
final cutoff.

Every outcome is one fixed content-free value of the existing
transport-neutral route result: the unknown revision, the current
denial, the descriptor or Scope not bound to the expected revision,
the narrowed request scope, the withdrawal during the prospective
result and the absent supplied form all have the same non-disclosing
source result, with the prospective document bytes absent; a definite
observed crossing of the one original end, before
any work or at the terminal cut or immediately before release, uses
the established fixed result; and a malformed trusted setup or a byte
ceiling - the trusted positive byte ceiling checked before any work or
the complete staged document over that ceiling - has the content-free
failure carrying the exact admitted request identity when it passed
bounded admission and the fixed empty value otherwise.  The staged
document contains only the server request ID, the document ID, the
revision ID and the admitted media type of the actually approved
original: no original body, no raw store metadata and no policy
values appear in any outward result, and no underlying exception
carries a payload as cause or context of a fixed outward result.  A
non-Exception interruption propagates by identity, and the raw
supplied bytes are cleared from this entry's own retained frames on
success and on every failure.  The entry adds no public callable, no
renderer and no custom policy callback: the request input handoff and
the HTTP delivery remain with their existing owners, and this work
ends at the private method-independent bounded result.  All synthetic
and offline: no live store, deployment, service or model work is
performed.  Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import json
import math
import time

from . import citation_registry as cr
from . import private_citation_source as pcs
from . import private_online_revision_binding as prv
from . import private_online_source_route as ors
from . import private_policy_capture as capture
from . import private_source_read as psr
from . import provenance_records as prov
from . import source_admission as sa
from .provenance_records import Restrictions, Scope


class _RevisionMetadataDeadline(ValueError):
    """Internal cause: a definite observed crossing of the one
    original end, before any work or at the terminal cut or
    immediately before release; the controller has that evidence."""


class _RevisionMetadataSetup(ValueError):
    """Internal cause: a malformed trusted revision metadata setup or a
    byte ceiling; no partial payload is released."""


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


def _admit_revision_metadata_setup(
    binding, reader, byte_ceiling, end, expected_revision, restrictions
):
    # The trusted inputs are admitted before any work: the exact
    # verified binding, the exact trusted reader, the trusted
    # positive byte ceiling, the exact finite float end with the
    # remaining budget within the existing whole-request ceiling, the
    # canonical sha256 expected revision shape and the exact
    # caller-owned restrictions type; the definite observed crossing
    # of the end before any work is the deadline cause, not the setup
    # cause.  The supplied bytes are no setup input: their absent or
    # out-of-bounds form reaches the genuine matcher, which keeps the
    # existing ordinary source outcome.
    if type(binding) is not prv.RevisionBinding:
        return False
    if type(reader) is not capture.PolicyCaptureReader:
        return False
    if type(byte_ceiling) is not int or byte_ceiling < 1:
        return False
    if restrictions is not None and type(restrictions) is not Restrictions:
        return False
    if (
        type(expected_revision) is not str
        or psr._REVISION_ID_RE.fullmatch(expected_revision) is None
    ):
        return False
    if type(end) is not float or not math.isfinite(end):
        return False
    remaining = end - time.monotonic()
    if remaining <= 0.0:
        # A definite observed request timeout before any work: the
        # controller's own end is already crossed.
        raise _RevisionMetadataDeadline()
    if not remaining <= pcs._MAX_DEADLINE_MS / 1000.0:
        return False
    return True


def _stage_revision_metadata_document(request_id, scope, expected_revision, source):
    # The bounded document, complete before the single terminal
    # observation: only the server request ID, the document ID, the
    # revision ID and the admitted media type of the actually
    # approved original, in the existing canonical compact strict
    # UTF-8 JSON form; the media type is taken only from the admitted
    # finite descriptor; no original body, no raw store metadata and
    # no policy values.
    document = {
        "request_id": request_id,
        "document_id": scope.document_id,
        "revision_id": expected_revision,
        "media_type": source.media_type,
    }
    return json.dumps(
        document, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def _terminal_revision_metadata_release(
    authorization, end, binding, original_revision, original_scope
):
    # The terminal authorization and delivery cut after the complete
    # result is staged: the original nominal authorization and its
    # stored cutoff checked before and after the one genuine terminal
    # observation of the captured original under the original end with
    # only the remaining end, keeping the final monotonic cut
    # immediately before the already staged result is released.  A
    # definite observed crossing of the one original end at the
    # terminal cut or immediately before release is the shared
    # deadline cause; a stored end that drifted from the exact
    # original end in value or in exact shape, an observed withdrawal
    # or a latched authority is one fixed ordinary refusal, with no
    # more specific cause inferred; and the captured binding is
    # rechecked by identity before the final clock and release, so a
    # terminal binding substitution is one fixed ordinary refusal
    # with the single terminal observation already spent.
    if type(authorization._end) is not float or authorization._end != end:
        raise ValueError
    if not time.monotonic() < end:
        # A definite observed request timeout at the terminal cut.
        raise _RevisionMetadataDeadline()
    # The one final genuine terminal observation of the captured
    # original under the original end, using only the remaining end:
    # an observed withdrawal or a latched authority refuses with the
    # ordinary fixed refusal.
    if not authorization.recheck(deadline_ms=pcs._remaining_ms(end)):
        raise ValueError
    if type(authorization._end) is not float or authorization._end != end:
        raise ValueError
    # The captured binding is kept across the genuine terminal
    # observation and rechecked by identity before the final clock
    # and release: a terminal binding substitution is one fixed
    # ordinary refusal, with the single terminal observation already
    # spent.
    if (
        binding.revision is not original_revision
        or binding.scope is not original_scope
    ):
        raise ValueError
    if not time.monotonic() < end:
        # A definite observed request timeout immediately before
        # release.
        raise _RevisionMetadataDeadline()


def _compose_revision_metadata(
    binding, reader, supplied_bytes, request_id, byte_ceiling, end, expected_revision, restrictions
):
    try:
        # The trusted inputs are admitted before any work; the
        # definite observed crossing of the end before any work is the
        # deadline cause, not the setup cause.
        if not _admit_revision_metadata_setup(
            binding, reader, byte_ceiling, end, expected_revision, restrictions
        ):
            raise _RevisionMetadataSetup()
        original_revision = binding.revision
        original_scope = binding.scope
        if (
            type(original_revision) is not sa.Revision
            or type(original_scope) is not Scope
        ):
            raise ValueError
        # The binding's original provenance Scope through the existing
        # canonical scope serialization: the exact scope bytes the
        # fixed-end source authority validates and binds to the same
        # Scope.
        scope_bytes = pcs._scope_bytes(original_scope)
        # The existing provenance catalog's complete descriptor
        # validation over the captured original descriptor: the exact
        # field-snapshot revalidation of the descriptor, the
        # canonical revision ID as the fingerprint of the exact
        # descriptor, the backing sha256 and the approved source,
        # deriving the exact original Scope from the exact
        # descriptor, which is compared with the captured original
        # Scope; a different descriptor under the unchanged nominal
        # revision ID cannot pass, and the media type is taken only
        # from the admitted finite descriptor.
        scopes = prov.catalog((original_revision,))
        if (
            type(scopes) is not tuple
            or len(scopes) != 1
            or type(scopes[0]) is not Scope
            or scopes[0].revision_id != expected_revision
            or pcs._scope_bytes(scopes[0]) != scope_bytes
        ):
            raise ValueError
        source = sa.Source.model_validate(
            {name: getattr(original_revision.source, name) for name in sa.Source.model_fields}
        )
        # The one genuine fresh source-read admission under the same
        # exact absolute end: the fixed-end source authority owns the
        # fresh grants, restrictions and current per-document
        # admission for the exact expected document and immutable
        # revision; the supplied bytes reach the genuine matcher,
        # whose absent or out-of-bounds form keeps the existing
        # ordinary source outcome.
        authorization = psr._authorize_source_read_fixed_end(
            reader,
            supplied_bytes,
            end=end,
            document=original_scope.document_id,
            revision=expected_revision,
            scope_bytes=scope_bytes,
            restrictions=restrictions,
        )
        # The exact original authorization of the one genuine
        # admission, with the same exact original end stored without
        # any relative reset.
        if (
            type(authorization) is not psr.SourceReadAuthorization
            or authorization.document_id != original_scope.document_id
            or authorization.revision_id != expected_revision
            or authorization._end != end
        ):
            raise ValueError
        # The same confirmed binding is kept through the stage and
        # the terminal release: the exact original descriptor and the
        # exact original Scope captured before the fresh
        # authorization are re-verified by identity after it, so a
        # substituted descriptor or Scope riding the genuine
        # admission is one fixed ordinary refusal; the terminal
        # release rechecks the same captured binding after the
        # genuine terminal observation and before the final clock and
        # release.
        if (
            binding.revision is not original_revision
            or binding.scope is not original_scope
        ):
            raise ValueError
        # The bounded document is complete before the single terminal
        # observation of that original authorization, under the same
        # original end.
        staged = _stage_revision_metadata_document(
            request_id, original_scope, expected_revision, source
        )
        # The trusted positive byte ceiling over the complete staged
        # document: an oversize document is the content-free setup
        # failure, with no partial payload released.
        if len(staged) > byte_ceiling:
            raise _RevisionMetadataSetup()
        # The complete prospective result is staged before the
        # terminal release, so the final cutoff runs after the
        # complete result construction.
        result = ors.OnlineSourceRouteResult(
            request_id=request_id,
            status=ors.STATUS_SUCCESS,
            payload=staged,
        )
        _terminal_revision_metadata_release(
            authorization, end, binding, original_revision, original_scope
        )
        return result
    finally:
        # The raw supplied wire bytes are also cleared from this
        # frame's own retained state on success and on every failure,
        # including the preserved non-Exception interruption path,
        # where this frame can survive in the traceback.
        supplied_bytes = None


def _compose_revision_metadata_fixed_end(
    binding, reader, supplied_bytes, *, request_id, byte_ceiling, end, expected_revision,
    restrictions=None,
):
    """Compose one private document-revision result under the trusted
    request owner's one original absolute end.

    ``binding`` is the verified original revision binding of the
    reviewed private preparation, ``reader`` the trusted operator-owned
    reader, ``supplied_bytes`` the supplied-policy wire bytes,
    ``request_id`` the bounded server request identity,
    ``byte_ceiling`` the trusted positive byte ceiling, ``end`` the
    one trusted absolute ``time.monotonic()`` float established before
    any work, ``expected_revision`` the expected immutable canonical
    sha256 revision and ``restrictions`` the optional caller-owned
    nominal restrictions.  The exact original descriptor and its
    exact original Scope are bound to the expected revision before
    the fresh authorization, verified by the existing provenance
    catalog's complete descriptor validation - the canonical
    descriptor, the source identity and the matching original Scope -
    and the staged media type is taken only from the admitted finite
    descriptor; the same captured binding is kept by identity through
    the stage and across the genuine terminal observation, and
    rechecked before the final clock and release.  The binding's
    original provenance Scope is bound through the existing canonical
    scope serialization, the bounded document is complete before the
    single terminal observation of that original authorization, and
    the complete result is staged before that observation and
    released only after it and the final cutoff.

    The bounded request identity is admitted before any work, exactly
    as the wire and the registry bound it, and is bound before later
    refusals: the trusted setup is checked before any namespace work,
    where the definite observed crossing of the end before any work
    uses the established fixed result and a positive remainder over
    the existing whole-request ceiling is the content-free setup
    failure.  Every ordinary source outcome - the unknown revision,
    the current denial, the descriptor or Scope not bound to the
    expected revision, the narrowed request scope, the withdrawal
    during the prospective result and the absent supplied form - has
    the same fixed non-disclosing source result with the prospective
    document bytes absent, a definite observed crossing of the one
    original end has the established fixed result, and a malformed
    trusted setup or a byte ceiling has the content-free failure.
    The raw supplied wire bytes are cleared from this entry's own
    retained frame on success and on every failure, and a non-
    Exception interruption object propagates by identity.
    """
    request_identity = None
    try:
        try:
            # The bounded strict UTF-8 server request identity is
            # admitted before any work exactly as the wire and the
            # registry bound it, and bound before later refusals: a
            # malformed identity is the content-free failure carrying
            # the fixed empty value.
            if _bounded_request_id(request_id):
                request_identity = request_id
            else:
                raise _RevisionMetadataSetup()
            return _compose_revision_metadata(
                binding, reader, supplied_bytes, request_id,
                byte_ceiling, end, expected_revision, restrictions,
            )
        except _RevisionMetadataDeadline:
            # A definite observed request timeout, where the
            # controller has that evidence: the established fixed
            # result.
            return ors._result(request_identity, ors.STATUS_DEADLINE_EXPIRED)
        except _RevisionMetadataSetup:
            # A malformed trusted revision metadata setup or a byte
            # ceiling: the content-free failure, no partial payload
            # released.
            return ors._result(request_identity, ors.STATUS_ROUTE_FAILED)
        except Exception:
            # Every ordinary unknown, unavailable and denied source
            # outcome - the unknown revision, the current denial, the
            # narrowed request scope, the withdrawal during the
            # prospective result and the absent supplied form - a
            # drifted stored cutoff or a latched authority: the same
            # non-disclosing source result, with the prospective
            # document bytes absent; no caught cause or context is
            # retained, and a non-Exception BaseException already
            # propagated by identity.
            return ors._result(request_identity, ors.STATUS_SOURCE_UNAVAILABLE)
    finally:
        # The raw supplied wire bytes and the bound request identity
        # are cleared from this entry's own retained frame on success
        # and on every failure, without changing the fixed
        # content-free route results or the identity propagation of a
        # non-Exception BaseException.
        supplied_bytes = None
        request_identity = None
