# OAP Work Order — 009-bn

Status: FINAL
Identifier: 009-bn
PR mode: AMEND_EXISTING_PR
Branch: oap/009-evaluation-baseline
Base commit: 1a496b822214c362bc7b7b70edf526fb4626c37d
PR number: 11
Expected active: 009-bm
Provenance: H activated MVP development, A ARCH 23.7 and A37, E both hosted named CLI tests fail during fixture release, I exact trace and independent test-owned causal proof.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Correct duplicate preparatory fixture release in the two actual named evaluation CLI
witnesses. Execute the full exact receiving gate at the new report head. Whole 009
remains PARTIAL at publication. Representative baseline NOT_RUN. DHA NONE.

## Dependencies and current state

The open PR 11 head is the exact 009-bm report. Run 50743338815 attempt 1 failed
the integration step on both Python versions. The positive and refusal CLI tests
each called `_release_fixture` before CLI work, then again on test exit. The second
ordinary OriginalStore close raised EBADF. The strategic resolution
`workorders/009-bn-prior-resolution.json` has SHA256
`dee772a1939a3797f9f11f86d84163f7d4ef552f8a4adacab2d745b2553b06d2`.
Its exact synthetic causal proof binds the hosted failures, the original helper
with real owned stores, and one release under normal and early-interruption paths.
The first transcript commit includes that unchanged file as
`oap/reviews/009-bn-prior-resolution.json` along with this exact order and active LF.

## Allowed paths and scope

The only implementation path is
`tests/integration/test_named_evaluate_cli_composition.py` with preimage SHA256
`fa31dff635392ad68da07472a3367416be36caa06d541b9872b2b90771cf4de5`.
Use an `ExitStack` in each of the two test functions, immediately register the
existing `_release_fixture(fx)` as the callback, and call the stack's `close()` at
the current pre-CLI release point. Scope the context over the existing assertions
so an earlier interruption releases the owned fixture and exiting after the
pre-CLI close runs no duplicate callback. Replace the old outer finally calls.
Update the helper docstring to describe the actual single-release ownership.

## Non-goals

All production sources, test assertions, test IDs, fixture values and runner
contracts remain byte-exact outside the ordered test change. Existing CLI
release-state assertions and report/pointer proofs are required, with ordinary
release failures still visible.

## Acceptance criteria

1. The first release precedes command ownership in both tests. An early interruption
   releases the fixture exactly once. A later exit does not call the preparatory
   release again. The actual command owners still meet all original assertions.
2. Verify only the described fixture ownership changes and one exact implementation
   path. Preserve the effective assertions after the new context block, test names,
   actual exercised path, expected-selection refusal and repeated EXISTING witness.
3. Verify scoped Ruff and Python syntax, identical ordered collections 1,462 and
   2,061 units and 1,023 integrations, and the bounded single-release proof. Hosted
   run bodies remain mandatory at the exact final report head for both Product jobs.
   The three OAP and two Product jobs and every required step must succeed.

## Verification and negative evidence

Use the existing test-owned archive/scratch envelope: 0700 owned scratch,
single-thread local package environment, no bytecode or pytest cache, wall 120 s,
CPU 60 s and AS 1 GiB per pytest invocation. Native integration collection uses empty
private fixture directories. The two genuine native witnesses run on the established
hosted matrix. Treat collection as collection evidence. Use the independent
`audit/009-named-cli-fixture-release/Root-causal-probe.json` to distinguish the
old duplicate-close result and the corrected exactly-once fixture lifecycle.

## Documentation

Record cause, narrowed implementation, evidence and old failure in the immutable
report. Retain the prior report unchanged.

## Runtime and protected resources

Proof uses test-owned synthetic data and the established hosted test fixtures.
Actual corpus, encoder/runtime qualification and representative evaluation need
separate authority and evidence.

## Deferred human adjudication

- Decision: NONE

## Publication and report

One transcript commit, one implementation commit and one report-only sole child
with literal implementation SHA and SELF. Push once to PR 11. Verify the exact
remote report and use the original response wrapper once, regardless of pending
hosted status. Strategic review owns development acceptance.
