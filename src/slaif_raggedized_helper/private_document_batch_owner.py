"""Prepare private offline owner requests for approved targets of one document.

The caller supplies the protected approval and target selection, keeps the
original, derived and journal path associations stable, and owns the derived
store through consumption. Preparation checks those roots, reconstructs the
exact approved annotation plan and rechecks the approved authority. Its
temporary readers close before the caller lends a store.

Group preparation pairs an ordered tuple of target IDs with approvals in the
same order. Each target has its own exact plan and journal check. The builders
and requests use the same grants and restrictions from one checked authority.
All requests use one policy observer bound to the original end and one caller
store. The producer uses that observer when consuming each request's builder.
The caller protects all roots throughout preparation and consumption.

The producer must still use the fresh, existing-COMPLETE owner check to
verify the journal and accepted member. A prepared request carries inputs
for that check. For one separately approved offline operation, the trusted
caller can explicitly bind new observations of the same pinned authority
with `bind_document_batch_operation`.
"""

from collections.abc import Callable
from dataclasses import dataclass, replace
from hashlib import sha256
from itertools import combinations
import math
import os
from pathlib import Path
from time import monotonic

from .context_bundle_inputs import _TARGET_ID
from .context_command import _real_under, _root_identity
from .derived_store import Store
from .enriched_embedding_batch_plan import OwnerRequest
from .private_online_serving_annotation_authority import (
    ApprovedServingAnnotationAuthority,
    read_approved_serving_annotation_authority,
)
from .private_online_serving_document_annotation import (
    ServingDocumentAnnotationApproval,
    _check_journal,
)
from .private_online_serving_document_job import _remaining, prepare_serving_document_job
from .private_policy_capture import _root_path_ok
from .raw_lexical_search import _authority


class DocumentBatchOwnerRefused(ValueError):
    """Fixed refusal of an unavailable or mismatched owner request."""

    def __init__(self) -> None:
        super().__init__("private document batch owner refused")


@dataclass(frozen=True, repr=False, slots=True)
class PreparedDocumentBatchOwner:
    """One typed request and the checked authority used to bind it."""

    authority: ApprovedServingAnnotationAuthority
    policy_observation: Callable[[], str]
    request: OwnerRequest


@dataclass(frozen=True, repr=False, slots=True)
class PreparedDocumentBatchGroup:
    """Ordered owner requests with the shared authority and policy observation."""

    authority: ApprovedServingAnnotationAuthority
    policy_observation: Callable[[], str]
    requests: tuple[OwnerRequest, ...]


def bind_document_batch_operation(
    prepared: PreparedDocumentBatchOwner | PreparedDocumentBatchGroup,
    *,
    operation_end: float,
    cold_gpu_batch: bool = False,
) -> PreparedDocumentBatchOwner | PreparedDocumentBatchGroup:
    """Bind the same approved requests for one separately approved offline operation.

    The trusted private caller supplies a finite absolute monotonic end
    with at most 120 seconds remaining by default. For a separately approved
    cold offline GPU batch, the caller may explicitly set cold_gpu_batch=True
    to allow up to 900 seconds and remains responsible for protecting the
    roots and keeping the existing store open. This observation window
    does not authorize a launch or extend a live worker. The producer still
    requires distinct GPU authorization and fresh COMPLETE verification.
    Each observation checks the original file pin under a cooperative
    deadline of at most 30 seconds, clipped to the fixed operation end.
    The observation is current at its check. The original observer retains
    the preparation deadline.
    """
    def observe() -> str:
        try:
            now = monotonic()
            if now < operation_end:
                read_end = min(operation_end, now + 30.0)
                policy = authority.bind(read_end)()
                if policy == authority.policy and monotonic() < read_end:
                    return policy
        except Exception:
            pass
        raise DocumentBatchOwnerRefused() from None

    try:
        if (
            type(prepared) not in (PreparedDocumentBatchOwner, PreparedDocumentBatchGroup)
            or type(cold_gpu_batch) is not bool
            or type(operation_end) is not float
            or not math.isfinite(operation_end)
            or not 0.0 < operation_end - monotonic() <= (900.0 if cold_gpu_batch else 120.0)
        ):
            raise DocumentBatchOwnerRefused()

        authority = prepared.authority
        observe()
        if type(prepared) is PreparedDocumentBatchOwner:
            bound = replace(
                prepared, policy_observation=observe,
                request=replace(prepared.request, policy_observation=observe),
            )
        else:
            bound = replace(
                prepared, policy_observation=observe,
                requests=tuple(replace(request, policy_observation=observe)
                               for request in prepared.requests),
            )
        if monotonic() < operation_end:
            return bound
    except Exception:
        pass
    raise DocumentBatchOwnerRefused() from None


def _check_store(store: Store, identity: tuple[int, int]) -> None:
    if type(store) is not Store:
        raise DocumentBatchOwnerRefused()

    guard = store._read_guard if store._existing else store._lock
    if not guard.acquire(blocking=False):
        raise DocumentBatchOwnerRefused()
    try:
        if store._closed:
            raise DocumentBatchOwnerRefused()
        if store._existing:
            store._held_tree(store._manifests)
            fd = store._root_fd
        else:
            fd = store._fds[0]
        held = os.fstat(fd)
        if (held.st_dev, held.st_ino) != identity:
            raise DocumentBatchOwnerRefused()
    finally:
        guard.release()


def _check_shared_authority(shared, approved) -> None:
    if type(shared) is not ApprovedServingAnnotationAuthority:
        raise DocumentBatchOwnerRefused()
    for name in ("_path", "_expected_sha256", "template_id", "policy", "runtime"):
        expected = getattr(approved, name)
        supplied = getattr(shared, name)
        if type(supplied) is not type(expected) or supplied != expected:
            raise DocumentBatchOwnerRefused()
    if _authority(shared.grants, shared.restrictions) != (approved.grants, approved.restrictions):
        raise DocumentBatchOwnerRefused()


def prepare_document_batch_owner(
    original_root: str,
    derived_root: str,
    bundle_id: str,
    target_chunk_id: str,
    *,
    approval: ServingDocumentAnnotationApproval,
    borrow_store: Callable[[float], Store],
    end: float,
    native_page_sha256: str | None = None,
    shared_authority: ApprovedServingAnnotationAuthority | None = None,
) -> PreparedDocumentBatchOwner:
    """Verify one target under the caller's original absolute monotonic end.

    The remaining allowance at entry is at most 30 seconds. The callable
    receives that same end and returns an open store under caller custody.
    Preparation owns no part of the borrowed store's lifetime, even on refusal.
    An explicitly shared authority must match the freshly checked approval.
    """
    group = prepare_document_batch_group(
        original_root, derived_root, bundle_id, (target_chunk_id,),
        approvals=(approval,), borrow_store=borrow_store, end=end,
        native_page_sha256=native_page_sha256, shared_authority=shared_authority,
    )
    return PreparedDocumentBatchOwner(group.authority, group.policy_observation, group.requests[0])


def prepare_document_batch_group(
    original_root: str,
    derived_root: str,
    bundle_id: str,
    target_chunk_ids: tuple[str, ...],
    *,
    approvals: tuple[ServingDocumentAnnotationApproval, ...],
    borrow_store: Callable[[float], Store],
    end: float,
    native_page_sha256: str | None = None,
    shared_authority: ApprovedServingAnnotationAuthority | None = None,
) -> PreparedDocumentBatchGroup:
    """Prepare 1–128 distinct targets with one store borrow and one handoff recheck.

    Approvals must agree on authority path and digest, model, sampling and
    output reserve. Each plan is rebuilt from the same bundle and optional
    native page pin under the caller's original absolute end. The caller
    retains store custody on success, refusal and interruption.

    The authority selects the approved V1 or V2 whole-parent template.
    A caller may reuse a previous group's authority by identity when it
    matches this group's independently checked file and approved fields.
    The private Gateway handoff prepares owner requests for
    completed annotation readback.
    """
    try:
        _remaining(end)
        if (
            type(target_chunk_ids) is not tuple
            or not 1 <= len(target_chunk_ids) <= 128
            or type(approvals) is not tuple
            or len(approvals) != len(target_chunk_ids)
            or not callable(borrow_store)
            or any(type(chunk_id) is not str or _TARGET_ID.fullmatch(chunk_id) is None
                   for chunk_id in target_chunk_ids)
            or len(set(target_chunk_ids)) != len(target_chunk_ids)
        ):
            raise DocumentBatchOwnerRefused()

        first = approvals[0]
        protected = []
        for approval in approvals:
            _remaining(end)
            if (
                type(approval) is not ServingDocumentAnnotationApproval
                or type(approval.authority_path) is not str
                or type(approval.authority_sha256) is not str
                or type(approval.job_id) is not str
                or type(approval.plan_sha256) is not str
                or type(approval.journal_device) is not int
                or type(approval.journal_inode) is not int
                or approval.authority_path != first.authority_path
                or approval.authority_sha256 != first.authority_sha256
                or approval.model != first.model
                or approval.sampling != first.sampling
                or approval.output_reserve != first.output_reserve
            ):
                raise DocumentBatchOwnerRefused()

            paths = (original_root, derived_root, approval.journal_root)
            if not all(_root_path_ok(path) for path in paths):
                raise DocumentBatchOwnerRefused()
            roots = tuple(_root_identity(path) for path in paths)
            for (left, left_id), (right, right_id) in combinations(roots, 2):
                if left_id == right_id or _real_under(left, right) or _real_under(right, left):
                    raise DocumentBatchOwnerRefused()
            _check_journal(approval)
            protected.append((paths, roots))
        _remaining(end)

        approved = read_approved_serving_annotation_authority(
            first.authority_path, first.authority_sha256, end,
        )
        if approved is None:
            raise DocumentBatchOwnerRefused()
        authority = approved
        if shared_authority is not None:
            _check_shared_authority(shared_authority, approved)
            authority = shared_authority
        grants, restrictions = authority.grants, authority.restrictions
        observe = authority.bind(end)

        def check_shared():
            if shared_authority is not None:
                _check_shared_authority(shared_authority, approved)
                if authority.grants is not grants or authority.restrictions is not restrictions:
                    raise DocumentBatchOwnerRefused()

        prepared_jobs = []
        for chunk_id, approval in zip(target_chunk_ids, approvals, strict=True):
            prepared = prepare_serving_document_job(
                original_root,
                derived_root,
                bundle_id,
                chunk_id,
                grants=grants,
                restrictions=restrictions,
                model=approval.model,
                sampling=approval.sampling,
                output_reserve=approval.output_reserve,
                policy=authority.policy,
                runtime=authority.runtime,
                end=end,
                native_page_sha256=native_page_sha256,
                template_id=authority.template_id,
            )
            plan = prepared.plan
            if (
                plan.job_id != approval.job_id
                or sha256(plan.plan_bytes).hexdigest() != approval.plan_sha256
            ):
                raise DocumentBatchOwnerRefused()
            prepared_jobs.append(prepared)
        check_shared()
        _remaining(end)

        store = borrow_store(end)
        _, (_, derived_identity), _ = protected[0][1]
        for approval, (paths, roots) in zip(approvals, protected, strict=True):
            _remaining(end)
            if tuple(_root_identity(path) for path in paths) != roots:
                raise DocumentBatchOwnerRefused()
            _check_journal(approval)
        _check_store(store, derived_identity)
        _remaining(end)
        check_shared()
        if observe() != authority.policy:
            raise DocumentBatchOwnerRefused()

        check_shared()

        requests = []
        for prepared, approval in zip(prepared_jobs, approvals, strict=True):
            inputs = prepared.inputs
            requests.append(OwnerRequest(
                journal_root=Path(approval.journal_root),
                plan_bytes=prepared.plan.plan_bytes,
                builder=prepared.builder,
                original=inputs.revision,
                registry=inputs.registry,
                approved_blocks=inputs.blocks,
                target=inputs.target,
                grants=inputs.grants,
                restrictions=inputs.restrictions,
                template_id=authority.template_id,
                policy=authority.policy,
                runtime=authority.runtime,
                policy_observation=observe,
                store=store,
            ))
        _remaining(end)
        return PreparedDocumentBatchGroup(authority, observe, tuple(requests))
    except Exception:
        pass
    raise DocumentBatchOwnerRefused() from None
