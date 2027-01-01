"""Reopen an independently approved group of completed document jobs."""

from collections.abc import Callable
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path

from . import enriched_retrieval as enriched
from . import private_document_job_review as review
from . import private_document_review_cli as review_cli
from . import private_document_run_cli as run_cli
from .derived_store import Store
from .private_document_batch_owner import (
    PreparedDocumentBatchGroup,
    _check_store,
    prepare_document_batch_group,
)
from .private_online_serving_document_annotation import (
    ServingDocumentAnnotationApproval,
    _check_journal,
)
from .private_online_serving_document_job import _remaining
from .private_online_serving_owner_inventory import _MAX_ROWS, _check_journal_roots
from .private_policy_capture import _root_path_ok

__all__ = ["DocumentReopenRefused", "ReopenedDocumentBatch", "reopen_document_batch"]


@dataclass(frozen=True, slots=True, repr=False)
class ReopenedDocumentBatch:
    original_root: str
    derived_root: str
    bundle_id: str
    native_page_sha256: str | None
    chunk_ids: tuple[str, ...]
    approvals: tuple[ServingDocumentAnnotationApproval, ...]
    group: PreparedDocumentBatchGroup
    evidence: tuple[enriched.VerifiedOwnerEvidence, ...]


class DocumentReopenRefused(ValueError):
    """Fixed refusal for an incomplete or mismatched reopen."""

    def __init__(self) -> None:
        super().__init__("private document reopen refused")


def _read_approvals(approval_pins, input_sha256, end):
    if (type(approval_pins) is not tuple or not 1 <= len(approval_pins) <= _MAX_ROWS
            or any(type(pin) is not tuple or len(pin) != 2 or not _root_path_ok(pin[0])
                   or not review._bare_digest(pin[1]) for pin in approval_pins)
            or len({path for path, _ in approval_pins}) != len(approval_pins)):
        raise DocumentReopenRefused()
    approvals = tuple(
        run_cli._approval(run_cli._read_pinned(path, pin, run_cli._APPROVAL_CAP, end), input_sha256)
        for path, pin in approval_pins
    )
    if (any(not _root_path_ok(approval["config_path"]) for approval in approvals)
            or len({approval["job_id"] for approval in approvals}) != len(approvals)):
        raise DocumentReopenRefused()
    return approvals


def _join(selection, approved, input_sha256, end):
    line = review_cli._review_selection(selection, input_sha256, end)
    review_sha = sha256((line + "\n").encode("ascii")).hexdigest()
    if any(approval["review_sha256"] != review_sha for approval in approved):
        raise DocumentReopenRefused()
    rows = json.loads(line)["jobs"]
    jobs = {row["job_id"]: row for row in rows}
    if len(jobs) != len(rows):
        raise DocumentReopenRefused()
    targets = {chunk: (journal, device, inode)
               for chunk, journal, device, inode in selection["targets"]}
    chunks = []
    approvals = []
    for approval in approved:
        row = jobs[approval["job_id"]]
        chunk = row["chunk_id"]
        journal, device, inode = targets[chunk]
        if (row["plan_sha256"] != approval["plan_sha256"]
                or (row["journal_device"], row["journal_inode"]) != (device, inode)):
            raise DocumentReopenRefused()
        chunks.append(chunk)
        approvals.append(ServingDocumentAnnotationApproval(
            authority_path=selection["authority_path"],
            authority_sha256=selection["authority_sha256"],
            job_id=approval["job_id"], plan_sha256=approval["plan_sha256"],
            model=selection["model"], sampling=selection["sampling"],
            output_reserve=selection["output_reserve"], journal_root=journal,
            journal_device=device, journal_inode=inode,
        ))
    if len(set(chunks)) != len(chunks):
        raise DocumentReopenRefused()
    return tuple(chunks), tuple(approvals)


def _observe_complete(group, chunk_ids, approvals, end):
    evidence = []
    for request, chunk, approval in zip(group.requests, chunk_ids, approvals, strict=True):
        _remaining(end)
        if (request.target.chunk_id != chunk or request.journal_root != Path(approval.journal_root)
                or sha256(request.plan_bytes).hexdigest() != approval.plan_sha256):
            raise DocumentReopenRefused()
        _check_journal(approval)
        rendered, observed = enriched._owned_enriched_text_complete(**vars(request))
        if (type(observed) is not enriched.VerifiedOwnerEvidence
                or observed.job_id != approval.job_id
                or observed.plan_sha256 != approval.plan_sha256
                or rendered.chunk_id != chunk
                or not review._bare_digest(observed.accepted_member_sha256)
                or rendered.annotation_digest != observed.accepted_member_sha256):
            raise DocumentReopenRefused()
        evidence.append(observed)
        del rendered
    return tuple(evidence)


def reopen_document_batch(
    input_path: str,
    input_sha256: str,
    *,
    approval_pins: tuple[tuple[str, str], ...],
    borrow_store: Callable[[float], Store],
    end: float,
) -> ReopenedDocumentBatch:
    """Verify all selected COMPLETE jobs in approval order under the caller's end."""
    try:
        _remaining(end)
        if not review._bare_digest(input_sha256) or not callable(borrow_store):
            raise DocumentReopenRefused()
        approved = _read_approvals(approval_pins, input_sha256, end)
        selection = review_cli._read_selection(input_path, input_sha256, end)
        original, derived = selection["original_root"], selection["derived_root"]
        bundle, native = selection["bundle_id"], selection["native_page_sha256"]
        journals = review._journal_pins(selection["targets"])
        paths = (original, derived, *journals)
        if not all(_root_path_ok(path) for path in paths):
            raise DocumentReopenRefused()
        roots = review._observe_roots(paths, end)
        chunks, approvals = _join(selection, approved, input_sha256, end)
        if review._observe_roots(paths, end) != roots:
            raise DocumentReopenRefused()
        group = prepare_document_batch_group(
            original, derived, bundle, chunks, approvals=approvals, borrow_store=borrow_store,
            native_page_sha256=native, end=end,
        )
        evidence = _observe_complete(group, chunks, approvals, end)

        run_cli._read_pinned(input_path, input_sha256, review_cli._MAX_INPUT_BYTES, end)
        for path, pin in approval_pins:
            run_cli._read_pinned(path, pin, run_cli._APPROVAL_CAP, end)
        if review._observe_roots(paths, end) != roots:
            raise DocumentReopenRefused()
        _check_journal_roots(journals, end)
        _check_store(group.requests[0].store, roots[1][1])
        if group.policy_observation() != group.authority.policy:
            raise DocumentReopenRefused()
        _remaining(end)
        return ReopenedDocumentBatch(
            original, derived, bundle, native, chunks, approvals, group, evidence,
        )
    except Exception:
        pass
    raise DocumentReopenRefused() from None
