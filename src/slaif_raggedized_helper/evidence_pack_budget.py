"""Bounded coherent evidence-budget selection for the future evidence
owner.

One pure accounting seam after admission and support expansion and
before citation allocation: the trusted input is the ordered groups of
exact approved ``source_evidence.OriginalExcerpt`` records, each group
binding the selected primary excerpt and the support excerpts required
to preserve its meaning.  A group is indivisible, the composed caller
marks which whole groups are required for an answer, and the final
group order and the original immutable records of all retained groups
are preserved.

The step measures each complete proposed sequence once with the
supplied trusted count operation over the complete exact ordered
candidate evidence sequence - a lossless equivalent retaining the
group and excerpt boundaries: an ordered tuple of per-group ordered
tuples of the original immutable excerpt texts (strict UTF-8, the
primary first, then the support), in the final group order - leaving
the count rendering entirely to that trusted collaborator.  The future
composed caller supplies its configured generator tokenizer.  The
count is never estimated from characters, never summed from
individually measured groups and never read from retrieval annotation.

The held pack path supplies its original absolute monotonic end.
Selection checks the end before materializing a measurement, before
calling the observer and after it returns. The trusted observer
remains responsible for bounding its own active work.

The admitted candidate shape is bounded by the existing citation
registry selector limit, applied from tuple lengths and the remaining
allowance before any traversal beyond the ceiling.  An invalid
budget, an invalid group shape, an invalid counter observation (a
non-callable counter, a non-exact non-negative int observation, or the
trusted counter itself failing with an ordinary exception), or a
duplicate occurrence of an excerpt refuses with the fixed typed
content-free ``PackBudgetRefused`` vocabulary.

An empty or wholly unaffordable required set yields the fixed
insufficient-evidence outcome - a result, not a refusal - with no
partial required group.  The step never produces an empty successful
pack and never includes an optional group at the expense of a required
one: the simple deterministic policy retains the complete candidate
(all groups, final order) when the complete ordered candidate sequence
fits, and otherwise retains exactly the required groups.  The selection
returns the exact admitted total, the selected complete groups and the
original records needed by citation allocation.

The step is source evidence accounting only: it owns no transport,
socket, worker, source read, pin, policy observation or publication,
and model dispatch, authorization rechecks, actual tokenizer
qualification and the composed gateway render proof remain in their
owning scopes.  The later composed owner accounts for the complete
rendered request, overhead and output reserve at the gateway.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass

from . import citation_registry as cr
from . import source_evidence as se

# Fixed composition refusal reasons: a fixed content-safe vocabulary,
# so excerpt, counter or caller bytes cannot supply a query or
# passage as a diagnostic.
PACK_BUDGET_REASONS = ("budget", "groups", "counter", "duplicate", "end")
_NO_END = object()


class EvidencePackBudgetError(ValueError):
    """Content-free refusal of bounded evidence budget selection."""


class PackBudgetRefused(EvidencePackBudgetError):
    """A supplied value is not an exact bounded evidence budget
    input."""

    def __init__(self, reason):
        super().__init__("evidence pack budget refused")
        self.reason = reason


@dataclass(frozen=True, slots=True)
class EvidenceGroup:
    """One indivisible coherent group: the selected primary excerpt and
    the support excerpts required to preserve its meaning, in order;
    the composed caller marks whether the whole group is required for
    an answer."""

    primary: object
    support: tuple = ()
    required: bool = False

    def excerpts(self):
        """The group's exact original records in order: the primary
        first, then the support."""
        return (self.primary,) + self.support


@dataclass(frozen=True, slots=True)
class EvidenceBudgetSelection:
    """The admitted coherent selection: the exact admitted total under
    the supplied trusted count, the selected complete groups in the
    final order, and the original immutable excerpt records in final
    group order for citation allocation."""

    admitted_total: int
    groups: tuple
    excerpts: tuple


@dataclass(frozen=True, slots=True)
class EvidenceBudgetInsufficient:
    """The fixed insufficient-evidence outcome: the complete required
    set is empty or wholly unaffordable under the trusted count, with
    no partial required group and no optional substitution."""

    reason: str = "insufficient-evidence"


def _admit_group(group, remaining):
    """Admit one group's exact shape and its excerpt tuple length
    against the remaining selector allowance before any traversal
    beyond the ceiling."""
    if type(group) is not EvidenceGroup:
        raise PackBudgetRefused("groups")
    if type(group.primary) is not se.OriginalExcerpt:
        raise PackBudgetRefused("groups")
    if type(group.support) is not tuple:
        raise PackBudgetRefused("groups")
    # The tuple length and the remaining allowance are tested before
    # any traversal of the support entries.
    if 1 + len(group.support) > remaining:
        raise PackBudgetRefused("groups")
    for record in group.support:
        if type(record) is not se.OriginalExcerpt:
            raise PackBudgetRefused("groups")
    if type(group.required) is not bool:
        raise PackBudgetRefused("groups")
    return remaining - 1 - len(group.support)


def _occurrence_key(record):
    """The exact occurrence identity of one approved excerpt: its bound
    original span and digest."""
    return (
        record.document_id,
        record.revision_id,
        record.block_id,
        record.start,
        record.end,
        record.excerpt_sha256,
    )


def _measurement_input(selected):
    """The complete exact ordered candidate evidence sequence as a
    lossless equivalent retaining the group and excerpt boundaries:
    an ordered tuple of per-group ordered tuples of the original
    immutable excerpt texts (strict UTF-8, the primary first, then the
    support), in the final group order."""
    return tuple(
        tuple(
            record.excerpt_bytes.decode("utf-8", errors="strict")
            for record in group.excerpts()
        )
        for group in selected
    )


def _require_live_end(end):
    if end is not _NO_END and (
        type(end) is not float or not math.isfinite(end)
        or not time.monotonic() < end
    ):
        raise PackBudgetRefused("end")


def _measure(count_sequence, selected, end):
    """One complete proposed sequence measured once by the supplied
    trusted count operation over the complete exact ordered input; the
    observation must be an exact non-negative int, and a trusted
    counter that itself fails refuses with the fixed counter reason."""
    _require_live_end(end)
    try:
        sequence = _measurement_input(selected)
    except Exception:
        raise PackBudgetRefused("counter")
    _require_live_end(end)
    try:
        count = count_sequence(sequence)
    except Exception:
        raise PackBudgetRefused("counter")
    _require_live_end(end)
    if type(count) is not int or count < 0:
        raise PackBudgetRefused("counter")
    return count


def select_evidence_pack_budget(groups, budget, count_sequence, *, end=_NO_END):
    """The bounded coherent evidence-budget selection step.

    ``groups`` is the ordered tuple of ``EvidenceGroup`` records of
    exact approved original excerpt records, ``budget`` the trusted
    evidence count capacity and ``count_sequence`` the supplied
    trusted count operation over the complete exact ordered candidate
    evidence sequence (the lossless group/excerpt-boundary
    representation of the original immutable excerpt texts).  Returns
    the ``EvidenceBudgetSelection`` (exact admitted total, the
    selected complete groups and the original records for citation
    allocation) or the fixed ``EvidenceBudgetInsufficient`` outcome;
    invalid inputs refuse with ``PackBudgetRefused``. Omit ``end`` for
    standalone accounting. The held path passes its live finite absolute
    monotonic end as an exact float.
    """
    _require_live_end(end)
    if type(budget) is not int or budget <= 0:
        raise PackBudgetRefused("budget")
    if not callable(count_sequence):
        raise PackBudgetRefused("counter")
    if type(groups) is not tuple:
        raise PackBudgetRefused("groups")
    remaining = cr.MAX_SELECTORS
    for group in groups:
        remaining = _admit_group(group, remaining)
    # A duplicate occurrence of an exact excerpt refuses.
    seen = set()
    for group in groups:
        for record in group.excerpts():
            key = _occurrence_key(record)
            if key in seen:
                raise PackBudgetRefused("duplicate")
            seen.add(key)

    required = tuple(group for group in groups if group.required)
    # An empty required set yields the fixed insufficient outcome.
    if not required:
        return EvidenceBudgetInsufficient()

    # The complete required set, measured once as its complete ordered
    # sequence, is indivisible: wholly unaffordable means the fixed
    # insufficient outcome, never a partial required group.
    required_total = _measure(count_sequence, required, end)
    if required_total > budget:
        return EvidenceBudgetInsufficient()

    # The simple deterministic policy: retain the complete candidate
    # (all groups, final order) when the complete ordered candidate
    # sequence fits; otherwise retain exactly the required groups.  An
    # optional group is never included at the expense of a required
    # one, and a successful selection is never empty.
    if len(required) == len(groups):
        selected, admitted_total = groups, required_total
    else:
        complete_total = _measure(count_sequence, groups, end)
        if complete_total <= budget:
            selected, admitted_total = groups, complete_total
        else:
            selected, admitted_total = required, required_total

    return EvidenceBudgetSelection(
        admitted_total=admitted_total,
        groups=tuple(selected),
        excerpts=tuple(
            record for group in selected for record in group.excerpts()
        ),
    )
