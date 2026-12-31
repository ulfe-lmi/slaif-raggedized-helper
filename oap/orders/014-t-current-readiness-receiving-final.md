# OAP Work Order — 014-t

Status: FINAL
Identifier: 014-t
PR mode: AMEND_EXISTING_PR
Branch: oap/014-authenticated-answer-api
Base commit: e2a1ad38f2674730f418634491e02f0f21e820e3
PR number: 16
Expected active: 014-s
Provenance: H activated development. A 16.1, 16.4, 19.3 and 19.5. I the reviewed policy observer, connected status owner and configured entry.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Transfer the reviewed current policy observer and its per-request handoff to
the private configured status route on the existing PR. Keep the same status
authority, original operation end and bounded response.

## Dependencies and current state

The exact 014-s report has complete required hosted evidence on PR 16.
Accepted main is 1c7b2e9befa17a2fb8aee8997f46dddc03910139. The receiving checkout is /home/janezp/codex-work/slaif-raggedized-helper-014-p-receiving. The exact
receiving index is /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/014-t-current-readiness-receiving-index.json, SHA256 b25744a8762a0110b3018c9c882d18b5e24edc4d889dce8cfec12d3c2d1de8e4.
The accepted prior resolution has SHA256 2466f9babfef295ebd277137a7106741e25dccf731d65185d656bd24cb880e2f.
The exact product-only tree is 85c8003fbff880e6292d765841aa38b9fe8115cb. The native runtime is
/home/janezp/codex-supervision/slaif-raggedized-helper/workorders/runtime-014-t-clean-receiving-native.json.

## Allowed paths and scope

The transcript owns the exact order, matching active pointer, reviewed
index and prior resolution. The implementation owns these five paths.

- src/slaif_raggedized_helper/private_online_serving_connection.py
- src/slaif_raggedized_helper/private_online_serving_policy_observation.py
- src/slaif_raggedized_helper/private_online_serving_status_route.py
- tests/integration/test_private_online_serving_current_readiness.py
- tests/integration/test_private_online_serving_policy_observation.py

The final child owns its new report. The shared corrected withdrawal
fixture keeps the exact indexed blob.

## Non-goals

This transfer covers current policy observation and the ordinary connected
status handoff. Bounded follow-up, later startup assembly, normal operator
resources and release have separate receiving and approval boundaries.

## Acceptance criteria

1. Reconcile this exact prior report, one open PR and accepted main. Commit
   the order and review transcript unchanged.
2. Transfer the reviewed five files. Verify exact preimages, regular modes,
   donor bytes and complete product-only tree. Pass scoped Ruff and diff checks.
3. The actual configured loopback observes one current policy per readiness
   operation. The bounded controls exercise absent and malformed observations,
   liveness with zero policy work, and the original cutoff with zero released
   bytes. The earlier borrowed status route and corrected withdrawal fixture
   retain the established behavior. The exact local preview passed 162 cases
   on each version with zero skips. The locked collections carry 1,722 and 2,918
   unit and 2,679 integration cases.
4. Commit the immutable report-only SELF child and publish on the existing PR
   with the exact expected prior head. Verify the remote bytes and topology.
   The five exact hosted checks remain the strategic acceptance gate.

## Verification and negative evidence

Use /dev/shm/oap-014-verify-clean-receiving-transfer-v210.py with the shared
index, activated order, exact transcript and implementation. Use
/dev/shm/oap-014s-clean-receiving-proof.py on both supported Python versions
with modes serving-current-policy-observation-scoped, current-readiness-scoped,
current-readiness-boundary, current-readiness-reader-shape,
current-readiness-retained, withdrawal-expiry-route and withdrawal-expiry-final-cutoff.
The existing bounded witness fixtures use isolated physical CPU cores and
the established per-group wall, CPU and address-space limits.

## Documentation

Report setup, exact test evidence and the remaining verified scope. The
private configured entry guide provides the existing status context.

## Runtime and protected resources

Scope is isolated synthetic software proof. Preserve the original checkout and
human edits, existing service ownership and hardware settings.

## Deferred human adjudication

- Decision: NONE

## Publication and report

Report the literal implementation head and SELF declaration. Baseline NOT_RUN.
DHA NONE. Use the designated wrapper after verifying remote publication.
