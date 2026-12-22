# OAP Coding Report — 011-c

Identifier: 011-c
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 13
Branch: oap/011-contextual-index-evaluation
Base branch: main
Round base commit: 38d8c9cf50287313e6071109f338aacf95ca1cc3
Transcript commit: ab59becd5f13bfecd24385cbae74bc07eac94ee0
Implementation head SHA: e75127213483738b2c7a17e4f4b307a83bb26191
Report publication commit: SELF

## Work and scope

Order 011-c (FINAL, PR mode AMEND_EXISTING_PR) receives the reviewed
owner-bound unexecuted enriched plan, count-free owner re-open,
original-backed stored-row binding for authorized offline assembly,
private structural row map and lexical projection into the existing
PR 13 over the exact round base
`38d8c9cf50287313e6071109f338aacf95ca1cc3` (the published 011-b
report head; verified main
`89a62ba6ad2991803b1862270bcf09ac6dc6c1a3` is the 010 merge commit).
GitHub was reconciled before any mutation: PR 13 OPEN, MERGEABLE
(CLEAN), not a draft, `headRefOid 38d8c9cf50287313e6071109f338aacf95ca1cc3`
equal to the local branch and `origin/oap/011-contextual-index-evaluation`,
base `main`, `autoMergeRequest null`, and exactly one open PR in the
repository (no `oap/011-*` duplicate). Declared order hashes verify:
Architecture SHA-256 `4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a`
equals `sha256sum ARCHITECTURE.md` (and the projection's declared
source hash), and Governance SHA-256
`27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc`
equals the `manifest_sha256` reported by
`python3 oap/bin/check_state.py --repo-root .`
(`activation_matches_current_governance: true`, state ACTIVE, active
`011-c`, report None at observation).

This round is the explicit same-context continuation of the same
unfinished 011-c round after the provider returned 503 Service
Unavailable on the first client request of the fresh default repaired
session. The sole external control wrapper had already consumed the
official control receipt once at
`2026-12-22T00:43:37.758143+00:00` (state CONSUMED_BEFORE_WAKE,
regular `.oap-state/control-consumed-011-c.json`); the strategy-side
recovery record
(`audit/contextualization-order-preparation/Root-011-c-client-recovery-and-continuation.json`,
00:48:21 UTC) names this same-order wake with
`no_control_replay: true`. It was not re-read, no signal was replayed,
no new waiter or second reader was started, and no response had
previously been attempted. No report or new commit existed before
this round (branch head equal to the 011-b report head, working tree
carrying only the activated order bytes). The prior resolution
`ACCEPTED_QUALIFIED_OWNED_ENRICHED_RENDERING_CONTINUE_SAME_011`
(011-b, byte-exact transcript copy
`oap/reviews/011-c-prior-resolution.json`, SHA-256
`1f7300ead3b85876531802c9e0d81a9d432e7acdd12bb91a29a50a033f5ba095`)
records the exact 011-b report passing GitHub run 50919011967 attempt
1 with all five required jobs and 78 steps, per-Product 1,583 ordered
unit A cases, 2,061 ordered unit B cases and 1,216 integrations.

Donor reconciliation in the canonical object store (the six indexed
reports, implementations and preparation ancestry; only the indexed
final objects enter canonical Git):

- lane enrichment-owned-text-reopen: report
  `9d5838d860615677746222eaba793ebfadbe1771`, implementation
  `0ed67a06002921fc4e040fdd9ee4a20364df0d0c`, effective base
  `38d8c9cf50287313e6071109f338aacf95ca1cc3` (the round base), no
  preparation heads.
- lane enrichment-counted-plan-rows: report
  `378f989d3de63d36a77fb178888ea7b8157bcbc2`, implementation
  `0412726487ef06bca47d3abea49e7a24a52e7448`, effective base and
  preparation head `21840c9d2c627942784e687520faea8b32df25a4`.
- lane enrichment-owned-batch-plan: report
  `a4c98a4001a97a2f01a177279c9780fe4b10ede2`, implementation
  `fd15bf785b3a14bd2ee45ae285c566b75a081db4`, effective base and
  preparation head `624f905e9799c3e9f787f01a08cf33434084f8e9`.
- lane enrichment-lexical-bound-partition: report
  `e4e93cc0841e86d97ce5662652b4861da8e62c4f`, implementation
  `cdcc306db748d9bb06d168c4c5e009def073ecc8`, effective base
  `9d5838d860615677746222eaba793ebfadbe1771`, no preparation heads.
- lane enrichment-row-map-wire: report
  `3fc1d42f9a4ed46a3ff6bce829570f13fb255704`, implementation
  `d9e63f7e4289b9def4e458e1122cbc85bfa6c311`, effective base
  `e4e93cc0841e86d97ce5662652b4861da8e62c4f`, no preparation heads.
- lane enrichment-owned-stored-row: report
  `19e6e6e7832e94667af8a148ebfe5f5a1fbc5a72`, implementation
  `a3f5bfde52a97f6f8579a96815ee38e9594de3f8`, effective base
  `9d5838d860615677746222eaba793ebfadbe1771`, no preparation heads.

The ordered donor preimage chain for the counted-row projection
superseded by the owner batch-plan changes is verified by the
transfer checker: the canonical preimage
`b14d85d089b6c87bb2fcf0f55c53c3ac0d21b785` of
`src/slaif_raggedized_helper/embedding_batch_plan.py` at the round
base differs from the donor-side preimage
`a3ced1c2636756f8e9a65f8e7fe6cc1b377a54e3` carried by the
counted-plan-rows lane, and the received final blob is the
owned-batch-plan object bound to the later preparation head.

Transcript `ab59becd5f13bfecd24385cbae74bc07eac94ee0` (sole parent
`38d8c9cf50287313e6071109f338aacf95ca1cc3`), exactly 4 paths, all
byte-verified against the strategy sources before commit:
- `oap/orders/011-c-owned-plan-and-read-evidence.md` (6,936 B, the
  exact FINAL order bytes, byte-identical to the strategy workorders
  source, SHA-256
  `7241ffa31f655b2f86c4b1b5930bef6acedf38a4acf33e2ac0145a1b859b3058`);
- `oap/active` = `011-c` + LF (6 B, exact);
- `oap/reviews/011-c-owned-plan-and-read-evidence-index.json` (17,067
  B, SHA-256
  `0ab4e87c773713eebe9ce119ad0215fc489eb1b8d7ace9d5db545d4ceb237ac2`,
  matching the order's declared digest);
- `oap/reviews/011-c-prior-resolution.json` (2,463 B, SHA-256
  `1f7300ead3b85876531802c9e0d81a9d432e7acdd12bb91a29a50a033f5ba095`,
  matching the order's declared digest).

Implementation `e75127213483738b2c7a17e4f4b307a83bb26191` (sole
parent `ab59becd5f13bfecd24385cbae74bc07eac94ee0`), exactly the
thirteen allowlisted paths, 3,334 insertions, 125 deletions, every
object byte-identical to its indexed donor report blob (blob SHA,
SHA-256 and byte count verified):

- `src/slaif_raggedized_helper/enriched_retrieval.py` (9,223 B,
  SHA-256 `3082a2d9d9c87b302d49f9ce77f3c83a1220f78f2ede31cd920a9fc36d894d64`,
  preimage `f6739a00bc4fe28dbb9282f7fb65ae29941e226f`): the shared
  original-owner context plus the count-free read-side entry
  `_owned_enriched_text` with zero tokenizer startup and no new
  annotation transport, the shared pure render/identity seam, and the
  unchanged counted entry signature with the count executed inside
  the shared scope (lane enrichment-owned-text-reopen).
- `src/slaif_raggedized_helper/retrieval_representation.py` (18,643
  B, SHA-256 `fcc29e9c2cdfc87635a10e2dc32c37bf85885696c3ff1b994bdc0efe2a2ace64`,
  preimage `cedffc52337ac8a710b645b720cb78b20e242edc`): the extended
  enriched representation/identity contract consumed by the re-open
  and counted entries.
- `tests/integration/test_enriched_retrieval_composition.py` (46,703
  B, SHA-256 `90598096ba10e6b015a8bec8bfe7e2110218513ae1925cc2ff675e71e5ed6d6b`,
  preimage `966d5f82088a9d08212fd34a3f57ddb64098de31`): the extended
  composition suite with the owned re-open parity and
  owner-refusal-before-render-evidence cases.
- `src/slaif_raggedized_helper/embedding_batch_plan.py` (14,044 B,
  SHA-256 `3fdeef58f84882aa8f578636252a93ae0c2a197f1a6a40e48e349069fae995a4`,
  preimage `b14d85d089b6c87bb2fcf0f55c53c3ac0d21b785`): the raw batch
  plan with the counted-row projection superseded by the owner
  batch-plan changes (lane enrichment-owned-batch-plan).
- `tests/integration/test_enriched_embedding_plan_rows_composition.py`
  (7,055 B, SHA-256
  `e27fa32c162c7691d4ba026456e29d4e7074c24523606955cae8ef101490f9a1`,
  new; lane enrichment-counted-plan-rows): the counted enriched row
  projection with the raw plan kept byte-identical and the
  expected-identity/receipt mismatch refusals.
- `src/slaif_raggedized_helper/enriched_embedding_batch_plan.py`
  (13,167 B, SHA-256
  `eb40b6ca391a6013087a175b45ab984b9e2fc3ca1f95c5cf476f248292718186`,
  new): the unexecuted owned enriched batch-plan objects for
  authorized offline assembly.
- `tests/integration/test_owned_enriched_embedding_batch_plan_composition.py`
  (23,905 B, SHA-256
  `0f9b2f58a9951c59fe92451b2e7ed9590eb5a3bbc395bd49da9e755275a984d5`,
  new): the owned plan composition, mismatched-owner/stale/rejected
  and total-limit refusals.
- `src/slaif_raggedized_helper/raw_snapshot_lexical.py` (12,983 B,
  SHA-256 `b837eda9fcb038ce952c7b69baa087dcc40be8c274ee3cb55b2fbe257b5e1b5e`,
  preimage `25d7bbaccb42d12ead8cd332688618bb9ddd6156`): the shared
  bounded analysis and partition encoding with the variant-versioned
  private payload boundary whose public parser still refuses the
  enriched kind (lane enrichment-lexical-bound-partition).
- `tests/unit/test_enriched_lexical_bound_partition.py` (7,268 B,
  SHA-256 `c32d30b9b7eb32c23bfa3a7c836bb6127e577caf6dd8e86b682a1cc062b27a7b`,
  new): the private structural subset digest binding, ordered
  rendered rows and variant/mismatch refusals on indexed fixtures.
- `src/slaif_raggedized_helper/raw_snapshot_rows.py` (10,142 B,
  SHA-256 `b410e9bb2a4edf1f815aee5e53480567f37e16b9889e6d6132e1145a3067eaf6`,
  preimage `2c7658ee5d48f95c5330eae20b66548600551e2c`): the shared
  bounded canonical parse and subset machinery under the structural
  row contract with the public raw parser, RawRowMap, subset_bytes
  and bind byte-stable, plus the private enriched entries (lane
  enrichment-row-map-wire).
- `tests/unit/test_enriched_row_map_wire.py` (8,908 B, SHA-256
  `1cee5c4c2d8e5185de70d531b2b9d95717110aa67018c6c16716e3c591c87d4f`,
  new): the enriched parse identity and subset binding, raw
  byte/subset parity, cross-kind and structural refusals, caps and
  wire refusals, fresh re-check and subset identity, frozen carriers.
- `src/slaif_raggedized_helper/enriched_snapshot_source_rows.py`
  (16,493 B, SHA-256
  `f235bdcb9034b9c92fa4990b8162739d490b6909f8a21bb918b1a4d708b2ed73`,
  new): the original-backed stored-row binding and the count-free
  owner re-open admission (lane enrichment-owned-stored-row).
- `tests/integration/test_enriched_snapshot_source_rows_composition.py`
  (30,339 B, SHA-256
  `5cd85dc8de5c83a29f1b2f893b82f65e7f30780503189ed581886dd5cd280db2`,
  new): the stored-row positive with the exact positional dense row
  bytes plus the expected-row, vector-position, annotation,
  reader-gate/boundary and no-worker/no-publication refusal cases.

Transfer: every object is byte-identical to its indexed donor report
blob (verified by the receiving-transfer checker); donor-only orders,
reports and merge ancestry stay local and do not enter the canonical
PR history (the implementation is a plain child of the transcript).
No merge was performed; strategy owns development disposition and any
merge, which remains strategic after the complete 011 scope passes
exact review and applicable gates.

## Acceptance evidence

1. All exact donor reports, preparation ancestry, canonical preimages
   and selected source/test blobs were reconciled; the observed
   composition topology and every final blob were transferred
   exactly.
   - `check-011-receiving-transfer.py` (exact command in
     Verification) exits 0: transcript is the sole child of base
     `38d8c9c`, implementation the sole child of the transcript; the
     transcript diff is exactly the four records with byte-equal
     content; the implementation diff is exactly the thirteen indexed
     objects; the canonical preimage and each donor report blob equal
     the index; SHA-256 and byte counts of the transferred data are
     exact; the ordered donor preimage chain for the counted-row
     projection superseded by the owner batch-plan changes verifies.
2. The exact boxed source plan and read-side test set run from the
   exact canonical objects (private archive of the implementation
   head under `/dev/shm`, locked cached venv interpreter, isolated
   native synthetic fixture, private scratch, 120 s wall / 60 s CPU /
   1 GiB address space, one thread per test process):
   - 105 focused cases pass (23.47 s): 28 new unit cases
     (`tests/unit/test_enriched_lexical_bound_partition.py`,
     `tests/unit/test_enriched_row_map_wire.py`) and 13 new
     integration cases (`test_enriched_embedding_plan_rows_composition.py`,
     `test_enriched_retrieval_composition.py`,
     `test_enriched_snapshot_source_rows_composition.py`,
     `test_owned_enriched_embedding_batch_plan_composition.py`) plus
     the frozen raw/plan focus suites
     (`test_embedding_batch_plan.py`, `test_raw_snapshot_rows.py`,
     `test_raw_snapshot_lexical.py` and the retained composition
     cases).
   - The verified completed fixture performs no new annotation
     transport, tokenizer startup or derived publication on
     stored-row re-open; the bounded test cases show the owner
     re-open admission executing inside the actual owned context on
     the real source bundle values with the exact stored batch,
     exact int non-negative vector position, caller-expected space ID
     and definition fingerprint against the stored dependencies.
     The existing journal owner can initialize an absent record or
     reconcile a verified interrupted output, so this seam does not
     claim an immutable catalog read boundary.
3. Raw plan build and raw lexical/row-map contracts retain exact
   behavior: the frozen raw plan, row-map and lexical focus suites
   pass unchanged on the received source, and the counted row
   projection keeps the raw plan byte-identical. The private enriched
   lexical payload uses the exact selected structural subset digest
   and ordered rendered rows; the variant and mismatch refusals use
   the indexed fixtures and reach the fixed content-free refusals.
4. The full ordered Product collection reproduces exactly from the
   exact receiving commit, with only the explicitly indexed case
   additions:
   - Unit A 1,611 (SHA-256
     `9eab71b7f0f7a4cce8fce5d6d0d6d1bd74005b4cfa4c344765766eb2249904e5`),
     Unit B 2,061 (SHA-256
     `56cd3fd02e358550e5b7c8994a0c18057ce61c08cf621e875a7f618188dc1f67`),
     integration 1,229 (SHA-256
     `b30cf45e08ac2040f0e834b5176d9d96aa5d2fdd5232cfd5def86060565ea2d3`)
     — byte-identical to the exact receiving index digests.
   - The base `38d8c9c` collection (1,583 / 2,061 / 1,216, digests
     `e7c4f93e18353ac365041c918bd3e78f5a87da3001cfa82dce681075d5642997`,
     `56cd3fd02e358550e5b7c8994a0c18057ce61c08cf621e875a7f618188dc1f67`,
     `e4ae660bb3a6380d3f526d159260cb673d8cee7a2620ce0768c261d2f6729ddb`)
     is an order-preserving subsequence of each implementation
     collection; the 28 added unit cases are exactly the index's
     `added_unit_a` list in the two new unit files; the 13 added
     integration cases are exactly the index's `added_integration`
     list in the three indexed integration files; Unit B is
     byte-identical (same inventory SHA-256 at base and
     implementation).
5. One exact transcript, one product child and one report-only child
   were committed and published to the existing branch and PR once (a
   single branch push carrying all three commits). Remote publication
   is verified before this response: the remote branch head and PR 13
   `headRefOid` equal the report commit, the remote report bytes equal
   the local bytes, the report commit changes only the report path
   with the implementation head as sole parent (re-verified with the
   transfer checker `--report` mode and `oap.py verify-report`); the
   separate post-publication receipt records the post-push checks.

## Verification

Exact commands and results (implementation head
`e75127213483738b2c7a17e4f4b307a83bb26191`, transcript
`ab59becd5f13bfecd24385cbae74bc07eac94ee0`, base
`38d8c9cf50287313e6071109f338aacf95ca1cc3`):
- `python3 -B
  audit/contextualization-order-preparation/check-011-receiving-transfer.py
  workorders/011-c-owned-plan-and-read-evidence-index.json
  ab59becd5f13bfecd24385cbae74bc07eac94ee0
  e75127213483738b2c7a17e4f4b307a83bb26191` (strategic home):
  exit 0 with the full JSON result (topology, transcript bytes,
  canonical preimages, donor blobs, transferred byte counts,
  inventories).
- `SLAIF_NATIVE_TEST_ROOT=/home/janezp/.local/share/uv/python/cpython-3.12.15-linux-x86_64-gnu
  SLAIF_NATIVE_TEST_PYTHON=python3.12
  SLAIF_NATIVE_TEST_PACKAGES=/home/janezp/.oap-dev/native-test-backend-20261111/packages
  TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=1
  bash
  audit/contextualization-order-preparation/check-010-receiving-proof.sh
  workorders/011-c-owned-plan-and-read-evidence-index.json
  e75127213483738b2c7a17e4f4b307a83bb26191` (strategic home):
  exit 0 — `105 passed in 23.47s` on the private archive of the
  implementation head, scoped Ruff on the thirteen paths `All checks
  passed!`, node inventories byte-equal to the index, and
  `git diff --check base..implementation` clean.
- Base order-preservation collection (the same collector on the
  archive of `38d8c9c`, private scratch): 1,583 / 2,061 / 1,216 with
  the subsequence/additions result recorded in Acceptance evidence 4.
- OAP scaffold: `python3 -m unittest discover -s tests/oap` -> "Ran
  92 tests ... OK"; `python3 oap/bin/check_state.py --repo-root .`
  -> state ACTIVE, active `011-c`, report None,
  `activation_matches_current_governance true`, manifest
  `27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc`.
- Mock/live distinction: the only real execution is the bounded
  native tokenizer work on the cached synthetic fixture (read-only
  fixture, isolated worker per use); every other fixture is synthetic
  and offline. No model execution, no encoder dispatch, no
  row/snapshot admission, no production CLI, no real data or service
  changes; baseline NOT_RUN. No skipped, pending, missing or blocked
  case in the focused suite.
- Hosted CI: this report cannot certify its future push/checks. The
  separate post-publication receipt and the strategic review record
  the terminal outcome on the exact immutable report head, with CI
  attributed to that exact commit.

## Documentation impact

- The received module docstrings document the authority boundary:
  the count-free read-side entry executes no tokenizer and no new
  annotation transport; the owned stored-row binding correlates the
  caller's trusted builder registry by identity and revalidates the
  chunk binding against the actual original-backed ingestion bundle;
  the private lexical/row-map payloads grant no source authority and
  the public raw parser still refuses the enriched kinds; the raw
  plan, row-map and lexical bytes keep their exact pre-transfer
  behavior.
- No CLI, codec, receipt or operator documentation changed; no
  implemented command, measured performance, license clearance or
  readiness is claimed.

## DHA and boundaries

- Order Decision: NONE; no ordered append was made. No consequential
  candidate requiring adjudication was observed in scope.
- Preserved resources: installed services and artifacts, existing
  client settings, sibling worktrees (all six donor worktrees remain
  untouched; donor-only orders, reports and merge ancestry stay
  local), real data, the original readers and private configuration
  are untouched; no protected change, tag, deploy, release or
  auto-merge.
- No merge performed; PR 13 remains OPEN for strategic disposition.
  Development merge remains strategic after the complete 011 scope
  has passed exact review and applicable gates.

## Limitations and remaining work

- This order ends at exact offline planning and read-side evidence
  for authorized assembly plus the structural lexical projection:
  GPU plan and producer dispatch, combined partition admission,
  COMPLETE-only catalog reopen, manifest/publication and matched
  measurement remain dependent (order non-goals).
- Representative measurement NOT_RUN; installed runtime UNPROVEN;
  baseline NOT_RUN. No embeddings, promotion, snapshot, dense or
  lexical consumer, installed tokenized-budget or rendered-token
  qualification attaches to this slice.
- Hosted CI on the exact report head is pending at publication and
  is certified separately (post-publication receipt / strategic
  review).
