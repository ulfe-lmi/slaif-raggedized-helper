# OAP Work Order — 014-af

Status: FINAL
Identifier: 014-af
PR mode: AMEND_EXISTING_PR
Branch: oap/014-authenticated-answer-api
Base commit: 73494d2c38401f891e517b295f91802679969c0e
PR number: 16
Expected active: 014-ae
Provenance: H private text MVP. A sections 14, 16, 20 and 23. I the reviewed native scoring, bounded work, completion, warmup and acknowledged process tests.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Transfer the private resident reranker path from complete native pair IDs through bounded FP16 scoring, acknowledged delivery, warmup, interruption handling, drain and the serial worker loop. Preserve the existing transport and all checks.

## Dependencies and current state

The preceding checked launch round has a verified receiving resolution. This continuation stays on the same PR. Preserve each prior test in order. All five successful hosted jobs on the new exact head are required for strategic review. Use only the dedicated receiving checkout /home/janezp/codex-work/slaif-raggedized-helper-014-p-receiving on PR 16. Accepted main is 1c7b2e9befa17a2fb8aee8997f46dddc03910139. The shared index is /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/014-af-resident-worker-receiving-index.json with SHA256 a532f13714ce0ac5561a44718066838f81959372884003f59f6b3bf023586920. The prior resolution is /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/014-ae-receiving-resolution.json with SHA256 5543a90cd8e2f004384d663b0e70a6484313fd9f4a3f71e885e09c76795b9603. The round runtime is /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/runtime-014-af-sol-receiving.json. The original checkout stays untouched.

## Allowed paths and scope

Commit the four transcript files first. These are the unchanged order, active pointer and byte-identical copies of the shared index and prior resolution under oap/reviews with their existing names. The implementation is one child with exactly these 27 paths. No workflow changes.

- src/slaif_raggedized_helper/tokenizer_session.py
- src/slaif_raggedized_helper/tokenizer_session_worker.py
- tests/integration/test_private_rerank_pair_ids.py
- src/slaif_raggedized_helper/private_rerank_scoring.py
- tests/integration/test_private_rerank_scoring.py
- src/slaif_raggedized_helper/private_rerank_forward.py
- tests/integration/test_private_rerank_forward.py
- src/slaif_raggedized_helper/private_rerank_native_scoring.py
- tests/integration/test_private_rerank_native_scoring.py
- src/slaif_raggedized_helper/private_rerank_operation.py
- tests/integration/test_private_rerank_operation.py
- tests/integration/test_private_rerank_resident_operation.py
- src/slaif_raggedized_helper/rerank_request_ownership.py
- tests/unit/test_rerank_request_ownership.py
- src/slaif_raggedized_helper/private_rerank_warmup.py
- tests/integration/test_private_rerank_warmup.py
- src/slaif_raggedized_helper/private_rerank_handoff.py
- tests/integration/test_private_rerank_handoff.py
- src/slaif_raggedized_helper/private_rerank_resident.py
- tests/integration/test_private_rerank_resident.py
- src/slaif_raggedized_helper/rerank_local_transport.py
- tests/integration/test_private_rerank_drain.py
- src/slaif_raggedized_helper/private_rerank_worker.py
- tests/integration/test_private_rerank_worker.py
- docs/reranker.md
- src/slaif_raggedized_helper/private_rerank_process.py
- tests/integration/test_private_rerank_process.py

The final child adds only oap/reports/014-af-resident-worker-receiving-final.md. Preserve the protected answer fixture and CPU-v2 fixture at their indexed blobs.

## Non-goals

Other serving features, product redesign, new dependencies, unrelated workspace changes and release are outside this order.

## Acceptance criteria

1. Confirm the sole control receipt, exact active, unique open PR, accepted main, clean prior state apart from activation, and order and review bytes. Keep the existing branch and prior history.
2. Verify each regular preimage or absence, all 31 indexed stages from fifteen donors and each final byte count, mode, digest and Git blob. Use only the final indexed bytes. Verify all paths outside oap against tested tree afc1deab0a4ec3814b16e9a8eaedd835e5a6b1d1. The product tree with the prior oap subtree is afc1deab0a4ec3814b16e9a8eaedd835e5a6b1d1. Scoped Ruff and Git diff check must pass.
3. Run all 21 receiving_test_ids per locked interpreter with zero skips. The bounded tests cover pair framing, native token IDs, scoring batch limits, interruption, acknowledgement, pending completion and recovery, warm readiness, serial work and coordinated stop. Preserve all prior ordered IDs. Fresh unit A, unit B and integration collections must match the indexed digests and counts of 1,762, 3,036 and 4,027 on each interpreter.
4. Publish the exact three-commit sequence by ordinary fast-forward push only after verifying the remote prior head again. Confirm the remote head and report bytes. If a mismatch appears, preserve it and report the evidence to Root. Five exact hosted checks remain mandatory for strategic review.

## Verification and negative evidence

Use the locked Python 3.12.15 at /home/janezp/.oap-dev/014-resume-proof.x3z0bL/env312/bin/python and Python 3.14.4 at /home/janezp/codex-work/slaif-raggedized-helper/.venv/bin/python. The synthetic runtime and package paths and limits are exemplified in /home/janezp/.oap-dev/014-resume-proof.x3z0bL/verify-local.sh. Use the environment only, with the receiving checkout as the source. Keep private disposable scratch, 120 s wall, 60 s CPU and 1 GiB address space per targeted group. Use individual slow nodes and separate CPUs 2 and 3. Keep the original application limits. Use the existing ci_unit_partition.py partition. Keep exact logs, commands, collected node lists and proof index under /home/janezp/codex-supervision/slaif-raggedized-helper/logs/recovery-1230/worker-24/014-af. Record any interrupted or failed attempts and bounded retries.

## Documentation

Record transfer identities and test evidence in the report. Explain the retained caller duties in docs/reranker.md, including physical completion, recovery, listener settlement and device ownership. Separate local synthetic evidence from real installation, hardware qualification and service readiness.

## Runtime and protected resources

Synthetic development fixtures and this scoped GitHub publication only. No live models, GPU, installed service changes, outside exposure, real corpus or deployment.

## Deferred human adjudication

- Decision: NONE

## Publication and report

Report the literal implementation head and SELF declaration using the preceding report field structure. Verify publication and respond once via python3 -B oap/bin/oap.py respond --repo-root /home/janezp/codex-work/slaif-raggedized-helper-014-p-receiving --runtime /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/runtime-014-af-sol-receiving.json --role CODING --identifier 014-af. No direct FIFO access. Baseline NOT_RUN. DHA NONE.
