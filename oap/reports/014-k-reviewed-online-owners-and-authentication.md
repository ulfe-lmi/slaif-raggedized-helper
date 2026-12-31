# OAP Coding Report — 014-k

Identifier: 014-k
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Round base commit: 4f076c7ac6722c3e5567206caec88b887a074b90
Transcript commit: 170548a7733ccdd22b3e0d53977be7884b31a99e
Implementation head SHA: 23b37dabd25375ae6800f125172c76d87c6895e2
Report publication commit: SELF

## Work and scope

Order 014-k (FINAL, PR mode AMEND_EXISTING_PR, unique open PR 16) corrected
the historical catalog fixture isolation proven by the exact 014-j hosted
failure and received the four reviewed private online owners —
`online-authentication-outcome`, `online-source-span-wire`,
`online-historical-source-owner` and `online-answer-owner` — on the same 014
PR 16, preserving the complete original authority, source reference and
deadline evidence established by each owner, and updated the one existing
selected-policy expectation in the same product child as the intentional
matcher transfer. The guarded answer address transaction, composed public
route, service operation and qualification are separately scoped work per
the order's non-goals.

This conversation is the canonical round for order 014-k: the sole external
wrapper had already consumed the exact 014-k control before this wake; the
control was not read again or replayed, no OAP FIFO reader was opened in
this round, and the existing installed client, model, profile and auth
settings were preserved.

GitHub was reconciled in the canonical checkout
`/home/janezp/codex-work/slaif-raggedized-helper` before any mutation:
`git ls-remote origin refs/heads/main` (after fetch) =
`1c7b2e9befa17a2fb8aee8997f46dddc03910139` (the order's exact accepted
main); `gh pr list --state open` = the single open PR 16; `gh pr view 16
--json number,state,headRefName,headRefOid,baseRefName,autoMergeRequest` =
OPEN, base main, head ref `oap/014-authenticated-answer-api` at
`4f076c7ac6722c3e5567206caec88b887a074b90` (the exact prior 014-j report
head, the round base), no auto-merge request; `gh pr view 16 --json
mergeable` = MERGEABLE. The supervision workorder copies were verified
against the order's exact digests before use: the order itself (SHA-256
cdda0d979d8f388f6ac86913536aa5826bfd29df0cb7b7d9ee552c021fb2b2ff, byte-equal
to the canonical working-tree copy), the exact receiving index (SHA-256
4a1024a203e208f166142ac97efbb6a83103f37cbe571189a55356e2bae92a3d) and the
prior 014-j disposition (SHA-256
c711289605627de7c37e0c3a6e1c6159f73bccc3debc48fb9fa8df3bfb04e203, 3,304
bytes). The order's Architecture SHA-256
4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a equals
ARCHITECTURE.md and Governance SHA-256
27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc equals
oap/governance/MANIFEST.json. All four donors' approved local resolutions
and response-consumed receipts were re-verified byte- and digest-exact
against the receiving index entries (8/8 files). The index's exact
receiving proof record (decision
QUALIFIED_EXACT_014_RECEIVING_TREE over product tree
`385e7b6d81a9965bb01e2821e2309194d932750b`, 639 tests, required_skips 0,
SHA-256 282e45328bcc9a4890068e3f05c64c4c0d401a01d3df7392a8dd512b6aef3724)
and the anchor receiving finding (decision
REQUIRE_ATOMIC_FROZEN_POLICY_ANCHOR_REBIND_ON_RECEIVING, SHA-256
2bc2f3f163b225a162d842b2ee618c9ac8c9b9001183448657b0f5143a25dc0a, 1,613
bytes) were re-verified against their indexed digests. The verified donor
preview tree was present in the canonical repository object store and its
15 indexed objects were verified blob- and byte-exact against the index
before staging.

Commits on branch `oap/014-authenticated-answer-api` (unique PR 16, base
main):

- Transcript `170548a7733ccdd22b3e0d53977be7884b31a99e`, sole child of the
  prior report head `4f076c7ac6722c3e5567206caec88b887a074b90`, changing
  exactly the strategic transcript: `oap/active` (`014-k\n`, 6 bytes),
  `oap/orders/014-k-reviewed-online-owners-and-authentication.md` (the FINAL
  order, byte-equal to the supervision copy, SHA-256
  cdda0d979d8f388f6ac86913536aa5826bfd29df0cb7b7d9ee552c021fb2b2ff),
  `oap/reviews/014-k-online-receiving-index.json` (SHA-256
  4a1024a203e208f166142ac97efbb6a83103f37cbe571189a55356e2bae92a3d) and
  `oap/reviews/014-j-receiving-resolution.json` (SHA-256
  c711289605627de7c37e0c3a6e1c6159f73bccc3debc48fb9fa8df3bfb04e203, 3,304
  bytes), each byte-equal to the supervision workorder copies.
- Implementation `23b37dabd25375ae6800f125172c76d87c6895e2`, sole child of
  the transcript, changing exactly the 16 ordered paths: the 14 byte-exact
  donor blobs, the one ordered frozen-policy expectation rebind in
  `tests/unit/test_private_policy_selection.py` and the one ordered
  catalog fixture correction. The complete implementation tree equals the
  verified product-only tree `385e7b6d81a9965bb01e2821e2309194d932750b`
  modulo exactly the four transcript paths and the ordered fixture
  correction (verified by the transfer verifier), and `git diff --check`
  from the round base to the implementation is clean.

The four received owners, each independently reviewed and locally
qualified with the approved local resolution, report and
response-consumed receipt indexed per donor:

1. `online-authentication-outcome` (donor report commit
   b6b847c7cca91f8c4544c36aa72d61ebd5cd84f0, implementation
   d8ce1cfd65d7286b60dae4e429d6234392f3a1f6): the definitive typed
   authentication outcome plus its reviewed operation admission, refusal
   wire and route admission boundaries, with the shared selected-policy
   matcher source whose reviewed observation the frozen expectation
   follows in the same child.
2. `online-source-span-wire` (donor report commit
   8571e78908c6c1b683d583cb2c1722b09916fa34, implementation
   851ca75914ba89bcd58bf0779869651fcb9c73bf): the reviewed source-span
   wire codec and its integration witnesses over bounded synthetic
   fixtures.
3. `online-historical-source-owner` (donor report commit
   c0ad2312cfde2b1236a14f63435e401afcac4626, implementation
   ef2e4a92721f3538af7d732fa57396d72ef0ea5a): the reviewed private
   historical source owner preserving the original authority and deadline
   evidence, with its integration witnesses.
4. `online-answer-owner` (donor report commit
   91f7586947afac500f6d500f507f21062021b5db, implementation
   7fa890a16f04ef3dd9c7e8e1f96826239f3dd0a4): the reviewed private answer
   owner preserving the complete original source reference and deadline
   evidence, with its integration witnesses.

Exact postimages staged at the implementation head (path | bytes |
SHA-256 | source):

| src/slaif_raggedized_helper/private_online_operation_admission.py | 16960 | 3610018c969ee7522a44e7105e0937490bc2200358ad9befed293147e8383344 | donor blob 5072e861 (b6b847c7) |
| src/slaif_raggedized_helper/private_online_refusal_wire.py | 12175 | 199d78075b7f696d9edecd0b9ee33373177f91d427c77874a217894a33d3244 | donor blob cd3286e1 (b6b847c7) |
| src/slaif_raggedized_helper/private_online_route_admission.py | 15768 | f553b55d802f5531d86d2a365411ba1162d09f7ae3b2e62e423e92a8a1c195ab | donor blob 78c9b39d (b6b847c7) |
| src/slaif_raggedized_helper/supplied_policy.py | 20002 | 2ec23e1391358bbc772e4caed508259caed4b133536cd129fb13a1f484b1c010 | donor blob 47b1415a (b6b847c7) |
| tests/unit/test_private_online_authentication_outcome.py | 43970 | 3da5a2891faa8173da6f9b5fa38eca40ee04b8d966e4cb1c999cecc11d958e32 | donor blob 5ba34c7c (b6b847c7) |
| tests/unit/test_private_online_operation_admission.py | 39237 | a0606d47e18774505a2405bf8276f4813f4cf67a11af7254cbcaf4354dc90d20 | donor blob 409ac5a3 (b6b847c7) |
| tests/unit/test_private_online_refusal_wire.py | 30636 | 8d2d97658587e8fcbedefc7bcaf6255a64751180230d3ce9a14b3c42d97b4d21 | donor blob 8b1ffb78 (b6b847c7) |
| tests/unit/test_private_online_route_admission.py | 48293 | bd5c0036ae404913e5f24b22c34fc1bb83a7a9789975bfef579f1a8f4667569a | donor blob f21d92d0 (b6b847c7) |
| src/slaif_raggedized_helper/private_online_source_wire.py | 10267 | 277d6c680cb079d38f6fa7018266ebbd8b63eb06a7e430b8a5b4d18796838455 | donor blob cb3011e1 (8571e789) |
| tests/integration/test_private_online_source_wire.py | 14159 | 0ba97b87c9425c206227f7d000cd0caa69249ebd3a29426429acb3ed46ef1125 | donor blob d6204ee7 (8571e789) |
| src/slaif_raggedized_helper/private_online_historical_source_owner.py | 13080 | c18741a919719690c684a45ffa506e5d362302c1bafd81d70d19c7b248b84955 | donor blob d3003ab3 (c0ad2312) |
| tests/integration/test_private_online_historical_source_owner.py | 30462 | 505bc38d1694614a015365079e1903718c06188b971e05e523d13230dffbbf0a | donor blob ca96039e (c0ad2312) |
| src/slaif_raggedized_helper/private_online_answer_owner.py | 24673 | 7953a18792ff2bbd94e8c0e3b6fe36f340db9493a43ea8ea9ac293dc66560fbe | donor blob c47224cf (91f75869) |
| tests/integration/test_private_online_answer_owner.py | 31761 | 9bf9e6c4e68d69faf410358336c40abef68e5adc03877577bfa2aa8d4c47f16f | donor blob 948a6444 (91f75869) |
| tests/unit/test_private_policy_selection.py | 74745 | 9533a364ced2ffab8b8febedfc5f39ddaf6c295d7261cb7e709fb06f40bd1c87 | ordered exact expectation rebind (preimage blob 7d3d2b82) |
| tests/integration/test_private_online_historical_source_catalog.py | 58913 | fd9083e09eee4a2331f38fcf06fa161d28ef71ba04ab6141b8912036707e063a | ordered single-scope fixture correction (preimage blob of 58,919-byte base file) |

## Acceptance evidence

1. Reconcile and transcript. GitHub reconciliation as recorded in Work
   and scope; the original consumed 014-k control receipt was already
   recorded by the wrapper before this wake and was not read again. The
   canonical starting state held only the pending transcript bytes
   (modified `oap/active` with the exact `014-k\n` pointer and the
   untracked order file byte-equal to the supervision copy) before the
   transcript commit. The transcript commit
   170548a7733ccdd22b3e0d53977be7884b31a99e is the sole child of the prior
   report head `4f076c7ac6722c3e5567206caec88b887a074b90` and changes
   exactly the four transcript paths with the byte-equal strategic bytes
   (verified by the transfer verifier's transcript byte comparison against
   the supervision workorder copies and the exact `014-k\n` pointer).
2. Staged donor blobs and the ordered matcher transfer. All 14 donor
   postimages are byte/blob-exact against the receiving index (bytes and
   SHA-256); every blob is additionally blob-equal to its approved donor
   report commit and to the verified product-only tree
   385e7b6d81a9965bb01e2821e2309194d932750b; the seven preimages equal the
   base blobs exactly and the seven remaining donor paths were absent at
   the base. The ordered exact test correction in
   `tests/unit/test_private_policy_selection.py` replaces the unique
   existing expected digest 6371a24dc5c2231fe6ed1ad536b173d8959702a4864309e9a09f773d24d8510c
   (exactly one occurrence in the preimage, the new digest absent from the
   preimage) with the reviewed shared matcher digest
   2ec23e1391358bbc772e4caed508259caed4b133536cd129fb13a1f484b1c010 by one
   exact line: full preimage SHA-256
   79caefd78f434b6e98ddcbd12edd9969e613bc5d16c506d095bd5ccd56344595 and
   corrected postimage SHA-256
   9533a364ced2ffab8b8febedfc5f39ddaf6c295d7261cb7e709fb06f40bd1c87; every
   other frozen expectation and assertion is preserved. The staged
   `src/slaif_raggedized_helper/supplied_policy.py` source carries SHA-256
   2ec23e1391358bbc772e4caed508259caed4b133536cd129fb13a1f484b1c010, so the
   frozen expectation matches the received matcher source in the same
   child. `git diff --name-only` transcript-to-implementation is exactly
   the 15 object paths plus the ordered fixture path; the implementation
   tree differs from the verified product-only tree by exactly the four
   transcript paths plus the ordered fixture path; `git diff --check`
   base-to-implementation is clean; all 16 regular source modes are 100644;
   the staged child has the transcript as its sole parent, so no donor
   ancestry was introduced.
3. Ordered catalog fixture correction. In
   `tests/integration/test_private_online_historical_source_catalog.py`,
   the close-before-borrow fixture's observer restoration now stays inside
   the existing local `point` patch scope: the single line
   `monkeypatch.setattr(pin.SourceOnlyPinOwner, "_enter", real_enter)` in
   `observed_enter` (exactly one occurrence, preimage SHA-256
   dd6420554516fa84d8c8893897bf060acbda57cf7ea9984683cae9a43e7e2629) is
   the exact ordered replacement by
   `point.setattr(pin.SourceOnlyPinOwner, "_enter", real_enter)`
   (postimage SHA-256
   fd9083e09eee4a2331f38fcf06fa161d28ef71ba04ab6141b8912036707e063a), so
   the observer is no longer restored through the outer fixture and left
   on the class at teardown; all prior assertions and test node identities
   are preserved. The ordered pair passes in one process (2 passed in
   7.44 s) and the entire catalog module passes in one separate process
   with zero skips (16 passed in 46.07 s), exactly the observation the
   earlier one-node processes could not make.
4. Preview tree equality and scoped checks. The transfer verifier
   (pre-report, exact index and order bytes) verifies donor preview tree
   equality outside the transcript and the exact fixture edit, all 15
   object blob/byte identities, the anchor preimage/postimage digests and
   the single-line fixture correction, and exits 0 (output recorded in
   Verification). Scoped Ruff 0.17.4 over all 16 changed paths reports
   "All checks passed!". The exact preview proof for the definite typed
   authentication outcome, full scan and legacy matcher result, original
   retained source and answer owners, and complete source-span byte
   staging is the index's exact receiving proof record (decision
   QUALIFIED_EXACT_014_RECEIVING_TREE over product tree
   385e7b6d81a9965bb01e2821e2309194d932750b, 639 tests, required_skips 0,
   SHA-256 282e45328bcc9a4890068e3f05c64c4c0d401a01d3df7392a8dd512b6aef3724)
   with per-file witnesses including 51 authentication outcome, 43
   operation admission, 40 refusal wire, 72 route admission, 68 policy
   selection, 124 supplied policy, 7 source wire, 7 historical source
   owner and 7 answer owner integration cases; the unrebound preview's
   frozen matcher dependency witness failure is recorded by the anchor
   receiving finding (decision
   REQUIRE_ATOMIC_FROZEN_POLICY_ANCHOR_REBIND_ON_RECEIVING, negative log
   SHA-256 37182557dca43110274f422e6e7ba34c7b7455a4539735dce1239f1717a2c002)
   and is what the ordered same-child rebind corrects.
5. Publication. This immutable SELF report is committed as the
   implementation's sole report-only child (path
   oap/reports/014-k-reviewed-online-owners-and-authentication.md,
   changing only that path), the same PR branch is pushed with no other
   ref, and the exact remote report bytes, report-only diff,
   first-parent identity and remote head are verified with the transfer
   verifier `--report` run and the remote checks recorded in
   Verification, before the original response is sent once.

## Verification

- Reconciliation: `git ls-remote origin refs/heads/main` (after
  `git fetch origin main oap/014-authenticated-answer-api`) ->
  1c7b2e9befa17a2fb8aee8997f46dddc03910139; `gh pr list --state open` ->
  only PR 16; `gh pr view 16 --json number,state,headRefName,headRefOid,
  baseRefName,autoMergeRequest` -> OPEN,
  oap/014-authenticated-answer-api,
  4f076c7ac6722c3e5567206caec88b887a074b90, main, no auto-merge request;
  mergeable -> MERGEABLE.
- Transfer verifier (pre-report):
  `python3 -B /dev/shm/oap-014-verify-catalog-fixture-transfer.py
  <supervision>/workorders/014-k-online-receiving-index.json
  <supervision>/workorders/014-k-reviewed-online-owners-and-authentication.
  md 170548a7733ccdd22b3e0d53977be7884b31a99e
  23b37dabd25375ae6800f125172c76d87c6895e2`
  exited 0 with output: identifier 014-k, base
  4f076c7ac6722c3e5567206caec88b887a074b90,
  transcript 170548a7733ccdd22b3e0d53977be7884b31a99e,
  implementation 23b37dabd25375ae6800f125172c76d87c6895e2, objects 15,
  donor preview tree 385e7b6d81a9965bb01e2821e2309194d932750b, fixture
  SHA-256 fd9083e09eee4a2331f38fcf06fa161d28ef71ba04ab6141b8912036707e063a.
- Ordered pair proof:
  `bash /dev/shm/oap-014k-prove-ordered-catalog-fixture.sh
  23b37dabd25375ae6800f125172c76d87c6895e2
  /dev/shm/rr.sqDovXp6/catalog-ordered-pair.log pair` exited 0; the
  ordered pair (test_historical_source_closed_before_borrow_refuses and
  test_historical_source_authorization_end_changed_during_construction_
  refuses) ran in one process over the archived implementation revision
  under wall 120 s, CPU 60 s and AS 1 GiB on a pinned core with the
  approved locked synthetic setup in a private short-lived Unix-socket
  scratch: 2 passed in 7.44 s, zero skips. Log: 154 bytes, SHA-256
  d534ae7040f9be2f4b252069aa2879d65e39cf04465616d0513c47a1134bd5fe.
- Entire-module proof:
  `bash /dev/shm/oap-014k-prove-ordered-catalog-fixture.sh
  23b37dabd25375ae6800f125172c76d87c6895e2
  /dev/shm/rr.sqDovXp6/catalog-entire-module.log module` exited 0; the
  entire catalog module ran in one separate process under the same
  budgets: 16 passed in 46.07 s, zero skips. Log: 158 bytes, SHA-256
  83cee0f5e3227ba47bf9fca1a4a51d7a00a075293239c2432ca82bcb7f24b59d.
- Scoped lint: `python -m ruff check` (ruff 0.17.4) over the 16 changed
  paths: "All checks passed!".
- Clean diff: `git diff --check 4f076c7ac6722c3e5567206caec88b887a074b90
  <implementation>` and the transcript-to-implementation check are clean.
- Push: `git push origin
  HEAD:refs/heads/oap/014-authenticated-answer-api` moves the remote
  branch from 4f076c7ac6722c3e5567206caec88b887a074b90 through the
  transcript and implementation heads to this report commit, with no other
  ref pushed.
- Post-publication (recorded after the report commit): the transfer
  verifier repeated with `--report <report sha>` exits 0 (report-only path
  oap/reports/014-k-reviewed-online-owners-and-authentication.md, topology
  declaration verified); `git ls-remote origin
  refs/heads/oap/014-authenticated-answer-api` and `gh pr view 16` show the
  remote branch and PR head at this report commit; the remote report bytes
  and the report-only diff are re-verified after the push.
- Mock/live distinction: every local proof in this report used bounded
  disposable synthetic fixtures with no network, keys, GPU or model
  download and no live model requests. The hosted CI at the 014-k
  implementation head and this report head has not been observed in this
  conversation; this report certifies no future push or check outcome at
  the report head. The unchanged full hosted workflow at the exact new PR
  head is the pending gate, which the strategy verifies on publication.
- Workflow, unit partition, test inventory, resource budgets and the nine
  frozen dependency assertions are preserved: the implementation commit
  changes only the 16 ordered paths and no workflow, partition, inventory,
  budget or gating file was touched.

## Documentation impact

No documentation file is in the order's allowed paths, so no behavioral
documentation changed in this round. Per the order, the intentional
matcher identity rebind (the frozen selected-policy expectation following
the reviewed shared matcher source 2ec23e1391358bbc772e4caed508259caed4b133536cd129fb13a1f484b1c010
in the same child), the real synthetic owner boundaries (the four
received owners preserving original authority, source reference and
deadline evidence over bounded synthetic fixtures, with the corrected
catalog fixture isolation) and the remaining composed-route scope (guarded
answer address transaction, composed public route, service operation and
qualification as separately scoped work) are recorded in this report.

## DHA and boundaries

Order DHA: Decision NONE; no critical append was performed. Preserved
resources: installed services, running models, protected files and the
real corpus (disposable local synthetic resources only; proof scratch
confined to /dev/shm/rr.sqDovXp6). The existing installed client, model,
profile and auth settings were preserved. Baseline NOT_RUN. No release,
tag or deployment. No merge was performed; PR 16 remains open for
strategic review. The existing response reader was preserved and the
control was not replayed.

## Limitations and remaining work

- Required hosted jobs on the 014-k implementation head and this report
  head (the unchanged full workflow verifying the exact new PR head):
  verification belongs to the strategy on publication; this report cannot
  certify its own push or checks.
- The guarded answer address transaction, composed public route, service
  operation and qualification remain separately scoped work per the
  order's non-goals; the received owners carry only their evidenced
  private boundaries.
- Baseline NOT_RUN; no real model, GPU, network or corpus evidence is
  claimed.
