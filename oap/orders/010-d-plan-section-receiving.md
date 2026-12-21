# OAP Work Order — 010-d

Status: FINAL
Identifier: 010-d
PR mode: AMEND_EXISTING_PR
Branch: oap/010-contextualization-jobs
PR number: 12
Expected active: 010-c
Base commit: a631df396e26c29706e71ed68ba0d0c95d81deb5
Provenance: H activated MVP, A ARCH 8.2–8.4, 10.1–10.3 and 13.2, E real exact builder-to-plan encoding mismatch and isolated section findings, I independently reviewed exact parity and section candidates.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Receive the exact reviewed job-plan parity correction and original section
selector into the existing contextualization PR. The plan matches the actual
whole-parent request identity and the selector preserves original section
boundaries. Whole 010 PARTIAL and representative baseline NOT_RUN.

## Dependencies and current state

The exact 010-c report passed run 50783581179 attempt 1, five jobs and all
78 steps, with 1,520 + 2,061 ordered units and 1,031 integrations per Product
job. Copy the following exact strategy records to the identically named
paths under oap/reviews in the same transcript as the active LF and order.

- workorders/010-d-prior-resolution.json SHA256 59901c1cdc0676ffc93142399024e2a6945546dcd66f3d55cd471e1daec58b05
- workorders/010-d-plan-section-index.json SHA256 8c481ca69d227e8240b6a444838d65ac1dedf398197048b264890544db6d7db8

The exact reviewed parity report is 95f6d4e92fe27f47f5126a60664dae05261fb149, implementation
fae46732fec097390411ae61a73a2056fce5c7bc. Its earlier PARTIAL donor is not a
standalone product source. The local exact original section report is
4fa42f9aac2bfbb2a5c1bdd396e4a416c945e4de, implementation
71919f14c4c822c49dafcef999f52fbabb004c21. Its source map is in the index.

## Allowed paths and scope

- src/slaif_raggedized_helper/context_job_plan.py
- src/slaif_raggedized_helper/context_sections.py
- src/slaif_raggedized_helper/jobs.py
- tests/integration/test_contextualization_job_plan.py
- tests/integration/test_contextualization_section_selection.py
- tests/unit/test_contextualization_jobs.py

Transfer only the six indexed product objects in one implementation commit.
Four preimages are absent and two are exact received job-related files. All
other product, workflow and governance bytes retain exact prior identity.
Order, active, copied records and final immutable report complete the
transcript.

## Non-goals

Canonical worker dispatch, durable typed accepted record, integrated
retained-artifact reuse, section request mode, original TOC and reference
extraction, measured rendered tokens/prefix reuse, installed policy and
representative quality qualify separately. No product docs edit.

## Acceptance criteria

1. Verify both isolated implementation/report-only graphs and every indexed
   product byte, including the two existing preimages. Transfer the exact
   six objects and prove their final Git blobs without introducing donor
   ancestry or modifying unindexed paths.
2. Run the exact boxed focus of 85 cases from the independent preview.
   Preserve the real request and typed journal parity, the refusal of
   mismatched actual request fields, coherent section, real skipped-level
   headings and selection digest content invalidation. Retain the former
   PARTIAL finding and proposed fixture limitations. Run scoped Ruff.
3. Reproduce the ordered collections in the index, 1,520 + 2,061 units and
   1,050 integrations. All prior nodes retain order and 19 new integration
   nodes enter. Require every exact report-head hosted job and expected step
   to pass, including both exact Product counts. Native collection-only
   placeholder paths do not count as executed fixtures.
4. Publish one exact implementation and its immutable report-only child to
   the current PR 12. Verify remote publication and complete the original
   response promptly. Record the observed hosted state without awaiting an
   implementation-only run.

## Verification and negative evidence

The combined owned preview is audit/contextualization-order-preparation/Root-010-d-exact-preview.log SHA256 95d11a361c51bb3e6957cc3c1ea1445bacc73eaca99356dc84d5e95f1b9acaaa.
Use canonical locked .venv, private owned scratch, one thread and boxed wall
120s, CPU 60s and address space 1 GiB per test process. Local broad suite
bodies are outside this order. The exact hosted workflow covers them.

## Documentation

Record exact object provenance, tests, and remaining scoped gates in the
immutable report. Product docs are out of scope.

## Runtime and protected resources

Synthetic owned fixtures and authorized ordinary GitHub checks only.
No installed service or real data, GPU or model use. Preserve existing
client state, worktrees and readers. No merge/deploy authority for coding.

## Deferred human adjudication

- Decision: NONE

## Publication and report

Use the single transcript commit, exact product transfer commit and
report-only sole child on PR 12. Verify remote publication and complete the
original response once. Development acceptance is strategic.
