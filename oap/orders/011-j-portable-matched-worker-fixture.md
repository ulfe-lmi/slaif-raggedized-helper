# OAP Work Order — 011-j

Status: FINAL
Identifier: 011-j
PR mode: AMEND_EXISTING_PR
Branch: oap/011-contextual-index-evaluation
PR number: 13
Expected active: 011-i
Base commit: 9e8a1c0f88dfca6823ca0b242212fc2aa6247f47
Provenance: H activated MVP. A Architecture 11.1 and 23.7. E the exact 011-i hosted Python 3.14 required integration failure and the current source path binding.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Use the approved portable synthetic CPU runtime fixture in the existing
matched raw/enriched evaluation test. Preserve the verified comparison,
worker policy, all assertions and the current CI fixture.

## Dependencies and current state

The official 011-i response was already consumed. PR 13 remains open
at the exact immutable report above. Hosted run 51037693254 attempt 1
failed required Product Python 3.14 job 157577603814 at
tests/integration/test_contextual_comparison_run.py::test_matched_evaluation_fixture
while entering the resident CPU encoder. Both hardcoded roots at lines
136–139 are workstation-only and the runtime at lines 366–367 consumes
them. The Workflow's existing fixture setup at lines 206–207 and the
neighboring retained query test already bind
SLAIF_CPU_V2_TEST_ROOT and SLAIF_CPU_V2_TEST_PACKAGES.

Copy `workorders/011-j-prior-resolution.json` byte for byte to
`oap/reviews/011-j-prior-resolution.json` in the transcript. SHA256
6c15ca1f43d4789886ca54e06587e1749b14f2303efcb998ae1fd775087fc40f.

## Allowed paths and scope

The transcript changes only `oap/active`, this exact order under
`oap/orders/`, and the exact prior resolution under `oap/reviews/`.
The implementation changes only
`tests/integration/test_contextual_comparison_run.py`.
The final SELF report changes only its own file under `oap/reports/`.

## Non-goals

Actual hardware, gateway operations, representative evaluation, release
and deployment remain outside this correction.

## Acceptance criteria

1. Reconcile exact GitHub PR, branch, expected main
   89a62ba6ad2991803b1862270bcf09ac6dc6c1a3, clean workspace and prior
   hosted failure. Preserve history and the published report.
2. Remove workstation-only paths from the matched fixture. Build its
   synthetic CPU runtime from the existing required environment
   variables named above, following the retained query test's
   established pattern. A missing required binding fails clearly.
   Keep the same interpreter name, pinned fixture setup and normal
   resident encoder path. Preserve the worker lifecycle, both
   comparison receipts and every assertion. No product modules,
   workflow, lock, assertion, deadline or resource ceiling changes.
3. Run the exact matched integration test in the established resource
   box using the approved native and CPU fixtures and scoped Ruff.
   Verify the exact fixed cohort, two printed canonical JSON receipts,
   the same paired source and result identities, and the unchanged
   1684 unit A, 2061 unit B and 1371 ordered integration inventory
   against the 011-i recorded inventory. No skipped required test.
4. Commit the immutable report, confirm exact implementation ancestry,
   and push to the existing PR 13. Verify the report is its sole
   changed path with the implementation as sole parent and exact
   remote head before using the original 011-j responder.

## Verification and negative evidence

Use the approved cached fixtures from 011-i. The known valid local
values are supplied by the existing environment setup, with no test
source absolute paths. Run only the implicated matched test, Ruff
and exact collection. A disposable alternate path to the same
verified fixture or an independent exact portable verification
demonstrates the handoff contract. Original metric values, synthetic
worker behavior, bounded wall 120 s, CPU 60 s, AS 1 GiB and one thread
apply. Both canonical comparison receipts and all original evidence
checks remain part of the proof.

## Documentation

Record the portable fixture binding and exact observed receipts in the
immutable report. Existing operator reproduction already uses the
portable environment variables.

## Runtime and protected resources

Existing private loopback and controlled worker fixtures remain
synthetic. Actual services, hardware and external corpora are outside
scope. Representative baseline remains NOT_RUN.

## Deferred human adjudication

- Decision: NONE

## Publication and report

Use the existing PR 13. Implementation head SHA is literal and
Report publication commit is SELF. Verify the report-only ancestry
and the current remote report before the original 011-j response.
