# OAP Work Order — 011-g

Status: FINAL
Identifier: 011-g
PR mode: AMEND_EXISTING_PR
Branch: oap/011-contextual-index-evaluation
PR number: 13
Expected active: 011-f
Base commit: c248652bf6912356098261df1adb292d747846bb
Provenance: H activated MVP. A Architecture 10.3, 11.1–11.5 and 12.1–12.4. I exact hosted 011-f and the four local reviewed donors.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Receive the actual staged enriched file builder, independent whole-file
validator, immutable directory reopen and final enriched publication
through the existing 011 PR. Preserve the exact raw behavior and the
separate software qualification boundary.

## Dependencies and current state

The exact 011-f report is qualified by all five required jobs and
78 successful steps in hosted run 50971047368 attempt 1. Its ordered
inventories were independently verified through both Product logs.
Main remains 89a62ba6ad2991803b1862270bcf09ac6dc6c1a3, the exact 010
merge. PR 13 remains open. Receive the exact indexed objects from:

- enrichment-staged-file-builder at e5c4bd9a44245326e2a4c38dd51f9edd1e3c810b
- enrichment-whole-file-validation at d7eee886ea978a4567814ad09086ad97f33b77be
- enrichment-directory-reopen at bdad051b9fcf64c988d14562dbfa2167632643f9
- enrichment-immutable-publication at 6c7b2499a1d9b70dce7c782720a54ddbb4600e67

Copy the following records verbatim to `oap/reviews/` under their basenames.

- workorders/011-g-prior-resolution.json SHA256 71e241415bc79b41e981c7ba2ccbb6ffad05fcec20d583712e06b6542fd9c1c9
- workorders/011-g-enriched-immutable-file-publication-index.json SHA256 0faa6b269fc222a405504b0ee0eaf8702984373d146cd232b7685f46fe349965

## Allowed paths and scope

- src/slaif_raggedized_helper/raw_snapshot_file_builder.py
- tests/integration/test_enriched_snapshot_file_builder_composition.py
- src/slaif_raggedized_helper/raw_snapshot_files.py
- tests/integration/test_enriched_snapshot_files_composition.py
- src/slaif_raggedized_helper/raw_snapshot_directory.py
- tests/integration/test_enriched_snapshot_directory_composition.py
- src/slaif_raggedized_helper/raw_snapshot_publication.py
- tests/integration/test_enriched_snapshot_publication_composition.py

The transcript commits only the exact order, LF pointer, prior
resolution and index. The implementation changes only the indexed
objects, and the report-only child adds the immutable report.

## Non-goals

Expected-generation selection, retained pin, catalog query assembly,
replacement-owner handoff, representative measurements, deployment
and release are outside this order.

## Acceptance criteria

1. Reconcile current GitHub identity, exact base, immutable donor receipts,
   exact preparation topology, preimages, postimages and transcript.
   The final published report retains its implementation and SELF
   ancestry on the existing PR.
2. The staged builder derives one exact enriched candidate with
   actual COMPLETE-owner references, ordered payloads and an explicitly
   selected original with zero rows. The core stays unproven with a
   null validation fingerprint. Raw construction remains byte-compatible.
3. The whole-file validator completes bounded structural evidence before
   opening owners, verifies fresh source membership and the job, plan
   and member references on the current COMPLETE-only route, and checks
   exact rebuilt bytes. The fixed directory reader uses the shared
   physical walk and cleanup gates and releases only admitted data.
4. The fixed enriched publication uses the actual staged output and
   whole-file verification, derives the final passed core and exact
   distinct snapshot ID, performs the shared immutable publish or reuse
   operation, then verifies the actual fresh reopen. A malformed or
   already-passed input yields the fixed publication error before owner
   reads or namespace changes. A post-rename failure reports possible
   existence for the exact final ID. Existing raw publication and cleanup
   remain compatible.
5. Pass all 73 focused cases and scoped Ruff in the indexed groups.
   Verify the exact ordered inventories of 1,679 unit A, 2,061 unit B
   and 1,295 integration tests. Only the indexed 25 new integration
   names extend the previous collection. Push once to PR 13 and verify
   remote report publication before the original response.

## Verification and negative evidence

Use `python3 -B audit/contextualization-order-preparation/check-011-receiving-transfer.py workorders/011-g-enriched-immutable-file-publication-index.json FULL_TRANSCRIPT FULL_IMPLEMENTATION`
and repeat with `--report FULL_REPORT`. Transfer verifier SHA256
fd4a36075125896d13dac43921301b8ab14929907f2f82b71674f078b66e2a70.

Use `bash audit/contextualization-order-preparation/check-011-selected-receiving-proof.sh workorders/011-g-enriched-immutable-file-publication-index.json FULL_IMPLEMENTATION` for the
independently previewed focused groups and ordered inventory check.
Selected-case helper SHA256 2320f50190e25690e54c1b09b283c87f299b3fa918ece7682866c5d27b40a2a7.

- SLAIF_NATIVE_TEST_ROOT=/home/janezp/.local/share/uv/python/cpython-3.12.15-linux-x86_64-gnu
- SLAIF_NATIVE_TEST_PYTHON=python3.12
- SLAIF_NATIVE_TEST_PACKAGES=/home/janezp/.oap-dev/native-test-backend-20261111/packages
- TOKENIZERS_PARALLELISM=false and OMP_NUM_THREADS=1

## Documentation

Record the exact artifacts, proof results, original/citation and owner
correspondence, refusal evidence and remaining dependencies in the report.

## Runtime and protected resources

Use bounded private cached synthetic fixtures, wall 120 s, CPU 60 s,
AS 1 GiB and one thread per resource group. Preserve current services,
human client settings, unrelated Git state and actual hardware.
Baseline NOT_RUN. DHA NONE.

## Deferred human adjudication

- Decision: NONE

## Publication and report

Amend existing PR 13. Development merge remains strategic after complete
011 scope review and applicable gates. Report literal implementation SHA
and report publication commit SELF.
