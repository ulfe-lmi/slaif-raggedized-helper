# OAP Coding Report — 014-a

Identifier: 014-a
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Round base commit: 1c7b2e9befa17a2fb8aee8997f46dddc03910139
Transcript commit: 50ff8aeb867f3e06668af6c9bfee4b6cc3ff2f60
Implementation head SHA: 663fc7db104addc84d52635ba8faff1bb692f3f1
Report publication commit: SELF

## Work and scope

Order 014-a (FINAL, PR mode CREATE_NEW_PR) receives the four independently
reviewed online boundaries — request-body admission, request-shape
admission, search-response projection and trusted operation admission
evidence — as byte-exact blobs onto the single 014 development PR. GitHub
was reconciled before any mutation: `origin/main` verified equal to
`1c7b2e9befa17a2fb8aee8997f46dddc03910139` (the order's exact round base,
the merge of PR 15), PR 15 reconciled as MERGED with head ref
`oap/013-evidence-and-citations` at `b0a4e06cebc5cc4ec0bae7413ba6392e02152eb8`
(the 013-c report commit), no open PRs and no remote branch with the
`oap/014-` prefix. This round resumed the already-consumed original control
for 014-a: the canonical control receipt
`.oap-state/control-consumed-014-a.json` (`CONSUMED_BEFORE_WAKE`,
2026-12-23T09:51:18Z, written by the original control reader before this
wake) was reconciled once; no control was replayed, no FIFO reader was
opened, and the previously active local answer-prompt lane (already
complete and reported) was not touched. The existing response reader was
kept. Canonical starting state was clean with only the pending transcript:
the order file, the active pointer (`013-c` at HEAD, committed to `014-a`),
the receiving index and the prior 013 resolution. The strategic workorder
copies were carried into the transcript byte-exact (order SHA-256
`80b3563d0727a4a32978c91873430f5d13b9ef2eefa337db822eb2d8fd03145a`,
index SHA-256
`84d01dabb1a14a4ebf6500d84afcd0ea8a86cf6aae922973cafe22248c7482d1`,
prior resolution SHA-256
`33ea22c08ff8c9315a6976eee659197ad29ad653d743a05bcce035b5919b6d25`,
all matching the order and index bindings), with no other dirt.

Commits pushed before this report, on branch
`oap/014-authenticated-answer-api` (unique PR 16, base main):

- Transcript `50ff8aeb867f3e06668af6c9bfee4b6cc3ff2f60`, sole child of
  main, changing exactly the strategic transcript: `oap/active`
  (`014-a\n`), `oap/orders/014-a-online-admission-and-search-foundations.md`,
  `oap/reviews/014-a-online-receiving-index.json` and
  `oap/reviews/013-resolution.json`, all byte-exact against the strategic
  workorder copies.
- Implementation `663fc7db104addc84d52635ba8faff1bb692f3f1`, sole child
  of the transcript, changing exactly the nine indexed product paths,
  staged byte-unchanged from the verified product-only tree
  `c49e53268ceccdfab8b64ad73aaaece254c55c75` (no substitutions, no donor
  ancestry). One pre-existing path was modified
  (`src/slaif_raggedized_helper/supplied_policy.py`, preimage blob
  `f003704389a90e021cd40eef3a723194e2585b77` at the base); the remaining
  eight paths were absent at the base. The held-search behavior, the
  legacy ordinary private policy entries and the CI matrix are unchanged.

The four received online boundaries and their bounded inputs:

1. `online-request-body-admission` (donor report
   `c8ee22d91e9c060678549d5cde4a68f984061ae1`):
   `src/slaif_raggedized_helper/private_online_request_body.py` and
   `tests/unit/test_private_online_request_body.py`. Transport-neutral
   bounded decoding of the online request body: one raw body admitted as a
   single strict-UTF-8 JSON object whose top-level field names are drawn
   from the fixed route schema of the trusted route (search or answer);
   the serving-profile byte ceiling is applied before any decode or parse,
   so an oversized body never enters the decoder. The slice ends at the
   admitted bounded parsed object: raw values are carried only in the
   parsed candidate for later typed admission. No route, listener,
   credential, policy, pin, encoder or dispatch work is performed, and no
   raw request content, caller field label or parser detail leaves the
   bounded content-free refusal.
2. `online-request-shape-admission` (donor report
   `9edef6aab35c0b5903c1487ffc5405837fc13574`):
   `src/slaif_raggedized_helper/private_online_request.py` and
   `tests/unit/test_private_online_request.py`. Bounded typed search and
   answer request admission immediately after the reviewed body parser: it
   accepts the exact `AdmittedOnlineRequestBody` plus the server-selected
   configured inputs and returns immutable validated request data for the
   future request owner. The question passes the retained query boundary
   (exact UTF-8, 8192 code points and 32768 UTF-8 bytes); the answer
   history passes the retained 013 conversational input ceilings (at most
   32 labeled items, within the 200000 input-character ceiling and the
   64-item total bound), preserving question text and history order; the
   result count is finite, positive and within the configured bound;
   corpus, product and version narrowing filters and the retrieval mode
   are exact optional selections over closed bounded shapes; an omitted
   response language is kept as the question-language typed default for
   the future invocation. Every failure is one fixed stable content-free
   reason; the closed top-level route shape is rechecked at this entry
   because the parsed candidate is a mutable dict.
3. `online-search-response-projection` (donor report
   `5951647229d7a58b5cc2cab578028c10a6be654f`):
   `src/slaif_raggedized_helper/private_online_search_result.py` and
   `tests/integration/test_private_online_search_result.py`. Bounded
   public search response projection over the normal retained rerank
   composition and the released original groups: it consumes the trusted
   server request identity, the exact retained
   `RetainedRerankCompositionResult` and the released original outcome of
   the reviewed ranked-original projection, and emits only the
   Architecture 16.2 public search response fields — request and snapshot
   identity, status and retrieval mode, bounded observed stage timings,
   and the ordered hit list with chunk, document, revision, title, the
   literal original excerpt with anchored source spans copied only from
   the actually admitted excerpt records, and the applicable
   dense/lexical/fused/reranker scores copied from the validated typed
   rows under exact identity joins. A score from a stage that did not run
   stays absent, never zero. The projection is transport-neutral and
   read-only: it owns no transport, socket, worker, pin, policy
   observation, source read, ranking, score re-derivation or new time
   instrumentation; the caller owns the release and every collaborator.
4. `online-operation-admission-evidence` (donor report
   `965da16eea8eae5510252ceab24bf50977198ef2`):
   `src/slaif_raggedized_helper/private_online_operation_admission.py`,
   `tests/unit/test_private_online_operation_admission.py` and
   `src/slaif_raggedized_helper/supplied_policy.py` (updated). Private
   typed online operation admission under one absolute caller-owned
   monotonic end pre-established before any credential or metadata work:
   it composes the exact admitted `PolicyCaptureReader` observation, the
   pure supplied-policy wire decoder and the observed owner-phase
   supplied-credential matcher for the exact required operations the
   trusted route supplied. Success yields a small frozen content-free
   envelope exposing the exact legacy `PolicyRequestAdmission` record from
   the established `_build_admission` — unchanged, so the nominal
   consumers consume it by exact type at the original end — bound to the
   exact captured and reread-equal selected policy and to the trusted
   route's exact required operations at the same end. The legacy ordinary
   private policy entries and the independent source-read operation are
   unchanged: a standalone `("sources:read",)` tuple is refused by this
   entry before any reader call.

Later work is the expected-head strategic development gate (independent
code review, the required hosted checks and the authorized expected-head
merge decision). Per the order objective, request ownership, the joined
language/version-aware answer, authenticated transport and fresh public
source routes remain dependent scopes; per the non-goals this round
enables no public listener, installed service, real model or corpus
operation, runtime qualification or release.

## Acceptance evidence

1. GitHub reconciliation, clean canonical start, control receipt and
   transcript: `git fetch origin` then `git rev-parse origin/main` =
   `1c7b2e9befa17a2fb8aee8997f46dddc03910139` (the order's exact round
   base); `gh pr list --state all` showed PR 15 MERGED with head
   `b0a4e06cebc5cc4ec0bae7413ba6392e02152eb8` and no open PRs;
   `git ls-remote origin` showed no `oap/014-` ref before push. The
   canonical control receipt `control-consumed-014-a.json`
   (`CONSUMED_BEFORE_WAKE`, 2026-12-23T09:51:18Z) was reconciled once;
   no control was replayed and no FIFO reader was opened. The transcript
   commit is one child of main changing exactly the four strategic
   transcript paths (verified below).
2. Indexed blobs staged unchanged: the nine objects were materialized
   byte-for-byte from the verified product-only tree
   `c49e53268ceccdfab8b64ad73aaaece254c55c75` and produced the
   implementation child; the transfer verifier (exact command below)
   checked, per path, the exact preimage at the base (`ABSENT` for the
   eight new paths; `supplied_policy.py` preimage
   `f003704389a90e021cd40eef3a723194e2585b77`), exact blob identity at
   the implementation, every one of the four donor report commits and the
   product-only tree, byte length and SHA-256, regular source mode 100644,
   transcript byte equality for all four transcript paths, product-only
   tree equality (the `git diff` of the product tree to the implementation
   touches only the transcript paths) and a clean `git diff --check`.
   Output: `{"identifier": "014-a", "base": "1c7b2e9b...", "transcript":
   "50ff8aeb...", "implementation": "663fc7db...", "objects": 9,
   "product_tree": "c49e53268ceccdfab8b64ad73aaaece254c55c75"}`.
3. Bounded receiving proof re-run on the indexed bytes (exact command and
   results under Verification): eleven groups, 379 passed, 0 required
   skips, no skipped/xfailed/xpassed/failed cases; decision
   `QUALIFIED_EXACT_014_RECEIVING_TREE`. The order's required evidence, by
   group:
   - Transport-neutral body ceiling:
     `test_private_online_request_body.py` (23 passed: exact ceiling and
     one byte over before parse, oversized body enters no decoder,
     valid multibyte UTF-8 admits, truncated multibyte refuses UTF-8,
     duplicate top-level and nested duplicate key refused, invalid
     top-level shapes refused by typed reason, refusal retains no
     exception context, empty object admits no fields, route-specific
     field names, retrieval mode admitted on both routes, unknown field
     and authority-bearing field refused, refusal never reports raw
     content or label, untrusted route and ceiling refused, non-bytes raw
     refused, admitted candidate carries raw values for later typed
     admission).
   - Typed shape admission:
     `test_private_online_request.py` (72 passed: valid search and answer
     requests parsed by the body helper, history order preserved at the
     exact item ceiling, omitted optionals stay none, omitted language is
     the typed default, missing/blank/invalid/oversized question refused,
     question at exact multibyte boundaries admits, false or out-of-range
     result counts refused with the limit at the exact configured bound
     admitting, invalid corpus IDs and one-over item bound refused with
     the exact item bound admitting, invalid narrowing filters,
     unsupported retrieval modes and roles or history items refused,
     history one over the item ceiling and container shape refused,
     unsupported or invalid response language refused, search-route
     payload cannot carry answer fields, non-admitted body refused,
     non-UTF-8-encodable admitted text refused at the exact path,
     post-parser payload mutation and hand-built non-dict payload
     refused, configured inputs closed, refusal carries no raw value or
     parser detail, admitted values select nothing outside the request).
   - Exact ranked source and measured/absent value projection:
     `test_private_online_search_result.py` (4 passed: executed stage
     projects the 16.2 public response with the measured values, titled
     world releases the reversed top hit, authorized RRF-only projects
     the fixed mode without rerank values — the unexecuted stage stays
     absent, never zero, no-hit shape and explicit safe outcomes) with the
     retained `test_private_ranked_originals.py` regression (10 passed:
     executed stage reverses the top original hit, stage cap exposes no
     unstaged tail, distinct empty propagation, authorized RRF-only stage
     preserves label/reason/spans, above-ceiling typed insufficiency,
     authority-change-before-release refusal, foreign-row custody
     refusal, zero-requested insufficiency, two-source group binds the
     callback to each source, wrong-source observation refuses
     exposure) and the retained-world fixture
     `test_private_evidence_retained_fixture.py` (1 passed).
   - Trusted operation and fixed-end legacy regression:
     `test_private_online_operation_admission.py` (43 passed: public API
     surface, content-free immutable outcome, admission constructor
     refused and frozen, success bound to the exact policy and required
     operations, distinct route tuples under the same end, answer route,
     source-only principal-specific denial for the search route, missing
     required operation specific denial, absent or invalid/unmatched
     supplied bytes generic refusal, changed selection generic including
     full operations, malformed or missing selection generic refusal,
     expired end at entry, capture and match deadlines, late usable
     success and late specific denial never delivered, legacy fixed-end
     and legacy relative entry same outcomes, no content in any refusal,
     entry argument admission refused, standalone source-only tuple
     refused before the reader call, recheck deadline refused) with
     `test_supplied_policy.py` (124 passed),
     `test_private_policy_request.py` (45 passed), the fixed-end legacy
     regression `test_private_policy_fixed_end_composition.py` (2 passed:
     stable original end permanent refusal, invalid ends and credential
     shapes) and the unchanged source-read gate regression
     `test_private_source_read.py` (7 passed), plus `test_config.py`
     (48 passed).
4. Immutable SELF report: this file, one report-only child of the
   implementation commit; canonical transfer verified by the transfer
   verifier (step 2 output) and re-run with `--report` after this commit;
   the exact remote head, report bytes, report-only diff and first-parent
   identity are verified from the remote state before the response. The
   byte-exact prior resolution committed in the transcript records the
   013 decision `MERGED` (PR 15, accepted head
   `b0a4e06cebc5cc4ec0bae7413ba6392e02152eb8`, merge commit
   `1c7b2e9befa17a2fb8aee8997f46dddc03910139`,
   `merge_tree_matches_head: true`, baseline NOT_RUN, DHA NONE). Merge is
   left to the authorized strategic expected-head path after the full
   objective and required checks.

## Verification

Exact commands from the canonical repository root, with
`strategic=/home/janezp/codex-supervision/slaif-raggedized-helper`,
`transcript_sha=50ff8aeb867f3e06668af6c9bfee4b6cc3ff2f60`,
`implementation_sha=663fc7db104addc84d52635ba8faff1bb692f3f1`:

```bash
strategic=/home/janezp/codex-supervision/slaif-raggedized-helper
python3 -B /dev/shm/oap-014a-verify-canonical-transfer.py \
  "$strategic/workorders/014-a-online-receiving-index.json" \
  "$strategic/workorders/014-a-online-admission-and-search-foundations.md" \
  "$transcript_sha" "$implementation_sha"
proof_dir=$(mktemp -d /dev/shm/oap-014a-canonical-proof.XXXXXXXX)
python3 -B /dev/shm/oap-014a-proof-receiving.py \
  "$strategic/workorders/014-a-online-receiving-index.json" "$proof_dir/receiving-proof.json"
```

- Transfer verifier (pre-report): exit 0 with the step-2 JSON above
  (identifier 014-a, 9 objects, product-tree equality, whitespace check
  clean); repeated with `--report <this commit>` after this commit, also
  exit 0 (report-only path and topology declaration).
- Bounded receiving proof: the runner verified every indexed object
  against the product-only tree, archived
  `c49e53268ceccdfab8b64ad73aaaece254c55c75` to an isolated /dev/shm tree
  and ran, per group, under `timeout -k 5 120 prlimit --cpu=60
  --as=1073741824 -- taskset -c <pinned core>` with single-threaded BLAS
  and the repository venv interpreter. Actual results:
  `test_private_online_search_result.py` 4 passed (batches of 1/1/1/1);
  `test_private_ranked_originals.py` 10 passed (batches of 1 each);
  `test_private_evidence_retained_fixture.py` 1 passed in 12.61s;
  `test_private_policy_fixed_end_composition.py` 2 passed in 1.02s;
  `test_private_source_read.py` 7 passed in 1.23s; `test_config.py`
  48 passed in 0.31s;
  `test_private_online_operation_admission.py` 43 passed in 1.05s;
  `test_private_online_request.py` 72 passed in 0.33s;
  `test_private_online_request_body.py` 23 passed in 0.11s;
  `test_private_policy_request.py` 45 passed in 1.19s;
  `test_supplied_policy.py` 124 passed in 4.28s. Total 379 passed; no
  skipped, xfailed, xpassed or failed cases; `required_skips: 0`. Proof
  record `/dev/shm/oap-014a-canonical-proof.mBJPV2l7/receiving-proof.json`
  (decision `QUALIFIED_EXACT_014_RECEIVING_TREE`, product tree
  `c49e53268ceccdfab8b64ad73aaaece254c55c75`, base
  `1c7b2e9befa17a2fb8aee8997f46dddc03910139`, total 379, baseline
  `NOT_RUN`, dha `NONE`), log
  `/dev/shm/oap-014a-canonical-proof.mBJPV2l7/receiving-proof.log`
  (2926 B, SHA-256
  `8a961adb6a7d3bd8b24c88fff4a6b83f742937d4b65aeb4e4e7fe380eb640712`).
  /dev/shm is ephemeral; the record content is reproduced here and the
  proof re-runs exactly from the committed tree.
- Mock/live distinction: all cases are synthetic, offline and
  fixture-owned (disposable stores and private short Unix-socket scratch
  under /dev/shm); no installed service, gateway access, model execution,
  GPU, real corpus or protected resource was touched. These results are
  local fixture-only findings, not installed-operation or real-route
  qualification.
- Implementation-head CI at PR 16 is read from live required-check policy
  by the strategic expected-head path; this report does not certify this
  report commit's future push or checks. A separate post-publication
  receipt records the observed remote state.

## Documentation impact

No documentation path is indexed by this round; the 013 evidence contract
and the CI matrix are unchanged. The four received modules are private
internal boundaries: the body parser and typed admissions are the
transport-neutral admission slice for the future request owner, the
search projection is the one private handoff for the later transport
owner, and the operation admission is the typed outcome boundary for the
trusted operator-owned reader — request ownership, the joined
language/version-aware answer, authenticated transport and fresh public
source routes remain for the dependent 014 joins. It claims no production
runtime, live model, baseline run or deployment result.
