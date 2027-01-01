# Reopen completed document jobs

Use this private Python handoff after [document review](document-job-review.md),
[offline count](document-job-count.md) and an independently approved
[document run](document-job-run.md). Keep the exact selection file, each
private run approval and the corresponding verified `COMPLETE` receipts in
protected storage.

Supply the approved absolute selection path and its independently supplied
bare lowercase SHA-256. Supply an exact tuple of 1–128 distinct
`(approval_path, bare_sha256)` tuples from that one selection. Each path is
the absolute path of a protected approval file for a completed target.
The operator independently approves the file pins and the desired output
order. You can choose a subset of the reviewed targets. Each requested
row must pass for the batch to return.

## Reopen two completed jobs

The trusted caller provides `borrow_store(end)`, returning the existing
open derived `Store` for the pinned root. Keep the store open under caller
custody on success, refusal and interruption. Supply one finite absolute
monotonic end with at most 30 seconds remaining on entry. The same
cooperative deadline covers the batch. Supply the two trusted parsed run
receipts and their expected chunk IDs in approval order.

```python
from collections.abc import Callable

from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_document_reopen import (
    ReopenedDocumentBatch,
    reopen_document_batch,
)


def reopen_two_completed_jobs(
    *,
    input_path: str,
    input_sha256: str,
    approval_pins: tuple[tuple[str, str], tuple[str, str]],
    expected_chunk_ids: tuple[str, str],
    receipts: tuple[dict[str, object], dict[str, object]],
    borrow_store: Callable[[float], Store],
    end: float,
) -> ReopenedDocumentBatch:
    refused = "completed document receipts disagree"
    if len(approval_pins) != 2 or len(expected_chunk_ids) != 2 or len(receipts) != 2:
        raise ValueError(refused)
    for receipt in receipts:
        if (
            type(receipt) is not dict
            or type(receipt.get("schema")) is not int
            or receipt["schema"] != 1
            or receipt.get("status") != "COMPLETE"
            or receipt.get("durable_status") != "COMPLETE"
            or receipt.get("store_cleanup") != "clean"
        ):
            raise ValueError(refused)

    reopened = reopen_document_batch(
        input_path,
        input_sha256,
        approval_pins=approval_pins,
        borrow_store=borrow_store,
        end=end,
    )
    if reopened.chunk_ids != expected_chunk_ids or len(reopened.evidence) != 2:
        raise ValueError(refused)
    for evidence, receipt in zip(reopened.evidence, receipts, strict=True):
        if (
            evidence.job_id != receipt.get("job_id")
            or evidence.plan_sha256 != receipt.get("plan_sha256")
            or evidence.accepted_member_sha256 != receipt.get("member_sha256")
        ):
            raise ValueError(refused)
    return reopened
```

The adapter rechecks the input and approval pins, reconstructs the full
review, and binds each requested job, plan, chunk and journal to current
authority and verified existing `COMPLETE` state. It performs no
redispatch or repair. Ordinary failure raises `DocumentReopenRefused`
with `private document reopen refused` and returns no rows.
Interruptions propagate.

Keep the typed result private. The result carries `original_root`,
`derived_root`, `bundle_id` and `native_page_sha256` for the batch.
Use `chunk_ids`, `approvals`, `group.requests` and `evidence` in the
order of the approval pins. The example checks the ordered chunk IDs from
the known review and compares each fresh job ID, plan digest and accepted
member digest with the corresponding receipt. Keep the container locator
with that receipt. Reconcile protected records after a mismatch before
continuing.

## Hand off to separately approved operations

Historic configuration and count evidence describe the earlier run only.
Reopening checks the original authority file pin and current policy,
without reading historic config files or doing new counts. Treat the
result as evidence from a bounded check. Keep the roots, pins and store
custody protected for any later operation.

Use the typed approval and selected chunk to
[prepare and independently approve a serving packet](document-preparation.md#4-approve-the-serving-batch-check-fit-and-select).
For [offline production and publication](document-preparation.md#3-produce-and-publish-an-enriched-candidate),
bind the group for the separately approved operation and supply the
existing worker authorization, reservation and pinned inputs. The producer
still verifies the `COMPLETE` owner freshly before GPU work. Reopening
grants neither launch nor publication authority.
