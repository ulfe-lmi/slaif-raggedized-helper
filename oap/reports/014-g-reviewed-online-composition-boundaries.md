# OAP Coding Report — 014-g

Identifier: 014-g
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Round base commit: 9489c46ff2ab855c2e036f8848faf81f79b80b93
Transcript commit: c6d469fd921f4b52d3e3bb21eac23e2573a2953e
Implementation head SHA: 7e3662b1977b9ab90c34c16974abf91b05043178
Report publication commit: SELF

## Work and scope

Order 014-g (FINAL, PR mode AMEND_EXISTING_PR, unique open PR 16) received
the exact reviewed online composition boundaries listed by the order on the
same 014 PR: the online retained product query, the online source span open
held, the online current evidence authority, the online query pin and the
online fresh source owner. Each indexed donor retains its stated
prerequisite and product-only scope. The normal online route, public
transport and operational qualification remain separately dependent work;
the authenticated public route and installed model/gateway qualification
are outside this round.

This conversation is the resumed canonical round: the original exact 014-g
control was consumed before wake (the original verified control receipt
`STRATEGIC_HOME/.oap-state/control-consumed-014-g.json`, state
CONSUMED_BEFORE_WAKE, 2026-12-23T18:13:50Z). The existing installed
client, model, profile and auth settings were preserved, the existing
response reader (the sole 014-g strategic signal-wait wrapper) was
preserved and control was not replayed; no canonical OAP FIFO reader was
opened in this round.

GitHub was reconciled in the canonical checkout before any mutation:
`git ls-remote origin refs/heads/main` =
`1c7b2e9befa17a2fb8aee8997f46dddc03910139` (the order's exact accepted
main); `gh pr list --state open` = the single open PR 16; `gh pr view 16
--json number,state,headRefName,headRefOid,baseRefName,autoMergeRequest`
= OPEN, base main, head ref `oap/014-authenticated-answer-api` at
`9489c46ff2ab855c2e036f8848faf81f79b80b93` (the exact prior 014-f report
head, the round base), no auto-merge request. The prior report was
verified there before any Git write: the 014-f report bytes at the round
base carry SHA-256 8e5078eba5dcb6900d0f90a9149f5245f7ebcd5f82c4351dc79dfddec2fae338
(20,615 B). The canonical working tree carried only the pending transcript
bytes (modified `oap/active` with the exact `014-g\n` pointer, untracked
order file byte-equal to the supervision workorder copy) before the
transcript commit, with the receiving index and prior disposition staged
from the supervision workorders. The supervision workorder copies were
verified against the order's exact digests before use: receiving index
(SHA-256
b53432ffb8193a22bef2aba4d1bd19889ea064ac5f9fee67a86cf3ae30a03285) and the
prior interim disposition (SHA-256
c6f89673b0acbb9010a9ac2492f3077af43c3fcfff878adbd2d34476b0da4439, 834
bytes); the order's Architecture SHA-256
4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
equals ARCHITECTURE.md and Governance SHA-256
27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc equals
oap/governance/MANIFEST.json. All five donors' approved local resolutions
(each decision
QUALIFIED_EXACT_014_LOCAL_CANDIDATE_FOR_COMPOSITION) and
response-consumed receipts were re-verified byte- and digest-exact against
the receiving index entries, and the index's exact receiving proof record
(decision QUALIFIED_EXACT_014_RECEIVING_TREE over product tree
2223f050c2fb5b30c403686c8f501e9ed6ad1676, 210 tests, required_skips 0,
SHA-256
24cb2c8eaa0e89aef0873a5c8eea527c5656936d5c84d3180ca461241d7daba0) was
re-verified against its indexed digest.

Commits on branch `oap/014-authenticated-answer-api` (unique PR 16, base
main):

- Transcript `c6d469fd921f4b52d3e3bb21eac23e2573a2953e`, sole child of the
  prior report head 9489c46ff2ab855c2e036f8848faf81f79b80b93, changing
  exactly the strategic transcript: `oap/active` (`014-g\n`),
  `oap/orders/014-g-reviewed-online-composition-boundaries.md` (the FINAL
  order, byte-equal to the supervision copy, SHA-256
  25d3db4e3d01f066453ec98d477879758a183ca5f2556b541f7bc128e9bf6973),
  `oap/reviews/014-g-online-receiving-index.json` (SHA-256
  b53432ffb8193a22bef2aba4d1bd19889ea064ac5f9fee67a86cf3ae30a03285) and
  `oap/reviews/014-f-receiving-resolution.json` (SHA-256
  c6f89673b0acbb9010a9ac2492f3077af43c3fcfff878adbd2d34476b0da4439, 834
  bytes), each byte-equal to the supervision workorder copies.
- Implementation `7e3662b1977b9ab90c34c16974abf91b05043178`, sole child of
  the transcript, changing exactly the 10 indexed product paths. The
  complete implementation tree equals the verified product-only tree
  `2223f050c2fb5b30c403686c8f501e9ed6ad1676` modulo exactly the four
  transcript paths, and `git diff --check` from the round base to the
  implementation is clean.

The five received boundaries, each independently reviewed and locally
qualified with the approved local resolution, report and
response-consumed receipt indexed per donor:

1. online-retained-product-query (lane PAR-014-
   RETAINED-PRODUCT-QUERY-A, implementation 48c043a81f116af36ac2c9eec714e2217256cf73,
   report commit e9356140cbec2577e620221d5e90814e1108e8bb): the typed
   owner's optional exact product carried through the existing private
   fixed-end retained rerank entry. `raw_snapshot_query.py` (over the
   verified preimage blob fb6f32eeffa0753231dedc8b5be13cf94994d3b3) admits
   the optional exact product in the bounded internal caller-owned
   absolute end entry `_search_retained_rerank_data_fixed_end` before the
   bound-state validation and any policy, model or catalog work, through
   the exact strict UTF-8 product bound established by the typed request
   owner (the `private_online_request.MAX_PRODUCT_CHARS` nonempty
   strictly UTF-8-encodable str bound, omission stays None), carries it
   unchanged with the same exact end into the reviewed private product
   hybrid path (`raw_hybrid_search._search_enriched_product`) over the
   same held catalog, and refuses a failed product composition without
   selecting the unfiltered path while an omitted product preserves the
   existing normal call shape and query identity; the two hybrid
   dispatches share the validated ranking arguments;
   `tests/integration/test_online_retained_product_query.py` (new)
   witnesses the admitted product carried through the fixed-end entry,
   the refused product bounds and the omitted-product parity.
2. online-source-span-open-held (lane PAR-014-SOURCE-SPAN-OPEN-HELD-A,
   implementation e61e4b3a65745d19da614e5319882749d8eb6142, report commit
   e1085f380c2e0631a181c334bb94399ef8bf984f): the bounded private borrowed
   held-pin source span read from the exact factory-owned pre-acquisition
   source span admission. The one private borrowed held-pin entry
   `private_online_source_read.read_source_span_held` composes the
   existing original opener's verified selector, scope, revision,
   retained catalog and row admission and the actual original excerpt for
   the already established `SourceSpanAdmission` over an active borrowed
   enriched pin, keeping the already owned single source-only policy
   admission and its original absolute end; `private_citation_source.py`
   (over the verified preimage blob 7b8a83123783924a44b68f065fc99f98dd66b39a)
   lets the same shared original opener serve the held route: on the held
   route it rechecks the one supplied source-read authorization under the
   same one exact end immediately before the held directory
   revalidation, before the retained catalog materialization and before
   the original excerpt work, through the unchanged fixed boundary
   sequence, while the fresh direct entry passes no held admission and
   keeps its legacy fixed profile;
   `tests/integration/test_private_online_source_span_open_held.py`
   (new) witnesses the borrowed held-pin read, the separate initial
   current admission and all actual release rechecks, and the held-route
   refusals.
3. online-current-evidence-authority (lane PAR-014-
   CURRENT-EVIDENCE-AUTHORITY-A, implementation 52c7d3bc4edeb9968c33519b3b8a48a30c52c899,
   report commit 420dc77836fe30e0177a84961ff5187708158532): the private
   trusted current evidence-authority provider consumed by the existing
   normal retained evidence owner. `private_online_evidence_authority.py`
   (new) takes the exact existing
   `private_online_operation_admission.OnlineOperationAdmission` returned
   by the genuine trusted online-operation fixed-end entry (the exact
   admitted `private_policy_request.PolicyRequestAdmission` alongside the
   immutable owner binding to the trusted route's exact required
   operations), the already held genuine enriched
   `raw_snapshot_pin.PinOwner` and the optional nominal restrictions, and
   yields, at every invoked protected stage, the existing
   `source_evidence.ExcerptAuthority` for the stage's explicit
   document/revision/scope-checksum identity; a bare
   `PolicyRequestAdmission` is refused at preparation and no detached
   required-operations argument, deadline, callback, selector, view bytes,
   grants or match DTO is accepted; it reuses the reviewed query-
   authority machinery (non-reacquiring held enriched capture
   verification, the bounded coherent isolated snapshot of the retained
   selected policy verified against the exact semantic identity bound by
   the original admission, the verified selected principal's exact
   admitted grant and operation bindings, the bounded DTO admission, and
   the genuine recheck under the same remaining original end) with zero
   new policy admission cycles; the one absolute request end is bound at
   preparation as the original finite absolute end and is never reset or
   extended; `tests/integration/test_private_online_evidence_authority.py`
   (new, 36 witnesses, fully synthetic) covers the preparation refusals,
   the per-stage authority over a real PinOwner enriched acquisition, the
   end-mismatch refusal and the changed-restriction refusal.
4. online-query-pin (lane PAR-014-ONLINE-QUERY-PIN-A, implementation
   356cfeb1a6ed217027868552c118825debf2b2fd, report commit
   61f997699b6c925abfbaff3201403369401fe9e6): the bounded private owned
   enriched pin start from the exact factory-produced online search or
   answer route admission. `raw_snapshot_pin.py` (over the verified
   preimage blob 947b2ad00634604a9e47fbda1ac2307ae01e2bde) adds the one
   private owned enriched pin start
   `PinOwner._acquire_admitted_online_route`, which, before normal query
   work, takes the exact factory-produced online route admission of
   `private_online_route_admission._admit_online_route_request_fixed_end`
   over already opened, approved stores: the route binds its own exact
   trusted operation pair - the already witnessed search or answer
   binding, including sources:read - to the matched current selected
   principal under the original absolute end, the operator-owned profile
   supplies the configured original and derived stores, the approved
   enriched loader context, the selected snapshot identity and generation,
   and the request supplies none of those; the existing legacy and
   source-span pin starts and the finite cleanup/close behavior are
   preserved unchanged;
   `tests/integration/test_private_online_query_pin.py` (new) witnesses
   the authorized online route pin start, the changed selection or
   snapshot refusals, the late completion refusal and the exact close.
5. online-fresh-source-owner (lane PAR-014-FRESH-SOURCE-OWNER-A,
   implementation 0ad99bbbf54924da589d8d850add5b8a1aa25df0, report commit
   26b82b4e9e52597af761bbba0f5d99729578d57c): the normal source-span
   owner composing the server-owned request context, the current
   source-over-registered-address gate, the reviewed owned source pin
   start and the borrowed original opener. `private_online_source_read.py`
   (over the verified preimage blob
   edad0582876a5aec3dc5120e5265174853c9a686) adds the one private normal
   source-span owner `read_source_span_owner`, which composes the current
   source-over-registered-address gate
   `private_online_source_read.admit_source_span`, the reviewed owned
   source pin start `raw_snapshot_pin.PinOwner._acquire_admitted_source_
   span` and the borrowed original opener
   `private_online_source_read.read_source_span_held` under one owner-
   established absolute source deadline that starts before lookup and
   remains the same through all three existing owners, with the one fixed
   content-free `SourceSpanRefused` covering unknown, unavailable,
   currently denied and context-mismatched addresses and a late success
   releasing no usable bytes; the existing bounded fresh-authority read
   and pre-acquisition admission entries keep their exact behavior;
   `tests/integration/test_private_online_fresh_source_owner.py` (new)
   witnesses the normal owner composition, the fixed single absolute
   deadline across the three owners, the gate refusals and the exact
   release behavior.

Role in the remaining composed evidence work: these five boundaries are
the bounded trusted inputs the composed online answer path consumes next
- the retained product query carrying the typed owner's exact validated
product into the reviewed product hybrid path under the same owned
absolute end, the owned query pin start establishing the held enriched
pin from the genuine online route admission before query work, the
trusted current evidence authority reobserved under the original end at
every protected evidence stage, the borrowed held-pin source span read
serving the established admission through the shared original opener with
the fixed boundary rechecks, and the normal fresh source-span owner
composing gate, owned pin start and borrowed opener under one absolute
source deadline. The normal online route, public transport and
operational qualification remain separately dependent work per the order,
and the operator evidence contract accompanies the normal composed proof.

Exact postimages staged at the implementation head (path | bytes |
SHA-256 | source):

| src/slaif_raggedized_helper/raw_snapshot_query.py | 44282 | 0efbc8da455dddb23b103dd7b70bbb72f9d88c8ca45b8b14870ef2f03490aa6b | donor blob 390d90c6 (e9356140), preimage fb6f32ee |
| tests/integration/test_online_retained_product_query.py | 31295 | 7aae1d6dc8f94948a6caceb9a086b483efde30dbc9b0059668d967fcffbaa1c6 | donor blob ea33f056 (e9356140) |
| src/slaif_raggedized_helper/private_citation_source.py | 29260 | 2785079a2a88078445d7bdea09d504432f6ed739d94ae91654604549027802b1 | donor blob 5f0ff8af (e1085f38), preimage 7b8a8312 |
| tests/integration/test_private_online_source_span_open_held.py | 23139 | 64df8765e930c6f3b65c407be54d8d14f3101d0e879e081b779a40b24874fa11 | donor blob c617affd (e1085f38) |
| src/slaif_raggedized_helper/private_online_evidence_authority.py | 29118 | d6a1e732c699a94d287f4ceb7d080946ad4a9efdbe59f9e9e8d4ea4907b5451c | donor blob 5316ac67 (420dc778) |
| tests/integration/test_private_online_evidence_authority.py | 69357 | 2e859aa76358cd7b3f969e6aeaec48a15ff10053ead013265e444af9aad6399a | donor blob 297ab9b5 (420dc778) |
| src/slaif_raggedized_helper/raw_snapshot_pin.py | 46040 | 8d01b1b654b3d138f0a9ca2f7d4101b4b2d4ae04ac9df030ae8afbcd764c22ce | donor blob 9b1c5bf9 (61f99769), preimage 947b2ad0 |
| tests/integration/test_private_online_query_pin.py | 41690 | 4d5d0cef8b3220d3e5f49a4d9627ab4c8bf4194e8fa6fbef806a3600466e7cef | donor blob 271bcbbd (61f99769) |
| src/slaif_raggedized_helper/private_online_source_read.py | 36855 | df2a673414dd3f4b844cae02e7353496b28a6dd451389ebd2070ec3cd5fab01e | donor blob 47156035 (26b82b4e), preimage edad0582 |
| tests/integration/test_private_online_fresh_source_owner.py | 43181 | 07302e8231336a7e9e8fd61d98382713ee0fc751d135118a03ae7adb822ecc89 | donor blob cf256898 (26b82b4e) |

## Acceptance evidence

1. Reconcile and transcript. GitHub reconciliation as recorded in Work
   and scope; the original consumed 014-g control receipt confirmed
   present with state CONSUMED_BEFORE_WAKE; the canonical starting state
   held only the order, active pointer, receiving index and prior
   disposition pending. The transcript commit
   c6d469fd921f4b52d3e3bb21eac23e2573a2953e is the sole child of the
   prior report head 9489c46ff2ab855c2e036f8848faf81f79b80b93 and changes
   exactly the four transcript paths with the byte-equal strategic bytes
   (verified by `git diff --name-only` against the base and by byte-
   comparing each staged blob to the supervision workorder copies).
2. Staged donor blobs. All 10 postimages are byte/blob-exact against the
   receiving index (bytes and SHA-256); every blob is additionally
   blob-equal to its approved donor report commit and to the verified
   product-only tree 2223f050c2fb5b30c403686c8f501e9ed6ad1676; the four
   preimages equal the base blobs exactly (raw_snapshot_query.py =
   fb6f32eeffa0753231dedc8b5be13cf94994d3b3, private_citation_source.py
   = 7b8a83123783924a44b68f065fc99f98dd66b39a, raw_snapshot_pin.py =
   947b2ad00634604a9e47fbda1ac2307ae01e2bde, private_online_source_read.
   py = edad0582876a5aec3dc5120e5265174853c9a686) and the six remaining
   paths were absent at the base. `git diff --name-only` transcript-to-
   implementation is exactly the 10 object paths; the implementation tree
   differs from the verified product-only tree by exactly the four
   transcript paths; `git diff --check` base-to-implementation is clean;
   all 10 regular source modes are 100644; the staged child has the
   transcript as its sole parent, so no donor ancestry was introduced.
3. Bounded receiving proof. The exact bounded receiving proof
   (`/dev/shm/oap-014g-proof-receiving.py` over the receiving index,
   scratch /dev/shm/rr.z7gpioU0) exited 0 with decision
   QUALIFIED_EXACT_014_RECEIVING_TREE, 210 tests over 13 files,
   required_skips 0, and no skipped/xfailed/xpassed/failed line in the
   log. Every group ran under wall 120 s, CPU 60 s and AS 1 GiB on a
   pinned core over disposable local synthetic fixtures in a private
   short-lived Unix-socket scratch. Per-file literal evidence (file:
   passed count): tests/integration/test_enriched_snapshot_query_
   composition.py: 4 (regression, the retained snapshot query
   composition); tests/integration/test_online_hybrid_product_
   narrowing.py: 10 (regression, the bounded hybrid product narrowing);
   tests/integration/test_online_retained_product_query.py: 8 (the typed
   owner's optional exact product admitted before bound-state
   validation and carried unchanged with the same exact end into the
   reviewed product hybrid path, the refused product bounds and the
   omitted-product parity); tests/integration/test_private_evidence_
   answer.py: 6 (regression); tests/integration/test_private_online_
   evidence_authority.py: 36 (the trusted current evidence authority:
   the preparation refusals, the per-stage ExcerptAuthority over a real
   PinOwner enriched acquisition, the end-mismatch refusal and the
   changed-restriction refusal); tests/integration/test_private_online_
   fresh_source_owner.py: 12 (the normal source-span owner composition:
   the current source-over-registered-address gate, the reviewed owned
   source pin start and the borrowed original opener under one absolute
   source deadline, the gate refusals and the release behavior);
   tests/integration/test_private_online_query_authority.py: 25
   (regression, the trusted retained query authority); tests/integration/
   test_private_online_query_pin.py: 8 (the owned enriched pin start
   from the exact factory-produced online route admission with the
   changed selection and late completion refusals and the exact close);
   tests/integration/test_private_online_source_read.py: 8 (regression);
   tests/integration/test_private_online_source_span_open_held.py: 7
   (the borrowed held-pin source span read from the exact pre-acquisition
   admission with the fixed-boundary authorization rechecks and the
   separately counted initial admission and release rechecks);
   tests/integration/test_private_online_source_span_pin.py: 5
   (regression, the owned enriched pin start from the pre-acquisition
   source span admission); tests/integration/test_rerank_normal_
   composition.py: 13 (regression); tests/unit/test_private_policy_
   selection.py: 68 (regression). Proof log:
   /dev/shm/rr.z7gpioU0/receiving-proof.log, 14809 bytes, SHA-256
   f25813610a8b61a8f476caa8febf6b35ab6e37070a7a229402c8d72711466468;
   the per-file counts reproduce the index's exact receiving proof
   record (210 total). Baseline NOT_RUN; DHA NONE.

4. Publication. This immutable SELF report is committed as the
   implementation's sole report-only child (path
   oap/reports/014-g-reviewed-online-composition-boundaries.md, changing
   only that path), the same PR branch is pushed with no other ref, and
   the exact remote report bytes, report-only diff, first-parent identity
   and remote head are verified with the transfer verifier `--report` run
   and the remote checks recorded in Verification, before the original
   response is sent once.

## Verification

- Reconciliation: `git ls-remote origin refs/heads/main` ->
  1c7b2e9befa17a2fb8aee8997f46dddc03910139; `gh pr list --state open` ->
  only PR 16; `gh pr view 16 --json number,state,headRefName,headRefOid,
  baseRefName,autoMergeRequest` -> OPEN,
  oap/014-authenticated-answer-api,
  9489c46ff2ab855c2e036f8848faf81f79b80b93, main, no auto-merge request.
- Transfer verifier (pre-report):
  `python3 -B /dev/shm/oap-014-verify-continuation-transfer.py
  <supervision>/workorders/014-g-online-receiving-index.json
  <supervision>/workorders/014-g-reviewed-online-composition-
  boundaries.md c6d469fd921f4b52d3e3bb21eac23e2573a2953e
  7e3662b1977b9ab90c34c16974abf91b05043178`
  exited 0 with output: identifier 014-g, base
  9489c46ff2ab855c2e036f8848faf81f79b80b93, transcript
  c6d469fd921f4b52d3e3bb21eac23e2573a2953e, implementation
  7e3662b1977b9ab90c34c16974abf91b05043178, objects 10, product tree
  2223f050c2fb5b30c403686c8f501e9ed6ad1676.
- Bounded receiving proof:
  `python3 -B /dev/shm/oap-014g-proof-receiving.py
  <supervision>/workorders/014-g-online-receiving-index.json
  /dev/shm/rr.z7gpioU0/receiving-proof.json` exited 0; JSON decision
  QUALIFIED_EXACT_014_RECEIVING_TREE, total 210, required_skips 0,
  baseline NOT_RUN, dha NONE.

- Push: `git push origin HEAD:refs/heads/oap/014-authenticated-answer-api`
  moved the remote branch from 9489c46ff2ab855c2e036f8848faf81f79b80b93
  to the implementation head; `git ls-remote origin
  refs/heads/oap/014-authenticated-answer-api` = the implementation head
  before the report commit.
- Post-publication (recorded after the report commit): the transfer
  verifier repeated with `--report <report sha>` exits 0 (report-only
  path oap/reports/014-g-reviewed-online-composition-boundaries.md,
  topology declaration verified); `git ls-remote origin
  refs/heads/oap/014-authenticated-answer-api` and `gh pr view 16` show
  the remote branch and PR head at this report commit; the remote report
  bytes and the report-only diff were re-verified after the push.
- Mock/live distinction: every local proof in this report used bounded
  disposable synthetic fixtures with no network, keys, GPU or model
  download and no live model requests. Hosted CI at the 014-g head had
  not been observed in this conversation; this report certifies no future
  push or check outcome at the report head. The 014-g head must pass
  every required hosted job, which the strategy verifies on publication.

## Documentation impact

No documentation file is in the order's allowed paths, so no behavioral
documentation changed in this round. The received boundary contracts are
self-documented in the received module docstrings and recorded in this
report; the operator evidence contract accompanies the normal composed
proof.

## DHA and boundaries

Order DHA: Decision NONE; no critical append was performed. Preserved
resources: installed services, running models, protected files and the
real corpus (disposable local synthetic resources only; scratch confined
to /dev/shm/rr.z7gpioU0). The existing installed client, model, profile
and auth settings were preserved. Baseline NOT_RUN. No release, tag or
deployment. No merge was performed; PR 16 remains open for strategic
review. The existing response reader was preserved and control was not
replayed.

## Limitations and remaining work

- Required hosted jobs on the 014-g head: verification belongs to the
  strategy on publication; this report cannot certify its own push or
  checks.
- The normal online route, public transport and operational
  qualification remain separately dependent work per the order; the
  authenticated public route and installed model/gateway qualification
  are outside this round.
- The known runtime qualification boundary is preserved: no live model
  requests, large downloads or sensitive corpus access occurred in this
  round.
