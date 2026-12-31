# OAP Work Order — 014-q

Status: FINAL
Identifier: 014-q
PR mode: AMEND_EXISTING_PR
Branch: oap/014-authenticated-answer-api
Base commit: b1a5396cd6992ebbd6e5d24318f06c2686082645
PR number: 16
Expected active: 014-p
Provenance: H activated development. A 13.3–13.4, 16.3–16.4 and 19.5. I reviewed accepted answer operation, guarded live address identity, serving input refusal map, retained source input, source revision provenance and source revision metadata.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Receive the reviewed bounded answer operation, original-source span response,
revision ownership and content-free serving input refusal into the existing
authenticated serving PR. Preserve the same admitted handoff, original
operation end and terminal authorization.

## Dependencies and current state

The exact 014-p receiving report and main were reverified after all five hosted
checks. The owned receiving checkout is /home/janezp/codex-work/slaif-raggedized-helper-014-p-receiving. The operational runtime is
/home/janezp/codex-supervision/slaif-raggedized-helper/workorders/runtime-014-q-clean-receiving.json. Its shared exact receiving
index is /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/014-q-answer-and-retained-source-receiving-index.json, SHA256 b32366cc213d4fba2917428ca256b90bc697dfcbeec3c537444cb1add56fbb89.
The 014-p resolution has SHA256 8ffcf4ccca62985a0c800082bfd84fff47fbd7bbd7a823c71f32b58987bbb57c.
The exact expected product-only tree is 7c6882087214fd1ac76994f63659b05b9dc85d44.
The two interpreter collections agree on unit partitions 1,701 and 2,918 and
2,316 integration cases. The staged withdrawal case passed under isolated
synthetic proof on both interpreters with the original 30 second end.

## Allowed paths and scope

The transcript owns the exact order, matching active pointer, reviewed
receiving index and prior receiving resolution. The implementation owns these
fourteen exact paths only. The final child owns only its new report.

- src/slaif_raggedized_helper/private_online_answer_route.py
- src/slaif_raggedized_helper/private_online_refusal_wire.py
- src/slaif_raggedized_helper/private_online_revision_binding.py
- src/slaif_raggedized_helper/private_online_revision_metadata.py
- src/slaif_raggedized_helper/private_online_serving_answer.py
- src/slaif_raggedized_helper/private_online_serving_source_span.py
- src/slaif_raggedized_helper/private_online_source_address.py
- tests/integration/test_private_online_answer_route.py
- tests/integration/test_private_online_guarded_answer_address.py
- tests/integration/test_private_online_revision_binding.py
- tests/integration/test_private_online_revision_metadata.py
- tests/integration/test_private_online_serving_answer.py
- tests/integration/test_private_online_serving_source_span.py
- tests/unit/test_private_online_refusal_wire.py

## Non-goals

The normal serving connection and private listener, server-owned search mode,
runtime observations, actual hardware qualification and release are separate.

## Acceptance criteria

1. Reconcile this exact prior report, the unique open PR and accepted main.
   Commit the strategic activation and indexed proof transcript unchanged.
2. Transfer the exact fourteen regular blobs and check each preimage and donor
   identity. Check exact product-only tree equality, scoped Ruff and clean diff.
3. Independently run the focused retained source views, guarded address, input
   refusal, accepted answer and withdrawal or cutoff witnesses on both supported
   Python versions with zero skips. Keep the heavy local proof invocations on
   separate cores from concurrent receiving proof. The accepted answer witnesses
   preserve the slot, exact bound handoff and original end. The negative control
   reaches staged withdrawal under the same end and withholds the result.
4. Commit the immutable SELF report as the implementation's sole report child.
   Publish to the original branch with the exact expected prior head. Verify the
   same PR, remote report and topology. All five hosted checks and both complete
   product inventories are required for strategic acceptance.

## Verification and negative evidence

Use /dev/shm/oap-014-verify-clean-receiving-transfer-v210.py with the shared
index, exact activated order, transcript and implementation. Use
/dev/shm/oap-014q-clean-receiving-proof-v217.py with the prospective receiving
source views, address, refusal, answer owner and answer route modes on Python
3.12 and canonical. Heavy answer modes support individual node shards under
the original per-group wall 120 s, CPU 60 s and AS 1 GiB limits. The controlled
same-core witness observed the original deadline during normal answer
composition. The isolated unchanged staged withdrawal tests passed on both
versions. Existing source revision and input refusals retain their fixed safe
results.

## Documentation

Record tool setup, exact source and report identities, negative proof boundaries,
the complete test evidence and the remaining normal route work in the report.

## Runtime and protected resources

Baseline NOT_RUN. Scope is isolated synthetic software verification and
publication to the existing development PR. Preserve the original checkout,
the local instruction edits, protected services and hardware settings.

## Deferred human adjudication

- Decision: NONE

## Publication and report

Report the literal implementation head and SELF declaration. DHA NONE.
Use the designated wrapper after verifying the exact remote report.
