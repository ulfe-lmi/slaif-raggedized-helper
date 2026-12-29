# OAP Work Order — 014-ad

Status: FINAL
Identifier: 014-ad
PR mode: AMEND_EXISTING_PR
Branch: oap/014-authenticated-answer-api
Base commit: 6c0bc455a871768d27d54d8819b1be0228e9cf3e
PR number: 16
Expected active: 014-ac
Provenance: H activated private text serving. A 15.2–15.4, 16.2–16.4 and 20.1. I the reviewed checked support, loaded application, and configured answer and span ownership tests. E both hosted product jobs reached the 90-minute limit before the 62 new cases.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Transfer the four reviewed changes for a configured request. Startup must preserve the prepared application and original end, answer support must belong to this request, and independently held answer and retained span stores must reach their respective owners through the actual process, turn and connection.

## Dependencies and current state

Run 52539078428 attempt 1 ended at the 90-minute product job limit. All three OAP checks and both ordered unit groups passed. The two integration logs show 3240 and 3312 full-line pass marks of 3416 expected. Prior verification is incomplete. This is bounded remediation on the same PR. Preserve every prior case in order. Only five complete successful jobs on the new exact head can satisfy the gate. Use only the dedicated receiving checkout /home/janezp/codex-work/slaif-raggedized-helper-014-p-receiving on PR 16. Accepted main is 1c7b2e9befa17a2fb8aee8997f46dddc03910139. The shared index is /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/014-ad-configured-resource-receiving-index.json with SHA256 25ec126e996c38b47f6df89a0536ad16526bc28b3ebd1d7ba1619cdecb933ab1. The prior resolution is /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/014-ac-receiving-resolution.json with SHA256 8592880accd0c010eff42c396e3f303b87f873b1900e7ffbbef16e9e250350f9. The round runtime is /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/runtime-014-ad-sol-receiving.json. The original checkout stays untouched.

## Allowed paths and scope

Commit the four transcript files first. These are the unchanged order, active pointer and byte-identical copies of the shared index and prior resolution under oap/reviews with their existing names. The implementation is one child with exactly these 13 product paths plus the single workflow path below.

- src/slaif_raggedized_helper/private_evidence_pack.py
- src/slaif_raggedized_helper/private_online_answer_owner.py
- src/slaif_raggedized_helper/private_online_serving_entry.py
- tests/integration/test_private_online_request_bound_support.py
- tests/integration/test_private_online_serving_loaded_app.py
- src/slaif_raggedized_helper/private_online_serving_connection.py
- src/slaif_raggedized_helper/private_online_serving_process.py
- src/slaif_raggedized_helper/private_online_serving_turn.py
- tests/integration/test_private_online_serving_configured_answer_and_span_custody.py
- tests/integration/test_private_online_serving_connection.py
- tests/integration/test_private_online_serving_entry.py
- tests/integration/test_private_online_serving_process.py
- tests/integration/test_private_online_serving_turn.py

- .github/workflows/oap.yml

Only line 70 of this workflow changes. Increase the Product job allowance from 90 to 120 minutes. Check the indexed regular mode, prior and resulting blobs, lengths and SHA256. Every other workflow byte stays exact including both matrices, OAP job limit, isolation, commands, test selection, pins, triggers and permissions. All 62 new cases passed in local bounded runs. Their summed elapsed times including separate setup were 946.61 and 866.06 seconds on the two interpreters. Hosted elapsed time can differ. This is the only addition to the earlier read-only preflight.

The final child adds only oap/reports/014-ad-configured-resource-receiving-final.md. Preserve the protected answer fixture and CPU-v2 fixture at their indexed blobs.

## Non-goals

Other serving features, product redesign, new dependencies, unrelated workspace changes and release are outside this order.

## Acceptance criteria

1. Confirm the sole control receipt, exact active, unique open PR, accepted main, clean prior state apart from activation, and order and review bytes. Keep the existing branch and prior history.
2. Verify each regular preimage or absence, all 23 indexed stages against the donor objects and each final byte count, mode, digest and Git blob. Use only the final indexed bytes. Verify all paths outside oap except the single indexed workflow scalar against tested tree 864470422555e809d8f55ff8db056b38f3cdaa59. The product tree with the single changed workflow scalar and the prior oap subtree is e9ded3f2ee7ab29f9801f0ab46009f503ad763b3. Scoped Ruff and Git diff check must pass.
3. Run all 14 receiving_test_ids per locked interpreter with zero skips. The bounded tests cover prepared and pathname startup, evidence selection, distinct held resources, borrowed and owned requests, interruption, finite refusal and policy withdrawal. Preserve all earlier ordered IDs. Fresh unit A, unit B and integration collections must match the indexed digests and counts of 1,762, 3,029 and 3,478 on each interpreter.
4. Publish the exact three-commit sequence by ordinary fast-forward push only after verifying the remote prior head again. Confirm the remote head and report bytes. If a mismatch appears, preserve it and report the evidence to Root. Five exact hosted checks remain mandatory for strategic review.

## Verification and negative evidence

Use the locked Python 3.12.15 at /home/janezp/.oap-dev/014-resume-proof.x3z0bL/env312/bin/python and Python 3.14.4 at /home/janezp/codex-work/slaif-raggedized-helper/.venv/bin/python. The synthetic runtime and package paths and limits are exemplified in /home/janezp/.oap-dev/014-resume-proof.x3z0bL/verify-local.sh. Use the environment only, with the receiving checkout as the source. Keep private disposable scratch, 120 s wall, 60 s CPU and 1 GiB address space per targeted group. Use individual slow nodes and separate CPUs 2 and 3. Keep the original application limits. Use the existing ci_unit_partition.py partition. Keep exact logs, commands, collected node lists and proof index under /home/janezp/codex-supervision/slaif-raggedized-helper/logs/restart-1229/worker-22/014-ad. Record any interrupted or failed attempts and bounded retries.

## Documentation

Record the one scheduler allowance, its bounded evidence, transfer identities and test evidence in the report. Explain request-bound support, independent ownership and the remaining operator launch work.

## Runtime and protected resources

Synthetic development fixtures and this scoped GitHub publication only. No live models, GPU, installed service changes, outside exposure, real corpus or deployment.

## Deferred human adjudication

- Decision: NONE

## Publication and report

Report the literal implementation head and SELF declaration using the preceding report field structure. Verify publication and respond once via python3 -B oap/bin/oap.py respond --repo-root /home/janezp/codex-work/slaif-raggedized-helper-014-p-receiving --runtime /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/runtime-014-ad-sol-receiving.json --role CODING --identifier 014-ad. No direct FIFO access. Baseline NOT_RUN. DHA NONE.
