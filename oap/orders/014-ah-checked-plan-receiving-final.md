# OAP Work Order — 014-ah

Status: FINAL
Identifier: 014-ah
PR mode: AMEND_EXISTING_PR
Branch: oap/014-authenticated-answer-api
Base commit: 431a998dbe8b972b35d0ce814ed810c66e0a2ac4
PR number: 16
Expected active: 014-ag
Provenance: H private text MVP. A sections 14 to 17, 19, 20 and 23. I plan readiness, retry, cancellation and worker lifecycle reviews. E synthetic follow-up, file changes and worker drain tests.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Transfer the checked private plan, approved supply lifetime, status and query rechecks, fixed-end counters, evidence dispatch checks, follow-up instructions, rerank plan and owned worker lifecycle. Include the indexed inspection commands, guides and synthetic tests. Keep the existing single accepted end, original source authority and quiescent cleanup.

## Dependencies and current state

The preceding route evidence round has a verified receiving resolution. This continuation stays on the same PR. Preserve each prior test in order. All five successful hosted jobs on the new exact head are required for strategic review. Use only the dedicated receiving checkout /home/janezp/codex-work/slaif-raggedized-helper-014-p-receiving on PR 16. Accepted main is 1c7b2e9befa17a2fb8aee8997f46dddc03910139. The shared index is /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/014-ah-checked-plan-receiving-index.json with SHA256 e2cea3eeeb791b0942278209cbdefe0033167c9ac8be517a9d9f552227a7b6c7. The prior resolution is /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/014-ag-receiving-resolution.json with SHA256 38e0005ddb26cf98fe554ddb7cea5db18072fea8c64ced513ede96f320fba875. The round runtime is /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/runtime-014-ah-sol-receiving.json. The original checkout stays untouched.

## Allowed paths and scope

Commit the four transcript files first. These are the unchanged order, active pointer and byte-identical copies of the shared index and prior resolution under oap/reviews with their existing names. The implementation is one child with exactly the 79 listed paths. No workflow or dependency changes. Verify the inherited workflow against the exact indexed blob and digest. Preserve the 180 minute Product allowance, the OAP allowance, commands and full test selection.

- src/slaif_raggedized_helper/private_online_serving_annotation_authority.py
- tests/integration/test_private_online_serving_annotation_authority.py
- src/slaif_raggedized_helper/private_online_serving_supply_release.py
- tests/integration/test_private_online_serving_supply_release.py
- src/slaif_raggedized_helper/private_online_serving_rerank_declaration.py
- tests/integration/test_private_online_serving_rerank_declaration.py
- src/slaif_raggedized_helper/private_online_serving_connection.py
- tests/integration/test_private_online_serving_annotation_binding.py
- src/slaif_raggedized_helper/private_online_serving_plan.py
- tests/integration/test_private_online_serving_plan.py
- src/slaif_raggedized_helper/private_online_serving_supply_lifetime.py
- tests/integration/test_private_online_serving_supply_lifetime.py
- src/slaif_raggedized_helper/private_rerank_artifacts.py
- tests/unit/test_private_rerank_artifacts.py
- src/slaif_raggedized_helper/private_online_serving_plan_supply.py
- tests/integration/test_private_online_serving_plan_supply.py
- tests/integration/test_private_online_serving_plan_journey.py
- src/slaif_raggedized_helper/private_rerank_classifier.py
- tests/unit/test_private_rerank_classifier.py
- tests/integration/test_private_online_serving_plan_answer.py
- src/slaif_raggedized_helper/private_rerank_placement.py
- tests/unit/test_private_rerank_placement.py
- src/slaif_raggedized_helper/model_clients/gateway.py
- src/slaif_raggedized_helper/private_online_serving_gateway_budget.py
- tests/integration/test_gateway_rendered_budget_witness.py
- tests/integration/test_private_online_serving_gateway_budget.py
- src/slaif_raggedized_helper/cli.py
- src/slaif_raggedized_helper/private_online_serve_cli.py
- tests/integration/test_private_online_serve_cli.py
- docs/parallel/serve-plan-inspection.md
- src/slaif_raggedized_helper/private_rerank_owned_worker.py
- tests/integration/test_private_rerank_owned_worker.py
- tests/integration/test_private_rerank_owned_drain.py
- src/slaif_raggedized_helper/private_online_serving_plan_run.py
- tests/integration/test_private_online_serving_plan_run.py
- src/slaif_raggedized_helper/private_rerank_plan.py
- tests/integration/test_private_rerank_plan.py
- docs/parallel/rerank-plan.md
- src/slaif_raggedized_helper/private_rerank_plan_process.py
- tests/integration/test_private_rerank_plan_process.py
- src/slaif_raggedized_helper/model_clients/guarded_completion.py
- tests/integration/test_gateway_guarded_completion.py
- tests/integration/test_private_rerank_plan_stop.py
- src/slaif_raggedized_helper/provenance_records.py
- tests/unit/test_provenance_records.py
- docs/api.md
- src/slaif_raggedized_helper/private_online_serving_turn.py
- tests/integration/test_private_online_serving_completion.py
- tests/integration/test_private_rerank_plan_inspection.py
- src/slaif_raggedized_helper/private_rerank_cli.py
- tests/integration/test_private_rerank_cli.py
- tests/integration/test_private_online_serving_overlap.py
- tests/integration/test_private_online_serving_plan_withdrawal.py
- tests/integration/test_gateway_dispatch_check.py
- src/slaif_raggedized_helper/private_evidence_release.py
- src/slaif_raggedized_helper/private_evidence_answer.py
- src/slaif_raggedized_helper/private_online_evidence_authority.py
- tests/integration/test_private_evidence_dispatch_authority.py
- src/slaif_raggedized_helper/private_evidence_generation.py
- tests/integration/test_private_evidence_dispatch_check.py
- src/slaif_raggedized_helper/evidence_pack_budget.py
- tests/integration/test_evidence_counter_end.py
- src/slaif_raggedized_helper/private_online_answer_owner.py
- src/slaif_raggedized_helper/private_online_serving_operator_supply.py
- tests/integration/test_private_online_serving_plan_counters.py
- tests/integration/test_private_online_serving_peer_close.py
- tests/integration/test_private_online_serving_dispatch_withdrawal.py
- src/slaif_raggedized_helper/private_online_serving_operator_input.py
- tests/unit/test_private_online_serving_operator_input.py
- docs/parallel/serving-plan-run.md
- tests/integration/test_private_online_serving_history_evidence.py
- tests/integration/test_private_online_serving_plan_epoch.py
- tests/integration/test_private_online_serving_plan_references.py
- src/slaif_raggedized_helper/private_online_serving_current_recheck.py
- tests/integration/test_private_online_serving_current_recheck.py
- tests/integration/test_private_online_serving_current_gate.py
- tests/integration/test_private_evidence_history_subject.py
- tests/integration/test_private_evidence_generation.py
- tests/integration/test_private_online_serving_current_routes.py

The final child adds only oap/reports/014-ah-checked-plan-receiving-final.md. Preserve both indexed fixtures at their exact Git blobs. Verify the undecorated test_route_withdrawn_policy_after_staging_refuses_generically function by SHA256 of the UTF-8 bytes from ast.get_source_segment at the base and final tree.

Four original preimage differences are explicit. Verify original_preimage from each donor implementation parent, the receiving preimage at the prior indexed stage and the intermediate record and source digest. All other stages require exact ordinary preimages. Verify the 17 repeated inputs against earlier indexed blobs or the base using the stage record and logs/recovery-1230/plan_guard.py under supervision. Keep every stage field in transfer.json including intermediate and joint_review where present. Use the report-only donor's parent as implementation and its grandparent as implementation_parent.

Only the indexed dispatch authority source has a PARTIAL report. The Python 3.12 test of the retained projection exceeded its 60 second CPU allowance. Preserve the nonpasses and the separate single-case 90 second CPU observation for both versions recorded in its joint review. That supplement applies only to the earlier observation. The final joined preview also passed the same control independently on both versions under 60 CPU seconds each. The 3.12 measurement used 58.75 CPU seconds with 62.62 seconds of elapsed time. Keep all receiving limits unchanged. The earlier partial history report is excluded. Its replacement preserves the previous request tests and updates the exact independent follow-up wording. The operator duration ceiling follows the existing 30 second admission bound. Strategy made this D0 choice. The worker's attribution of that choice to the human was inaccurate.

## Non-goals

Other serving features, product redesign, new dependencies, unrelated workspace changes and release are outside this order.

## Acceptance criteria

1. Confirm the sole control receipt, exact active, unique open PR, accepted main, clean prior state apart from activation, and order and review bytes. Keep the existing branch and prior history.
2. Verify each regular preimage or absence, all 100 indexed stages from 47 donors and each final byte count, mode, digest and Git blob. Use only the final indexed bytes. Verify all paths outside oap against tested tree 6155ea9d22850d589b061ccb9549b9b517935352. The product tree with this round's base oap subtree must be identical. Scoped Ruff and Git diff check must pass.
3. Run all 25 receiving_test_ids per locked interpreter with zero skips. They cover checked service readiness and refusals, evidence history and retry boundaries, withdrawal, admitted completion, plan inspection and worker ownership. Preserve every prior ordered ID. Fresh unit A, unit B and integration collections must match the indexed digests and counts of 1,762, 3,284 and 4,986 on each interpreter.

4. Publish the exact three-commit sequence by ordinary fast-forward push only after verifying the remote prior head again. Confirm the remote head and report bytes. If a mismatch appears, preserve it and report the evidence to Root. Five exact hosted checks remain mandatory for strategic review.

## Verification and negative evidence

Use the locked Python 3.12.15 at /home/janezp/.oap-dev/014-resume-proof.x3z0bL/env312/bin/python and Python 3.14.4 at /home/janezp/codex-work/slaif-raggedized-helper/.venv/bin/python. The synthetic runtime and package paths and limits are exemplified in /home/janezp/.oap-dev/014-resume-proof.x3z0bL/verify-local.sh. Use the environment only, with the receiving checkout as the source. Keep private disposable scratch, 120 s wall, 60 s CPU and 1 GiB address space per targeted group. Use individual slow nodes and separate CPUs 2 and 3. Keep the original application limits. Use the existing ci_unit_partition.py partition. Keep exact logs, commands, collected node lists and proof index under /home/janezp/codex-supervision/slaif-raggedized-helper/logs/recovery-1230/worker-24/014-ah. Record any interrupted or failed attempts and bounded retries.

## Documentation

Record transfer identities, guide changes, all attempts, proof limits, the four preimage differences, repeated inputs, partial source, excluded predecessor, D0 attribution correction and unchanged fixtures in the report. Include each final Git blob identity, all three ordered inventory digests, transcript and implementation commits and proof index SHA256. Use transfer.json with base, transcript, implementation, stages by path, projected_tree and tested_tree. In proof-index.json use tested_tree for the actual projected product_tree tested. Use the previous proof layout including ruff.command.json with cwd and argv for Ruff check --no-cache on the listed Python files. Retain all per-version commands, source identity, raw logs, ordered IDs and outcomes. Keep hardware, model parity, installed service qualification and deployment separate.

## Runtime and protected resources

Synthetic development fixtures and this scoped GitHub publication only. No live models, GPU, installed service changes, outside exposure, real corpus or deployment.

## Deferred human adjudication

- Decision: NONE

## Publication and report

Report the literal implementation head and SELF declaration using the preceding report field structure. Verify publication and respond once via python3 -B oap/bin/oap.py respond --repo-root /home/janezp/codex-work/slaif-raggedized-helper-014-p-receiving --runtime /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/runtime-014-ah-sol-receiving.json --role CODING --identifier 014-ah. No direct FIFO access. Baseline NOT_RUN. DHA NONE.
