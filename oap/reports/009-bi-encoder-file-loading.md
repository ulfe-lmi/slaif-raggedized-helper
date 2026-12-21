# OAP Coding Report — 009-bi

Identifier: 009-bi
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 11
Branch: oap/009-evaluation-baseline
Base branch: main
Implementation head SHA: f0f0a87007657dfe9160f2a90eac8bb774c4cabf
Report publication commit: SELF

## Work and scope

Exact Root FINAL order 009-bi (AMEND_EXISTING_PR on PR 11, round base
a51cf1fa301ac39e940683a1a3cfc6e8e34196f3 — the 009-bh report head whose
bound prior resolution (SHA-256
1c0cdd7eb55597c0e0d7a7348d684e257ba1ba10a93d0b40cef7ad06208b9bd1, 3,406 B)
recorded ACCEPT_EXACT_RECEIVING_SCOPE_CONTINUATION_ONLY for GitHub run
46233660684 attempt 1: all five required jobs and every expected step
passed, with 1,446 + 2,008 exact ordered units and 1,016 integration
marks on both Products; remote main
5a7b41cc512cf883b5b2cb92d87554b4d24e685b).

GitHub reconciliation before any edit: PR 11 is the unique open non-draft
PR with head branch oap/009-evaluation-baseline at exactly the round base
(headRefOid a51cf1fa301ac39e940683a1a3cfc6e8e34196f3, state OPEN,
mergeable MERGEABLE, base main, no auto-merge request); the remote branch
ref and local HEAD both equaled the round base. The working tree carried
only the approved control paths (oap/active exactly 7 B "009-bi" + LF
from "009-bh", and the new untracked order byte-identical to the
strategic workorders copy, SHA-256
219e643104ae0ec56d9c01e8674a6f10056cf36db89c024803e0ffe2a56301e4, 4,597 B).
The bound receiving index was copied byte-exact to
oap/reviews/009-bi-encoder-file-loading-index.json (SHA-256
5077e129c57378817209de41471c458889438c4f456a2cfad3748dc7620aa498, 35,911
B, binding all 128 receiving preimages) and the prior resolution to
oap/reviews/009-bi-prior-resolution.json (SHA-256
1c0cdd7eb55597c0e0d7a7348d684e257ba1ba10a93d0b40cef7ad06208b9bd1, 3,406
B). The bound preview script SHA-256
31dc56c5d5069cdc5d7d7f16497760be3ee049cec526527facea48e3e0f49b61, the
bound exact checker SHA-256
c9c37685e34eb4e74ee8a5471e7daea8dab205535e21acc592956336dd10e296 and the
bound preview log SHA-256
6f59311aa564826ee5e6f1d725e14c8cb96d53be6f709642468ff4d366a27c02 all
matched their ordered SHA-256 before any mutation.

The exact local donor identity (independent local donor review and exact
receiving proof per order provenance I):

- evaluate-encoder-file-loading, worktree
  /home/janezp/codex-supervision/slaif-raggedized-helper/worktrees/slaif-raggedized-helper-evaluate-encoder-file-loading:
  donor base 7fbc0cd120b3e3a0441e99204169a38b942f3d02, two exact clean
  local preparation merges 8b1a7e6fa47e64be8ea684861a8b197195773151 (tree
  b78e2142, merging accepted PAR-009-EVALUATE-ENCODER-DECLARATION-A
  implementation f7daac7e9717b5e250d38e9241962e85cb0c09c1) and
  92a0e76ae43e6dd8f4e00b6c6abc9336f22ba0de (tree 859a1cc8, effective
  base, merging accepted PAR-009-EVALUATE-ENCODER-INPUT-FILE-A
  implementation 472170d150aea8a190b73c7393a209307db4d377), implementation
  8872f73b2959e46112ab5053affaa4bf1ce499f2, report-only child
  3e4d712b605829abcc45b5a02850c05b4d463f27; donor report
  oap/parallel/reports/PAR-009-EVALUATE-ENCODER-FILE-LOADING-A.json
  (SHA-256 e1ab2b6e68a413a65226f28df758dded33045b4794237372d8e59021abd1a8b3,
  result COMPLETE, report publication SELF, implementation head
  8872f73b2959e46112ab5053affaa4bf1ce499f2); donor order
  oap/parallel/orders/PAR-009-EVALUATE-ENCODER-FILE-LOADING-A.md
  (SHA-256 427695c92e9184a17d0a556913e5fc0b304ef9da68b29ce90ac896cbd3ecfea6);
  bound local resolution
  audit/009-evaluate-encoder-file-loading-local-resolution.json, 6,289 B,
  SHA-256 e0ba850d39da882ed9dd8767fd3d6be5127e9c0708d15406ff4a156f2841ba92
  (decision APPROVE_EXACT_PRODUCT_OBJECTS_AS_CONDITIONAL_RECEIVING_INPUTS).

Three linear single-parent commits: transcript-first four-path commit
511e70b9de034780df1da10a27106f75abbbc459 (exact order, oap/active 009-bh
to 009-bi, bound index and prior resolution, all byte-verified),
implementation two-path commit f0f0a87007657dfe9160f2a90eac8bb774c4cabf
(only the two ordered product paths — exact content transfer of the
reviewed donor's implementation objects, canonical donor ancestry
retained, no donor ancestry adopted), and this report-only child. The
transfer scope:

- src/slaif_raggedized_helper/private_evaluate_encoder_input.py, mode
  100644, blob 781ea9a13e8dcd178c68c9e813bdc1ddc6b5d094, 10,267 B,
  SHA-256 780d9f3fcc02bf0a5a5c79d8366297af2bad1f6b20f1d22d427a939e22ce41c9
  (additive; absent at base, donor effective base and transcript).
- tests/unit/test_private_evaluate_encoder_input.py, mode 100644, blob
  573fff2fe5360d5e4875953e92080dde71ed5b9f, 18,629 B, SHA-256
  d1794c13618262d5528bf06add3074d72ec73d5525fe7a01dc87ad9a410d482e
  (additive; absent at base, donor effective base and transcript).

## Acceptance evidence

1. The exact named encoder file-loader objects were received. The
   received private bounded entry `load(named_declaration, end)` uses the
   exact `private_evaluate_declaration.NamedDeclaration` as the sole
   encoder path authority under the caller's one exact finite float
   original monotonic end; the cooperative admission keeps 0 < remaining
   <= 30 seconds before any file work inside the one fixed content-free
   `EncoderInputLoadingError` boundary. The genuine bounded reader acquires
   the declaration bytes with the exact kind `encoder_declaration` over
   the sole named encoder path, the genuine pure encoder declaration parser
   runs exactly once over the actual admitted bytes, and the sole exact
   kind `embedding_manifest` read uses the admitted manifest path, all
   under the identical original end, with the same end observed after the
   actual first read and release, after the actual parse, and after the
   actual second read and release before any result; the closed immutable
   non-disclosing `EncoderInput` binds the exact admitted
   `EncoderDeclaration` with its parsed nominal owner types and the exact
   raw manifest bytes intact. Proof: the ten focused canonical units
   passed, and the independent owned phase proof observed the actual late
   declaration (declaration-late: owned phases
   `['encoder_declaration']`, refused), the actual late manifest result
   (manifest-late: owned phases `['encoder_declaration', 'parse',
   'embedding_manifest']`, refused), the fixed ordinary refusal
   (invalid-end: owned phases `[]`, refused), the preserved first
   interruption (parse-interruption: owned phases `['encoder_declaration',
   'parse']`, refused), and no semantic manifest, staging or process work
   in any case (success: owned phases `['encoder_declaration', 'parse',
   'embedding_manifest']`, usable). The two cap overflow tests show zero
   later work at the corresponding gate (oversized-declaration: owned
   phases `['encoder_declaration']`, refused; oversized-manifest: owned
   phases `['encoder_declaration', 'parse', 'embedding_manifest']`,
   refused), and the earlier donor-verified cap-plus-one fixtures refuse at
   zero leaf opens and zero payload reads under the received reader.
2. The exact receiving topology was verified with the indexed checker.
   The bound exact checker (SHA-256
   c9c37685e34eb4e74ee8a5471e7daea8dab205535e21acc592956336dd10e296)
   exited 0 on the exact transcript, implementation and report-only
   topology, both donor preparation trees and the full donor chain (donor
   base, both preparation heads, effective base, implementation,
   report-only child, donor report result COMPLETE/SELF/implementation
   head, donor order bytes, donor scope exactly the two transfers plus the
   donor order), the two additive product files and all 128 protected
   preimages byte-exact at the round base and the implementation head.
   The bounded receiving preview against base
   a51cf1fa301ac39e940683a1a3cfc6e8e34196f3 reproduced ten focused
   canonical-boxed tests (10 passed in 2.06 s), the eight independent
   owned cases as in criterion 1, scoped one-core Ruff clean ("All checks
   passed!"), and the unchanged ordered native collection: 1,446 Group A
   nodes (byte-identical to the bound inventory, SHA-256
   385e32845b3722220a71210ee1e9236443bafda6f72fbeb64f17066fa1a101f3, no
   additions) plus 2,010 Group B nodes (SHA-256
   bb34bc50bd8b607a4da16b63606c2a490c26ea2fe0ced960f7923bb6dbdf45b1,
   exactly the two additive nodes) and 1,016 native integration nodes
   byte-identical to the bound inventory (SHA-256
   69419fb5b3c10fd6f3a0089ee05600249c4c50e5479b63b5515bbe39fef6edd3).
   Both products must pass the exact 1,446 + 2,010 ordered units and
   1,016 integration marks; all five hosted required jobs and every
   expected step at the exact report head are PENDING at publication (not
   certified by this report) and are recorded for the separate
   post-publication receipt and strategic review.
3. The strongest reason to withhold larger acceptance, recorded as
   ordered: the bounded owned loading evidence holds raw bytes and nominal
   records; real resources, manifest semantics, measured startup, named
   command, installed runtime and representative evaluation require
   separate evidence.

## Verification

Local receiving preview (bounded, synthetic, offline): the bound
preview.sh (SHA-256
31dc56c5d5069cdc5d7d7f16497760be3ee049cec526527facea48e3e0f49b61) with
receiving commit a51cf1fa301ac39e940683a1a3cfc6e8e34196f3, canonical boxed
Python (repository venv Python 3.14), 0700 /dev/shm scratch with umask
077, TMPDIR inside the scratch and independent basetemps, every unit under
CPU60/AS1GiB/wall120/KILL5 (timeout -k 5 120 prlimit --cpu=60
--as=1073741824), one Ruff core (taskset to the lowest CPU affinity),
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1 and
pytest -o addopts= -p no:cacheprovider; exit 0 with the exact results
above (reproduction log recorded locally, SHA-256
0e5c95660b1758140a71b447c6a754a8b80a7d673cb2029dbbe7a79b4d71c977, 1,536 B;
identical to the bound preview log apart from the per-run scratch
directory name and wall-clock timing). The local donor's offline isolated
environment and the independent canonical boxed repetition are recorded in
the donor's review. Exact transfer checker on the real commits (SHA-256
c9c37685e34eb4e74ee8a5471e7daea8dab205535e21acc592956336dd10e296): exit
0, base a51cf1fa301ac39e940683a1a3cfc6e8e34196f3, transcript
511e70b9de034780df1da10a27106f75abbbc459, implementation
f0f0a87007657dfe9160f2a90eac8bb774c4cabf, index SHA-256
5077e129c57378817209de41471c458889438c4f456a2cfad3748dc7620aa498, two
exact implementation blobs and 128 protected preimages (result recorded
locally, SHA-256
60635e0fc70c6b4d231f1d0127c9f1baebb58069568672e08a0b958256a58fe5, 826 B).
OAP scaffold: python3 -m unittest discover -s tests/oap ran 92 tests OK
in 64.964 s; check_state reports ACTIVE 009-bi, activation matching
current governance, declared context 52,064 B, UNMEASURED exact model
tokens, governance manifest SHA-256
658fe7f9b00a14d1098fcb1c098a4a8cf79ce883efda0a8e88e26ad590159d90. Mock/live
distinction: every local proof is synthetic owned fixture work with no
network, keys, GPU, model download or live model request; the native test
bodies and the 1,016 integration marks execute only in the fresh hosted
workflow on Python 3.12/3.14. No independent CI run exists at the
intermediate implementation head; the required hosted gate is observed at
the report head and is PENDING at publication. This report certifies no
future push, check or merge result; a separate post-publication receipt
and the strategic review record those facts.

## Documentation impact

No behavioral documentation changed: the received objects are private
under-construction modules and default-collected unit tests inside the
ordered two-path scope; the order's allowed paths contain no documents,
and no public command, interface or product behavior was introduced.

## DHA and boundaries

Order 009-bi declares Decision: NONE; no critical entry was appended and
no consequential D1 candidate is reported. Preserved resources: the
donor worktree and its full chain, both preparation trees, the strategic
home (workorders, audit, parallel), all other worktree/branch state, the
unrelated working-tree files and the round base. No merge performed, no
auto-merge enabled, no release, tag or deployment; protected resources,
installed hardware, production and baseline remain outside this order.
Baseline NOT_RUN; whole 009 PARTIAL; DHA NONE.

## Limitations and remaining work

The exact report-head CI is PENDING at publication (all five hosted
required jobs and every expected step, ordered 1,446 + 2,010 units and
1,016 integrations per Product), recorded for the separate
post-publication receipt and strategic review; no local native or
integration execution was performed. Actual named command dispatch and
manifest semantic admission, runtime and source authorization, installed
resources and representative evaluation remain separate gates. No
failures, skips, scope deviations or deviations from the bound bytes
occurred in this round.
