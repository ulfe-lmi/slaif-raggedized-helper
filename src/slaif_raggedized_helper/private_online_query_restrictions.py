"""Private composition of the admitted query narrowing into one owned restriction snapshot.

Composes the already typed corpus and product-version narrowing of the
admitted query request with the trusted current admission (objective
014, PAR-014): the exact already admitted principal grants and the
existing trusted restrictions are the upper boundary, and each present
narrowing can only intersect it.  The pure result is one exact owned
``provenance_records.Restrictions`` snapshot for the existing retained
query and retained source owners, which still own the fresh policy
observation and apply the restrictions in every protected phase;
product names keep the separately reviewed retained metadata match.
The selected original operation lifetime is preserved unchanged on the
owner record, with the same absolute end rechecked at every phase
boundary and immediately before the record is released, and a foreign
creator PID, a spent lifetime or an observed invalid latch cannot
compose from the admission, with no reread.

Boundary and record integrity violations refuse the whole request with
one fixed content-free error carrying no raw fields or principal
values, and the caught error survives neither as its cause nor as its
context.  A narrowing value outside the upper boundary is excluded from
the intersection rather than refused, an explicit empty restriction is
preserved across the handoff, and an omitted narrowing retains the
existing permission semantics.  This slice performs no read, new policy
admission, pin acquisition, catalog operation, model work or HTTP
status mapping, and it conveys no new authority.
"""

from dataclasses import dataclass
import math
import os
import re
import time

from . import provenance_records as records
from . import raw_lexical_search as lexical
from .private_policy_request import PolicyRequestAdmission

__all__ = [
    "QueryRestrictionError",
    "QueryRestrictionNarrowing",
    "QueryRestrictionSnapshot",
    "compose_query_restrictions",
]


class QueryRestrictionError(ValueError):
    """Content-free refusal of the private query restriction composition."""


@dataclass(frozen=True, slots=True)
class QueryRestrictionNarrowing:
    """The bounded typed narrowing of the admitted query request: the
    optional corpus filter and the optional product-version filter,
    each canonical sorted unique nonempty strict UTF-8 strings or
    omitted, under the typed owner's entry grammar.  It
    conveys no authority; the caller's admitted grants and the existing
    trusted restrictions decide the reader allowance."""

    corpora: tuple[str, ...] | None = None
    versions: tuple[str, ...] | None = None


@dataclass(frozen=True, slots=True)
class QueryRestrictionSnapshot:
    """The detached immutable owner record for the existing retained
    query and retained source owners: the exact owned Restrictions
    snapshot, the selected policy identity and the selected original
    operation lifetime, preserved unchanged.  It conveys no new
    authority; the owners still perform the fresh policy observation
    and apply the restrictions in every protected phase."""

    restrictions: records.Restrictions
    policy_id: str
    end: float


def _check(value):
    if not value:
        raise ValueError


def _still_within(end) -> None:
    # Refuse a late usable success after every phase.
    if time.monotonic() >= end:
        raise ValueError


def _canonical_filter(values):
    # One bounded typed narrowing field: canonical sorted unique
    # nonempty strict UTF-8 strings under the typed owner's entry
    # grammar and the existing provenance record tuple and total
    # character bounds, enforced before any intersection.
    _check(type(values) is tuple and len(values) <= 128)
    seen = set()
    total = 0
    for item in values:
        _check(type(item) is str and item and item not in seen)
        item.encode("utf-8", "strict")
        seen.add(item)
        total += len(item)
    _check(total <= 65536)
    _check(tuple(sorted(values)) == values)


def compose_query_restrictions(admission, restrictions, narrowing):
    """Compose one admitted query narrowing into one owned restriction snapshot.

    The caller supplies the established exact
    ``PolicyRequestAdmission``, its actual current trusted restrictions
    and the bounded typed corpus and product-version narrowing of the
    admitted query request.  The exact already admitted principal grants
    and the existing trusted restrictions are the upper boundary; each
    present narrowing only intersects it, an explicit empty restriction
    is preserved and an omitted narrowing retains the existing
    permission semantics.  An observed invalid latch on the established
    admission refuses before any authority composition, with no
    reread.  This performs no read, new policy admission, pin
    acquisition, catalog operation, model work or HTTP status mapping,
    and it conveys no new authority."""
    try:
        return _compose(admission, restrictions, narrowing)
    except Exception:
        pass
    # The fixed refusal is emitted after leaving the handler, so the
    # caught error survives neither as its cause nor as its context.
    raise QueryRestrictionError("private query restriction refused") from None


def _compose(admission, restrictions, narrowing):
    # Boundary shapes: content-free, before any record custody.
    _check(type(admission) is PolicyRequestAdmission)
    _check(restrictions is None or type(restrictions) is records.Restrictions)
    _check(type(narrowing) is QueryRestrictionNarrowing)
    end = admission._end
    _check(type(end) is float and math.isfinite(end) and time.monotonic() < end)
    # The selected original operation lifetime is a creator-process
    # lifetime; a foreign creator PID cannot compose from this admission.
    _check(os.getpid() == admission._owner_pid)
    # The observed invalid latch is the admission's established local
    # owner state; it refuses before authority composition, with no
    # reread - the exact current policy observation stays with the
    # downstream owner.
    _check(admission._invalid is False)
    _check(re.fullmatch(r"sha256:[0-9a-f]{64}", admission.policy_id) is not None)
    _still_within(end)
    for values in (narrowing.corpora, narrowing.versions):
        if values is not None:
            _canonical_filter(values)
    _still_within(end)
    # One coherent isolated snapshot of the already admitted principal
    # grants and the existing trusted restrictions through the existing
    # authority bounder: the returned snapshots are the normalized
    # narrowed-authority identities this composition uses.
    grants, _ = lexical._authority(admission.grants, None)
    _still_within(end)
    _, current = lexical._authority(None, restrictions)
    _still_within(end)
    # The upper boundary: the exact admitted grants intersected with the
    # existing trusted restriction when that restriction is present.
    upper_corpora = set(grants.corpora)
    upper_versions = set(grants.versions)
    if current is not None:
        if current.corpora is not None:
            upper_corpora &= set(current.corpora)
        if current.versions is not None:
            upper_versions &= set(current.versions)
    _still_within(end)
    # Each present narrowing intersects the upper boundary only; an
    # omitted narrowing retains the existing permission semantics and an
    # explicit empty restriction is preserved across the handoff.
    if narrowing.corpora is None:
        result_corpora = current.corpora if current is not None else None
    else:
        result_corpora = tuple(v for v in narrowing.corpora if v in upper_corpora)
    _still_within(end)
    if narrowing.versions is None:
        result_versions = current.versions if current is not None else None
    else:
        result_versions = tuple(v for v in narrowing.versions if v in upper_versions)
    _still_within(end)
    # The exact owned snapshot: one fresh record built through the
    # existing provenance record bounds, never the caller's object.
    snapshot = records.Restrictions(
        schema_version=1, corpora=result_corpora, versions=result_versions
    )
    # The same absolute end rechecks immediately before the owner record
    # is released.
    _still_within(end)
    return QueryRestrictionSnapshot(snapshot, admission.policy_id, end)
