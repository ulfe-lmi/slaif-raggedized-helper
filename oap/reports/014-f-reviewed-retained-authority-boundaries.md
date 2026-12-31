# OAP Coding Report — 014-f

Identifier: 014-f
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Round base commit: 5973e3895c519caf374042a613138e7b7f9750dc
Transcript commit: fca56b786b35350390f94b311c2e31fc1e12a6da
Implementation head SHA: 083f1a626c44095ddd0e33ab6443128ec1fca4c1
Report publication commit: SELF

## Work and scope

Order 014-f (FINAL, PR mode AMEND_EXISTING_PR, unique open PR 16) received
the exact reviewed retained query, evidence and source boundaries listed by
the order on the same 014 PR: the online retained query authority, the
online hybrid product narrowing and the online source span pin. Each indexed
donor retains its stated prerequisite and product-only scope. The normal
online route, public transport and operational qualification remain
separately dependent work; the authenticated public route and installed
model/gateway qualification are outside this round.

This conversation is the resumed canonical round: the original exact 014-f
control was consumed before wake (the original verified control receipt
`STRATEGIC_HOME/.oap-state/control-consumed-014-f.json`, state
CONSUMED_BEFORE_WAKE, 2026-12-23T15:12:06Z). Before this round's activation
the same conversation completed the isolated online-retained-query-authority
lane's local candidate (report-only child
3d21770aad9c2151991725ed3a15b6e2789aeb03 over the single lane response),
whose response-consumed receipt is indexed below as the first donor. The
existing installed client, model, profile and auth settings were preserved,
the existing response reader was preserved and control was not replayed; no
canonical OAP FIFO reader was opened in this round.

GitHub was reconciled in the canonical checkout before any mutation:
`git ls-remote origin refs/heads/main` =
`1c7b2e9befa17a2fb8aee8997f46dddc03910139` (the order's exact accepted main);
`gh pr list --state open` = the single open PR 16; `gh pr view 16 --json
number,state,headRefName,headRefOid,baseRefName,autoMergeRequest` = OPEN,
base main, head ref `oap/014-authenticated-answer-api` at
`5973e3895c519caf374042a613138e7b7f9750dc` (the exact prior 014-e report
head, the round base), no auto-merge request. The prior report was verified
there before any Git write: the 014-e report bytes at the round base carry
SHA-256 8497ecd6fe45b64df6042c86038cf316547640a07ce5deb4e2f1bc06a0aea42e,
matching the 014-e response receipt. The canonical working tree carried only
the pending transcript bytes (modified `oap/active` with the exact
`014-f\n` pointer, untracked order file byte-equal to the supervision
workorder copy) before the transcript commit, with the receiving index and
prior disposition staged from the supervision workorders. The supervision
workorder copies were verified against the order's exact digests before use:
receiving index (SHA-256
5b271467f2044c5112090cbda0c2e2f5fb30e0e11d1479b065b2d56737e6c83b) and the
prior interim disposition (SHA-256
4f86a3d1570f6d6483565cce1baa88e62c70e40e074306ac14618ce53fa74177, 834
bytes); the order's Architecture SHA-256 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
equals ARCHITECTURE.md and Governance SHA-256
27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc equals
oap/governance/MANIFEST.json. All three donors' approved local resolutions
and response-consumed receipts were re-verified byte- and digest-exact
against the receiving index entries.

Commits on branch `oap/014-authenticated-answer-api` (unique PR 16, base
main):

- Transcript `fca56b786b35350390f94b311c2e31fc1e12a6da`, sole child of the
  prior report head 5973e3895c519caf374042a613138e7b7f9750dc, changing
  exactly the strategic transcript: `oap/active` (`014-f\n`),
  `oap/orders/014-f-reviewed-retained-authority-boundaries.md` (the FINAL
  order, byte-equal to the supervision copy, SHA-256
  6602c5178c2f2c1f4487cff07d08a3efea7313d7ba8c970daff6c57d986afa63),
  `oap/reviews/014-f-online-receiving-index.json` (SHA-256
  5b271467f2044c5112090cbda0c2e2f5fb30e0e11d1479b065b2d56737e6c83b) and
  `oap/reviews/014-e-receiving-resolution.json` (SHA-256
  4f86a3d1570f6d6483565cce1baa88e62c70e40e074306ac14618ce53fa74177, 834
  bytes), each byte-equal to the supervision workorder copies.
- Implementation `083f1a626c44095ddd0e33ab6443128ec1fca4c1`, sole child of
  the transcript, changing exactly the 6 indexed product paths. The complete
  implementation tree equals the verified product-only tree
  `a64ce7b57c323bc6ae61aceb2db9785b993b0e66` modulo exactly the four
  transcript paths, and `git diff --check` from the round base to the
  implementation is clean.

The three received boundaries, each independently reviewed and locally
qualified with the approved local resolution, report and response-consumed
receipt indexed per donor:

1. online-retained-query-authority (lane PAR-014-RETAINED-QUERY-AUTHORITY-A,
   implementation 8c8dce3da5980f6b8dc7a82dccec5b402e861d11, report commit
   3d21770aad9c2151991725ed3a15b6e2789aeb03): the trusted current query
   policy provider consumed by the existing retained search entry.
   `src/slaif_raggedized_helper/private_online_query_authority.py` (new)
   takes the factory-owned private_policy_request.PolicyRequestAdmission
   from the actual private policy reader, the already held genuine enriched
   PinOwner, the exact trusted request question text and the effective
   immutable Restrictions; it re-admits the retained selected policy in
   memory, binds the operation tuple to the exact selected-policy principal
   and requires the verified reader grant covering search plus sources:read
   or answer plus sources:read (a source-only admission refuses at
   preparation without a usable provider), applies the exact bounded query
   text check before hashing under the original end, requires the existing
   exact search operation at the internal query boundary (the ordinary
   retained query always constructs it, including internally authorized
   answer retrieval), and derives the unavailable partitions from the
   retained selected policy's sorted document rules over the re-admitted
   exact held membership with zero-row entries included. The provider acquires
   and closes no pin, performs no full reload, source access, index,
   encoding, scoring or publication work, cannot widen admission, and covers
   every boundary refusal with the one fixed input-free refusal.
   `tests/integration/test_private_online_query_authority.py` (new, 25
   witnesses) covers the structural refusals and the genuine real finalized
   enriched directory witness over the exact current policy: everyday search
   served for the unaffected selection, the affected selection refused with
   the conservative whole-partition unavailability, the genuine fixed-end
   answer-only selected policy served through the ordinary retained query
   with its internal search observations, and the actually selected
   source-only policy refused at preparation with no usable provider.
2. online-hybrid-product-narrowing (lane PAR-014-HYBRID-PRODUCT-NARROWING-A,
   implementation 46bb876da9450802376ccf31cfbe2bb77f403696, report commit
   a8cd16c5ba783b6548ed25cd46c9321e62100b73): the bounded private enriched
   hybrid entry over the exact existing admitted enriched catalog for the
   typed owner's validated product. `raw_hybrid_search.py` (over the verified
   preimage blob b30e36359ddeea6ceac16417f03022440aee6d34) composes the
   single candidate set through the verified original Source metadata and
   the actual current grants and restrictions by the existing retained
   metadata narrowing, carries the same canonical sorted ordinal tuple into
   both private enriched scorer entries before either engine forms a matrix
   or BM25 index, establishes the one operation deadline before the candidate
   set is composed and charged to every admission and scoring stage, keeps
   the legacy route's original cheap preflight before the full catalog
   admission, and binds the new query identity
   enriched-hybrid-product-query/v1 to the exact validated product and the
   canonical selected set while the legacy entry keeps its exact identity
   through the shared enriched hybrid body; `tests/integration/
   test_online_hybrid_product_narrowing.py` (new) witnesses the narrowed
   product composition, the fixed absolute end, the eligible counts and
   returned ordinal restriction, the empty selection without scoring and the
   legacy no-product parity.
3. online-source-span-pin (lane PAR-014-SOURCE-SPAN-PIN-A, implementation
   f5a87ee1dbf94f670d711526c51901d76472ce1b, report commit
   38e0f7534871cf9415812a8bfe075722865d8dd4): the bounded private owned
   enriched pin start from the exact factory-owned pre-acquisition source
   span admission over already opened, approved stores. `raw_snapshot_pin.py`
   (over the verified preimage blob f117ef181c5fa018cefba84dc5ef5695c8824df1)
   starts the owned enriched pin with the exact held pointer and data,
   performs exactly the legacy enriched route's bounded verified original
   read profile on the loaded revision only, keeps the one original finite
   end unchanged on the working operation, preserves the factory-owned
   source authority for the next owner without latching, and applies the
   existing independent finite cleanup and exact close;
   `tests/integration/test_private_online_source_span_pin.py` (new)
   witnesses the authorized source-only admission, the changed selected
   generation or snapshot refusing before any nested full load, the current
   selection change refusing at the first genuine recheck reread and
   latching the authority, the late completed work releasing no active
   result, and the tampered selector scope refusing before any pin setup.

Role in the remaining composed evidence work: these three boundaries are the
bounded trusted inputs the composed online answer path consumes next - the
trusted retained query authority reobserved under the original end at every
invoked boundary, the bounded hybrid product narrowing carrying the
validated product selection into both scorer engines before any scoring, and
the owned source span pin start with the fixed absolute end and the
legacy read profile. The normal online route, public transport and
operational qualification remain separately dependent work per the order,
and the operator evidence contract accompanies the normal composed proof.

Exact postimages staged at the implementation head (path | bytes | SHA-256 |
source):

| src/slaif_raggedized_helper/private_online_query_authority.py | 26307 | 36f1cf6dc2bc4d110bb4b2e0ecf39b0182e27fcc02049b1561d7e4e508792b02 | donor blob f8c981f9 (3d21770a) |
| tests/integration/test_private_online_query_authority.py | 43838 | db7dacafb2937d70d6f52e594ce76d70ce515d6a029627ad57cc1b58d3630512 | donor blob 1cbfd80f (3d21770a) |
| src/slaif_raggedized_helper/raw_hybrid_search.py | 56480 | 3e681ff8b075bac945d0a710aed9a3d9908c94589eb5aa142b94d1adf55bf378 | donor blob 01a74d55 (a8cd16c5), preimage b30e3635 |
| tests/integration/test_online_hybrid_product_narrowing.py | 43221 | fb2653573147d8416d439390325bfcb8b193246bcc48b294bb68cf61072d83ca | donor blob 00cc665b (a8cd16c5) |
| src/slaif_raggedized_helper/raw_snapshot_pin.py | 35321 | a2c56661837e0cc203a2f9d934100eeb71c4c1f6531b49de61ae956c0472ec51 | donor blob 947b2ad0 (38e0f753), preimage f117ef18 |
| tests/integration/test_private_online_source_span_pin.py | 25490 | 0305f7f4e42eb9add01a88b68164dafb16f89d452f031504bd445b6a2aa3897f | donor blob 969910ea (38e0f753) |

## Acceptance evidence

1. Reconcile and transcript. GitHub reconciliation as recorded in Work and
   scope; the original consumed 014-f control receipt confirmed present with
   state CONSUMED_BEFORE_WAKE; the canonical starting state held only the
   order, active pointer, receiving index and prior disposition pending. The
   transcript commit fca56b786b35350390f94b311c2e31fc1e12a6da is the sole
   child of the prior report head 5973e3895c519caf374042a613138e7b7f9750dc
   and changes exactly the four transcript paths with the byte-equal
   strategic bytes (verified by `git diff --name-only` against the base and
   by byte-comparing each staged blob to the supervision workorder copies).
2. Staged donor blobs. All 6 postimages are byte/blob-exact against the
   receiving index (bytes and SHA-256); every blob is additionally
   blob-equal to its approved donor report commit and to the verified
   product-only tree a64ce7b57c323bc6ae61aceb2db9785b993b0e66; the two
   preimages equal the base blobs exactly (raw_hybrid_search.py =
   b30e36359ddeea6ceac16417f03022440aee6d34, raw_snapshot_pin.py =
   f117ef181c5fa018cefba84dc5ef5695c8824df1) and the four remaining paths
   were absent at the base. `git diff --name-only` transcript-to-
   implementation is exactly the 6 object paths; the implementation tree
   differs from the verified product-only tree by exactly the four
   transcript paths; `git diff --check` base-to-implementation is clean; all
   6 regular source modes are 100644.
3. Bounded receiving proof. The exact bounded receiving proof
   (`/dev/shm/oap-014f-proof-receiving.py` over the receiving index, scratch
   /dev/shm/rr.S4NNFkQR) exited 0 with decision
   QUALIFIED_EXACT_014_RECEIVING_TREE, 231 tests over 11 files,
   required_skips 0, and no skipped/xfailed/xpassed/failed line in the log.
   Every group ran under wall 120 s, CPU 60 s and AS 1 GiB on a pinned core
   over disposable local synthetic fixtures in a private short-lived
   Unix-socket scratch. Per-file literal evidence (file: passed count):
   tests/integration/test_enriched_catalog_ranking_composition.py: 7
   (regression, retained composition); tests/integration/
   test_online_enriched_dense_selection.py: 23 (regression, the dense
   ordinal selection over the admitted enriched catalog);
   tests/integration/test_online_enriched_lexical_selection.py: 8
   (regression, the pre-scoring lexical ordinal selection and the retained
   rank parity); tests/integration/test_online_hybrid_product_narrowing.py:
   10 (the bounded hybrid product narrowing: the validated product composes
   the exact owning row before either engine, the unselected winner never
   enters the dense matrix or the BM25 index or scorer, the one operation
   deadline is established before the candidate set and expiry refuses
   content-free before any scoring, the eligible partition counts and every
   returned ordinal stay restricted to the selected set, the explicit empty
   selection performs no scoring, the new query identity stays distinct
   per product, and the no-product run keeps the legacy exact parity);
   tests/integration/test_private_online_query_authority.py: 25 (the trusted
   retained query authority: the structural refusals each releasing no
   authority with the fixed input-free refusal and zero pin reload, close or
   acquire effects, and the real-directory witness with everyday search
   served, the affected partition refused, the genuine fixed-end answer-only
   route served through the ordinary retained query and the actually
   selected source-only policy refused at preparation with no usable
   provider); tests/integration/test_private_online_source_read.py: 8
   (regression); tests/integration/
   test_private_online_source_span_admission.py: 6 (regression, the
   pre-acquisition source span admission over the genuine fixed-end
   source-only cycle); tests/integration/test_private_online_source_span_
   pin.py: 5 (the owned enriched pin start from the exact pre-acquisition
   source span admission with the fixed absolute end, the legacy bounded
   verified original read profile, the three genuine bounded rechecks, the
   changed selection and late completion refusals and the exact close);
   tests/unit/test_private_policy_pin_eligibility.py: 53 (regression);
   tests/unit/test_private_policy_selection.py: 68 (regression);
   tests/unit/test_supplied_policy_eligibility.py: 18 (regression, the
   sorted document rule lookup). Proof log:
   /dev/shm/rr.S4NNFkQR/receiving-proof.log, 9977 bytes, SHA-256
   0116750818906d1c8d101dfdf46cf8ffbeb5ae827eb24b76bba80952fd1fcc89.
   Baseline NOT_RUN; DHA NONE.
4. Publication. This immutable SELF report is committed as the
   implementation's sole report-only child (path
   oap/reports/014-f-reviewed-retained-authority-boundaries.md, changing
   only that path), the same PR branch is pushed with no other ref, and the
   exact remote report bytes, report-only diff, first-parent identity and
   remote head are verified with the transfer verifier `--report` run and
   the remote checks recorded in Verification, before the original response
   is sent once.

## Verification

- Reconciliation: `git ls-remote origin refs/heads/main` ->
  1c7b2e9befa17a2fb8aee8997f46dddc03910139; `gh pr list --state open` -> only
  PR 16; `gh pr view 16 --json number,state,headRefName,headRefOid,
  baseRefName,autoMergeRequest` -> OPEN, oap/014-authenticated-answer-api,
  5973e3895c519caf374042a613138e7b7f9750dc, main, no auto-merge request.
- Transfer verifier (pre-report):
  `python3 -B /dev/shm/oap-014-verify-continuation-transfer.py
  <supervision>/workorders/014-f-online-receiving-index.json
  <supervision>/workorders/014-f-reviewed-retained-authority-boundaries.md
  fca56b786b35350390f94b311c2e31fc1e12a6da 083f1a626c44095ddd0e33ab6443128ec1fca4c1`
  exited 0 with output: identifier 014-f, base
  5973e3895c519caf374042a613138e7b7f9750dc, transcript
  fca56b786b35350390f94b311c2e31fc1e12a6da, implementation
  083f1a626c44095ddd0e33ab6443128ec1fca4c1, objects 6, product tree
  a64ce7b57c323bc6ae61aceb2db9785b993b0e66.
- Bounded receiving proof:
  `python3 -B /dev/shm/oap-014f-proof-receiving.py
  <supervision>/workorders/014-f-online-receiving-index.json
  /dev/shm/rr.S4NNFkQR/receiving-proof.json` exited 0; JSON decision
  QUALIFIED_EXACT_014_RECEIVING_TREE, total 231, required_skips 0, baseline
  NOT_RUN, dha NONE.
- Push: `git push origin HEAD:refs/heads/oap/014-authenticated-answer-api`
  moved the remote branch from 5973e3895c519caf374042a613138e7b7f9750dc to
  the implementation head; `git ls-remote origin
  refs/heads/oap/014-authenticated-answer-api` = the implementation head
  before the report commit.
- Post-publication (recorded after the report commit): the transfer verifier
  repeated with `--report <report sha>` exits 0 (report-only path
  oap/reports/014-f-reviewed-retained-authority-boundaries.md, topology
  declaration verified); `git ls-remote origin
  refs/heads/oap/014-authenticated-answer-api` and `gh pr view 16` show the
  remote branch and PR head at this report commit; the remote report bytes
  and the report-only diff were re-verified after the push.
- Mock/live distinction: every local proof in this report used bounded
  disposable synthetic fixtures with no network, keys, GPU or model download
  and no live model requests. Hosted CI at the 014-f head had not been
  observed in this conversation; this report certifies no future push or
  check outcome at the report head. The 014-f head must pass every required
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
/dev/shm/rr.S4NNFkQR). The existing installed client, model, profile and
auth settings were preserved. Baseline NOT_RUN. No release, tag or
deployment. No merge was performed; PR 16 remains open for strategic review.
The existing response reader was preserved and control was not replayed.

## Limitations and remaining work

- Required hosted jobs on the 014-f head: verification belongs to the
  strategy on publication; this report cannot certify its own push or checks.
- The normal online route, public transport and operational qualification
  remain separately dependent work per the order; the authenticated public
  route and installed model/gateway qualification are outside this round.
- The known runtime qualification boundary is preserved: no live model
  requests, large downloads or sensitive corpus access occurred in this
  round.
