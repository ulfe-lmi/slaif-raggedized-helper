# OAP Coding Report — 014-i

Identifier: 014-i
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Round base commit: e97418913ef2c9706f20e547673cb9ccf6e307c7
Transcript commit: e68d28c3640a41699681bcd481026db492683337
Implementation head SHA: aef8d2d87830852ffe00c04d7c46b3146b185e7f
Report publication commit: SELF

## Work and scope

Order 014-i (FINAL, PR mode AMEND_EXISTING_PR, unique open PR 16) received
the exact reviewed private ownership boundaries listed by the order on the
same 014 PR: the online historical source pin, the online search owner and
the online prepared answer support scope. Each indexed donor retains its
stated prerequisite and product-only scope. Public transport, normal
answer ownership, final source-span delivery and installed model/gateway
qualification are outside this receiving scope per the order's non-goals.

This conversation is the resumed canonical round: the original exact
014-i control was consumed before wake (the original verified control
receipts `STRATEGIC_HOME/.oap-state/control-send-014-i.json`, state
ATTEMPTED_BEFORE_SEND, 2026-12-23T22:36:09.705727+00:00, and
`STRATEGIC_HOME/.oap-state/control-consumed-014-i.json`, state
CONSUMED_BEFORE_WAKE, 2026-12-23T22:36:09.757160+00:00). The existing
installed client, model, profile and auth settings were preserved, the
existing response reader (the sole 014-i strategic signal-wait wrapper)
was preserved and control was not replayed; no canonical OAP FIFO reader
was opened in this round.

GitHub was reconciled in the canonical checkout before any mutation:
`git ls-remote origin refs/heads/main` =
`1c7b2e9befa17a2fb8aee8997f46dddc03910139` (the order's exact accepted
main); `gh pr list --state open` = the single open PR 16; `gh pr view 16
--json number,state,headRefName,headRefOid,baseRefName,autoMergeRequest`
= OPEN, base main, head ref `oap/014-authenticated-answer-api` at
`e97418913ef2c9706f20e547673cb9ccf6e307c7` (the exact prior 014-h report head, the round base), no
auto-merge request. The prior report was verified there before any Git
write: the 014-h report bytes at the round base carry SHA-256
54fb354b472c2cb7eb784fbdb2edcb6706e88cb156106c14fdb3b7a901bbe09e
(32,664 B). The canonical working tree carried only the pending
transcript bytes (modified `oap/active` with the exact `014-i\n`
pointer, untracked order file byte-equal to the supervision workorder
copy, SHA-256
98a1b7d169550c4413154f2c22529123d739a13e097e3d22f9484b58284f7e63) before
the transcript commit, with the receiving index and prior disposition
staged from the supervision workorders. The supervision workorder copies
were verified against the order's exact digests before use: receiving
index (SHA-256
64ad9c28599feab9d5c41f8512963d033d36b41df545f814b7afb13709f2004a) and
the prior interim disposition (SHA-256
6d42dc2805a3bcaeb10c80b5a523f42d039ac3296b1fd8cb0a477e7500091da7, 834
bytes); the order's Architecture SHA-256
4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
equals ARCHITECTURE.md and Governance SHA-256
27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc equals
oap/governance/MANIFEST.json. All three donors' approved local
resolutions (each decision
QUALIFIED_EXACT_014_LOCAL_CANDIDATE_FOR_COMPOSITION) and
response-consumed receipts were re-verified byte- and digest-exact
against the receiving index entries, and the index's exact receiving
proof record (decision QUALIFIED_EXACT_014_RECEIVING_TREE over product
tree b307a924f3f5d8b954730d9defff7af2338efff3, 200 tests,
required_skips 0, SHA-256
308d17c2aca583c959a0d948c69b7775729f928f1f54aed4223483f98e524059) was
re-verified against its indexed digest.

Commits on branch `oap/014-authenticated-answer-api` (unique PR 16, base
main):

- Transcript `e68d28c3640a41699681bcd481026db492683337`, sole child of
  the prior report head e97418913ef2c9706f20e547673cb9ccf6e307c7,
  changing exactly the strategic transcript: `oap/active`
  (`014-i\n`), `oap/orders/014-i-reviewed-private-online-owners.md`
  (the FINAL order, byte-equal to the supervision copy, SHA-256
  98a1b7d169550c4413154f2c22529123d739a13e097e3d22f9484b58284f7e63),
  `oap/reviews/014-i-online-receiving-index.json` (SHA-256
  64ad9c28599feab9d5c41f8512963d033d36b41df545f814b7afb13709f2004a) and
  `oap/reviews/014-h-receiving-resolution.json` (SHA-256
  6d42dc2805a3bcaeb10c80b5a523f42d039ac3296b1fd8cb0a477e7500091da7, 834
  bytes), each byte-equal to the supervision workorder copies.
- Implementation `aef8d2d87830852ffe00c04d7c46b3146b185e7f`, sole child
  of the transcript, changing exactly the 6 indexed product paths. The
  complete implementation tree equals the verified product-only tree
  `b307a924f3f5d8b954730d9defff7af2338efff3` modulo exactly the four
  transcript paths, and `git diff --check` from the round base to the
  implementation is clean.

The three received boundaries, each independently reviewed and locally
qualified with the approved local resolution, report and
response-consumed receipt indexed per donor:

1. online-historical-source-pin (lane PAR-014-HISTORICAL-SOURCE-PIN-A,
   implementation a4c95c41b2a067bdae42c48783225e2e743899a9, report commit
   c9fd2bb3eb05a8a9bdf1107a2d9a94434c352519): the historical source
   acquisition now owns the admitted immutable target and its shared
   lifetime under the original source end.
   `raw_snapshot_pin.SourceOnlyPinOwner._acquire_admitted_historical_
   source` takes the exact factory-owned `SourceSpanAdmission` of
   `private_online_source_read.admit_source_span` over already opened,
   approved stores: the admitted registered snapshot ID is the only
   immutable target (no selected generation is taken, compared or
   retained), and the exact fresh source-only authorization supplies the
   one original monotonic end. `tests/integration/test_private_online_
   historical_source_pin.py` (new) witnesses the exact prior retained
   target held after the selection advances to a different snapshot and
   again after it advances once more, the source-only capture carrying
   the nominal source-only held value that the selected query and
   catalog owners refuse before any protected work, and the private
   historical held revalidation preserving the one original end,
   refusing the expired or detached state before any loader and
   reobserving the exact fresh source authority through its bounded
   genuine recheck without any full load or ordinary selected check.
2. online-search-owner (lane PAR-014-SEARCH-OWNER-A, implementation
   f5e8f92d391fb9dd5ebeb51096b1eedbcb3eb7bc, report commit
   1eff852f4e13334de2e5657cc606fffbb4faf097): the normal private search
   binding the admitted question, effective scope, guarded pin and
   ranked original evidence.
   `private_online_search_owner._execute_admitted_online_search_owner`
   (new module) is one private bounded handoff from the factory-produced
   search route admission
   (`private_online_route_admission._admit_online_route_request_fixed_
   end`) to the private search result DTO
   (`private_online_search_result.SearchResponse`): under the real
   already admitted SEARCH envelope it composes one guarded enriched pin
   owned by this owner, the reviewed admitted retained query
   (`private_online_query_request._execute_admitted_online_query_route`),
   the search-only current evidence authority provider
   (`private_online_evidence_authority.prepare_online_evidence_
   authority`), the actual ranked original groups
   (`private_ranked_originals.project_ranked_originals`) and the
   existing search response projector. The route's exact request ID,
   question, typed narrowing, selected operation and original absolute
   end bind the whole operation: the request supplies no collaborator,
   grant, store, model identity, worker transport or replacement end,
   and the trusted serving owner alone supplies the approved loaded
   stores and root, the expected selected pointer identity and
   generation, the exact opened resident encoder, the prepared bound
   state of the normal retained rerank path and the exact configured
   default and ceiling for result count. The same effective typed
   narrowing is composed exactly as the reviewed retained query composes
   it, so the search-only current evidence provider carries the retained
   query's admitted authority as its nominal restriction, while the
   product stays the reviewed private product hybrid path's own
   selection over the same held catalog. The owner owns the pin and
   closes it exactly once with the existing context-managed interrupt
   semantics; the complete projected response is staged while the pin is
   still active and released only after the owned closure, a genuine
   terminal current policy recheck and the original deadline; the
   genuine successful empty query returns the existing empty search
   response without an original read (no evidence provider is prepared
   and no ranked-original projection runs); every ordinary failure at
   any phase is one fixed content-free `OnlineSearchOwnerError`
   carrying no caught cause or context and no released partial public
   value. `tests/integration/test_private_online_search_owner.py` (new,
   fully synthetic over real original-source and controlled worker
   fixtures) witnesses the guarded pin lifecycle over the admitted
   search envelope, the effective scope and ranked original evidence
   released only under the provider's own reviewed boundaries, the
   nonempty-stage-only evidence preparation and ranked-original
   projection, the terminal policy recheck and the original deadline,
   and the fixed content-free refusals.
3. online-prepared-answer-support-scope (lane
   PAR-014-PREPARED-ANSWER-SUPPORT-SCOPE-A, implementation
   c597af69cd0b91a13a316c6f36b41252fbf657d8, report commit
   7c6b6f1fe1cdcfcaaf25a20990b507a0dee9a8a4): the prepared answer
   support authority sharing the checked scope with the verified
   contextual builder, passing its genuine retained fixture.
   `private_online_evidence_authority.prepare_online_evidence_authority`
   prepares the `authorization_provider` consumed by the existing normal
   retained evidence owner (`private_evidence_pack.project_normal_
   evidence_pack` and `private_evidence_answer.compose_normal_evidence_
   answer` with its held-pack release guard): it takes the exact
   existing `OnlineOperationAdmission` returned by the genuine trusted
   online-operation fixed-end entry, the already held genuine enriched
   `PinOwner` and the optional nominal restrictions, and yields at every
   invoked protected stage the existing `source_evidence.
   ExcerptAuthority` for the stage's explicit
   document/revision/scope-checksum identity. The provider reuses the
   reviewed query-authority machinery rather than copying those
   routines (the non-reacquiring held enriched capture verification, the
   bounded coherent isolated snapshot of the retained selected policy
   verified against the exact semantic identity bound by the original
   admission, the verified selected principal's exact admitted grant
   and operation bindings, the bounded DTO admission and the genuine
   recheck under the same remaining original end); no deadline
   argument, caller callback, selector, view bytes, required
   operations, grants or match DTO is accepted, the one absolute
   request end is bound at preparation and never reset or extended, and
   zero new policy admission cycles run. The preparation binds the
   verified selected principal to the owning route's exact required
   operations: the answer owner's joined guarded answer witness uses
   answer plus sources:read, a source-only admission admits no usable
   evidence provider, and the two supported exact trusted route tuples
   each bind the provider's exact permitted protected stages. The
   bounded private preparation for the admitted answer route binds the
   existing stage provider, the one stable checked Grants, the exact
   normalized Restrictions (absent stays absent), the one real held
   owner and the original finite absolute end into one scope view:
   reading the view creates no source-read permission, cache or
   detached reusable authority, and every read still runs the
   provider's genuine guarded observation. Every ordinary failure is
   one fixed input-free `OnlineEvidenceAuthorityError`; a non-Exception
   BaseException propagates by identity. `tests/integration/
   test_private_online_evidence_authority.py` (over the verified
   preimage blob 297ab9b5cb82d59bbc2c3aa9be5bfcde104f992e) passes the
   genuine retained fixture: an actual PolicyCaptureReader, a genuine
   fixed-end owning-route admission and a real PinOwner enriched
   acquisition over governed synthetic input (real original/derived
   store objects, a real private store namespace, a real canonical
   enriched pointer, real lock and association steps, and real canonical
   enriched core, row-map and membership bytes with real digests), under
   the explicit substituted source-loading boundary (a test-local
   delegate replaces only
   `raw_snapshot_directory.load_enriched_directory` during test
   preparation and returns the real `BoundEnrichedSnapshotData` built
   from the same real bytes at a controlled lower load), witnessing the
   closed route and stage vocabulary, the checked Grants and anchored
   normalized Restrictions, the stage-by-stage genuine rechecks, the
   scope view creating no source-read permission, and the fixed
   input-free refusals.

Role in the remaining composed evidence work: these three boundaries are
the bounded trusted inputs the composed online answer route consumes
next - the source-only historical pin retaining the admitted immutable
target under the original source end, the search owner running the
admitted trusted search request end to end over its own guarded pin
under the one original absolute end, and the prepared answer support
scope the verified contextual builder shares with its checked scope.
The normal online route, public transport and operational qualification
remain separately dependent work per the order.

Exact postimages staged at the implementation head (path | bytes |
SHA-256 | source):

| src/slaif_raggedized_helper/raw_snapshot_pin.py | 64217 | fa229d122e680007796f4fa24c5cbbaf613c5438729456fa3ec2c11177f47918 | donor blob c725120e (c9fd2bb3) |
| tests/integration/test_private_online_historical_source_pin.py | 38520 | c97c32327bbe72ec08cbe4b8c9c72ac1085d99e9e5522ff9c8c8e27ad588fc43 | donor blob 18bb73b3 (c9fd2bb3) |
| src/slaif_raggedized_helper/private_online_search_owner.py | 20539 | 09732ab8ae7345d8bd833aae0568b953f8e69c69edfa9608135d43130c5e3716 | donor blob 57b6fefa (1eff852f) |
| tests/integration/test_private_online_search_owner.py | 84669 | 62db6cc9130c3b491d2cea47263fd251553258c67c813d27a4c29a9e80721e8e | donor blob 7bf75982 (1eff852f) |
| src/slaif_raggedized_helper/private_online_evidence_authority.py | 38676 | e81d1c197b6e712ae92035752ca5f31f80489f1eaad15841708378d86bf345ba | donor blob 1ebebf76 (7c6b6f1f) |
| tests/integration/test_private_online_evidence_authority.py | 86528 | d231ed837cc8de957b34e5c3849b8310f0ed6902f20217666bd81b5076384e6d | donor blob 3387a86d (7c6b6f1f) |

## Acceptance evidence

1. Reconcile and transcript. GitHub reconciliation as recorded in Work
   and scope; the original consumed 014-i control receipt confirmed
   present with state CONSUMED_BEFORE_WAKE (the original send receipt
   state ATTEMPTED_BEFORE_SEND); the canonical starting state held only
   the order, active pointer, receiving index and prior disposition
   pending. The transcript commit
   e68d28c3640a41699681bcd481026db492683337 is the sole
   child of the prior report head e97418913ef2c9706f20e547673cb9ccf6e307c7
   and changes exactly the four transcript paths with the byte-equal
   strategic bytes (verified by `git diff --name-only` against the base
   and by byte-comparing each staged blob to the supervision workorder
   copies).
2. Staged donor blobs. All 6 postimages are byte/blob-exact against the
   receiving index (bytes and SHA-256); every blob is additionally
   blob-equal to its approved donor report commit and to the verified
   product-only tree b307a924f3f5d8b954730d9defff7af2338efff3; the three
   preimages equal the base blobs exactly (raw_snapshot_pin.py =
   9b1c5bf9430ef19974e981436a058514bd1242d6,
   private_online_evidence_authority.py =
   5316ac6748cf96002211c6529b8807812968f972,
   test_private_online_evidence_authority.py =
   297ab9b5cb82d59bbc2c3aa9be5bfcde104f992e) and the three remaining
   paths were absent at the base. `git diff --name-only`
   transcript-to-implementation is exactly the 6 object paths; the
   implementation tree differs from the verified product-only tree by
   exactly the four transcript paths; `git diff --check` base-to-
   implementation is clean; all 6 regular source modes are 100644; the
   staged child has the transcript as its sole parent, so no donor
   ancestry was introduced.
3. Bounded receiving proof. The exact bounded receiving proof
   (`/dev/shm/oap-014i-proof-receiving.py` over the receiving index,
   scratch /dev/shm/rr.lcW9hHOY) exited 0 with decision
   QUALIFIED_EXACT_014_RECEIVING_TREE, 200 tests over 12 files,
   required_skips 0, and no skipped/xfailed/xpassed/failed line in the
   log. Every group ran under wall 120 s, CPU 60 s and AS 1 GiB on a
   pinned core over disposable local synthetic fixtures in a private
   short-lived Unix-socket scratch. The required observations are
   recorded: the guarded search evidence (test_private_online_search_
   owner.py, 10 witnesses, the guarded pin
   lifecycle, the nonempty-stage-only evidence preparation and
   ranked-original projection, the terminal policy recheck and the
   original deadline and the fixed content-free refusals), the
   selected-versus-historical lifetime behavior (test_private_online_
   historical_source_pin.py, 9 witnesses, the prior retained target held across two
   selection advances, the source-only held value refused by the
   selected query and catalog owners and the private historical held
   revalidation preserving the one original end) and the current
   narrowed answer-support authority (test_private_online_evidence_
   authority.py, 40 witnesses, the closed route and stage vocabulary,
   the checked Grants and anchored normalized Restrictions, the
   genuine retained fixture acquisition and the scope view creating no
   source-read permission). The historical source catalog is not
   indexed in this round, so the exact registered catalog binding
   condition is not triggered. Every indexed scope and the affected
   ordinary callers are included; per-file literal evidence (file:
   passed count): tests/integration/test_private_evidence_answer.py:
   6 (regression, the normal evidence answer whose held-pack
   release guard the scope view feeds); tests/integration/test_private_
   online_evidence_authority.py: 40 (the current narrowed
   answer-support authority: the prepared provider, the route and stage
   vocabulary, the checked Grants and Restrictions anchoring, the
   genuine retained fixture and the scope view); tests/integration/
   test_private_online_historical_source_pin.py: 9 (the
   source-only historical pin: the selected-versus-historical lifetime
   behavior, the refused source-only held value and the private
   historical held revalidation under the one original end);
   tests/integration/test_private_online_query_authority.py:
   25 (regression, the reviewed query-authority machinery the
   provider reuses); tests/integration/test_private_online_query_pin.py:
   8 (regression, the guarded pin the search owner composes);
   tests/integration/test_private_online_retained_request_query.py:
   9 (regression, the reviewed admitted retained query the search
   owner runs); tests/integration/test_private_online_search_owner.py:
   10 (the guarded search evidence: the admitted search
   envelope, the owned guarded pin, the effective scope and the ranked
   original evidence under the one original absolute end);
   tests/integration/test_private_online_search_result.py:
   10 (regression, the search response projection the owner
   projects); tests/integration/test_private_online_source_span_pin.py:
   5 (regression, the source span pin the historical pin reuses);
   tests/integration/test_raw_snapshot_pin_composition.py:
   2 (regression, the pin lifetime composition the source-only
   acquisition joins); tests/unit/test_private_policy_selection.py:
   68 (regression); tests/unit/test_raw_snapshot_pin.py:
   8 (regression, the snapshot pin the source-only
   acquisition extends). Proof log:
   /dev/shm/rr.lcW9hHOY/receiving-proof.log, 13072 bytes,
   SHA-256 bb5a3b8530efce848673bd5293cde395aee6b3300242a43bf515e629ff0ee13d; the
   per-file counts reproduce the index's exact receiving proof record
   (200 total). Baseline NOT_RUN; DHA NONE.

4. Publication. This immutable SELF report is committed as the
   implementation's sole report-only child (path
   oap/reports/014-i-reviewed-private-online-owners.md, changing only
   that path), the same PR branch is pushed with no other ref, and the
   exact remote report bytes, report-only diff, first-parent identity
   and remote head are verified with the transfer verifier `--report`
   run and the remote checks recorded in Verification, before the
   original response is sent once.

## Verification

- Reconciliation: `git ls-remote origin refs/heads/main` ->
  1c7b2e9befa17a2fb8aee8997f46dddc03910139; `gh pr list --state open` ->
  only PR 16; `gh pr view 16 --json number,state,headRefName,headRefOid,
  baseRefName,autoMergeRequest` -> OPEN,
  oap/014-authenticated-answer-api, e97418913ef2c9706f20e547673cb9ccf6e307c7,
  main, no auto-merge request.
- Transfer verifier (pre-report):
  `python3 -B /dev/shm/oap-014-verify-continuation-transfer.py
  <supervision>/workorders/014-i-online-receiving-index.json
  <supervision>/workorders/014-i-reviewed-private-online-owners.md
  e68d28c3640a41699681bcd481026db492683337
  aef8d2d87830852ffe00c04d7c46b3146b185e7f`
  exited 0 with output: identifier 014-i, base e97418913ef2c9706f20e547673cb9ccf6e307c7,
  transcript e68d28c3640a41699681bcd481026db492683337,
  implementation aef8d2d87830852ffe00c04d7c46b3146b185e7f, objects 6,
  product tree b307a924f3f5d8b954730d9defff7af2338efff3.
- Bounded receiving proof:
  `python3 -B /dev/shm/oap-014i-proof-receiving.py
  <supervision>/workorders/014-i-online-receiving-index.json
  /dev/shm/rr.lcW9hHOY/receiving-proof.json` exited 0; JSON decision
  QUALIFIED_EXACT_014_RECEIVING_TREE, total 200, required_skips 0,
  baseline NOT_RUN, dha NONE.

- Push: `git push origin HEAD:refs/heads/oap/014-authenticated-answer-api`
  moves the remote branch from e97418913ef2c9706f20e547673cb9ccf6e307c7
  to the implementation head; `git ls-remote origin
  refs/heads/oap/014-authenticated-answer-api` = the implementation head
  before the report commit.
- Post-publication (recorded after the report commit): the transfer
  verifier repeated with `--report <report sha>` exits 0 (report-only
  path oap/reports/014-i-reviewed-private-online-owners.md, topology
  declaration verified); `git ls-remote origin
  refs/heads/oap/014-authenticated-answer-api` and `gh pr view 16` show
  the remote branch and PR head at this report commit; the remote report
  bytes and the report-only diff are re-verified after the push.
- Mock/live distinction: every local proof in this report used bounded
  disposable synthetic fixtures with no network, keys, GPU or model
  download and no live model requests. Hosted CI at the 014-i head had
  not been observed in this conversation; this report certifies no
  future push or check outcome at the report head. The 014-i head must
  pass every required hosted job, which the strategy verifies on
  publication.

## Documentation impact

No documentation file is in the order's allowed paths, so no behavioral
documentation changed in this round. The received owner boundaries are
self-documented in the received module docstrings and recorded in this
report; per the order, public operator documentation belongs with the
composed route proof.

## DHA and boundaries

Order DHA: Decision NONE; no critical append was performed. Preserved
resources: installed services, running models, protected files and the
real corpus (disposable local synthetic resources only; scratch confined
to /dev/shm/rr.lcW9hHOY). The existing installed client, model, profile
and auth settings were preserved. Baseline NOT_RUN. No release, tag or
deployment. No merge was performed; PR 16 remains open for strategic
review. The existing response reader was preserved and control was not
replayed.

## Limitations and remaining work

- Required hosted jobs on the 014-i head: verification belongs to the
  strategy on publication; this report cannot certify its own push or
  checks.
- Public transport, normal answer ownership, final source-span delivery
  and installed model/gateway qualification remain separately dependent
  work per the order's non-goals; the private components carry only
  their evidenced software behavior.
- The known runtime qualification boundary is preserved: no live model
  requests, large downloads or sensitive corpus access occurred in this
  round.
