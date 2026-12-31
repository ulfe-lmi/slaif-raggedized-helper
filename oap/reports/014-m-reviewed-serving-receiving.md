# OAP Coding Report — 014-m

Identifier: 014-m
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Round base commit: 2d978230d5701a3ccbdbcb95e83f969d29811d28
Transcript commit: aa5135188f2273928d56ffa75710c807620552d5
Implementation head SHA: ffd5359e2966904a25196531feb809a42e5815dc
Report publication commit: SELF

## Work and scope

Order 014-m (FINAL, PR mode AMEND_EXISTING_PR, unique open PR 16) received the
three reviewed bounded serving components on the same 014 PR 16: the
reviewed serving status projection, the fixed request-body read and the
transport refusal wire, preserving the accepted request identity, the
original absolute end, the byte limits, the finite status codes and the
public content boundaries established by the reviewed candidates. The two
ordered test changes were staged exactly as reviewed: the body test
postimage carries the independently checked short-receive fixture
correction (reviewed patch SHA-256
d9889e7d8a772b0c7151f59429cd5e4496b888b47c319d592b1e1c269613f9bd, evidence
SHA-256 ef3517cb0cb00031804219d6b446dc81b6eb76ce7d182a0fca395518f1c7a51f),
and the finite status expectation rebinds its existing closed set to
include the reviewed 429 outcome (one exact line, reviewed patch SHA-256
d393a37072951fa63c6067a639e80ee5e98ecd65cd5c3bd821d9b0ed223b0966). The
isolated serving fixtures remain independent of installed model capability.
The normal serving handler, live qualification, real data and service setup
remain separately scoped per the order's non-goals.

This conversation is the canonical round for order 014-m: the sole external
wrapper had already consumed the exact 014-m control before this wake; the
control was not read again or replayed, no OAP FIFO reader was opened in
this round, and the existing installed client, model, profile and auth
settings were preserved.

GitHub was reconciled in the canonical checkout
`/home/janezp/codex-work/slaif-raggedized-helper` before any mutation:
`git rev-parse origin/main origin/oap/014-authenticated-answer-api` (after
fetch) = `1c7b2e9befa17a2fb8aee8997f46dddc03910139` (the order's exact
accepted main) and `2d978230d5701a3ccbdbcb95e83f969d29811d28` (the exact
014-l report head, the round base); the GitHub API for PR 16 reported state
OPEN, base ref `main`, head ref `oap/014-authenticated-answer-api` at head
SHA `2d978230d5701a3ccbdbcb95e83f969d29811d28`, mergeable true,
mergeStateStatus CLEAN, no auto-merge request. The supervision workorder
copies were verified against the order's exact digests before use: the order
itself (SHA-256
c6365cc8015fcd39245705aee9a1ebf3db7b360fc4bd3c5ae884781f5284de03,
byte-equal to the canonical working-tree copy), the exact receiving index
(SHA-256 01742c732702d5801ebb5e85e62a6e2e3a7a80098eb3d3ad73749b5cd022b29a)
and the prior 014-l receiving resolution (SHA-256
20b0dd0464feda26105ecee71a8110e74edba7187ec664396e58978c344c50d2, 2,777
bytes). The order's Architecture SHA-256
4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a equals the
declared identity of ARCHITECTURE-for-agents.md and Governance SHA-256
27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc equals
oap/governance/MANIFEST.json. All three donors' approved local resolutions
and response-consumed receipts were re-verified byte- and digest-exact
against the receiving index entries (6/6 files), together with the index's
bounded same-process preview proof (SHA-256
717e7772db12a547ac87f4bc7e45a5458a440051768d1a919f9157e0bc5a16ce, 2,658
bytes) and the 014-l canonical report identity record (SHA-256
9db48f580e38d34bb9986767ba3ad96b298bcbbe0c7a02e4a2767576a79fac30, 3,717
bytes). The verified product-only preview tree
4a192dd3c1ed4ddef77adcc6cff51170192e9d6b, all three donor report commits and
the two intermediate preview trees were present in the canonical repository
object store, and its 7 indexed objects were verified blob-, byte- and
preimage-exact against the index before staging.

Commits on branch `oap/014-authenticated-answer-api` (unique PR 16, base
main):

- Transcript aa5135188f2273928d56ffa75710c807620552d5, sole child of the
  prior report head 2d978230d5701a3ccbdbcb95e83f969d29811d28, changing
  exactly the strategic transcript: `oap/active` (`014-m\n`, 6 bytes),
  `oap/orders/014-m-reviewed-serving-receiving.md` (the FINAL order,
  byte-equal to the supervision copy, SHA-256
  c6365cc8015fcd39245705aee9a1ebf3db7b360fc4bd3c5ae884781f5284de03),
  `oap/reviews/014-m-serving-receiving-index.json` (SHA-256
  01742c732702d5801ebb5e85e62a6e2e3a7a80098eb3d3ad73749b5cd022b29a) and
  `oap/reviews/014-l-receiving-resolution.json` (SHA-256
  20b0dd0464feda26105ecee71a8110e74edba7187ec664396e58978c344c50d2, 2,777
  bytes), each byte-equal to the supervision workorder copies.
- Implementation ffd5359e2966904a25196531feb809a42e5815dc, sole child of
  the transcript, changing exactly the 7 ordered product paths, each
  blob- and byte-equal to the verified product-only tree
  4a192dd3c1ed4ddef77adcc6cff51170192e9d6b. The implementation tree equals
  the verified product-only tree modulo exactly the four transcript paths
  (verified by the transfer verifier), and `git diff --check` from the
  round base to the implementation is clean.

The three received components, each independently reviewed and locally
qualified with the approved local resolution, report and
response-consumed receipt indexed per donor:

1. `online-serving-status-projection` (donor report commit
   350254992c870a51763fa7b1b76f9952f61dccba, implementation
   58dfc4a3e88d9c11f92ef5d0697ba993a56d03d9): the reviewed serving status
   projection with its fixed readiness/refusal boundaries and its unit
   witnesses.
2. `online-serving-fixed-body-read` (donor report commit
   a70281f6951b1643814ad684d36840b0e38ae2e1, implementation
   c92361f10ce8454405b6abcc26af3a9a40cb15e8): the reviewed fixed request
   body read with byte limits, owned receive accounting, restored timeout
   and following-byte preservation, with its bounded integration
   witnesses.
3. `online-serving-transport-refusal` (donor report commit
   8269fa7335de7dd5415fbd4a0a62de30fc31bb48, implementation
   c569147e4f4eac6c47643d9b317c56065669306e): the reviewed finite transport
   refusal projection (owned 413, 429 and 504 outcomes, incomplete nominal
   outcomes fixed-refused) with its unit witnesses.

Exact postimages staged at the implementation head (path | bytes |
SHA-256 | source):

| src/slaif_raggedized_helper/private_online_serving_status.py | 33317 | 79354071ac9659d7795fd0186b9ec1e433acb2bff60b9427297bbae11ca2cd2a | donor blob ccd93b44 (35025499) |
| tests/unit/test_private_online_serving_status.py | 56771 | 2751abb7804bec108b9fc171c414ea764594f01daf007f8938500999aa564aac | donor blob 92845931 (35025499) |
| src/slaif_raggedized_helper/private_online_http_body_read.py | 22038 | 0efa0c249d3a77e2a9a8ef2611d7f1d82e529b75c59b5873ab871f0612b99ae2 | donor blob dba1e6fd (a70281f6) |
| tests/integration/test_private_online_http_body_read.py | 33231 | bc7888b41e61cf114efe014d8f58b909e2184d92d8ca1560273e0aa9c7e3c6f9 | reviewed short-receive correction: donor blob 29af2109 (a70281f6) + ordered reviewed patch (preimage ABSENT at base) |
| src/slaif_raggedized_helper/private_online_refusal_wire.py | 17729 | d721e824588a867f30494901231cf8670cbefd985c242f11ff081e102c1b1ea7 | donor blob 23806cd8 (8269fa73) over verified preimage cd3286e1 |
| tests/unit/test_private_online_refusal_wire.py | 48306 | 87866a33e0ca604d70606f197168ce52b434875c24b6b6ab259786d1c0cf6450 | donor blob 4f8a890b (8269fa73) over verified preimage 8b1ffb78 |
| tests/unit/test_private_online_authentication_outcome.py | 43975 | 54bf0d43f15c0f6d7c2c08ea40bc88c8a63d3e560c0b2ee91ca8a81355983464 | ordered finite 429 status expectation postimage (preimage 5ba34c7c, 43970 bytes) |

## Acceptance evidence

1. Reconcile and transcript. GitHub reconciliation as recorded in Work and
   scope; the original consumed 014-m control receipt was already recorded
   by the wrapper before this wake and was not read again. The canonical
   starting state held only the pending transcript bytes (modified
   `oap/active` with the exact `014-m\n` pointer and the untracked order
   file byte-equal to the supervision copy) before the transcript commit.
   The transcript commit aa5135188f2273928d56ffa75710c807620552d5 is the
   sole child of the prior report head
   2d978230d5701a3ccbdbcb95e83f969d29811d28 and changes exactly the four
   transcript paths with the byte-equal strategic bytes (verified by the
   transfer verifier's transcript byte comparison against the supervision
   workorder copies and the exact `014-m\n` pointer).
2. Staged blobs. All 7 postimages are byte/blob-exact against the
   receiving index (bytes and SHA-256); each blob is additionally
   blob-equal to the verified product-only tree
   4a192dd3c1ed4ddef77adcc6cff51170192e9d6b, and the five donor-sourced
   paths are blob-equal to their approved donor report commits. The three
   preimages equal the base blobs exactly (refusal wire cd3286e1, refusal
   wire test 8b1ffb78, authentication outcome 5ba34c7c) and the four
   remaining paths were absent at the base. The two ordered test changes
   are exact: the body test postimage differs from the donor blob 29af2109
   by exactly the reviewed 1,263-byte short-receive patch (observed
   unified diff byte-equal to the indexed patch, SHA-256
   d9889e7d8a772b0c7151f59429cd5e4496b888b47c319d592b1e1c269613f9bd), and
   the authentication outcome postimage differs from the base preimage by
   exactly the one closed-set line adding 429 (observed unified diff
   SHA-256 d393a37072951fa63c6067a639e80ee5e98ecd65cd5c3bd821d9b0ed223b0966,
   matching the index's reviewed identity). `git diff --name-only`
   transcript-to-implementation is exactly the 7 object paths; all 7
   regular source modes are 100644; the staged child has the transcript as
   its sole parent, so no donor ancestry was introduced.
3. Verification. The transfer verifier
   (Verification section, pre-report run) verifies the exact transcript
   bytes and changed paths, all 7 object blob/byte identities against the
   index, donor reports and product-only tree, every preimage, the reviewed
   fixture patch and the reviewed finite status expectation, and the
   product-only tree equality outside the transcript paths, and exits 0.
   Scoped Ruff 0.17.4 over all 7 changed product paths reports "All checks
   passed!". `git diff --check` from the round base to the implementation
   is clean. The exact combined receiving order on the implementation head
   (Verification section, 6 archived-revision runs on Python 3.14.4 and
   3.12.15) reproduces the index's bounded same-process preview proof group
   counts — receiving transport and serving input 496, serving transport
   refusal controls 4, search route retained release 1 (501 total per
   interpreter) — with zero skips. The combined order exercises the
   fixed serving availability and refusal boundaries, the owned finite 413,
   429 and 504 outcomes, the incomplete nominal outcomes, body completion
   with per-owned-receive byte accounting and following-byte preservation,
   over bounded synthetic fixtures only.
4. Publication. This immutable SELF report is committed as the
   implementation's sole report-only child (path
   oap/reports/014-m-reviewed-serving-receiving.md, changing only that
   path), the same PR 16 branch is pushed with no other ref, and the exact
   remote report bytes, report-only diff, first-parent identity and remote
   head are verified with the transfer verifier `--report` run and the
   remote checks recorded in Verification, before the original canonical
   response is sent once. The receiving gate requires all five hosted
   checks, both ordered unit inventories and both complete integration
   inventories on that exact head; the strategy verifies that gate on
   publication.

## Verification

- Reconciliation: `git fetch origin main
  oap/014-authenticated-answer-api` then `git rev-parse origin/main
  origin/oap/014-authenticated-answer-api` ->
  1c7b2e9befa17a2fb8aee8997f46dddc03910139 and
  2d978230d5701a3ccbdbcb95e83f969d29811d28; GitHub API PR 16 -> state open,
  head ref oap/014-authenticated-answer-api at
  2d978230d5701a3ccbdbcb95e83f969d29811d28, base main, autoMergeRequest
  absent, mergeable MERGEABLE, mergeStateStatus CLEAN.
- Transfer verifier (pre-report):
  `python3 -B /dev/shm/oap-014-verify-continuation-transfer-v4.py
  <supervision>/workorders/014-m-serving-receiving-index.json
  <supervision>/workorders/014-m-reviewed-serving-receiving.md
  aa5135188f2273928d56ffa75710c807620552d5
  ffd5359e2966904a25196531feb809a42e5815dc`
  exited 0 with output: identifier 014-m, base
  2d978230d5701a3ccbdbcb95e83f969d29811d28, transcript
  aa5135188f2273928d56ffa75710c807620552d5, implementation
  ffd5359e2966904a25196531feb809a42e5815dc, objects 7, product tree
  4a192dd3c1ed4ddef77adcc6cff51170192e9d6b.
- Combined receiving order on the implementation head (archived revision,
  private short-lived Unix-socket scratch, pinned single core, each
  targeted group under wall 120 s, CPU 60 s and AS 1 GiB; bounded synthetic
  fixtures only):
  - receiving transport and serving input (the 8 unit inventories plus
    tests/integration/test_private_online_http_body_read.py in one
    process): 496 passed in 6.50 s (Python 3.14.4, log 683 bytes, SHA-256
    5a8108f907407d206359cbe7265313bb157cb6e27cec8f11cf1191aa3c4e0eeb);
    496 passed in 6.53 s (Python 3.12.15, log 684 bytes, SHA-256
    b909c70bdc79696323aaeee1f1a5522e6c45b8c0d7f321ae6d877646d0edaa7b).
  - serving transport refusal controls (owned finite 413/429/504 and
    incomplete nominal outcome fixed refusal over the staged modules):
    4 passed in 1.50 s (Python 3.14.4, log 198 bytes, SHA-256
    0094f139e134874c86094da11b37bb1a3f4d8140eb2d3b083e8ac4f9ba8a698b);
    4 passed in 1.44 s (Python 3.12.15, log 199 bytes, SHA-256
    afdfe6ffd55ba239089164120027d1a69d72dfcf3ba13910422bc74ab2727d28).
  - search route retained release
    (tests/integration/test_private_online_search_route.py::test_route_releases_the_complete_bytes_and_authorized_order):
    1 passed in 27.44 s (Python 3.14.4, log 194 bytes, SHA-256
    fae2837b598fef89e4f22f13f2fbc9fee7759bf03bfa32753e1acf7e8be3e367);
    1 passed in 27.81 s (Python 3.12.15, log 195 bytes, SHA-256
    ee7183a1b20ab20166fcd288aca4e4c23391846086eca247984b1230f94cfb54).
  Zero skips in all 6 runs. The refusal-controls group resolves its audit
  control script relative to the supervision root, exactly as the preview
  proof did; one initial invocation from the canonical checkout mis-resolved
  that path and was discarded before the recorded passing runs.
- Scoped lint: `ruff check` (ruff 0.17.4) over the 7 changed product
  paths: "All checks passed!".
- Clean diff: `git diff --check
  2d978230d5701a3ccbdbcb95e83f969d29811d28
  ffd5359e2966904a25196531feb809a42e5815dc` is clean, and the
  transcript-to-implementation path set is exactly the 7 object paths.
- Push: `git push origin
  HEAD:refs/heads/oap/014-authenticated-answer-api` moves the remote
  branch from 2d978230d5701a3ccbdbcb95e83f969d29811d28 through the
  transcript and implementation heads to this report commit, with no other
  ref pushed.
- Post-publication (recorded after the report commit, in the separate
  local execution receipt, before the response is sent): the transfer
  verifier repeated with `--report <report sha>` exits 0 (report-only path
  oap/reports/014-m-reviewed-serving-receiving.md, topology declaration
  verified); `git ls-remote origin
  refs/heads/oap/014-authenticated-answer-api` and the GitHub API show the
  remote branch and PR 16 head at this report commit; the remote report
  bytes and the report-only diff are re-verified after the push. The
  canonical response helper re-verifies the remote report publication
  before sending the exact response OK once.
- Mock/live distinction: every local proof in this report used bounded
  disposable synthetic fixtures with no network, keys, GPU or model
  download and no live model requests. The hosted CI at the 014-m
  implementation head and this report head has not been observed in this
  conversation; this report certifies no future push or check outcome at
  the report head. The full hosted workflow with the five required checks,
  both ordered unit inventories and both complete integration inventories
  at the exact new PR head is the pending gate, which the strategy
  verifies on publication.
- Workflow, unit partition, test inventory, resource budgets and gating
  files preserved: the implementation commit changes only the 7 ordered
  paths; no partition, inventory, budget or gating file was touched.

## Documentation impact

No documentation file is in the order's allowed paths, so no behavioral
documentation changed in this round. The normal serving handler, its final
transport/operator documentation and live qualification continue as the
separately scoped work the order declares.

## Deferred human adjudication

Decision: NONE. No consequential candidate is reported; the strategy owns
classification and any entry text.

## Limitations and deviations

None. All ordered acceptance steps executed exactly as specified.

## Preserved resources

No installed service, running model, protected file, real corpus, GPU
allocation, key or network exposure was touched. The scratch directories
under /dev/shm are disposable synthetic resources; the canonical checkout
ended clean at the report commit. Baseline NOT_RUN, as the order declares.

## No-merge confirmation

No merge, auto-merge, tag, release or deployment was performed or enabled.
PR 16 remains open at this report head for the designated strategic review;
the strategy waits on the required checks at the exact current reviewed
head.
