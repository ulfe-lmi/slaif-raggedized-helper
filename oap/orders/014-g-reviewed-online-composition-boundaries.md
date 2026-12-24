# OAP Work Order — 014-g

Status: FINAL
Identifier: 014-g
PR mode: AMEND_EXISTING_PR
Branch: oap/014-authenticated-answer-api
Base commit: 9489c46ff2ab855c2e036f8848faf81f79b80b93
PR number: 16
Expected active: 014-f
Provenance: H activated development. A 13.3, 14.3–14.4, 15.1–15.4 and 16.3–16.4. I exact prior PR report, its hosted tests and the independently reviewed 014 receiving donors.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Receive the exact reviewed retained query, current evidence and source
composition listed below on the same 014 PR. Each indexed donor
retains its stated prerequisite and product-only scope.
The normal online route, public transport and operational qualification
remain separately dependent work.

- `online-retained-product-query`
- `online-source-span-open-held`
- `online-current-evidence-authority`
- `online-query-pin`
- `online-fresh-source-owner`

## Dependencies and current state

The exact receiving base is the 014-f report commit 9489c46ff2ab855c2e036f8848faf81f79b80b93 on PR 16.
The accepted main remains 1c7b2e9befa17a2fb8aee8997f46dddc03910139. Run every repository operation with
`/home/janezp/codex-work/slaif-raggedized-helper` as the explicit tool
working directory. Verify the PR branch and prior report there before any
Git write. The prior interim decision
`workorders/014-f-receiving-resolution.json` has SHA256 c6f89673b0acbb9010a9ac2492f3077af43c3fcfff878adbd2d34476b0da4439.
The immutable receiving index `workorders/014-g-online-receiving-index.json` has SHA256 b53432ffb8193a22bef2aba4d1bd19889ea064ac5f9fee67a86cf3ae30a03285.
It binds each donor's approved local report, product blob, exact preimage
and proof. The verified receiving tree is `2223f050c2fb5b30c403686c8f501e9ed6ad1676`.

## Allowed paths and scope

The transcript changes only `oap/active`, this exact order under
`oap/orders/`, the exact receiving index under `oap/reviews/`, and
`oap/reviews/014-f-receiving-resolution.json`. The implementation child receives only
the indexed product paths. The final report is one report-only child.

- `src/slaif_raggedized_helper/private_citation_source.py`
- `src/slaif_raggedized_helper/private_online_evidence_authority.py`
- `src/slaif_raggedized_helper/private_online_source_read.py`
- `src/slaif_raggedized_helper/raw_snapshot_pin.py`
- `src/slaif_raggedized_helper/raw_snapshot_query.py`
- `tests/integration/test_online_retained_product_query.py`
- `tests/integration/test_private_online_evidence_authority.py`
- `tests/integration/test_private_online_fresh_source_owner.py`
- `tests/integration/test_private_online_query_pin.py`
- `tests/integration/test_private_online_source_span_open_held.py`

## Non-goals

The authenticated public route and installed model/gateway qualification
are outside this round. Evidence through the normal owner and software
acceptance remain assigned to the composed result and review.

## Acceptance criteria

1. Reconcile exact GitHub main and unique open PR 16, exact prior head,
   original control receipt and clean canonical starting state with only
   the order, active pointer, index and prior disposition pending. Commit
   the exact strategic transcript in one child of the prior report head.
2. Stage the indexed regular blobs unchanged. The product child consists
   of exactly the indexed paths over the transcript. Verify preimages,
   donor blobs, full-tree equality modulo transcript paths and clean diff.
3. Re-run the exact bounded receiving proof. Record the trusted retained
   authority, rank parity, fixed absolute end and source pin evidence
   for each listed boundary. Test each received scope through its
   exact indexed proof, including ordinary callers.
   Preserve the known runtime qualification boundary.
4. Push only the same PR branch. Commit the immutable SELF report as the
   implementation's sole report-only child. Verify exact remote report
   and topology before the original response.

## Verification and negative evidence

Use bounded synthetic fixtures in private short Unix-socket scratch.
Each targeted group has wall 120 s, CPU 60 s and AS 1 GiB. Keep a required
skip, failed test or unmeasured outcome visible as a nonpass. Set the
commit variables to the literal transcript and implementation SHAs.

```bash
strategic=/home/janezp/codex-supervision/slaif-raggedized-helper
python3 -B /dev/shm/oap-014-verify-continuation-transfer.py \
  "$strategic/workorders/014-g-online-receiving-index.json" \
  "$strategic/workorders/014-g-reviewed-online-composition-boundaries.md" "$transcript_sha" "$implementation_sha"
proof_dir=$(mktemp -d /dev/shm/rr.XXXXXXXX)
python3 -B /dev/shm/oap-014g-proof-receiving.py \
  "$strategic/workorders/014-g-online-receiving-index.json" "$proof_dir/receiving-proof.json"
```

Record the exact proof and repeat the transfer verifier with
`--report "$report_sha"` after committing the report.

## Documentation

Describe the received boundaries, their bounded trusted inputs and their
role in the remaining composed evidence work in the canonical report.
The operator evidence contract accompanies the normal composed proof.

## Runtime and protected resources

Disposable local synthetic resources only. Preserve installed services,
running models, protected files and real corpus. No release, tag or
deployment. Baseline NOT_RUN.

## Deferred human adjudication

- Decision: NONE

## Publication and report

Use the single open numeric PR. The immutable report records the literal
`Implementation head SHA: <sha>` and `Report publication commit: SELF`
lines and exact checks and remaining scope. Send the original response
once after verifying the remote head and report. Coding does not merge.
