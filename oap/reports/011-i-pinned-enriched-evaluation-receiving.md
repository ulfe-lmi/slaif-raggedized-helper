# OAP Coding Report — 011-i

Identifier: 011-i
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 13
Branch: oap/011-contextual-index-evaluation
Base branch: main
Round base commit: 3fd739b75e2c37b67d099f276c52eae9ae89274f
Transcript commit: aace142510f9ca3e1478af32b273f062562f1cc3
Implementation head SHA: ce33fa8a807a839f6f0a920dbb98920026a04fce
Report publication commit: SELF

## Work and scope

Order 011-i (FINAL, PR mode AMEND_EXISTING_PR) receives the independently
verified bounded overflow producer, section witness, retained enriched
query and fixed matched raw/enriched software comparison on the existing
011 PR, over the exact round base
`3fd739b75e2c37b67d099f276c52eae9ae89274f` (the published 011-h report
head), preserving the exact raw behavior, the existing workflow, job
timeout and resource limits, and the software qualification boundary.
GitHub was reconciled before any mutation: after `git fetch origin`,
`origin/oap/011-contextual-index-evaluation` equals the round base
`3fd739b75e2c37b67d099f276c52eae9ae89274f`; `origin/main` reports
`89a62ba6ad2991803b1862270bcf09ac6dc6c1a3`, the exact 010 merge commit
declared by the 011 orders; `gh pr view 13` reports state OPEN, base
`main`, `headRefName oap/011-contextual-index-evaluation`, `headRefOid
3fd739b75e2c37b67d099f276c52eae9ae89274f`, `mergeable MERGEABLE`,
`autoMergeRequest null`. Declared order hashes verify: Architecture
SHA-256 `4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a`
equals `sha256sum` of `ARCHITECTURE.md` at the round base, and
Governance SHA-256 `27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc`
equals the `manifest_sha256` reported by
`python3 oap/bin/check_state.py --repo-root .`
(`activation_matches_current_governance: true`, state ACTIVE, active
`011-i`, report None at observation).

The sole external control wrapper had already consumed the official
control signal once at round start; it was not re-read, no signal was
replayed, and no new waiter or second reader was started; the existing
sole canonical response wrapper for this identifier remains active. At
round start the branch head equaled the 011-h report head and the
working tree carried only the activated order bytes, both byte-verified
before commit: the order bytes are byte-identical between the repository
and the strategy workorders source (SHA-256
`b60c18e631416b44981c3e6d68946d4fd121a338f9feded9861ddd6727445def`),
and the pointer bytes are `011-i` + LF. The prior resolution
`QUALIFIED_CORRECTIVE_RECEIVING_CONTINUE_SAME_011` (byte-exact
transcript copy `oap/reviews/011-i-prior-resolution.json`, SHA-256
`b0a80ccd4dd4cdcc627d1897ca59c41311bb399315de84c0c1f6746ec452c68b`)
records the 011-h report `3fd739b75e2c37b67d099f276c52eae9ae89274f`
with its fresh exact hosted acceptance (run 51001793669, attempt 1, all
required jobs) and names as the remaining concerns the live-authorized
held-enriched query, the bounded producer and section witnesses, and the
normal matched held-out software comparison assembled on one exact PR
head. This order receives exactly those.

Donor reconciliation (the ten indexed reports, implementations and
effective bases; only the indexed final objects enter canonical Git,
donor-only orders, reports and preparation ancestry stay local). Every
donor topology (report sole child of its implementation, implementation
parent equal to its effective base, donor report changing only its own
`oap/parallel/reports/` JSON) was re-verified at execution:
- lane enrichment-retained-catalog: report `8be633468dec750a92a19b2e53f9f0933fe5ba03`, implementation `c20154d537038e30bb53bf14c5b731e5bf68502f`, effective base `4362c291303825e88017225ad45ff48301e3f417`.
- lane enrichment-catalog-ranking: report `a0d63346b7bcfdda3542736b21de2ea1e4a6e7b3`, implementation `742c8003117e344caedd44fceed7f4dcbc0a79f2`, effective base `d4da8ad604030656a7c4e3d64e2a85769e08911b`.
- lane enrichment-overflow-producer: report `ff4c5b519c9a71c56fc78e13bdf47deb0ce35982`, implementation `b53e23ae3ab160bad41d408f20e21c78543b1247`, effective base `10153b4ee30ab73c9d6b087f66dc404b5438ab23`.
- lane enrichment-section-overflow-witness: report `2fe805a265a22842a44460fbb3b1bd019fb11fc6`, implementation `50229742431a89063201075ef02459480b2ea3bc`, effective base `ff4c5b519c9a71c56fc78e13bdf47deb0ce35982`.
- lane enrichment-pinned-query: report `cedf7775045f604ebafdd3592e980267deb6ec30`, implementation `7b3637c2af87c1dad9dba2e3e55ee4ebe3355546`, effective base `95ddfb71f45a6d11534468debdec08822a1c0410`.
- lane enrichment-matched-evaluation-fixture: report `e0e325f6697bea46a627bb7b34ed5597b4b9173a`, implementation `50cc120904faa7c9bc6e3766dadd91836613ba17`, effective base `f2c129b4de987965f1ddc96569c6a26af0824074`.
- lane enrichment-matched-held-resources: report `5f415187f5a966dd9edd5719408fdd720027ed47`, implementation `181cff71fec087019c16e0010d150ad82f13d637`, effective base `99a55b64872f61c5c10c241c06557b2c7c779b93`.
- lane enrichment-matched-evaluation-entry: report `3517da38071e8d1e26f72f17ce2bb50d69ab7699`, implementation `c15c3d88f06d99cd88e6b3b34ed44b2519d52188`, effective base `af1a13bdceb407adef9c5c49c3dd54fed7884d61`.
- lane enrichment-producer-publication-witness: report `e015402230c406aeb2c60800eb0f8c3b52209997`, implementation `6202f6c23e1f5f2129e63b5ccfbfc0ded5ada046`, effective base `c550c4268351a89c658f75a5818afd7ac34b2e69`.
- lane enrichment-matched-evaluation: report `af772e3e66f79743275cba2f66be3e0e2686f496`, implementation `7ec9904aa7bd9565952b4db51ebd9f2f4915c297`, effective base `74fc2d30c86c5a21f1d8712b408ae90e41502a42`.
All ten immutable donor receipts
(`parallel/<lane>/response-consumed.json`, the pinned-query lane
carrying `Root-regular-report-reconciliation.json`) and all ten lane
resolutions (`Root-<lane>-local-resolution.json`) re-verify byte-equal
against the receiving index (bytes and SHA-256 each), as do both helper
files (transfer checker SHA-256
`99e43fdb85ae66937e61297096264b0ba05b4e958155b4925239e9ad7a7467e0`,
selected-case helper SHA-256
`2320f50190e25690e54c1b09b283c87f299b3fa918ece7682866c5d27b40a2a7`)
and the receiving index itself (SHA-256
`dad7c3868f4209d950c1dfc14388d4dc55ccb2b01478661924140919a1eeb599`).

Every declared canonical preimage at the round base equals the index and
each exact postimage (git blob ID, byte count and SHA-256) was verified
against its donor report commit before transfer (transfer checker,
Verification item 3). The ten-donor byte-exact receiving covers:

Transcript `aace142510f9ca3e1478af32b273f062562f1cc3` (sole parent
`3fd739b75e2c37b67d099f276c52eae9ae89274f`) changes exactly 4 paths, all
byte-verified against the strategy workorders sources before commit:
- `oap/orders/011-i-pinned-enriched-evaluation-receiving.md` (the exact
  FINAL order bytes, SHA-256
  `b60c18e631416b44981c3e6d68946d4fd121a338f9feded9861ddd6727445def`)
- `oap/active` (bytes `011-i` + LF)
- `oap/reviews/011-i-prior-resolution.json` (SHA-256
  `b0a80ccd4dd4cdcc627d1897ca59c41311bb399315de84c0c1f6746ec452c68b`)
- `oap/reviews/011-i-pinned-enriched-evaluation-receiving-index.json`
  (SHA-256
  `dad7c3868f4209d950c1dfc14388d4dc55ccb2b01478661924140919a1eeb599`)

Implementation `ce33fa8a807a839f6f0a920dbb98920026a04fce` (sole parent
the transcript) changes exactly the sixteen indexed paths, byte-exact,
with direct byte transfer from the exact donor reports and no donor
ancestry:
- `src/slaif_raggedized_helper/raw_snapshot_catalog.py` (blob `aa96e8dca3e2db13f42013fbc94af3cb0be27d10`, 22,609 B, SHA-256
  `f92103ae9d06299e48648dd0d784a268c3767f2d60ad6aaea1869413badccbb7`):
  the retained enriched catalog load matching the actual directory load
  and advance, with boundary and cross-family refusals and
  current-policy-change rejection on the retained pin.
- `tests/integration/test_enriched_retained_catalog_composition.py` (new, blob `750809fe43a8999d377a8a09dab8a1543c2feb3d`, 19,279 B, SHA-256
  `5734e79819bf386f23f352b49237a5ce80ee6ce0390e1c8cab6e894e8590eade`):
  the owned three-case retained catalog composition suite.
- `src/slaif_raggedized_helper/raw_dense_search.py` (blob `5e5363cb67e5c016f7fbe4f211eb1ba4985d1c8e`, 26,656 B, SHA-256
  `6982ce3a2c576cf7fd9df6f35fa317c18275d70fa3868298b9e92cfb1a39dec7`):
  the fixed dense ranking over the actual admitted enriched catalog.
- `src/slaif_raggedized_helper/raw_hybrid_search.py` (blob `b30e36359ddeea6ceac16417f03022440aee6d34`, 41,770 B, SHA-256
  `7c3c899f6dfe0ab2eef21e28f6a98547eb6715cfdaa9573c4a660879754c03db`):
  the fixed fused (hybrid) ranking over the actual admitted enriched
  catalog.
- `src/slaif_raggedized_helper/raw_lexical_search.py` (blob `8340e83c63a17d5e66792350a018ed39d794253e`, 25,084 B, SHA-256
  `e0df04cedb814b1f6c8c3d25ca663b3881a59357c659a40a21a9c864103abd0e`):
  the fixed lexical ranking over the actual admitted enriched catalog.
- `tests/integration/test_enriched_catalog_ranking_composition.py` (new, blob `2c008ef34aaf35a919a0de3858000a9ac0d6a57a`, 25,022 B, SHA-256
  `ea69090da7ddb3c929b6c949baeaf0d11be3da1daccf7583aac82d5ad2849498`):
  the seven-case fixed dense, lexical and fused ranking suite with
  mismatched-identity and malformed-input refusals, tampered-catalog
  refusal, raw-entry refusal of the enriched directory and the
  narrowed-genuine-scope no-ranking outcome.
- `src/slaif_raggedized_helper/gpu_embedding_producer.py` (blob `34f0346233b5496403c908e805bc24e50a60c53c`, 34,857 B, SHA-256
  `c4757bf6d38edb027ba52d3047eac63ed323397d43428f794d46f99141e2dcfa`):
  the bounded overflow producer receiving the fitted replacement owner,
  proving verified reuse and retaining the exact original evidence.
- `tests/integration/test_enriched_overflow_producer_composition.py` (new, blob `8aed311cae18ae247d9e6d34be6be47961621d07`, 25,423 B, SHA-256
  `a8fa74cc763d7d52228b9ddb9095099c50720d686f0973e3a19a7dcb04e89077`):
  the three-case overflow producer suite (replacement batch and reuse,
  composed refusals, stale policy at the boundary returning no batch).
- `tests/integration/test_enriched_section_overflow_composition.py` (new, blob `8789dda819740c4e57b4fdb68517fcbca1795493`, 26,803 B, SHA-256
  `5042cbe0d8305daad014c2df1c185948d365e0713ba700445b89f4311657f743`):
  the two-case genuine v3 smaller-cap section witness (owner request
  replaces with the bounded fit; ordinary success is kept).
- `src/slaif_raggedized_helper/raw_snapshot_query.py` (blob `33d0a88f02374fc63b427a4ca67d008aa1c5df73`, 17,557 B, SHA-256
  `8fc99729bbdd56e31682ba4be4c3a0d0ace55e5acd3a25b00ec60a51dfb956bf`):
  the retained enriched pin serving the actual resident CPU query with
  current scope before encoding, ranking and release.
- `tests/integration/test_enriched_snapshot_query_composition.py` (new, blob `f34cf1abf8c02e7ba9d0331ee69630c07c5e4de4`, 36,261 B, SHA-256
  `0943d4991ad988f20e317fa46b7a9343a05ac2fd8abed51153941717f87f72df`):
  the four-case retained-pin resident query suite (actual resident
  query, scope and policy outcomes, boundary refusals, matched raw and
  enriched variants sharing one encoder identity).
- `src/slaif_raggedized_helper/contextual_comparison.py` (blob `1d29a230c17567b88a75f03d6006e6559e98687f`, 56,685 B, SHA-256
  `777496a594c2b727948fa46807f9be0261a3cee303d209e3dc836d5699873a8a`):
  the fixed matched software comparison entry scoring the two actual
  independently held variants with family-specific ranking identities,
  the exact rank/metric oracle and per-case evidence bounds.
- `tests/integration/test_contextual_comparison_run.py` (new, blob `3828c2a6d077e953290a36f95c06db90db11ff11`, 62,295 B, SHA-256
  `effa7eda781d76271f5a4ec10ba806e5189106066eda942407b828a84abb81ac`):
  the matched evaluation fixture run over the same admitted held-out
  cohort, shared original gold and encoder declaration.
- `tests/integration/test_contextual_comparison_pinned_contract.py` (new, blob `6eab8ea7bf2d353e66242688aeb511e16bf3abb6`, 26,789 B, SHA-256
  `f191a3d5927b4c685b32fa2829cacadccf3394b1291f0148709185f4a1e54480`):
  the five-case pinned contract (per-case evidence, bounded top-k
  evidence, stale-observation refusal at the real query boundary,
  crossed-family refusal before any policy call, unrepresented-gold
  refusal before dispatch).
- `tests/integration/test_enriched_producer_publication_composition.py` (new, blob `3968228fe680a6e7b6a0ba0001412115c9c9f4c6`, 36,961 B, SHA-256
  `6482c8fbe78a6dd9c5db1000ba2d07b53f1278ade661c249066e8b590c22901b`):
  the two-case producer-to-publication witness (default producer batch
  traverses the normal construction and publication; stale owner
  refuses the joined publication before the namespace).
- `docs/benchmarks/contextual-retrieval.md` (new, blob `83a8886f3a4a8814fd7a6161452b646b845d4c5c`, 11,278 B, SHA-256
  `b4bb3a84c560ce53888013cebff94bb7fd66a793efe6784f8471fbac366a2d32`):
  the exact received comparison note recording the paired software
  results, original citations and scope limitations.
No non-goal was touched: the actual hardware, gateway operations,
representative evaluation, release and deployment remain outside this
receiving order; no workflow, timeout or limit byte changed.

## Acceptance evidence

1. Exact remote PR 13, base, active order, prior resolution, donor
   topologies, receipts and resolutions, preimages, postimages and clean
   transcript reconciled before mutation (Work and scope): PR 13 OPEN at
   the exact 011-h report head with branch and origin equal, `main` at
   the exact 010 merge; the order, active pointer, prior resolution and
   receiving index all byte-verified; all ten donor topologies, ten
   receipts and ten resolutions hash re-verify against the index; every
   canonical preimage and postimage verified by the transfer checker.
   The existing PR and the exact 011-h report were used as base; no new
   PR or objective identity was created. The final published report
   retains its implementation head as sole parent and its SELF ancestry
   on the existing PR (verified with the transfer checker `--report`
   mode after the report-only commit).
2. The actual bounded producer receives the fitted replacement owner,
   proves verified reuse and retains the exact original evidence
   (enriched_overflow_producer_composition groups 01-03); the genuine v3
   smaller-cap section path and the actual producer-to-publication
   witness sustain the same source, scope and physical row identity
   (enriched_section_overflow_composition,
   enriched_producer_publication_composition groups 01-02).
3. The actual held-pin catalog feeds the fixed dense, lexical and fused
   enriched rankers and the resident CPU query with current scope before
   encoding, ranking and release, preserved pin identity and exact
   original citations (enriched_retained_catalog_composition,
   enriched_catalog_ranking_composition,
   enriched_snapshot_query_composition); the frozen raw entry behavior
   is verified (frozen_raw_catalog, frozen_raw_hybrid, frozen_raw_query,
   frozen_raw_query_unit, frozen_comparison_contract).
4. The fixed matched software comparison scores the two actual
   independently held variants on the same admitted held-out cohort,
   shared original gold and encoder declaration with family-specific
   ranking identities, the exact rank/metric oracle and documented
   synthetic outcomes (contextual_comparison_run_01,
   contextual_comparison_pinned_contract groups 01-05). The
   representative baseline remains NOT_RUN.
5. All 97 focused cases in the 20 indexed resource groups and scoped
   Ruff passed on the exact implementation head (Verification item 2);
   the ordered 1,684 unit A, 2,061 unit B and 1,371 integration node
   inventories are byte-equal to the receiving index with the exact
   prior-order extension (27 new integration cases, no unit A or unit B
   additions, no prior node removal or reordering; Verification item 4).
   The exact immutable report is pushed to PR 13 and the present remote
   publication is verified before the original response (Verification
   item 5).

## Verification

Exact commands and results (implementation head
`ce33fa8a807a839f6f0a920dbb98920026a04fce`, transcript
`aace142510f9ca3e1478af32b273f062562f1cc3`, base
`3fd739b75e2c37b67d099f276c52eae9ae89274f`):

1. `python3 oap/bin/check_state.py --repo-root .` (canonical repo):
   state ACTIVE, active `011-i`, report None,
   `activation_matches_current_governance: true`, manifest
   `27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc`.
2. `SLAIF_NATIVE_TEST_ROOT=/home/janezp/.local/share/uv/python/cpython-
   3.12.15-linux-x86_64-gnu
   SLAIF_NATIVE_TEST_PYTHON=python3.12
   SLAIF_NATIVE_TEST_PACKAGES=/home/janezp/.oap-dev/native-test-backend-
   20261111/packages
   SLAIF_CPU_V2_TEST_ROOT=/home/janezp/.local/share/uv/python/cpython-
   3.12.15-linux-x86_64-gnu
   SLAIF_CPU_V2_TEST_PACKAGES=/tmp/slaif-root-011-synthetic-cpu-v2-
   654c6fa5/packages
   SLAIF_GPU_TEST_ROOT=/home/janezp/.oap-dev/gpu-test-runtime-20261221
   SLAIF_GPU_TEST_PACKAGES=/tmp/raggedized-root-gpu-fixture-c0e14e2c/
   packages
   bash
   audit/contextualization-order-preparation/check-011-selected-
   receiving-proof.sh
   workorders/011-i-pinned-enriched-evaluation-receiving-index.json
   ce33fa8a807a839f6f0a920dbb98920026a04fce` (strategic home; selected-
   case helper SHA-256
   `2320f50190e25690e54c1b09b283c87f299b3fa918ece7682866c5d27b40a2a7`,
   2,615 B): exit 0 — fresh resource box per group on a private 0700
   archive of the implementation head under `/dev/shm` (wall 120 s,
   CPU 60 s, AS 1 GiB, single-threaded): `1 passed in 20.22s`
   (contextual_comparison_pinned_contract_01), `1 passed in 19.22s`
   (_02), `1 passed in 13.66s` (_03), `1 passed in 5.64s` (_04),
   `1 passed in 8.66s` (_05), `1 passed in 27.30s`
   (contextual_comparison_run_01), `7 passed in 20.41s`
   (enriched_catalog_ranking_composition), `1 passed in 46.37s`
   (enriched_overflow_producer_composition_01), `1 passed in 2.57s`
   (_02), `1 passed in 4.38s` (_03), `1 passed in 39.87s`
   (enriched_producer_publication_composition_01), `1 passed in 38.85s`
   (_02), `3 passed in 16.97s` (enriched_retained_catalog_composition),
   `2 passed in 3.30s` (enriched_section_overflow_composition),
   `4 passed in 33.18s` (enriched_snapshot_query_composition),
   `5 passed in 1.48s` (frozen_comparison_contract), `10 passed in
   26.42s` (frozen_raw_catalog), `10 passed in 61.50s`
   (frozen_raw_hybrid), `1 passed in 10.41s` (frozen_raw_query),
   `44 passed in 0.91s` (frozen_raw_query_unit); 97 focused cases total,
   scoped Ruff `All checks passed!` on the sixteen indexed Python
   objects, node inventories byte-equal to the index, and
   `git diff --check base..implementation` clean.
3. `python3 -B
   audit/contextualization-order-preparation/check-011-corrective-and-
   receiving-transfer.py
   workorders/011-i-pinned-enriched-evaluation-receiving-index.json
   aace142510f9ca3e1478af32b273f062562f1cc3
   ce33fa8a807a839f6f0a920dbb98920026a04fce` (strategic home; transfer
   verifier SHA-256
   `99e43fdb85ae66937e61297096264b0ba05b4e958155b4925239e9ad7a7467e0`,
   4,336 B): exit 0 in FULL_TRANSCRIPT FULL_IMPLEMENTATION mode —
   transcript sole child of base with exactly the four record paths
   byte-exact, implementation sole child of the transcript changing
   exactly the sixteen indexed paths, every canonical preimage at base,
   every postimage blob at the implementation and at its donor report,
   and every transferred byte sequence (git blob ID, count and SHA-256)
   equal to the index. The same command repeated with `--report
   <report commit>` exits 0 after the report-only child is committed,
   verifying the report as the sole changed path with the
   implementation head as its parent and the required identity lines in
   the report bytes (executed and exit 0 immediately after the report
   commit, before push).
4. Order-preserving collection (item 2, same collector, same private
   archive): implementation inventories 1,684 unit A (digest
   `ae7635c8b5597af1d29ae80f282d13074298140700d3322c9d0a04e20681fec0`),
   2,061 unit B (digest
   `56cd3fd02e358550e5b7c8994a0c18057ce61c08cf621e875a7f618188dc1f67`),
   1,371 integration (digest
   `04b44fea9610efa68097c39480e09911b8e4de421e84096183ba9d3585e8a0a2`)
   byte-equal to the receiving index; the extension over the 011-h base
   (1,684 / 2,061 / 1,344) is exactly the 27 indexed `added_integration`
   case names with `added_unit_a` and `added_unit_b` empty, i.e. no
   prior node removed or reordered. The 011-h inventory order was
   checked independently from its published report and the prior
   resolution record.
5. Remote publication (verified after the push, before this response):
   one exact branch push carries the transcript, implementation and
   report to PR 13; the remote branch head and PR 13 `headRefOid` equal
   the report commit, the remote report bytes equal the local bytes,
   and the report commit changes only the report path with the
   implementation head as sole parent (separate post-publication receipt
   records these facts).
6. Strategic independent evidence (distinct from the local runs above,
   cited as received and not re-derived here):
   `audit/contextualization-order-preparation/Root-011-i-canonical-
   local-evidence.json` (SHA-256
   `83bdb449411d29058347d4c7a2814bf712afcfe2803e0a98df41eeb96e0add13`,
   1,890 B) records decision
   `EXACT_CANONICAL_TESTED_PRODUCT_BYTES_VERIFIED` over the exact
   implementation, transcript and base, the 525-file product and test
   archive (fingerprint
   `686f98d2a116886bdb5f0794bd113f93c0eff93690ed78a00e9dee3aa468082a`),
   the exact transfer implementation record (SHA-256
   `741011d47cfac6627fd53e5d2c8b938d1961d5442d09711f105be1013f307d7c`)
   and the independently replayed 97-case / 20-group focused preview
   (SHA-256
   `9692a771b9044f181b69d5af8bc29573a179be61dbb90e327267daabaa0dd8a8`)
   with the same 1,684 / 2,061 / 1,371 inventory digests; its
   disposition keeps hosted exact-head verification required.
7. Mock/live distinction: the received suites run on bounded private
   cached synthetic fixtures with zero worker start, no live model,
   no network, no GPU and no model download; the only real execution is
   the bounded native tokenizer work on the cached synthetic native
   fixtures. No representative measurement, deployment or release
   evidence attaches to this slice.

## Documentation impact

- `docs/benchmarks/contextual-retrieval.md` received byte-exact from the
  enrichment-matched-evaluation donor: the exact received comparison
  note recording the paired software results, original citations and
  scope limitations, as ordered.
- No other behavioral documentation changed; no CLI, codec, receipt or
  operator documentation changed; no implemented command, measured
  performance, license clearance or readiness is claimed.

## DHA and boundaries

- Order Decision: NONE; no ordered append was made. No consequential
  candidate requiring adjudication was observed in scope.
- Preserved resources: installed services and artifacts, existing
  client settings, the ten donor branches and their worktrees (untouched;
  donor-only orders, reports and preparation ancestry stay local),
  sibling worktrees, real data, the original readers and private
  configuration are untouched; no protected change, tag, deploy,
  release or auto-merge.
- No merge performed; PR 13 remains OPEN for strategic disposition.

## Limitations and remaining work

- This order ends at the retained catalog, fixed dense/lexical/fused
  ranking, bounded overflow producer, section witness, retained pin,
  resident CPU query, producer-to-publication witness and fixed matched
  software comparison transfers: actual hardware, gateway operations,
  representative evaluation, release and deployment remain out of scope
  (order non-goals). No actual model, physical GPU use, protected
  service change or representative result attaches to this slice.
- Representative measurement NOT_RUN; installed runtime UNPROVEN;
  baseline NOT_RUN; DHA NONE.
- Remote publication (item 5) is verified immediately after the push and
  before the original response; the separate post-publication receipt
  records those facts. Fresh hosted required checks on the exact new
  head are pending at publication and are certified separately
  (post-publication receipt / strategic review). This report cannot
  certify its own future push or checks.
