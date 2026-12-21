# OAP Coding Report — 010-f

Identifier: 010-f
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 12
Branch: oap/010-contextualization-jobs
Base branch: main
Round base commit: 313295f9bd04610b214e86ec4baeff2067878bc1
Transcript commit: bed0ede4760995c9244347f1715e6728cbc32b52
Implementation head SHA: efc07172207eb0bcaf158f40b078225fac7b77a8
Report publication commit: SELF

## Work and scope

Order 010-f (FINAL, AMEND_EXISTING_PR) on the exact verified 010-e report
head `313295f9bd04610b214e86ec4baeff2067878bc1` (order base commit; PR 12,
head branch `oap/010-contextualization-jobs`, base `main` at
`bc927a5f65cb78946fc1a5be8754683d7db4fa98`; GitHub reconciled before any
mutation: PR 12 OPEN, not draft, autoMergeRequest null, MERGE state CLEAN,
headRefOid identical to the local branch at that exact head, exactly one
open PR with an `oap/010-*` head). The declared order hashes verify against
the tree: Architecture SHA-256
4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a (equals
`ARCHITECTURE.md` and the governance manifest binding) and Governance
SHA-256 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc
(equals `oap/governance/MANIFEST.json` as confirmed by
`check_state.py`). Expected active `010-e` matched the committed
`oap/active` at round start; the sole control wrapper had already consumed
the exact control for 010-f (strategy
`.oap-state/control-consumed-010-f.json`, `CONSUMED_BEFORE_WAKE`,
2026-12-21T14:31:31Z), so this round executed the activated order without
replaying control, without re-reading `control.fifo`, and without starting
any waiter or reader.

The order receives the four reviewed donor lanes — independently qualified
section navigation, adaptive section request and support, whole-parent
owned publication and reuse, and bounded direct rendered-budget
admission — into canonical PR 12 as one exact content transfer with no
donor ancestry. Whole 010 remains PARTIAL; baseline NOT_RUN; DHA NONE.

Transcript `bed0ede4760995c9244347f1715e6728cbc32b52` (sole parent
`313295f9`), exactly 4 paths, all byte-verified against the strategy
sources before commit:
- `oap/orders/010-f-contextualization-receiving.md` (exact FINAL order
  bytes, 6,094 B, SHA-256
  b7dce07e5c8191a0dc885835b28b4bdd300256bf2e2c4f0dd50ac4027cc200f8,
  byte-identical to the strategy workorders source by `cmp`);
- `oap/active` = `010-f` + LF (6 B, exact);
- `oap/reviews/010-f-prior-resolution.json` (1,763 B, SHA-256
  3c90bcf12a09e92738a8b289b49d2a09fdd867740f9e0b454804cd0f7c7d82eb,
  byte-identical copy of the strategy workorders record carrying decision
  `ACCEPTED_QUALIFIED_DISPATCH_ARTIFACT_RECEIVING_CONTINUE_SAME_010` for
  010-e at head `313295f9`, hosted run 50807966769, 78 steps, baseline
  NOT_RUN, whole 010 PARTIAL, DHA NONE);
- `oap/reviews/010-f-contextualization-receiving-index.json` (7,841 B,
  SHA-256 a5c74e4fe78579ad6447ffc3759d035fc5b1c0f0eb3d7cde2db8da1c464a2072,
  byte-identical copy of the strategy workorders index binding the four
  donors, the nine objects, the exact preview, the check scripts, the
  direct resolution and the node inventories).

Implementation `efc07172207eb0bcaf158f40b078225fac7b77a8` (sole parent
`bed0ede4`), exactly the nine allowed product paths, transferred
byte-for-byte in one child of the exact 010-f transcript from the exact
reviewed donors bound by the index — no merge, no cherry-pick, no donor
ancestry (verified `git merge-base --is-ancestor`: neither donor
implementation nor donor report of any of the four lanes is an ancestor of
the implementation head; the full base→implementation name-only diff is
exactly the 4 transcript + 9 product paths). Every received blob was
checked in three ways: extracted `git cat-file blob <blob>` bytes equal the
indexed SHA-256 and byte count, the staged Git object ID equals the
indexed blob ID, and the same path at each indexed donor report commit
resolves to the identical blob.

Received objects (path | Git blob | SHA-256 | bytes | donor lane):
- `src/slaif_raggedized_helper/context_navigation.py` |
  b2423626cca4b66df6122c86eea8d77910ae2071 |
  f46b09f1a082067908eb0543583bfca5c078fc9bd1d00e5f7cbe1d35398c1634 | 24,570 |
  section navigation;
- `tests/integration/test_contextualization_section_navigation.py` |
  608d62b9199e17f656a828a960cfbc54dcacade7 |
  2587128570aa54115ad1956535e7f18cc2de665e67c41e22804c30fd055f9308 | 32,852 |
  section navigation;
- `src/slaif_raggedized_helper/context_generation.py` |
  99e409c9b88580038187d26b814a118bb2a6949c |
  294d31c373b01e24e795a9e89baa74ef87e67736c81ecead79a60f3b413b8953 | 39,944 |
  section request and support;
- `src/slaif_raggedized_helper/context_validation.py` |
  d290459bd55faca5ac628edf316cb1cbae8171f8 |
  520c3e1aef966503da14b9b911c7385483da7ee0522d641d3517a8951e6d55f8 | 25,914 |
  section request and support;
- `tests/integration/test_contextualization_section_request.py` |
  584f8a1c8d435d8e1b2a6ed89b0991d0db6760d6 |
  6c73051f017639ceb85712fbe9a16fc4f2196b35d182633b9e3a83d0e63b16c3 | 40,130 |
  section request and support;
- `src/slaif_raggedized_helper/context_worker.py` |
  4db7cee149c218f4e97bc2c2ec94d340c86b1caa |
  06d6161fe3cbc8184ec940adc4d7b385c5eba812a3621e5d5eb92fc2ee65a976 | 47,811 |
  owned publication and reuse;
- `tests/integration/test_contextualization_owned_reuse.py` |
  c68f77916fce64ff9cf89b87db2b5159b8194671 |
  2fdc36921bb0c8cc66b8efb8116d0803d7352d8a770c0a215978edc08d2e5b61 | 47,398 |
  owned publication and reuse;
- `src/slaif_raggedized_helper/model_clients/direct.py` |
  3c379dec0520b8cbe21fefc4395860848b66795f |
  008e3bc5566427c2421c90086cd3dc92a4713aaca32ca0eacd8365c6ae365ef2 | 49,645 |
  bounded direct rendered-budget;
- `tests/integration/test_direct_rendered_budget_witness.py` |
  bc43742dd1e84e83b0181bdcbc3ebf5677fb8a0a |
  f059f48f46739ef6b05567bdfb486f041b73593e28bdfb74a1c8fd9504e3a40e | 36,049 |
  bounded direct rendered-budget.

Donor graphs (all four verified: each report commit changes exactly its
one parallel report file and its sole parent is the donor implementation;
each implementation changes its own local parallel order file plus its
product files; recorded parents match):
- section navigation: implementation `1ddf19eba3571194e5170dac7992281bf8d4485a`
  (parent `4fa42f9aac2bfbb2a5c1bdd396e4a416c945e4de`), report
  `b751e7a2780a78513ed9da064dfb01724e6ffd6f` (record SHA-256
  664be2c3dc0646ee2a7ba11122ab838cbb93aa5e5df9e77d1e906aec47ac34cd);
- section request and support: implementation
  `b5d84eeb28e4c42b9ad5b64b883371ba402ce00f` (parent `b751e7a2780a78513ed9da064dfb01724e6ffd6f`),
  report `efd2fe9c499cdc435c13207ad156db55b62de8d8` (record SHA-256
  f4fd3c30e89b4649e405ddd1d41878439d7ce5d5858a5b36e74acf524bda741e);
- owned publication and reuse: implementation
  `5c306e617c3219d180580d1bff9ed445b256148a` (parent `d8a46235bf2c521611a9c8a4cb049746c2ee0884`),
  report `98e85013e41c9aacf5eb69a2503e10150f207772` (record SHA-256
  4e370f1cbf8860690d4fa2ff4091026a1d0e4c89423b933fa6d1757b240ea4bd);
- bounded direct rendered-budget: implementation
  `e67587c16bf42b0609d490c1c7eae83235606568` (parent
  `a882463312757ad2af7d040f25a58661199bef1e`, the 010-d report head,
  already in the canonical PR 12 base history and therefore not donor
  ancestry), report `61928642cbce461d95877bc631d79d2ec1d530dc` (record
  SHA-256 a6ce96b7c7933d52747189cfa18cf0f977f7b1a73b43d4611fc44223ce1c2a2e).

Preimages at base `313295f9`: five paths ABSENT (verified `git ls-tree`
empty for each), four paths at the exact indexed preimage blobs
(`e9d75271…`, `7adbebb8…`, `7e002ba1…`, `81129748…`). No other path
touched; no order/active byte change beyond the transcript, no
next-order authoring, no model/profile change, no merge.

## Acceptance evidence

Criterion 1 (candidate graphs, indexed objects and preimages, committed
blobs, report-only child): all four donor implementation/report-only
graphs were verified before transfer (structure and sole-parent edges
above). Every indexed object and preimage was verified against the
strategy index (extraction bytes = indexed SHA-256 and byte count; staged
Git object ID = indexed blob ID; donor report tree blob = same ID). After
committing the transfer, the strategy transfer verifier
`python3 -B audit/contextualization-order-preparation/check-010-f-transfer.py
bed0ede4760995c9244347f1715e6728cbc32b52
efc07172207eb0bcaf158f40b078225fac7b77a8` exits 0 (script SHA-256
4f3b1ae0ed6fdef858b73ef5c7ab03783db36df3685cd4e46979ed991ddf6d40):
transcript sole parent is the exact base; implementation sole parent is
the transcript; transcript changes exactly the 4 record paths with the
exact strategic bytes; implementation changes exactly the 9 indexed paths
with the exact Git blobs, byte counts and SHA-256, preimages exact at the
base; every transferred blob matches the indexed donor report tree bytes.
The final report-only child (this report) was re-verified with
`--report` after publication (sole parent the implementation, single
report path, identity lines binding this implementation).

Criterion 2 (exact boxed focus and scoped Ruff on the committed tree):
`bash audit/contextualization-order-preparation/check-010-f-committed-proof.sh
efc07172207eb0bcaf158f40b078225fac7b77a8` (script SHA-256
8d7f144b84c2174486fdde116498b1a35a3c6c3be6f630138babe9b6ecce25a0) exits 0
under the canonical locked repository `.venv` interpreter, one thread
(`OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1`, Ruff pinned to the first
affinity core), per test process wall 120 s, CPU 60 s and address space
1 GiB (`timeout -k 5 120` + `prlimit --cpu=60 --as=1073741824`), private
0700 `/dev/shm` scratch, `PYTHONDONTWRITEBYTECODE=1`: the ordered combined
focus over the 13 bound test files reports **224 passed in 66.69 s**
(equal to the index `focus_count` 224 and reproducing the exact preview
record, 224 passed in 66.62 s, log SHA-256
e19d2278b2c8e04e0a7169b6e23bc6c622ea28456e999a97910d7d9327bb29aa, 693 B,
hash-verified). The scoped Ruff over the nine receiving paths reports
`All checks passed!` (exit 0). The focused assertions cover genuine
same-document reference selection, same section-view and distinct
generation identities, refusal of unsupported original support, retained
owned publication and typed fresh no-call reuse, and the exact rendered
prompt and output reserve; the bounded direct witness measures synthetic
declared units (18 exact direct budget witnesses in the bound lane
resolution, decision
`QUALIFY_EXACT_DIRECT_RENDERED_BUDGET_SOFTWARE_FOR_RECEIVING`, SHA-256
8d576e6628fb187f48dafab500a2ad0473d841e1f28b24559081ec0004e5c364, 1,701 B,
hash-verified, with its bound checkpoint/interruption/preview evidence
records).

Criterion 3 (ordered collections, exact node digests): on the
implementation head the script's locked collection (CI unit partition cut
of `ci_unit_partition.py`, pytest `--collect-only -q`, ordered node
lines) reproduces the index `node_inventories` exactly — group A 1,526
nodes SHA-256 ad50e0e080a8694af2ed58b76c33f6f0666ad312fd47dbecb69b56db4050def1;
group B 2,061 nodes SHA-256
56cd3fd02e358550e5b7c8994a0c18057ce61c08cf621e875a7f618188dc1f67;
integration 1,100 nodes SHA-256
a4ac258729e4f840a2904699e5ff2c3b7011c6608a18e929671650d9380a8154. The
integration delta is exactly the four new test files' 6 + 8 + 11 + 18 = 43
nodes (1,057 + 43 = 1,100); no unit nodes were added (A and B digests
unchanged from the 010-e head), matching the index `node_additions` and
`prior_node_order_preserved`. Native collection-only placeholder paths
(empty private roots) do not count as executed fixtures.

Criterion 4 (one implementation, immutable report-only child, observed
hosted state): this round publishes exactly the transcript commit, the
one exact implementation commit and this report-only sole child on the
existing branch, in one fast-forward push each (no force-push, no
amend). Remote publication verified after the implementation push
(`git ls-remote origin refs/heads/oap/010-contextualization-jobs` =
`efc07172207eb0bcaf158f40b078225fac7b77a8`) and, after this report's push,
by the report verifier plus the transfer verifier's `--report` mode
(remote PR 12 head equals this report commit, remote report bytes equal
the local bytes, the report commit changes only this report path, its
sole parent is the implementation head). Observed hosted state, recorded
without awaiting an implementation-only run and with the commit verified
before attributing any run: new run 50827006688 is `in_progress` at
implementation head `efc07172207eb0bcaf158f40b078225fac7b77a8` (created
2026-12-21T14:52:22Z, job rollup not yet terminal at observation; PR
merge state UNSTABLE at that observation). The required terminal hosted
proof runs on this report head and must show all five jobs and steps
(OAP tests 3.12/3.13/3.14, Product tests 3.12/3.14), both exact expected
Product inventories (1,526 + 2,061 units and 1,100 integrations per
Product job) and no skipped work; that run is not certified by this
report. Observed prior state (reported as observed, not as this round's
gate): 010-e report head `313295f9` run 50807966769 completed/success
with all five jobs and all 78 steps at the prior inventories (1,526 +
2,061 units, 1,057 integrations per Product job); the 010-e
implementation-only run 50806475772 was cancelled as superseded (the same
pattern applies to any implementation-only run for this round).

## Verification

Local (implementation head, canonical locked environment, all
synthetic/offline):
- the exact boxed committed proof above (13-file ordered focus: 224
  passed in 66.69 s, exit 0, no skips; scoped Ruff: All checks passed!,
  exit 0; ordered inventories 1,526 / 2,061 / 1,100 with the exact index
  digests), from the strategic workspace exactly as ordered:
  `bash audit/contextualization-order-preparation/check-010-f-committed-proof.sh
  efc07172207eb0bcaf158f40b078225fac7b77a8`;
- the exact transfer verifier (script bound by the index) exit 0 with the
  transcript + implementation, and again with `--report` after
  publication;
- the exact preview records were hash-verified against the index before
  use: proof log (SHA-256 e19d2278b2c8e04e0a7169b6e23bc6c622ea28456e999a97910d7d9327bb29aa,
  693 B), corrected inventories record (SHA-256
  ac435805c47f57038c09d5f1883f80941513b2043a2e6062ee07b74c743ffb10, 1,191
  B) and direct lane resolution (SHA-256
  8d576e6628fb187f48dafab500a2ad0473d841e1f28b24559081ec0004e5c364, 1,701
  B); all four donor lane receipt records also match their indexed
  digests;
- `python3 oap/bin/check_state.py --repo-root .` → exit 0 (ACTIVE 010-f,
  exact order present, activation matches current governance, governance
  manifest 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc,
  matching the order's declared Governance SHA256);
- the optional OAP scaffold suite (`python3 -m unittest discover -s
  tests/oap`) was started in the background during this round and was
  still running at report observation; its complete success is required
  by the hosted checks on this report head, and no local claim is made
  for it here;
- after the report push, remote publication is verified with the report
  verifier (`oap/bin/oap.py verify-report`, identifier 010-f) plus the
  strategy transfer verifier's `--report` mode, per the exact steps in
  criterion 4. This check records `ci: NOT CERTIFIED BY THIS CHECK`.

Mock/live distinction: every test uses owned synthetic originals and
fixtures — synthetic declared unit counts (not installed tokenizer or
capacity measurements), owned private 0700 journal/reopened-store files
with real lease operations, fixed in-memory registries and a synthetic
rendered prompt/output reserve against an explicitly configured declared
policy. The bounded direct witness is software admission for a declared
policy only; installed tokenizer/capacity, visual/gateway rendered
limits, cold/warm prefix measurements, operator composition and
representative quality remain separate evidence. No live model, real
corpus, product service, GPU, key or download was used. The broad
product suite bodies are outside this order and run in the prescribed
hosted CI; the observed new hosted run is not terminal at publication.

## Documentation impact

Exact object provenance, the boxed scoped tests and the remaining gates
are recorded in this immutable report. No product documentation changes:
this round is an exact byte-for-byte content transfer of already reviewed
objects, and the received components (specific structurally authorized
source evidence for section navigation and request/support, the
whole-parent worker's recovered/reused accepted locator, and the
direct-bucket software admission for a declared policy) do not alter
existing documented behavior. The durable section job-plan and dispatch
remain separate scopes, as do hardware measurement and representative
quality (order non-goals).

## DHA and boundaries

Order DHA: NONE; no ordered append; no register entry touched. No
consequential candidate is reported by this round.

Preserved resources: sibling 010 parallel branches/worktrees and their
receipts, `derived/`, `policy/`, `store/`, `.oap-state/`, private config,
the GitHub workflow, all local job limits, the original control and
response readers, and every unrelated file (the 010-a through 010-e
implementation commits and immutable reports are retained unchanged in
the PR history). No merge performed, no auto-merge enabled, no
tag/deploy, no next-order authoring, no model/profile/provider change, no
live inference, no second waiter or reader, no control replay, and no
FIFO payload traffic beyond the single authorized response protocol.

## Limitations and remaining work

- The exact report-head hosted checks (new run 50827006688 observed
  in_progress at the implementation head at publication, not terminal)
  are not certified by this report; this report certifies no future push
  or checks. The mandatory hosted qualification on this exact report head
  (five jobs/steps, 1,526 + 2,061 units and 1,100 integrations per
  Product, no skipped work) is recorded by the separate
  post-publication receipt and strategic review.
- This transfer proves the received scoped components on the canonical
  exact source only. The bounded direct witness is software admission
  for an explicitly configured declared policy: installed
  tokenizer/capacity, visual/gateway rendered limits, cold/warm prefix
  measurements, operator composition, the durable section job-plan and
  dispatch, and representative quality qualify separately (order
  non-goals).
- 010 scope remains partial overall; the representative baseline is
  NOT_RUN. No enrichment-quality, profile-support, cache-efficiency,
  readiness or release claim is made; all evidence is synthetic/offline.
  Development acceptance remains strategic.
