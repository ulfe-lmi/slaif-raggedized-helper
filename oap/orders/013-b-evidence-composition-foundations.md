# OAP Work Order — 013-b

Status: FINAL
Identifier: 013-b
PR mode: AMEND_EXISTING_PR
Branch: oap/013-evidence-and-citations
Base commit: 6d14f957b68df2f1c7b91220421bc6802e3b2a79
PR number: 15
Expected active: 013-a
Provenance: H activated development. A 13.3, 14.3–14.4, 15.1–15.4 and 16.3–16.4. I exact prior PR report, its hosted tests and the independently reviewed 013 receiving donors.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Receive the indexed reviewed evidence boundaries onto the same 013
development PR. Later work connects these parts within the normal
retained evidence path and proves the full composed route.

- `evidence-ranked-selection`
- `evidence-citation-pack-owner`
- `evidence-coherent-pack-budget`
- `evidence-pack-generation-consumer`
- `evidence-original-support`
- `evidence-support-source-spans`
- `evidence-cited-original-reopen`
- `evidence-contract`

## Dependencies and current state

The exact receiving base is the 013-a report commit 6d14f957b68df2f1c7b91220421bc6802e3b2a79 on PR 15.
The accepted main remains 12a41a2734cfd0f99a3a5e5d1bb7a1b9c941bfdb. The prior interim decision
`workorders/013-a-receiving-resolution.json` has SHA256 ba342ea392bf487e72bad9315ff6126357421f0bd9887d5c907026bc59bae42d.
The immutable receiving index `workorders/013-b-evidence-receiving-index.json` has SHA256 c2c5ae586762e1ac3cdadd39e435a131a0e4f7e58005f75077351d83d2659f3f.
It binds each donor's approved local report, product blob, exact preimage
and proof. The verified receiving tree is `567099f3e7831625babb6d5e03d7c156e2507d72`.

## Allowed paths and scope

The transcript changes only `oap/active`, this exact order under
`oap/orders/`, the exact receiving index under `oap/reviews/`, and
`oap/reviews/013-a-receiving-resolution.json`. The implementation child receives only
the indexed product paths. The final report is one report-only child.

- `docs/evidence-contract.md`
- `src/slaif_raggedized_helper/evidence_citation_pack.py`
- `src/slaif_raggedized_helper/evidence_original_support.py`
- `src/slaif_raggedized_helper/evidence_pack_budget.py`
- `src/slaif_raggedized_helper/evidence_ranked_selection.py`
- `src/slaif_raggedized_helper/private_citation_source.py`
- `src/slaif_raggedized_helper/private_evidence_generation.py`
- `src/slaif_raggedized_helper/source_evidence.py`
- `tests/integration/test_evidence_citation_pack.py`
- `tests/integration/test_evidence_original_support.py`
- `tests/integration/test_evidence_pack_budget.py`
- `tests/integration/test_evidence_ranked_selection.py`
- `tests/integration/test_private_citation_source.py`
- `tests/integration/test_private_evidence_generation.py`

## Non-goals

The authenticated public route and installed model/gateway qualification
are outside this round. Evidence through the normal owner and software
acceptance remain assigned to the composed result and review.

## Acceptance criteria

1. Reconcile exact GitHub main and unique open PR 15, exact prior head,
   original control receipt and clean canonical starting state with only
   the order, active pointer, index and prior disposition pending. Commit
   the exact strategic transcript in one child of the prior report head.
2. Stage the indexed regular blobs unchanged. The product child consists
   of exactly the indexed paths over the transcript. Verify preimages,
   donor blobs, full-tree equality modulo transcript paths and clean diff.
3. Re-run the exact bounded receiving proof. Record every group, literal
   original evidence, policy refusals, retained warning integrity,
   rank-stage evidence and exact citation association and reopening.
   Preserve test outcomes and the known runtime qualification boundary.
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
python3 -B /dev/shm/oap-013-verify-continuation-transfer.py \
  "$strategic/workorders/013-b-evidence-receiving-index.json" \
  "$strategic/workorders/013-b-evidence-composition-foundations.md" "$transcript_sha" "$implementation_sha"
proof_dir=$(mktemp -d /dev/shm/rr.XXXXXXXX)
python3 -B /dev/shm/oap-013-proof-current-receiving.py \
  "$strategic/workorders/013-b-evidence-receiving-index.json" "$proof_dir/receiving-proof.json"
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
