# OAP Coding Report — 012-b

Identifier: 012-b
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 14
Branch: oap/012-private-reranker-worker
Base branch: main
Round base commit: cb994c5e8f026d4aad6199afc77ae46a3b7ece83
Transcript commit: b272be786e042bd349d4306f2c4e85066e57ff88
Implementation head SHA: 715d029d19bb53cab910a5583ba26ff332e2c2b8
Report publication commit: SELF

## Work and scope

Order 012-b (FINAL, PR mode AMEND_EXISTING_PR) receives the two reviewed
hosted transport fixture corrections on the same numeric 012 PR 14, over the
exact 012-a report head `cb994c5e8f026d4aad6199afc77ae46a3b7ece83` (round
base; premerge main `10cabfc868fe75bc0eb83defbf50c9af1bf20db5`). GitHub was
reconciled before any mutation: `origin/main` verified equal to
`10cabfc868fe75bc0eb83defbf50c9af1bf20db5`, and the unique open PR 14
verified at head `oap/012-private-reranker-worker`
`cb994c5e8f026d4aad6199afc77ae46a3b7ece83` (base main, mergeable), the exact
012-a report head. The original control receipt
`.oap-state/control-consumed-012-b.json` (107 B, SHA-256
`b94726a0f6d8d49a2319aeaf9b94dcd7c1caeac8ea2b57b5d5ebf5f521656685`, state
`CONSUMED_BEFORE_WAKE`) was reconciled byte-exact and not re-read or
replayed. The initial fresh wake landed outside the canonical checkout (the
detached UI checkout `/home/janezp/.codex/worktrees/b0d3/slaif-raggedized-helper`)
and produced no 012-b report and no product mutation; this corrective
startup resumed the same unfinished round under the original identifier and
existing control receipt (recovery rule: consumed signal, no report: resume
same round/PR, no replay). No new waiter or second reader was started; the
existing original coordinator owns the response. The canonical workspace
carried only the activated order bytes at round start: `oap/active` modified
`012-a` to `012-b` (6 B) and the untracked exact order under `oap/orders/`.
Declared order hashes verify: Architecture SHA-256
`4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a` equals
`sha256sum` of `ARCHITECTURE.md` at the round base, and Governance SHA-256
`27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc` equals
`sha256sum` of `oap/governance/MANIFEST.json`. The order bytes are
byte-identical between the repository and the strategy workorders source
(SHA-256 `878e5bc5622a56f6552a1f3c9d035ec8e459686b792c79dc142086643f5ab2a1`),
the receiving index `workorders/012-b-hosted-transport-fixtures-index.json`
SHA-256 `0a84cb4881c05076d525723ba7a3eb1b3cf11ebdc29b6ab5025f55cdc613c769`
and the prior disposition
`audit/contextualization-order-preparation/Root-012-a-hosted-failure-disposition.json`
SHA-256 `58d74b3e6b990009abc29774ac3ab4eda39ab3fce68c8e7e58f79fe20a1ec0da`
both match the order; the index and the prior disposition were copied from
the strategic source with bytes unchanged.

The exact hosted failure being repaired (recorded in the received prior
disposition): hosted run `51144855523` attempt 1 on the 012-a report head
showed `Product tests (Python 3.12)` failure and every other required job
success, with the failure isolated to the two transport fixtures
`test_verified_principal_refusal` (the verified peer branch refuses before
reading the client request; the client write can race the early connection
close, so the peer-gate proof and the wire delivery behavior need distinct
bounded assertions) and `test_close_release_verified_against_path_state`
(the Python 3.12 pathlib method delegates through
`stat(follow_symlinks=False)`, so the fixture that hooked `os.lstat` missed
the cleanup call and left no metadata fault to verify). Two independently
reviewed scoped repairs exist: `rerank-hosted-peer-fixture` (implementation
`97350b94a2b6b0e7a8900fc201977bb8a39b945a`, report
`8ea8d02db989b551792635f6f86ef470a2a8d168`, function body SHA-256
`fed9d1899c9fe2167ddd9ae3623d36db38bb3c04c627fcc253b0a2fff715c415`) and
`rerank-hosted-release-fixture` (implementation
`e66c841da0945b03bfaf11ca92f3b208f16bbd2a`, report
`f406b7802839aa4c55af73a3dabfa878ccb3799f`, function body SHA-256
`b33e9373bbb0f13e01b67813bcdcc8861cf248558edbad9d4918e00e324ddd8b`), both
bound by the receiving index with their exact group proofs and local
resolutions.

The transcript commit `b272be786e042bd349d4306f2c4e85066e57ff88` is the sole
child of the round base and changes exactly the four transcript paths
(`oap/active`, the exact order under `oap/orders/`, the exact receiving
index under `oap/reviews/`, the byte-exact prior disposition
`oap/reviews/012-b-prior-disposition.json`), with bytes equal to the
strategic copies. The implementation commit
`715d029d19bb53cab910a5583ba26ff332e2c2b8` (implementation head) is the sole
child of the transcript and changes exactly one product path,
`tests/integration/test_rerank_local_transport.py`, to the exact approved
blob `6e49163982a6cbf594e433fb4aebef7d39097e70` (67,867 B, SHA-256
`fc61f0625a2307ac33f07404d3f0fe5ba36abc830479d90b4a74be76c88eb509`) from
preimage `3783abeb8af2880ab48d9662ae89486cc2e4bccd`. The approved test blob
is the combined transport suite: the two corrected fixture functions
(the peer fixture independently observes the exact early gate and the fixed
reply when received, while the normal client observes a bounded typed
failure when its write meets the early close; the cleanup fixture tests the
exact metadata observation that fails on demand, confirms the incomplete
release, and proves retained ownership and a successful retry after
observation recovers, with the verified different inode preserved) plus the
existing fifteen test functions unchanged. The reviewed product
implementation and the existing normal retained query are preserved
byte-exact: the implementation tree equals the verified product-only tree
`b0662d693600f88188ec1bfa590518ea0c62d717` modulo exactly the four 012-b
transcript paths and the five 012-a transcript paths, and the product-only
tree differs from the prior product tree
`5b633d029cdd1ab58185c1c9dcceb4e15db32844` by exactly that one test path.
No substitution, no test removal, no generated collateral and no workflow
change.

## Acceptance evidence

1. Reconciled the original control receipt (byte-exact, not replayed),
   current main `10cabfc868fe75bc0eb83defbf50c9af1bf20db5` and the unique
   open PR 14 at the exact 012-a report head
   `cb994c5e8f026d4aad6199afc77ae46a3b7ece83`; recorded the four
   byte-exact transcript paths as a single child of the round base
   (Verification item 2).
2. Staged the indexed regular test blob as the sole changed product path,
   recorded one implementation child of the transcript, and passed the
   exact transfer verifier including the preimage and full product tree
   comparison (Verification item 2).
3. Re-ran the complete scoped transport suite on Python 3.12 and 3.14
   (16 passed each) and the 198-test receiving proof on the product-only
   tree; the ordered suite inventory is preserved (ordered-subset
   assertions over the accepted 011-j collection and the 012 foundation
   collection, `previous_order_preserved: true`), with actual outcomes in
   Verification items 3-4. The hosted check on the new exact report head
   remains required before acceptance and is recorded by strategy after
   this response.
4. Committed the immutable SELF report as sole child of the implementation,
   verified the report-only ancestry and exact transfer (Verification
   item 5), and pushed to the existing PR 14 branch with the remote exact
   head and report bytes verified before the original response (Verification
   item 6). Merge is left to the strategic expected-head path after all
   required checks.

## Verification

Exact commands and results (implementation head
`715d029d19bb53cab910a5583ba26ff332e2c2b8`, transcript
`b272be786e042bd349d4306f2c4e85066e57ff88`, round base
`cb994c5e8f026d4aad6199afc77ae46a3b7ece83`):

1. GitHub reconciliation (before any mutation): `git fetch origin`;
   `origin/main` = `10cabfc868fe75bc0eb83defbf50c9af1bf20db5`;
   `gh pr view 14` = OPEN, head `oap/012-private-reranker-worker`
   `cb994c5e8f026d4aad6199afc77ae46a3b7ece83`, base main, mergeable
   MERGEABLE, no other open 012 PR; the original control receipt bytes
   verified (SHA-256 `b94726a0f6d8d49a2319aeaf9b94dcd7c1caeac8ea2b57b5d5ebf5f521656685`).
2. The independent canonical transfer verifier from the canonical
   repository root
   (`strategic=/home/janezp/codex-supervision/slaif-raggedized-helper`;
   `index="$strategic/workorders/012-b-hosted-transport-fixtures-index.json"`;
   `order="$strategic/workorders/012-b-hosted-transport-fixtures.md"`):
   `python3 -B /dev/shm/oap-012b-verify-transfer.py "$index" "$order"
   b272be786e042bd349d4306f2c4e85066e57ff88
   715d029d19bb53cab910a5583ba26ff332e2c2b8` exits 0 with
   `{"identifier": "012-b", "pr": 14, "premerge_main":
   "10cabfc868fe75bc0eb83defbf50c9af1bf20db5", "previous_report":
   "cb994c5e8f026d4aad6199afc77ae46a3b7ece83", "transcript":
   "b272be786e042bd349d4306f2c4e85066e57ff88", "implementation":
   "715d029d19bb53cab910a5583ba26ff332e2c2b8", "product_tree":
   "b0662d693600f88188ec1bfa590518ea0c62d717", "verified_test": {"path":
   "tests/integration/test_rerank_local_transport.py", "blob":
   "6e49163982a6cbf594e433fb4aebef7d39097e70", "bytes": 67867, "sha256":
   "fc61f0625a2307ac33f07404d3f0fe5ba36abc830479d90b4a74be76c88eb509",
   "preimage": "3783abeb8af2880ab48d9662ae89486cc2e4bccd"}}` —
   sole-parent topology (round base → transcript → implementation),
   transcript bytes equal to the strategic active/order/index/disposition
   copies, the exact preimage at the round base, the exact approved blob at
   the implementation and in the verified product tree with exact
   bytes/SHA-256 and regular 100644 mode, the product-only tree differing
   from the prior product tree by exactly the one test path, the original
   012-a transcript verified, product-only tree equality modulo the
   transcript paths, and a clean `git diff --check` base-to-implementation.
3. The complete scoped transport suite on both supported Python versions,
   from the canonical repository root
   (`proof_dir=$(mktemp -d /dev/shm/oap-012b-canonical.XXXXXXXX)`;
   `bash /dev/shm/oap-012b-two-python-proof.sh "$index"
   "$proof_dir/transport.json"`) exits 0. The product-only tree
   `b0662d693600f88188ec1bfa590518ea0c62d717` was archived to a private
   0700 `/dev/shm` scratch; the full
   `tests/integration/test_rerank_local_transport.py` suite (16 tests) ran
   under the locked local Python 3.12 fixture
   (`/dev/shm/oap-r312.0zXFK59a/env/bin/python`, 3.12.15) with
   `16 passed in 10.73s` and under the repository `.venv` Python 3.14.4
   with `16 passed in 10.81s`, each single-threaded (OPENBLAS/OMP threads
   1), wall 120 s, CPU 60 s, AS 1 GiB, one pinned core. Result
   `/dev/shm/oap-012b-canonical.1aTJ1lFf/transport.json` (681 B, SHA-256
   `004f030e919ef604a5668ac4bd1862a8c358e3086db5bddb099b7252737330c9`, at
   `2026-12-22T20:06:34.711743+00:00`): decision
   `QUALIFIED_EXACT_012_B_TRANSPORT_SUITE_BOTH_PYTHONS`, logs
   `py312/transport.log` (100 B, SHA-256
   `e0939c49982689fba3d7ec1b9468c6cdf9f73948e3840403b02730e871874e8c`) and
   `py314/transport.log` (100 B, SHA-256
   `a4ba425c20f1f98ec9cf079bfd8a532139c0cf470af932a839fc1eba37cffa21`),
   `baseline: NOT_RUN`, `DHA: NONE`. Both corrected fixtures pass on both
   versions: the exact early-gate refusal and fixed reply are observed
   independently by the peer fixture, and the metadata-observation
   cleanup fixture observes the failed-on-demand observation, the
   incomplete release, retained ownership and the successful retry on the
   locked 3.12 fixture where the old hook-based observation failed.
4. The 198-test receiving proof,
   `python3 -B /dev/shm/oap-012-proof-receiving.py "$index"
   "$proof_dir/receiving.json"` (the script pins its audit collector and
   fixture runtime to `Path.cwd()`, so the exact command ran with the
   strategic root as CWD; all other paths in the script are absolute),
   exits 0 in 131 s wall. The reviewed tree was archived from the canonical
   repository, every indexed object verified byte-exact, and the bounded
   synthetic gate ran under the supplied portable fixture environment
   sourced from `/dev/shm/oap-011-focus-runtime.sh`. Result
   `/dev/shm/oap-012b-canonical.1aTJ1lFf/receiving.json` (6,084 B, SHA-256
   `028750e099d6ec990fce32ba16f25aa87db78a46adf0b02a4e5c95306a3bcbf9`, at
   `2026-12-22T20:08:54.432694+00:00`): decision
   `QUALIFIED_COMPLETE_012_RECEIVING_TREE`, product tree
   `b0662d693600f88188ec1bfa590518ea0c62d717`, `group_count` 23,
   `tests_total` 198, `required_skips` 0, `previous_order_preserved:
   true`, `baseline: NOT_RUN`, `DHA: NONE`. Ordered collection inventories
   on the transfer: 1,684 unit A (digest
   `ae7635c8b5597af1d29ae80f282d13074298140700d3322c9d0a04e20681fec0`,
   byte-equal to the 011-j recorded inventory), 2,184 unit B (digest
   `d2df12ee6ef9e6df77938ef48402a02f5868352a28bca0aa68bb257d91c40ede`) and
   1,440 integration (digest
   `e2a330072c7f05f1caa0cbc340e131b6df0659902807ec37c4aaa7521b929f34`),
   with the ordered-subset assertions holding over the accepted 011-j
   collection and the 012 foundation collection. Scoped Ruff over the
   scoped `.py` product objects under the same bounded profile:
   `All checks passed!` (19 B log, SHA-256
   `82b3e6a6c090a57601d22943bd23fca9218d1031dbe5a7b754092f9a156b4f18`,
   byte-equal to the strategic proof's lint log). Every group ran in the
   established box (wall 120 s, CPU 60 s, AS 1 GiB, one pinned core, four
   parallel groups, single-threaded environment, private 0700 `/dev/shm`
   scratch); observed group results, all passing:
   - unit group (`test_rerank_profile_readiness.py`,
     `test_rerank_request_ownership.py`, `test_rerank_result_ordering.py`,
     `test_rerank_wire.py`): 123 passed in 2.24 s
   - `test_rerank_bound_reference.py`: 4 passed in 1.32 s; 3 passed in
     0.72 s
   - `test_rerank_candidate_projection.py`: 4 passed in 32.10 s
   - `test_rerank_local_transport.py` (private AF_UNIX lifecycle including
     the two corrected hosted fixtures, open/close and exact-inode release,
     fault-and-retry setup state): 4 passed in 2.83 s; 4 passed in 4.93 s;
     4 passed in 0.78 s; 4 passed in 4.74 s
   - `test_rerank_normal_composition.py` (normal scoring path over the real
     private socket, policy-change zero-dispatch, empty-retrieval no
     per-query socket activity): 4 passed in 51.10 s; 4 passed in 18.54 s
   - `test_rerank_pair_admission.py` (native pair admission refusals):
     4 passed in 1.64 s; 4 passed in 1.86 s; 4 passed in 2.56 s
   - `test_rerank_pair_operation_deadline.py` (absolute query end clipping
     the request budget): 4 passed in 1.66 s; 4 passed in 0.75 s;
     1 passed in 1.96 s
   - `test_rerank_pair_request.py` (source-owned request, over-limit and
     late-result refusals before any wire result): 4 passed in 50.51 s;
     1 passed in 2.21 s
   - `test_rerank_retained_query_kernel.py` (ordered result composition,
     policy-change zero-dispatch, pin-loss no-dispatch, explicit
     rrf-only degradation and refusals): 4 passed in 30.09 s; 4 passed in
     31.61 s
   - compatibility trio (preserved original evidence oracles):
     `test_enriched_snapshot_query_composition.py` 4 passed in 46.26 s;
     `test_rerank_parity_composition.py` 1 passed in 0.43 s;
     `test_contextual_comparison_run.py::test_matched_evaluation_fixture`
     1 passed in 27.26 s
   No nonpass, skip, pending or blocked result in scope; no scope limit
   (wall/CPU/AS) was reached in any group.
5. Report-only ancestry (verified after this report commit, before the
   push and the original response): this report commit changes only
   `oap/reports/012-b-hosted-transport-fixtures.md` with the implementation
   head as sole parent, and
   `python3 -B /dev/shm/oap-012b-verify-transfer.py "$index" "$order"
   b272be786e042bd349d4306f2c4e85066e57ff88
   715d029d19bb53cab910a5583ba26ff332e2c2b8 --report <report commit>`
   exits 0 with the report topology declaration and report bytes recorded.
6. Remote publication (verified after the push, before the original 012-b
   response owned by the existing coordinator): the branch push carries
   the transcript, implementation and report to PR 14; the remote branch
   head and PR 14 `headRefOid` equal the report commit; the remote report
   bytes equal the local bytes; the report commit changes only its exact
   report path with the implementation head as sole parent. The report
   cannot certify the future hosted checks on the report head; a separate
   post-publication receipt records the observed post-push facts and
   strategic review records the required-check outcome on the exact current
   head.

## Strategic independent evidence

Cited as received and not re-derived here: the combined independent proof
`audit/contextualization-order-preparation/Root-012-b-exact-receiving-proof.json`
(6,106 B, SHA-256
`a5da2b31f68bf9b99acc2b02aed4c6c019e6ad49f2a06870386e83775d169869`) and the
cross-runtime proof
`audit/contextualization-order-preparation/Root-012-b-exact-two-python-proof.json`
(681 B, SHA-256
`7556c658d1c8404c4fad513c0e895863335d37e37eddc1f947724dd1e12f74cd`), both
bound by the receiving index together with the verified product tree
`b0662d693600f88188ec1bfa590518ea0c62d717`, the twelve bound donor reports
and the two hosted fixture repair lanes with their exact group proofs.

## Documentation impact

The unchanged operator documentation (`docs/reranker.md`, 18,480 B,
SHA-256 `52c366b557b80b8332d981da6162feb76400c03a1c4cb6a4442714c32c15f16e`)
describes the reviewed product scope; no documentation path changed in this
round and no implemented command, measured performance, license clearance
or readiness claim is added beyond the bounded synthetic evidence above.
The hosted failure, the exact reviewed fixture repair and the verified
proofs are recorded in this immutable report.

## DHA and boundaries

Decision: NONE as declared by the order; no CRIT entry was appended or
reported and no register entry loaded. Preserved resources: unrelated
worktrees and branches, private configuration, the cached strategic
fixtures and all prior transcript bytes. No merge performed, no
auto-merge, no release/tag/deploy, no model/provider/profile change, no
nested agents, no live model requests, no real corpus, GPU or hardware
access: RERANK-01, V100-MEM-01 and the representative baseline remain
NOT_RUN. All execution is synthetic and offline on owned disposable
fixtures.

## Limitations and remaining work

No failures, skips or blockers in scope: the only negative witnesses are
the deliberate bounded refusal and fault tests above, all of which refused
or failed as required and passed. The hosted required-check state at
publication: the exact prior run `51144855523` attempt 1 on the 012-a
report head is the recorded failure disposition received in this round,
and the hosted check on the new exact report head remains required before
acceptance; the implementation-head CI outcome and the report-head run are
recorded by strategy after this response. Actual GPU/model execution,
installed services, real corpus, output redistribution, releases and
deployments remain outside this order and NOT_RUN. OK signals publication,
not acceptance or merge readiness.
