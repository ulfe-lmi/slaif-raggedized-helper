# OAP Work Order — 014-d

Status: FINAL
Identifier: 014-d
PR mode: AMEND_EXISTING_PR
Branch: oap/014-authenticated-answer-api
Base commit: a2e937fbd0ce3c49cb3b27d5eeb8bd4eec5731cc
PR number: 16
Expected active: 014-c
Provenance: H activated development. A 13.3, 14.3–14.4, 15.1–15.4 and 16.3–16.4. I exact prior PR report, its hosted tests and the independently reviewed 014 receiving donors.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Receive the independently reviewed private route request admission and
answer result projection together with the version-aware answer fixture
on the same 014 PR. If additional qualified composition inputs are listed
below, receive those same exact indexed bytes in this bounded round.
The normal online route, public transport and operational qualification
remain separately dependent work.

- `online-answer-result-projection`
- `online-answer-projection-versioned-fixture`
- `online-route-request-admission`
- `online-source-span-read`
- `online-enriched-dense-selection`

## Dependencies and current state

The exact receiving base is the 014-c report commit a2e937fbd0ce3c49cb3b27d5eeb8bd4eec5731cc on PR 16.
The accepted main remains 1c7b2e9befa17a2fb8aee8997f46dddc03910139. Run every repository operation with
`/home/janezp/codex-work/slaif-raggedized-helper` as the explicit tool
working directory. Verify the PR branch and prior report there before any
Git write. The prior interim decision
`workorders/014-c-receiving-resolution.json` has SHA256 19753c17188887baf0af616600b958f5b948862c49d9bdb895299dddf3126301.
The immutable receiving index `workorders/014-d-online-receiving-index.json` has SHA256 2257cdf13e414a51904360e945d5abe5d27c26ce37e6fd95c40217c4a01bd9b3.
It binds each donor's approved local report, product blob, exact preimage
and proof. The verified receiving tree is `5958dac3575f0bdf0bf8e2e29e408bc9fe098726`.

## Allowed paths and scope

The transcript changes only `oap/active`, this exact order under
`oap/orders/`, the exact receiving index under `oap/reviews/`, and
`oap/reviews/014-c-receiving-resolution.json`. The implementation child receives only
the indexed product paths. The final report is one report-only child.

- `src/slaif_raggedized_helper/private_citation_source.py`
- `src/slaif_raggedized_helper/private_online_answer_result.py`
- `src/slaif_raggedized_helper/private_online_route_admission.py`
- `src/slaif_raggedized_helper/private_online_source_read.py`
- `src/slaif_raggedized_helper/raw_dense_search.py`
- `tests/integration/test_online_enriched_dense_selection.py`
- `tests/integration/test_private_online_answer_result.py`
- `tests/integration/test_private_online_source_read.py`
- `tests/unit/test_private_online_route_admission.py`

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
3. Re-run the exact bounded receiving proof. Record the request-owned
   operation selection and cutoff, and the actual version-aware answer
   loopback/citation result and fixed refusal behavior. Test each additional
   received scope through its exact indexed proof and ordinary callers.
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
  "$strategic/workorders/014-d-online-receiving-index.json" \
  "$strategic/workorders/014-d-reviewed-online-route-boundaries.md" "$transcript_sha" "$implementation_sha"
proof_dir=$(mktemp -d /dev/shm/rr.XXXXXXXX)
python3 -B /dev/shm/oap-014c-proof-receiving.py \
  "$strategic/workorders/014-d-online-receiving-index.json" "$proof_dir/receiving-proof.json"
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
