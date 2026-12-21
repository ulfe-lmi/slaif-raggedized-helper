# OAP Coding Report — 009-bh

Identifier: 009-bh
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 11
Branch: oap/009-evaluation-baseline
Base branch: main
Implementation head SHA: fb2843dd284d2b40cde732234dfc0b8f361e3e8e
Report publication commit: SELF

## Work and scope

Exact Root FINAL order 009-bh (AMEND_EXISTING_PR on PR 11, round base
7fbc0cd120b3e3a0441e99204169a38b942f3d02 — the 009-bg report head whose
bound prior resolution (SHA-256
4d560fd0b1be73ad8e43ed04d733c48ff02588dacf44d20df76213269fc8618f, 3,446 B)
recorded ACCEPT_EXACT_RECEIVING_SCOPE_CONTINUATION_ONLY for GitHub run
46229993387 attempt 1: all five required jobs and every expected step
passed, with 1,446 + 2,006 exact ordered units and 1,016 integration marks
on both Products; remote main
5a7b41cc512cf883b5b2cb92d87554b4d24e685b).

GitHub reconciliation before any edit: PR 11 is the unique open non-draft
PR with head branch oap/009-evaluation-baseline at exactly the round base
(headRefOid 7fbc0cd120b3e3a0441e99204169a38b942f3d02, state OPEN,
mergeable MERGEABLE, base main, no auto-merge request); the remote branch
ref, the remote PR head ref and local HEAD all equaled the round base.
The working tree carried only the approved control paths (oap/active
exactly 7 B "009-bh" + LF from "009-bg", and the new untracked order
byte-identical to the strategic workorders copy, SHA-256
135b1469eb4ebd45ea59a07489a22a506c713fbff69dd4ca2ad31251c64b0f75, 4,784 B).
The bound receiving index was copied byte-exact to
oap/reviews/009-bh-encoder-inputs-index.json (SHA-256
4e5483c92729a299416298c5069460be818817ef18116af0ed5e3ba978626afd, 34,537 B)
and the prior resolution to
oap/reviews/009-bh-prior-resolution.json (SHA-256
4d560fd0b1be73ad8e43ed04d733c48ff02588dacf44d20df76213269fc8618f, 3,446 B).
At the round base the two extended objects matched the indexed preimages
(private_evaluate_input_file.py blob
7abd2df5e870d1aed1494b80c507de5d2d0ba761, 10,647 B, SHA-256
470f69caafb367412e17403f2a8907130ea89fffcda1d541032e95496ed42ed3;
test_private_evaluate_input_file.py blob
3599934fc8efb219937f559f6feb701b2d97d07e, 21,421 B, SHA-256
6b7d4e049b1fe3913dd17882042ed09edddd8bfc3d9edaf4be529e5980d9eb78), the two
additive encoder-declaration paths were absent, and the exact transfer
checker verified all 116 protected preimages byte-exact at both base and
implementation. The four bound input bytes (order, index, prior resolution,
preview script SHA-256
fbb368e42d0bfd6488937c827a74f5595cfa5a214e9be070b694c69682448e8d, exact
checker SHA-256
502691a1ceb5f43fbd8be9820b7fc5f9ffeb2952e228a778be62edd6b9a97096) all
matched their ordered SHA-256 before any mutation.

The exact two local donor identities (independent local donor review and
exact receiving proof per order provenance I):

- evaluate-encoder-declaration: donor base
  1cc5f5eb99713b3e27bcb7e40aa3b85696c7d3a8, implementation
  f7daac7e9717b5e250d38e9241962e85cb0c09c1, report-only child
  2a09c97087f13c5bbe8765187cec6ebe8a53d1a0; donor report
  oap/parallel/reports/PAR-009-EVALUATE-ENCODER-DECLARATION-A.json
  (SHA-256 9dab698c4af04070087b067225a3a0153534db7f3396d27e10229de53c6d81d6);
  donor order oap/parallel/orders/PAR-009-EVALUATE-ENCODER-DECLARATION-A.md
  (SHA-256 7a650b6a506157f12690d0219717e1eca8169cb4ba02fb891038288c3b6f0073);
  bound local resolution
  audit/009-evaluate-encoder-declaration-local-resolution.json, 4,455 B,
  SHA-256 d76e3506757653a2202aa48ea0f1fe97e0b33ebd2b19aa82e598ece80e1f783c.
- evaluate-encoder-input-file: donor base
  1cc5f5eb99713b3e27bcb7e40aa3b85696c7d3a8, implementation
  472170d150aea8a190b73c7393a209307db4d377, report-only child
  848dd5e74c0fd576a2cd509d08cf5a1228ef4d7a; donor report
  oap/parallel/reports/PAR-009-EVALUATE-ENCODER-INPUT-FILE-A.json
  (SHA-256 2ad4a8c53ba9ee2e68e82379c0e5bd8ddab4ac419e969d23295dcdaa6305c47d);
  donor order oap/parallel/orders/PAR-009-EVALUATE-ENCODER-INPUT-FILE-A.md
  (SHA-256 9af149d1e9469043677877251fcb60eacd5914e1734ae6396adbeea1f6505521);
  bound local resolution
  audit/009-evaluate-encoder-input-file-local-resolution.json, 5,465 B,
  SHA-256 f39f343f70cd2593b94eeec4e50491c981e018d05ecb5e6364565bf3ac7356b1.

Three linear single-parent commits: transcript-first four-path commit
8bae8283fd574d22536d388a7a795d14c3672732 (exact order, oap/active 009-bg to
009-bh, bound index and prior resolution, all byte-verified), implementation
four-path commit fb2843dd284d2b40cde732234dfc0b8f361e3e8e (only the four
ordered product paths — exact content transfer of the two reviewed donors'
implementation objects, canonical donor ancestry retained, no donor ancestry
adopted), and this report-only child. The transfer scope:

- src/slaif_raggedized_helper/private_evaluate_encoder_declaration.py,
  mode 100644, blob f376dd148812fb0ffe8a8f9820f6a4ac33f294a3, 11,948 B,
  SHA-256 36aa2d2688d417d5a564c591a5976d355d6536dd512bbcb1c8cec39912ec132b
  (additive; absent at base, donor base and transcript).
- tests/unit/test_private_evaluate_encoder_declaration.py, mode 100644,
  blob 38d1468a3ad42795be66016d596973f90a3394df, 18,283 B, SHA-256
  527de864b59ccb9a8d9e436ec769382855c0c2292a36c6149f451f2f72dbbc1c
  (additive; absent at base, donor base and transcript).
- src/slaif_raggedized_helper/private_evaluate_input_file.py, mode 100644,
  blob fedb33f8f363fdeab0305b669e775860985fc41d, 10,973 B, SHA-256
  182266fc633d79ac6c3e04e4098b53428db9219e456c4e9b141be60df41d4603
  (extends the indexed preimage above).
- tests/unit/test_private_evaluate_input_file.py, mode 100644, blob
  8c461efce49fa80bc383d6a240e690dbf5db4115, 22,657 B, SHA-256
  857212c80249ed01ce5bccaecb5819bbf333fd77229af0da54a90bf470686cfe
  (extends the indexed preimage above).

## Acceptance evidence

1. The exact two pure declaration objects were received. The schema only
   admits the bounded exact nominal CPU worker declaration with real
   definitions, runtimes and policy; the parser and real owner preflight
   prove nominal concordance with no file, clock or process work, and the
   focused refusal node shows fixed ordinary refusal for actual malformed,
   duplicate, depth and envelope evidence. Proof: both additive focused
   units (test_valid_declaration_proves_exact_nominal_owner_arguments,
   test_bounded_refusal_matrix) passed in the receiving preview, and the
   independent nominal-owner script reports "Exact nominal values reach the
   genuine CPU owner's new state with no file, clock or process operation."
   and "The actual Policy cap, closed depth/path/byte envelopes,
   duplicate-key and ordinary display checks agree."
2. The exact extended raw reader and its existing test module were
   received. The encoder declaration and embedding manifest kinds accept
   1 through 65,536 and 1 through 262,144 bytes respectively under the
   existing original end and actual file owner; the two cap-plus-one
   fixtures produce zero leaf opens and zero payload reads with known
   descriptor release, as the independent envelope proof reports:
   "encoder_declaration 65536 outcome=read known_closure=True",
   "encoder_declaration 65537 outcome=refused known_closure=True",
   "embedding_manifest 262144 outcome=read known_closure=True",
   "embedding_manifest 262145 outcome=refused known_closure=True". Both
   original input-file node IDs are preserved: the two existing focused
   case IDs are collected unchanged inside the exact 2,008-node Group B
   ordered collection, and the unchanged owner and other admitted file
   kinds keep the existing protections — the exact checker verified all
   116 protected preimages byte-exact at the round base and at the
   implementation head.
3. The indexed local proof was reproduced against the exact base
   7fbc0cd120b3e3a0441e99204169a38b942f3d02. The bound preview script
   (SHA-256 fbb368e42d0bfd6488937c827a74f5595cfa5a214e9be070b694c69682448e8d)
   exited 0: nine focused units passed (the five declaration baseline
   selectors, the two existing input-file case IDs and the two additive
   declaration nodes); the two independent scripts reported as in
   criteria 1-2; scoped one-core Ruff reported "All checks passed!"; the
   exact ordered collection is 1,446 Group A nodes (byte-identical to the
   bound inventory, SHA-256
   385e32845b3722220a71210ee1e9236443bafda6f72fbeb64f17066fa1a101f3, no
   additions) plus 2,008 Group B nodes (SHA-256
   de348655c242bfd88c242ed0ef1171d9239858101f3c1d5e1c9e555a60b49d6a,
   exactly the two additive declaration nodes), and the 1,016 native
   integration nodes are byte-identical to the bound inventory (SHA-256
   69419fb5b3c10fd6f3a0089ee05600249c4c50e5479b63b5515bbe39fef6edd3). The
   bound exact checker (SHA-256
   502691a1ceb5f43fbd8be9820b7fc5f9ffeb2952e228a778be62edd6b9a97096)
   exited 0 on the exact transcript, implementation and report-only
   topology, the 116 protected preimages and the sole four product paths.
   All five hosted required jobs and every expected step at the report
   head are PENDING at publication (not certified by this report); the
   bound index requires exactly the ordered 1,446 + 2,008 units and 1,016
   integrations per Product, and the separate post-publication receipt and
   strategic review record that gate.
4. The strongest reason to withhold larger acceptance, recorded as
   ordered: file kind admission and pure declaration parsing precede
   actual manifest and resource authorization, owned startup and command
   composition; installed runtime qualification and representative
   evaluation remain pending.

## Verification

Local receiving preview (bounded, synthetic, offline): the bound
preview.sh with receiving commit
7fbc0cd120b3e3a0441e99204169a38b942f3d02, physical boxed Python (repository
venv Python 3.14.4), 0700 /dev/shm scratch with umask 077 and independent
basetemps, every unit under CPU60/AS1GiB/wall120/KILL5
(timeout -k 5 120 prlimit --cpu=60 --as=1073741824), one Ruff core
(taskset to the lowest CPU affinity), PYTHONDONTWRITEBYTECODE=1
OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1 and pytest -o addopts=
-p no:cacheprovider; exit 0 with the exact results above (reproduction
log recorded locally, SHA-256
66455015c3b2d58e9669a49af4025cd4eb34b359342647f93ec1b8d67e62c08e, 1,299 B;
identical to the bound preview log apart from the per-run scratch
directory name and wall-clock timing). Exact transfer checker on the real
commits: exit 0, base 7fbc0cd120b3e3a0441e99204169a38b942f3d02, transcript
8bae8283fd574d22536d388a7a795d14c3672732, implementation
fb2843dd284d2b40cde732234dfc0b8f361e3e8e, index SHA-256
4e5483c92729a299416298c5069460be818817ef18116af0ed5e3ba978626afd, four
exact implementation blobs and 116 protected preimages (result recorded
locally, SHA-256
30a134267ed6e17355066b6990206ca1efe00e2053c472d34fceccd23108a9a7, 1,350 B).
OAP scaffold: python3 -m unittest discover -s tests/oap ran 92 tests OK in
65.004 s; check_state reports ACTIVE 009-bh, activation matching current
governance, declared context 52,064 B, UNMEASURED exact model tokens,
governance manifest SHA-256
658fe7f9b00a14d1098fcb1c098a4a8cf79ce883efda0a8e88e26ad590159d90. Mock/live
distinction: every local proof is synthetic owned fixture work with no
network, keys, GPU, model download or live model request; the native test
bodies and the 1,016 integration marks execute only in the fresh hosted
workflow on Python 3.12/3.14. No independent CI run exists at the
intermediate implementation head; the required hosted gate is observed at
the report head and is PENDING at publication. This report certifies no
future push, check or merge result; a separate post-publication receipt and
the strategic review record those facts.

## Documentation impact

No documentation file changed: the sole implementation paths are the four
ordered product objects. The order's Documentation requirement is met by
this report, which records the exact two donor identities, transfer scope,
test evidence, actual limitations and report-head CI status. Architecture,
the prior CPU worker startup and named loader objects, dependency locks,
admitted source, publication and existing native witness objects remain
indexed protections (the 116 preimages).

## DHA and boundaries

Ordered Decision: NONE; no critical entry appended and no consequential
candidate reported. Protected operator data and services, installed
resource access, hardware, production, deployment and release stayed
untouched; no merge, release, tag or auto-merge performed; PR 11 remains
open. No nested/helper agents and no model/provider/profile change in this
round.

## Limitations and remaining work

Report-head CI is PENDING at publication (not certified by this report);
the fresh hosted run on the exact report head is the final regression
proof, with each Product required to pass the exact ordered 1,446 + 2,008
units and all 1,016 integration marks. The received declaration entry is
pure parsing over a bounded raw envelope and the extended reader outputs
bounded raw values; actual manifest and resource authorization, owned
startup, named command composition, installed runtime qualification and
the representative baseline evaluation remain pending. Whole 009 PARTIAL;
baseline NOT_RUN. No next work was chosen by this round.
