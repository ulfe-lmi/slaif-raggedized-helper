"""Bounded operator entry for the first contextualize command.

Order PAR-010-CONTEXTUALIZE-COMMAND-A (ARCHITECTURE 8.2-8.4, 10.1-10.4,
17, 20.2, 21.1): the shipped bounded command input, the established
typed configuration over the named-reader bounded regular config
capture, the selected zero-HTTP annotation route, the verified bundle
owner, the trusted command reconstruction, the explicit writable output
store and the owned annotation resume are composed into one operator
command:

- the explicit construction selection selects the exact shipped entry
  triple before any read: the omitted selection and explicit
  whole_parent keep the established v2 whole-parent input,
  reconstruction and owned resume, and explicit
  section_plus_references selects the shipped v3 section input (schema
  2 with section_view_fingerprint), reconstruction and owned resume;
  the selection never falls back to another construction, and both
  selections run the same bounded lifecycle below with the same fixed
  receipt;
- one monotonic end is established at command entry and used through
  every phase (declaration and plan capture, bounded regular config
  capture, typed configuration, route preparation, verified bundle
  admission, reconstruction, output ownership and resume); the caller
  end is checked before later work and is never extended or reset;
- the declared route is selected over the actual admitted
  configuration with its exact JSON-capable identity and the selected
  route's actual output reserve retained (the configured gateway
  reserve or the explicit direct operator limit); preparation spends
  no allowance and observes no transport, and direct stays within the
  existing explicitly configured private offline diagnostic mode;
- coherent full-parent input admission, the supplied current
  grants/restrictions, the exact stored bundle, the plan, the
  generation parameters and the unchanged policy/runtime must agree
  (the named entry checks, the verified bundle scope, the pure worker
  admission inside the reconstruction and the resume's own no-retry
  gates) before a durable job is opened or any transport is invoked;
- the four pinned roots are admitted as actual pre-existing
  directories with pairwise distinct real identities (the resolved
  real path plus the stat device/inode pair) before any owner opens,
  so an exact match or an alias of an existing root identity is
  refused independently of path string identity, and the writable
  output and journal stay out of the read roots;
- the source owners stay read-only and the explicit writable output
  store and the journal are separate; release runs in reverse order
  and only this command's own explicitly captured body interruption
  and close fault take part in the fixed first-interruption
  priority: the actual first non-ordinary interruption (body or
  release) keeps its identity through later ordinary or non-ordinary
  release faults, an ordinary release fault with no body
  interruption is the fixed store issue exit, a refused read-owner
  release reported by the verified bundle owner is incomplete
  cleanup, and an already verified observation (the yielded outcome
  or the deadline's partial facts) is retained in the safe receipt
  with the available route and usage facts;
- the fixed status vocabulary (declaration, config, output, route,
  deadline, bundle, rebuild, store, resume) applies to ordinary
  failures and to the end observed expired at the final read or
  across the normal owned release, with one fixed content-free
  machine receipt and fixed exit meanings: the verified path,
  durability, the separate resume adapter
  invocation count from actual attempted template work, model-related
  transport, known responses, definite pre-dispatch failures and
  ambiguous dispatches, the observed optional usage counters with
  unavailable values represented as null, and opaque exact
  job/locator identities only where their nominal held form has been
  verified.  No network URL, path, source, supplied reference bytes,
  exception message or response text enters the receipt; retained
  raw-only and uncertain attempts stay visible with no implicit retry.
  No implicit plan creation, fallback, retry or config discovery
  exists anywhere in this entry, and actual model executions stay
  unavailable.
"""

from __future__ import annotations

import json
import math
import os
import stat
import sys
import time

from . import context_bundle_inputs as cbi
from . import context_command_builder as ccb
from . import context_command_input as cci
from . import context_generation as cg
from . import context_model_route as cmr
from . import context_resume as cr
from . import context_worker as cw
from . import derived_store
from . import private_evaluate_input_file as input_file
from .config import RaggedizedConfig

__all__ = ("run_command",)

_EXIT_OK = 0
_EXIT_ISSUES = 1
#: The existing 30-second input/verified-bundle bound: the named reader
#: admits at most this much remaining time per read.
_MAX_DEADLINE_SECONDS = 30.0

_CODE_DECLARATION = "declaration"
_CODE_CONFIG = "config"
_CODE_OUTPUT = "output"
_CODE_ROUTE = "route"
_CODE_DEADLINE = "deadline"
_CODE_BUNDLE = "bundle"
_CODE_REBUILD = "rebuild"
_CODE_STORE = "store"
_CODE_RESUME = "resume"

#: The explicit construction selection admitted by this entry.
_CONSTRUCTION_WHOLE_PARENT = "whole_parent"
_CONSTRUCTION_SECTION = "section_plus_references"


class _CommandRefusal(Exception):
    """Internal fixed-code ordinary refusal (never escapes the module)."""

    __slots__ = ("code",)

    def __init__(self, code):
        super().__init__(code)
        self.code = code


def _admit_deadline(deadline_seconds):
    """Positive finite deadline within the existing 30-second bound."""
    if (
        type(deadline_seconds) is not float
        or not math.isfinite(deadline_seconds)
        or not 0.0 < deadline_seconds <= _MAX_DEADLINE_SECONDS
    ):
        raise _CommandRefusal(_CODE_DEADLINE)


def _admit_construction(construction):
    """The explicit construction selection, or the established v2 default.

    The omitted selection and explicit ``whole_parent`` select the
    shipped v2 whole-parent input loader, reconstruction and owned
    resume; explicit ``section_plus_references`` selects the shipped
    v3 section counterparts (schema 2 with
    ``section_view_fingerprint``, v3 section plan, section
    reconstruction and section owned resume).  Every provided
    selection must have the exact ``str`` type before any equality or
    entry selection: a ``str`` subclass and every other value
    (including a value whose equality fails) refuse before the end is
    established and before any read or loader observation with the
    fixed declaration code, and a selection never falls back to
    another construction.
    """
    if construction is not None and type(construction) is not str:
        raise _CommandRefusal(_CODE_DECLARATION)
    if construction is None or construction == _CONSTRUCTION_WHOLE_PARENT:
        return (
            cci.load_command_input,
            ccb.rebuild_command,
            cr.owned_annotation_resume,
        )
    if construction == _CONSTRUCTION_SECTION:
        return (
            cci.load_section_command_input,
            ccb.rebuild_section_command,
            cr.owned_section_annotation_resume,
        )
    raise _CommandRefusal(_CODE_DECLARATION)


def _real_under(child, parent):
    return child == parent or child.startswith(parent + os.sep)


def _root_identity(root):
    """The actual identity of one pinned root.

    The resolved real path plus the stat device/inode pair of the
    existing directory; a missing root or a non-directory is not an
    admitted identity.
    """
    resolved = os.path.realpath(root)
    st = os.stat(resolved)
    if not stat.S_ISDIR(st.st_mode):
        raise ValueError
    return resolved, (st.st_dev, st.st_ino)


def _roots_admitted(original, bundle, output, journal):
    """All four pinned roots admitted before any owner opens.

    Every root must resolve to an actual pre-existing directory; no
    two roots may share the same real identity (exact match or alias,
    independent of path string identity); and no root may sit under
    another, so the writable output and journal stay out of the read
    roots.  The declaration paths already satisfy the existing bounded
    absolute reference grammar.
    """
    try:
        roots = [_root_identity(root) for root in (original, bundle, output, journal)]
    except (OSError, ValueError):
        return False
    for index, (resolved, ident) in enumerate(roots):
        for other_index, (other_resolved, other_ident) in enumerate(roots):
            if other_index == index:
                continue
            if ident == other_ident:
                return False
            if _real_under(resolved, other_resolved) or _real_under(other_resolved, resolved):
                return False
    return True


def _release_store(store):
    """The reverse-order output store release.

    The actual output store close can report an ordinary StoreError or
    OSError, or a non-ordinary interruption; the fault propagates to
    the caller, where the fixed first-interruption priority applies
    and the genuine incomplete cleanup state is recorded.
    """
    if store is not None:
        store.close()
    return "clean"


def _usage_document(usage):
    """The observed optional usage counters; unavailable stays null.

    Every observed optional field survives serialization, including the
    prefill and cache-hit counts; missing counts remain null and are
    never invented as zero.
    """
    if usage is None:
        return None
    return {
        "input_tokens": usage.input_tokens,
        "output_tokens": usage.output_tokens,
        "prefill_tokens": usage.prefill_tokens,
        "cache_hit_tokens": usage.cache_hit_tokens,
    }


def _receipt(outcome, boundary, cleanup):
    """The one fixed content-free machine receipt.

    The genuine cleanup state stays visible; an unobserved cleanup
    stays null and is never invented as clean.
    """
    return {
        "outcome": "complete" if outcome.durable_status == "COMPLETE" else "retained",
        "resume_path": outcome.path,
        "durable_status": outcome.durable_status,
        "job_id": outcome.job_id,
        "container_id": outcome.container_id,
        "adapter_invocations": outcome.adapter_invocations,
        "actual_model_executions": "unavailable",
        "usage": _usage_document(outcome.usage),
        "outer_end_expired": outcome.outer_end_expired,
        "cleanup": cleanup,
        "boundary": None if boundary is None else {
            "attempted_template_work": boundary.attempted_template_work,
            "attempted_model_calls": boundary.attempted_model_calls,
            "pre_dispatch_failures": boundary.pre_dispatch_failures,
            "known_responses": boundary.known_responses,
            "ambiguous_dispatches": boundary.ambiguous_dispatches,
            "remaining_dispatches": boundary.remaining_dispatches,
        },
    }


def _print_receipt(observed, boundary, cleanup):
    """The one fixed content-free machine receipt on stdout."""
    json.dump(_receipt(observed, boundary, cleanup), sys.stdout,
              indent=2, sort_keys=True)
    sys.stdout.write("\n")


def _refuse(code, cleanup):
    """The one fixed coarse refusal line on stderr."""
    line = "contextualize refused: " + code
    if cleanup is not None:
        line += " cleanup=" + cleanup
    print(line, file=sys.stderr)


def run_command(declaration_path, job_id, deadline_seconds,
                construction=None) -> int:
    """One bounded named annotation job over the declaration.

    ``construction`` is the explicit construction selection: the
    omitted selection and explicit ``whole_parent`` keep the
    established v2 whole-parent route, and explicit
    ``section_plus_references`` selects the shipped v3 section route
    (schema 2 section declaration with
    ``section_view_fingerprint``, v3 section plan, section
    reconstruction and section owned resume); any other selection
    refuses before any read, and neither selection falls back to the
    other.  Both selections run the same bounded lifecycle with the
    same fixed receipt below.

    Returns the fixed exit meaning: 0 for the one fixed content-free
    machine receipt (complete or honestly retained durable
    observations), 1 for the bounded issue exits with one fixed coarse
    refusal line on stderr: a fixed status vocabulary failure, an
    ordinary release fault with the last facts retained, or the end
    observed expired at the final read or across the normal owned
    release.  Ordinary failures map to the closed fixed status
    vocabulary; the body interruption is captured explicitly by this
    command, so the actual first non-ordinary interruption (body or
    release) keeps its identity, and an already verified observation
    (the yielded outcome or the deadline's partial facts) is retained
    in the fixed machine receipt through an ordinary refusal or
    release fault, with the safe transport facts the selected client
    observed.
    """
    code = None
    cleanup = None
    store = None
    outcome = None
    boundary = None
    client = None
    partial = None
    end = None
    close_fault = None
    try:
        _admit_deadline(deadline_seconds)
        # The explicit construction selection (or the established v2
        # default), admitted before the end is established and before
        # any read.
        load_input, rebuild, resume_entry = _admit_construction(construction)
        # The one monotonic end at command entry, used through
        # everything and never reset.
        end = time.monotonic() + deadline_seconds
        ci = load_input(declaration_path, job_id, end)
        if not time.monotonic() < end:
            raise _CommandRefusal(_CODE_DEADLINE)
        # The bounded regular config capture with the existing named
        # reader (the named config kind) and the established typed
        # configuration validation.
        try:
            raw = input_file.read("config", ci.config, end)
            config = RaggedizedConfig.model_validate(
                json.loads(raw.decode("utf-8"))
            )
        except Exception:
            raise _CommandRefusal(_CODE_CONFIG) from None
        # The actual pre-existing root identities, admitted before any
        # owner opens, writable creation or transport.
        if not _roots_admitted(ci.original, ci.bundle, ci.output, ci.journal):
            raise _CommandRefusal(_CODE_OUTPUT)
        if not time.monotonic() < end:
            raise _CommandRefusal(_CODE_DEADLINE)
        # The declared route over the actual admitted configuration:
        # zero-HTTP preparation, exact JSON-capable identity retained.
        try:
            client = cmr.prepare_annotation_route(
                ci.mode, config, end=end, max_dispatches=ci.transport_allowance
            )
        except cmr.ModelRouteError as error:
            raise _CommandRefusal(
                _CODE_DEADLINE if error.code == "deadline" else _CODE_ROUTE
            ) from None
        with cbi.verified_bundle_inputs(
            ci.original,
            ci.bundle,
            ci.bundle_id,
            ci.target_identity,
            grants=ci.grants,
            restrictions=ci.restrictions,
            end=end,
        ) as bundle:
            # The selected route's actual output reserve: the configured
            # gateway reserve or the explicit direct operator limit.
            if ci.mode == "gateway":
                reserve = config.generator.output_reserve_tokens
            else:
                reserve = config.direct_generation.max_output_tokens
            try:
                builder = rebuild(
                    bundle,
                    ci.plan_bytes,
                    model=client.identity,
                    policy=ci.policy,
                    runtime=ci.runtime,
                    output_reserve=reserve,
                    end=end,
                )
            except ccb.CommandBuilderError as error:
                raise _CommandRefusal(
                    _CODE_DEADLINE if error.code == "expired" else _CODE_REBUILD
                ) from None
            try:
                store = derived_store.Store(ci.output)
            except derived_store.StoreError:
                raise _CommandRefusal(_CODE_STORE) from None
            body_error = None
            try:
                with resume_entry(
                    ci.journal,
                    ci.plan_bytes,
                    builder,
                    client,
                    original=bundle.revision,
                    registry=bundle.registry,
                    approved_blocks=bundle.blocks,
                    target=bundle.target,
                    grants=bundle.grants,
                    restrictions=bundle.restrictions,
                    template_id=cg.ANNOTATION_TEMPLATE_ID_V1,
                    policy=ci.policy,
                    runtime=ci.runtime,
                    call_allowance=ci.adapter_allowance,
                    outer_end=end,
                    store=store,
                ) as resumed:
                    outcome = resumed
                    boundary = client.boundary_evidence()
            except BaseException as error:
                # Only this command's own explicitly captured body
                # interruption takes part in the fixed priority; the
                # surrounding caller's handled exceptions never do.
                body_error = error
            # Reverse release order: the output store releases before
            # the bundle owner below.
            try:
                cleanup = _release_store(store)
            except BaseException as error:
                close_fault = error
                cleanup = "pending"
            store = None
            # The fixed first-interruption priority: the actual first
            # non-ordinary interruption (body or release) keeps its
            # identity through any later ordinary or non-ordinary
            # release fault; an ordinary body interruption maps to the
            # fixed vocabulary; an ordinary release fault with no body
            # interruption is the fixed store issue below.
            if body_error is not None and not isinstance(body_error, Exception):
                raise body_error
            if close_fault is not None and not isinstance(close_fault, Exception):
                raise close_fault
            if body_error is not None:
                raise body_error
    except _CommandRefusal as refusal:
        code = refusal.code
    except cci.CommandInputError:
        code = _CODE_DECLARATION
    except cmr.ModelRouteError as error:
        code = _CODE_DEADLINE if error.code == "deadline" else _CODE_ROUTE
    except cbi.BundleInputError as error:
        code = _CODE_BUNDLE
        # An actual reported refused read-owner release is incomplete
        # cleanup, recorded in the genuine state.
        if "refused" in error.releases:
            cleanup = "pending"
    except ccb.CommandBuilderError as error:
        code = _CODE_DEADLINE if error.code == "expired" else _CODE_REBUILD
    except derived_store.StoreError:
        code = _CODE_STORE
    except cr.ContextResumeError as error:
        if error.code == "deadline":
            code = _CODE_DEADLINE
            # The fixed deadline refusal between phases carries the
            # last verified partial facts.
            partial = getattr(error, "context_resume_outcome", None)
        else:
            code = _CODE_RESUME
    except cw.ContextWorkerError:
        code = _CODE_RESUME
    # An ordinary release fault with no body interruption is the fixed
    # store issue with the last facts retained.
    if close_fault is not None and code is None:
        code = _CODE_STORE
    if code is not None:
        # The safe receipt retains the already verified observation
        # (the yielded outcome or the deadline's partial facts) with
        # the available route and usage facts and the genuine cleanup
        # state; the issue exit is returned rather than erasing the
        # observation.
        observed = outcome if outcome is not None else partial
        if observed is not None:
            if boundary is None and client is not None:
                boundary = client.boundary_evidence()
            _print_receipt(observed, boundary, cleanup)
        _refuse(code, cleanup)
        return _EXIT_ISSUES
    # The normal path: the end observed expired at the final read, or
    # the normal owned release crossed it, keeps the same last facts
    # under the bounded deadline issue.
    if outcome.outer_end_expired or (end is not None and time.monotonic() >= end):
        _print_receipt(outcome, boundary, cleanup)
        _refuse(_CODE_DEADLINE, cleanup)
        return _EXIT_ISSUES
    _print_receipt(outcome, boundary, cleanup)
    return _EXIT_OK
