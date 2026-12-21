"""Private named evaluation command composition (objective 009, PAR-009).

One bounded private operation that composes the reviewed named
evaluator owners into the actual ``raggedized evaluate`` command:
the one bounded original end, the genuine named input load, the
caller-held initial resource setup, the caller-held guarded expected
selected pin acquisition, the genuine unstarted resident preparation
and its real fixed entry, the one guarded graded cohort execution and
the one real guarded publication of the actual returned owning grade
report.  This lane adds no public API and no alternate runtime
dependency; the lower grant, admission, store, pin, resident, grade
and publisher gates already run inside their owning modules and are
not duplicated here - the command performs the orchestration
handoffs, observes the known owner and publisher states, and
delivers the fixed content-free receipt.  The full hosted
invocation and the materialized fixture have separate owners.

Safety structure:

1. one bounded original end: the exact finite float monotonic end is
   established with the existing 30-second ceiling before the named
   load's first read and passed unchanged to every owner; the
   cooperative end is checked after the retained owners and before
   any usable result, and a final check against the same original
   end gates the normal result - no fresh grace period is granted
   and required cleanup continues after expiry;
2. each owner is called once in the reviewed order: the genuine
   named load, the one empty owner held before setup, the one real
   pin owner held before its guarded expected selected acquisition
   over the exact owner's admission and stores and the actual
   declared snapshots root, the genuine unstarted resident
   preparation retained before its real fixed entry, the guarded
   graded cohort with the exact admission, pin, dataset, plan wire,
   cohort, encoder identities, gold IDs, configuration, budgets and
   live resident, and the guarded publication of the actual
   returned report into the declared reports root - no
   ordinary-context fallback, no duplicate acquisition and no
   repeated transaction;
3. the enclosing operation attempts the acquired owners' real close
   methods independently in reverse acquisition order - the
   retained resident encoder, the pin owner and the resource owner:
   one attempt's failure never suppresses the other attempts, the
   actual first non-ordinary interruption keeps its identity
   regardless of earlier ordinary or later cleanup faults, the
   first ordinary close fault is observed, and the truthful release
   state comes from the owners' own contract fields, never assumed;
4. the publisher's typed result or refusal carries the observed
   Publication and Cleanup states: a durable transaction followed
   by denied command delivery retains DURABLE, a known or uncertain
   ongoing release suppresses normal delivery and remains PENDING,
   and a prepublication refusal has NOT_PUBLISHED when observation
   truly establishes it;
   for a present held store the CLEAN decision additionally uses
   the store's actual close and pending contract, so an unbookkept
   close-entry fault cannot masquerade as an untouched slot;
5. the fixed ordinary failure handling and the retained frame
   exclude raw or data-bearing context: the successful stdout
   carries only the outcome, durability and cleanup fixed values,
   an ordinary refusal has empty stdout and fixed coarse stderr
   with the publication and cleanup states when the command has
   observed them, duration, score, identity, report bytes,
   filesystem paths and exception details never reach the CLI
   output, and the retained frame clears every local owned
   reference on every exit;
6. ``BaseException`` subclasses keep their actual first
   interruption identity unchanged.

Bounded local focused unit tests only; the genuine hosted
invocation and the materialized fixture have separate owners.
"""

from __future__ import annotations

import json
import sys
import time

from . import private_evaluate_plan as plan_module
from . import private_evaluate_resources as resource_module
from . import private_evaluate_resident as resident_module
from . import private_report_publication as publication_module
from . import raw_snapshot_pin as pin_module
from . import source_cohort_runner as cohort_runner

__all__ = ("run_command",)

_OK = 0  # the CLI's EXIT_OK
_ISSUES = 1  # the CLI's EXIT_ISSUES
_DEADLINE_SECONDS = 30.0  # the existing named-evaluation ceiling
_REFUSED = "evaluation refused"


class _LateResult(Exception):
    """Internal refusal marker; never escapes the operation boundary."""

    __slots__ = ()


def _held_store_release_pending(state, store):
    """Decide one held store slot's release state for the cleanup.

    The owner's bookkept state or the store's actual close and
    pending contract keeps the cleanup PENDING while a present held
    store remains open or uncertain; the store reference stays local
    to this helper and never enters the operation's retained frame.
    """
    if state in ("pending", "refused"):
        return True
    if store is not None and (not store._closed or store._pending):
        return True
    return False


def run_command(declaration_path, plan_id, snapshot_id):
    """Run one bounded named evaluation. Returns the process exit code.

    Over the explicitly selected trusted local declaration, the exact
    commanded plan ID and the expected snapshot ID, establishes the
    one bounded original end with the existing 30-second ceiling
    before the named load's first read, and composes the reviewed
    named evaluator owners in the reviewed order: the genuine named
    input load, the caller-held initial resource setup, the
    caller-held guarded expected selected pin acquisition, the
    genuine unstarted resident preparation retained before its real
    fixed entry, the one guarded graded cohort execution and the one
    real guarded publication of the actual returned owning grade
    report into the declared reports root while all necessary owners
    are held.  Every owner is called once; the lower grant,
    admission, store, pin, resident, grade and publisher gates
    already run inside their owning modules.  The enclosing
    operation attempts the acquired owners' real close methods
    independently in reverse acquisition order (resident encoder,
    pin owner, resource owner), keeps the actual first non-ordinary
    interruption by identity, observes the truthful release state
    from the owners' own contract fields, the held stores' actual
    close and pending contract and the publisher's typed states,
    and delivers the fixed content-free receipt: the
    successful stdout has only the outcome, durability and cleanup
    fixed values, and an ordinary refusal has empty stdout and fixed
    coarse stderr with the publication and cleanup states when the
    command has observed them.  Duration, score, identity, report
    bytes, filesystem paths and exception details never reach the
    CLI output; the retained frame clears every local owned
    reference on every exit, and ``BaseException`` subclasses keep
    their actual first interruption identity unchanged.
    """
    # The one bounded original end: the existing 30-second ceiling,
    # established before the named load's first read and never reset
    # or extended.
    end = time.monotonic() + _DEADLINE_SECONDS
    named_input = None
    concordance = None
    declaration = None
    resource_owner = None
    pin_owner = None
    resident_owner = None
    report = None
    receipt = None
    primary = None
    try:
        # The genuine named input load under the original end.
        named_input = plan_module.load(declaration_path, plan_id, snapshot_id, end)
        concordance = named_input.concordance
        declaration = concordance.declaration
        # Hold the one empty owner before setup.
        resource_owner = resource_module.new_owner(end)
        resource_owner = resource_module.setup(
            resource_owner, named_input, concordance
        )
        # Hold one real pin owner before its guarded expected
        # selected acquisition over the exact owner's admission and
        # stores and the actual declared snapshots root.
        pin_owner = pin_module.PinOwner()
        pin_owner._acquire_guarded_expected_selected_data(
            resource_owner._admission,
            resource_owner._original,
            resource_owner._derived,
            declaration.snapshots,
            concordance.snapshot_id,
            concordance.generation,
            end=end,
        )
        # Only a genuinely successful selected acquisition prepares
        # one exact unstarted resident; retain that owner before its
        # real fixed entry.
        resident_owner = resident_module.prepare(named_input, concordance, end)
        resident_owner._enter_fixed_end()
        # The cooperative end is checked after the retained owners
        # and before any usable result; required cleanup continues
        # after expiry and no fresh grace period is granted.
        if time.monotonic() >= end:
            raise _LateResult()
        # The one guarded graded cohort execution with the exact
        # admission and pin, the named dataset and plan wire, the
        # closed cohort and ordered encoder identities, the
        # declaration's gold IDs, configuration and budgets, and the
        # live resident.
        report = cohort_runner._current_graded_cohort(
            resource_owner._admission,
            pin_owner,
            named_input.dataset,
            concordance.plan_wire,
            concordance.cohort,
            concordance.encoder_identities,
            declaration.gold_ids,
            declaration.config,
            declaration.source_budget,
            declaration.grade_budget,
            resident_owner,
        )
        # Publish the actual returned owning grade report once while
        # all necessary owners are held.
        receipt = publication_module._publish_current(
            report, directory=declaration.reports
        )
    except BaseException as exc:
        primary = exc
    # The enclosing operation attempts the acquired owners' real
    # close methods independently in reverse acquisition order: the
    # retained resident encoder, the pin owner and the resource
    # owner.  One attempt's failure never suppresses the other
    # attempts; the actual first non-ordinary interruption keeps
    # its identity regardless of earlier ordinary or later cleanup
    # faults, and the first ordinary close fault is observed.
    close_fault = None
    first_interrupt = primary if not isinstance(primary, Exception) else None
    if resident_owner is not None:
        try:
            resident_owner.close()
        except BaseException as exc:
            if not isinstance(exc, Exception):
                if first_interrupt is None:
                    first_interrupt = exc
            elif close_fault is None:
                close_fault = exc
    if pin_owner is not None:
        try:
            pin_owner.close()
        except BaseException as exc:
            if not isinstance(exc, Exception):
                if first_interrupt is None:
                    first_interrupt = exc
            elif close_fault is None:
                close_fault = exc
    if resource_owner is not None:
        try:
            resource_owner.close()
        except BaseException as exc:
            if not isinstance(exc, Exception):
                if first_interrupt is None:
                    first_interrupt = exc
            elif close_fault is None:
                close_fault = exc
    # The observed publication and cleanup states.  A prepublication
    # refusal has NOT_PUBLISHED when observation truly establishes
    # that the guarded publication never delivered; a durable
    # transaction followed by denied command delivery retains
    # DURABLE; the publisher's typed refusal carries its observed
    # states; and the truthful release state comes from the owners'
    # own contract fields, never assumed.
    if isinstance(primary, publication_module.PublicationError):
        publication = primary.publication
        publisher_cleanup = primary.cleanup
    elif receipt is not None:
        publication = receipt.durability
        publisher_cleanup = receipt.cleanup
    else:
        publication = publication_module.Publication.NOT_PUBLISHED
        publisher_cleanup = None
    cleanup = publication_module.Cleanup.CLEAN
    if publisher_cleanup is publication_module.Cleanup.PENDING:
        cleanup = publication_module.Cleanup.PENDING
    if resident_owner is not None and resident_owner._state != "closed":
        cleanup = publication_module.Cleanup.PENDING
    if pin_owner is not None and pin_owner.state != "CLOSED":
        cleanup = publication_module.Cleanup.PENDING
    # The resource owner's None tracking marks an untouched slot; for
    # a present store the CLEAN decision uses the owner's bookkept
    # state and the store's actual close and pending contract, so an
    # unbookkept close-entry fault cannot masquerade as an empty slot
    # while a held store remains open or uncertain; the decision
    # keeps the store reference helper-local, out of the retained
    # frame.
    if resource_owner is not None and (
        _held_store_release_pending(
            resource_owner._original_state, resource_owner._original
        )
        or _held_store_release_pending(
            resource_owner._derived_state, resource_owner._derived
        )
    ):
        cleanup = publication_module.Cleanup.PENDING
    release_observed = (
        resource_owner is not None
        or pin_owner is not None
        or resident_owner is not None
        or publisher_cleanup is not None
    )
    # The actual first non-ordinary interruption is preserved before
    # any stdout or stderr, even when a close had completed releasing
    # its owner before raising: a clean state never incorrectly
    # permits success and no write fault replaces the interruption.
    if first_interrupt is not None:
        interrupt = first_interrupt
        first_interrupt = None
        primary = None
        # Clear the local owned references before the interruption.
        named_input = concordance = declaration = None
        resource_owner = pin_owner = resident_owner = None
        report = receipt = None
        close_fault = None
        raise interrupt
    # The normal result requires known clean completion, a genuinely
    # successful publisher receipt, and a final check against the
    # same original end.
    if (
        primary is None
        and receipt is not None
        and close_fault is None
        and cleanup is publication_module.Cleanup.CLEAN
        and time.monotonic() < end
    ):
        # One structured receipt document with the three fixed
        # values, consistent with the existing CLI's structured
        # output.
        document = {
            "outcome": receipt.outcome.value,
            "durability": receipt.durability.value,
            "cleanup": cleanup.value,
        }
        sys.stdout.write(json.dumps(document, indent=2, sort_keys=True) + "\n")
        # Clear the local owned references on the normal exit.
        named_input = concordance = declaration = None
        resource_owner = pin_owner = resident_owner = None
        report = receipt = primary = close_fault = None
        return _OK
    sys.stderr.write(_REFUSED + "\n")
    sys.stderr.write("publication=" + publication.value + "\n")
    if release_observed:
        sys.stderr.write("cleanup=" + cleanup.value + "\n")
    # Clear the local owned references on the refused exit; the
    # ordinary refusal and every replaced ordinary fault stay
    # private.
    named_input = concordance = declaration = None
    resource_owner = pin_owner = resident_owner = None
    report = receipt = None
    close_fault = None
    primary = None
    return _ISSUES
