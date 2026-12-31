# OAP Work Order — 014-b

Status: FINAL
Identifier: 014-b
PR mode: AMEND_EXISTING_PR
Branch: oap/014-authenticated-answer-api
Base commit: ca906eed6b1aeba58d4fdecfc7c551fedb7a0053
PR number: 16
Expected active: 014-a
Provenance: H activated development. A 13.1–13.4. E exact hosted Product tests failure at run 51305707136 attempt 1. I exact prior transfer and independently verified corrective preview.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Rebind the single selected-policy frozen dependency test anchor to the
reviewed shared supplied-policy source already received by 014-a. The
historical 009-ac byte-freeze qualified its own selected-policy change.
The current 014 operation observation intentionally changed that source
while preserving the shared scan and the legacy response through the
exact reviewed implementation. Keep the byte-exact guard intact at the
reviewed source identity.

## Dependencies and current state

The exact open PR head is `ca906eed6b1aeba58d4fdecfc7c551fedb7a0053`, with verified main `1c7b2e9befa17a2fb8aee8997f46dddc03910139`. Both
Product jobs in exact run 51305707136 attempt 1 failed the same dependency
identity test. The complete failure evidence is
`audit/contextualization-order-preparation/Root-014-a-hosted-failure-resolution.json` with SHA256 084785dec8d917c3fb0442c2c1bdb6742aaa5f1a06a538dd25c03b313f05c760.
The exact disposition `workorders/014-a-receiving-resolution.json` has SHA256
0b9fda4fb156f985fdedb9669ad343d67cb98d6975b974879796427d453ae4f5. The disposable corrective preview is
`audit/contextualization-order-preparation/Root-014-b-anchor-correction-proof.json` with SHA256 e5d4cb364d0b06a0f1acda6021079b271efc0077bc44e0011a6adb485afdb265.
It passed 280 tests with zero required skips in the locked synthetic setup.

## Allowed paths and scope

The first transcript commit contains only `oap/active`, this exact order
under `oap/orders/`, and the exact `oap/reviews/014-a-receiving-resolution.json` copied
from supervision. The sole implementation path is `tests/unit/test_private_policy_selection.py`.
The final report is one report-only child at `oap/reports/014-b-online-policy-evidence-anchor.md`.

## Non-goals

Keep the matcher code, CI workflow, test commands, required checks and
all other dependency entries byte-exact. The later route, prompt and
retained-source donors remain separately reviewed. Baseline NOT_RUN.

## Acceptance criteria

1. Reconcile exact main, current PR and the previous exact immutable report.
   Commit the exact strategic transcript as one child of the previous report.
2. In `tests/unit/test_private_policy_selection.py`, replace the unique existing expected digest for
   `src/slaif_raggedized_helper/supplied_policy.py`. The old digest is `7e59a94b98ee9b58af53bd4f350b992dbb0b91c547fd428b31b43b7009927195`. The new
   digest is `6371a24dc5c2231fe6ed1ad536b173d8959702a4864309e9a09f773d24d8510c`. The original complete test-file digest
   is `c88323b595e785816f534110c04c99ceddded78b1b074ce60ff0017baacf1592` and the corrected complete-file digest is
   `79caefd78f434b6e98ddcbd12edd9969e613bc5d16c506d095bd5ccd56344595`. The allowed product diff consists of the
   one expectation line. Independently hash the existing reviewed source
   and verify exact postimage and preimage before committing.
3. Run the existing fixed byte-exact test and the three policy regression
   suites using the approved locked setup. Scoped Ruff, Git diff check and
   all 280 expected focused cases pass with no required skips.
4. Commit the immutable SELF report as the sole child of the implementation.
   Reconcile the exact new PR head before the original response. Its full
   required hosted jobs remain the strategic review gate.

## Verification and negative evidence

Run in the canonical checkout with the existing isolated locked setup.
Use private disposable scratch, wall 120 s, CPU 60 s and AS 1 GiB per
bounded proof. The previous report's exact head fails the original anchor
assertion at the observed source digest. The corrected test still checks
all nine exact values using its existing assertion. Verify `git diff
--check` and scoped Ruff. The focused suites are
`tests/unit/test_private_policy_selection.py`, `tests/unit/test_supplied_policy.py`,
`tests/unit/test_private_policy_request.py` and
`tests/unit/test_private_online_operation_admission.py`.

## Documentation

Preserve the historical 009-ac provenance and the previous 014-a report.
No product documentation update is required for this exact test rebind.

## Publication and report

Record the exact preimage, postimage and reviewed source digest, byte-exact
transcript and report-only topology, focused counts, remaining hosted
scope and negative observation. Preserve immutable prior evidence and
publish only on the already identified development PR. Keep the original
single-reader response procedure and the exact SELF metadata.

## Runtime and protected resources

Use the existing synthetic fixture environment and preserve installed
runtime settings, resource ownership, credentials and service scope.
This correction authorizes no model operation, release or deployment.

## Deferred human adjudication

- Decision: NONE
