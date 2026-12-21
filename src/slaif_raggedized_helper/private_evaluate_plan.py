"""Pure named evaluation plan concordance over already-read bytes.

This module is under construction and does not expose a product interface.

``admit`` composes the genuine
``private_evaluate_declaration.admit`` and ``evaluation_plan_wire.admit``
over the exact already-read declaration and Plan wire bytes, together
with the commanded plan name, the explicit snapshot ID and the caller's
one original exact finite float monotonic end.  It performs no file
acquisition, no dataset parsing, no source, policy, pin, model,
publication or CLI work, and it opens no store before the concordance
exists.  The later genuine source and grade admission still performs its
canonical Plan, dataset, pin, runtime and authority checks in their
existing owners under the owned current pin.

``load`` adds the one private named input-loading entry through this
bounded evaluation Plan owner: the operator-selected private
declaration path, the commanded plan ID, the explicit expected snapshot
ID and the caller's one original exact finite float monotonic end.  The
genuine bounded reader (``private_evaluate_input_file.read``) acquires
the declaration, Plan and dataset bytes in that order under the
identical original end; the actual declaration admission happens
exactly once and supplies the Plan and dataset paths; the one shared
genuine Plan parsing and concordance of the bytes-only entry is used
over that actual admitted record; and the closed immutable private
record holds the genuine Plan concordance and the exact raw dataset
bytes.  It performs no dataset semantic admission, no pin, source or
grade concordance, no store, policy, model, publication or CLI work;
the later genuine source admission keeps its canonical Plan, dataset,
pin, runtime and authority checks in the existing owners under the
owned current pin.

Safety structure:

1. the requested plan ID and snapshot ID are exact primitive strings
   satisfying the existing wire grammars (the plan identifier pattern
   and the exact ``sha256:`` digest grammar), checked before the first
   parser;
2. the one original exact finite float end is checked before any parser,
   between the actual parser calls, and after result assembly before
   returning: the remaining time must stay positive and at most 30
   seconds;
3. the requested plan ID matches the trusted declaration before any Plan
   parsing, so a different declared name reaches zero Plan parsing;
4. once the genuine Plan wire parses, both the Plan ID and the snapshot
   ID are matched to the exact requested values, and the snapshot
   generation comes only from the admitted Plan;
5. each input uses its actual byte admission once per operation on the
   successful path, with no substitution or patching of IDs.

Safety structure for ``load``:

1. the operator-selected declaration path type and the requested plan
   ID and snapshot ID are exact primitive checks, and the one original
   exact finite float end keeps positive remaining time at most 30
   seconds, all before any file work; the first actual clock
   observation runs inside the fixed named refusal boundary, and the
   genuine bounded reader then admits the exact kind, path and end
   before its own filesystem work;
2. the genuine bounded declaration read returns under the identical
   original end, the same end is observed after the actual bounded and
   release-complete read and before the actual declaration parser work
   (a late end there leaves zero declaration parses), the actual
   declaration admission happens exactly once, the same end is
   observed again after the actual declaration parse and before the
   Plan reader invocation (a late end there leaves zero Plan reader
   invocations), and the commanded plan ID matches the trusted
   declaration before any Plan file work, so a wrong commanded name
   leaves zero Plan and dataset file observations;
3. the genuine bounded Plan read is concorded through the one shared
   genuine Plan parsing and concordance that the bytes-only entry uses,
   over that actual admitted declaration record and the same original
   end, so a Plan ID or snapshot ID mismatch or actual late work leaves
   zero dataset reads;
4. the genuine bounded dataset read returns the exact raw bytes only
   after its actual known release and final same-end observation, the
   actual guarded graded cohort raw dataset envelope of 1 MiB
   inclusive is applied after the actual release and before the record
   is constructed (the general bounded reader's established 16 MiB
   dataset cap is preserved), the identical original end is observed
   after every actual phase and before the usable return, and the
   closed immutable private record holds the genuine Plan concordance
   and the exact dataset bytes;
5. every ordinary refusal normalizes to the one fixed content-free
   :class:`NamedInputLoadingError` with explicit cause and context
   suppression, and the replaced ordinary exception is not retained in
   the outer failure frame; ``BaseException`` subclasses keep their
   actual first interruption identity unchanged, and every failure
   path releases the adapter-owned transient inputs and provisional
   records from all retained loader and shared-helper frames; the
   shared Plan concordance helper uses one guarded body with one
   cleanup path covering the initial check, the parser and the final
   observation, so no guarded phase falls outside the same protection.

Every ordinary refusal of the bytes-only entry, including an invalid or
late end, normalizes to :class:`PlanConcordanceError` with the exact
fixed message ``private named evaluation plan concordance refused`` and
explicit context suppression: no raw payload, key, path, hash,
identifier or traceback context escapes and no partial result is
returned.  ``BaseException`` subclasses (``KeyboardInterrupt``,
``SystemExit`` and the test sentinels) propagate unchanged.

The returned :class:`PlanConcordance` is one private bounded immutable
record holding the admitted declaration, the exact Plan wire bytes
preserved for the later genuine check, the admitted snapshot ID and
generation, the exact existing nominal
:class:`source_cohort_runner.Cohort` with the trusted declaration split
and the Plan judgment case IDs in admitted order, and one declared
resident identity tuple per ordered case.  The input declaration bytes
stay out of the result, and the record repr is non-disclosing.  The
returned :class:`NamedInput` is one closed immutable private record
holding that genuine Plan concordance and the exact raw dataset bytes;
its repr is non-disclosing as well.  The named command still verifies
full dataset concordance, pin, runtime and authority in their existing
owners.
"""

import math
import time
from dataclasses import dataclass

from . import evaluation_plan_wire as plan_wire
from . import private_evaluate_declaration as declaration
from . import private_evaluate_input_file as input_file
from .evaluation_program import _HASH, _ID
from .source_cohort_runner import Cohort

__all__ = (
    "NamedInput",
    "NamedInputLoadingError",
    "PlanConcordance",
    "PlanConcordanceError",
    "admit",
    "load",
)

_MESSAGE = "private named evaluation plan concordance refused"
_LOAD_MESSAGE = "private named evaluation input loading refused"
_MAX_REMAINING = 30.0
# The actual guarded graded cohort admits at most 1 MiB of raw dataset
# bytes; this named loader gate is stricter than the general bounded
# reader's established 16 MiB dataset cap and is applied after the
# reader's actual release.
_MAX_NAMED_DATASET = 1048576


class PlanConcordanceError(ValueError):
    """Content-free refusal of the entire named plan concordance."""

    __slots__ = ()

    def __init__(self):
        super().__init__(_MESSAGE)


@dataclass(frozen=True, repr=False, slots=True)
class PlanConcordance:
    """One closed immutable named evaluation plan concordance.

    ``repr=False`` keeps every identifier, digest, path and ID out of
    the record repr, and slots close the record's own field inventory.
    ``declaration`` is the exact admitted trusted declaration,
    ``plan_wire`` the exact Plan wire bytes preserved for the later
    genuine check, ``cohort`` the exact existing nominal source Cohort
    and ``encoder_identities`` the declared resident identity tuple
    repeated once per ordered case for the later genuine resident
    verification.
    """

    declaration: "declaration.NamedDeclaration"
    plan_wire: bytes
    snapshot_id: str
    generation: int
    cohort: Cohort
    encoder_identities: tuple


class NamedInputLoadingError(ValueError):
    """Content-free refusal of the entire named input loading."""

    __slots__ = ()

    def __init__(self):
        super().__init__(_LOAD_MESSAGE)


@dataclass(frozen=True, repr=False, slots=True)
class NamedInput:
    """One closed immutable named evaluation input loading.

    ``repr=False`` keeps every identifier, digest, path, case and value
    out of the record repr, and slots close the record's own field
    inventory.  ``concordance`` is the genuine :class:`PlanConcordance`
    over the actual admitted declaration and Plan, and ``dataset`` the
    exact raw dataset bytes preserved for the later genuine dataset
    semantic admission in its existing owner.
    """

    concordance: PlanConcordance
    dataset: bytes


def _check_end(end):
    """One cooperative clock check against the original monotonic end.

    The caller's one exact finite float original monotonic end must keep
    positive remaining time at most 30 seconds; invalid and late values
    refuse with the one fixed ordinary refusal and no parser cause.
    """
    if type(end) is not float or not math.isfinite(end):
        raise PlanConcordanceError() from None
    remaining = end - time.monotonic()
    if not 0.0 < remaining <= _MAX_REMAINING:
        raise PlanConcordanceError() from None


def _load_end(end):
    """One cooperative clock check refusing with the fixed loading refusal.

    The one exact finite float original monotonic end must keep positive
    remaining time at most 30 seconds, exactly as the shared check
    requires; invalid and late values refuse with the one fixed named
    input loading refusal and no parser cause.
    """
    refused = False
    try:
        _check_end(end)
    except PlanConcordanceError:
        refused = True
    if refused:
        # Raised after the routine-exception handler has left, so this
        # boundary does not retain any caught error as cause or context.
        raise NamedInputLoadingError() from None


def _plan_concordance(declaration_record, plan_raw, plan_id, snapshot_id, end):
    """The one shared genuine Plan parsing and concordance.

    The genuine Plan wire parses once over the exact already-read bytes
    under the identical original end, and the admitted Plan must match
    the exact requested plan ID and snapshot ID; the snapshot
    generation comes only from the admitted Plan.  Ordinary refusals
    keep the fixed plan concordance refusal; ``BaseException``
    subclasses propagate unchanged.  One guarded body with one cleanup
    path covers the initial check, the parser and the final
    observation, so every failure path releases the adapter-owned
    transient inputs and the provisional record from this retained
    helper frame and the next guarded phase cannot fall outside the
    same protection.
    """
    refused = False
    plan = None
    result = None
    try:
        _check_end(end)
        try:
            plan = plan_wire.admit(plan_raw)
        except Exception:
            refused = True
        if refused:
            # Raised with explicit context suppression, then re-raised
            # by the shared cleanup handler below, so this boundary
            # does not retain any caught error as cause or context.
            raise PlanConcordanceError() from None
        if plan.plan_id != plan_id or plan.snapshot_id != snapshot_id:
            raise PlanConcordanceError() from None
        case_ids = tuple(judgment.case_id for judgment in plan.judgments)
        result = PlanConcordance(
            declaration_record,
            plan_raw,
            snapshot_id,
            plan.generation,
            Cohort(declaration_record.split, case_ids),
            tuple(declaration_record.encoder_identity for _ in case_ids),
        )
        _check_end(end)
        return result
    except PlanConcordanceError:
        # One cleanup path for every fixed refusal arm, including the
        # initial check, the post-parse mismatch and the final
        # observation.
        declaration_record = None
        plan_raw = None
        plan = None
        result = None
        raise
    except BaseException:
        # One cleanup path for every actual interruption arm, including
        # the initial check, the parser and the final observation.
        declaration_record = None
        plan_raw = None
        plan = None
        result = None
        raise


def admit(declaration_raw, plan_raw, plan_id, snapshot_id, end):
    """Concord the already-read trusted declaration and Plan wire bytes.

    Pure concordance over the exact already-read bytes: no file
    acquisition, no dataset parsing, no source, policy, pin, model,
    publication or CLI work.  One actual byte admission per input on the
    successful path; the requested IDs are checked before the first
    parser, the requested plan ID matches the trusted declaration before
    any Plan parsing, and both the Plan ID and the snapshot ID are
    matched to the exact requested values after the genuine Plan wire
    parses.  The snapshot generation comes only from the admitted Plan.
    Invalid and late end values refuse with the one fixed ordinary
    refusal and suppressed parser cause; ``BaseException`` subclasses
    propagate unchanged.
    """
    if type(plan_id) is not str or _ID.fullmatch(plan_id) is None:
        raise PlanConcordanceError() from None
    if type(snapshot_id) is not str or _HASH.fullmatch(snapshot_id) is None:
        raise PlanConcordanceError() from None
    _check_end(end)
    refused = False
    declaration_record = None
    try:
        declaration_record = declaration.admit(declaration_raw)
    except Exception:
        refused = True
    if refused:
        # Raised after the routine-exception handler has left, so this
        # boundary does not retain any caught error as cause or context.
        raise PlanConcordanceError() from None
    if plan_id != declaration_record.plan_id:
        raise PlanConcordanceError() from None
    return _plan_concordance(declaration_record, plan_raw, plan_id, snapshot_id, end)


def _load_declaration(declaration_raw):
    """The one actual declaration admission under the fixed loading refusal.

    The genuine declaration parser runs once over the exact admitted
    bytes; every ordinary refusal normalizes to the one fixed named
    input loading refusal with suppressed parser cause, and
    ``BaseException`` subclasses propagate unchanged.
    """
    refused = False
    declaration_record = None
    try:
        declaration_record = declaration.admit(declaration_raw)
    except Exception:
        refused = True
    except BaseException:
        # Release the transient admitted input from this retained
        # helper frame before the actual interruption propagates.
        declaration_raw = None
        declaration_record = None
        raise
    if refused:
        declaration_raw = None
        declaration_record = None
        # Raised after the routine-exception handler has left, so this
        # boundary does not retain any caught error as cause or context.
        raise NamedInputLoadingError() from None
    return declaration_record


def _load_concordance(declaration_record, plan_raw, plan_id, snapshot_id, end):
    """The shared genuine Plan concordance under the fixed loading refusal.

    The one shared genuine Plan parsing and concordance runs over the
    actual admitted declaration record and the exact Plan wire bytes;
    every ordinary plan concordance refusal normalizes to the one fixed
    named input loading refusal with suppressed parser cause, and
    ``BaseException`` subclasses propagate unchanged.
    """
    refused = False
    concordance = None
    try:
        concordance = _plan_concordance(
            declaration_record, plan_raw, plan_id, snapshot_id, end
        )
    except PlanConcordanceError:
        refused = True
    except BaseException:
        # Release the transient admitted inputs from this retained
        # helper frame before the actual interruption propagates.
        declaration_record = None
        plan_raw = None
        concordance = None
        raise
    if refused:
        declaration_record = None
        plan_raw = None
        concordance = None
        # Raised after the routine-exception handler has left, so this
        # boundary does not retain any caught error as cause or context.
        raise NamedInputLoadingError() from None
    return concordance


def load(declaration_path, plan_id, snapshot_id, end):
    """Load the named declaration, Plan and raw dataset through this owner.

    The operator-selected private declaration path type, the exact
    commanded plan ID, the explicit expected snapshot ID and the one
    original exact finite float monotonic end are validated before any
    file work.  The genuine bounded reader acquires the declaration
    bytes under the identical original end, the actual declaration
    admission happens exactly once, and the commanded plan ID matches
    the trusted declaration before any Plan file work, so a wrong
    commanded name leaves zero Plan and dataset file observations.  The
    genuine bounded Plan read is concorded through the one shared
    genuine Plan parsing and concordance that the bytes-only entry
    uses, over that actual admitted record and the same original end,
    so a Plan ID or snapshot ID mismatch or actual late work leaves zero
    dataset reads.  The genuine bounded dataset read returns the exact
    raw bytes only after its actual known release and final same-end
    observation; the identical original end is observed after every
    actual phase and before the usable return.  No dataset semantic
    admission, pin, source or grade concordance, store, policy, model,
    publication or CLI work happens here.  Every ordinary refusal
    normalizes to the one fixed content-free refusal with explicit
    cause and context suppression; ``BaseException`` subclasses keep
    their actual first interruption identity unchanged; the failure
    paths release the local copies of the transient admitted inputs
    from the loader-owned retained frames.
    """
    if type(declaration_path) is not str:
        raise NamedInputLoadingError() from None
    if type(plan_id) is not str or _ID.fullmatch(plan_id) is None:
        raise NamedInputLoadingError() from None
    if type(snapshot_id) is not str or _HASH.fullmatch(snapshot_id) is None:
        raise NamedInputLoadingError() from None
    declaration_raw = None
    declaration_record = None
    plan_raw = None
    concordance = None
    dataset = None
    result = None
    error = None
    try:
        # The first actual clock observation runs inside the fixed
        # named refusal boundary, before any file work.
        _load_end(end)
        # Phase 1: the genuine bounded declaration read under the
        # identical original end; the same end is observed after the
        # actual bounded and release-complete read, before the actual
        # declaration parser work; the one actual declaration admission
        # supplies the Plan and dataset paths.
        declaration_raw = input_file.read("declaration", declaration_path, end)
        _load_end(end)
        declaration_record = _load_declaration(declaration_raw)
        # A wrong commanded name leaves zero Plan and dataset file
        # observations.
        if plan_id != declaration_record.plan_id:
            raise NamedInputLoadingError()
        # The identical original end is observed after the actual
        # declaration parse, before the Plan reader invocation.
        _load_end(end)
        # Phase 2: the genuine bounded Plan read; the same end is
        # observed after the actual bounded and release-complete read,
        # before the one shared genuine Plan parsing and concordance
        # work over the actual admitted declaration record under the
        # same original end.
        plan_raw = input_file.read("plan", declaration_record.plan, end)
        _load_end(end)
        concordance = _load_concordance(
            declaration_record, plan_raw, plan_id, snapshot_id, end
        )
        # The identical original end is observed after the actual
        # bounded and release-complete Plan phase, before the dataset
        # work.
        _load_end(end)
        # Phase 3: the genuine bounded dataset read; the actual target
        # raw dataset envelope is applied after the actual release,
        # before the record is constructed; semantic dataset admission,
        # pin and source/grade concordance remain in their existing
        # owning phases.
        dataset = input_file.read("dataset", declaration_record.dataset, end)
        if not 1 <= len(dataset) <= _MAX_NAMED_DATASET:
            raise NamedInputLoadingError()
        result = NamedInput(concordance, dataset)
        # The identical original end is observed after the actual
        # bounded and release-complete dataset phase, before the usable
        # return.
        _load_end(end)
        return result
    except BaseException as exc:
        error = exc
    # Release the local copies of the transient admitted inputs from
    # this loader-owned retained frame before propagation.
    declaration_raw = None
    declaration_record = None
    plan_raw = None
    concordance = None
    dataset = None
    result = None
    if isinstance(error, Exception):
        # One fixed ordinary refusal for every ordinary failure arm,
        # raised after the routine-exception handler has left, so this
        # boundary does not retain any caught error as cause or context,
        # and the replaced ordinary exception is not retained here.
        error = None
        raise NamedInputLoadingError() from None
    # The actual first interruption keeps its identity unchanged.
    raise error
