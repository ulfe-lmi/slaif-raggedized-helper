# OAP Work Order — 011-e

Status: FINAL
Identifier: 011-e
PR mode: AMEND_EXISTING_PR
Branch: oap/011-contextual-index-evaluation
PR number: 13
Expected active: 011-d
Base commit: b5773a35289888f84dcd8852f6be13f0d5a100f4
Provenance: H activated MVP. A Architecture 10.3, 11.1–11.5 and 12.1. I qualifying 011-d and the exact reviewed local reports listed below.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Receive the qualifying enriched batch and source components into the
existing 011 PR.

## Dependencies and current state

The exact 011-d base passed all five required jobs and
78 successful steps in hosted run 50951268738 attempt 1. Main remains
89a62ba6ad2991803b1862270bcf09ac6dc6c1a3, the exact 010 merge. PR 13
remains open. Each selected donor is a locally qualified candidate.

- enrichment-owned-gpu-producer report 2c9980e03bb3d65ecb77c1713b1426ecc1db0123
- enrichment-source-membership-wire report 3ab552d9393884cf0c131094a94d160515e0a2fc
- enrichment-fresh-membership report 3f8a5e87c8f8f10c10ac8c5ffa57845d256b2100
- enrichment-verified-partition report 788ee2f99feb5736a5574306be683a07a0fbcb56

Transfer every selected indexed source/test object exactly. Check actual
allowed changes, report-only children, donor preimages and the receiving
preimage chain. Copy the following two records byte-for-byte into
`oap/reviews/` under the same basenames. Also commit the exact final
order and LF-terminated active pointer in the transcript.

- workorders/011-e-prior-resolution.json SHA256 6a31236e0a4b66f2bd261aca547b2f83ecaaed7f3d70360d7ceb611681dccdfe
- workorders/011-e-enriched-batch-and-source-components-index.json SHA256 afccb9f14acdd4bcc445fab930c87a4df9fc9d1021c47aaf1d3c128319023472

## Allowed paths and scope

- src/slaif_raggedized_helper/gpu_embedding_producer.py
- tests/integration/test_enriched_gpu_embedding_producer_composition.py
- src/slaif_raggedized_helper/raw_snapshot_membership.py
- tests/unit/test_enriched_snapshot_membership_wire.py
- tests/integration/test_enriched_fresh_membership_composition.py
- src/slaif_raggedized_helper/enriched_retrieval.py
- src/slaif_raggedized_helper/enriched_snapshot_source_rows.py
- src/slaif_raggedized_helper/enriched_snapshot_partitions.py
- tests/integration/test_enriched_verified_partition_composition.py

The transcript adds only the exact work order, active pointer and those
two review records. The implementation adds only the indexed product
objects. The report adds one exact report on top of the implementation.

## Non-goals

No whole-snapshot file admission, directory/pointer publication,
representative measurement, hardware qualification, deployment or release.

## Acceptance criteria

1. Reconcile current GitHub identity, exact base, immutable donor receipts,
   exhaustive transfer paths, preimages, ordered preparation ancestry,
   exact source/test blobs and transcript bytes. Keep all existing
   canonical behaviors except the scoped enriched additions.
2. The fixed enriched GPU producer reuses the bounded worker, journal and cleanup lifecycle. Verify actual owned synthetic accepted input, exact tokenizer and worker receipts, the stored batch bytes and no-start reuse. The before-encode epoch case refuses with no output.
3. The enriched wire binds exact core and row-map identity, source scope and one value-only owner reference for each ordinal. The cardinality refusal occurs before any reference carrier is built, and raw bytes remain exact.
4. Freshly rebuild enriched membership source entries through the actual original-backed stores. Prove an explicitly included empty-row original, actual source refusals and legacy raw bytes. The persisted owner references still require verification against the actual owner observations.
5. The fixed COMPLETE-only group carries actual job, admitted plan and accepted-member identities aligned to original-backed row order. Check raw and offline compatibility, payload byte parity and unchanged durable inventories on a read-side refusal.
6. Reproduce the 137 boxed focused passes with Ruff and exact
   ordered Product collection. The preview has 1,678 unit A,
   2,061 unit B and 1,260 integration cases. Only the indexed
   added case names differ. Commit one transcript, one implementation and
   one report-only child, then push once to the existing PR and verify
   remote publication before the original response.

## Verification and negative evidence

Use python3 -B audit/contextualization-order-preparation/check-011-receiving-transfer.py
workorders/011-e-enriched-batch-and-source-components-index.json FULL_TRANSCRIPT FULL_IMPLEMENTATION, then repeat with --report FULL_REPORT.
Use bash audit/contextualization-order-preparation/check-011-selected-receiving-proof.sh workorders/011-e-enriched-batch-and-source-components-index.json
FULL_IMPLEMENTATION for the independent resource groups and exact
ordered inventories. The selected-case helper SHA256 is
2320f50190e25690e54c1b09b283c87f299b3fa918ece7682866c5d27b40a2a7.

- SLAIF_NATIVE_TEST_ROOT=/home/janezp/.local/share/uv/python/cpython-3.12.15-linux-x86_64-gnu
- SLAIF_NATIVE_TEST_PYTHON=python3.12
- SLAIF_NATIVE_TEST_PACKAGES=/home/janezp/.oap-dev/native-test-backend-20261111/packages
- SLAIF_GPU_TEST_ROOT=/home/janezp/.oap-dev/gpu-test-runtime-20261221
- SLAIF_GPU_TEST_PACKAGES=/tmp/raggedized-root-gpu-fixture-c0e14e2c/packages
- TOKENIZERS_PARALLELISM=false and OMP_NUM_THREADS=1

## Documentation

Record the exact test cases, artifact identities, source and fixture
bounds, and remaining dependencies in the immutable report.

## Runtime and protected resources

Use bounded private cached synthetic fixtures, wall 120 s, CPU 60 s,
AS 1 GiB and one thread per resource group. Preserve live services,
human client settings, unrelated Git state, original readers and actual
hardware. Baseline NOT_RUN. DHA NONE.

## Deferred human adjudication

- Decision: NONE

## Publication and report

Amend existing PR 13. Development merge remains strategic after
complete 011 scope review and applicable gates. Report literal
implementation SHA and report publication commit SELF.
