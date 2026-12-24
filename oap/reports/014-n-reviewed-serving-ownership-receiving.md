# OAP Coding Report — 014-n

Identifier: 014-n
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Round base commit: 5eac66d4098d9d65f17f156e4af808487cdd0e45
Transcript commit: b5585f288faa69b828e74e48b4e0a2eafc0a946b
Implementation head SHA: 85766412cef427a81f953cc2fc44a1ea2f6de8db
Report publication commit: SELF

## Setup

No new setup was required this round. The locked synthetic setup was used
unchanged: the canonical checkout venv (Python 3.14.4) and the pinned 3.12
venv (Python 3.12.15), ruff 0.17.4, and the bounded archived-scratch proof
harness /dev/shm/oap-014-run-archived-composition-proof-v31.py (fresh git
archive into a private disposable /dev/shm scratch, pinned single core,
each targeted group under wall 120 s, CPU 60 s and AS 1 GiB, private
short Unix-socket scratch, bounded synthetic fixtures only, no network,
keys, GPU or model download).

## Work and scope

Order 014-n (FINAL, PR mode AMEND_EXISTING_PR, unique open PR 16) received
the three reviewed serving ownership components on the same 014 PR 16:
the accepted-request handoff, the complete-body refusal wire and the pure
HTTP response stage, preserving the accepted server identity, the original
absolute end, the typed operation, the complete body and the
original-source boundary. The accepted-request handoff performs a single
typed application admission, retains the original end and completes
before a usable owner result escapes; an incomplete declared body and a
missing declaration produce their two fixed 400 outcomes; the exact input
owner state is restored and subsequent bytes are retained for the caller.
The fixed refusal fields stay content-free and the bounded fixtures remain
independent of installed model capability. The pure HTTP stage emits exact
status, content type, close policy and byte length for a complete owned
body under its original end, with its finite status and clock controls on
both interpreters. The normal serving handler, live qualification, real
data and service setup remain separately scoped per the order's
non-goals.

This conversation is the canonical round for order 014-n: the sole
external wrapper had already consumed the exact 014-n control before this
wake (wrapper state record
/home/janezp/codex-supervision/slaif-raggedized-helper/.oap-state/
control-consumed-014-n.json, state CONSUMED_BEFORE_WAKE at
2026-12-24T09:11:28.701171+00:00); the control was not read again or
replayed, no OAP FIFO reader was opened in this round, and the existing
installed client, model, profile and auth settings were preserved.

GitHub was reconciled in the canonical checkout
/home/janezp/codex-work/slaif-raggedized-helper before any mutation:
`git rev-parse origin/main origin/oap/014-authenticated-answer-api` (after
fetch) = `1c7b2e9befa17a2fb8aee8997f46dddc03910139` (the order's exact
accepted main) and `5eac66d4098d9d65f17f156e4af808487cdd0e45` (the exact
014-m report head, the round base); the GitHub API for PR 16 reported
state OPEN, base ref `main`, head ref
`oap/014-authenticated-answer-api` at head SHA
`5eac66d4098d9d65f17f156e4af808487cdd0e45`, mergeable MERGEABLE,
mergeStateStatus CLEAN, no auto-merge request. The supervision workorder
copies were verified against the order's exact digests before use: the
order itself (SHA-256
3a2629362cc24fbbea6ca7fb895af8d7d12adf76f1c0251d2d3a6b010f7c6ae0,
byte-equal to the canonical working-tree copy), the exact receiving index
(SHA-256 e3ed0ad4e964299167bcc65ff22005d37e4e4b132e34fcc5974bcabda7ab1590)
and the prior 014-m receiving resolution (SHA-256
830753855f67b0e106fadd206527b64f14020fbccfcdf64b0ddbedf7031a2697, 2,770
bytes). The order's Architecture SHA-256
4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a equals
the declared identity of ARCHITECTURE-for-agents.md and equals the
measured SHA-256 of ARCHITECTURE.md; Governance SHA-256
27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc equals
the measured SHA-256 of oap/governance/MANIFEST.json. All three donors'
approved local resolutions and response-consumed receipts were
re-verified byte- and digest-exact against the receiving index entries
(6/6 files), together with the index's bounded same-process preview proof
(SHA-256 2353395a5d69cb377d31b85766615be166dea2084a943ac328646d098e93ab91,
4,770 bytes) and the 014-m canonical report identity record (SHA-256
97f3ba59e6043b35c0dd8d1c3ee971086fad24d39f47352da858170c96628301, 2,728
bytes). The verified product-only tree
842a558e68eed7ba61ba78af94894d70b8e13bba and all three donor report
commits were present in the canonical repository object store, and its 6
indexed objects were verified blob-, byte- and preimage-exact against the
index before staging.

Commits on branch `oap/014-authenticated-answer-api` (unique PR 16, base
main):

- Transcript b5585f288faa69b828e74e48b4e0a2eafc0a946b, sole child of the
  prior report head 5eac66d4098d9d65f17f156e4af808487cdd0e45, changing
  exactly the strategic transcript: `oap/active` (`014-n\n`, 6 bytes),
  `oap/orders/014-n-reviewed-serving-ownership-receiving.md` (the FINAL
  order, byte-equal to the supervision copy, SHA-256
  3a2629362cc24fbbea6ca7fb895af8d7d12adf76f1c0251d2d3a6b010f7c6ae0),
  `oap/reviews/014-n-serving-ownership-receiving-index.json` (SHA-256
  e3ed0ad4e964299167bcc65ff22005d37e4e4b132e34fcc5974bcabda7ab1590) and
  `oap/reviews/014-m-receiving-resolution.json` (SHA-256
  830753855f67b0e106fadd206527b64f14020fbccfcdf64b0ddbedf7031a2697, 2,770
  bytes), each byte-equal to the supervision workorder copies.
- Implementation 85766412cef427a81f953cc2fc44a1ea2f6de8db, sole child of
  the transcript, changing exactly the 6 ordered product paths, each
  blob- and byte-equal to the verified product-only tree
  842a558e68eed7ba61ba78af94894d70b8e13bba. The implementation tree equals
  the verified product-only tree modulo exactly the four transcript paths
  (verified by the transfer verifier), and `git diff --check` from the
  round base to the implementation is clean.

The three received components, each independently reviewed and locally
qualified with the approved local resolution, report and
response-consumed receipt indexed per donor:

1. `online-serving-accepted-request-handoff` (donor report commit
   d6bedccd794795bcf9373d37066e80fb702d84e2, implementation
   d3dc1821aa75975217783f0dcfaa7de616fc3d3b): the accepted-request handoff
   with a single typed application admission, original-end retention and
   completion before a usable owner result escapes, with its bounded
   integration witnesses.
2. `online-serving-body-refusal-wire` (donor report commit
   c7d894a6b4e340886161a13a6510f6e015b18ec4, implementation
   25ea4892033daaaa21d1e63b81c62b9669454e27): the complete-body refusal
   wire with input owner state restoration and following-byte retention,
   the two fixed 400 outcomes for an incomplete declared body and a
   missing declaration, and content-free fixed refusal fields, with its
   unit witnesses.
3. `online-serving-http-response-stage` (donor report commit
   338fa16774ac5b126ae6beffc894163c6fcc025f, implementation
   cad12c927a132fcb94c9921f9099416c1375859a): the pure HTTP response stage
   with exact status, content type, close policy and byte length for a
   complete owned body under its original end, with its finite status and
   clock unit witnesses.

Exact postimages staged at the implementation head (path | bytes |
SHA-256 | source):

| src/slaif_raggedized_helper/private_online_serving_request_handoff.py | 20175 | f73399829f99bb07562418066b41b42b1337848970cdedaeda1028b327e28888 | donor blob 10133726 (d6bedccd) |
| tests/integration/test_private_online_serving_request_handoff.py | 34788 | 16bf0e27e98c829fb9e44b905c92dffe0e9cfff6b89d7c3c387fe35bd3fbb72f | donor blob 8b46efe0 (d6bedccd) |
| src/slaif_raggedized_helper/private_online_refusal_wire.py | 20801 | 9e386c56a1bccb123c5913e202a8aac6ca8edb9ca26f3de99799b67dcabab181 | donor blob 81c8bae4 (c7d894a6) over verified preimage 23806cd8 |
| tests/unit/test_private_online_refusal_wire.py | 60912 | 66dcd2b4db52e02f3dacd26d56cfb9e1dd5f8053bab7af3cab6d35969a4bdc05 | donor blob b2a588d4 (c7d894a6) over verified preimage 4f8a890b |
| src/slaif_raggedized_helper/private_online_http_response.py | 11451 | 444841f237fa99f66d3c9af2ec7b0dd47f94780146e04c14beb36965f6b9069c | donor blob f8b96159 (338fa167) |
| tests/unit/test_private_online_http_response.py | 14028 | 06c615e1c4f40ba62c9dc795c0da4ffdd2f74c78539376c18046374be533d73f | donor blob 8aaeee68 (338fa167) |

## Acceptance evidence

1. Reconcile and transcript. GitHub reconciliation as recorded in Work and
   scope; the original consumed 014-n control receipt was already recorded
   by the wrapper before this wake and was not read again. The canonical
   starting state held only the pending transcript bytes (modified
   `oap/active` with the exact `014-n\n` pointer and the untracked order
   file byte-equal to the supervision copy) before the transcript commit.
   The transcript commit b5585f288faa69b828e74e48b4e0a2eafc0a946b is the
   sole child of the prior report head
   5eac66d4098d9d65f17f156e4af808487cdd0e45 and changes exactly the four
   transcript paths with the byte-equal strategic bytes (verified by the
   transfer verifier's transcript byte comparison against the supervision
   workorder copies and the exact `014-n\n` pointer).
2. Staged blobs. All 6 postimages are byte/blob-exact against the
   receiving index (bytes and SHA-256); each blob is additionally
   blob-equal to the verified product-only tree
   842a558e68eed7ba61ba78af94894d70b8e13bba, and all six donor-sourced
   paths are blob-equal to their approved donor report commits. The two
   preimages equal the base blobs exactly (refusal wire 23806cd8, refusal
   wire test 4f8a890b) and the four remaining paths were absent at the
   base. `git diff --name-only` transcript-to-implementation is exactly
   the 6 object paths; all 6 regular source modes are 100644; the staged
   child has the transcript as its sole parent, so no donor ancestry was
   introduced.
3. Verification. The transfer verifier (Verification section, pre-report
   run) verifies the exact transcript bytes and changed paths, all 6
   object blob/byte identities against the index, donor reports and
   product-only tree, every preimage, the product-only tree equality
   outside the transcript paths, and the clean diff, and exits 0.
   Scoped Ruff 0.17.4 over all 6 changed product paths reports "All
   checks passed!". `git diff --check` from the round base to the
   implementation is clean. The exact selected same-process receiving
   order ran on the implementation head on Python 3.14.4 and 3.12.15 with
   zero skips and reproduces the index's bounded same-process preview
   proof group counts — receiving handoff and serving 464, body refusal
   missing-versus-incomplete 5, accepted-request handoff controls 7,
   handoff complete nominal result controls 6, search route retained
   release 1, receiving HTTP response framing 49 (532 total per
   interpreter). The runs archived the exact implementation revision into
   a private disposable scratch with each targeted group bounded to wall
   120 s, CPU 60 s and AS 1 GiB on a pinned single core; each individual
   heavy retained witness (the search route retained release, 25.70 s on
   3.14.4 and 27.46 s on 3.12.15) kept its own bounded run. The combined
   order exercises the accepted serving request handoff with its typed
   application result and remaining input ownership, the fixed body
   refusal with the two distinct 400 outcomes and content-free fixed
   fields, the exact original end, and the finite bounded outcomes, over
   bounded synthetic fixtures only. The twelve run logs are bound by the
   canonical implementation proof
   audit/contextualization-order-preparation/
   Root-014-n-exact-implementation-test-proof.json (decision
   VERIFIED_EXACT_014_N_IMPLEMENTATION_TESTS) and every one of their byte
   identities, head lines, single-passed-line counts and group totals was
   re-verified against that proof and the bounded preview proof in this
   round.
4. Publication. This immutable SELF report is committed as the
   implementation's sole report-only child (path
   oap/reports/014-n-reviewed-serving-ownership-receiving.md, changing
   only that path), the same PR 16 branch is pushed with no other ref,
   and the exact remote report bytes, report-only diff, first-parent
   identity and remote head are verified with the transfer verifier
   `--report` run and the remote checks recorded in Verification, before
   the original canonical response is sent once. The receiving gate
   requires all five hosted checks, both ordered unit inventories and
   both complete integration inventories on that exact head; the strategy
   verifies that gate on publication.

## Verification

- Reconciliation: `git fetch origin main
  oap/014-authenticated-answer-api` then `git rev-parse origin/main
  origin/oap/014-authenticated-answer-api` ->
  1c7b2e9befa17a2fb8aee8997f46dddc03910139 and
  5eac66d4098d9d65f17f156e4af808487cdd0e45; GitHub API PR 16 -> state
  open, head ref oap/014-authenticated-answer-api at
  5eac66d4098d9d65f17f156e4af808487cdd0e45, base main, autoMergeRequest
  absent, mergeable MERGEABLE, mergeStateStatus CLEAN; GitHub API main
  ref -> 1c7b2e9befa17a2fb8aee8997f46dddc03910139.
- Transfer verifier (pre-report):
  `python3 -B /dev/shm/oap-014-verify-continuation-transfer-v4.py
  <supervision>/workorders/014-n-serving-ownership-receiving-index.json
  <supervision>/workorders/014-n-reviewed-serving-ownership-receiving.md
  b5585f288faa69b828e74e48b4e0a2eafc0a946b
  85766412cef427a81f953cc2fc44a1ea2f6de8db`
  exited 0 with output: identifier 014-n, base
  5eac66d4098d9d65f17f156e4af808487cdd0e45, transcript
  b5585f288faa69b828e74e48b4e0a2eafc0a946b, implementation
  85766412cef427a81f953cc2fc44a1ea2f6de8db, objects 6, product tree
  842a558e68eed7ba61ba78af94894d70b8e13bba.
- Selected same-process receiving order on the implementation head
  (archived revision, private short-lived Unix-socket scratch, pinned
  single core, each targeted group under wall 120 s, CPU 60 s and AS 1
  GiB; bounded synthetic fixtures only):
  - receiving handoff and serving (the 5 unit inventories plus
    tests/integration/test_private_online_http_body_read.py and
    tests/integration/test_private_online_serving_request_handoff.py in
    one process): 464 passed in 5.26 s (Python 3.14.4, log 675 bytes,
    SHA-256 b6d3c0332f8b45a03e17dd9434af1b129863e4adb32087270fd2cd12b3090bd1);
    464 passed in 5.30 s (Python 3.12.15, log 676 bytes, SHA-256
    63550ecceea2e860f52580bfe965030ed9297ad802d90ce2e14bf4d1918c801a).
  - serving body refusal missing-versus-incomplete (the two fixed 400
    outcomes over the staged modules): 5 passed in 1.56 s (Python 3.14.4,
    log 210 bytes, SHA-256
    3b9682380dce7957bd48ec0f374de6b928108d048a1577745dbb64cb50fc4927);
    5 passed in 1.47 s (Python 3.12.15, log 211 bytes, SHA-256
    49e038dc0bb1903c81a32c16df94023b7a6f9c95b200bc8b5c4426aad36e7442).
  - serving accepted-request handoff controls (single typed application
    admission, original end, typed result, remaining input ownership):
    7 passed in 1.36 s (Python 3.14.4, log 205 bytes, SHA-256
    0c620ee399fdd84745b20517e029c3e1a90ea34d014f99de09b0850d7341bc86);
    7 passed in 1.31 s (Python 3.12.15, log 206 bytes, SHA-256
    e993e8c0918741f32ceac76447387584fce178932908318eef8a1ec3f06004ac).
  - serving handoff complete nominal result controls (bounded nominal
    result fields on the staged modules): 6 passed in 1.54 s (Python
    3.14.4, log 212 bytes, SHA-256
    66d27c8f7ef7ac63ee6b3c4b872fb698e29799c673739d711d407be5f0826761);
    6 passed in 1.40 s (Python 3.12.15, log 213 bytes, SHA-256
    2db72ecfb41f978fe600c15caa4c722de56611f8b34cb597b69568b58b1a0fc2).
  - search route retained release
    (tests/integration/test_private_online_search_route.py::test_route_releases_the_complete_bytes_and_authorized_order):
    1 passed in 25.70 s (Python 3.14.4, log 194 bytes, SHA-256
    576dcc286c55c0f205b4185e162c27a443c63d0b70d3970f982e851bfdad806d);
    1 passed in 27.46 s (Python 3.12.15, log 195 bytes, SHA-256
    c7ef919fa18fa48af457acf975e6370cd48caef0178f455403f059c3d76214f6).
  - receiving HTTP response framing (the framed stage unit inventory plus
    the finite status and clock controls on the staged stage): 49 passed
    in 2.15 s (Python 3.14.4, log 196 bytes, SHA-256
    eb626b4979ea79af1ac65c7fbe998d8646e4d5d33acf6d9d8d750834333018ca);
    49 passed in 2.07 s (Python 3.12.15, log 197 bytes, SHA-256
    2fc5f679e39d80a70092e43239ba8784f44072e1fb738772228abb229efa4a40).
  Zero skips in all 12 runs; the six group counts equal the bounded
  same-process preview proof on both interpreters (532 total each). The
  runs were executed at the exact implementation head by the designated
  independent strategic-side process concurrent with this round, bound by
  the canonical implementation proof cited in acceptance evidence 3, and
  re-verified byte-for-byte in this round (all 12 log identities, head
  lines and counts).
- Scoped lint: `ruff check` (ruff 0.17.4) over the 6 changed product
  paths: "All checks passed!".
- Clean diff: `git diff --check
  5eac66d4098d9d65f17f156e4af808487cdd0e45
  85766412cef427a81f953cc2fc44a1ea2f6de8db` is clean, and the
  transcript-to-implementation path set is exactly the 6 object paths.
- Push: `git push origin
  HEAD:refs/heads/oap/014-authenticated-answer-api` moves the remote
  branch from 5eac66d4098d9d65f17f156e4af808487cdd0e45 through the
  transcript and implementation heads to this report commit, with no
  other ref pushed.
- Post-publication (recorded after the report commit, in the separate
  local execution receipt, before the response is sent): the transfer
  verifier repeated with `--report <report sha>` exits 0 (report-only
  path oap/reports/014-n-reviewed-serving-ownership-receiving.md,
  topology declaration verified); `git ls-remote origin
  refs/heads/oap/014-authenticated-answer-api` and the GitHub API show
  the remote branch and PR 16 head at this report commit; the remote
  report bytes and the report-only diff are re-verified after the push.
  The canonical response helper re-verifies the remote report
  publication before sending the exact response OK once.
- Mock/live distinction: every local proof in this report used bounded
  disposable synthetic fixtures with no network, keys, GPU or model
  download and no live model requests. The hosted CI at the 014-m
  implementation head and this report head has not been observed in this
  conversation; this report certifies no future push or check outcome at
  the report head. The full hosted workflow with the five required
  checks, both ordered unit inventories and both complete integration
  inventories at the exact new PR head is the pending gate, which the
  strategy verifies on publication.
- Workflow, unit partition, test inventory, resource budgets and gating
  files preserved: the implementation commit changes only the 6 ordered
  paths; no partition, inventory, budget or gating file was touched.

## Documentation impact

No documentation file is in the order's allowed paths, so no behavioral
documentation changed in this round. The normal guarded answer route, the
composed complete request handoff, the phase-owned refusal projection and
the ordinary serving entry continue as the separately scoped work the
order declares.

## Deferred human adjudication

Decision: NONE. No consequential candidate is reported; the strategy owns
classification and any entry text.

## Limitations and deviations

None. All ordered acceptance steps executed exactly as specified. The
selected same-process receiving order at the implementation head was
executed by the designated independent strategic-side process concurrent
with this round rather than inside this conversation; the bound canonical
implementation proof at the exact implementation head was re-verified
byte-for-byte by this round, and no acceptance content differs.

## Preserved resources

No installed service, running model, protected file, real corpus, GPU
allocation, key or network exposure was touched. The scratch directories
under /dev/shm are disposable synthetic resources; the canonical checkout
ended clean at the report commit. Baseline NOT_RUN, as the order declares.

## No-merge confirmation

No merge, auto-merge, tag, release or deployment was performed or enabled.
PR 16 remains open at this report head for the designated strategic
review; the strategy waits on the required checks at the exact current
reviewed head.
