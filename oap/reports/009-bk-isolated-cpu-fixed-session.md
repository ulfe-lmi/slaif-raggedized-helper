# OAP Coding Report — 009-bk

Identifier: 009-bk
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 11
Branch: oap/009-evaluation-baseline
Base branch: main
Implementation head SHA: 78a8e617d2335cc90c84cc47a9fc9792d02405c8
Report publication commit: SELF

## Work and scope

Exact Root FINAL order 009-bk (AMEND_EXISTING_PR on PR 11, round base
75a1f9a9060a2bf1b026bcd9dda3ce1b7f4cf698 — the 009-bj report head whose
bound prior resolution (SHA-256
0d1b5051480aca5a70906017ebc87eebd323b03eeb3dc39c29dbef05c7306040, 3,462 B)
recorded ACCEPT_EXACT_RECEIVING_SCOPE_CONTINUATION_ONLY for GitHub run
50713646250 attempt 1: all five required jobs and every expected step
passed, with 1,446 + 2,010 exact ordered units and 1,016 integration
marks on both Products; remote main
5a7b41cc512cf883b5b2cb92d87554b4d24e685b).

GitHub reconciliation before any edit: PR 11 is the unique open non-draft
PR with head branch oap/009-evaluation-baseline at exactly the round base
(headRefOid 75a1f9a9060a2bf1b026bcd9dda3ce1b7f4cf698, state OPEN,
mergeable MERGEABLE, base main, no auto-merge request); the remote branch
ref and local HEAD both equaled the round base. The working tree carried
only the approved control paths (oap/active exactly 7 B "009-bk" + LF
from "009-bj", and the new untracked order byte-identical to the
strategic workorders copy, SHA-256
4290e776fdf5aaee90a136c6f1985f3936b9fb879c455ae9347f01af39349be4, 4,748 B).
The bound receiving index was copied byte-exact to
oap/reviews/009-bk-isolated-cpu-fixed-session-index.json (SHA-256
42aa658b764bde7c2ced49d2a1688ecf2e2854c853e9bd25c70f0cfe2247ad90, 39,774
B, binding the two exact product objects with their preimages and all
137 protected receiving preimages) and the prior resolution to
oap/reviews/009-bk-prior-resolution.json (SHA-256
0d1b5051480aca5a70906017ebc87eebd323b03eeb3dc39c29dbef05c7306040, 3,462
B). The bound preview script SHA-256
f5c9dc48c2d3a3dcc4513c9bb2346758474b7a86aedd4bc366f7f5d000ed8a5d, the
bound exact checker SHA-256
3d9455c57fd0448460eb9461aa5ae5cf8a84cd6f7ff2194ce03ac93f6618c175 and the
bound preview log SHA-256
71f1268139e8efb7df11333aceeb443180708721382c2a64921360b95630c32c all
matched their ordered SHA-256 before any mutation.

The exact local donor identity (independent local donor review and exact
receiving proof per order provenance I):

- PAR-009-ISOLATED-CPU-FIXED-SESSION-A, worktree
  /home/janezp/codex-supervision/slaif-raggedized-helper/worktrees/slaif-raggedized-helper-isolated-cpu-fixed-session
  (branch oap/parallel-009-isolated-cpu-fixed-session): donor base
  7fbc0cd120b3e3a0441e99204169a38b942f3d02 equal to the effective base
  (no preparation heads), implementation
  af8ccd6b4a4775f6dfcf62127e6253dfba681b08, report-only child
  f040c057ef71e7bb46c5877562524a86795bea54; donor report
  oap/parallel/reports/PAR-009-ISOLATED-CPU-FIXED-SESSION-A.json
  (SHA-256 404984beb6b58a38ee5885a388baf731b563b63f24b75a74fbc14f215aff482b,
  result COMPLETE, report publication SELF, implementation head
  af8ccd6b4a4775f6dfcf62127e6253dfba681b08); donor order
  oap/parallel/orders/PAR-009-ISOLATED-CPU-FIXED-SESSION-A.md
  (SHA-256 87b6945046dfa32663618f16425b06c1f27aca4328d8c5daad18876285df6421);
  bound local resolution
  audit/009-isolated-cpu-fixed-session-local-resolution.json, 7,993 B,
  SHA-256 6ae471635e790c9a2b8a679e7377fcdceae9adba7d832154e5e242415cf9a79e
  (decision APPROVE_EXACT_PRODUCT_OBJECTS_AS_CONDITIONAL_RECEIVING_INPUTS).

Three linear single-parent commits: transcript-first four-path commit
b8ec2c56a933f60d2b2fd2ca51bc631fe0fce95a (exact order, oap/active 009-bj
to 009-bk, bound index and prior resolution, all byte-verified),
implementation two-path commit 78a8e617d2335cc90c84cc47a9fc9792d02405c8
(only the two ordered product paths — exact content transfer of the
reviewed donor's implementation objects, canonical donor ancestry
retained, no donor ancestry adopted), and this report-only child. The
transfer scope:

- src/slaif_raggedized_helper/isolated_cpu_embedding.py, mode 100644, blob
  be1c3ee5be97d8b76a26b560099f6b654f16edd3, 28,624 B, SHA-256
  8e19a07438a617496701b55bc902a254059d9fdc57243e47c4f8f8d74e508a56
  (replaces preimage blob 9a3b01a8fc1f8f6f8b1d11cecc9bf576d4746bfe,
  24,284 B, SHA-256
  b2295535cc8ab3d1f7644fe42efa6a00210e9372eebc9710323c5f3575bc458a).
- tests/unit/test_isolated_cpu_embedding.py, mode 100644, blob
  4309c18b132533f083f5bdb5dc20d65d94326458, 57,540 B, SHA-256
  56864e28053a2feb21613b5fcbc35f7e0dc2fe1eb181ba863c7d079a86da0e79
  (replaces preimage blob 85e42dfa67a418420174aeaf3edb711584a72d6f,
  21,515 B, SHA-256
  d93fdc8a7e51fce1ded31e3f6bb64eea8128f8c45db37123e59aef8516bc21c1).

## Acceptance evidence

1. The two exact reviewed product objects for the genuine fixed isolated
   CPU session were received. The received private fixed entry
   `_enter_fixed_end(op_end)` on the exact `IsolatedCPUEmbeddingSession`
   owner shares the ordered entry body `_enter_body` with the preserved
   ordinary `__enter__`, so the existing public path remains compatible:
   the caller's original exact finite float monotonic end with
   0 < remaining <= 30 seconds is admitted on the first owned
   observation, then observed before the genuine staging, immediately
   after the genuine stage entry returns, at each genuine child
   allocation boundary while the allocated bare object is still local
   and owns nothing, after each genuine tokenizer and CPU worker fixed
   start return with the same original end passed unchanged while the
   child owners retain their earlier local startup and lifetime caps,
   and after the genuine `cpu_execution_contract._record` including the
   real bridge reads before the open state becomes usable; the fixed
   route adopts the exact owner on the session inside its startup guard
   before the actual startup call and keeps that same holder across the
   successful return, preserves the actual earlier child budget, and
   keeps a still-owned child's existing pending and retained stage
   behavior through the known release, while the known resource-free
   classification releases the stage only inside the actual fixed
   startup transition. Proof: the 107 focused canonical units passed
   (56 isolated units including the 16 fixed-entry cases plus 51
   unchanged resident query units); the independent owned phase proof
   observed the fixed ordinary refusal (invalid-end: owned phases `[]`,
   SessionRefused, known_release=True), the late stage entry return
   (stage: owned phases `['stage']`), the late tokenizer return
   (tokenizer: `['stage', 'tokenizer']`), the late worker return
   (worker: `['stage', 'tokenizer', 'worker']`), the late record
   (identity: `['stage', 'tokenizer', 'worker', 'identity']`), the late
   tokenizer allocation (tokenizer-allocation-late: `['stage']`) and the
   late worker allocation (worker-allocation-late: `['stage',
   'tokenizer']`), every case SessionRefused with pending=False
   stage_retained=False token_owner_retained=False
   worker_owner_retained=False; the identity-interruption and success
   cases each reached the full phase sequence `['stage', 'tokenizer',
   'worker', 'identity']` with known_release=True; and the eight
   independent handoff interruption observations (tokenizer and worker,
   each at the adoption boundary, the actual call before its first
   instruction, the partial initialization after the genuine first
   assignment, and the returned startup handoff) each preserved the
   first interruption identity with live_child=False
   session_holds_child=False stage_retained=False pending=False.
2. The physical bridge digest of isolated_cpu_embedding.py moved from
   b2295535cc8ab3d1f7644fe42efa6a00210e9372eebc9710323c5f3575bc458a to
   8e19a07438a617496701b55bc902a254059d9fdc57243e47c4f8f8d74e508a56, and
   the full source-derived CPU worker identity, resident query source
   hash and every other bridge component remain byte-bound: the bound
   bridge proof over the round-base checkout and the receiving tree
   verified the bridge dictionary against the physical file digests,
   the unchanged `worker._code_identity()`, the unchanged
   `query._source_hash()`, and the sole differing bridge key
   `isolated_cpu_embedding.py`.
3. The exact transcript and implementation topology was verified with
   the indexed checker (exit 0, recorded below), and the exact scoped
   units, independent owned phase and interruption proofs, scoped
   one-core Ruff and unchanged ordered native collection reproduced:
   1,462 Group A nodes (SHA-256
   4b7c4cc38115da929d1027226dbce01b33bd4210ada4a8bf3dde72d16a4867cc,
   exactly the 16 additive fixed-entry nodes over the prior 1,446) plus
   2,010 Group B nodes (SHA-256
   bb34bc50bd8b607a4da16b63606c2a490c26ea2fe0ced960f7923bb6dbdf45b1, no
   additions) and 1,016 native integration nodes byte-identical to the
   bound inventory (SHA-256
   69419fb5b3c10fd6f3a0089ee05600249c4c50e5479b63b5515bbe39fef6edd3).
   Both Products must pass the exact ordered 1,462 + 2,010 units and
   1,016 integration marks; all five hosted required jobs and every
   expected step at the exact report head are PENDING at publication
   (not certified by this report) and are recorded for the separate
   post-publication receipt and strategic review.
4. The strongest reason to withhold larger acceptance, recorded as
   ordered: the genuine stages use owned synthetic inputs and test-owned
   child seams; the real resident wrapper, named command, installed
   resources and representative evaluation require separate evidence.

## Verification

Local receiving preview (bounded, synthetic, offline): the bound
preview.sh (SHA-256
f5c9dc48c2d3a3dcc4513c9bb2346758474b7a86aedd4bc366f7f5d000ed8a5d) with
receiving base 75a1f9a9060a2bf1b026bcd9dda3ce1b7f4cf698, canonical boxed
Python (repository venv Python 3.14.4), 0700 /dev/shm scratch with umask
077, TMPDIR inside the scratch and independent basetemps, every unit
under CPU60/AS1GiB/wall120/KILL5 (timeout -k 5 120 prlimit --cpu=60
--as=1073741824), one Ruff core (taskset to the lowest CPU affinity),
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1 and
pytest -o addopts= -p no:cacheprovider; exit 0 with the exact results
above (107 focused units passed in 4.32 s, scoped one-core Ruff "All
checks passed!", the eight owned phase cases, identity-interruption and
success as in criterion 1, the eight handoff interruption observations,
the partition inventories and the unchanged native collection in
criterion 3; reproduction log recorded locally, SHA-256
35517d0251629d7855ca9c947a413c5722cff769493c03191bed5d32ea2643cb, 4,678
B; identical to the bound preview log apart from the per-run scratch
directory name and wall-clock timing). The local donor's offline
isolated environment and the independent canonical boxed repetition are
recorded in the donor's review. Exact transfer checker on the real
commits (SHA-256
3d9455c57fd0448460eb9461aa5ae5cf8a84cd6f7ff2194ce03ac93f6618c175): exit
0, base 75a1f9a9060a2bf1b026bcd9dda3ce1b7f4cf698, transcript
b8ec2c56a933f60d2b2fd2ca51bc631fe0fce95a, implementation
78a8e617d2335cc90c84cc47a9fc9792d02405c8, index SHA-256
42aa658b764bde7c2ced49d2a1688ecf2e2854c853e9bd25c70f0cfe2247ad90, the
full donor chain (donor base, implementation, report-only child, donor
report COMPLETE/SELF/implementation head, donor order bytes, donor scope
exactly the two transfers plus the donor order), the two exact
implementation blobs and all 137 protected preimages byte-exact at the
round base and the implementation head (result recorded locally,
SHA-256 47b89a54dc080c3c061bad2562b9f695823f246551cbfadccaedc0feba71cfaf,
810 B). OAP scaffold: python3 -m unittest discover -s tests/oap ran 92
tests OK in 64.957 s; check_state reports ACTIVE 009-bk, declared
context 52,375 B, UNMEASURED exact model tokens, governance manifest
SHA-256
27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc. Mock/live
distinction: every local proof is synthetic owned fixture work with no
network, keys, GPU, model download or live model request; the native
test bodies and the 1,016 integration marks execute only in the fresh
hosted workflow on Python 3.12/3.14. No independent CI run exists at the
intermediate implementation head; the required hosted gate is observed
at the report head and is PENDING at publication. This report certifies
no future push, check or merge result; a separate post-publication
receipt and the strategic review record those facts.

## Documentation impact

No behavioral documentation changed: the received objects are private
under-construction modules and default-collected unit tests inside the
ordered two-path scope; the order's allowed paths contain no documents,
and no public command, interface or product behavior was introduced.

## DHA and boundaries

Order 009-bk declares Decision: NONE; no critical entry was appended and
no consequential D1 candidate is reported. Preserved resources: the
donor worktree and its full chain, the strategic home (workorders,
audit, parallel), all other worktree/branch state, the unrelated
working-tree files and the round base. No merge performed, no
auto-merge enabled, no release, tag or deployment; protected resources,
installed hardware, production and baseline remain outside this order.
Baseline NOT_RUN; whole 009 PARTIAL; DHA NONE.

## Limitations and remaining work

The exact report-head CI is PENDING at publication (all five hosted
required jobs and every expected step, ordered 1,462 + 2,010 units and
1,016 integrations per Product), recorded for the separate
post-publication receipt and strategic review; no local native or
integration execution was performed. Resident owner construction and
entry, actual manifest and selected-resource command orchestration,
deployed runtime, installed resources and representative evaluation
remain separately gated. No failures, skips, scope deviations or
deviations from the bound bytes occurred in this round.
