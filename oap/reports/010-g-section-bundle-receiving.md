# OAP Coding Report — 010-g

Identifier: 010-g
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 12
Branch: oap/010-contextualization-jobs
Base branch: main
Round base commit: cb01904245126c14a818ac7204795cea6724e88c
Transcript commit: bea3af9efc429bad5f2786485a4d8c0b9fa62b9b
Implementation head SHA: 55e91951c65b57e8a08294a23c50fab31d37f608
Report publication commit: SELF

## Work and scope

Order 010-g (FINAL, AMEND_EXISTING_PR) on the exact verified 010-f report
head `cb01904245126c14a818ac7204795cea6724e88c` (order base commit; PR 12,
head branch `oap/010-contextualization-jobs`, base `main` at
`bc927a5f65cb78946fc1a5be8754683d7db4fa98`; GitHub reconciled before any
mutation at 2026-12-21T15:44Z: PR 12 OPEN, not draft, autoMergeRequest
null, MERGEABLE, headRefOid identical to the local branch at that exact
head, exactly one open PR with an `oap/010-*` head). The declared order
hashes verify against the tree: Architecture SHA-256
4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a (equals
`ARCHITECTURE.md`) and Governance SHA-256
27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc (equals
`oap/governance/MANIFEST.json` as confirmed by `check_state.py`).
Expected active `010-f` matched the committed `oap/active` at round
start; the sole control wrapper had already consumed the exact control
for 010-g (strategy `.oap-state/control-consumed-010-g.json`,
`CONSUMED_BEFORE_WAKE`, 2026-12-21T15:43:12Z), so this round executed the
activated order without re-reading `control.fifo`, without replaying
control, and without starting any waiter or reader.

The order receives the four reviewed donor lanes — independently
qualified v3 section job plan, section owned worker, verified one-target
existing bundle input, and bounded whole-parent resume — into canonical
PR 12 as one exact content transfer with no donor ancestry. Whole 010
remains PARTIAL; baseline NOT_RUN; DHA NONE.

Transcript `bea3af9efc429bad5f2786485a4d8c0b9fa62b9b` (sole parent
`cb01904245126c14a818ac7204795cea6724e88c`), exactly 4 paths, all
byte-verified against the strategy sources before commit:
- `oap/orders/010-g-section-bundle-receiving.md` (exact FINAL order
  bytes, 5,817 B, SHA-256
  f4f46fc222d4b6ffc5dd2eb57c43a85ced6adfefffaa7a0c4311439edcb5d5c0,
  byte-identical to the strategy workorders source by `cmp`);
- `oap/active` = `010-g` + LF (6 B, exact);
- `oap/reviews/010-g-prior-resolution.json` (1,789 B, SHA-256
  000ebabbecbd017a805393ac8719bc28f72224be792416350995d02163bf0783,
  matching the order's declared digest; byte-exact copy of the strategy
  workorders record carrying decision
  `ACCEPTED_QUALIFIED_CONTEXTUALIZATION_RECEIVING_CONTINUE_SAME_010` for
  010-f at head `cb019042`, hosted run 50829470536 attempt 1, all five
  jobs and 78 ordered steps, whole 010 PARTIAL, baseline NOT_RUN, DHA
  NONE);
- `oap/reviews/010-g-section-bundle-receiving-index.json` (8,064 B,
  SHA-256 e255dab71b306f604b9f78450304ab50a785707157e6b123e89f2d992f66bca3,
  matching the order's declared digest; byte-exact copy of the strategy
  workorders index binding the four donors, the nine objects, the exact
  preview, the check scripts and the node inventories).

Implementation `55e91951c65b57e8a08294a23c50fab31d37f608` (sole parent
`bea3af9efc429bad5f2786485a4d8c0b9fa62b9b`), exactly the nine allowed
product paths, transferred byte-for-byte in one child of the exact 010-g
transcript from the exact reviewed donors bound by the index — no merge,
no cherry-pick, no donor ancestry (verified `git merge-base
--is-ancestor`: neither donor implementation nor donor report of any of
the four lanes is an ancestor of the implementation head; the full
base→implementation name-only diff is exactly the nine product paths and
base→transcript exactly the four transcript paths). Every received blob
was checked in three ways: extracted `git cat-file blob <blob>` bytes
equal the indexed SHA-256 and byte count, the staged Git object ID equals
the indexed blob ID, and the same path at each indexed donor report
commit resolves to the identical blob.

Received objects (path | Git blob | SHA-256 | bytes | donor lane):
- `src/slaif_raggedized_helper/context_job_plan.py` |
  84d95c2aa166e33bb9126b9d2f3dbd7951a6a53a |
  6367bae1b9c6ac46553bd3a3e7affc627c7fa9328d987cc05e5f0df25e27b54d | 18,803 |
  v3 section job plan;
- `src/slaif_raggedized_helper/jobs.py` |
  6dc59fb4785c927e8153e35101090f2b8a1e4c4d |
  b0fc44e7896e6d2646b2c36fcd3f2cf27f8566cbfac22ec1c5464ac709f39fe2 | 54,326 |
  v3 section job plan;
- `tests/integration/test_contextualization_section_job_plan.py` |
  8d13fc89c67db332a59b26051f9b10e5746aa1e9 |
  b30a33160db4e55cc50de5a7e7111e7f4e29883d2fb86ce8a146eff89db04e49 | 24,050 |
  v3 section job plan;
- `src/slaif_raggedized_helper/context_worker.py` |
  03acc3e16a53369082cd3690d6e0f48680b33b2f |
  f347e355420f9b06ee8973c6b7b2186d909b795b6ff818653a3a13810a358524 | 51,879 |
  section owned worker;
- `tests/integration/test_contextualization_section_owned_worker.py` |
  9008e22955dadc2c8b46344c7f36954c2c4dab66 |
  be453714bf1002e41d2e5857da335696f4c7d0ecce8dfc2770e8135510742efa | 30,884 |
  section owned worker;
- `src/slaif_raggedized_helper/context_bundle_inputs.py` |
  e3895bda4c41b428a96d0d9b4b6271932f0cafcf |
  2e315fd4b66497d773d1fdb58a8a72c3673587d77f1493cf6841635e922eace4 | 7,675 |
  verified one-target bundle input;
- `tests/integration/test_contextualization_bundle_inputs.py` |
  89ecaa183cb564c5582be0dc666e3b0925760fd4 |
  9c3e54188c4f7f0b76edde7984a2264d7d1775c199f9e6c1aade1a9b1651f495 | 18,433 |
  verified one-target bundle input;
- `src/slaif_raggedized_helper/context_resume.py` |
  11d108f6eae314d724d87beb48f3811afce16e7a |
  2b69377eb64c7e644226a29162729c1f2dc3289f264f18e0c6406e882559e0fb | 21,909 |
  bounded whole-parent resume;
- `tests/integration/test_contextualization_owned_resume.py` |
  a9a20c00fd28df557549a996d07950aaa13b3a91 |
  03c1addc5cf165269783dcdf7ea51b592caf3974c7937a5cf0f4a6f92688874e | 35,225 |
  bounded whole-parent resume.

Donor graphs (all four verified: each report commit changes exactly its
one parallel report file and its sole parent is the donor implementation;
each implementation changes its own local parallel order file plus its
product files; recorded parents match):
- v3 section job plan: implementation
  `7b61b51ac63b767d665048f6ccf6dbb656054681` (parent
  `913369f1dc89fbf02d7989f557fe11eca41d99f1`), report
  `1f580b52bf02b6e6dc816f899a1c7bb0fcf82cba` (record SHA-256
  cf17e767b5150556eb0755071afad24b4216d89a1a5b8698983d3ce6bca29f81,
  `oap/parallel/reports/PAR-010-SECTION-JOB-PLAN-A.json`);
- section owned worker: implementation
  `164fa4dbe5d37b8b3fffb32a44667c1167f6277d` (parent
  `89d178ba2252de684bb945f75bd208fe038f55be`), report
  `eeeddf957c6fef3cc580e6fc7d503bdc451159f8` (record SHA-256
  00199390285acb48a86ab462de4d3001cd2effe604112fa3237f8ffe64c57ff6,
  `oap/parallel/reports/PAR-010-SECTION-OWNED-WORKER-A.json`);
- verified one-target bundle input: implementation
  `7e53b55fbf551e38deaf82e8893a6ff0cd96f7c2` (parent
  `313295f9bd04610b214e86ec4baeff2067878bc1`, the 010-e report head,
  already in the canonical PR 12 base history and therefore not donor
  ancestry), report `6b38ade4a7f526e46d8f4f7f34dae45e74be9f5f` (record
  SHA-256 3f8fd9e0cf48a3e5d85a99c4234931fe5b5da5b6fca528c2b37f95bf31040bad,
  `oap/parallel/reports/PAR-010-CONTEXTUALIZE-BUNDLE-INPUT-A.json`);
- bounded whole-parent resume: implementation
  `ab1c477c9fd2db24fd8a0fda270bbffaaac51d65` (parent
  `98e85013e41c9aacf5eb69a2503e10150f207772`), report
  `64542cd068f0a65884bc40e1da0c5874eefd3e62` (record SHA-256
  6e0a8ea9b367af90aa5fd6cb71438c805ad7035788044f3293caf71ebb5d4ab7,
  `oap/parallel/reports/PAR-010-OWNED-RESUME-A.json`).

Preimages at base `cb01904245126c14a818ac7204795cea6724e88c`: six paths
ABSENT (verified `git ls-tree` empty for each), three paths at the exact
indexed preimage blobs (`context_job_plan.py`
2027aff804c0805d6d7316b9050936bf97195672, `jobs.py`
cec48734210fa81b193adbd637d7a400086f9a5d, `context_worker.py`
4db7cee149c218f4e97bc2c2ec94d340c86b1caa). No other path touched; no
order/active byte change beyond the transcript, no next-order authoring,
no model/profile change, no merge.

## Acceptance evidence

Criterion 1 (candidate graphs, indexed objects and preimages, committed
blobs, report-only child): all four donor implementation/report-only
graphs were verified before transfer (structure and sole-parent edges
above). Every indexed object and preimage was verified against the
strategy index (extraction bytes = indexed SHA-256 and byte count; staged
Git object ID = indexed blob ID; donor report tree blob = same ID). After
committing the transfer, the strategy transfer verifier
`python3 -B audit/contextualization-order-preparation/check-010-g-transfer.py
bea3af9efc429bad5f2786485a4d8c0b9fa62b9b
55e91951c65b57e8a08294a23c50fab31d37f608` exits 0 (script SHA-256
ef0944f37b9b490b5c9afd6f8eae41c9223fec59ec82e1b6ade80ee86b68b95e, 3,687 B,
matching the index `check_scripts` binding): transcript sole parent is
the exact base; implementation sole parent is the transcript; transcript
changes exactly the 4 record paths with the exact strategic bytes;
implementation changes exactly the 9 indexed paths with the exact Git
blobs, byte counts and SHA-256, preimages exact at the base; every
transferred blob matches the indexed donor report tree bytes. The final
report-only child (this report) is verified with `--report
<full report commit>` after publication (sole parent the implementation,
single report path, identity lines binding this implementation).

Criterion 2 (exact boxed focus and scoped Ruff on the committed tree):
`bash audit/contextualization-order-preparation/check-010-g-committed-proof.sh
55e91951c65b57e8a08294a23c50fab31d37f608` (script SHA-256
93eb1898f0c1000115e8587f1c1ee0e6e31bdb66759f4915ab87eb0b5aeebe34, 3,825 B,
matching the index `check_scripts` binding) exits 0 from the strategic
workspace under the canonical locked repository `.venv` interpreter, one
thread (`OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1`, Ruff pinned to the
first affinity core), per test process wall 120 s, CPU 60 s and address
space 1 GiB (`timeout -k 5 120` + `prlimit --cpu=60 --as=1073741824`),
private 0700 `/dev/shm` scratch, `PYTHONDONTWRITEBYTECODE=1`: the ordered
combined focus over the 10 bound test files reports **89 passed in
22.37 s** (equal to the index `focus_count` 89, no skips, no failures).
The scoped Ruff over the nine receiving paths reports `All checks
passed!` (exit 0). The focused assertions exercise the ordered evidence
scope: genuine one-target v3 plan parity with journal reopen and
same-section-prefix distinct-target/distinct-job original identity, with
whole-parent plan bytes and entry preserved (existing v2 persisted state
interoperability); genuine section dispatch publication and fresh-owner
reuse including interrupted-publish repair, section plan grants no
source authority and hidden block support is refused raw-only; the exact
verified bundle input yields an admitted one-target without side
effects while wrong and malformed targets and malformed nominal DTOs are
refused before any store open, alongside changed-current-restriction,
expired-admission and mid-phase-limit refusals, unsupported media with
clean release, and peer-release-failure interruption identity; and
bounded whole-parent resume covering fresh dispatch → publish → no-call
reuse, zero-allowance fresh pending inspection, invalid budget and
changed scope/config/plan before journal, retained refusal/uncertain
results with no replay, changed current policy with no reuse and no
fallback (stale-policy refusal), outer end stopping between phases, and
a real competing owner between inspection and attempt entry with zero
resumed calls.

Criterion 3 (ordered collections, exact node digests): on the
implementation head the script's locked collection (CI unit partition cut
of `ci_unit_partition.py`, pytest `--collect-only -q`, ordered node
lines) reproduces the index `node_inventories` exactly — group A 1,526
nodes SHA-256 ad50e0e080a8694af2ed58b76c33f6f0666ad312fd47dbecb69b56db4050def1;
group B 2,061 nodes SHA-256
56cd3fd02e358550e5b7c8994a0c18057ce61c08cf621e875a7f618188dc1f67;
integration 1,128 nodes SHA-256
b7f2cffd28b02af64033029993f3ebcc318e21d9c9788ad92103b7ce388f4aa2. The
integration delta is exactly the 28 additions bound to the four
receiving integration paths (`test_contextualization_bundle_inputs.py`
8 + `test_contextualization_owned_resume.py` 10 +
`test_contextualization_section_job_plan.py` 5 +
`test_contextualization_section_owned_worker.py` 5; 1,100 + 28 = 1,128,
matching the index `node_additions`); no unit nodes were added (A and B
digests unchanged from the 010-f head). Order preservation was
independently diffed: removing the 28 new nodes from the 010-g ordered
integration list reproduces the 010-f ordered integration list (1,100
lines) byte-exactly (`cmp`). Native collection-only placeholder paths
(empty private roots) do not count as executed fixtures.

Criterion 4 (one implementation, immutable report-only child, observed
hosted state): this round publishes exactly the transcript commit, the
one exact implementation commit and this report-only sole child on the
existing branch in fast-forward pushes (no force-push, no amend). The
transcript + implementation were pushed at 2026-12-21T15:55:19Z
(`cb01904..55e9195`), `git ls-remote
origin refs/heads/oap/010-contextualization-jobs` =
`55e91951c65b57e8a08294a23c50fab31d37f608`, and PR 12 `headRefOid`
reconciled to that implementation head at 2026-12-21T15:55:43Z (OPEN,
MERGEABLE, mergeStateStatus UNSTABLE at that observation,
autoMergeRequest null). Observed hosted state, recorded without awaiting
an implementation-only run and with the commit verified before
attributing the run: run 50839631876 `in_progress` at implementation
head `55e91951c65b57e8a08294a23c50fab31d37f608` (created
2026-12-21T15:55:23Z; implementation-only, superseded once this report
head publishes — the same pattern as 010-f, where implementation-only
run 50827006688 was cancelled as superseded). After this report's push,
remote publication is verified by the report verifier plus the transfer
verifier's `--report` mode (remote PR 12 head equals this report commit,
remote report bytes equal the local bytes, the report commit changes
only this report path, its sole parent is the implementation head, and
the implementation contains the exact order and active bytes); the
authorized response is sent only after that verification. The required
terminal hosted proof runs on this report head and must show all exact
expected report-head jobs and steps, both exact expected Product
inventories (1,526 + 2,061 units and 1,128 integrations per Product job)
and no skipped work; that run is not certified by this report. Observed
prior state (reported as observed, not as this round's gate): 010-f
report head `cb019042` run 50829470536 completed/success with all five
jobs and all 78 steps at the prior inventories (1,526 + 2,061 units,
1,100 integrations per Product job).

## Verification

Local (implementation head, canonical locked environment, all
synthetic/offline):
- the exact boxed committed proof above (10-file ordered focus: 89
  passed in 22.37 s, exit 0, no skips; scoped Ruff: All checks passed!,
  exit 0; ordered inventories 1,526 / 2,061 / 1,128 with the exact index
  digests), from the strategic workspace exactly as ordered:
  `bash audit/contextualization-order-preparation/check-010-g-committed-proof.sh
  55e91951c65b57e8a08294a23c50fab31d37f608`;
- the exact transfer verifier (script bound by the index) exit 0 with
  the transcript + implementation, and again with `--report` after
  publication;
- the exact preview records were hash-verified against the index before
  use: preview proof log (SHA-256
  012b404bf0cf1d6ba547c97e26cf3b8523b57293f813d46d2b98a4baca9a4aa7, 597 B)
  and preview inventories record (SHA-256
  be82f161fa6a5861072a594982f94e3e1a1a30b24b093822aa29a3a0efcd7142, 981 B);
  all four donor lane receipt records and both indexed independent
  review records also match their indexed digests, and the prior
  resolution and index records match the order's declared digests;
- `python3 oap/bin/check_state.py --repo-root .` → exit 0 (ACTIVE 010-g,
  exact order present, activation matches current governance, governance
  manifest 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc,
  matching the order's declared Governance SHA256);
- the independent order-preservation diff described in criterion 3
  (010-f integration archive at
  `efc07172207eb0bcaf158f40b078225fac7b77a8`, same locked collection
  command and empty private roots, `cmp` byte-exact after removing the
  28 new nodes);
- after the report push, remote publication is verified with the report
  verifier (`oap/bin/oap.py respond`, which re-runs the report verifier
  against the remote before any FIFO write) plus the strategy transfer
  verifier's `--report` mode, per the exact steps in criterion 4. This
  check records `ci: NOT CERTIFIED BY THIS CHECK`.

Mock/live distinction: every test uses owned synthetic originals and
fixtures — synthetic declared unit counts (not installed tokenizer or
capacity measurements), owned private 0700 journal/reopened-store
files with real lease operations, fixed in-memory registries, a
synthetic verified bundle target and a synthetic competing owner with a
real journal/lock race. The received components prove owned software on
bounded synthetic evidence only; installed qualification, rendered cache
measurements, operator composition and representative quality remain
separate evidence. No live model, real corpus, product service, GPU, key
or download was used. The broad product suite bodies are outside this
order and run in the prescribed hosted CI; the observed hosted run is
not terminal at publication.

## Documentation impact

Exact object provenance, the boxed scoped tests and the remaining gates
are recorded in this immutable report. No product documentation changes:
this round is an exact byte-for-byte content transfer of already reviewed
objects, and the received components (the reviewed v3 section job plan
with its journal binding, the owned section worker publication/reuse
boundary, the verified one-target bundle input admission and the bounded
whole-parent resume refusals) do not alter existing documented behavior.
CLI assembly, actual installed qualification, rendered cache
measurements and representative quality remain separate (order
non-goals).

## DHA and boundaries

Order DHA: NONE; no ordered append; no register entry touched. No
consequential candidate is reported by this round.

Preserved resources: sibling 010 parallel branches/worktrees and their
receipts, `derived/`, `policy/`, `store/`, `.oap-state/`, private config,
the GitHub workflow, all local job limits, the original control and
response readers, and every unrelated file (the 010-a through 010-f
implementation commits and immutable reports are retained unchanged in
the PR history). No merge performed, no auto-merge enabled, no
tag/deploy, no next-order authoring, no model/profile/provider change, no
live inference, no second waiter or reader, no control replay, and no
FIFO payload traffic beyond the single authorized response protocol.

## Limitations and remaining work

- The exact report-head hosted checks are not certified by this report;
  this report certifies no future push or checks. The observed
  implementation-only run 50839631876 is recorded at the verified
  implementation head and is superseded by the report-head run. The
  mandatory hosted qualification on this exact report head (all exact
  expected jobs/steps, 1,526 + 2,061 units and 1,128 integrations per
  Product job, no skipped work) is recorded by the separate
  post-publication receipt and strategic review.
- This transfer proves the received scoped components on the canonical
  exact source only. Structural v3 identity, source admission, reuse and
  repair prove owned software on synthetic fixtures; installed
  tokenizer/capacity, rendered cache measurements, CLI assembly,
  operator composition and representative quality qualify separately
  (order non-goals).
- 010 scope remains partial overall; the representative baseline is
  NOT_RUN. No enrichment-quality, profile-support, cache-efficiency,
  readiness or release claim is made; all evidence is synthetic/offline.
  Development acceptance remains strategic.
