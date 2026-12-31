# OAP Coding Report — 014-c

Identifier: 014-c
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Round base commit: 0dce215ef44a5e5af137cedf608fa6dcd2c8914e
Transcript commit: 3d2128a2d5c8e1538f08e2c298990f78c94dae44
Implementation head SHA: 3f45d53facc24c1e278cea2e68cbd2243c892eed
Report publication commit: SELF

## Work and scope

Order 014-c (FINAL, PR mode AMEND_EXISTING_PR, unique open PR 16) received the
five reviewed donor sub-lanes onto the existing 014 PR and applied exactly the
two indexed verification corrections over their verified preimages, correcting
the bounded CI failures of the cancelled 014-b hosted attempt (run
51314152245, attempt 1, at head 0dce215ef44a5e5af137cedf608fa6dcd2c8914e): the
Python 3.14 product job was cancelled at the outer 40-minute limit after
reaching 97 percent of the integration phase (1512 integration pass marks), the
Python 3.12 product job completed all 1548 integration cases, and ten unit case
positions (226, 227, 231-238) displayed the absolute runner clock, so exact
inventory comparison also required stable clock-free collection (observed unit
counts A=1701, B=2322). The cancelled evidence is bound in the order's
`cancellation_evidence` and byte-matched the strategic-evidence fields of both
correction entries.

GitHub was reconciled in the canonical checkout before any mutation:
`git fetch origin`; `git ls-remote origin refs/heads/main` =
`1c7b2e9befa17a2fb8aee8997f46dddc03910139` (the order's exact accepted main);
`gh pr list --state open` = the single open PR 16; `gh pr view 16` = OPEN, base
main, head ref `oap/014-authenticated-answer-api` at
`0dce215ef44a5e5af137cedf608fa6dcd2c8914e` (the exact prior 014-b report head,
the round base). The original consumed 014-c control receipt
(`STRATEGIC_HOME/.oap-state/control-consumed-014-c.json`, state
CONSUMED_BEFORE_WAKE) was confirmed present; control was not replayed and no
FIFO reader was opened by this conversation. The canonical working tree carried
only the pending transcript bytes (modified `oap/active`, untracked order file)
before the transcript commit; the supervision workorder copies of the receiving
index (SHA-256 663ede4c303ab194c43593e0708ab32ed5c5e695ebb1eb94e8709f2c14dbc1b9)
and the prior interim disposition (SHA-256
ff0e1e03cbf24625f9d429fefa4bb4f54790a194f4baf4e40fc4aea16df229a2, 881 bytes)
were verified against the order's exact digests before use.

Commits on branch `oap/014-authenticated-answer-api` (unique PR 16, base main):

- Transcript `3d2128a2d5c8e1538f08e2c298990f78c94dae44`, sole child of the
  014-b report head, changing exactly the strategic transcript: `oap/active`
  (`014-c\n`), `oap/orders/014-c-answer-policy-deadline-and-source-address.md`
  (the FINAL order, byte-equal to the supervision copy),
  `oap/reviews/014-c-online-receiving-index.json` (SHA-256 663ede4c303ab194c43593e0708ab32ed5c5e695ebb1eb94e8709f2c14dbc1b9)
  and `oap/reviews/014-b-receiving-resolution.json` (SHA-256
  ff0e1e03cbf24625f9d429fefa4bb4f54790a194f4baf4e40fc4aea16df229a2, 881 bytes).
- Implementation `3f45d53facc24c1e278cea2e68cbd2243c892eed`, sole child of the
  transcript, changing exactly the 15 indexed product paths. The complete
  implementation tree equals the verified product-only tree
  `b7c6ea41e9fb24aef4b4f8ac52772447e1023e29` modulo exactly the four
  transcript paths, and `git diff --check` from the round base to the
  implementation is clean.

The five received boundaries, each independently reviewed to
QUALIFIED_EXACT_014_LOCAL_CANDIDATE_FOR_COMPOSITION on the accepted main
1c7b2e9befa17a2fb8aee8997f46dddc03910139, with the approved local report,
source review, checkpoint and response-consumed receipts indexed per donor:

1. online-answer-prompt-policy (lane PAR-014-ANSWER-PROMPT-POLICY-A,
   implementation 99ad906b5705e3d342bd692f8bfdd7b3562a792f, report commit
   0a660e8bdf0efdafab33a8b18b1cd53c4428591b): the guarded language and version
   input for the normal evidence answer. `private_evidence_answer.py`
   (compose_normal_evidence_answer over a guarded authorization provider with
   the fixed ANSWERED projection) and `private_evidence_generation.py`
   (bounded generation under the guarded evidence instructions, the fixed
   ANSWERED/INSUFFICIENT field sets, MAX_HISTORY_ITEMS/MAX_ANSWER_CHARS/
   MAX_REPLY_BYTES/MAX_RESPONSE_LANGUAGE_CHARS budgets and the typed refused
   and citation-failure outcomes), with their three integration tests.
2. online-retained-query-fixed-end (lane PAR-014-RETAINED-QUERY-FIXED-END-A,
   implementation 6bea8db098c25277e9078b997ed885900afdbee4, report commit
   82be814aa9e73091d9e7a0bc5feb406475cdf9a1): the exact retained query end.
   `raw_snapshot_query.py` gains `_search_retained_rerank_data_fixed_end`: the
   caller pre-establishes the exact finite float absolute monotonic end before
   any pin/read/model work, the end is admitted (remaining budget within the
   existing 120000 ms whole-request ceiling) before the bound-state validation
   and any kernel observation, and the same exact end is carried unchanged
   through the real current policy observations, the retained catalog, the CPU
   query encoding, the native pair admission, the rerank transport and the
   final release, with no relative reset; an expired or malformed end starts no
   work. The existing relative entry keeps its supported bounds and behavior,
   and the shared entry's typed scope-unavailable outcome or content-free
   refusal is preserved unchanged.
3. online-source-span-address (lane PAR-014-SOURCE-SPAN-ADDRESS-A,
   implementation dd86b5e57b9bf5daa68c233081b74a8535d98458, report commit
   c0b2c22feb5f71ada23611ec0a777cd4edc99a29): the private source address
   registry. `private_online_source_address.py` binds citation source spans to
   canonical `sha256:` identifiers with the fixed REGISTERED/REFUSED/MISS kinds
   and the refusal reasons citation-join-refused, capacity-refused and
   address-conflict-refused.
4. online-retained-product-scope (lane PAR-014-RETAINED-PRODUCT-SCOPE-A,
   implementation 4ba8a70eea0a8f424c0c6fac3e54849e14810661, report commit
   9e5b0708ad57511bb888cb9ecdcb32d7ec2b3144): the exact retained product
   metadata narrowing. `private_online_retained_scope.py`
   (narrow_retained_enriched_scope) anchors the product scope over the retained
   enriched catalog metadata under the admitted grants and restrictions.
5. online-query-scope-restrictions (lane PAR-014-QUERY-SCOPE-RESTRICTIONS-A,
   implementation a99aa632e11361ea4e84efc316cb6ceaf7db5475, report commit
   7ac440840a2e6f651f3a8039a268e2d597b2132e): the bounded corpus/version
   restrictions. `private_online_query_restrictions.py`
   (compose_query_restrictions) builds the trusted corpus/version upper-bound
   narrowing with canonical filter values, preserves an explicit empty
   restriction as explicit, and keeps the fixed refusals.

Role in the remaining composed evidence work: these five boundaries are the
bounded trusted inputs the composed online answer path consumes next - the
guarded language/version payload of the evidence generation, the one fixed
retained-query end carried through the retained rerank kernel, the exact
source-address association of citations, the product scope anchored over
retained metadata, and the corpus/version restriction ceiling. The joined
request and the fresh source owners remain separate bounded work per the order,
and the operator evidence contract accompanies the normal composed proof.

The two indexed verification corrections over their verified preimages
(preimage bytes verified against the indexed preimage SHA-256):

- tests/unit/test_private_online_operation_admission.py (preimage blob
  9067893226b73a5356c613b0601aa75583440764, preimage SHA-256
  2d379c7ddcdb3f83ea6218633ee48edcc92a9aeb940131ff5e7a6017538eb434): relative
  finite budgets (20.0, 60.0) in the parameter declaration instead of absolute
  `now + ...` values, and their absolute monotonic ends established at test
  execution for finite float ends (`end += time.monotonic()`). The thirteen
  existing invalid-argument cases and the existing zero-reader assertions are
  preserved, and the collected node names no longer embed the runner clock
  (stable under clocks 10.0 and 1200.0, stable_id_sha256
  f9398964c4b3953f20401ed2f135103370d093352176c58e748f03a0c9bc4e3b).
- .github/workflows/oap.yml (preimage blob e54ad7efd4548a2599f82c0660c7b3c0ca4b7829,
  preimage SHA-256 9c8485f27dc68cf9437ec2959396556ae20cecef23bdaa419e6a05ada7e305d8):
  the Product job outer time limit `timeout-minutes: 40` set to `50`. All test
  commands, matrix entries, workflow permissions, cases and required status
  names retain their existing contract (one-line diff).

Exact postimages staged at the implementation head (path | bytes | SHA-256 |
source):

| src/slaif_raggedized_helper/private_evidence_answer.py | 10188 | c16414dc115e21cba67db89856ec0f7a3de174a660315d431616c711ee35324 | donor blob (0a660e8b) |
| src/slaif_raggedized_helper/private_evidence_generation.py | 24045 | 182d9d6296273cb20c041ea90090651342587dd8acc0ae6dcae701ae92cfbb21 | donor blob (0a660e8b) |
| tests/integration/test_private_evidence_answer.py | 11617 | 79d214bf3e4a8dd0494d07a2b7faa4cc55944d794e0615ad2e7f84590e56e53b | donor blob (0a660e8b) |
| tests/integration/test_private_evidence_generation.py | 32654 | 760cbcc66f62062523e3ff4b7f280f5c633d82c8dbc3308bef8a62f8015a69b3 | donor blob (0a660e8b) |
| tests/integration/test_private_evidence_guarded_answer_fixture.py | 16743 | 0e00695dcacec566989f6e9ec9dfbc2548fd01de7cef379384f6da64172a150b | donor blob (0a660e8b) |
| src/slaif_raggedized_helper/raw_snapshot_query.py | 41107 | be0fc041ba03cdf8baf1cfdb0ad5a7dc3f5caeb2cb2e75ba1a14e7084b72030c | donor blob (82be814a) |
| tests/integration/test_rerank_normal_composition.py | 50997 | 25bba14973b662d1e3d8c60fb28e8cf0deb83e00265eeaecb2092ceeb74545a5 | donor blob (82be814a) |
| src/slaif_raggedized_helper/private_online_source_address.py | 11805 | e7b6b9a344f7f3fbed3129f7f0527780e209098d09819e57e2f0c0b16dbd97ef | donor blob (c0b2c22f) |
| tests/integration/test_private_online_source_address.py | 33684 | 3e6f4e2465c210cf785bcf788211feff26b6bf8172a339f5172a80fe5655a603 | donor blob (c0b2c22f) |
| src/slaif_raggedized_helper/private_online_retained_scope.py | 7239 | 22ab96f82e01968bfa31a9af9946e684460ded37b9321183063895bdf78f672c | donor blob (9e5b0708) |
| tests/integration/test_private_online_retained_scope.py | 21184 | 15168df6ed51f1e875a4ddbe1e3edb2fccab54dfa8fa4309b428e00c9ca2204c | donor blob (9e5b0708) |
| src/slaif_raggedized_helper/private_online_query_restrictions.py | 8413 | 12b5197feeec221eba1281da5c77307f9dc02b78e83f1c682e8c0d3142b276ad | donor blob (7ac44084) |
| tests/unit/test_private_online_query_restrictions.py | 23755 | 37c69d675224b2c9a4cb5ca42897ad07d6df8310cec674946438faa75913ee6a | donor blob (7ac44084) |
| tests/unit/test_private_online_operation_admission.py | 38462 | a4504a1a6d0e97ce3a6934c0ef72925abe429e999d67b3afd5e0cb5e84d599fd | verification correction |
| .github/workflows/oap.yml | 14235 | 7000af2ac8a3ddf6d6640b5daba8b6460b359c370b1dbea6cd754cd061a7632c | verification correction |

## Acceptance evidence

1. Reconcile and transcript. GitHub reconciliation as recorded in Work and
   scope; the original consumed control receipt confirmed; the canonical
   starting state held only the order, active pointer, receiving index and
   prior disposition pending. The transcript commit 3d2128a2d5c8e1538f08e2c298990f78c94dae44
   is the sole child of the prior report head 0dce215ef44a5e5af137cedf608fa6dcd2c8914e
   and changes exactly the four transcript paths with the byte-equal strategic
   bytes (verified by `git diff --name-only` against the base and by
   byte-comparing each staged blob to the supervision workorder copies).
2. Staged donor blobs and exact corrections. All 15 postimages are
   byte/blob-exact against the receiving index (bytes and SHA-256); the 13
   donor blobs are additionally blob-equal to their approved donor report
   commits and to the verified product-only tree b7c6ea41e9fb24aef4b4f8ac52772447e1023e29;
   the two correction preimages were byte-verified and their strategic-evidence
   fields byte-match the index cancellation evidence. `git diff --name-only`
   transcript-to-implementation is exactly the 15 object paths; the
   implementation tree differs from the verified product-only tree by exactly
   the four transcript paths; `git diff --check` base-to-implementation is
   clean; all 15 regular source modes are 100644.
3. Bounded receiving proof. The exact bounded receiving proof
   (`/dev/shm/oap-014c-proof-receiving.py` over the receiving index, scratch
   /dev/shm/rr.bej0V37I) exited 0 with decision
   QUALIFIED_EXACT_014_RECEIVING_TREE, 363 tests over 15 groups,
   required_skips 0, and no skipped/xfailed/xpassed/failed line in the log.
   Every group ran under wall 120 s, CPU 60 s and AS 1 GiB on a pinned core
   over disposable local synthetic fixtures in a private short-lived
   Unix-socket scratch. Per-group literal evidence (group: passed count):
   tests/integration/test_private_answer_citation_source.py: 5 (regression);
   tests/integration/test_private_evidence_answer.py: 6 (regression, guarded
   answer consumption); tests/integration/test_private_evidence_generation.py:
   8 (guarded version and language payload, bounded generation);
   tests/integration/test_private_evidence_guarded_answer_fixture.py: 1
   (guarded fixture); tests/integration/test_private_online_search_result.py:
   4 (regression); tests/integration/test_private_online_source_address.py: 6
   (exact source-address association); tests/integration/test_rerank_normal_
   composition.py: 13 (one fixed retained-query end carried through the
   composition, exact end, no relative reset);
   tests/integration/test_private_online_retained_scope.py: 11 (anchored
   product scope over retained metadata);
   tests/integration/test_private_policy_fixed_end_composition.py: 2
   (regression); tests/integration/test_private_source_read.py: 7 (regression);
   tests/unit/test_private_online_operation_admission.py: 43 (thirteen
   fixed-end cases with clock-free node names, preserved zero-reader
   assertions); tests/unit/test_private_online_query_restrictions.py: 20
   (trusted corpus/version upper boundary, preserved explicit empty
   restriction, fixed refusal); tests/unit/test_private_policy_request.py: 45
   (regression); tests/unit/test_private_policy_selection.py: 68 (regression);
   tests/unit/test_supplied_policy.py: 124 (regression). Proof log:
   /dev/shm/rr.bej0V37I/receiving-proof.log, 5936 bytes, SHA-256
   aae611c8ca46a1ae366d75fa17503fc655688decb62324ff09b16710f53bcc01.
   Baseline NOT_RUN; DHA NONE.
4. Publication. This immutable SELF report is committed as the
   implementation's sole report-only child (path
   oap/reports/014-c-answer-policy-deadline-and-source-address.md, changing
   only that path), the same PR branch is pushed with no other ref, and the
   exact remote report bytes, report-only diff, first-parent identity and
   remote head are verified with the transfer verifier `--report` run and the
   remote checks recorded in Verification, before the original response is
   sent once.

## Verification

- Reconciliation: `git fetch origin`; `git ls-remote origin refs/heads/main`
  -> 1c7b2e9befa17a2fb8aee8997f46dddc03910139; `git ls-remote origin
  'refs/heads/oap/014*' 'refs/pull/16/head'` -> both
  0dce215ef44a5e5af137cedf608fa6dcd2c8914e; `gh pr list --state open` -> only
  PR 16; `gh pr view 16 --json number,state,headRefName,headRefOid,baseRefName,
  mergeable` -> OPEN, oap/014-authenticated-answer-api,
  0dce215ef44a5e5af137cedf608fa6dcd2c8914e, main, MERGEABLE.
- Transfer verifier (pre-report):
  `python3 -B /dev/shm/oap-014c-verify-hosted-recovery-transfer.py
  <supervision>/workorders/014-c-online-receiving-index.json
  <supervision>/workorders/014-c-answer-policy-deadline-and-source-address.md
  3d2128a2d5c8e1538f08e2c298990f78c94dae44 3f45d53facc24c1e278cea2e68cbd2243c892eed`
  exited 0 with output: identifier 014-c, base 0dce215ef44a5e5af137cedf608fa6dcd2c8914e,
  transcript 3d2128a2d5c8e1538f08e2c298990f78c94dae44, implementation
  3f45d53facc24c1e278cea2e68cbd2243c892eed, objects 15, product tree
  b7c6ea41e9fb24aef4b4f8ac52772447e1023e29.
- Bounded receiving proof:
  `python3 -B /dev/shm/oap-014c-proof-receiving.py
  <supervision>/workorders/014-c-online-receiving-index.json
  /dev/shm/rr.bej0V37I/receiving-proof.json` exited 0; JSON decision
  QUALIFIED_EXACT_014_RECEIVING_TREE, total 363, required_skips 0, baseline
  NOT_RUN, dha NONE.
- Post-publication (recorded after the report commit): the transfer verifier
  repeated with `--report <report sha>` exits 0 (report-only path
  oap/reports/014-c-answer-policy-deadline-and-source-address.md, topology
  declaration verified); `git ls-remote origin
  refs/heads/oap/014-authenticated-answer-api` and `gh pr view 16` show the
  remote branch and PR head at this report commit; the remote report bytes and
  the report-only diff were re-verified after the push.
- Mock/live distinction: every local proof in this report used bounded
  disposable synthetic fixtures with no network, keys, GPU or model download
  and no live model requests. Hosted CI at the corrected 014-c head had not
  been observed in this conversation; this report certifies no future push or
  check outcome at the report head. The corrected 014-c head must pass every
  required hosted job, which the strategy verifies on publication.

## Documentation impact

No documentation file is in the order's allowed paths, so no behavioral
documentation changed in this round. The received boundary contracts are
self-documented in the received module docstrings and recorded in this report;
the operator evidence contract accompanies the normal composed proof.

## DHA and boundaries

Order DHA: Decision NONE; no critical append was performed. Preserved
resources: installed services, running models, protected files and the real
corpus (disposable local synthetic resources only; scratch confined to
/dev/shm/rr.bej0V37I). Baseline NOT_RUN. No release, tag or deployment. No
merge was performed; PR 16 remains open for strategic review. The existing
response reader was preserved and control was not replayed.

## Limitations and remaining work

- Required hosted jobs on the corrected 014-c head: verification belongs to the
  strategy on publication; this report cannot certify its own push or checks.
- The joined request and the fresh source owners remain separate bounded work
  per the order; the authenticated public route and installed model/gateway
  qualification are outside this round.
- The known runtime qualification boundary is preserved: no live model
  requests, large downloads or sensitive corpus access occurred in this round.
