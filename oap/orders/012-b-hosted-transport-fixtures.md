# OAP Work Order — 012-b

Status: FINAL
Identifier: 012-b
PR mode: AMEND_EXISTING_PR
Branch: oap/012-private-reranker-worker
Base commit: cb994c5e8f026d4aad6199afc77ae46a3b7ece83
PR number: 14
Expected active: 012-a
Provenance: H activated 012 software. A 13.3, 14.4, 16.6 and 23.7. E the exact hosted Python 3.12 fixture failures. I two independently reviewed scoped repairs and the combined proof.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Receive the two reviewed transport fixture corrections on the same numeric
012 PR. Prove the existing verified-peer refusal and truthful socket cleanup
on both supported Python versions. Preserve the reviewed product implementation
and the existing normal retained query.

## Dependencies and current state

The exact PR 14 head is cb994c5e8f026d4aad6199afc77ae46a3b7ece83; main remains 10cabfc868fe75bc0eb83defbf50c9af1bf20db5.
Hosted run 51144855523 attempt 1 failed the two transport
fixtures on Python 3.12. All other required jobs succeeded. The exact prior
disposition `audit/contextualization-order-preparation/Root-012-a-hosted-failure-disposition.json` has SHA256 58d74b3e6b990009abc29774ac3ab4eda39ab3fce68c8e7e58f79fe20a1ec0da.
The receiving index `workorders/012-b-hosted-transport-fixtures-index.json` has SHA256 0a84cb4881c05076d525723ba7a3eb1b3cf11ebdc29b6ab5025f55cdc613c769. It binds the combined test
blob `6e49163982a6cbf594e433fb4aebef7d39097e70` and the corrected product-only tree
`b0662d693600f88188ec1bfa590518ea0c62d717`, together with both approved source donors and their
exact group proofs. The original verified product bytes outside that test
are preserved.

## Allowed paths and scope

The initial transcript changes exactly `oap/active`, this exact order under
`oap/orders/`, the exact receiving index under `oap/reviews/`, and
`oap/reviews/012-b-prior-disposition.json`. The implementation child changes
only `tests/integration/test_rerank_local_transport.py` to the exact approved blob. The immutable final
report changes only its own report path as a child of the implementation.

## Non-goals

Actual GPU/model execution, installed services, real corpus, release and
deployment remain outside this order. The approved test node names, CI
definitions, product code, policy and original source contracts stay exact.

## Acceptance criteria

1. Reconcile the original control receipt, current main and the unique open
   PR 14 at the exact 012-a report head. Record the four byte-exact transcript
   paths as a single child of the round base.
2. Stage the indexed regular test blob as the sole changed product path.
   Record one implementation child of the transcript and pass the exact
   transfer verifier including preimage and full product tree comparison.
3. Re-run the complete scoped transport suite on Python 3.12 and 3.14 and
   the 198-test receiving proof. Preserve the ordered suite inventory and
   report actual outcomes. The hosted check on the new exact report head
   remains required before acceptance.
4. Commit the immutable SELF report as sole child of the implementation.
   Verify the report-only ancestry and exact transfer. Push to the existing
   PR 14 branch and verify the remote exact head/report before the original
   response, once.

## Verification and negative evidence

The peer fixture independently observes the exact early gate and the fixed
reply when received, while the normal client observes a bounded typed failure
when its write meets the early close. The cleanup fixture tests the exact
metadata observation that fails on demand, confirms the incomplete release,
and proves retained ownership and a successful retry after observation
recovers. Preserve the verified different inode.

Use the supplied portable fixture, short private scratch and native test
environment. The following commands run from the canonical repository root.
Set the transcript and implementation variables to their exact committed SHAs.

```bash
strategic=/home/janezp/codex-supervision/slaif-raggedized-helper
index="$strategic/workorders/012-b-hosted-transport-fixtures-index.json"
order="$strategic/workorders/012-b-hosted-transport-fixtures.md"
python3 -B /dev/shm/oap-012b-verify-transfer.py "$index" "$order" "$transcript_sha" "$implementation_sha"
proof_dir=$(mktemp -d /dev/shm/oap-012b-canonical.XXXXXXXX)
bash /dev/shm/oap-012b-two-python-proof.sh "$index" "$proof_dir/transport.json"
python3 -B /dev/shm/oap-012-proof-receiving.py "$index" "$proof_dir/receiving.json"
```

Record the proof paths in the report. Repeat the transfer verifier with
`--report "$report_sha"` after committing the report.

## Documentation

The unchanged operator documentation describes the reviewed product scope.
Record the hosted failure, exact reviewed fixture repair and verified proof in
the immutable report.

## Runtime and protected resources

Use the disposable local synthetic owner only. RERANK-01, V100-MEM-01 and the
representative baseline remain NOT_RUN.

## Deferred human adjudication

- Decision: NONE

## Publication and report

Use the existing numeric PR 14 and original response workflow. Report literal
implementation SHA, SELF publication and exact local evidence. Coding leaves
merge to the strategic expected-head path after all required checks.
