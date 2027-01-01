"""Private fresh source-read authorization under one fixed end (objective 013).

Composes the accepted private components for the one trusted
operator-owned reader (ARCH 13.3/15.2/16.3-16.4 boundary, provenance
E/I): the shared request body of :mod:`private_policy_request` (the
exact admitted ``PolicyCaptureReader`` observation, the pure
supplied-policy wire decoder and the genuine fullscan
supplied-supplied_bytes matcher) under one absolute creator-process
monotonic end established on entry, beginning before capture, for the
exact required operations ``("sources:read",)`` only.

The existing held-search entry is unchanged and still requires both
``"search"`` and ``"sources:read"``; a principal admitted here proves
permission for this source-read operation.  The caller's actual
original scope bytes are bound through the existing provenance
validation (``admit_record("Scope", ...)``), whose strict byte
parsing, duplicate-key and constant refusal and bounds are the only
decode; the validated scope's document and immutable revision
identities must equal the caller's expectations, and the revision must
use the canonical sha256 revision shape accepted by the existing
source admission and per-document rules, enforced at this boundary
before any capture.  The source-scope policy digest is the existing
``embedding-source-scope-v1`` fingerprint over the validated Scope
mapping.  This policy digest is distinct from the original excerpt
carrier's raw scope-bytes checksum (the sha256 over the exact original
scope bytes); the exact scope bytes are preserved on the authorization
for the dependent owner to bind both to the same Scope, and the
immutable original reopen itself stays out of this lane.

Both the reader allowance for the scope under the fresh match's grants
with the caller-owned optional nominal restrictions, and the current
per-document admission of the exact ``(revision_id, scope digest)``
pair, must hold: a scope-allowed case whose exact pair is absent
refuses, and an admitted newer pair leaves the expected old pair
absent.  A genuine narrower restriction alone refuses while the grants
and the document rule still permit the pair; the admitted restrictions
identity is retained on the record for the dependent release owner.

The yielded authorization carries only the exact source-read operation
for downstream admission and retains the full matched operations for
audit. It binds the fresh matching principal (identity, grants, policy
identity and the fixed ``SUPPLIED_POLICY_MATCH_ONLY`` label) and the current selected
publication to the trusted reader that produced them, under the same
one absolute end stored without any relative reset; the later source
owner consumes the bounded ``recheck`` before release, which reuses the
exact shared latch/budget/observation-end semantics of the request
admission.  The raw supplied_bytes is used only for the bounded initial
match and is cleared from the entry's own retained frame on success
and failure; it is not retained in the authorization record, errors or
diagnostics (not a zeroization claim).  Every externally visible
ordinary failure is one fixed input-free ``PolicyRequestError`` with no
own caught payload as cause or context; a non-Exception BaseException
propagates by identity, preserving the owned reader's system
interruption and cleanup semantics.

Boundaries: no public callable or constructor attaches an arbitrary
view to this path; the entry accepts only the exactly admitted
``PolicyCaptureReader``, exact supplied_bytes bytes, the pre-established
end, the expected document/revision identities, the actual scope bytes
and the trusted optional nominal restrictions.  Immutable original
reopening, citation registry changes, source HTTP transport, any new
public API and any public service are out of scope for this donor.
Synthetic tests only: no write, no supplied_bytes provisioning, no current
authority invocation, no dispatch.
"""

from __future__ import annotations

import math
import os
import re
import threading
import time
from dataclasses import dataclass

from .policy_selection import PolicySelection
from .private_policy_capture import PolicyCaptureReader
from .private_policy_request import (
    _MAX_DEADLINE_MS,
    _admit_current_view,
    _recheck_current_selection,
    PolicyRequestError,
)
from .provenance_records import (
    MAX_ADMISSION_BYTES,
    Grants,
    Restrictions,
    admit_record,
    reader_allows,
)
from .schema import fingerprint
from .supplied_policy_eligibility import _find_rule

__all__ = ["SourceReadAuthorization"]

_SOURCE_READ_OPERATIONS = ("sources:read",)
# The canonical sha256 revision shape accepted by the existing source
# admission and per-document rules.
_REVISION_ID_RE = re.compile(r"sha256:[0-9a-f]{64}")


@dataclass(frozen=True, repr=False, slots=True, init=False)
class SourceReadAuthorization:
    """Factory-only private fresh source-read authorization.

    Binds the fresh matching principal, the exact captured selected
    publication and the bound document/revision/scope-digest triple to
    the trusted reader that produced them, under one absolute
    creator-process deadline established on entry.  The exact original
    scope bytes and the admitted caller-owned restrictions identity (or
    None) are retained for the dependent release owner to bind both to
    the same Scope.  Frozen record; its constructor cannot confer
    authority.  Carries no raw supplied_bytes.
    """

    principal_id: str
    grants: Grants
    operations: tuple[str, ...]
    matched_operations: tuple[str, ...]
    policy_id: str
    authorization_status: str
    selection: PolicySelection
    document_id: str
    revision_id: str
    scope_digest: str
    scope_bytes: bytes
    restrictions: Restrictions | None
    _reader: PolicyCaptureReader
    _expected_selection_bytes: bytes
    _end: float
    _owner_pid: int
    _latch_guard: threading.Lock
    _invalid: bool

    def __init__(self, *_args, **_kwargs):
        raise PolicyRequestError()

    def __repr__(self) -> str:
        return "SourceReadAuthorization(<redacted>)"

    def recheck(self, *, deadline_ms: int) -> bool:
        """Reread the same trusted selector under the original request budget.

        The per-check deadline only tightens the remaining time of the
        one absolute deadline established on entry; it can never reset
        it.  Returns True only while the exact selected publication
        bytes still match the captured record and the operation
        completes by its fixed local observation end (the monotonic
        time before the real call plus the capped call duration,
        clipped to the fixed original request end, which is never
        reset).  An observed changed selection, an ordinary
        observation failure after entering the real read (the admitted
        reader's one content-free error for missing, malformed,
        latched-owner or expired conditions; no cause is inferred and
        no extra read is made), or a late completion at the
        post-comparison operation cutoff latches this authorization
        invalid permanently, while the original request end is
        preserved for any subsequent check; later rechecks refuse
        without a further reader call, even if the record is restored.
        A contended span, a foreign creator PID or an exhausted
        original deadline refuses before the read, without latching and
        without any reader call.  A new request captures and admits a
        fresh view instead; the shared reader itself is never latched
        by this authorization.
        """
        return _recheck_current_selection(self, deadline_ms)


def _snapshot_restrictions(restrictions):
    # Re-admit the nominal restrictions through the existing
    # controlled-mapping API: the retained admitted identity for the
    # dependent release owner, and the value applied to the reader
    # allowance.  A nominal instance carrying non-admitted field values
    # refuses here with an ordinary error the shared body normalizes to
    # the one fixed content-free boundary error.
    return admit_record(
        "Restrictions",
        {
            "schema_version": restrictions.schema_version,
            "corpora": restrictions.corpora,
            "versions": restrictions.versions,
        },
    )


def _source_read_builder(document, revision, scope_bytes, restrictions):
    """Record assembly for the shared body, after the genuine match,
    under the same exact absolute end: the existing provenance
    validation of the caller's actual original scope bytes, the caller
    identity expectations, the existing source-scope policy digest
    convention, the reader allowance with the admitted caller-owned
    restrictions and the current per-document admission of the exact
    pair.  Any internal failure is an ordinary ValueError normalized by
    the shared body to the one fixed content-free boundary error.
    """

    def build(reader, captured, policy, match, end):
        # The caller's exact original scope bytes through the existing
        # provenance validation; its strict byte parsing, duplicate-key
        # and constant refusal and bounds are the only decode.
        scope = admit_record("Scope", scope_bytes)
        # The exact document and immutable revision as expected by the
        # caller.
        if scope.document_id != document or scope.revision_id != revision:
            raise ValueError
        # The existing policy digest convention over the validated Scope
        # mapping: distinct from the original excerpt carrier's raw
        # scope-bytes checksum, which the preserved exact bytes let the
        # dependent owner recompute and bind to the same Scope.
        value = scope.model_dump(mode="json")
        digest = fingerprint({"kind": "embedding-source-scope-v1", "scope": value})[7:]
        # Both must hold: the reader allowance for the scope under the
        # fresh match's grants with the caller-owned restrictions, and
        # the current per-document admission of the exact
        # revision/scope-digest pair.  A scope-allowed case whose exact
        # pair is absent refuses; an admitted newer pair leaves the
        # expected old pair absent.
        restrictions_admitted = None
        if restrictions is not None:
            restrictions_admitted = _snapshot_restrictions(restrictions)
        if not reader_allows(scope, match.grants, restrictions_admitted):
            raise ValueError
        rule = _find_rule(policy.documents, scope.document_id)
        if rule is None or (scope.revision_id, digest) not in rule.admitted:
            raise ValueError
        authorization = object.__new__(SourceReadAuthorization)
        object.__setattr__(authorization, "principal_id", match.principal_id)
        object.__setattr__(authorization, "grants", match.grants)
        object.__setattr__(authorization, "operations", _SOURCE_READ_OPERATIONS)
        object.__setattr__(authorization, "matched_operations", match.operations)
        object.__setattr__(authorization, "policy_id", match.policy_id)
        object.__setattr__(authorization, "authorization_status", match.authorization_status)
        object.__setattr__(authorization, "selection", captured.selection)
        object.__setattr__(authorization, "document_id", scope.document_id)
        object.__setattr__(authorization, "revision_id", scope.revision_id)
        object.__setattr__(authorization, "scope_digest", digest)
        object.__setattr__(authorization, "scope_bytes", scope_bytes)
        object.__setattr__(authorization, "restrictions", restrictions_admitted)
        object.__setattr__(authorization, "_reader", reader)
        object.__setattr__(
            authorization, "_expected_selection_bytes", captured.selection.selection_bytes
        )
        object.__setattr__(authorization, "_end", end)
        object.__setattr__(authorization, "_owner_pid", os.getpid())
        object.__setattr__(authorization, "_latch_guard", threading.Lock())
        object.__setattr__(authorization, "_invalid", False)
        return authorization

    return build


def _authorize_source_read_fixed_end(
    reader, supplied_bytes, *, end, document, revision, scope_bytes, restrictions=None
):
    """Fixed private end entry for the one trusted operator-owned
    reader: the caller pre-establishes the exact absolute monotonic end
    before any supplied_bytes or metadata work, and the exact nominal
    reader, the exact finite float end, the remaining budget within the
    existing whole-request ceiling, the expected document identity, the
    canonical sha256 revision shape, the actual scope bytes and the
    trusted optional nominal restrictions are all admitted before any
    reader call.  The genuine fullscan match requires the fresh
    ``("sources:read",)`` operation set only; the same exact end is
    stored on the returned authorization, with no relative reset.  The
    raw supplied_bytes is used only for the bounded initial match and is
    cleared from this entry's own retained frame on success and on
    every failure, without changing the fixed content-free error or the
    identity propagation of a non-Exception BaseException.  This entry
    adds no public callable, no supplied_bytes reference reader, no
    environment, mode, callback or provider.
    """
    try:
        if type(reader) is not PolicyCaptureReader:
            raise PolicyRequestError() from None
        if type(end) is not float or not math.isfinite(end):
            raise PolicyRequestError() from None
        if not 0.0 < end - time.monotonic() <= _MAX_DEADLINE_MS / 1000.0:
            raise PolicyRequestError() from None
        if type(document) is not str or not 1 <= len(document) <= 256:
            raise PolicyRequestError() from None
        if type(revision) is not str or _REVISION_ID_RE.fullmatch(revision) is None:
            raise PolicyRequestError() from None
        if type(scope_bytes) is not bytes or not 1 <= len(scope_bytes) <= MAX_ADMISSION_BYTES:
            raise PolicyRequestError() from None
        if restrictions is not None and type(restrictions) is not Restrictions:
            raise PolicyRequestError() from None
        return _admit_current_view(
            reader,
            supplied_bytes,
            end,
            _SOURCE_READ_OPERATIONS,
            build=_source_read_builder(document, revision, scope_bytes, restrictions),
        )
    finally:
        # The raw supplied_bytes is cleared from this entry's own retained
        # frame on success and on every failure, without changing the
        # fixed content-free error or the identity propagation of a
        # non-Exception BaseException.
        supplied_bytes = None
