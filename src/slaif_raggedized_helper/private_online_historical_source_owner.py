"""Bounded private owned historical source span route over the
already registered immutable source span (objective 014,
PAR-014-HISTORICAL-SOURCE-OWNER-A), with the private shared
ownership and terminal observation of its reviewed checked
composition (objective 014,
PAR-014-HISTORICAL-SOURCE-ROUTE-RESULT-A).

The one private owned route
(``read_historical_source_span_owner``) composes the reviewed pieces
for the actual former selected enriched snapshot after the selection
advances: the trusted server's one original absolute monotonic end
established before any work, the original revision and span address
and the same approved stores and profile.  Before any namespace work
exactly one real fresh
``private_online_source_read.admit_source_span`` runs under that end,
and its returned registered immutable target and exact fresh
source-only authorization are the only intended source selection and
admission of the route: no selected generation is supplied, compared
or retained, and the private source-only path performs the
established historical checks over the address even if the current
selection advances.  The reviewed source-only pin
(``raw_snapshot_pin.SourceOnlyPinOwner._acquire_admitted_historical_source``)
is then acquired over that exact admission with context-managed
cleanup kept through every exit, and the reviewed borrowed historical
source opener
(``private_online_source_read.read_historical_source_span_held``)
reads the exact literal span over that actual held pin.  The exact
source span remains staged until the actual close and one final
genuine authorization observation under the original end: the
  exact authorization of the one real fresh admission is captured
  immediately after that admission and before the pin construction
  and acquisition, and the live admission's authorization compared
  against that captured original authorization and its original
  stored end, with the strict clock, at the terminal observation
  and again before release: an authorization substituted at the
  actual close refuses the staged span with no terminal
  observation on the substitute.  Ordinary failures return the
  existing content-free source span refusal, and a non-Exception
  interruption propagates by identity after the established
  cleanup.  The route keeps the
original immutable address and actual excerpt, revision, offsets and
anchor, grants no query authority, retains the ordinary selected
source owner and its checked cutoffs unchanged, and ends at the
transport-neutral span result: request parsing, header handling,
byte encoding, listening and public route dispatch belong in their
reviewed serving composition.

The entry's checked composition is the private shared ownership and
terminal observation of the reviewed historical pieces, also used by
the private historical source route
(``private_online_source_route.read_historical_source_route``): the
one genuine initial source admission and the capture of the original
authorization under the one original absolute end, the one actual
source-only pin lifetime with context-managed cleanup through every
exit, and the one terminal observation after the actual close with
the terminal identity, stored-cutoff and strict-clock checks before
and after the genuine recheck and the final monotonic cut
immediately before release.  The shared private causes distinguish a
definite observed crossing of the one original end, where the
controller has that evidence, from a malformed trusted end outside
the existing whole-request ceiling and every ordinary refusal: the
transport-neutral owner entry maps them to its existing fixed
content-free source span refusal unchanged for current callers, and
the private route maps them to its established fixed deadline result
and its content-free failure respectively.  The private route
selects the reviewed source wire between the shared ownership and
the shared terminal observation, keeping one genuine initial
admission, one actual pin lifetime and one terminal observation
after the actual close under the shared checked lifecycle.
All synthetic and offline: no representative measurement, deployed
service, GPU, precision or installed-service qualification is
established.
"""

from __future__ import annotations

import math
import time

from . import private_citation_source as pcs
from . import private_online_source_read as psr
from . import raw_snapshot_pin as pin


# The private shared causes of the reviewed owned historical
# composition: a definite observed crossing of the one original
# absolute end, where the controller has that evidence, and a
# malformed trusted end outside the existing whole-request ceiling.
# Both remain ordinary content-free causes of the transport-neutral
# owner entry's existing fixed source span refusal, and the private
# historical source route maps them to its established fixed
# deadline result and its content-free failure respectively.
class _HistoricalSourceDeadline(ValueError):
    """A definite observed crossing of the one original absolute
    end, where the controller has that evidence."""


class _HistoricalSourceSetup(ValueError):
    """A malformed trusted end outside the existing whole-request
    ceiling."""


def _admit_owned_historical_source(address_owner, revision_id, span_id,
                                   reader, supplied, *, end, restrictions):
    """The one genuine initial source admission under the one
    original absolute end established before any work, and the
    capture of its exact original authorization immediately after
    that admission and before any pin construction and acquisition.

    The trusted server's one original absolute source deadline,
    started before any lookup and kept the same through the
    admission, the source-only pin and the borrowed historical
    opener, within the existing whole-request ceiling: no re-derived
    relative deadline.  The definite observed crossing of the end
    before any work is the shared deadline cause, a positive
    remainder over the existing whole-request ceiling is the shared
    setup cause, and an unknown, unavailable or denied address is
    one fixed ordinary refusal before any pin acquisition.  The raw
    supplied wire bytes are cleared from this frame's own retained
    state on success and on every failure, including the preserved
    non-Exception interruption path.
    """
    try:
        # The current source checks precede all namespace work: the
        # one real fresh source-only admission is the only initial
        # source admission cycle, and its returned registered
        # immutable target and exact authorization are the only
        # intended source selection and admission - no selected
        # generation is supplied, compared or retained, and the
        # established historical checks run over the address even
        # if the current selection advances.
        if type(end) is not float or not math.isfinite(end):
            raise _HistoricalSourceSetup()
        remaining = end - time.monotonic()
        if remaining <= 0.0:
            # A definite observed request timeout before any work:
            # the controller's own end is already crossed.
            raise _HistoricalSourceDeadline()
        if not remaining <= pcs._MAX_DEADLINE_MS / 1000.0:
            raise _HistoricalSourceSetup()
        admission = psr.admit_source_span(
            address_owner, revision_id, span_id, reader, supplied,
            end=end, restrictions=restrictions)
        if type(admission) is not psr.SourceSpanAdmission:
            raise ValueError
        # The exact authorization of the one real fresh admission
        # is captured immediately after that admission and before
        # the pin construction and acquisition: the terminal checks
        # compare the live admission's authorization with this
        # original reference and its original stored end, so an
        # authorization substituted at the actual close is never
        # observed and never released under.
        authorization = admission.authorization
        return admission, authorization
    finally:
        # The raw supplied wire bytes are also cleared from this
        # shared frame's own retained state on success and on every
        # failure, including the preserved non-Exception interruption
        # path, where this frame can survive in the traceback.
        supplied = None


def _open_owned_historical_source_span(admission, originals, derived,
                                       store_root, *, owners, grants,
                                       restrictions, template_id,
                                       policy, runtime,
                                       policy_observation):
    """One actual source-only pin lifetime over the exact admitted
    target, with context-managed cleanup kept through every exit:
    the reviewed source-only pin start
    (``raw_snapshot_pin.SourceOnlyPinOwner.
    _acquire_admitted_historical_source``) over that exact
    admission, and the reviewed borrowed historical source opener
    (``private_online_source_read.read_historical_source_span_held``)
    reading the exact literal span over that actual held pin, its
    current source checks remaining bound through the exact literal
    span.  No resource ownership is transferred outward: the exact
    source span remains staged until the actual close, which the
    owner's context-managed close performs exactly once on every
    exit, a non-Exception interruption propagating by identity even
    when that close also faults ordinarily.
    """
    owner = pin.SourceOnlyPinOwner()
    span = None
    with owner:
        # The reviewed source-only pin start over the exact
        # admitted target: no selected generation is taken,
        # compared or retained, and the private historical checks
        # run over the address even if the current selection
        # advances.
        owner._acquire_admitted_historical_source(
            admission, originals, derived, store_root,
            owners=owners, grants=grants, restrictions=restrictions,
            template_id=template_id, policy=policy, runtime=runtime,
            policy_observation=policy_observation,
        )
        # The reviewed borrowed historical source opener over the
        # exact same admission and the actual held pin: the current
        # source checks remain bound through the exact literal
        # span, and the complete span is staged before its own
        # terminal observation.
        span = psr.read_historical_source_span_held(
            admission, originals, derived, store_root, owner)
    return span


def _terminal_historical_source_release(admission, authorization, end):
    """The terminal authorization and delivery cut after the actual
    close: the original nominal authorization and its stored cutoff
    checked before and after the one genuine terminal observation
    of the captured original under the original end with only the
    remaining end, keeping the final monotonic cut immediately
    before the already staged span is released.  A definite observed
    crossing of the one original end at the terminal cut or
    immediately before release is the shared deadline cause; a
    substituted authorization, a drifted stored end, an observed
    withdrawal or a latched authority is one fixed ordinary
    refusal, with the original read effects and latch preserved.
    """
    # The live admission's authorization is still the captured
    # original, and that original still carries its own stored
    # original end, with the strict clock under the one original
    # end, at the terminal observation.
    if (
        admission.authorization is not authorization
        or authorization._end != end
    ):
        raise ValueError
    if not time.monotonic() < end:
        # A definite observed request timeout at the terminal cut.
        raise _HistoricalSourceDeadline()
    # The one final genuine terminal observation of the captured
    # original under the original end, using only the remaining
    # end: an observed withdrawal or a latched authority refuses
    # with the ordinary fixed refusal, no more specific cause
    # inferred.
    if not authorization.recheck(deadline_ms=pcs._remaining_ms(end)):
        raise ValueError
    # The live admission's authorization is still the captured
    # original, and that original still carries its own stored
    # original end, immediately after the genuine terminal
    # observation, and the same one original absolute end is
    # observed one last time after the actual pin close,
    # immediately before the staged span is released: a
    # substituted authorization, a changed stored end at terminal
    # completion, or a late completion in that gap releases no
    # usable bytes.
    if (
        admission.authorization is not authorization
        or authorization._end != end
    ):
        raise ValueError
    if not time.monotonic() < end:
        # A definite observed request timeout immediately before
        # release.
        raise _HistoricalSourceDeadline()


def read_historical_source_span_owner(address_owner, revision_id, span_id,
                                      originals, derived, store_root,
                                      reader, supplied, *, end, owners,
                                      grants, restrictions, template_id,
                                      policy, runtime=None,
                                      policy_observation=None):
    """Own one exact registered historical source span end to end.

    ``address_owner`` is the explicitly constructed runtime owner of
    the bounded server-owned address registry, ``revision_id`` and
    ``span_id`` the bounded pair of the original revision and the
    existing derived span ID of the already registered immutable
    source span, ``originals`` and ``derived`` the exact verified
    stores, ``store_root`` the configured root, ``reader`` the
    trusted operator-owned reader, ``supplied`` the exact
    supplied-policy wire bytes, ``end`` the one trusted-server
    established absolute ``time.monotonic()`` float established
    before any work, and ``owners``, ``grants``, ``restrictions``,
    ``template_id``, ``policy``, ``runtime`` and
    ``policy_observation`` the same approved stores and profile of
    the fixed enriched route.

    The absolute source deadline starts before lookup and remains
    the same through the composition.  The current source checks
    precede all original work: exactly one real fresh source-only
    admission over the current source-over-registered-address gate
    is the only initial source admission cycle, and its returned
    registered immutable target and exact authorization are the only
    intended source selection and admission - no selected generation
    is supplied, compared or retained, and the established
    historical checks run over the address even if the current
    selection advances.  The reviewed source-only pin then acquires
    a single pin over the exact admitted target, and the reviewed
    borrowed historical source opener reads the exact literal span
    over that actual held pin, its current source checks remaining
    bound through the exact literal span.  The exact authorization
    of the one real fresh admission is captured immediately after
    that admission and before the pin construction and
    acquisition, and this original reference is kept through the
    official borrowed opener and the real close.  No resource
    ownership is transferred outward: the exact source span remains
    staged until the actual close, which the owner's context-managed
    close performs exactly once on every exit, a non-Exception
    interruption propagating by identity even when that close also
    faults ordinarily.  The final usable publication cut then runs
    after the actual close, the live admission's authorization
    compared against that captured original authorization and its
    original stored end with the strict clock at the terminal
    observation, the one final genuine authorization observation
    running on the captured original under the original end with
    only the remaining end, and the same live comparison, stored
    end and strict clock checks run again immediately before the
    staged span is released: an authorization substituted at the
    actual close refuses the staged span with no terminal
    observation on the substitute.  Every ordinary failure is one
    fixed content-free :class:`SourceSpanRefused` from
    ``private_online_source_read`` with no source bytes released on
    any failure; the raw supplied wire bytes are cleared from this
    entry's own retained frames on success and on every failure, and
    a non-Exception interruption object propagates by identity.
    """
    try:
        try:
            return _read_historical_source_span_owner(
                address_owner, revision_id, span_id, originals, derived,
                store_root, reader, supplied, end, owners, grants,
                restrictions, template_id, policy, runtime,
                policy_observation,
            )
        except Exception:
            # One fixed content-free refusal of the whole owned
            # historical read: no caught cause or context is
            # retained, and no source bytes, partial result or
            # diagnostic content are released; a non-Exception
            # BaseException already propagated by identity through
            # the outer span and the established pin cleanup.
            return psr._refused()
    finally:
        # The raw supplied wire bytes are cleared from this entry's
        # own retained frame on success and on every failure,
        # without changing the fixed content-free refusal or the
        # identity propagation of a non-Exception BaseException.
        supplied = None


def _read_historical_source_span_owner(address_owner, revision_id, span_id,
                                       originals, derived, store_root,
                                       reader, supplied, end, owners,
                                       grants, restrictions, template_id,
                                       policy, runtime,
                                       policy_observation):
    try:
        # The shared checked composition of this entry: the one
        # genuine initial source admission and the capture of the
        # original authorization under the one original absolute
        # end, the one actual source-only pin lifetime over the
        # exact admitted target, and the one terminal observation
        # after the actual close.
        admission, authorization = _admit_owned_historical_source(
            address_owner, revision_id, span_id, reader, supplied,
            end=end, restrictions=restrictions)
        span = _open_owned_historical_source_span(
            admission, originals, derived, store_root,
            owners=owners, grants=grants, restrictions=restrictions,
            template_id=template_id, policy=policy, runtime=runtime,
            policy_observation=policy_observation,
        )
        _terminal_historical_source_release(admission, authorization, end)
        return span
    finally:
        # The raw supplied wire bytes are also cleared from this
        # frame's own retained state on success and on every failure,
        # including the preserved non-Exception interruption path,
        # where this frame can survive in the traceback.
        supplied = None
