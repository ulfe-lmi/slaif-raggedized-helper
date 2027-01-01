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

## Export serving inputs from one approved selection

In a build that includes `raggedized document export`, prepare the existing
serving packet files from an explicit ordered subset of completed jobs.
Use the protected selection file and its independently approved bare
lowercase SHA-256. For each requested job, use the protected run approval
from that same selection and its approved digest. Check the trusted run
receipt for schema 1, `COMPLETE` status and durable status, clean store
cleanup, the exact job ID and the accepted member's bare lowercase
SHA-256. Supply the output root for that job's later command. Its config
path comes from the same approved run. Protect and separately validate
those config and output paths before later use.

The batch establishes membership of the requested jobs only. It gives no
coverage assurance for other targets in the selection. Include every job
you want in the exact order you approve. Export does no discovery or
implicit expansion.

Choose a new, empty destination directory owned by the operator's effective
user at mode `0700`. Keep it under exclusive operator custody with stable
device and inode identity through the command. Keep it separate from every
input file and protected root, including the original, derived and journal
stores, the approved run config and each future output root. Protect the
input manifest, selection, run approvals and receipt records separately.
Use the existing checked absolute path grammar for every path.

Use local Linux storage that supports unnamed `O_TMPFILE` staging,
non-replacing links through `/proc/self/fd`, `flock`, and `fsync` on files
and directories. The command refuses when it cannot use these operations.
It has no named staging fallback.

The following example creates the directory and writes the closed version
1 input in a separate protected directory. Pass trusted receipt and pin
values for just the separately approved subset, in the intended order.

```python
from hashlib import sha256
import json


def write_export_input(input_path, selection_path, selection_sha256, directory, ordered_jobs):
    # All paths are approved absolute paths. Each job combines an approved pin,
    # its trusted parsed run receipt, and the intended later output root.
    jobs = []
    for approval_path, approval_sha256, receipt, output_root in ordered_jobs:
        if (
            type(receipt.get("schema")) is not int
            or receipt["schema"] != 1
            or receipt.get("status") != "COMPLETE"
            or receipt.get("durable_status") != "COMPLETE"
            or receipt.get("store_cleanup") != "clean"
        ):
            raise ValueError("completed document receipts disagree")
        jobs.append({
            "approval_path": str(approval_path),
            "approval_sha256": approval_sha256,
            "job_id": receipt["job_id"],
            "member_sha256": receipt["member_sha256"],
            "output_root": str(output_root),
        })
    if not 1 <= len(jobs) <= 128:
        raise ValueError("document export row count refused")

    directory.mkdir(mode=0o700)
    identity = directory.stat()
    manifest = {
        "schema": 1,
        "selection_path": str(selection_path),
        "selection_sha256": selection_sha256,
        "directory": str(directory),
        "directory_device": identity.st_dev,
        "directory_inode": identity.st_ino,
        "jobs": jobs,
    }
    raw = json.dumps(manifest, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode(
        "ascii"
    ) + b"\n"
    if len(raw) > 1024 * 1024:
        raise ValueError("document export input too large")
    with open(input_path, "xb", opener=_open_private) as out:
        out.write(raw)
    return sha256(raw).hexdigest()


def _open_private(path, flags):
    import os

    return os.open(path, flags, 0o600)
```

Set `EXPORT_INPUT` to the exact protected input path and
`EXPORT_INPUT_SHA256` to the independently approved digest of its bytes.

```sh
raggedized document export --input "$EXPORT_INPUT" --input-sha256 "$EXPORT_INPUT_SHA256"
```

The command creates `plan-001.json` and `declaration-001.json` for the
first job, with numbered pairs through the last requested job, followed
by `jobs.json`. Each file is created individually with final mode `0400`.
The command never overwrites or removes existing files. Success exits 0
and prints one compact JSON line with schema 1, status `PREPARED`,
the integer row count and `batch_sha256`, the bare lowercase digest of
the exact `jobs.json`. Keep the batch and generated files private. Check
the receipt, exact files, digests and order before using the batch for the
[separate serving approval](document-preparation.md#4-approve-the-serving-batch-check-fit-and-select).
Export neither loads the run config nor starts serving or approves a
snapshot.

An ordinary refusal exits 2 with
`{"schema":1,"status":"export_refused"}`. The command uses one deadline of
at most 30 seconds through final confirmation. Failure, interruption or
an uncertain receipt can leave private files in the destination. The
group is usable only after verified success and clean release. Keep
uncertain files private and unapproved while reconciling the exact input,
directory identity, job pins and receipts. Use a newly approved empty
directory for any later export after reconciliation.
