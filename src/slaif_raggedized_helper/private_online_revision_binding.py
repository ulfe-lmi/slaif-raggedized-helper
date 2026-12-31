"""Private operator-prepared canonical revision binding (objective 014,
PAR-014-SOURCE-REVISION-PROVENANCE-A).

One private bounded preparation of the exact canonical revision ID to
the independently verified original descriptor and its exact original
Scope (13.2-13.4, 15.2 and 16.1 boundary, provenance A/I;
LOCAL_CANDIDATE for numeric 014).  The preparation reuses the nominal
``OriginalStore`` verification - the fixed existing-only open under the
trusted operator's one original absolute ``time.monotonic()`` end,
which the store itself reasserts at every namespace check and bounded
read start, and the verified record together with the exact backing
bytes under the trusted finite read cap - and the existing provenance
catalog builder over the one verified descriptor.  The returned bounded
record carries the exact verified original descriptor and its owned
revision Scope for a later request-specific source read, and no
outward document bytes: the exact backing bytes are verified internally
under the trusted read cap and then cleared from this entry's own
retained frame on success and on every failure.

The entry admits the trusted store root, the canonical sha256 revision
shape, the exact int read cap within the existing original ceiling and
the exact finite float end before any store work.  The existing private
store is opened only through the fixed existing-only path, and the one
owned close of the opened store runs exactly once by this preparation
before any result leaves, preserving the current operator store
ownership and the caller-owned preparation lifetime; the returned
record carries no open descriptor.  The final original-end check after
assembly and cleanup keeps the same one original end as the last cut
immediately before release, reached only on the staged success path:
an already refused preparation or a failed owned close is one fixed
refusal before the release observation, and a definite observed
crossing, or a fault in that final observation, withholds the staged
result.  The later request-specific route owns the fresh
grants, restrictions, authority recheck and outward metadata; this
slice adds no public path, no new selection rule and no change to the
existing span address or policy owners.

Every externally visible ordinary failure - including an ordinary
close error and a fault in the final end observation - is one fixed
input-free ``AdmissionError`` with no own caught payload as cause or
context; a non-Exception BaseException propagates by identity,
preserving its identity even when the cleanup also reports an ordinary
error.  All synthetic and offline: no live store, deployment, service
or model work is performed.  Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import math
import re
import time
from dataclasses import dataclass

from . import raw_snapshot_membership as membership
from . import raw_snapshot_selection as selection
from .provenance_records import Scope, catalog
from .source_admission import MAX_ORIGINAL, AdmissionError, OriginalStore, Revision

__all__ = ["RevisionBinding"]

# The canonical sha256 revision shape accepted by the existing source
# admission and the provenance catalog.
_REVISION_ID_RE = re.compile(r"sha256:[0-9a-f]{64}")

# The one fixed safe refusal of this private preparation: a fixed
# content-free value, never a store path, revision or cause material.
_REFUSED = "revision binding refused"


@dataclass(frozen=True, repr=False, slots=True, init=False)
class RevisionBinding:
    """Factory-only private revision binding.

    Binds the one exact verified original descriptor to its owned
    revision Scope for a later request-specific source read.  The
    bounded record carries no document bytes and no open descriptor,
    and its constructor cannot confer authority.
    """

    revision: Revision
    scope: Scope

    def __init__(self, *_args, **_kwargs):
        raise AdmissionError(_REFUSED)

    def __repr__(self) -> str:
        return "RevisionBinding(<redacted>)"


def _assemble(revision, scope):
    # Factory-only assembly: the exact verified descriptor and its
    # owned revision Scope, nothing else.
    binding = object.__new__(RevisionBinding)
    object.__setattr__(binding, "revision", revision)
    object.__setattr__(binding, "scope", scope)
    return binding


def _binding_from_verified_revision(revision, revision_id):
    scopes = catalog((revision,))
    if (
        type(scopes) is not tuple
        or len(scopes) != 1
        or type(scopes[0]) is not Scope
        or revision.revision_id != revision_id
        or scopes[0].revision_id != revision_id
    ):
        raise ValueError
    return _assemble(revision, scopes[0])


def _valid_aggregate_read_cap(value):
    return type(value) is int and 0 <= value <= 128 * MAX_ORIGINAL


def _admit_startup_roster(view, snapshot_id, generation):
    if (
        type(view) is not selection.StartupSelectionSourceView
        or type(view.snapshot_id) is not str
        or _REVISION_ID_RE.fullmatch(view.snapshot_id) is None
        or type(view.generation) is not int
        or not 1 <= view.generation <= selection._MAX_GENERATION
        or type(snapshot_id) is not str
        or type(generation) is not int
        or (view.snapshot_id, view.generation) != (snapshot_id, generation)
        or type(view.revisions) is not tuple
        or len(view.revisions) > 128
    ):
        raise ValueError
    previous = ""
    for row in view.revisions:
        if type(row) is not tuple or len(row) != 2:
            raise ValueError
        revision_id, scope_sha256 = row
        membership._hex(revision_id, "sha256:")
        membership._hex(scope_sha256)
        if revision_id <= previous:
            raise ValueError
        previous = revision_id


def _read_held_binding(originals, revision_id, scope_sha256, read_cap):
    verified = None
    try:
        verified = originals.read_verified(revision_id, max_bytes=read_cap)
        revision, body_size = verified[0], len(verified[1])
        if type(verified[1]) is not bytes or body_size > read_cap:
            raise ValueError
        verified = None
        binding = _binding_from_verified_revision(revision, revision_id)
        scope_digest, _ = membership._scope(binding.scope.model_dump(mode="json"), revision_id)
        if scope_digest != scope_sha256:
            raise ValueError
        return binding, body_size
    finally:
        verified = None
        originals = None
        revision_id = None
        scope_sha256 = None
        read_cap = None
        revision = None
        binding = None


def _prepare_held_revision_bindings(
    originals, view, expected_snapshot_id, expected_generation, *, aggregate_read_cap, end,
):
    """Verify the complete selected roster over the caller's held existing originals.

    This batch counts verified original body bytes. The descriptor reads and the
    earlier selected snapshot load keep their own bounds. The caller retains the
    held store and the only close responsibility.
    """
    bindings = None
    binding = None
    row = None
    try:
        if (
            type(originals) is not OriginalStore
            or originals._existing is not True
            or originals._closed is not False
            or originals._pending is not False
            or type(end) is not float
            or not math.isfinite(end)
            or originals._end is not end
            or time.monotonic() >= end
            or not _valid_aggregate_read_cap(aggregate_read_cap)
        ):
            raise ValueError
        _admit_startup_roster(view, expected_snapshot_id, expected_generation)
        remaining = aggregate_read_cap
        bindings = {}
        for row in view.revisions:
            if originals._end is not end or time.monotonic() >= end:
                raise ValueError
            binding, body_size = _read_held_binding(originals, *row, min(remaining, MAX_ORIGINAL))
            remaining -= body_size
            bindings[row[0]] = binding
        if originals._end is not end or time.monotonic() >= end:
            raise ValueError
        return bindings
    except Exception:
        pass
    finally:
        originals = None
        view = None
        expected_snapshot_id = None
        expected_generation = None
        aggregate_read_cap = None
        end = None
        bindings = None
        binding = None
        row = None
    raise AdmissionError(_REFUSED) from None


def _prepare_revision_binding_fixed_end(store_root, revision_id, *, read_cap, end):
    """Prepare the one exact canonical revision binding under the
    trusted operator's one original absolute end.

    ``store_root`` is the trusted bounded absolute existing private
    store, ``revision_id`` the canonical sha256 revision identity,
    ``read_cap`` the trusted operator's exact int finite read budget
    within the existing original ceiling, and ``end`` the trusted
    operator's one original absolute ``time.monotonic()`` float
    established before any work.  The fixed existing-only open, the
    verified descriptor and the exact backing bytes under the read cap
    and the catalog-derived owned Scope are composed; the one owned
    close of the opened store runs exactly once before any result
    leaves, and the final original-end check after assembly and
    cleanup is the last cut immediately before release, reached only
    on the staged success path after the one owned close: an already
    refused preparation or a failed owned close is one fixed refusal
    before the release observation, and a definite observed crossing
    or an ordinary fault in that final observation withholds the
    staged result.  The ordinary close error and an ordinary
    observation fault normalize to the fixed refusal, and the
    non-Exception BaseException propagates by identity, preserving its
    identity even when the cleanup also reports an ordinary error.
    The later request-specific route owns the fresh grants,
    restrictions, authority recheck and outward metadata.
    """
    verified = None
    result = None
    refused = False
    primary = None
    close_error = None
    try:
        try:
            # The trusted inputs are admitted before any store work:
            # the exact types, the canonical revision shape, the exact
            # int read cap within the existing original ceiling and the
            # exact finite float end.
            if type(store_root) is not str:
                raise ValueError
            if type(revision_id) is not str or _REVISION_ID_RE.fullmatch(revision_id) is None:
                raise ValueError
            if type(read_cap) is not int or not 0 <= read_cap <= MAX_ORIGINAL:
                raise ValueError
            if type(end) is not float or not math.isfinite(end):
                raise ValueError
            # The fixed existing-only open under the trusted
            # operator's one original absolute end; the store
            # reasserts the end at every namespace check and bounded
            # read start.
            store = OriginalStore._open_existing(store_root, end=end)
            try:
                # The nominal OriginalStore verification: the verified
                # descriptor and the exact backing bytes within the
                # trusted finite read cap; the bytes stay internal to
                # this preparation.
                verified = store.read_verified(revision_id, max_bytes=read_cap)
            except BaseException as exc:
                primary = exc
                raise
            finally:
                # One owned close: the opened store is closed exactly
                # once by this preparation before any result leaves,
                # preserving the current operator store ownership.
                # The actual close is independently attempted: an
                # ordinary cleanup error is captured and never raised
                # here, so the original interruption keeps its
                # identity; a non-Exception cleanup error arbitrates
                # against the primary by the same rule.
                try:
                    store.close()
                except BaseException as exc:
                    close_error = exc
                if close_error is not None and (
                    primary is None
                    or isinstance(primary, Exception)
                    and not isinstance(close_error, Exception)
                ):
                    raise close_error
            result = _binding_from_verified_revision(verified[0], revision_id)
        except Exception:
            # Every ordinary failure normalizes outside its handler so
            # the fixed refusal carries no path-bearing context; a
            # non-Exception interruption keeps its identity through
            # the finally.
            refused = True
    finally:
        # The exact backing bytes, verified internally under the
        # trusted read cap, are cleared from this entry's own retained
        # frame on success and on every failure, without changing the
        # fixed content-free refusal or the identity propagation of a
        # non-Exception BaseException.
        verified = None
    # An already refused preparation, or a failed owned close, is one
    # fixed refusal outside its handler, final before the release
    # observation; a non-Exception interruption never reaches here by
    # identity.
    if refused or close_error is not None:
        raise AdmissionError(_REFUSED) from None
    # The final original-end check after assembly and cleanup, on the
    # staged success path: the observation stays inside the ordinary
    # normalization boundary, so a definite observed crossing of the
    # one original end, or a fault in the observation itself, withholds
    # the staged result, and a non-Exception interruption of the
    # observation still propagates by identity.
    try:
        crossed = time.monotonic() >= end
    except Exception:
        crossed = True
    if crossed:
        raise AdmissionError(_REFUSED) from None
    return result
