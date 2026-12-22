# OAP Coding Report — 012-a

Identifier: 012-a
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 14
Branch: oap/012-private-reranker-worker
Base branch: main
Round base commit: 10cabfc868fe75bc0eb83defbf50c9af1bf20db5
Transcript commit: 84e613da72635c1af4637074bc4a1b49d9b20285
Implementation head SHA: 3eb7baa84229580219bf0aa4fba7f1c96a694160
Report publication commit: SELF

## Work and scope

Order 012-a (FINAL, PR mode CREATE_NEW_PR) receives the reviewed bounded
private reranker worker and the normal owned retained-query software path on
the single 012 development PR, over the exact merged 011 base
`10cabfc868fe75bc0eb83defbf50c9af1bf20db5` (the PR 13 merge commit). GitHub
was reconciled before any mutation: PR 13 (011) reports MERGED, no open PR
before this round, no `oap/012*` remote ref, and `origin/main` verified equal
to the ordered base. The canonical checkout workspace carried only the
activated order bytes at round start: `oap/active` modified `011-j` to
`012-a`, the untracked exact order under `oap/orders/` and the byte-exact
prior resolution under `oap/reviews/`; the exact receiving index was copied
from the strategic workorders source with SHA-256 unchanged. Declared order
hashes verify: Architecture SHA-256
`4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a` equals
`sha256sum` of `ARCHITECTURE.md` at the round base, and Governance SHA-256
`27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc` equals
`sha256sum` of `oap/governance/MANIFEST.json` and the manifest reported by
`python3 oap/bin/check_state.py --repo-root .` (state ACTIVE, active
`012-a`, report None, `activation_matches_current_governance: true`). The
prior resolution `workorders/011-resolution.json` SHA-256
`1a3c10f105e124f1703aad5cc12789f13a7fe38eb5b7976c6cbf5a66e1f7d711` and the
receiving index `workorders/012-a-private-reranker-receiving-index.json`
SHA-256
`04f3794ff05ffc9cb67b1e63f005cfe8b7eb551cfa6d207aa66dbe7520b1c950` both
match the order; the order bytes are byte-identical between the repository
and the strategy workorders source (SHA-256
`f9429dd330035ebae36ddc99f8a15bbad66b3f15c5c8a514f5e01d26049342fe`).

The sole external control wrapper had already consumed the official control
signal once for this identifier. The initial fresh wake landed outside the
canonical checkout (a detached worktree) and produced no 012 report and no
product mutation; this corrective startup resumed the same unfinished round
under the original identifier following the recovery rule (consumed signal,
no report: resume same round/PR, no replay). The signal was not re-read or
replayed, no new waiter or second reader was started, and the existing sole
canonical response wrapper for this identifier remains active.

The transcript commit `84e613da72635c1af4637074bc4a1b49d9b20285` is the sole
child of the round base and changes exactly the four transcript paths
(`oap/active`, the exact order under `oap/orders/`, the exact receiving index
under `oap/reviews/`, the byte-exact prior resolution
`oap/reviews/011-resolution.json`), with bytes equal to the strategic copies.
The implementation commit `3eb7baa84229580219bf0aa4fba7f1c96a694160`
(implementation head) is the sole child of the transcript and changes exactly
the 24 indexed product paths: 11 `src/slaif_raggedized_helper/` modules
(`raw_snapshot_query.py`, `rerank_bound_reference.py`,
`rerank_candidate_projection.py`, `rerank_local_transport.py`,
`rerank_pair_admission.py`, `rerank_pair_request.py`,
`rerank_profile_readiness.py`, `rerank_request_ownership.py`,
`rerank_result_ordering.py`, `rerank_wire.py`, `tokenizer_session.py`),
12 test modules (8 integration, 4 unit) and `docs/reranker.md`. Every staged
blob equals the index entry, the bound donor report commit and the verified
product tree `5b633d029cdd1ab58185c1c9dcceb4e15db32844`; the two pre-existing
paths carry their exact declared preimages (`raw_snapshot_query.py`
`33d0a88f0237`, `tokenizer_session.py` `ef068a733848`), the other 22 are new;
all 24 are regular 100644 blobs. No substitution, no test removal, no
generated collateral and no workflow change. The normal entry is the
package-owned retained rerank composition; CPU query encoding, exact admitted
source evidence, native pair admission and truthful readiness and fallback
semantics are preserved as reviewed.

## Acceptance evidence

1. Reconciled current main, clean canonical starting state, exact active
   receipt, committed 011 source proof (round base = the PR 13 merge commit
   containing the 011 reports) and the unique new 012 branch and PR 14 as
   described above; the exact strategic order, receiving index and prior
   resolution are recorded in a single transcript child of exact current
   main (Verification item 2).
2. The indexed regular blobs were staged without substitutions, tests
   removal, generated collateral or workflow changes and committed as a
   single child of the transcript; the independent canonical transfer
   verifier passed on both commits (Verification item 2), establishing the
   complete tree modulo the four exact transcript paths
   (`product-only tree equality` check of that verifier).
3. The exact bounded synthetic gate was re-run on the transfer using the
   supplied portable fixture environment (Verification item 3):
   `QUALIFIED_COMPLETE_012_RECEIVING_TREE`, 23 bounded groups, 198 tests,
   0 required skips, no nonpass, the prior accepted suite ordered inventory
   preserved (ordered-subset assertions over the accepted 011-j collection
   and the 012 foundation collection, `previous_order_preserved: true`), the
   private Unix-socket lifecycle and the original evidence oracles intact.
   The normal scoring path (8 cases over the real private socket), the
   configured labeled degradation witnesses and their source,
   authorization, pair-budget and correlation refusals (bound-reference,
   pair-admission, pair-request, retained-query-kernel and transport
   refusal groups) all ran as bounded passing tests; suite counts and
   timing per group are in Verification item 3, with no scope limit
   triggered.
4. The immutable SELF report is committed as sole child of the implementation
   with only its exact report path; the canonical transfer including report
   ancestry is verified before the push, and the exact remote head and
   report bytes are verified before the original response is sent once
   (Verification items 4-5). Merge is left to the authorized strategic
   expected-head path after all checks.

## Verification

Exact commands and results (implementation head
`3eb7baa84229580219bf0aa4fba7f1c96a694160`, transcript
`84e613da72635c1af4637074bc4a1b49d9b20285`, base
`10cabfc868fe75bc0eb83defbf50c9af1bf20db5`):

1. `python3 oap/bin/check_state.py --repo-root .` (canonical repo): state
   ACTIVE, active `012-a`, report None,
   `activation_matches_current_governance: true`, manifest
   `27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc`.
2. The independent canonical transfer verifier on both commits
   (`strategic=/home/janezp/codex-supervision/slaif-raggedized-helper`):
   `python3 -B /dev/shm/oap-012-verify-canonical-transfer.py
   "$strategic/workorders/012-a-private-reranker-receiving-index.json"
   "$strategic/workorders/012-a-private-reranker-worker.md"
   84e613da72635c1af4637074bc4a1b49d9b20285
   3eb7baa84229580219bf0aa4fba7f1c96a694160` exits 0:
   `{"identifier": "012-a", "base":
   "10cabfc868fe75bc0eb83defbf50c9af1bf20db5", "transcript":
   "84e613da72635c1af4637074bc4a1b49d9b20285", "implementation":
   "3eb7baa84229580219bf0aa4fba7f1c96a694160", "objects": 24, "product_tree":
   "5b633d029cdd1ab58185c1c9dcceb4e15db32844"}` — sole-parent topology,
   transcript bytes equal to the strategic order/active/index/resolution
   copies, each of the 24 product blobs equal at the implementation, at its
   bound donor report commit and in the verified product tree, exact
   preimages, exact bytes/SHA-256, regular 100644 modes, product-only tree
   equality modulo the four transcript paths, and a clean
   `git diff --check` base-to-implementation.
3. The exact bounded synthetic gate, self-contained per the order's command
   block (the fixture runtime is sourced from
   `/dev/shm/oap-011-focus-runtime.sh` through the bash command label, and
   the established collector is invoked at its absolute strategic audit
   path; the reviewed tree is archived from the canonical repository):
   `proof_dir=$(mktemp -d /dev/shm/oap-012-canonical-proof.XXXXXXXX)`;
   `python3 -B /dev/shm/oap-012-proof-receiving.py
   "$strategic/workorders/012-a-private-reranker-receiving-index.json"
   "$proof_dir/receiving-proof.json"` exits 0 in 132 s wall. Result
   `/dev/shm/oap-012-canonical-proof.DuKJmZrc/receiving-proof.json` (6,085 B,
   SHA-256 `b4a38aa8951f7c08cd658493ce50b5e33c1c95de01c76c0065eccb9f0f64051f`,
   at `2026-12-22T19:01:20.461054+00:00`): decision
   `QUALIFIED_COMPLETE_012_RECEIVING_TREE`, product tree
   `5b633d029cdd1ab58185c1c9dcceb4e15db32844`, `group_count` 23,
   `tests_total` 198, `required_skips` 0, `previous_order_preserved: true`,
   `baseline: NOT_RUN`, `DHA: NONE`. Ordered collection inventories on the
   transfer: 1,684 unit A (digest
   `ae7635c8b5597af1d29ae80f282d13074298140700d3322c9d0a04e20681fec0`,
   byte-equal to the 011-j recorded inventory), 2,184 unit B (digest
   `d2df12ee6ef9e6df77938ef48402a02f5868352a28bca0aa68bb257d91c40ede`,
   +123 = the four new unit suites) and 1,440 integration (digest
   `e2a330072c7f05f1caa0cbc340e131b6df0659902807ec37c4aaa7521b929f34`,
   +69 = the eight new integration suites). Scoped Ruff over all 24 `.py`
   product objects under the same bounded profile: `All checks passed!`
   (19 B log, SHA-256
   `82b3e6a6c090a57601d22943bd23fca9218d1031dbe5a7b754092f9a156b4f18`,
   byte-equal to the strategic proof's lint log). Every group ran in the
   established box (wall 120 s, CPU 60 s, AS 1 GiB, one pinned core, four
   parallel groups, single-threaded environment, private 0700 `/dev/shm`
   scratch); observed group results, all passing:
   - unit group (`test_rerank_profile_readiness.py`,
     `test_rerank_request_ownership.py`, `test_rerank_result_ordering.py`,
     `test_rerank_wire.py`): 123 passed in 2.27 s
   - `test_rerank_bound_reference.py`: 4 passed in 1.35 s; 3 passed in 0.75 s
   - `test_rerank_candidate_projection.py`: 4 passed in 31.22 s
   - `test_rerank_local_transport.py` (private AF_UNIX lifecycle, open/close
     and exact-inode release, fault-and-retry setup state): 4 passed in
     2.81 s; 4 passed in 4.99 s; 4 passed in 0.78 s; 4 passed in 4.73 s
   - `test_rerank_normal_composition.py` (normal scoring path over the real
     private socket, policy-change zero-dispatch, empty-retrieval no
     per-query socket activity): 4 passed in 51.16 s; 4 passed in 18.98 s
   - `test_rerank_pair_admission.py` (native pair admission refusals):
     4 passed in 1.63 s; 4 passed in 1.87 s; 4 passed in 2.55 s
   - `test_rerank_pair_operation_deadline.py` (absolute query end clipping
     the request budget): 4 passed in 1.55 s; 4 passed in 0.75 s; 1 passed
     in 1.95 s
   - `test_rerank_pair_request.py` (source-owned request, over-limit and
     late-result refusals before any wire result): 4 passed in 50.49 s;
     1 passed in 2.19 s
   - `test_rerank_retained_query_kernel.py` (ordered result composition,
     policy-change zero-dispatch, pin-loss no-dispatch, explicit
     rrf-only degradation and refusals): 4 passed in 30.09 s; 4 passed in
     31.57 s
   - compatibility trio (preserved original evidence oracles):
     `test_enriched_snapshot_query_composition.py` 4 passed in 46.22 s;
     `test_rerank_parity_composition.py` 1 passed in 0.43 s;
     `test_contextual_comparison_run.py::test_matched_evaluation_fixture`
     1 passed in 27.27 s
   No nonpass, skip, pending or blocked result in scope; no scope limit
   (wall/CPU/AS) was reached in any group.
4. Report-only ancestry (verified after this report commit, before the push
   and the response): the report commit changes only
   `oap/reports/012-a-private-reranker-worker.md` with the implementation
   head as sole parent, and
   `python3 -B /dev/shm/oap-012-verify-canonical-transfer.py
   "$strategic/workorders/012-a-private-reranker-receiving-index.json"
   "$strategic/workorders/012-a-private-reranker-worker.md"
   84e613da72635c1af4637074bc4a1b49d9b20285
   3eb7baa84229580219bf0aa4fba7f1c96a694160
   --report <report commit>` exits 0 with the report topology declaration
   and report bytes recorded.
5. Remote publication (verified after the push, before the original 012-a
   response): the branch push carries the transcript, implementation and
   report to PR 14; the remote branch head and PR 14 `headRefOid` equal the
   report commit; the remote report bytes equal the local bytes; the report
   commit changes only its exact report path with the implementation head as
   sole parent. `python3 oap/bin/oap.py verify-report --repo-root .
   --role CODING --identifier 012-a` exits 0 (all of the above plus the
   exact strategic activation bytes at the implementation).
6. Strategic independent evidence (distinct from the local runs above, cited
   as received and not re-derived here): the combined twelve-donor receiving
   proof `audit/contextualization-order-preparation/Root-012-exact-twelve-donor-receiving-proof.json`
   (SHA-256 `815e7cf130eb817064f147f713b332d6ae0c0569fb48152c713027557a10b88d`,
   6,119 B) bound by the receiving index, together with the verified product
   tree `5b633d029cdd1ab58185c1c9dcceb4e15db32844` and the twelve bound donor
   reports.

## Documentation impact

`docs/reranker.md` (18,480 B, SHA-256
`52c366b557b80b8332d981da6162feb76400c03a1c4cb6a4442714c32c15f16e`, received byte-exact from the verified product tree) is the
exact reviewed configuration and operator documentation: it records
configured, reachable and warmed readiness separately from hardware
qualification and describes only the already verified development behavior.
No other documentation changed; all module docstrings arrive as reviewed and
no implemented command, measured performance, license clearance or readiness
claim is added beyond the bounded synthetic evidence above.

## DHA and boundaries

Decision: NONE as declared by the order; no CRIT entry was appended or
reported and no register entry loaded. Preserved resources: unrelated
worktrees and branches, private configuration, the cached strategic fixtures
and all prior transcript bytes. No merge performed, no auto-merge, no
release/tag/deploy, no model/provider/profile change, no nested agents, no
live model requests, no real corpus, GPU or hardware access: RERANK-01,
V100-MEM-01 and the representative baseline remain NOT_RUN. All execution is
synthetic and offline on owned disposable fixtures. The report cannot
certify its future push or the future hosted checks on the report head; a
separate post-publication receipt records the observed post-push facts and
strategic review records the required-check outcome on the exact current
head.

## Limitations and remaining work

No failures, skips or blockers in scope: the only negative witnesses are the
deliberate bounded refusal tests above, all of which refused as required and
passed. Actual GPU/model execution, installed services, real corpus, output
redistribution, credential handling, releases and deployments remain outside
this order and NOT_RUN. The hosted required-check state at publication: the
implementation-head run on PR 14 (`51143650000`) shows the three OAP jobs
passed and the two Product jobs pending at report writing; the
implementation-head CI outcome and the report-head run are recorded by
strategy after this response. OK signals publication, not acceptance or
merge readiness.
