# Prepare documents for checked private serving

This workflow starts with approved originals and ends with a selected enriched
snapshot and independently approved serving inputs. It uses private Python
interfaces. The existing [ingestion operator](../ingestion-operator.md) covers
`raggedized chunk`, `raggedized chunk inspect` and `raggedized chunk targets`. Use the
[checked serving plan guide](serving-plan-run.md) for runtime inputs and startup.

Use the [review](document-job-review.md), [count](document-job-count.md)
and [approved run](document-job-run.md) guides for the operator sequence.
Then [reopen completed jobs](document-job-reopen.md) for verified readback
and the ordered owner handoff.

## 1. Verify the original and approve one target

Keep the original revision, its original bytes and scope, and the derived
bundle in protected stores. `OriginalStore.read_original` returns the exact
stored source bytes for a revision. Bundle verification checks the retained
original and derived records. Choose the exact bundle and chunk under current
grants and restrictions. For structured plain text or Markdown, the bundle must have
the `structured_text` adapter and `complete_text` status. [Original store](../../src/slaif_raggedized_helper/source_admission.py) ·
[Bundle input checks](../../src/slaif_raggedized_helper/context_bundle_inputs.py)

For PDF, first use `native_page_pin` offline with the verified stores, exact
bundle and independently reviewed PDF runtime and policy. It compares a fresh
extraction with the stored text, page references, positions, order and
uncertainty, then returns a bare SHA-256 digest. Record it in protected
approval as `native_page_sha256`. The loader later checks that pin against
the stored bundle, original, revision and extraction identity without
re-extracting. It requires a title, version, nonempty blocks and pages, and
`native_text` on every page of the `pdf_pages` bundle. Partial or visual-only
coverage is unavailable to this workflow. The comparison preserves
reading-order uncertainty and covers native extraction only.
[PDF comparison](../../tests/integration/test_private_native_page_comparison.py)

### Select a chunk for a private job

Start with the exact `bundle_id` from your verified preparation or inspect
result. Run [chunk targets](../ingestion-operator.md#list-chunk-targets-in-a-verified-bundle)
for that bundle and follow each non-null `next_offset` until you find the
target you intend to review. Check the returned revision and bundle status
against the approved original and inspect the intended chunk in your
protected records. Approve the exact bundle and chunk pair under current
grants and restrictions before preparing the job. A listed ID is private
metadata and does not by itself establish approval.

#### Review several jobs in order

Use `prepare_document_job_review` to prepare a private review set for one
verified bundle. Supply exact listed chunk IDs in the order you want reviewed.
Use pre-existing protected journal directories and independently verified
device and inode numbers. Keep the original, derived and journal roots
disjoint. Supply the approved model, sampling, output reserve and authority
file with its bare SHA-256 pin. For a native PDF, also supply the separate
digest from [chunk verify-pdf](../ingestion-operator.md#verify-a-native-pdf-bundle)
for this bundle. Use `None` for structured text.

```python
from hashlib import sha256
from time import monotonic

from slaif_raggedized_helper.private_document_job_review import prepare_document_job_review
from slaif_raggedized_helper.private_online_serving_document_annotation import (
    ServingDocumentAnnotationApproval,
)

targets = (
    (first_chunk_id, first_journal_root, first_journal_device, first_journal_inode),
    (second_chunk_id, second_journal_root, second_journal_device, second_journal_inode),
)
review_options = dict(
    authority_path=approved_authority_path,
    authority_sha256=approved_authority_sha256,
    model=approved_model,
    sampling=approved_sampling,
    output_reserve=approved_output_reserve,
)
reviews = prepare_document_job_review(
    original_root, derived_root, approved_bundle_id, targets,
    **review_options, end=monotonic() + 30.0,
    native_page_sha256=approved_native_page_sha256,
)
if tuple(row.chunk_id for row in reviews) != tuple(row[0] for row in targets):
    raise ValueError("review order mismatch")
for row in reviews:
    if sha256(row.plan_bytes).hexdigest() != row.plan_sha256:
        raise ValueError("review digest mismatch")

# Call only after independent approval of the exact review and its input settings.
def carry_approved_review(row):
    return ServingDocumentAnnotationApproval(
        **review_options,
        job_id=row.job_id,
        plan_sha256=row.plan_sha256,
        journal_root=row.journal_root,
        journal_device=row.journal_device,
        journal_inode=row.journal_inode,
    )
```

Keep each review private and retain its exact bundle and chunk IDs,
`plan_bytes` and PDF pin alongside the shared input settings for independent
approval. Carry those same IDs and PDF pin separately to the later annotation
call. Review preparation issues no approval and leaves stores and journals
unchanged. One ordinary failure raises `DocumentJobReviewRefused` for the
whole set with no partial result or input details. Interruptions propagate.
The cooperative checks use one original absolute end with at most 30 seconds
remaining at entry. The set allows 1–128 distinct targets, with at most
8,388,608 aggregate plan bytes and 33,554,432 verified block characters,
counting a shared parent per target. Root, journal and authority checks
observe current state at bounded points. Later annotation requires its own
current checks.

#### Prepare one job

For a reviewed `structured_text` bundle with `complete_text` status, use
the returned bare bundle ID as `approved_bundle_id` and the selected entry
from `chunk_ids`, including its prefix, as `approved_target_chunk_id` in
your operator program. Supply the actual approved job options, including the
current grants and restrictions and a fresh monotonic end.

```python
from slaif_raggedized_helper.private_online_serving_document_job import (
    prepare_serving_document_job,
)

job = prepare_serving_document_job(
    original_root=original_root,
    derived_root=derived_root,
    bundle_id=approved_bundle_id,
    target_chunk_id=approved_target_chunk_id,
    **approved_job_options,
)
```

For a native PDF, use [chunk verify-pdf](../ingestion-operator.md#verify-a-native-pdf-bundle)
to obtain the comparison digest for that same bundle. Record the returned
`native_page_sha256` with the independently approved target and pass it
in `approved_job_options`. The source still needs a nonblank title and
version. The job still requires current grants, any narrower restrictions,
and complete native coverage. An ID from a partial PDF cannot make the
bundle eligible.

Call `prepare_serving_document_job` with the two roots, bundle and target IDs,
current grants and restrictions, approved model and sampling, output reserve,
policy and optional runtime identity, and the PDF pin when applicable. It
closes both verified readers and reconstructs the whole-parent request from
the approved original blocks. The returned job includes `plan.plan_bytes`,
the job ID, verified inputs and the request builder. Review the exact plan
independently. `ServingDocumentAnnotationApproval` carries the approved
authority file path and digest, job ID, bare SHA-256 of the plan bytes, model,
sampling, output reserve, and the journal root's path, device and inode.
Protect the disjoint original, derived and journal roots and their path
associations. The journal root is caller-owned with mode `0700`.
[Job preparation](../../src/slaif_raggedized_helper/private_online_serving_document_job.py) ·
[Approval reader](../../src/slaif_raggedized_helper/private_online_serving_annotation_authority.py)

The private job defaults to `context-annotation-template-v1`. For the compact
support template, explicitly pass `template_id="context-annotation-template-v2"`
to `prepare_serving_document_job` and record that same `template_id` in the
independently approved authority file. V2 is for whole-parent document
annotation on `gateway-responses` through these private Python interfaces.
The plan binds the selection. A template change requires a newly reviewed plan
and approval.

## 2. Obtain and verify durable annotation

Call `run_serving_document_annotation` for the same bundle and target with
that approval, the configured Gateway, the independently approved runtime
scope and `GatewayTextCountDeclaration`, and the same PDF pin if applicable.
For each preparation or annotation operation supply one finite absolute
monotonic end with positive time and at most 30 seconds remaining on entry.
The end is shared across the operation's reads, checks and cleanup. Checks
are cooperative, and a filesystem call can block. Use `call_allowance=1`
for one eligible dispatch with internal retries disabled, or `0` for
inspection and eligible reuse or repair without generation.
[Annotation entry](../../src/slaif_raggedized_helper/private_online_serving_document_annotation.py)

The configured Gateway Responses route must support JSON object mode. The
request sends `text.format.type = json_object` and validation requires exactly
`context`, `support_block_ids` and `needs_review` in the reply. A plain-text
route or a JSON-looking reply from a diagnostic does not establish support
for this request contract. The declaration binds the route, runtime scope, tokenizer policy,
template identity, context capacity and payload cap. Its
`GatewayTextCounterWithEnd` callback measures the exact Gateway payload using the deployed tokenizer and render
policy under the clipped dispatch end. The measured input plus requested
output reserve must fit the approved context capacity. Missing or invalid
counts refuse dispatch. Establish count parity separately with independent
reference renders or token traces. The Gateway owns routing, quota and
accounting. Returned usage, when available, describes the response after
dispatch. It cannot supply the pre-dispatch count.
[Gateway budget](../../src/slaif_raggedized_helper/private_online_serving_gateway_budget.py) ·
[Annotation validation](../../src/slaif_raggedized_helper/context_validation.py)

For V2, the configured route must independently declare both `json_mode=true`
and `reasoning_none=true`, including for reuse. The Responses `input` is an
array with one `type: "message"`, `role: "user"` item. Its `content` contains
two `type: "input_text"` items in order, the parent and then the target. V2
uses the JSON object format above and sends `reasoning.effort = "none"`.

The V2 reply has exactly `context` (one or two sentences), `support_block_ids`
(an array of labels such as `B0` for original block `order=0`), and
`needs_review` (a boolean). Labels follow the original block order values in
the approved parent. Validation resolves them to original block IDs, which
are stored in the accepted member in reply order.
[Support label mapping](../../src/slaif_raggedized_helper/context_order_labels.py)

The synthetic V2 repeat test uses the same approved plan with
`call_allowance=0` and reads the same verified member with zero counts and no
additional request. Reuse still checks the current route declarations,
authority, source scope, applicable PDF pin, journal identity and stored
member.
[V2 annotation tests](../../tests/integration/test_document_annotation_template.py) ·
[V2 readback tests](../../tests/integration/test_annotation_label_readback.py)

The operation rebuilds the exact approved plan and rechecks authority and
journal identity, including at the dispatch boundary after counting. It
validates output against approved original blocks and scope, durably publishes
the accepted member before marking the journal `COMPLETE`, and reopens
the exact output for verification. A `COMPLETE` receipt carries the container
and member digest after clean store release. The receipt is metadata.
`Store.load` exposes the accepted member's bytes for private readback. `RETAINED` reports an inspected
state, and `REFUSED` withholds the locator. Review retained or uncertain
outcomes against the journal and store before any further action. Rejected,
review-needed and unavailable annotation keep the target out of this enriched
path. Original-only snapshots use a separate offline construction path.
Checked serving accepts only an enriched selection with verified owners.
Review sample and high-risk annotations against the originals for semantic
support. Generated context is for retrieval, while answers cite original
spans or approved native page evidence.
[Text annotation tests](../../tests/integration/test_private_online_serving_document_annotation.py) ·
[Native PDF annotation journey](../../tests/integration/test_private_native_annotation_journey.py)

## 3. Produce and publish an enriched candidate

Before preparing owners, list the intended chunk IDs from each verified
bundle and count them. Group preparation accepts up to 128 distinct targets
per bundle. The default worker wire policy allows eight rows, so a group
of nine targets is refused by the enriched plan before token counting or encoding
with that policy. `publish_enriched_corpus` takes one produced batch per
active bundle. All intended rows for a bundle must fit one approved batch.
Repeated entries for the same bundle are refused and cannot concatenate.

For a new, independently approved launch for nine targets, prepare a copy
of the intended `LaunchInputs` with an explicit row bound. This example
only constructs inputs.

```python
from dataclasses import replace

nine_row_inputs = replace(
    launch_inputs,
    wire_policy=replace(launch_inputs.wire_policy, max_rows=9),
)
```

This changes one field for that launch and preserves the other settings,
including any existing `batch_first_idle_seconds_v1`. Recheck and approve
the resulting launch policy and identity before use. Frame sizes, time,
call and cumulative I/O limits, resource bounds, reservation, current
authority and cleanup checks still apply. The row bound grants no capacity
or launch approval.

Keep the intended chunk IDs, approvals and requests in the same order.
Compare the produced batch's ordered chunk IDs and owner declarations with
that list. For full-bundle coverage, require the intended set to equal all
chunk IDs in the verified bundle. At checked reopen, compare the selected
membership with the expected bundle and chunk IDs. Snapshot rows may be
sorted into canonical order, so check the retained batch positions against
the original batch order.

Publication admits up to 4,096 rows, while a single serving inventory
admits at most 128 rows across the whole corpus. Before selection, check
the serving inventory's aggregate limits of 8,388,608 bytes of plans and
33,554,432 characters of verified original blocks, counting a shared
parent again for each row.

1. Use `prepare_document_batch_owner` for one target or
   `prepare_document_batch_group` for 1–128 distinct targets of one bundle.
   Pair targets with exact approvals in caller order and keep the borrowed
   derived store open under caller control. The group shares one authority,
   its grants and restrictions, and a policy observer under the original
   preparation end. For a separately approved offline operation, use
   `bind_document_batch_operation` with a finite, fixed absolute monotonic
   end and at most 120 seconds remaining on entry by default. For one new,
   separately approved cold offline GPU batch, the trusted private caller
   can explicitly pass `cold_gpu_batch=True` to allow up to 900 seconds
   remaining on entry. The caller still protects the roots and keeps the
   existing store open. Each fresh authority read checks the original file
   pin with a deadline of at most 30 seconds, clipped to the fixed operation
   end. The original observer keeps its preparation deadline. This window
   grants no launch authority. [Group ownership tests](../../tests/integration/test_private_document_batch_group.py) ·
   [Operation observation tests](../../tests/integration/test_private_document_operation_observation.py)

   When preparing several bundles for one publication, retain the
   `authority` returned by the first prepared owner or group. Pass that
   exact object as `shared_authority` to later
   `prepare_document_batch_owner` or `prepare_document_batch_group` calls
   with the same authority approval.

   ```python
   from slaif_raggedized_helper.private_document_batch_owner import prepare_document_batch_group

   authority = first_prepared.authority
   next_prepared = prepare_document_batch_group(
       original_root,
       derived_root,
       next_bundle_id,
       next_target_chunk_ids,
       approvals=next_approvals,
       borrow_store=borrow_store,
       end=next_preparation_end,
       native_page_sha256=next_native_page_sha256,
       shared_authority=authority,
   )
   ```

   The owner checks compare grants and restrictions by object identity.
   Reading the same approved bytes independently can produce equal values
   in different objects, which fail that check. Shared preparation still
   rereads the pinned authority. A different authority path, pin or
   policy requires separate compatible preparation. Use fresh observers
   bound to the appropriate preparation, production or publication end.

   For an independently approved private offline worker launch, supply
   `wire.Policy(batch_first_idle_seconds_v1=N)` explicitly as `wire_policy`
   at launch preparation. The opt-in is an exact integer from `io_seconds`
   through 300 seconds inclusive. The default integer zero omits the field
   from the canonical startup and identity maps and preserves the legacy
   policy digest. After READY, the allowance covers only the wait for the
   first byte of the first request. That byte starts a single `io_seconds`
   deadline to finish the frame. Later bytes cannot renew it, and later
   requests use the ordinary whole-frame deadline. Bootstrap, readiness,
   write, row, byte and call limits, the worker watchdog, parent lifetime
   and lease retain their existing bounds. The explicit value changes the
   startup map, launch plan, policy digest, predicted identity record and
   live observed identity. READY binds the resulting policy digest.
   [GPU worker identity guide](gpu-worker-identity-api.md)

   The operation window bounds fresh document authority observation. The
   wire policy bounds the worker's initial wait after READY. Each requires
   explicit configuration. Neither activates the other or serving, and
   serving readiness follows its existing checks independently.
2. Pass the ordered requests, same store and current observer to
   `produce_enriched_batch`. Use the exact shared authority's `grants` and
   `restrictions`, its template, policy and runtime, and the observer bound
   to those requests for the approved operation. Supply the separately
   approved offline GPU reservation, authorization provider, pinned
   artifacts and runtime inputs, and embedding journal. Production verifies
   each target's existing
   `COMPLETE` journal and accepted member before GPU batch work. It returns
   the producer result and matching owner declarations in row order.
   Separately obtain an observed query result from the intended resident CPU
   FP32 encoder. Publication checks the common encoder space, definition and
   tokenizer, and the CPU query policy and execution identity. It records
   the corpus GPU execution separately. These checks do not qualify precision
   parity. [GPU producer](gpu-embedding-producer-api.md) ·
   [Native PDF production tests](../../tests/integration/test_private_native_batch_production.py)
3. Call `publish_enriched_corpus` with the existing stores, approved snapshot
   root, and one `(bundle_id, producer_result, owners)` tuple per active
   bundle. Supply the exact sorted active bundle roster, sorted withdrawn revision
   IDs, the same authority's exact `grants` and `restrictions`, template,
   policy and runtime, a fresh observer for the publication end, and the
   observed CPU query result. The roster allows 1–128
   distinct bundles, at most 4,096 rows total and at most 1,024 withdrawn
   revisions. Preparation and checked construction share a cooperative
   `deadline_ms` of 1–120,000. The constructor rereads the stored batches,
   verifies membership, owners and withdrawals, and publishes one immutable
   candidate. Reconcile any uncertain publication against the store.
   [Corpus publication tests](../../tests/integration/test_private_enriched_corpus_publication.py)

## 4. Approve the serving batch, check fit and select

For each selected job, `prepare_serving_document_packet` takes the original
annotation approval, roots and IDs, the PDF pin where required, and the
intended declaration, plan, config and output paths. It rechecks current
authority and journal identity under one end of at most 30 seconds and
returns exact `plan_bytes`, `declaration_bytes` and an
`ApprovedServingJobInput` reference. Independently review all three,
including the config and output paths before use. Store the exact bytes in
caller-owned `0400` or `0600` files in protected `0700` directories with
approved ancestry. Keep the plan and job declaration outside the store roots.
[Packet tests](../../tests/integration/test_private_online_serving_document_packet.py)

Pass the approved references in caller order to
`prepare_serving_job_batch_wire`. It returns compact JSON bytes and their
bare SHA-256 in memory. Schema 1 covers unpinned structured text. Schema 2
carries a PDF pin or null in every row, with at least one PDF pin. The
checked reader accepts 1–128 jobs and at most 5 MiB. Independently approve
the exact batch file path and pin and include them in the serving plan
alongside its separately pinned current annotation authority.
[Ordered batch tests](../../tests/integration/test_private_online_serving_job_batch_wire.py)

Check the published candidate while it is still unselected. Use the
independently approved serving plan path and bare SHA-256 pin. Its
declaration and config identify the intended candidate, generation and
store roots. Its batch and annotation authority have their own approved
paths and pins. Supply the published snapshot ID and proposed generation
as separate expectations. For a first selection, expect generation 1.
For a replacement, expect one more than the generation in the exact
approved prior pointer bytes. The fit check does not read the current
pointer or confirm those bytes.

```python
from time import monotonic

from slaif_raggedized_helper.private_online_serving_candidate import check_serving_candidate
from slaif_raggedized_helper.private_online_serving_stores import ExistingStorePair

pair = ExistingStorePair(monotonic() + 30.0)
fits = check_serving_candidate(
    approved_plan_path,
    approved_plan_sha256,
    candidate_snapshot_id=published.snapshot_id,
    expected_generation=proposed_generation,
    pair=pair,
)
```

Pass a fresh, unopened pair and keep that exact owner through the check
and cleanup. The pair carries one absolute monotonic end with at most
30 seconds remaining. The check opens existing stores as needed and
settles its owned handles before returning `True`. If cleanup is pending
or uncertain, keep the same pair and use its supported `release()` after
quiescence. Use a fresh pair for a new check. The detached loader has its
own cooperative check intervals. The original end bounds acceptance of
the result and does not forcibly interrupt an in-progress store read.

A `True` result covers the planned owner inventory and final candidate
under current annotation authority, including the exact approved job for
each row and its retained `COMPLETE` evidence. Plan for at most 128 rows
**across all groups**. A candidate with 129 rows fits the offline row
limit but exceeds the single serving inventory's row limit. The checked
batch is capped at 5 MiB. The inventory caps aggregate plans at
8,388,608 bytes and verified original blocks at 33,554,432 characters,
counting a shared parent again for each of its rows. Keep a candidate
that fails the check unselected. When changing the candidate, job batch,
or authority, review the new inputs and run the check again.
[Inventory limits](../../src/slaif_raggedized_helper/private_online_serving_owner_inventory.py) ·
[Batch reader](../../src/slaif_raggedized_helper/private_online_serving_job_batch_file.py)

Fit verification and selection are separate operations. After independent
selection approval, call `compare_and_select_enriched_data` with the
approved candidate snapshot ID, exact expected current pointer bytes
(`None` if absent), and current owners and scope. The selector checks
those bytes under lock and freshly validates complete owner coverage
before replacing the pointer. If the current bytes differ, reconcile them
and review the replacement before proceeding. Use
`read_selected_enriched_data` to reopen under current ownership checks and
retain the actual snapshot ID and generation for checked startup.
Withdrawn revisions and current rights still apply to a retained prior
snapshot. Runtime readiness is checked separately at startup.
[Selection and reopen test](../../tests/integration/test_private_enriched_selection_journey.py)

### Replace one revision and withdraw another

1. Install and [select the current reader policy](../../src/slaif_raggedized_helper/private_policy_selection.py)
   before rebuilding. Remove the withdrawn revision's exact revision ID and
   source-scope digest pair. Decide separately whether the superseded revision
   retains approved historical access. Any grant for the replacement uses its
   own exact pair. Reader policy governs access. Current annotation authority
   governs which journal evidence the serving inventory can accept.
2. Verify the replacement against its original source. Remove the superseded
   and withdrawn bundles from the active roster and add the replacement.
   [Publish a candidate](../../src/slaif_raggedized_helper/private_enriched_batch_publication.py)
   with the exact active bundle IDs, the explicit `withdrawn_revisions` and
   verified original records, owners and batches. Check current annotation authority
   and accepted `COMPLETE` evidence for the candidate rows. Keep the prior
   verified snapshot available and approve the candidate's exact ordered
   serving inventory with one approved job per row.
3. Call `compare_and_select_enriched_data` with the exact previously read
   pointer bytes. If the compare fails or the result is uncertain, call
   `read_selected_enriched_data` with the owners for the actual selection.
   Review the selected snapshot and
   generation before deciding whether to retry with newly verified expected
   bytes. To recover using a retained snapshot, validate and select it through
   the same compare to get a new generation. Keep the current reader policy
   in force. Run fresh checked startup with the selected snapshot and
   generation, current annotation authority and exact approved owner batch.

A withdrawal can block a [whole retained partition](../../src/slaif_raggedized_helper/private_online_query_authority.py).
A scope that still reaches an authorized neighbor in that partition can stay
unavailable. An authorized scope disjoint from the blocked partition can
proceed when its own checks pass.
[Withdrawal test](../../tests/integration/test_private_online_retained_request_query.py#L949)
For exact original evidence, [source reads](../../src/slaif_raggedized_helper/private_source_read.py)
independently check current access to the stored revision and source scope,
including on historical reads.

### Verify a cold restore at new roots

1. Restore into isolated, operator-owned private roots. Compare the exact
   bytes and expected snapshot ID and generation with a trusted backup
   inventory. Retain the original bytes and revision and rights records,
   derived bundles, accepted annotations and vector batches, COMPLETE
   journals, and the selected pointer, core and snapshot files. Preserve
   the checked layout and permissions, including `0700` private store and
   journal directories, `0500` immutable snapshot directories, and
   caller-owned `0400` or `0600` approval files in protected `0700`
   directories. Keep the old roots out of the restore path.
2. Check the [analyzer identity](technical-analyzer-api.md) before reopening.
   It binds the policy and Python Unicode database version. Check the
   declared lexical backend and pinned bm25s, NumPy and SciPy versions.
   The synthetic restore with Python 3.12 and Unicode 15 matched the retained
   analyzer. The Python 3.14 and Unicode 16 case was refused.
3. Independently approve the destination paths and fresh journal device and
   inode identities. Use `prepare_serving_document_packet` with the relocated
   roots and approved inputs to rebuild each job declaration and reference.
   Require the regenerated canonical plan bytes and digest, job ID, bundle ID
   and target to match the retained approvals. Carry the separate approved
   native PDF pin. Rebuild the batch with `prepare_serving_job_batch_wire`,
   refresh the operator declaration and configuration for the new paths and
   retained snapshot ID and generation, and independently approve the new
   serving plan, exact file paths and pins.
4. An identical pointer confirms the selection bytes. The detached candidate
   check verifies fit without reading that pointer. Use
   `read_selected_enriched_data` with the rebuilt current owners and existing
   store handles. It reopens the selected final snapshot under lock, verifies
   the retained COMPLETE and accepted-member evidence, and rereads the
   pointer. Require the exact retained pointer, snapshot ID and generation
   and clean store release. Keep annotation approval separate from current
   reader authorization. Check the independently current reader policy and
   source eligibility, then complete the ordinary startup checks below
   before serving. Stop the restore on a missing member, stale input,
   incompatible runtime, changed authority or failed cleanup.

## 5. Verify the startup inventory

Checked startup reads the authority and batch and rebuilds the owner
inventory under the same original `startup_end`, with at most 30 seconds
remaining at entry. Inventory preparation verifies the exact plans, bundles,
journal roots and optional PDF pins. The selected loader then verifies
current membership, durable `COMPLETE` evidence and accepted members, and
startup checks compatibility with the actual resident CPU query encoder.
Keep the operator's approved snapshot ID, generation and journal namespace
stable through these checks. Follow the [checked serving plan](serving-plan-run.md)
for independent answer counters, current Gateway and reranker evidence, and
ongoing readiness. [Inventory tests](../../tests/integration/test_private_online_serving_owner_inventory.py) ·
[Checked native PDF serving tests](../../tests/integration/test_private_online_serving_native_page.py)

### Recover from a changed CPU execution identity

The [CPU worker](../../src/slaif_raggedized_helper/cpu_embedding_worker.py)
includes `native_tokenizers.py` in its code identity. A change to that file
can make checked startup refuse a previously selected snapshot even when
an example vector matches.
[Startup identity tests](../../tests/integration/test_private_online_startup_query_identity.py#L364)

Use the approved compatible worker with a verified selected snapshot, or
qualify the intended worker and obtain genuine observed query embedding
evidence from it. Use that evidence to publish and select a compatible
candidate, then run fresh checked startup with the approved plan. Reuse
stored batches where current owner and annotation checks and recorded
embedding space, encoder and tokenizer checks still pass. Regenerate
batches whose checks require it. Keep the last verified snapshot and
compatible worker artifacts available for reselection under the current
reader policy and annotation authority. Keep recorded pins and readiness
evidence intact.

The linked tests cover bounded synthetic paths. The loopback peer and
fixture counts show request-byte parity and zero-call reuse, and the
publication and selection fixtures show checked store and ownership
handoffs. Installed Gateway JSON mode, live count parity, model grounding,
CPU/GPU precision parity, visual coverage, and a live real-document result
require separate evidence.
