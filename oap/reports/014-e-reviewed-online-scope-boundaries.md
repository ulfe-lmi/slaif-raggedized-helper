# OAP Coding Report — 014-e

Identifier: 014-e
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Round base commit: 0aeb61d4bcd7f619957ca8be7f0790d3d28ac025
Transcript commit: c1f0e57e2f80b28fef7db5a2b6cb0b10ca393f56
Implementation head SHA: 644496620d6342b4b2ab9fb13a1e0561c167d356
Report publication commit: SELF

## Work and scope

Order 014-e (FINAL, PR mode AMEND_EXISTING_PR, unique open PR 16) received the
independently reviewed typed request bounds and private lexical ordinal
selection, together with the two further qualified composition inputs listed
by the order, on the same 014 PR: the online profile consumer bounds, the
online query filter total bound, the online enriched lexical selection and
the online source span admission. The normal online route, public transport
and operational qualification remain separately dependent work; the
authenticated public route and installed model/gateway qualification are
outside this round.

This conversation is the resumed canonical round: the original exact 014-e
control was consumed before wake (the original verified control receipt
`STRATEGIC_HOME/.oap-state/control-consumed-014-e.json`, state
CONSUMED_BEFORE_WAKE) and the same-context resume notice
(`Root-014-e-same-context-resume.json`) reactivated the original
activation. The existing installed client, model, profile and auth settings
were preserved (the optional client update prompt was dismissed per
`Root-014-e-canonical-client-update-notice.json`), the existing response
reader was preserved and control was not replayed; no FIFO reader was opened
by this conversation.

GitHub was reconciled in the canonical checkout before any mutation:
`git ls-remote origin refs/heads/main` =
`1c7b2e9befa17a2fb8aee8997f46dddc03910139` (the order's exact accepted main);
`gh pr list --state open` = the single open PR 16; `gh pr view 16` = OPEN,
base main, head ref `oap/014-authenticated-answer-api` at
`0aeb61d4bcd7f619957ca8be7f0790d3d28ac025` (the exact prior 014-d report
head, the round base), no auto-merge request. The canonical working tree
carried only the pending transcript bytes (modified `oap/active` with the
exact `014-e\n` pointer, untracked order file byte-equal to the supervision
workorder copy) before the transcript commit. The supervision workorder
copies were verified against the order's exact digests before use: receiving
index (SHA-256 91edaedeeba687f5b4391013dcb5a8db173c0e70c9659442c8cb15447419ef11)
and the prior interim disposition (SHA-256
14d2bae4d7ca68deb123abbb14bab52d0e99dce7631e250754c1e075b8959522, 834 bytes);
the order's Architecture SHA-256 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
equals ARCHITECTURE.md and Governance SHA-256
27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc equals
oap/governance/MANIFEST.json. All four donors' approved local resolutions and
response-consumed receipts were re-verified byte- and digest-exact against
the receiving index entries, and the order's exact receiving proof
(`Root-014-e-reviewed-filter-lexical-and-source-preview-proof.json`, SHA-256
53b53227c86851ae854878ff144d1151d0f589c239be22707e787e5c611edbdc) was
confirmed at its indexed digest.

Commits on branch `oap/014-authenticated-answer-api` (unique PR 16, base main):

- Transcript `c1f0e57e2f80b28fef7db5a2b6cb0b10ca393f56`, sole child of the
  prior report head 0aeb61d4bcd7f619957ca8be7f0790d3d28ac025, changing
  exactly the strategic transcript: `oap/active` (`014-e\n`),
  `oap/orders/014-e-reviewed-online-scope-boundaries.md` (the FINAL order,
  byte-equal to the supervision copy, SHA-256
  269cf3ba397c6e168d5d274a58ab520d420dc2c7e32730df56dca8f1e40683f2),
  `oap/reviews/014-e-online-receiving-index.json` (SHA-256
  91edaedeeba687f5b4391013dcb5a8db173c0e70c9659442c8cb15447419ef11) and
  `oap/reviews/014-d-receiving-resolution.json` (SHA-256
  14d2bae4d7ca68deb123abbb14bab52d0e99dce7631e250754c1e075b8959522, 834
  bytes), each byte-equal to the supervision workorder copies.
- Implementation `644496620d6342b4b2ab9fb13a1e0561c167d356`, sole child of
  the transcript, changing exactly the 6 indexed product paths. The complete
  implementation tree equals the verified product-only tree
  `c8378c1c278102a24d6fada8983191708d6aca08` modulo exactly the four
  transcript paths, and `git diff --check` from the round base to the
  implementation is clean.

The four received boundaries, each independently reviewed and locally
qualified with the approved local report, resolution and response-consumed
receipt indexed per donor:

1. online-profile-consumer-bounds (lane PAR-014-ONLINE-PROFILE-CONSUMER-BOUNDS-A,
   implementation 288c21ee9be4cac0161a5d583eb08fd91194ebb1, report commit
   5e1cb7f50ee10c7aa68a70ae0890412ef93b5ee3): the bounded profile consumer
   bounds. Its reviewed bytes are carried in the composed
   `private_online_request.py` postimage staged from the later query-filter
   donor (whose effective base composed this lane's work), where the typed
   request admission now enforces the retained query ceiling of 60 for the
   configured maximum result count, the retained metadata narrowing's exact
   256 character product bound, the retained policy restriction consumer's
   65536 total character bound per filter field, and the guarded answer's
   128 character strict UTF-8 bound on the supported response-language
   labels, each with its fixed content-free refusal.
2. online-query-filter-total-bound (lane PAR-014-QUERY-FILTER-TOTAL-BOUND-A,
   implementation 35b1589cbe5727b29ff2bab8bf775ff5f4b00cec, report commit
   227686a748903590d6935e411f9f6431b5bd7173): the bounded typed request
   admission with the query filter total bound. `private_online_request.py`
   (over the verified preimage blob d6f991762c9e0e38e4024cc5fb8287cefa7c5355)
   charges the sum of the validated original corpus strings and the
   product-version singleton filter value to the retained 65536 total
   character bound per field, admits the configured supported sets through
   the exact per-field strict UTF-8 and character bounds, and keeps every
   failure as one fixed stable content-free reason with only allowed schema
   field names; `tests/unit/test_private_online_request.py` (over the
   verified preimage blob f58d9fe994bac2b93297899dc697b710ae56922a)
   witnesses the typed field limits through the actual body helper.
3. online-enriched-lexical-selection (lane PAR-014-ENRICHED-LEXICAL-SELECTION-A,
   implementation d7b1b7c032ed2f522e615726534cfdc0b2a08fc3, report commit
   1941eba7636a0bf6e822598a2e102839a8678cb1): the private lexical ordinal
   selection entry. `raw_lexical_search.py` (over the verified preimage blob
   8340e83c63a17d5e66792350a018ed39d794253e) gains
   `_search_enriched_selected`, ranking a bounded sorted unique tuple of
   exact integer ordinals over the exact existing admitted enriched catalog
   bound by the caller's expected canonical sha256 catalog ID, with the one
   rank deadline bounding every admission and scoring stage before any
   scoring, and `tests/integration/test_online_enriched_lexical_selection.py`
   (new) witnesses the actual pre-scoring lexical selection: unselected
   winner material never enters the BM25 index or scorer, an explicit empty
   selection is accepted without scoring, mismatched, noncanonical, invalid,
   unsorted or duplicate selections refuse before scoring, real or bounded
   clock expiry refuses before selection work, the reader allowance
   intersects the selection, and a full selection is exact parity with the
   unfiltered entry (the retained rank parity).
4. online-source-span-admission (lane PAR-014-SOURCE-SPAN-ADMISSION-A,
   implementation 87ca8aec74984082a7b70077755c5bf89ccf2469, report commit
   395e19d088e8dfdfbc87c31d6270854b934945b0): the bounded pre-acquisition
   source span admission. `private_online_source_read.py` (over the verified
   preimage blob a055ba262c431d2a45a3c919b7f57fd800a3b7b3) gains the
   `admit_source_span` pre-acquisition seam and its immutable
   `SourceSpanAdmission` result binding, composing the reviewed bounded
   revision/span address lookup and retained context checks with the actual
   existing fixed-end source-only policy admission before any pin
   acquisition; `tests/integration/test_private_online_source_span_admission.py`
   (new) witnesses the exact authorized old revision admitting through the
   genuine fixed-end source-only cycle, the currently denied exact old
   revision refusing after its genuine full admission cycle while the allowed
   newer peer admits, and the fixed content-free refusal set.

Role in the remaining composed evidence work: these four boundaries are the
bounded trusted inputs the composed online answer path consumes next - the
typed request admission carrying the retained profile consumer and query
filter total bounds, the private lexical ordinal selection over the admitted
enriched catalog with its one rank deadline, and the pre-acquisition source
span admission bound to the retained registry and fixed-end source-only
policy. The normal online route, public transport and operational
qualification remain separately dependent work per the order, and the
operator evidence contract accompanies the normal composed proof.

Exact postimages staged at the implementation head (path | bytes | SHA-256 |
source):

| src/slaif_raggedized_helper/private_online_request.py | 13033 | 2afbcdf7ad46e8735074ef07a22e209b6aff179661f3a09a0c566e021c38ac0b | donor blob a0aead56 (227686a7), preimage d6f99176 |
| tests/unit/test_private_online_request.py | 19019 | eb3b1b397b68c8a454025664ce292e4da0a063011f1febfa57d1504f2ba28ff1 | donor blob d5393c72 (227686a7), preimage f58d9fe9 |
| src/slaif_raggedized_helper/raw_lexical_search.py | 29783 | d184ee7d33b1c94c6a5981ad8e057182fbe78c9593303fa463fa8455d523da53 | donor blob e3b5f541 (1941eba7), preimage 8340e83c |
| tests/integration/test_online_enriched_lexical_selection.py | 16783 | 074758f382676bfe0c8bd4f1e21c31fedd51310dd6c7742adfe60c607cbd3d7a | donor blob 288fa63c (1941eba7) |
| src/slaif_raggedized_helper/private_online_source_read.py | 18610 | b48d53649b661e82cd48a1383f291df5b0b8207e8bcc54b20d2602f2bbe0ae25 | donor blob edad0582 (395e19d0), preimage a055ba26 |
| tests/integration/test_private_online_source_span_admission.py | 26186 | 2c81349be6e6f857f80c2634e9b36780ef2fe55f2623c05acf28ad3b1275b6af | donor blob 242663f9 (395e19d0) |

## Acceptance evidence

1. Reconcile and transcript. GitHub reconciliation as recorded in Work and
   scope; the original consumed 014-e control receipt confirmed present with
   state CONSUMED_BEFORE_WAKE; the canonical starting state held only the
   order, active pointer, receiving index and prior disposition pending. The
   transcript commit c1f0e57e2f80b28fef7db5a2b6cb0b10ca393f56 is the sole
   child of the prior report head 0aeb61d4bcd7f619957ca8be7f0790d3d28ac025
   and changes exactly the four transcript paths with the byte-equal
   strategic bytes (verified by `git diff --name-only` against the base and
   by byte-comparing each staged blob to the supervision workorder copies).
2. Staged donor blobs. All 6 postimages are byte/blob-exact against the
   receiving index (bytes and SHA-256); every blob is additionally
   blob-equal to its approved donor report commit and to the verified
   product-only tree c8378c1c278102a24d6fada8983191708d6aca08; the four
   preimages equal the base blobs exactly (private_online_request.py =
   d6f991762c9e0e38e4024cc5fb8287cefa7c5355,
   test_private_online_request.py = f58d9fe994bac2b93297899dc697b710ae56922a,
   raw_lexical_search.py = 8340e83c63a17d5e66792350a018ed39d794253e,
   private_online_source_read.py = a055ba262c431d2a45a3c919b7f57fd800a3b7b3)
   and the two integration test paths were absent at the base.
   `git diff --name-only` transcript-to-implementation is exactly the 6
   object paths; the implementation tree differs from the verified
   product-only tree by exactly the four transcript paths;
   `git diff --check` base-to-implementation is clean; all 6 regular source
   modes are 100644.
3. Bounded receiving proof. The exact bounded receiving proof
   (`/dev/shm/oap-014c-proof-receiving.py` over the receiving index, scratch
   /dev/shm/rr.whkQEblA) exited 0 with decision
   QUALIFIED_EXACT_014_RECEIVING_TREE, 220 tests over 9 files,
   required_skips 0, and no skipped/xfailed/xpassed/failed line in the log.
   Every group ran under wall 120 s, CPU 60 s and AS 1 GiB on a pinned core
   over disposable local synthetic fixtures in a private short-lived
   Unix-socket scratch. Per-file literal evidence (file: passed count):
   tests/integration/test_enriched_catalog_ranking_composition.py: 7
   (regression, retained composition); tests/integration/
   test_online_enriched_lexical_selection.py: 8 (the actual pre-scoring
   lexical ordinal selection: unselected winner material never enters the
   index or scorer, empty selection accepted without scoring, catalog and
   selection refusals before scoring, real expiry and bounded clock crossing
   refusal, reader allowance intersection, and the full selection exact
   parity with the unfiltered entry - the retained rank parity and fixed
   refusal evidence); tests/integration/test_private_online_source_read.py:
   8 (regression); tests/integration/
   test_private_online_source_span_admission.py: 6 (pre-acquisition source
   span admission over the genuine fixed-end source-only cycle and the fixed
   content-free refusal set); tests/unit/test_private_online_request.py: 85
   (the typed field limits: question and history ceilings, the configured
   positive result bound at the retained query ceiling of 60, the corpus sum
   and version singleton at the 65536 per-field total bound, the 256 product
   bound, the 128 response-language label bound, closed narrowing and filter
   shapes, and the fixed safe refusal messages with no raw value and no
   original exception chain); tests/unit/
   test_private_online_request_body.py: 23 (regression);
   tests/unit/test_private_policy_selection.py: 68 (regression);
   tests/unit/test_raw_lexical_authorized_trace.py: 7 (regression);
   tests/unit/test_raw_lexical_search.py: 8 (regression). Proof log:
   /dev/shm/rr.whkQEblA/receiving-proof.log, 3927 bytes, SHA-256
   1b8727a2d242b2c4723eb9a79d101ba0b4f93db4d34e836197398a76a731f32a.
   Baseline NOT_RUN; DHA NONE.
4. Publication. This immutable SELF report is committed as the
   implementation's sole report-only child (path
   oap/reports/014-e-reviewed-online-scope-boundaries.md, changing only that
   path), the same PR branch is pushed with no other ref, and the exact
   remote report bytes, report-only diff, first-parent identity and remote
   head are verified with the transfer verifier `--report` run and the remote
   checks recorded in Verification, before the original response is sent
   once.

## Verification

- Reconciliation: `git ls-remote origin refs/heads/main` ->
  1c7b2e9befa17a2fb8aee8997f46dddc03910139; `gh pr list --state open` -> only
  PR 16; `gh pr view 16 --json number,state,headRefName,headRefOid,
  baseRefName,autoMergeRequest` -> OPEN, oap/014-authenticated-answer-api,
  0aeb61d4bcd7f619957ca8be7f0790d3d28ac025, main, no auto-merge request.
- Transfer verifier (pre-report):
  `python3 -B /dev/shm/oap-014-verify-continuation-transfer.py
  <supervision>/workorders/014-e-online-receiving-index.json
  <supervision>/workorders/014-e-reviewed-online-scope-boundaries.md
  c1f0e57e2f80b28fef7db5a2b6cb0b10ca393f56 644496620d6342b4b2ab9fb13a1e0561c167d356`
  exited 0 with output: identifier 014-e, base
  0aeb61d4bcd7f619957ca8be7f0790d3d28ac025, transcript
  c1f0e57e2f80b28fef7db5a2b6cb0b10ca393f56, implementation
  644496620d6342b4b2ab9fb13a1e0561c167d356, objects 6, product tree
  c8378c1c278102a24d6fada8983191708d6aca08.
- Bounded receiving proof:
  `python3 -B /dev/shm/oap-014c-proof-receiving.py
  <supervision>/workorders/014-e-online-receiving-index.json
  /dev/shm/rr.whkQEblA/receiving-proof.json` exited 0; JSON decision
  QUALIFIED_EXACT_014_RECEIVING_TREE, total 220, required_skips 0, baseline
  NOT_RUN, dha NONE.
- Push: `git push origin HEAD:refs/heads/oap/014-authenticated-answer-api`
  moved the remote branch from 0aeb61d4bcd7f619957ca8be7f0790d3d28ac025 to
  the implementation head; `git ls-remote origin
  refs/heads/oap/014-authenticated-answer-api` = the implementation head
  before the report commit.
- Post-publication (recorded after the report commit): the transfer verifier
  repeated with `--report <report sha>` exits 0 (report-only path
  oap/reports/014-e-reviewed-online-scope-boundaries.md, topology
  declaration verified); `git ls-remote origin
  refs/heads/oap/014-authenticated-answer-api` and `gh pr view 16` show the
  remote branch and PR head at this report commit; the remote report bytes
  and the report-only diff were re-verified after the push.
- Mock/live distinction: every local proof in this report used bounded
  disposable synthetic fixtures with no network, keys, GPU or model download
  and no live model requests. Hosted CI at the 014-e head had not been
  observed in this conversation; this report certifies no future push or
  check outcome at the report head. The 014-e head must pass every required
  hosted job, which the strategy verifies on publication.

## Documentation impact

No documentation file is in the order's allowed paths, so no behavioral
documentation changed in this round. The received boundary contracts are
self-documented in the received module docstrings and recorded in this
report; the operator evidence contract accompanies the normal composed proof.

## DHA and boundaries

Order DHA: Decision NONE; no critical append was performed. Preserved
resources: installed services, running models, protected files and the real
corpus (disposable local synthetic resources only; scratch confined to
/dev/shm/rr.whkQEblA). The existing installed client, model, profile and
auth settings were preserved. Baseline NOT_RUN. No release, tag or
deployment. No merge was performed; PR 16 remains open for strategic review.
The existing response reader was preserved and control was not replayed.

## Limitations and remaining work

- Required hosted jobs on the 014-e head: verification belongs to the
  strategy on publication; this report cannot certify its own push or checks.
- The normal online route, public transport and operational qualification
  remain separately dependent work per the order; the authenticated public
  route and installed model/gateway qualification are outside this round.
- The known runtime qualification boundary is preserved: no live model
  requests, large downloads or sensitive corpus access occurred in this
  round.
