# OAP Coding Report — 014-j

Identifier: 014-j
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Round base commit: 208afd5638caa3766477260c31849a55f308d2fc
Transcript commit: 783540ba704e294165f58e59c2e743548cb5cfd8
Implementation head SHA: 5dc8ae75f3cb8d8bc63347cd2948a447b3b5d579
Report publication commit: SELF

## Work and scope

Order 014-j (FINAL, PR mode AMEND_EXISTING_PR, unique open PR 16) received
the exact reviewed private historical catalog and search response
boundaries listed by the order on the same 014 PR: the online historical
source catalog, the online search route result owner and the online
historical source open-held. Each indexed donor retains its stated
prerequisite and product-only scope. Public transport, final source-span
delivery and installed model/gateway qualification are outside this
receiving scope per the order's non-goals.

This conversation is the canonical round for order 014-j: the sole
external wrapper had already consumed the exact 014-j control before this
wake (the original send receipt
`STRATEGIC_HOME/.oap-state/control-send-014-j.json`, state
ATTEMPTED_BEFORE_SEND, 2026-12-24T02:43:39.784637+00:00, and
`STRATEGIC_HOME/.oap-state/control-consumed-014-j.json`, state
CONSUMED_BEFORE_WAKE, 2026-12-24T02:43:39.829466+00:00). The control was
not read again or replayed; no canonical OAP FIFO reader was opened in
this round, and the existing installed client, model, profile and auth
settings were preserved.

GitHub was reconciled in the canonical checkout before any mutation:
`git ls-remote origin refs/heads/main` =
`1c7b2e9befa17a2fb8aee8997f46dddc03910139` (the order's exact accepted
main); `gh pr list --state open` = the single open PR 16; `gh pr view 16
--json number,state,headRefName,headRefOid,baseRefName,autoMergeRequest`
= OPEN, base main, head ref `oap/014-authenticated-answer-api` at
`208afd5638caa3766477260c31849a55f308d2fc` (the exact prior 014-i report
head, the round base), no auto-merge request. The prior report was
verified there before any Git write: the 014-i report bytes at the round
base carry SHA-256
8814f389cdc0ba690e7e6ef37bba4d8833cc9f1f954f5544ac98cbdd6d24f0a8
(25,395 B). The canonical working tree carried only the pending
transcript bytes (modified `oap/active` with the exact `014-j\n`
pointer, untracked order file byte-equal to the supervision workorder
copy, SHA-256
661cb76b36fb08b4c7e88eae60a2744da524e72cbcea6173c3dae9906cdd6169) before
the transcript commit, with the receiving index and prior disposition
staged from the supervision workorders. The supervision workorder copies
were verified against the order's exact digests before use: receiving
index (SHA-256
bc12c28d1916a84a546cd45b2793e9c8377cf54f67a7dd55f2be4b266121013e, 5,936
B) and the prior interim disposition (SHA-256
8fdbd7a29b4efc05ae2e139ef2cfbf65b12cf2361634d6907ae98cd9aeadf34c, 2,066
bytes); the order's Architecture SHA-256
4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
equals ARCHITECTURE.md and Governance SHA-256
27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc equals
oap/governance/MANIFEST.json. All three donors' approved local
resolutions and response-consumed receipts were re-verified byte- and
digest-exact against the receiving index entries, and the index's exact
receiving proof record (decision QUALIFIED_EXACT_014_RECEIVING_TREE over
product tree ce34ca9cc08247dcd7c517c128932f2957248a30, 277 tests,
required_skips 0, SHA-256
16ab82ea081e3ccad66d087198a210dc8be3e68ab697f12e433f620cdc9b3f07) was
re-verified against its indexed digest.

Commits on branch `oap/014-authenticated-answer-api` (unique PR 16, base
main):

- Transcript `783540ba704e294165f58e59c2e743548cb5cfd8`, sole child of
  the prior report head 208afd5638caa3766477260c31849a55f308d2fc,
  changing exactly the strategic transcript: `oap/active`
  (`014-j\n`), `oap/orders/014-j-reviewed-online-route-and-source-owners-
  held.md` (the FINAL order, byte-equal to the supervision copy, SHA-256
  661cb76b36fb08b4c7e88eae60a2744da524e72cbcea6173c3dae9906cdd6169),
  `oap/reviews/014-j-online-receiving-index-held.json` (SHA-256
  bc12c28d1916a84a546cd45b2793e9c8377cf54f67a7dd55f2be4b266121013e) and
  `oap/reviews/014-i-receiving-resolution.json` (SHA-256
  8fdbd7a29b4efc05ae2e139ef2cfbf65b12cf2361634d6907ae98cd9aeadf34c,
  2,066 bytes), each byte-equal to the supervision workorder copies.
- Implementation `5dc8ae75f3cb8d8bc63347cd2948a447b3b5d579`, sole child
  of the transcript, changing exactly the 7 indexed product paths. The
  complete implementation tree equals the verified product-only tree
  `ce34ca9cc08247dcd7c517c128932f2957248a30` modulo exactly the four
  transcript paths, and `git diff --check` from the round base to the
  implementation is clean.

The three received boundaries, each independently reviewed and locally
qualified with the approved local resolution, report and
response-consumed receipt indexed per donor:

1. online-historical-source-catalog (donor report commit
   c3262fed2a71a29ea02d393802d0e37f03578aed, implementation
   3b067a2d7a4c24409ed2be6ce721f4ea86e0e599): the private historical
   catalog entry binding the actual retained immutable catalog to the
   registered address under the original source end.
   `raw_snapshot_catalog` materializes the same exact catalog through one
   active source-only historical capture, borrowing the owner guard
   continuously across the protected work: it captures the actual held
   envelope, its authorization with its own stored end, the held value
   and their common finite original end under the guard before the first
   revalidation, starts the relative cap at entry and clips the work to
   the preserved original end, revalidates the held source-only state
   under that original end before protected work and again after the
   exact catalog is staged, and at every guarded cut (before the first
   observation, before the protected work, before the terminal
   observation and at the final decision) requires the authorization's
   own stored end to stay the captured original end and the captured
   source-span admission's registered snapshot identity to equal the
   exact held snapshot identity, with the same effective deadline checked
   immediately before the terminal observation; it grants no query
   authority and every ordinary failure is one fixed content-free
   refusal. `tests/integration/
   test_private_online_historical_source_catalog.py` (new) witnesses the
   registered catalog binding over bounded synthetic fixtures.
2. online-historical-source-open-held (donor report commit
   1b150c9cd6248123887be063728390d9a01484a2, implementation
   ad9fa15f0b678534c85f9bf43edc1d0319a949a5): the private historical
   opener using the catalog to return the registered literal source span
   while preserving the original authorization and deadline.
   `private_online_source_read` (the bounded private borrowed held-pin
   source span read over the exact established admission) composes the
   reviewed bounded revision/span address lookup with the existing 013
   fresh cited-original reopen (`private_citation_source.open_cited_
   original_source`, bounded exact cited original reopen over the held
   retained original evidence) over one exact operator-supplied active
   enriched PinOwner under one already fixed original monotonic end: the
   lookup returns the exact existing registry record, and an unknown or
   invalid address performs no current policy or source-store read at
   all (the refusal is raised before the opener is entered); both
   immutable retained contexts are bound to the opener's actual retained
   context before original excerpt work; the opener keeps its genuine
   separate current sources:read policy, its canonical exact document
   scope rule, its exact retained row binding and its read and release
   rechecks, with the inherited answer request state conveying no source
   authority and no catalog fetched ahead of its genuine source
   admission; one fixed content-free refusal covers unknown,
   unavailable, currently denied and context-mismatched addresses, and
   the held pin's original authorization and its own stored end are
   preserved through release. `tests/integration/
   test_private_online_historical_source_open_held.py` (new) witnesses
   the held historical source and its original authorization through
   release over bounded synthetic fixtures.
3. online-search-route-result-owner (donor report commit
   96fb676e5ffc9b85df79902887406681891c9e2c, implementation
   24aa0518ebdfdaf9853df9f7de93346974bd09e2): the private trusted search
   request route staging the complete response and checking the exact
   admission and original end immediately before its final live policy
   observation, using those bindings again for the decision.
   `private_online_search_route` is one private bounded composition of
   the existing typed body/operation admission
   (`private_online_route_admission._admit_online_route_request_fixed_
   end`) and the normal owned search (`private_online_search_owner.
   _execute_admitted_online_search_owner`) into one trusted search
   request route (ARCH 13.3, 14.4 and 16.1-16.4 boundary), stopping at
   one transport-neutral private route result: the trusted server
   supplies the bounded request ID, the exact original absolute
   monotonic end, the allowed body and result limits, the existing ready
   serving resources and the trusted response byte ceiling, while the
   request supplies none of those; the admitted envelope's one original
   end binds every phase with no relative reset, the guarded enriched
   pin stays owned by the search owner, and the complete projected
   response is staged only after the owned closure through the existing
   strict search wire under the trusted positive transport byte ceiling,
   or refused there with its fixed content-free cause before any response
   bytes are released; the exact server request identity and the exact
   original end supplied by the trusted server are the original expected
   values bound to the trusted caller arguments as ordered.
   `tests/integration/test_private_online_search_route.py` (new)
   witnesses the staged search response and its exact original admission
   at the final observation over bounded synthetic fixtures.

Role in the remaining composed evidence work: these three boundaries are
the bounded trusted inputs the composed online answer route consumes
next - the retained immutable historical catalog bound to the registered
address under the original source end, the private historical opener
returning the registered literal source span under the preserved original
authorization and deadline, and the search route result owner binding
the complete staged response to the exact admission and original end
checked immediately before the final live policy observation. The normal
online route, public transport and operational qualification remain
separately dependent work per the order.

Exact postimages staged at the implementation head (path | bytes |
SHA-256 | source):

| src/slaif_raggedized_helper/raw_snapshot_catalog.py | 31409 | ca49ddb289c5aff93444df142c4dcc316972b5c66da2484f814b91e3936c4e0e | donor blob a9ef73c4 (c3262fed) |
| tests/integration/test_private_online_historical_source_catalog.py | 58919 | dd6420554516fa84d8c8893897bf060acbda57cf7ea9984683cae9a43e7e2629 | donor blob af0e9a14 (c3262fed) |
| src/slaif_raggedized_helper/private_online_search_route.py | 23247 | cc56b99b844ddb4277a25de8c19951d501252fdb44cd05e14f39f6b6a77a113a | donor blob 0c7f7565 (96fb676e) |
| tests/integration/test_private_online_search_route.py | 88134 | 25aaa8f8409d67c6ad3da52922eb19dc952c6d8909c53a1f6fc1f1a496e6e0fc | donor blob 776562f6 (96fb676e) |
| src/slaif_raggedized_helper/private_citation_source.py | 40314 | c891b4989ac990ece07f87c490d2a6574724569b7f100b4c4dc15cc486255727 | donor blob bf9c5f36 (1b150c9c) |
| src/slaif_raggedized_helper/private_online_source_read.py | 48092 | 0b2c3f922734e4de21f5761954829f90dd431f3216b58792d0d237e980c16cc8 | donor blob f7036284 (1b150c9c) |
| tests/integration/test_private_online_historical_source_open_held.py | 39754 | 09a05df633a55002082f038d9fc6d43e0f42080e2d9d3579ed39a044ff5ceef3 | donor blob 4dab0981 (1b150c9c) |

## Acceptance evidence

1. Reconcile and transcript. GitHub reconciliation as recorded in Work
   and scope; the original consumed 014-j control receipt confirmed
   present with state CONSUMED_BEFORE_WAKE (the original send receipt
   state ATTEMPTED_BEFORE_SEND); the canonical starting state held only
   the order, active pointer, receiving index and prior disposition
   pending. The transcript commit
   783540ba704e294165f58e59c2e743548cb5cfd8 is the sole
   child of the prior report head 208afd5638caa3766477260c31849a55f308d2fc
   and changes exactly the four transcript paths with the byte-equal
   strategic bytes (verified by `git diff --name-only` against the base
   and by byte-comparing each staged blob to the supervision workorder
   copies).
2. Staged donor blobs. All 7 postimages are byte/blob-exact against the
   receiving index (bytes and SHA-256); every blob is additionally
   blob-equal to its approved donor report commit and to the verified
   product-only tree ce34ca9cc08247dcd7c517c128932f2957248a30; the three
   preimages equal the base blobs exactly (raw_snapshot_catalog.py =
   aa96e8dca3e2db13f42013fbc94af3cb0be27d10,
   private_citation_source.py =
   5f0ff8af66e902c628c09b64330a98c60cbbeb28,
   private_online_source_read.py =
   4715603580c639d30872319ea8dd394784740d64) and the four remaining
   paths were absent at the base. `git diff --name-only`
   transcript-to-implementation is exactly the 7 object paths; the
   implementation tree differs from the verified product-only tree by
   exactly the four transcript paths; `git diff --check` base-to-
   implementation is clean; all 7 regular source modes are 100644; the
   staged child has the transcript as its sole parent, so no donor
   ancestry was introduced.
3. Bounded receiving proof. The exact bounded receiving proof
   (`/dev/shm/oap-014j-proof-receiving-v2.py` over the receiving index,
   scratch /dev/shm/rr.RIwkRV3C) exited 0 with decision
   QUALIFIED_EXACT_014_RECEIVING_TREE, 277 tests over 13 files,
   required_skips 0, and no skipped/xfailed/xpassed/failed line in the
   log. Every group ran under wall 120 s, CPU 60 s and AS 1 GiB on a
   pinned core over disposable local synthetic fixtures in a private
   short-lived Unix-socket scratch. The required observations are
   recorded: the registered catalog binding (test_private_online_
   historical_source_catalog.py, 16 witnesses, the retained immutable
   catalog bound to the registered address under the original source
   end with the authorization's own stored end held at every guarded
   cut), the held historical source and its original authorization
   through release (test_private_online_historical_source_open_held.py,
   12 witnesses, the registered literal source span returned under the
   preserved original authorization and deadline with the fixed
   content-free refusals before any opener work), and the staged search
   response and its exact original admission at the final observation
   (test_private_online_search_route.py, 13 witnesses, the complete
   staged response under the one original end with the exact admission
   and original end checked immediately before the final live policy
   observation). The private answer owner is not indexed in this round,
   so the bounded private answer lifecycle condition is not triggered.
   Every indexed scope and the affected ordinary callers are included;
   per-file literal evidence (file: passed count):
   tests/integration/test_enriched_retained_catalog_composition.py:
   3 (regression, the retained enriched catalog composition the
   historical catalog materializes over);
   tests/integration/test_private_answer_citation_source.py:
   5 (regression, the exact cited original reopen the opener composes);
   tests/integration/test_private_online_fresh_source_owner.py:
   12 (regression, the fresh source owner over the same registry);
   tests/integration/test_private_online_historical_source_catalog.py:
   16 (the registered catalog binding: the retained immutable catalog
   bound to the registered address under the original source end, the
   held guard and borrowed binding, the terminal observation and the
   fixed content-free refusals);
   tests/integration/test_private_online_historical_source_open_held.py:
   12 (the held historical source and its original authorization
   through release: the registered literal source span, the retained
   context bindings before original excerpt work, the opener's genuine
   rechecks and the preserved original end);
   tests/integration/test_private_online_historical_source_pin.py:
   9 (regression, the source-only historical pin the catalog and opener
   capture);
   tests/integration/test_private_online_search_owner.py:
   10 (regression, the owned search the route composes);
   tests/integration/test_private_online_search_result.py:
   10 (regression, the search response projection the route stages);
   tests/integration/test_private_online_search_route.py:
   13 (the staged search response and its exact original admission at
   the final observation: the trusted server-supplied end and limits,
   the one original end binding every phase, the staged wire response
   and the fixed content-free refusals);
   tests/integration/test_private_online_source_span_open_held.py:
   7 (regression, the borrowed held-pin source span read the opener
   joins);
   tests/unit/test_private_online_refusal_wire.py:
   40 (regression, the transport-neutral refusal vocabulary the route
   result stops at);
   tests/unit/test_private_online_route_admission.py:
   72 (regression, the typed body/operation admission the route
   composes);
   tests/unit/test_private_policy_selection.py:
   68 (regression). Proof log:
   /dev/shm/rr.RIwkRV3C/receiving-proof.log, 10,627 bytes,
   SHA-256 0ed6c21357c06c8b9b417455a11a03b6bbcaf97aa15f1c9b6e6bae176db8ebe0;
   the per-file counts reproduce the index's exact receiving proof
   record (277 total). Baseline NOT_RUN; DHA NONE.
4. Publication. This immutable SELF report is committed as the
   implementation's sole report-only child (path
   oap/reports/014-j-reviewed-online-route-and-source-owners-held.md,
   changing only that path), the same PR branch is pushed with no other
   ref, and the exact remote report bytes, report-only diff,
   first-parent identity and remote head are verified with the transfer
   verifier `--report` run and the remote checks recorded in
   Verification, before the original response is sent once.

## Verification

- Reconciliation: `git ls-remote origin refs/heads/main` ->
  1c7b2e9befa17a2fb8aee8997f46dddc03910139; `gh pr list --state open` ->
  only PR 16; `gh pr view 16 --json number,state,headRefName,headRefOid,
  baseRefName,autoMergeRequest` -> OPEN,
  oap/014-authenticated-answer-api, 208afd5638caa3766477260c31849a55f308d2fc,
  main, no auto-merge request.
- Transfer verifier (pre-report):
  `python3 -B /dev/shm/oap-014-verify-continuation-transfer.py
  <supervision>/workorders/014-j-online-receiving-index-held.json
  <supervision>/workorders/014-j-reviewed-online-route-and-source-owners-
  held.md 783540ba704e294165f58e59c2e743548cb5cfd8
  5dc8ae75f3cb8d8bc63347cd2948a447b3b5d579`
  exited 0 with output: identifier 014-j, base
  208afd5638caa3766477260c31849a55f308d2fc,
  transcript 783540ba704e294165f58e59c2e743548cb5cfd8,
  implementation 5dc8ae75f3cb8d8bc63347cd2948a447b3b5d579, objects 7,
  product tree ce34ca9cc08247dcd7c517c128932f2957248a30.
- Bounded receiving proof:
  `python3 -B /dev/shm/oap-014j-proof-receiving-v2.py
  <supervision>/workorders/014-j-online-receiving-index-held.json
  /dev/shm/rr.RIwkRV3C/receiving-proof.json` exited 0; JSON decision
  QUALIFIED_EXACT_014_RECEIVING_TREE, total 277, required_skips 0,
  baseline NOT_RUN, dha NONE.
- Predecessor hosted nonpass (recorded per the order): the exact prior
  014-i report head 208afd5638caa3766477260c31849a55f308d2fc carries CI
  run 51460032215 with conclusion failure. The "Product tests (Python
  3.12)" job failed twice on the same head (attempt 1 job
  159022752531, attempt 2 job 159045642891) with the same terminal
  signature: the pytest process was signaled after the ordered 1,701
  pass markers and its pass summary (attempt 2 supervisor record: child
  signal 9, exit code 131, group B NOT_RUN, product integration
  SKIPPED, signal origin UNPROVEN), while the other four required jobs
  (Product tests (Python 3.14) and OAP tests (Python 3.12/3.13/3.14))
  succeeded. The prior interim disposition
  (oap/reviews/014-i-receiving-resolution.json, decision
  CONTINUE_SAME_014_PR_WITH_UNRESOLVED_REQUIRED_PYTHON_312_CHECK)
  records both attempts. The pending required check is cleared only
  through the unchanged full hosted workflow on the new exact head.
- Push: `git push origin HEAD:refs/heads/oap/014-authenticated-answer-
  api` moves the remote branch from
  208afd5638caa3766477260c31849a55f308d2fc to the implementation head;
  `git ls-remote origin refs/heads/oap/014-authenticated-answer-api` =
  the implementation head before the report commit.
- Post-publication (recorded after the report commit): the transfer
  verifier repeated with `--report <report sha>` exits 0 (report-only
  path oap/reports/014-j-reviewed-online-route-and-source-owners-held.md,
  topology declaration verified); `git ls-remote origin
  refs/heads/oap/014-authenticated-answer-api` and `gh pr view 16` show
  the remote branch and PR head at this report commit; the remote report
  bytes and the report-only diff are re-verified after the push.
- Mock/live distinction: every local proof in this report used bounded
  disposable synthetic fixtures with no network, keys, GPU or model
  download and no live model requests. The hosted CI at the 014-j
  implementation head and this report head has not been observed in this
  conversation; this report certifies no future push or check outcome at
  the report head. The 014-j head must pass every required hosted job,
  which the strategy verifies on publication.
- Workflow, partition, inventory, resource ceilings and workflow gating
  are preserved: the implementation commit changes only the 7 indexed
  product paths and no workflow, partition, inventory, ceiling or gating
  file was touched.

## Documentation impact

No documentation file is in the order's allowed paths, so no behavioral
documentation changed in this round. The verified owner boundaries with
their bounded trusted inputs and the real original-source and controlled
worker evidence are recorded in this report; per the order, public
operator documentation belongs with the composed route proof.

## DHA and boundaries

Order DHA: Decision NONE; no critical append was performed. Preserved
resources: installed services, running models, protected files and the
real corpus (disposable local synthetic resources only; scratch confined
to /dev/shm/rr.RIwkRV3C). The existing installed client, model, profile
and auth settings were preserved. Baseline NOT_RUN. No release, tag or
deployment. No merge was performed; PR 16 remains open for strategic
review. The existing response reader was preserved and the control was
not replayed.

## Limitations and remaining work

- Required hosted jobs on the 014-j head (including the previously
  failing Python 3.12 product job on the predecessor head): verification
  belongs to the strategy on publication; this report cannot certify its
  own push or checks.
- Public transport, final source-span delivery and installed
  model/gateway qualification remain separately dependent work per the
  order's non-goals; the private components carry only their evidenced
  software behavior.
- The known runtime qualification boundary is preserved: no live model
  requests, large downloads or sensitive corpus access occurred in this
  round.
