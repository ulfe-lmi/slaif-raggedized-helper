# OAP Coding Report — 011-d

Identifier: 011-d
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 13
Branch: oap/011-contextual-index-evaluation
Base branch: main
Round base commit: a2e297409809b815c4e62f2e9d9e918202750085
Transcript commit: a0af4cf38b9139b61dfe38205fc0173a146f307c
Implementation head SHA: 57cb9f07e01a9d3f0b5533ca424e6025410b2bb8
Report publication commit: SELF

## Work and scope

Order 011-d (FINAL, PR mode AMEND_EXISTING_PR) receives the reviewed
exact enriched GPU launch binding, dense partition projection,
existing-COMPLETE stored-row owner, actual two-document dual
projection and bounded enriched core-manifest codec into the existing
PR 13 over the exact round base
`a2e297409809b815c4e62f2e9d9e918202750085` (the published 011-c report
head; verified main
`89a62ba6ad2991803b1862270bcf09ac6dc6c1a3` is the 010 merge commit).
GitHub was reconciled before any mutation: PR 13 OPEN, MERGEABLE, not
a draft, `headRefOid a2e297409809b815c4e62f2e9d9e918202750085` equal
to the local branch and `origin/oap/011-contextual-index-evaluation`,
base `main`, `autoMergeRequest null`. Declared order hashes verify:
Architecture SHA-256 `4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a`
equals `sha256sum ARCHITECTURE.md` (and the projection's declared
source hash), and Governance SHA-256
`27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc`
equals the `manifest_sha256` reported by
`python3 oap/bin/check_state.py --repo-root .`
(`activation_matches_current_governance: true`, state ACTIVE, active
`011-d`, report None at observation).

The sole external control wrapper had already consumed the official
control signal once at round start; it was not re-read, no signal was
replayed, no new waiter or second reader was started, and no report or
new commit existed before this round (branch head equal to the 011-c
report head, working tree carrying only the activated order bytes).
The prior resolution
`ACCEPTED_QUALIFIED_PLAN_AND_ROW_EVIDENCE_CONTINUE_SAME_011`
(byte-exact transcript copy `oap/reviews/011-d-prior-resolution.json`,
SHA-256 `e5dfc4dad22d48447379491c98da2daa5541f0d149c53b2736842674ce24f8b0`)
records the exact 011-c report passing GitHub run 50941044155 attempt
1 with all five required jobs and 78 steps, per-Product 1,611 ordered
unit A cases, 2,061 ordered unit B cases and 1,229 integrations.

Donor reconciliation in the canonical object store (the five indexed
reports, implementations and preparation ancestry; only the indexed
final objects enter canonical Git):

- lane enrichment-gpu-bound-plan: report
  `e6d033df5e824cd3b8800ad4c58bcb53569013f3`, implementation
  `b664a46d056517d3a2c5bbd8183a9a2801c1bcdc`, effective base
  `a4c98a4001a97a2f01a177279c9780fe4b10ede2`, no preparation heads.
- lane enrichment-dense-bound-partition: report
  `74cb0654bafe38bac7b7a20e805f2a594f117df2`, implementation
  `72ef66052a458cfa645adcb9022ecc1e433ff6ff`, effective base
  `3fc1d42f9a4ed46a3ff6bce829570f13fb255704`, no preparation heads.
- lane enrichment-complete-row-owner: report
  `a94a0e22d21e683764af7ad722748d1915f0cb2f`, implementation
  `e9c8fe99f5895282744ff729ce6b6829bcd9c792`, effective base
  `19e6e6e7832e94667af8a148ebfe5f5a1fbc5a72`, no preparation heads.
- lane enrichment-owned-dual-partition: report
  `616efacd11944e785769fe839ed1ca1ee5a04411`, implementation
  `350dbd98c467d88ebe56213dd3bd6bdff3e05dfb`, effective base and
  preparation head `4eda0f51a0bdc93e788cf4c69f53fff7d66d` (first
  parent `74cb0654bafe38bac7b7a20e805f2a594f117df2`, second parent
  `19e6e6e7832e94667af8a148ebfe5f5a1fbc5a72`, clean tree
  `e7c61cb97e2647d876106e41ea24127758b3f57d`), as declared by the
  order.
- lane enrichment-core-manifest-wire: report
  `61992c16cb89a380240f329dafa0e82776069b8e`, implementation
  `67517dcd4d6c946a5219432b76695f2de07e0b66`, effective base
  `a2e297409809b815c4e62f2e9d9e918202750085` (the round base), no
  preparation heads.

Every donor topology (report sole child of its implementation,
implementation sole child of its effective base), every donor-side
preimage at its effective base, every donor report blob, and every
donor resolution and receipt record (bytes and SHA-256) were verified
against the index before transfer.

Transcript `a0af4cf38b9139b61dfe38205fc0173a146f307c` (sole parent
`a2e297409809b815c4e62f2e9d9e918202750085`), exactly 4 paths, all
byte-verified against the strategy sources before commit:
- `oap/orders/011-d-bound-index-components.md` (7,502 B, the exact
  FINAL order bytes, byte-identical to the strategy workorders source,
  SHA-256 `b570826235aca10284ad62e9eb653a7bf826db3341d6e36243469aace7839eab`);
- `oap/active` = `011-d` + LF (6 B, exact);
- `oap/reviews/011-d-bound-index-components-index.json` (20,566 B,
  SHA-256 `03c14f1e06900044c845489156c52288a9fd6794265f3071df4516e457147512`,
  matching the order's declared digest);
- `oap/reviews/011-d-prior-resolution.json` (2,562 B, SHA-256
  `e5dfc4dad22d48447379491c98da2daa5541f0d149c53b2736842674ce24f8b0`,
  matching the order's declared digest).

Implementation `57cb9f07e01a9d3f0b5533ca424e6025410b2bb8` (sole
parent `a0af4cf38b9139b61dfe38205fc0173a146f307c`), exactly the
fourteen allowlisted paths, 3,096 insertions, 157 deletions, every
object byte-identical to its indexed donor report blob (blob SHA,
SHA-256 and byte count verified):

- `src/slaif_raggedized_helper/gpu_embedding_plan.py` (12,305 B,
  SHA-256 `09ee7fac4f7b81362c2ef2a3b2fa239b8a3c2c3b5187653160aecf998b147678`,
  preimage `93b3e454abb619308458672a216a4a87ddade097`): the fresh
  source-bound GPU execution declarations with the enriched planner
  bound to the established GPU pipeline (launch reservation, borrowed
  unstarted launch prediction, startup and dependency bindings, wire
  caps, prediction recheck and canonical plan/spec assembly); still no
  GPU worker start (lane enrichment-gpu-bound-plan).
- `tests/integration/test_enriched_gpu_embedding_plan_composition.py`
  (16,021 B, SHA-256
  `c8d402f00138b38b40cec4e449109ec75435848800c4c70168b3df80bbb94193`,
  new; lane enrichment-gpu-bound-plan): the composed owned
  enriched-plan-positive with exact row/text parity against the fresh
  owned source plan, the borrowed unstarted launch kept intact with
  zero encoder dispatch and journal/batch writes, the bounded fixed
  refusal cases (corrupted original, detached native runtime record,
  corrupted native artifact, wire row cap before any count, changed
  second prediction) and the policy/execution-identity binding with
  the raw family formula, foreign space and foreign enriched policy
  refused.
- `src/slaif_raggedized_helper/enriched_embedding_batch_plan.py`
  (13,282 B, SHA-256
  `ae34aa91e2c5673d21c561c9c4049bf0d19f86ef5f63bc639d85514bbbabdab2`,
  preimage `ca9d66047295ee7e242b962eb08405aa8ec40bfd`): the immutable
  unexecuted enriched batch plan with the enriched and batch policies
  bound under a pinned distinct policy identity, owner gate inside the
  live handoff context as the only annotation authority, no production
  caller and no encoder dispatch (lane enrichment-gpu-bound-plan).
- `src/slaif_raggedized_helper/raw_snapshot_dense.py` (8,611 B,
  SHA-256 `c6d55ef6944ca1b918a51f148e64d88fa7e0c1d2dd8260df2bfbc90a3717aefe`,
  preimage `35f4ca0b916401ac5e674552daedcab07b05c069`): the private
  enriched dense projection rechecking the owner's exact admitted
  enriched row-map bytes, comparing each ordered Row declaration
  positionally against the re-parsed subset rows and encoding the
  positionally matched vector blocks with no store lookup and no
  variant manifest or publication authority; the raw entry and vector
  encoding stay unchanged (lane enrichment-dense-bound-partition).
- `tests/unit/test_enriched_dense_bound_partition.py` (8,844 B,
  SHA-256 `f31adb034fdf3989267e7c2bb1d328820c54b76a8b4d53fbdaccaecfa4cc34b9`,
  new; lane enrichment-dense-bound-partition): the positional
  projection positives and the bounded refusals (reversed row/vector
  pairs, changed map digest, displaced declaration, truncated/extended
  pair and block shapes) all before any encoding, plus the no-store-
  lookup and raw-map-bytes refusal witnesses.
- `src/slaif_raggedized_helper/context_worker.py` (65,247 B,
  SHA-256 `d468828b3fc80032fa8538d4bb9ab94bdfae8b1bb109d756ab450187b5e02313`,
  preimage `7967e5b2051d6f2437575b61a250fb2638c891e2`): the existing
  verified owner handoff plus the fixed existing-COMPLETE verification
  route reopening the same durable journal read-only through the same
  ownership protocol (lane enrichment-complete-row-owner).
- `src/slaif_raggedized_helper/enriched_retrieval.py` (11,932 B,
  SHA-256 `a5ac794a4197df9add078f59616cb77b4612691bdf0db5f1f5c317762c22df08`,
  preimage `4add24c96b7a3bf42cb29fb8405c23602dd4cde4`): the
  COMPLETE-only count-free read-side adapter
  (`_owned_enriched_text_complete`) over the shared render/identity
  seam, consuming the fixed existing-COMPLETE verification path; the
  journal is neither initialized nor modified and every state other
  than a verified COMPLETE refuses before any repair, append,
  annotation transport or output publication (lane
  enrichment-complete-row-owner).
- `src/slaif_raggedized_helper/enriched_snapshot_source_rows.py`
  (19,043 B, SHA-256
  `a14919df465838a25d77cd6e73b2a91dafae1801aeabbf6a3d1d4311fca505b7`,
  preimage `cd3cbeae4edcf53d54cc8949e07b2f659fc862bf`): the fresh
  owner-bound enriched stored-row binding against the actual
  original-backed ingestion bundle and the exact positional batch
  data, on the offline owner path, exposing the common bound-row view
  to the later dense and lexical composition (lane
  enrichment-complete-row-owner).
- `src/slaif_raggedized_helper/jobs.py` (57,084 B, SHA-256
  `0986cf090b283ad0c908e01e04d473cd7fc3ee7d1944fda8f781670f8f162b14`,
  preimage `6dc59fb4785c927e8153e35101090f2b8a1e4c4d`): the
  `AnnotationJournal.verify_complete` fixed read-only route refusing
  an absent journal directory or job record without initializing it
  and every state other than a verified COMPLETE before any repair,
  append, annotation transport or output publication, re-validating
  the retained verified output exactly as the fresh owner does (lane
  enrichment-complete-row-owner).
- `tests/integration/test_enriched_existing_complete_row_owner.py`
  (14,740 B, SHA-256
  `eb748d04192ee3bed83fe1939b54b219963df75df95b2462d395f7d8faf9745d`,
  new; lane enrichment-complete-row-owner): the existing-COMPLETE
  positive, the missing-journal refusal without initialization, the
  running-locator refusal before repair, the current-authority
  refusal cases and the verified-entry witness spawning no worker and
  publishing nothing.
- `src/slaif_raggedized_helper/enriched_snapshot_partitions.py`
  (17,217 B, SHA-256
  `87e1738c916f71817e86b87ec932367dd7ebd2e9f39dec7b47a0c305ea92f975`,
  new; lane enrichment-owned-dual-partition): the fresh owner-bound
  enriched dual-projection partition selecting the exact private
  enriched wire subset for the declared partition, requiring bounded
  typed owner declarations covering those exact selected targets as a
  bijection, binding each selected row with the actual stored-row
  owner binding against the admitted original bundle and the exact
  positional batch data, and feeding the same exact subset and
  positionally verified rows to the dense and lexical projections.
- `tests/integration/test_owned_enriched_dual_partition_composition.py`
  (26,406 B, SHA-256
  `734ad7994f274ce2817f0c9a0b7dfcb70dfe92301d786afbbb409c2add4ffa11`,
  new; lane enrichment-owned-dual-partition): the actual two-document
  positive binding the same exact authorized original-backed rows to
  dense vectors and lexical input with per-document scope, original
  citation evidence and exact stored position, plus the reversed
  stored position, replaced owner, altered subset and owner
  declaration mismatch refusals.
- `src/slaif_raggedized_helper/raw_snapshot_manifest.py` (8,596 B,
  SHA-256 `549a162d45093915556f09eae73127f456fe0ef643d3540ede7f39af958cd35a`,
  preimage `7f4889b9fd85e24e2251102b1206668b8a8ac8ec`): the bounded
  core codec admitting the distinct enriched core kind
  `slaif-enriched-snapshot-core-v1` with representation enriched and
  the distinct enriched row-map, source-membership and lexical
  descriptor schemas, sharing the normalized FP32 dense descriptor
  schema through the same finite descriptor and compatibility
  machinery; the public raw entry, limits, identity and compatibility
  behavior stay unchanged (lane enrichment-core-manifest-wire).
- `tests/unit/test_enriched_snapshot_manifest_wire.py` (10,987 B,
  SHA-256 `f220223287d596b13000cfee8108ace44516c93750b02c929b67edbd5ec2eb34`,
  new; lane enrichment-core-manifest-wire): the exact structural
  variant and role admission for the enriched core, the shared dense
  descriptor, raw parity and the bounded structural refusals.

Transfer: every object is byte-identical to its indexed donor report
blob (verified by the receiving-transfer checker); donor-only orders,
reports and preparation ancestry stay local and do not enter the
canonical PR history (the implementation is a plain child of the
transcript). No merge was performed; strategy owns development
disposition and any merge, which remains strategic after the complete
011 scope passes exact review and applicable gates.

## Acceptance evidence

1. All exact donor reports, preparation ancestry, canonical preimages
   and selected source/test blobs were reconciled; the observed
   composition topology and every final blob were transferred exactly.
   - `check-011-receiving-transfer.py` (exact command in
     Verification) exits 0: transcript is the sole child of base
     `a2e2974`, implementation the sole child of the transcript; the
     transcript diff is exactly the four records with byte-equal
     content; the implementation diff is exactly the fourteen indexed
     objects; the canonical preimage and each donor report blob equal
     the index; SHA-256 and byte counts of the transferred data are
     exact.
   - The donor-side preimage chain verified by the bounded donor
     inspection: each donor report is the sole child of its
     implementation, each implementation the sole child of its
     effective base, each donor preimage present at its effective
     base (or ABSENT), the dual preparation merge
     `4eda0f51a0bdc93e788cf4c69f53fff7d66d` with first parent
     `74cb0654bafe38bac7b7a20e805f2a594f117df2`, second parent
     `19e6e6e7832e94667af8a148ebfe5f5a1fbc5a72` and clean tree
     `e7c61cb97e2647d876106e41ea24127758b3f57d`, and every donor
     resolution and receipt record byte- and SHA-256-equal to the
     index.
2. The fixed enriched GPU plan rebuilds against the actual owner and
   the synthetic borrowed unstarted launch (gpu_plan group, 5 cases
   on the exact canonical objects, 31.87 s): the composed plan shows
   exact row and text parity with the fresh owned source plan, the
   execution field bound to the existing intended GPU launch
   provenance with every other dependency unchanged, the exact GPU
   policy and execution identity, a deterministic repetition and an
   intact borrowed launch; the wire cap refusal fires before any
   count, the raw family formula, a foreign space and a foreign
   enriched policy refuse the plan, and the borrowed prediction
   establishes no actual encode or dispatch (zero encoder dispatch,
   journal and batch writes; only isolated native token counts). The
   legacy raw GPU plan focus suite passes unchanged in the same
   group.
3. The existing-COMPLETE path reuses the authoritative owner checks
   without creating or changing a durable journal (owner_partition
   group, 38 cases on the exact canonical objects, 38.15 s): the
   missing-journal refusal case initializes nothing, the
   running-locator refusal case fires before repair, the
   current-authority refusal cases cover every state other than a
   verified COMPLETE, and the verified-entry case spawns no worker
   and publishes nothing. The ordinary authorized repair and the
   frozen owner/section/resume/stored-row composition suites pass
   unchanged in the same group. The dual partition uses the offline
   owner path and binds the same exact authorized original-backed
   rows to dense vectors and lexical input with per-document scope,
   original citation evidence and exact stored position; the reversed
   stored position, replaced owner, altered subset and owner
   declaration mismatch cases refuse. The bounded cases do not claim
   a read-only catalog from the offline route.
4. Exact structural variant and role admission in the enriched core
   manifest and dense partition verified (wire_projection group,
   108 cases on the exact canonical objects, 19.33 s): the distinct
   enriched core kind, the shared normalized FP32 dense descriptor,
   the dense bound partition positional projection with no store
   lookup and the bounded structural refusals all pass on indexed
   fixtures, while the raw manifest, row, lexical and dense focus
   suites pass unchanged. A structural core proves no durable
   membership or publication authority (no file opened, no data
   staged, no runtime qualification, no current snapshot admitted).
5. The full ordered Product collection reproduces exactly from the
   exact receiving commit, with only the indexed case additions:
   - Unit A 1,658 (SHA-256
     `e89d7626908efb4d023b672eca84531517bc58ab9778125a77740e89a50194bd`),
     Unit B 2,061 (SHA-256
     `56cd3fd02e358550e5b7c8994a0c18057ce61c08cf621e875a7f618188dc1f67`),
     integration 1,242 (SHA-256
     `20a64dc4e1888b2fd4273f49cc4a0fe99e2b6c2003437ea3aa94112b7a2ca165`)
     — byte-identical to the exact receiving index digests.
   - The base `a2e2974` collection (1,611 / 2,061 / 1,229, digests
     `9eab71b7f0f7a4cce8fce5d6d0d6d1bd74005b4cfa4c344765766eb2249904e5`,
     `56cd3fd02e358550e5b7c8994a0c18057ce61c08cf621e875a7f618188dc1f67`,
     `b30cf45e08ac2040f0e834b5176d9d96aa5d2fdd5232cfd5def86060565ea2d3`)
     is an order-preserving subsequence of each implementation
     collection: removing exactly the index's 47 `added_unit_a` nodes
     (25 in `tests/unit/test_enriched_snapshot_manifest_wire.py`, 22 in
     `tests/unit/test_enriched_dense_bound_partition.py`) leaves the
     base Unit A list byte-identical, removing exactly the index's 13
     `added_integration` nodes (5 in
     `test_enriched_existing_complete_row_owner.py`, 5 in
     `test_owned_enriched_dual_partition_composition.py`, 3 in
     `test_enriched_gpu_embedding_plan_composition.py`) leaves the
     base integration list byte-identical, and Unit B is
     byte-identical (same inventory SHA-256 at base and
     implementation).
6. One exact transcript, one implementation and one report-only child
   were committed and published to the existing branch and PR once
   (a single branch push carrying all three commits). Remote
   publication is verified before this response: the remote branch
   head and PR 13 `headRefOid` equal the report commit, the remote
   report bytes equal the local bytes, the report commit changes only
   the report path with the implementation head as sole parent
   (re-verified with the transfer checker `--report` mode and
   `oap.py verify-report`); the separate post-publication receipt
   records the post-push checks.

## Verification

Exact commands and results (implementation head
`57cb9f07e01a9d3f0b5533ca424e6025410b2bb8`, transcript
`a0af4cf38b9139b61dfe38205fc0173a146f307c`, base
`a2e297409809b815c4e62f2e9d9e918202750085`):
- `python3 -B
  audit/contextualization-order-preparation/check-011-receiving-transfer.py
  workorders/011-d-bound-index-components-index.json
  a0af4cf38b9139b61dfe38205fc0173a146f307c
  57cb9f07e01a9d3f0b5533ca424e6025410b2bb8` (strategic home):
  exit 0 with the full JSON result (topology, transcript bytes,
  canonical preimages, donor blobs, transferred byte counts,
  inventories).
- `SLAIF_NATIVE_TEST_ROOT=/home/janezp/.local/share/uv/python/cpython-3.12.15-linux-x86_64-gnu
  SLAIF_NATIVE_TEST_PYTHON=python3.12
  SLAIF_NATIVE_TEST_PACKAGES=/home/janezp/.oap-dev/native-test-backend-20261111/packages
  SLAIF_GPU_TEST_ROOT=/home/janezp/.oap-dev/gpu-test-runtime-20261221
  SLAIF_GPU_TEST_PACKAGES=/tmp/raggedized-root-gpu-fixture-c0e14e2c/packages
  TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=1
  bash
  audit/contextualization-order-preparation/check-011-grouped-receiving-proof.sh
  workorders/011-d-bound-index-components-index.json
  57cb9f07e01a9d3f0b5533ca424e6025410b2bb8` (strategic home):
  exit 0 — fresh resource box per group on private archives of the
  implementation head under `/dev/shm`: `5 passed in 31.87s`
  (gpu_plan), `38 passed in 38.15s` (owner_partition), `108 passed in
  19.33s` (wire_projection); 151 focused cases total, scoped Ruff
  `All checks passed!` on the fourteen transferred paths in every
  group, node inventories byte-equal to the index, and
  `git diff --check base..implementation` clean.
- Base order-preservation collection (the same collector on the
  private archive of `a2e2974`, distinct scratch root): 1,611 /
  2,061 / 1,229 with the exact subsequence/additions result recorded
  in Acceptance evidence 5.
- OAP scaffold: `python3 -m unittest discover -s tests/oap` -> "Ran
  92 tests ... OK"; `python3 oap/bin/check_state.py --repo-root .`
  -> state ACTIVE, active `011-d`, report None,
  `activation_matches_current_governance true`, manifest
  `27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc`.
- Mock/live distinction: the only real execution is the bounded
  native tokenizer work (isolated token counts) on the cached
  synthetic fixture; the GPU launch prediction is the repository's
  synthetic borrowed unstarted prediction on null-pinned fake device
  nodes, and no GPU worker is started. Every other fixture is
  synthetic and offline. No model execution, no encoder dispatch, no
  actual GPU use, no snapshot or publication, no production CLI, no
  real data or service changes; representative baseline NOT_RUN. No
  skipped, pending, missing or blocked case in the focused groups.
- Hosted CI: this report cannot certify its future push/checks. The
  separate post-publication receipt and the strategic review record
  the terminal outcome on the exact immutable report head, with CI
  attributed to that exact commit.

## Documentation impact

- The received module docstrings document the authority boundary:
  the GPU plan module declares fresh source-bound GPU execution and
  still starts no GPU worker; the existing-COMPLETE route is read-only
  and refuses every non-COMPLETE state before repair, append,
  annotation transport or output publication; the stored-row binding
  consumes the actual original-backed ingestion store and the live
  owner gate is the only annotation authority; the dual partition
  binds one admitted partition to its actual stored rows and live
  authorized offline owner evidence; the enriched core codec admits
  the distinct enriched kind through the shared descriptor and
  compatibility machinery and concedes no durable membership or
  publication authority.
- No CLI, codec, receipt or operator documentation changed; no
  implemented command, measured performance, license clearance or
  readiness is claimed.

## DHA and boundaries

- Order Decision: NONE; no ordered append was made. No consequential
  candidate requiring adjudication was observed in scope.
- Preserved resources: installed services and artifacts, existing
  client settings, sibling worktrees (all five donor worktrees remain
  untouched; donor-only orders, reports and preparation ancestry stay
  local), real data, the original readers and private configuration
  are untouched; no protected change, tag, deploy, release or
  auto-merge.
- No merge performed; PR 13 remains OPEN for strategic disposition.
  Development merge remains strategic after the complete 011 scope
  has passed exact review and applicable gates.

## Limitations and remaining work

- This order ends at exact offline plan binding, read-side owner
  evidence and structural projection: actual GPU batch production
  and corpus orchestration, durable source membership, enriched
  catalog/directory admission, publication and matched evaluation
  remain dependent scopes (order non-goals). No actual model,
  physical GPU use, protected service change or representative
  result attaches to this slice.
- Representative measurement NOT_RUN; installed runtime UNPROVEN;
  baseline NOT_RUN.
- Hosted CI on the exact report head is pending at publication and
  is certified separately (post-publication receipt / strategic
  review).
