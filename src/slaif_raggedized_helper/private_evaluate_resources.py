"""Private named evaluation initial resource setup (objective 009, PAR-009).

One bounded private operation over the exact admitted NamedInput and
PlanConcordance (ARCH 13.3-13.4/20.2/A23/A24 boundary, provenance H
activated MVP, A architecture, E the named evaluator lacks one owned
initial setup, I the exact named resource source audit): it composes
the genuine fixed-end policy admission and the exact existing-only
OriginalStore and derived Store opens under the one exact finite
absolute monotonic end within the existing 30-second ceiling, and
returns the caller-held narrow private owner with an explicit close
and context-manager contract.  This lane adds no public API and no
alternate runtime dependency; pin creation or acquisition, full
snapshot or source reads, encoder, cohort, output, CLI and
publication are later scope.

The genuine reader is constructed from the trusted declaration.policy
root, and the distinct declaration.supplied reference is read by the
existing fixed policy adapter (the trusted-file evaluate-supplied_bytes
lifecycle adapter over the genuine nominal fixed-end policy request);
the policy stays the existing nominal admission and carries no raw
supplied value.  The exact existing-only store opens read only the
store namespace metadata through the approved helpers, and no store
content, pin, snapshot, encoder, cohort, output, CLI or publication
work happens here.

The caller creates one empty owner before calling the one setup
operation and holds the exact owner through every failure: the
ordinary refusal, the first interruption, a retryable known-open
close and the uncertain close.  The setup operation carries the exact
same acquired stores into the caller-held owner and returns the same
owner on success, so recovery never depends on exception attribute
writes and a store that a failed close left known-open always remains
reachable by the normal owning caller for a supported eventual known
release.

Safety structure:

1. the actual nominal records are gated before setup: the exact
   ``NamedInput`` and ``PlanConcordance`` types with the concordance
   retained by identity inside the input, the held owner's exact type
   and unclaimed state, and the one exact finite float original end
   with positive remaining time at most 30 seconds and at least the
   existing 1 ms reader floor, all before any reader or filesystem
   work; the end's exact finite float form is admitted when the
   caller creates the empty owner;
2. the caller-held owner is established before acquisition, is
   claimed by the setup operation before initial acquisition so a
   second or reentrant setup is refused before it changes the owner
   or invokes its teardown, and carries the genuine policy admission
   and the exact acquired stores, so the independent release path
   reuses the owner's existing teardown behavior for successful and
   failed setup alike;
3. the exact genuine policy admission precedes opening either store,
   so an actual ordinary policy refusal produces zero store opens and
   zero store descriptor work;
4. the same original end is observed after every actual phase return
   (the policy admission, each store open) and before the usable
   owner, so a late real phase suppresses the usable setup and gives
   zero later work;
5. every failure releases each acquired store independently through
   the stores' existing ownership contracts (the later-acquired
   derived store first), observes the earliest non-ordinary failure
   identity, keeps the truthful pending state under a known or
   uncertain close, and a store that a failed close left known-open
   remains reachable by the caller who already holds the exact owner
   for a supported eventual known release through the owner's
   existing teardown behavior and the stores' existing close
   contracts;
6. the caller-held narrow private owner holds only the policy
   admission, the two existing-only stores and the original end; it
   accepts no raw supplied value from its caller and emits none
   (fixed redacted repr, and no path, identifier or bytes in any
   field);
7. the retained operation frame is cleared of every provisional
   input, the caller record references and the owner reference on
   success and on every failure, and the owner's own teardown frame
   leaves no store or owner reference behind when a release identity
   propagates;
8. every ordinary refusal normalizes to the one fixed content-free
   :class:`NamedResourceSetupError` with explicit cause and context
   suppression; the actual first non-Exception interruption keeps
   its identity and is never replaced by a later ordinary cleanup
   fault.

Synthetic hosted tests only: isolated owned fixtures, no live data,
no service, no canonical resource and no production hook.
"""

from __future__ import annotations

import math
import time

from . import derived_store as derived_module
from . import private_evaluate_supplied as credential_adapter
from . import private_evaluate_plan as plan_module
from . import private_policy_capture as policy_capture
from . import source_admission as source_module
from .private_evaluate_declaration import NamedDeclaration

__all__ = ("NamedResourceSetupError", "new_owner", "setup")

_ERROR_MESSAGE = "private named evaluation resource setup refused"
_MAX_WINDOW_SECONDS = 30.0  # the existing named-evaluation ceiling
_MIN_FLOOR_SECONDS = 0.001  # the existing 1 ms reader floor


class NamedResourceSetupError(ValueError):
    """Fixed, input-free private named resource setup refusal."""

    __slots__ = ()

    def __init__(self):
        super().__init__(_ERROR_MESSAGE)


class _Failure(Exception):
    """Internal refusal marker; never escapes a public boundary."""


def _check(value):
    if not value:
        raise _Failure()


def _tick(end):
    # Cooperative monotone checkpoint against the one pre-admitted
    # original end; not a guaranteed kernel I/O timeout claim.
    if time.monotonic() >= end:
        raise _Failure()


def _gate_records(named_input, concordance):
    # The actual nominal records before setup: the exact NamedInput
    # and PlanConcordance types with the concordance retained by
    # identity inside the input, so the declaration references used
    # for the reader and the store opens come from the one actual
    # admitted declaration.
    _check(type(named_input) is plan_module.NamedInput)
    _check(type(concordance) is plan_module.PlanConcordance)
    _check(named_input.concordance is concordance)
    declaration = concordance.declaration
    _check(type(declaration) is NamedDeclaration)
    return declaration


def _gate_end(end):
    # The one exact finite absolute monotonic end within the existing
    # 30-second ceiling, with at least the existing 1 ms reader floor
    # of remaining time, before any reader or store work.
    _check(type(end) is float and math.isfinite(end))
    remaining = end - time.monotonic()
    _check(0.0 < remaining <= _MAX_WINDOW_SECONDS)
    _check(remaining >= _MIN_FLOOR_SECONDS)


class _NamedResourceOwner:
    """Factory-only narrow private owner over the held resources.

    The caller creates one empty owner before calling the one setup
    operation and holds the exact owner through every failure.  It
    starts empty and carries the genuine policy admission, the exact
    existing-only OriginalStore, the exact existing-only derived
    Store and the original end as the phases succeed.  It accepts no
    raw supplied value from its caller and emits none; its repr is
    fixed and redacted.
    """

    __slots__ = (
        "_admission",
        "_original",
        "_derived",
        "_end",
        "_closed",
        "_original_state",
        "_derived_state",
    )

    def __init__(self, *_args, **_kwargs):
        raise NamedResourceSetupError()

    @classmethod
    def _create(cls, end):
        owner = object.__new__(cls)
        object.__setattr__(owner, "_admission", None)
        object.__setattr__(owner, "_original", None)
        object.__setattr__(owner, "_derived", None)
        object.__setattr__(owner, "_end", end)
        object.__setattr__(owner, "_closed", False)
        object.__setattr__(owner, "_original_state", None)
        object.__setattr__(owner, "_derived_state", None)
        return owner

    def __repr__(self):
        return "NamedResourceOwner(<redacted>)"

    def __enter__(self):
        return self

    def __exit__(self, typ, value, tb):
        # First-interruption priority: an earlier interruption from
        # the with body keeps its identity over a later close fault,
        # while a close-only failure still propagates.
        try:
            self.close()
        except BaseException as exc:
            if value is None or isinstance(value, Exception) and not isinstance(exc, Exception):
                raise
        return False

    def close(self):
        """One teardown pass over every held store, independently.

        Each held store's existing ownership contract is re-entered
        (the later-acquired derived store first); a failure of one
        attempt never suppresses the attempt of the other, and the
        descriptor attempts reuse the stores' existing owner behavior.
        The truthful per-store state is observed from the stores' own
        contract fields under a known or uncertain close.  The earliest
        non-ordinary failure identity propagates; otherwise the
        earliest ordinary close failure is reported by identity.  A
        fully clean pass releases the admission, which has no release
        contract of its own, and a repeat pass re-enters each store's
        existing repeat contract (a clean repeat is a no-op, a pending
        repeat re-reports pending, a still-open store completes its
        known release, and no descriptor is touched twice).  A raised
        release identity leaves the retained frame without the
        loop-owned store references or the owner reference.
        """
        ordinary = None
        interrupt = None
        state_name = None
        store = None
        failed = False
        for state_name, store in (
            ("_derived_state", self._derived),
            ("_original_state", self._original),
        ):
            if store is None:
                continue
            failed = False
            try:
                store.close()
            except BaseException as exc:
                failed = True
                if not isinstance(exc, Exception) and interrupt is None:
                    interrupt = exc
                elif isinstance(exc, Exception) and ordinary is None:
                    ordinary = exc
            # The truthful pending state under a known or uncertain
            # close, observed from the store's own ownership contract.
            object.__setattr__(
                self,
                state_name,
                "pending" if store._pending else ("refused" if failed else "clean"),
            )
        object.__setattr__(self, "_closed", True)
        if interrupt is None and ordinary is None:
            # The store release is known clean: the admission has no
            # release contract of its own and is released now that the
            # owner no longer needs it; the store owners are
            # preserved while any release bookkeeping remains, and a
            # clean pass leaves nothing pending.
            object.__setattr__(self, "_admission", None)
            return
        # The release identity propagates from this frame: the
        # loop-owned store references and the owner reference leave
        # the retained frame with it.
        state_name = None
        store = None
        failed = False
        self = None
        if interrupt is not None:
            raise interrupt
        raise ordinary


def new_owner(end):
    """Establish the empty narrow owner for one setup operation.

    The caller creates one empty owner before calling the one setup
    operation and holds the exact owner through every failure: the
    ordinary refusal, the first interruption, a retryable known-open
    close and the uncertain close.  The one exact finite absolute
    monotonic end is admitted before the owner exists; the
    remaining-time window is gated again at setup entry, before any
    reader or filesystem work.  The owner is factory-only and
    non-instantiable by direct construction, and it is single-use:
    the setup operation claims it before initial acquisition, a
    second or reentrant setup is refused before it changes the owner
    or invokes its teardown, and the explicit close is the release
    of the claimed owner.
    """
    if not (type(end) is float and math.isfinite(end)):
        raise NamedResourceSetupError() from None
    return _NamedResourceOwner._create(end)


def setup(owner, named_input, concordance):
    """Set up the named evaluator's initial owned resources.

    Over the caller-held empty owner and the exact admitted
    NamedInput and PlanConcordance, holds the genuine policy
    admission, the exact existing-only OriginalStore and the exact
    existing-only derived Store, and returns the same owner on
    success.  The actual nominal records, the held owner's exact type
    and single-use state, and the one exact finite absolute monotonic
    end within the existing 30-second ceiling are gated before setup;
    the owner is claimed before initial acquisition, so a second or
    reentrant setup is refused before it changes the owner or invokes
    its teardown; the owner carries the exact same acquired stores
    into the independent release path, so the owner's existing
    teardown behavior is reused for successful and failed setup
    alike and the caller holds the exact owner through every
    failure.  The genuine
    reader is constructed from the trusted declaration.policy root
    and the distinct declaration.supplied reference is admitted by
    the existing fixed policy adapter, so the exact genuine policy
    admission precedes opening either store.  The same original end
    is observed after every actual phase return and before the usable
    owner.  Every ordinary refusal normalizes to the one fixed
    content-free refusal with explicit cause and context suppression;
    the actual first non-Exception interruption keeps its identity
    unchanged; and a store that a failed close left known-open
    remains reachable by the caller who already holds the exact owner
    for a supported eventual known release.
    """
    error = None
    release_error = None
    claimed = False
    end = None
    declaration = None
    reader = None
    try:
        try:
            # Gate the held owner and the actual nominal records and
            # the original end before setup.
            _check(type(owner) is _NamedResourceOwner)
            _check(not owner._closed)
            declaration = _gate_records(named_input, concordance)
            end = owner._end
            _gate_end(end)
            # Claim the owner before initial acquisition: a second or
            # reentrant setup is refused before it changes the owner
            # or invokes its teardown.
            object.__setattr__(owner, "_closed", True)
            claimed = True
            # The exact genuine policy admission precedes opening
            # either store: the genuine reader over the trusted policy
            # root and the distinct supplied reference, both through
            # the existing fixed policy adapter.
            reader = policy_capture.PolicyCaptureReader(declaration.policy)
            owner._admission = credential_adapter._evaluate_supplied_file_fixed_end(
                reader, declaration.supplied, end=end
            )
            # The same original end is observed after the actual
            # policy phase return, before the first store open.
            _tick(end)
            # The exact existing-only original store: namespace
            # metadata only.
            owner._original = source_module.OriginalStore._open_existing(
                declaration.originals, end=end
            )
            _tick(end)
            # The exact existing-only derived store: namespace
            # metadata only.
            owner._derived = derived_module.Store._open_existing(
                declaration.derived, end=end
            )
            _tick(end)
            # The identical original end is observed after the actual
            # phase returns and before the usable owner.
            _tick(end)
            return owner
        except BaseException as exc:
            error = exc
        # Suppress the usable setup and release every acquired store
        # through the owner's own teardown behavior: independent
        # attempts, the truthful pending state under a known or
        # uncertain close, and the earliest non-ordinary failure
        # identity.  A refused second or reentrant setup claimed
        # nothing, so it changes the owner and invokes no teardown.
        if claimed:
            try:
                owner.close()
            except BaseException as exc:
                release_error = exc
        if not isinstance(error, Exception):
            # The actual first setup interruption keeps its identity
            # over every later release fault, ordinary or not.
            raise error
        if release_error is not None and not isinstance(release_error, Exception):
            # No earlier non-ordinary setup fault: the earliest
            # non-ordinary release failure identity propagates.
            raise release_error
        # Raised after the routine-exception handler has left, so this
        # boundary does not retain any caught error as cause or
        # context; an ordinary release fault never replaces the fixed
        # refusal.
        raise NamedResourceSetupError() from None
    finally:
        # Release the transient owned references and the caller
        # record references from this operation's own retained frame
        # on success and on every failure.
        owner = None
        named_input = None
        concordance = None
        declaration = None
        reader = None
        end = None
        error = None
        release_error = None
        claimed = None
