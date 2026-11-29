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

Every ordinary refusal, including an invalid or late end, normalizes to
:class:`PlanConcordanceError` with the exact fixed message ``private
named evaluation plan concordance refused`` and explicit context
suppression: no raw payload, key, path, hash, identifier or traceback
context escapes and no partial result is returned.  ``BaseException``
subclasses (``KeyboardInterrupt``, ``SystemExit`` and the test sentinels)
propagate unchanged.

The returned :class:`PlanConcordance` is one private bounded immutable
record holding the admitted declaration, the exact Plan wire bytes
preserved for the later genuine check, the admitted snapshot ID and
generation, the exact existing nominal
:class:`source_cohort_runner.Cohort` with the trusted declaration split
and the Plan judgment case IDs in admitted order, and one declared
resident identity tuple per ordered case.  The input declaration bytes
stay out of the result, and the record repr is non-disclosing.  The named
command still verifies full dataset concordance, pin, runtime and
authority in their existing owners.
"""

import math
import time
from dataclasses import dataclass

from . import evaluation_plan_wire as plan_wire
from . import private_evaluate_declaration as declaration
from .evaluation_program import _HASH, _ID
from .source_cohort_runner import Cohort

__all__ = ("PlanConcordance", "PlanConcordanceError", "admit")

_MESSAGE = "private named evaluation plan concordance refused"
_MAX_REMAINING = 30.0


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
    _check_end(end)
    refused = False
    plan = None
    try:
        plan = plan_wire.admit(plan_raw)
    except Exception:
        refused = True
    if refused:
        # Raised after the routine-exception handler has left, so this
        # boundary does not retain any caught error as cause or context.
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
