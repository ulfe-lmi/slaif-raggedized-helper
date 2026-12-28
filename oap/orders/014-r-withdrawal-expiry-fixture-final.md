# OAP Work Order — 014-r

Status: FINAL
Identifier: 014-r
PR mode: AMEND_EXISTING_PR
Branch: oap/014-authenticated-answer-api
Base commit: 3299b07bd678e11755f31c82ed91c038ecee0690
PR number: 16
Expected active: 014-q
Provenance: H activated development. A 13.3–13.4, 16.3–16.4 and 19.5. E both exact 014-q hosted integration jobs failed the same post-route expiry assertion. I independent hosted traceback and retained recheck source review.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Make the already published guarded withdrawal fixture deterministic on the same
PR. The actual route reached staged withdrawal and its generic response refusal
on both hosted Python versions. The separate earlier record's manual rechecks
then took a live-record decision where the fixture was expecting expiry.
Each hosted version passed 2,315 integration cases and both exact unit groups.

## Dependencies and current state

The exact rejected hosted head is 3299b07bd678e11755f31c82ed91c038ecee0690. Accepted main is 1c7b2e9befa17a2fb8aee8997f46dddc03910139.
The shared fixture index is /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/014-r-withdrawal-expiry-fixture-index.json, SHA256 26046a722f1a4ef3e5d01e725885bf15fac931c236ca21e5f5eb2dff4ee80bed.
The exact nonpass resolution is /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/014-q-receiving-nonpass-resolution.json, SHA256 07c9d5739474d6e836cb1277cb3308c70ddc7bbbaa8e3f6c79d70356e8d5d49f.
The owned receiving checkout is /home/janezp/codex-work/slaif-raggedized-helper-014-p-receiving. The native coding runtime is /home/janezp/codex-supervision/slaif-raggedized-helper/workorders/runtime-014-r-clean-receiving-native.json.

## Allowed paths and scope

The transcript owns the exact order, matching active pointer, reviewed fixture
index and prior nonpass resolution. The implementation owns one fixture change in
`tests/integration/test_private_online_answer_route.py`, within `test_route_withdrawn_policy_after_staging_refuses_generically`
and any necessary standard-library test import. The final child owns its new
report. The product implementation, workflow and profiles stay in their current
owners.

## Non-goals

The correction scope is the owned withdrawal fixture. Private serving process
receiving follows this continuation.

## Acceptance criteria

1. Reconcile this exact prior report, one open PR and accepted main. Commit the
   exact activation and review transcript unchanged. The fixture preimage is
   the exact indexed blob from the prior report.
2. The real route keeps its independent original end and live clock through the
   genuine staged withdrawal, fixed response refusal and observed policy counts.
   After that route, a scoped module-local `ppr.time` monotonic proxy supplies
   the earlier direct owner's original `end` for both manual rechecks. Those
   actual rechecks return false before a reader call, with the latch clear. The
   existing assertions for exact counts, absent published address and slot state
   remain part of the end-to-end witness. The shared process clock and original
   stored ends retain their values.
3. Pass the exact staged withdrawal and the existing final transaction cutoff
   cases and the existing policy-recheck unit cases on both locked Python
   versions with zero skips. Run scoped Ruff and diff checks. The complete
   collections retain the prior 1,701 and 2,918 unit and 2,316 integration node
   counts and ordered identities. Keep the 120 s wall, 60 s CPU and 1 GiB
   address-space bounds per targeted group. The route witnesses run as separate
   targeted cases. Use only owned synthetic fixtures.
4. Commit the immutable report-only SELF child and publish on the existing PR
   with the exact expected prior head. Verify the remote report and topology.
   All five hosted checks and both complete inventories remain required on this
   exact report head before continuing to the private serving process transfer.

## Verification and negative evidence

The Python 3.12 and 3.14 hosted failures occurred after the real route reached
staging and after the expected route outcome and read-count assertions. The
later direct-owner record kept a valid earlier absolute end. The separate
manual recheck assertion inferred expiry from elapsed runtime. The scoped
control gives the actual recheck an explicit observed cutoff after the real
route. The existing final transaction witness retains its own real boundary.

Use /dev/shm/oap-014r-withdrawal-expiry-fixture-proof.py for the two scoped route
witnesses and policy-recheck unit cases. Use
/dev/shm/oap-014r-withdrawal-expiry-fixture-inventories.py for complete locked
collections and /dev/shm/oap-014r-verify-withdrawal-expiry-fixture.py for exact
transcript, implementation scope and optional report topology.

## Documentation

Report the exact diagnosis, fixture scope, controlled clock and original cutoff
and test identities.

## Runtime and protected resources

Scope is isolated synthetic software proof. Preserve the
original checkout and human edits, existing service ownership and hardware.

## Deferred human adjudication

- Decision: NONE

## Publication and report

Report the literal implementation head and SELF declaration. Baseline NOT_RUN.
DHA NONE. Use the designated wrapper after verifying remote publication.
