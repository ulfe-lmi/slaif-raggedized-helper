# OAP Coding Report — 013-c

Identifier: 013-c
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 15
Branch: oap/013-evidence-and-citations
Base branch: main
Round base commit: 1473f7d5b3db13d8a096ce3324ec1e687fca675a
Transcript commit: 63833e46128a184929a9a34698be234e216d2072
Implementation head SHA: 546a07731e59b8cecdd623f82785aac849b40a90
Report publication commit: SELF

## Work and scope

Order 013-c (FINAL, PR mode AMEND_EXISTING_PR) receives the indexed normal
retained evidence and answer composition onto the same 013 development PR.
GitHub was reconciled before any mutation: `origin/main` verified equal to
`12a41a2734cfd0f99a3a5e5d1bb7a1b9c941bfdb` (the order's accepted main) and PR
15 reconciled as the unique open PR with head ref
`oap/013-evidence-and-citations` at the exact prior report head
`1473f7d5b3db13d8a096ce3324ec1e687fca675a` and base `main` (state OPEN). This
round resumed the already-consumed original control for 013-c: the sole
wrapper's resume record
`audit/contextualization-order-preparation/Root-013-c-resume-verified-transcript.json`
(`control_unchanged: true`, `control_replayed: false`, 2026-12-23T06:42:23Z)
was reconciled once and neither re-read nor replayed; no FIFO reader was
opened in this round and no repeated control was sent. Canonical starting
state was clean with only the pending transcript: the order file, the active
pointer (`013-b` committed at HEAD to `013-c`), the receiving index and the
prior disposition. The strategic workorder copies were carried into the
transcript byte-exact (order SHA-256
`48a97df8a4424a706425d4574a3d3f6067320d2fa0e97f19ef0c167b6ff6ec5e`, index
SHA-256 `afc455e616e97704b442e4bf452b38483e097570b542861e982eb8f21733f280`,
prior disposition SHA-256
`bedcc032c32d950b2fa7ef9e5bba7b7f00edd90dd281f1ae72f445395e1a1abd`, all
matching the order and index bindings), with no other dirt.

Commits pushed before this report, on branch `oap/013-evidence-and-citations`
(unique PR 15, base main):

- Transcript `63833e46128a184929a9a34698be234e216d2072`, sole child of the
  prior report head, changing exactly the strategic transcript: `oap/active`
  (`013-c\n`), `oap/orders/013-c-normal-evidence-answer.md`,
  `oap/reviews/013-c-evidence-receiving-index.json` and
  `oap/reviews/013-b-receiving-resolution.json`, all byte-exact against the
  strategic workorder copies.
- Implementation `546a07731e59b8cecdd623f82785aac849b40a90`, sole child of
  the transcript, changing exactly the thirteen indexed product paths, staged
  byte-unchanged from the verified product-only tree
  `b3636e72c3a290fb19eb56b210b99f8ada341955` (no substitutions, no donor
  ancestry). Two pre-existing paths were modified
  (`src/slaif_raggedized_helper/private_citation_source.py`, preimage blob
  `3ac96d2b57994b957ee19a38dad75a9cc0b89fa4` at the base, and
  `docs/evidence-contract.md`, preimage blob
  `f55f60d2f51577b13fe0c68b51c3d28e55f387ac`); the remaining eleven paths
  were absent at the base. All other 013-a/013-b retained seams and the CI
  matrix are unchanged.

The seven received normal evidence and answer boundaries and their bounded
trusted inputs:

1. `evidence-ranked-original-projection` (donor report
   `35bf2f0f469a9210903e2221390a5dfa37ebcf2b`):
   `src/slaif_raggedized_helper/private_ranked_originals.py` and
   `tests/integration/test_private_ranked_originals.py`. Bounded ranked
   original excerpt projection over the normal retained rerank composition:
   consumes the selected stage hit records of the normal caller surface
   (`RetainedRerankCompositionResult`) through the reviewed rank-stage
   selection, binds the entire retained rerank result to the held pin and the
   verified catalog before any excerpt exposure (ranked query snapshot, exact
   pointer generation and pointer bytes, fusion snapshot and catalog
   identities, and each hit's immutable chunk declaration, ordinal, exact
   scope bytes, revision and representation identity), and derives the native
   span selectors for the reviewed original excerpt owner. Pure: no
   transport, socket, worker, source read, pin, policy observation or
   publication of its own.
2. `evidence-pack-release-guard` (donor report
   `8c1c9006cffe09a04c255cde73602ae5bdc35858`):
   `src/slaif_raggedized_helper/private_evidence_release.py` and
   `tests/integration/test_private_evidence_release.py`. Owner-side release
   guard for one approved evidence citation pack: the owner captures one
   active held enriched pin and its current held value, the already-verified
   catalog identity, the exact approved `EvidenceCitationPack` object and the
   owner's absolute operation end; `build_release_guard` returns the
   `release_guard(stage, pack)` callable the normal evidence owner wires to
   the guarded gateway consumer before exposure and after completion. The
   guard rechecks the same exact pack, the unspent end, and the same active
   held value before and after the current observations, and recomputes the
   remaining budget for every held-owner revalidation.
3. `evidence-guarded-answer-fixture` (donor report
   `9792250a23498a260249a7e0312cbb43845e914f`):
   `tests/integration/test_private_evidence_guarded_answer_fixture.py`. One
   focused synthetic fixture proving the guarded answer release path over a
   single held pack (admission, exposure, release, exact answer accounting).
4. `evidence-retained-proof-fixture` (donor report
   `9dcf8101cac378fc32ad36ed4d771b2190711abb`):
   `tests/integration/test_private_evidence_retained_fixture.py`. The shared
   private short Unix-socket retained-world fixture used by the joined answer
   witness; one retained stage top hit admits the original support seam over
   the literal original bytes.
5. `evidence-normal-pack-owner` (donor report
   `a126bc40d4e1f3bec67fb7723c0f55f27d1b98c9`):
   `src/slaif_raggedized_helper/private_evidence_pack.py` and
   `tests/integration/test_private_evidence_pack.py`. Bounded normal retained
   evidence pack owner over the actual ordered rerank composition output:
   composes the ranked-original projection, the reviewed original support
   owner for the primary's bounded coherent unit, the coherent
   evidence-budget accounting before any citation allocation, and the exact
   citation pack owner adapter with the same trusted request identity the
   downstream guard and generation consumer preserve from allocation through
   release.
6. `evidence-answer-citation-reopen` (donor report
   `de5985a264a3d93a60c7f770e5d7f050257b41e9`):
   `src/slaif_raggedized_helper/private_citation_source.py` (updated over the
   013-a cited-original reopen) and
   `tests/integration/test_private_answer_citation_source.py`. Adds the
   composed answer-citation reopen entry
   `open_answer_citation_source`, which resolves the same server-owned
   registry association for the exact authorized request/pack and short ID
   and passes the associated approved excerpt's exact retained chunk and
   representation IDs to the existing cited-original opener under its own
   fresh source-read authorization and fixed end.
7. `evidence-normal-answer-owner` (donor report
   `2600cf6155538bef8ee165e96cb0db528c9edb2e`):
   `src/slaif_raggedized_helper/private_evidence_answer.py`,
   `tests/integration/test_private_evidence_answer.py` and
   `docs/evidence-contract.md` (updated). The composed private normal
   retained evidence answer entry: the normal pack owner over the selected
   stage under the caller-owned held enriched pin, the held-pack release
   guard built for the exact assembled pack, PinData and catalog under the
   same end, and the guarded gateway consumer with the configured server
   generator. Only an admitted, nonempty, coherent pack reaches the trusted
   configured gateway. The contract now names this composed owner as the
   allocation and full-rendered-admission step, points the citation-ID
   validation and the composed normal citation reopen proof at the received
   entries and the joined witness, and keeps the withdrawn-revision scenario
   as the required architecture behavior (explicit unavailable/denied result,
   never a link to a newer document with different content). It remains a
   contract: no new API or configuration, no production runtime, installed
   tokenizer or capacity, live model, baseline run or deployment result.

Later work is the expected-head strategic development gate (independent code
review, the required hosted checks and the authorized expected-head merge
decision); the merged-source ICA is a later gate. Per the order non-goals,
the authenticated public route and installed model/gateway qualification are
outside this round.

## Acceptance evidence

1. GitHub reconciliation, clean canonical start, control receipt and
   transcript: `git fetch origin` then `git rev-parse origin/main` =
   `12a41a2734cfd0f99a3a5e5d1bb7a1b9c941bfdb` (order accepted main); `gh pr
   list --state open` showed exactly one open PR, number 15, head ref
   `oap/013-evidence-and-citations` at `1473f7d5b3db13d8a096ce3324ec1e687fca675a`
   (the exact prior head, the 013-b report commit), base `main`; `git
   ls-remote origin refs/heads/oap/013-evidence-and-citations` =
   `1473f7d5b3db13d8a096ce3324ec1e687fca675a` before push. The strategic
   resume-verified-transcript record (control unchanged, not replayed) was
   reconciled once; no FIFO reader was opened. The strategic
   `013-c-evidence-receiving-index.json` and `013-b-receiving-resolution.json`
   hashes match the order and index bindings. The transcript commit is one
   child of the prior report head changing exactly the four strategic
   transcript paths (verified below).
2. Indexed blobs staged unchanged: `git checkout
   b3636e72c3a290fb19eb56b210b99f8ada341955 -- <thirteen indexed paths>`
   produced the implementation child; the transfer verifier (exact command
   below) checked, per path, the exact preimage at the base (`ABSENT` for the
   eleven new paths; `private_citation_source.py` preimage
   `3ac96d2b57994b957ee19a38dad75a9cc0b89fa4`; `docs/evidence-contract.md`
   preimage `f55f60d2f51577b13fe0c68b51c3d28e55f387ac`), exact blob identity
   at the implementation, every one of the seven donor report commits and
   the product-only tree, byte length and SHA-256, regular source mode
   100644, transcript byte equality for all four transcript paths,
   product-only tree equality (the `git diff` of the product tree to the
   implementation touches only the transcript paths) and a clean `git diff
   --check`. Output: `{"identifier": "013-c", "base":
   "1473f7d5...", "transcript": "63833e46...", "implementation":
   "546a0773...", "objects": 13, "product_tree":
   "b3636e72c3a290fb19eb56b210b99f8ada341955"}`.
3. Bounded receiving proof re-run on the indexed bytes (exact command and
   results under Verification): fourteen groups, 75 passed, 0 required
   skips, no skipped/xfailed/xpassed/failed cases; decision
   `QUALIFIED_EXACT_013_RECEIVING_TREE`. The order's required evidence, by
   group:
   - Rank-stage evidence: `test_private_ranked_originals.py` (10 passed:
     executed stage reverses the top original hit, stage cap exposes no
     unstaged tail, distinct empty propagation, authorized RRF-only stage
     preserves label/reason/spans, above-ceiling insufficiency,
     authority-change-before-release refusal, foreign-row custody refusal,
     zero-requested insufficiency, two-source group callback binding,
     wrong-source observation refuses exposure) with the retained
     `test_evidence_ranked_selection.py` (5 passed) and
     `test_rerank_normal_composition.py` regression (8 passed).
   - Literal original evidence: `test_source_evidence.py` (3 passed: literal
     original bytes release, release refusals, boundary refusals) and
     `test_evidence_original_support.py` (6 passed, including
     `test_support_expansion_releases_literal_original_bytes` and
     `test_support_distant_referent_releases_interval_only`).
   - Policy refusals: `test_private_citation_source.py` (5 passed: positive
     exact retained span, shared-blob newer-record with old refusal,
     admission/release and binding controls, malformed shapes refuse before
     any phase, non-exception propagates by identity) and
     `test_private_answer_citation_source.py` (5 passed: positive exact
     retained span, refusals before source work, newer-only policy refuses
     the old revision, malformed shapes refuse before any phase,
     non-exception propagates by identity).
   - Retained warning integrity: `test_support_warning_partial_overlap_merges_per_block`
     and `test_warning_unit_complete_coherent` in
     `test_evidence_original_support.py` (6 passed).
   - Coherent pack budget and exact citation association:
     `test_evidence_pack_budget.py` (3 passed: full-sequence counting,
     optional-group policy, shape/duplicate/counter refusals),
     `test_evidence_citation_pack.py` (3 passed: ordered allocation with
     exact binding, mixed-custody and detached-digest refusals, returned-ID
     validation and private association) and
     `test_private_evidence_pack.py` (14 passed, including
     `test_one_count_under_the_budget_is_insufficient_before_allocation` and
     `test_two_selected_hits_exceed_the_citation_ceiling`).
   - Guarded answer release: `test_private_evidence_release.py` (5 passed:
     all-contributors observation at both stages, changed-admission release
     refusal, expiry refusal with the end never reset, stale-owner and
     refused-preflight non-invocation, two-contributor admission selection)
     and `test_private_evidence_guarded_answer_fixture.py` (1 passed: the
     guarded answer release path over one held pack).
   - Exact citation association and subsequent private source reopening:
     `test_private_evidence_answer.py` (6 passed, one parameterized
     composition each): `pass` (single exact-payload POST, both guard
     observations, released answer whose citation is the approved pack
     excerpt, then `E1` reopens over the fresh source-read boundary with the
     literal original span bytes while the same-content replacement
     revision is refused); `source_under` (the one-under source budget is
     the fixed `INSUFF_EVIDENCE` result with zero POSTs and zero
     observations); `render_under` (the one-under rendered capacity is the
     provider failure with zero POSTs); `deny_before` (guard-stage refusal,
     zero POSTs); `deny_after` (release-stage refusal after exactly one
     POST); `invalid_id` (returned unknown short ID is the typed citation
     failure after one POST).
4. Immutable SELF report: this file, one report-only child of the
   implementation commit; canonical transfer verified by the transfer
   verifier (step 2 output) and re-run with `--report` after this commit;
   exact remote head, report bytes, report-only diff and first-parent
   identity verified from the remote state before the response. The
   byte-exact prior interim disposition committed in the transcript records
   the 013-b decision `EXACT_INTERIM_RECEIVING_ROUND_VERIFIED` (PR 15,
   report commit `1473f7d5b3db13d8a096ce3324ec1e687fca675a`, hosted
   exact-required proof SHA-256
   `1a5a1081fd437ea097e370ff9c45ea1ce5169860db4a1ba738352baeed239393`,
   qualification SOFTWARE_FIXTURES_ONLY, baseline NOT_RUN, DHA NONE). Merge
   is left to the authorized strategic expected-head path after the full
   objective and required checks.

## Verification

Exact commands from the canonical repository root, with
`strategic=/home/janezp/codex-supervision/slaif-raggedized-helper`,
`transcript_sha=63833e46128a184929a9a34698be234e216d2072`,
`implementation_sha=546a07731e59b8cecdd623f82785aac849b40a90`:

```bash
strategic=/home/janezp/codex-supervision/slaif-raggedized-helper
python3 -B /dev/shm/oap-013-verify-continuation-transfer.py \
  "$strategic/workorders/013-c-evidence-receiving-index.json" \
  "$strategic/workorders/013-c-normal-evidence-answer.md" "$transcript_sha" "$implementation_sha"
proof_dir=$(mktemp -d /dev/shm/rr.XXXXXXXX)
python3 -B /dev/shm/oap-013-proof-current-receiving.py \
  "$strategic/workorders/013-c-evidence-receiving-index.json" "$proof_dir/receiving-proof.json"
```

- Transfer verifier (pre-report): exit 0 with the step-2 JSON above
  (identifier 013-c, 13 objects, product-tree equality, whitespace check
  clean); repeated with `--report <this commit>` after this commit, also
  exit 0 (report-only path and topology declaration).
- Bounded receiving proof: the runner verified every indexed object against
  the product-only tree, archived `b3636e72c3a290fb19eb56b210b99f8ada341955`
  to an isolated /dev/shm tree and ran, per group, under `timeout -k 5 120
  prlimit --cpu=60 --as=1073741824 -- taskset -c <pinned core>` with
  single-threaded BLAS and the repository venv interpreter. Actual results:
  `test_private_evidence_answer.py` 6 passed; `test_private_evidence_pack.py`
  14 passed; `test_private_ranked_originals.py` 10 passed;
  `test_evidence_citation_pack.py` 3 passed in 6.03s;
  `test_evidence_original_support.py` 6 passed in 42.91s;
  `test_evidence_pack_budget.py` 3 passed in 5.49s;
  `test_evidence_ranked_selection.py` 5 passed in 33.58s;
  `test_private_answer_citation_source.py` 5 passed (batches of 2/2/1);
  `test_private_citation_source.py` 5 passed in 12.09s;
  `test_private_evidence_guarded_answer_fixture.py` 1 passed in 6.72s;
  `test_private_evidence_release.py` 5 passed in 12.41s;
  `test_private_evidence_retained_fixture.py` 1 passed in 11.21s;
  `test_rerank_normal_composition.py` 8 passed in 47.59s;
  `test_source_evidence.py` 3 passed in 6.42s. Total 75 passed; no skipped,
  xfailed, xpassed or failed cases; `required_skips: 0`. Proof record
  `/dev/shm/rr.G6lfVjLW/receiving-proof.json` (decision
  `QUALIFIED_EXACT_013_RECEIVING_TREE`, product tree
  `b3636e72c3a290fb19eb56b210b99f8ada341955`, base
  `1473f7d5b3db13d8a096ce3324ec1e687fca675a`, total 75, baseline `NOT_RUN`,
  dha `NONE`), log `/dev/shm/rr.G6lfVjLW/receiving-proof.log` (5021 B,
  SHA-256 `91c7f6ddc24309b2cfa37c875cfb245e6cde74e65e5c915a28a1d29d833f729b`).
  /dev/shm is ephemeral; the record content is reproduced here and the proof
  re-runs exactly from the committed tree.
- Mock/live distinction: all cases are synthetic, offline and fixture-owned
  (disposable stores and private short Unix-socket scratch under /dev/shm);
  no installed service, gateway access, model execution, GPU, real corpus or
  protected resource was touched. These results are local fixture-only
  findings, not installed-operation or real-route qualification.
- Implementation-head CI at PR 15 is read from live required-check policy by
  the strategic expected-head path; this report does not certify this report
  commit's future push or checks. A separate post-publication receipt records
  the observed remote state.

## Documentation impact

`docs/evidence-contract.md` is updated by the normal answer owner to name
the composed private normal retained answer entry as the budget, citation-ID
allocation, full-rendered admission and composed citation reopen step, and
to point the corresponding proofs at the received entries and the joined
witness `tests/integration/test_private_evidence_answer.py`; the
withdrawn-revision scenario remains the required architecture behavior. It
claims no production runtime, live model, baseline run or deployment result.
The CI matrix is unchanged.

## DHA and boundaries

Decision: NONE; no critical append was ordered and none was made. Preserved:
unrelated files, private configuration, other worktrees, the 013-a and 013-b
retained seams, existing generator and held-search behavior, and the CI
matrix. No merge performed, no auto-merge enabled, no release/tag/deployment,
no model/profile/provider change, no nested agents, no FIFO reader opened,
and no repeated control sent; the active goal and current client settings
are unchanged.

## Limitations and remaining work

Baseline NOT_RUN. The authenticated public route and installed model/gateway
qualification are outside this round (order non-goals); the expected-head
strategic development gate (independent code review, required hosted checks
and the authorized expected-head merge decision) and the later merged-source
ICA remain. The bounded proof ran on pinned cores under the ordered wall/CPU/
AS limits; no broader suite was re-run. COMPLETE describes execution of this
order only, not acceptance or release readiness.
