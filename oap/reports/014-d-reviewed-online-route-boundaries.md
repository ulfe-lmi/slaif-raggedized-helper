# OAP Coding Report — 014-d

Identifier: 014-d
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Round base commit: a2e937fbd0ce3c49cb3b27d5eeb8bd4eec5731cc
Transcript commit: b7b42578d0713bb0c56dc2ab0102268b4601764d
Implementation head SHA: bc045b2a63eab35b3c59cd10fe10b132d1c7f4bd
Report publication commit: SELF

## Work and scope

Order 014-d (FINAL, PR mode AMEND_EXISTING_PR, unique open PR 16) received the
five independently reviewed private route boundaries - the route request
admission, the answer result projection with its version-aware fixture, the
source span read and the enriched dense selection - together with their exact
indexed bytes on the same 014 PR. The normal online route, public transport
and operational qualification remain separately dependent work; the
authenticated public route and installed model/gateway qualification are
outside this round.

GitHub was reconciled in the canonical checkout before any mutation:
`git fetch origin`; `git ls-remote origin refs/heads/main` =
`1c7b2e9befa17a2fb8aee8997f46dddc03910139` (the order's exact accepted main);
`git ls-remote origin refs/heads/oap/014-authenticated-answer-api` and
`refs/pull/16/head` = `a2e937fbd0ce3c49cb3b27d5eeb8bd4eec5731cc` (the exact
prior 014-c report head, the round base); `gh pr list --state open` = the
single open PR 16; `gh pr view 16` = OPEN, base main, head ref
`oap/014-authenticated-answer-api` at `a2e937fbd0ce3c49cb3b27d5eeb8bd4eec5731cc`,
MERGEABLE. The original consumed 014-d control receipt
(`STRATEGIC_HOME/.oap-state/control-consumed-014-d.json`, state
CONSUMED_BEFORE_WAKE) was confirmed present; control was not replayed and no
FIFO reader was opened by this conversation. The canonical working tree
carried only the pending transcript bytes (modified `oap/active` with the
exact `014-d\n` pointer, untracked order file byte-equal to the supervision
workorder copy) before the transcript commit. The supervision workorder
copies were verified against the order's exact digests before use: receiving
index (SHA-256 2257cdf13e414a51904360e945d5abe5d27c26ce37e6fd95c40217c4a01bd9b3)
and the prior interim disposition (SHA-256
19753c17188887baf0af616600b958f5b948862c49d9bdb895299dddf3126301, 834 bytes);
the order's Architecture SHA-256 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
equals ARCHITECTURE.md and Governance SHA-256
27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc equals
oap/governance/MANIFEST.json.

Commits on branch `oap/014-authenticated-answer-api` (unique PR 16, base main):

- Transcript `b7b42578d0713bb0c56dc2ab0102268b4601764d`, sole child of the
  014-c report head, changing exactly the strategic transcript: `oap/active`
  (`014-d\n`), `oap/orders/014-d-reviewed-online-route-boundaries.md` (the
  FINAL order, byte-equal to the supervision copy),
  `oap/reviews/014-d-online-receiving-index.json` (SHA-256
  2257cdf13e414a51904360e945d5abe5d27c26ce37e6fd95c40217c4a01bd9b3) and
  `oap/reviews/014-c-receiving-resolution.json` (SHA-256
  19753c17188887baf0af616600b958f5b948862c49d9bdb895299dddf3126301, 834
  bytes), each byte-equal to the supervision workorder copies.
- Implementation `bc045b2a63eab35b3c59cd10fe10b132d1c7f4bd`, sole child of
  the transcript, changing exactly the 9 indexed product paths. The complete
  implementation tree equals the verified product-only tree
  `5958dac3575f0bdf0bf8e2e29e408bc9fe098726` modulo exactly the four
  transcript paths, and `git diff --check` from the round base to the
  implementation is clean.

The five received boundaries, each independently reviewed and locally
qualified on the accepted main with the approved local report, resolution and
response-consumed receipts indexed per donor:

1. online-answer-result-projection (lane PAR-014-ANSWER-RESULT-PROJECTION-A,
   implementation f220c653ec22285df9e2b697ce3d9f0a9a61b469, report commit
   e48cdee82ed102386b32c2f7eab8879f17e62ee6): the bounded private answer
   result projection. `private_online_answer_result.py` projects the trusted
   answer result with bounded trusted inputs and its fixed refusal behavior.
2. online-answer-projection-versioned-fixture (lane
   PAR-014-ANSWER-PROJECTION-VERSIONED-FIXTURE-A, implementation
   7f21a1830e1d98d0ba4e54d95dd0af1f53e3372c, report commit
   ce63933f51a4e0d9ff72d525307b281c50002fee): the version-aware answer
   loopback fixture. `tests/integration/test_private_online_answer_result.py`
   witnesses the actual version-aware answer loopback/citation result and the
   fixed refusal behavior over bounded synthetic fixtures.
3. online-route-request-admission (lane PAR-014-ROUTE-REQUEST-ADMISSION-A,
   implementation 3d3323919a91a28746201971bcfb3496cfb397c1, report commit
   d4c10af88734009cb1e26fa9f7ea5babcf320c01): the private route request
   admission. `private_online_route_admission.py` and
   `tests/unit/test_private_online_route_admission.py` establish the
   request-owned operation selection and its exact cutoff before any route
   work, with the fixed content-free refusals.
4. online-source-span-read (lane PAR-014-SOURCE-SPAN-READ-A, implementation
   ce958e31838942830360e3d601abaedcc5bec62f, report commit
   c96c4490fa368107fd9cbe2f596cfbcbaa3cd88c): the bounded fresh-authority
   source span read. `private_online_source_read.py` composes the reviewed
   bounded revision/span address lookup with the existing cited-original
   reopen under one exact active enriched pin and one fixed original end,
   `tests/integration/test_private_online_source_read.py` witnesses it
   end-to-end over synthetic fixtures, and the amended
   `private_citation_source.py` (over the verified preimage blob
   8da0577e11e5c518ca9803fb712114ae00412bca) carries the reviewed bounded
   catalog-expectation seam for the composed opener.
5. online-enriched-dense-selection (lane
   PAR-014-ENRICHED-DENSE-SELECTION-A, implementation
   bbee5a884d69641f67c90d83238a6b6328a2a342, report commit
   75a76fa24d5cde0dc9c18e01b0898752c6f939b5): the bounded private enriched
   dense ordinal selection entry. `raw_dense_search.py` (over the verified
   preimage blob 5e5363cb67e5c016f7fbe4f211eb1ba4985d1c8e) gains
   `_search_enriched_selected`, consuming a trusted restricted ordinal
   selection over the exact admitted enriched catalog with identity and range
   validation before any score matrix, the shared ranking body materializing
   only the intersection's vectors under the one rank deadline, and
   `tests/integration/test_online_enriched_dense_selection.py` witnesses the
   exact selection, bound and refusal behavior.

Role in the remaining composed evidence work: these five boundaries are the
bounded trusted inputs the composed online answer path consumes next - the
request-owned route admission with its operation selection and fixed cutoff,
the trusted answer result projection and its version-aware loopback fixture,
the fresh-authority source span read bound to the retained catalog, and the
bounded dense ordinal selection over the admitted enriched catalog. The
normal online route, public transport and operational qualification remain
separately dependent work per the order, and the operator evidence contract
accompanies the normal composed proof.

Exact postimages staged at the implementation head (path | bytes | SHA-256 |
source):

| src/slaif_raggedized_helper/private_online_answer_result.py | 12501 | 62ab17eb3218768fc032b9ccc45e7628fd6efa492b1ca00b24bb230955a43ec0 | donor blob (e48cdee8) |
| tests/integration/test_private_online_answer_result.py | 16285 | e35a8bb4e6af1877a30d80eb3ba6a286e9e6acc05a370f4132b09c356143bceb | donor blob (ce63933f) |
| src/slaif_raggedized_helper/private_online_route_admission.py | 15566 | 07648abb9772a1cf52bda7207f39433f0ca4af4486ac6f29053282e731ea4667 | donor blob (d4c10af8) |
| tests/unit/test_private_online_route_admission.py | 47757 | e28e55cf55bde5f2ff6e8c46471d6669d949957e60e3a5c33b6a9edd4fe2f307 | donor blob (d4c10af8) |
| src/slaif_raggedized_helper/private_citation_source.py | 25984 | 70f9f4a1b3b1c2d5faa8d330e03e1a8246a25cb3c0fea4296d6eebab8eff73b4 | donor blob (c96c4490), preimage 8da0577e |
| src/slaif_raggedized_helper/private_online_source_read.py | 8578 | 46c1eec8c069495419b8c136146e6af097c10a87847795c4ccc6918603547fb0 | donor blob (c96c4490) |
| tests/integration/test_private_online_source_read.py | 27710 | 6f934bda90231a16e64083c372b4030943df119ef1c2fbf5ba2fdc6808db92cb | donor blob (c96c4490) |
| src/slaif_raggedized_helper/raw_dense_search.py | 32430 | a06b88e70268a09d50a5e7e2e6cbb0272f11f65eecf64b512cbd62b4fd1800dd | donor blob (75a76fa2), preimage 5e5363cb |
| tests/integration/test_online_enriched_dense_selection.py | 16229 | 5e427ac724549e8e02910d5d68331ad38c45e76de84c0bb6a14094ffc02e4b7d | donor blob (75a76fa2) |

## Acceptance evidence

1. Reconcile and transcript. GitHub reconciliation as recorded in Work and
   scope; the original consumed control receipt confirmed; the canonical
   starting state held only the order, active pointer, receiving index and
   prior disposition pending. The transcript commit
   b7b42578d0713bb0c56dc2ab0102268b4601764d is the sole child of the prior
   report head a2e937fbd0ce3c49cb3b27d5eeb8bd4eec5731cc and changes exactly
   the four transcript paths with the byte-equal strategic bytes (verified by
   `git diff --name-only` against the base and by byte-comparing each staged
   blob to the supervision workorder copies).
2. Staged donor blobs. All 9 postimages are byte/blob-exact against the
   receiving index (bytes and SHA-256); every blob is additionally
   blob-equal to its approved donor report commit and to the verified
   product-only tree 5958dac3575f0bdf0bf8e2e29e408bc9fe098726; the two
   preimages equal the base blobs exactly (private_citation_source.py =
   8da0577e11e5c518ca9803fb712114ae00412bca, raw_dense_search.py =
   5e5363cb67e5c016f7fbe4f211eb1ba4985d1c8e) and the other seven paths were
   absent at the base. `git diff --name-only` transcript-to-implementation is
   exactly the 9 object paths; the implementation tree differs from the
   verified product-only tree by exactly the four transcript paths;
   `git diff --check` base-to-implementation is clean; all 9 regular source
   modes are 100644.
3. Bounded receiving proof. The exact bounded receiving proof
   (`/dev/shm/oap-014c-proof-receiving.py` over the receiving index, scratch
   /dev/shm/rr.uRGU6oxT) exited 0 with decision
   QUALIFIED_EXACT_014_RECEIVING_TREE, 336 tests over 13 files in 57 bounded
   groups, required_skips 0, and no skipped/xfailed/xpassed/failed line in
   the log. Every group ran under wall 120 s, CPU 60 s and AS 1 GiB on a
   pinned core over disposable local synthetic fixtures in a private
   short-lived Unix-socket scratch. Per-file literal evidence (file: passed
   count): tests/integration/test_enriched_catalog_ranking_composition.py: 7
   (regression); tests/integration/test_online_enriched_dense_selection.py:
   23 (exact dense ordinal selection, identity and range preflight, one rank
   deadline, intersection-only materialization);
   tests/integration/test_private_answer_citation_source.py: 5 (regression);
   tests/integration/test_private_citation_source.py: 5 (regression, amended
   opener seam); tests/integration/test_private_online_answer_result.py: 2
   (actual version-aware answer loopback/citation result and fixed refusal
   behavior); tests/integration/test_private_online_source_read.py: 8 (fresh
   authority span read, denied same-content newer revision, unknown and
   malformed addresses, retained snapshot and catalog bindings, exact end
   crossing, interruption identity); tests/unit/test_private_online_operation
   _admission.py: 43 (regression); tests/unit/test_private_online_request.py:
   72 (regression); tests/unit/test_private_online_request_body.py: 23
   (regression); tests/unit/test_private_online_route_admission.py: 72
   (request-owned operation selection and exact cutoff, fixed content-free
   refusals); tests/unit/test_private_policy_selection.py: 68 (regression);
   tests/unit/test_raw_dense_authorized_trace.py: 5 (regression);
   tests/unit/test_raw_dense_search.py: 3 (regression). Proof log:
   /dev/shm/rr.uRGU6oxT/receiving-proof.log, 6301 bytes, SHA-256
   a177967d26eaa5c2ffd4c1f40e235e7e9d317bee0316ca9063e7695c469f3a4e.
   Baseline NOT_RUN; DHA NONE.
4. Publication. This immutable SELF report is committed as the
   implementation's sole report-only child (path
   oap/reports/014-d-reviewed-online-route-boundaries.md, changing only that
   path), the same PR branch is pushed with no other ref, and the exact
   remote report bytes, report-only diff, first-parent identity and remote
   head are verified with the transfer verifier `--report` run and the remote
   checks recorded in Verification, before the original response is sent
   once.

## Verification

- Reconciliation: `git fetch origin`; `git ls-remote origin refs/heads/main`
  -> 1c7b2e9befa17a2fb8aee8997f46dddc03910139; `git ls-remote origin
  'refs/heads/oap/014-authenticated-answer-api' refs/pull/16/head` -> both
  a2e937fbd0ce3c49cb3b27d5eeb8bd4eec5731cc; `gh pr list --state open` -> only
  PR 16; `gh pr view 16 --json number,state,headRefName,headRefOid,baseRefName,
  mergeable` -> OPEN, oap/014-authenticated-answer-api,
  a2e937fbd0ce3c49cb3b27d5eeb8bd4eec5731cc, main, MERGEABLE.
- Transfer verifier (pre-report):
  `python3 -B /dev/shm/oap-014-verify-continuation-transfer.py
  <supervision>/workorders/014-d-online-receiving-index.json
  <supervision>/workorders/014-d-reviewed-online-route-boundaries.md
  b7b42578d0713bb0c56dc2ab0102268b4601764d bc045b2a63eab35b3c59cd10fe10b132d1c7f4bd`
  exited 0 with output: identifier 014-d, base a2e937fbd0ce3c49cb3b27d5eeb8bd4eec5731cc,
  transcript b7b42578d0713bb0c56dc2ab0102268b4601764d, implementation
  bc045b2a63eab35b3c59cd10fe10b132d1c7f4bd, objects 9, product tree
  5958dac3575f0bdf0bf8e2e29e408bc9fe098726.
- Bounded receiving proof:
  `python3 -B /dev/shm/oap-014c-proof-receiving.py
  <supervision>/workorders/014-d-online-receiving-index.json
  /dev/shm/rr.uRGU6oxT/receiving-proof.json` exited 0; JSON decision
  QUALIFIED_EXACT_014_RECEIVING_TREE, total 336, required_skips 0, baseline
  NOT_RUN, dha NONE.
- Post-publication (recorded after the report commit): the transfer verifier
  repeated with `--report <report sha>` exits 0 (report-only path
  oap/reports/014-d-reviewed-online-route-boundaries.md, topology declaration
  verified); `git ls-remote origin
  refs/heads/oap/014-authenticated-answer-api` and `gh pr view 16` show the
  remote branch and PR head at this report commit; the remote report bytes
  and the report-only diff were re-verified after the push.
- Mock/live distinction: every local proof in this report used bounded
  disposable synthetic fixtures with no network, keys, GPU or model download
  and no live model requests. Hosted CI at the 014-d head had not been
  observed in this conversation; this report certifies no future push or
  check outcome at the report head. The 014-d head must pass every required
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
/dev/shm/rr.uRGU6oxT). Baseline NOT_RUN. No release, tag or deployment. No
merge was performed; PR 16 remains open for strategic review. The existing
response reader was preserved and control was not replayed.

## Limitations and remaining work

- Required hosted jobs on the 014-d head: verification belongs to the
  strategy on publication; this report cannot certify its own push or checks.
- The normal online route, public transport and operational qualification
  remain separately dependent work per the order; the authenticated public
  route and installed model/gateway qualification are outside this round.
- The known runtime qualification boundary is preserved: no live model
  requests, large downloads or sensitive corpus access occurred in this
  round.
