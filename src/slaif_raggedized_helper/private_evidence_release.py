"""Owner-side release guard for one approved evidence citation pack.

The owner-side half of the guarded evidence handoff: the pack owner
captures one active held enriched pin and its current held value, the
catalog identity already verified by that owner, the exact approved
``EvidenceCitationPack`` object and the owner's absolute operation
end, and :func:`build_release_guard` returns the ``release_guard(stage,
pack)`` callable the normal evidence owner wires to the existing
guarded gateway consumer before exposure and after completion. For a
dispatch observation the guard takes a keyword-only ``dispatch_end``,
an exact finite positive float at or before the captured operation end.
It forwards this absolute end to each dispatch observation and uses it
for both pin revalidations and every cutoff check in that stage.

The guard checks the same exact approved pack object and one literal
supported stage, the unspent stage end, and the same active held
value before and after the current observations.  It binds the
captured owner and verified catalog to the approved pack and its
snapshot, recomputes the remaining budget for every held-owner
revalidation, and verifies a fresh per-document reader allowance, the
exact immutable revision and the scope with the existing bounded
observation, scope admission and identity helpers of
``source_evidence``: the observation provider receives the explicit
bounded identity of the selected document at each boundary (never
inferred from invocation order), each returned authority must carry
that exact identity, the bound immutable provenance Scope of every
excerpt must be the observed currently admitted one, and the authority
digest carried by every approved original excerpt must equal the hash
recomputed from the fresh observation.  Multiple excerpts with the
same verified document/revision/scope share one current observation
within a stage when their carried authority digests agree.

The held-owner revalidations the guard performs are the pin's own
existing cap-bounded revalidation reads; they are distinct from the
source excerpt owner's read - the explicit verified original read
bounded to the exact declared source size, which belongs to the
excerpt seam - and the guard performs no such read: it observes no new
corpus selection, opens no protected source bytes, grants no query,
route or source-open authority and no authority from detached
records, and preserves the caller-owned pin lifetime (it borrows the
pin and never closes it).  Every mismatch and
every safe provider or held-owner failure returns the consumer's
boolean refusal, and the deadline and refusal paths propagate no raw
exception material; a non-Exception interruption propagates by
identity.  Baseline NOT_RUN. DHA NONE.
"""
from dataclasses import dataclass
import math
import re
import time

from . import citation_registry as cr
from . import evidence_citation_pack as ecp
from . import provenance_records as records
from . import raw_snapshot_pin as pin
from . import raw_snapshot_selection as selection
from . import source_evidence as se

__all__ = (
    "PackReleaseAdmission",
    "PrivateEvidenceReleaseError",
    "STAGES",
    "build_release_guard",
)

# The guarded answer lifecycle and the separately invoked dispatch check.
STAGES = ("before_exposure", "after_completion", "before_dispatch")
_NO_DISPATCH_END = object()

# The fixed operation identity the guard's admissions carry, distinct
# from the excerpt seam's "original_excerpt" operation.
RELEASE_OPERATION = "pack_release_guard"

# The existing held-owner revalidation budget convention: one fresh
# millisecond deadline per revalidation, bounded to the same 1..120000
# range the retained pin admits.
_MAX_REVALIDATION_MS = 120_000

_CANONICAL_ID_RE = re.compile(r"sha256:[0-9a-f]{64}")


class PrivateEvidenceReleaseError(ValueError):
    """One fixed content-free capture refusal of the owner-side
    release guard: a supplied trusted input is not an exact bounded
    release guard capture."""


def _check(value):
    if not value:
        raise ValueError


@dataclass(frozen=True, slots=True)
class PackReleaseAdmission:
    """The explicit bounded identity of the selected document at each
    guard boundary, plus the held snapshot and core identity: the
    observation provider receives the selected document explicitly on
    every call and never infers it from invocation order."""

    snapshot_id: str
    core_sha256: str
    document_id: str
    revision_id: str
    scope_sha256: str
    operation: str = RELEASE_OPERATION


def build_release_guard(
    *,
    pin_owner,
    held_value,
    catalog_id,
    pack,
    operation_end,
    authorization_provider,
    clock=None,
):
    """Build the owner-side ``release_guard(stage, pack)`` for one
    approved, request-local evidence citation pack.

    The trusted internal inputs are the pack owner's one active held
    enriched pin (``pin_owner``) and its current held value
    (``held_value``), the catalog identity already verified by that
    owner (``catalog_id``, captured from the caller's source
    assembly), the exact approved ``EvidenceCitationPack`` object
    (``pack``) and the owner's one absolute monotonic operation end
    (``operation_end``, on ``clock``, ``time.monotonic`` by default),
    plus the trusted owner's current-authorization observation
    provider.  A malformed or unbound capture refuses with the fixed
    content-free :class:`PrivateEvidenceReleaseError` before any guard
    can be wired; a new arbitrary catalog or pack cannot substitute
    for that original.  The returned guard returns the consumer's
    boolean refusal (False) on any mismatch or safe provider or
    held-owner failure and True only when every check holds; the
    deadline and refusal paths propagate no raw exception material.
    Only ``guard("before_dispatch", pack, dispatch_end=...)`` takes an
    explicit cutoff. The existing stages use the captured end and their
    two-argument authorization callback.
    """
    if clock is None:
        clock = time.monotonic
    # The capture refusal is raised outside the caught exception
    # handler, so the fixed error retains no provider or clock
    # context.
    captured = False
    try:
        _capture(
            pin_owner, held_value, catalog_id, pack, operation_end,
            authorization_provider, clock,
        )
        captured = True
    except Exception:
        captured = False
    if not captured:
        raise PrivateEvidenceReleaseError(
            "release guard capture refused")

    pointer = held_value.pointer
    # The ordered distinct document groups of the approved pack:
    # excerpts with the same verified document/revision/scope share
    # one current observation within a stage.
    groups = {}
    for ex in pack.excerpts:
        groups.setdefault(
            (ex.document_id, ex.revision_id, ex.scope_sha256), []
        ).append(ex)

    def unspent(end):
        _check(clock() < end)

    def check_pin(end):
        # The same active held value: one fresh held-owner
        # revalidation with a freshly computed pin budget. A
        # sub-millisecond remainder cannot admit a pin check.
        _check(pin_owner.state == "ACTIVE")
        remaining_ms = int((end - clock()) * 1000)
        _check(remaining_ms >= 1)
        _check(pin_owner.check(
            deadline_ms=min(remaining_ms, _MAX_REVALIDATION_MS)
        ) is held_value)
        unspent(end)

    def guard(stage, pack_arg, *, dispatch_end=_NO_DISPATCH_END):
        try:
            # The exact stage string type admitted before membership,
            # and the same exact approved pack object; a refused
            # preflight never invokes the current observation
            # provider.
            _check(type(stage) is str and stage in STAGES)
            _check(pack_arg is pack)
            is_dispatch = stage == "before_dispatch"
            if is_dispatch:
                _check(type(dispatch_end) is float
                       and math.isfinite(dispatch_end)
                       and 0 < dispatch_end <= operation_end)
                end = dispatch_end
            else:
                _check(dispatch_end is _NO_DISPATCH_END)
                end = operation_end
            unspent(end)
            check_pin(end)
            for (document_id, revision_id, scope_sha256), members in \
                    groups.items():
                unspent(end)
                admission = PackReleaseAdmission(
                    pointer.snapshot_id,
                    pointer.core_sha256,
                    document_id,
                    revision_id,
                    scope_sha256,
                )
                if is_dispatch:
                    value = authorization_provider(
                        stage, admission, dispatch_end=dispatch_end)
                else:
                    value = authorization_provider(stage, admission)
                # An expiry during the fresh observation refuses.
                unspent(end)
                _check(type(value) is se.ExcerptAuthority)
                (
                    grants, restrictions, observed_doc, observed_rev,
                    observed_scope,
                ) = se._observation(value)
                unspent(end)
                # The observation must carry the explicitly selected
                # document identity, not one inferred from invocation
                # order.
                _check(
                    observed_doc == document_id
                    and observed_rev == revision_id
                    and observed_scope == scope_sha256
                )
                digest = se._authority_hash(
                    grants, restrictions, document_id, revision_id,
                    scope_sha256,
                )
                for ex in members:
                    # The existing bounded reader admission for the
                    # immutable Scope, the per-document scope
                    # admission (the bound immutable provenance Scope
                    # is the observed currently admitted one) and the
                    # authority digest carried by each approved
                    # original excerpt rechecked against the fresh
                    # observation.
                    _check(records.reader_allows(ex.scope, grants,
                                                 restrictions))
                    se._per_document(
                        ex.scope, document_id, revision_id, scope_sha256
                    )
                    _check(ex.authority_sha256 == digest)
            unspent(end)
            check_pin(end)
            return True
        except Exception:
            return False

    return guard


def _capture(
    pin_owner, held_value, catalog_id, pack, operation_end,
    authorization_provider, clock,
):
    """The content-free trusted-input admission of one release guard
    capture, binding the captured owner and verified catalog to the
    approved pack and its snapshot."""
    _check(type(clock) is type(time.monotonic) or callable(clock))
    _check(callable(authorization_provider))
    _check(
        type(pin_owner) is pin.PinOwner
        and pin_owner.state == "ACTIVE"
        and pin_owner.op.kind == selection._ENRICHED_KIND
    )
    _check(type(held_value) is pin.PinData)
    # The real currently held PinData object: the captured held value
    # is the pin's own current value, not a detached copy.
    _check(pin_owner.value is held_value)
    _check(type(catalog_id) is str
           and _CANONICAL_ID_RE.fullmatch(catalog_id) is not None)
    _check(type(pack) is ecp.EvidenceCitationPack)
    _check(type(pack.excerpts) is tuple
           and 1 <= len(pack.excerpts) <= cr.MAX_SELECTORS)
    pointer = held_value.pointer
    _check(type(pointer.snapshot_id) is str)
    _check(type(pointer.core_sha256) is str)
    # The approved pack is bound to the held snapshot and to the
    # owner-verified catalog identity captured from the caller's
    # source assembly; every excerpt carries that exact custody.
    _check(pack.snapshot_id == pointer.snapshot_id)
    _check(pack.catalog_id == catalog_id)
    for ex in pack.excerpts:
        _check(type(ex) is se.OriginalExcerpt)
        _check(ex.snapshot_id == pointer.snapshot_id)
        _check(ex.catalog_id == catalog_id)
    # The owner's one absolute monotonic operation end, unspent at
    # capture and carried with no relative reset.
    _check(type(operation_end) is float and math.isfinite(operation_end))
    _check(0 < operation_end)
    _check(clock() < operation_end)
