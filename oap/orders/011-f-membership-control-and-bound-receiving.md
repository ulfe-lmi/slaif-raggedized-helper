# OAP Work Order — 011-f

Status: FINAL
Identifier: 011-f
PR mode: AMEND_EXISTING_PR
Branch: oap/011-contextual-index-evaluation
PR number: 13
Expected active: 011-e
Base commit: 18354533a97d0a27ee31b7d450251e850093267f
Provenance: H activated MVP. A Architecture 10.3, 11.1–11.5 and 12.1. E hosted 50960461609 attempt 1 both Product jobs and independent boxed reproduction on exact 011-e implementation.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Restore the existing raw fresh-membership causal test after the new
enriched validator introduced a second occurrence of the same equality
expression. Keep the actual raw and enriched membership checks and the
existing causal test's synthetic data and positive assertions. Receive the
separately qualified row-map and typed token-overflow components in the
same Product CI run. These transfers are byte-exact and leave the causal
test and its validator untouched.

## Dependencies and current state

PR 13 is open at the exact 011-e report above. Its sole parent is
8bf67958cbc0f013225a4ef217d598ab5779d4f2. Main at
89a62ba6ad2991803b1862270bcf09ac6dc6c1a3 is the exact 010 merge.
The 011-e report was consumed and reviewed, and 011-e has failed hosted
verification. Its last fully qualified predecessor is 011-d at
b5773a35289888f84dcd8852f6be13f0d5a100f4.

Both Product integration traces show the normal raw call refuses
the coherently rehashed synthetic disagreement. The later module-wide
source assertion finds two occurrences where it expected one. The
failure precedes the isolated test-only causal control. Root independently
observed five passes on 011-d and the same single failure with four
passes on 011-e. The relevant evidence is in
`audit/contextualization-order-preparation/hosted-50960461609/` and the
corresponding boxed archive logs.

Copy these two records verbatim to `oap/reviews/` under their basenames.

- workorders/011-f-prior-disposition.json SHA256 bf6336cba21c1a0e058b77c22663261f4500fa67cc29869d534dc86ebca67eb2
- workorders/011-f-membership-control-and-bound-receiving-index.json SHA256 8fe066713b98cb285d781fa3634f7df62999a2058c947d6ab7a5aa65a1f4da08

## Allowed paths and scope

- src/slaif_raggedized_helper/raw_snapshot_row_builder.py
- tests/integration/test_enriched_stored_row_map_composition.py
- src/slaif_raggedized_helper/retrieval_representation.py
- tests/unit/test_enriched_retrieval_representation.py
- tests/integration/test_enriched_retrieval_composition.py
- tests/integration/test_raw_snapshot_membership_composition.py

The transcript carries the exact order, LF active pointer and the
ordered prior disposition and transfer index records. The implementation
changes only the five indexed donor objects and the named causal test.
The next commit adds only the immutable report.

## Non-goals

Raw membership product logic, any additional transfer, deployment, hardware
qualification, live services and the representative baseline are outside
the scope.

## Acceptance criteria

1. Reconcile exact remote PR, active order, prior report and clean Git
   state. Use the existing PR and the exact 011-e report as base.
2. The causal control locates the original equality expression within
   the actual public raw `validate` function and verifies one
   occurrence there. The complete isolated test module differs only at
   that one raw expression. For example, read the raw function's exact
   source span and substitute its one expression within that span.
   The production module and the second enriched function stay byte-exact.
3. Keep the original synthetic fixture, structural bind assertion,
   real public validation refusal and controlled raw result byte
   equality. Retain the complete-module source and control digests.
   Keep the five existing raw test identities and ordered collection.
4. Receive the five indexed objects from stored-row-map report
   6fc15872fdf24eb746044c482439ca1590a3ff1b and token-overflow report
   2ad750f949a1d23629d88f8e31d693e64d8c3b56. Reconcile both reports and
   their single implementation parents, every declared preimage and each
   exact postimage blob. The normal raw row-map parity and scoped enriched
   limits carry over. Typed overflow follows a valid count and completed
   session close. A bad receipt or close gives the established refusal.
5. Re-run all 139 boxed tests and scoped Ruff from the indexed groups.
   The exact ordered inventories are 1,679 unit A, 2,061 unit B and
   1,270 integration cases. Verify exact ordered hashes, the documented
   one-node name substitution, and the 11 indexed additions. The one
   causal test edit preserves its existing case identity.
6. Commit the order transcript, test implementation and report-only
   child. Push the exact child to PR 13 and verify its remote publication
   before the original response. Fresh hosted required checks govern
   evidence at the new head.

## Verification and negative evidence

Use the existing checked boxed archives and private synthetic fixtures.
Run `bash audit/contextualization-order-preparation/check-011-selected-receiving-proof.sh workorders/011-f-membership-control-and-bound-receiving-index.json FULL_IMPLEMENTATION`.
Its SHA256 is 2320f50190e25690e54c1b09b283c87f299b3fa918ece7682866c5d27b40a2a7.

- SLAIF_NATIVE_TEST_ROOT=/home/janezp/.local/share/uv/python/cpython-3.12.15-linux-x86_64-gnu
- SLAIF_NATIVE_TEST_PYTHON=python3.12
- SLAIF_NATIVE_TEST_PACKAGES=/home/janezp/.oap-dev/native-test-backend-20261111/packages

The defective module-wide occurrence assertion reproduces on the exact
011-e preimage. The changed test must show the normal refusal, the
structural bind and the actual scope of the test-only control. A passing
run that omits its real refusal or the causal control is incomplete.

## Documentation

The report records base and implementation SHAs, source spans and
digests, original and changed test commands and results, collections,
and any remaining hosted dependency.

## Runtime and protected resources

Cached synthetic native fixtures and one thread per resource group.
Wall 120 s, CPU 60 s and AS 1 GiB per box. Preserve human client settings,
current services and protected resources. Baseline NOT_RUN. DHA NONE.

## Deferred human adjudication

- Decision: NONE

## Publication and report

Amend PR 13 under the current activation. Report literal implementation
SHA and report publication commit SELF. Development merge remains
strategic after complete 011 scope review and applicable gates.
