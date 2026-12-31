# OAP Work Order — 014-ae

Status: FINAL
Identifier: 014-ae
PR mode: AMEND_EXISTING_PR
Branch: oap/014-authenticated-answer-api
Base commit: fe49be977464a51e23c901bdf1ea59ef695a8e9a
PR number: 16
Expected active: 014-ad
Provenance: H private text serving. A 15.2 through 16.4 and 20.1. E hosted 52558220848 missed the intended journal verification phase. I the reviewed launch, current observation, concurrent request and deadline tests.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Transfer the checked private launch, current gateway and rerank observations, and tests for answers, history, retained sources and overlapping requests. Stabilize the exact journal deadline observations with the reviewed test-local clock. Keep all production deadlines and hosted checks unchanged.

## Dependencies and current state

Run 52558220848 attempt 1 failed. The three OAP checks and both ordered unit groups passed. Python 3.12 completed all 3478 integration tests. On 3.14 one journal case failed with no verification marker. The earlier real-time limit could expire before verification, as demonstrated under controlled delay on both versions. The actual runner cause remains unproven. This is bounded remediation on the same PR. Preserve every prior case in order. Only five complete successful jobs on the new exact head can satisfy the gate. Use only the dedicated receiving checkout /home/janezp/codex-work/slaif-raggedized-helper-014-p-receiving on PR 16. Accepted main is 1c7b2e9befa17a2fb8aee8997f46dddc03910139. The shared index is /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/014-ae-checked-launch-receiving-index.json with SHA256 1afa6cb2319d5124c4a90311a1dd49b25580c2ef5c84c2e90834bdb07dd4109c. The prior resolution is /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/014-ad-receiving-resolution.json with SHA256 d30e4c3b27e9ed219c1facd44701a739122caf70cab132933889cb16d3cef8b3. The round runtime is /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/runtime-014-ae-sol-receiving.json. The original checkout stays untouched.

## Allowed paths and scope

Commit the four transcript files first. These are the unchanged order, active pointer and byte-identical copies of the shared index and prior resolution under oap/reviews with their existing names. The implementation is one child with exactly these ten paths. No workflow changes.

- src/slaif_raggedized_helper/private_online_serving_launch.py
- tests/integration/test_private_online_serving_launch.py
- src/slaif_raggedized_helper/private_online_serving_operator_supply.py
- tests/integration/test_private_online_serving_operator_supply.py
- src/slaif_raggedized_helper/private_online_serving_gateway_current_file.py
- tests/integration/test_private_online_serving_gateway_current_file.py
- tests/integration/test_private_online_serving_input.py
- src/slaif_raggedized_helper/private_online_serving_rerank_current_file.py
- tests/integration/test_private_online_serving_rerank_current_file.py
- tests/integration/test_embedding_output_repair_composition.py

The final child adds only oap/reports/014-ae-checked-launch-receiving-final.md. Preserve the protected answer fixture and CPU-v2 fixture at their indexed blobs.

## Non-goals

Other serving features, product redesign, new dependencies, unrelated workspace changes and release are outside this order.

## Acceptance criteria

1. Confirm the sole control receipt, exact active, unique open PR, accepted main, clean prior state apart from activation, and order and review bytes. Keep the existing branch and prior history.
2. Verify each regular preimage or absence, all 19 indexed stages from twelve donors and each final byte count, mode, digest and Git blob. Use only the final indexed bytes. Verify all paths outside oap against tested tree 5e2e7f6bd3315838f65b3b4641724fb214cafa69. The product tree with the prior oap subtree is 5e2e7f6bd3315838f65b3b4641724fb214cafa69. Scoped Ruff and Git diff check must pass.
3. Run all 19 receiving_test_ids per locked interpreter with zero skips. The bounded tests cover checked mode selection, readiness evidence, isolated requests, history, owned sources, answer release, and actual journal state before and after the 50 ms test boundary. Preserve all prior ordered IDs. Fresh unit A, unit B and integration collections must match the indexed digests and counts of 1,762, 3,029 and 3,661 on each interpreter.
4. Publish the exact three-commit sequence by ordinary fast-forward push only after verifying the remote prior head again. Confirm the remote head and report bytes. If a mismatch appears, preserve it and report the evidence to Root. Five exact hosted checks remain mandatory for strategic review.

## Verification and negative evidence

Use the locked Python 3.12.15 at /home/janezp/.oap-dev/014-resume-proof.x3z0bL/env312/bin/python and Python 3.14.4 at /home/janezp/codex-work/slaif-raggedized-helper/.venv/bin/python. The synthetic runtime and package paths and limits are exemplified in /home/janezp/.oap-dev/014-resume-proof.x3z0bL/verify-local.sh. Use the environment only, with the receiving checkout as the source. Keep private disposable scratch, 120 s wall, 60 s CPU and 1 GiB address space per targeted group. Use individual slow nodes and separate CPUs 2 and 3. Keep the original application limits. Use the existing ci_unit_partition.py partition. Keep exact logs, commands, collected node lists and proof index under /home/janezp/codex-supervision/slaif-raggedized-helper/logs/recovery-1230/worker-24/014-ae. Record any interrupted or failed attempts and bounded retries.

## Documentation

Record transfer identities and test evidence in the report. Explain the current launch and observation limits, the test-only journal change and the remaining hosted and hardware proof.

## Runtime and protected resources

Synthetic development fixtures and this scoped GitHub publication only. No live models, GPU, installed service changes, outside exposure, real corpus or deployment.

## Deferred human adjudication

- Decision: NONE

## Publication and report

Report the literal implementation head and SELF declaration using the preceding report field structure. Verify publication and respond once via python3 -B oap/bin/oap.py respond --repo-root /home/janezp/codex-work/slaif-raggedized-helper-014-p-receiving --runtime /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/runtime-014-ae-sol-receiving.json --role CODING --identifier 014-ae. No direct FIFO access. Baseline NOT_RUN. DHA NONE.
