# OAP Coding Report — 011-j

Identifier: 011-j
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 13
Branch: oap/011-contextual-index-evaluation
Base branch: main
Round base commit: 9e8a1c0f88dfca6823ca0b242212fc2aa6247f47
Transcript commit: 966d3d639225cf768034e0c14816c686edebb6ab
Implementation head SHA: 5e43de06a29d96f8d2a0ddcae6dd20725efb2aec
Report publication commit: SELF

## Work and scope

Order 011-j (FINAL, PR mode AMEND_EXISTING_PR) corrects the 011-i required
Product check failure on the existing 011 PR: the matched-evaluation fixture
built its synthetic CPU runtime from two workstation-only hardcoded roots,
absent on hosted runners. The fixture now builds that runtime from the
established required environment variables `SLAIF_CPU_V2_TEST_ROOT` and
`SLAIF_CPU_V2_TEST_PACKAGES`, following the retained query test's
established pattern, so a missing required binding fails clearly. GitHub was
reconciled before any mutation: `gh pr view 13` reports state OPEN, base
`main`, `headRefName oap/011-contextual-index-evaluation`, `headRefOid
9e8a1c0f88dfca6823ca0b242212fc2aa6247f47` (the exact ordered base commit and
round base, the published 011-i report head), `mergeable MERGEABLE`,
`autoMergeRequest null`; the remote `main` branch reports the exact expected
premerge main `89a62ba6ad2991803b1862270bcf09ac6dc6c1a3`. Declared order
hashes verify: Architecture SHA-256 `4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a`
equals `sha256sum` of `ARCHITECTURE.md` at the round base, and Governance
SHA-256 `27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc`
equals the manifest reported by `python3 oap/bin/check_state.py --repo-root
.` (state ACTIVE, active `011-j`, report None,
`activation_matches_current_governance: true`).

The byte-exact prior resolution
`oap/reviews/011-j-prior-resolution.json` (SHA-256
`6c15ca1f43d4789886ca54e06587e1749b14f2303efcb998ae1fd775087fc40f`, matching
the order) records decision
`FAILED_REQUIRED_PRODUCT_CHECK_FIX_PORTABLE_SYNTHETIC_CPU_FIXTURE_IN_SAME_011`
over the 011-i report `9e8a1c0f88dfca6823ca0b242212fc2aa6247f47`: hosted run
51037693254 attempt 1 failed required job 157577603814 "Product tests
(Python 3.14)" (terminal failure, re-observed via the API at round start) at
`tests/integration/test_contextual_comparison_run.py::test_matched_evaluation_fixture`
while entering the resident CPU encoder, caused by the two workstation-only
constants at lines 136-139 consumed at lines 366-367 (pre-fix test blob
`3828c2a6d077e953290a36f95c06db90db11ff11`), while the workflow's existing
fixture setup at lines 206-207 already binds both environment variables. The
order bytes are byte-identical between the repository and the strategy
workorders source (SHA-256
`057542c64973f6530047ba3eea128f2cdd89aac0dd8b50e4efc13e45c1a151c4`); the
active pointer bytes are `011-j` + LF.

The sole external control wrapper had already consumed the official control
signal once at round start; it was not re-read, no signal was replayed, and
no new waiter or second reader was started; the existing sole canonical
response wrapper for this identifier remains active.

The transcript commit `966d3d639225cf768034e0c14816c686edebb6ab` is the sole
child of the round base and changes exactly the three transcript paths
(`oap/active`, the exact order under `oap/orders/`, the byte-exact prior
resolution under `oap/reviews/`). The implementation commit
`5e43de06a29d96f8d2a0ddcae6dd20725efb2aec` (implementation head) is the sole
child of the transcript and changes exactly one path,
`tests/integration/test_contextual_comparison_run.py` (post-fix file SHA-256
`400da7f394ce95a6395b3666e1efc2f1bc628a0ea8d4ea224c5325e4b55a55d0`): the
module constant pair `CPU_PYTHON_ROOT`/`CPU_PACKAGES_ROOT` (the two
workstation-only absolute paths) is removed; `resident_encoder` now builds
`native_tokenizers.Runtime` from
`Path(os.environ["SLAIF_CPU_V2_TEST_ROOT"])` and
`Path(os.environ["SLAIF_CPU_V2_TEST_PACKAGES"])` at call time, with the same
interpreter name `python3.12`, the same pinned fixture setup (the cached
artifact tree, the actual tokenizer bytes, the synthetic framework worker),
the same normal resident encoder path, the same worker policy (address 1 GiB,
CPU 30 s, lifetime 120 s) and every assertion preserved (166 per the
strategic independent count). No product module, workflow, lock, assertion,
deadline or resource ceiling changed; no new test node was added, removed or
reordered.

## Acceptance evidence

1. Reconciled exact GitHub PR, branch, expected main, clean workspace and
   prior hosted failure as described above; branch history and the published
   011-i report are preserved (the round base is the 011-i report head and is
   untouched). The workspace carried only the activated order bytes at round
   start, all committed as the exact transcript paths.
2. Workstation-only paths removed; the synthetic CPU runtime is built from
   the two required environment variables at call time following the
   retained query test's established pattern. The bounded negative probes
   show a missing required binding fails clearly and is never skipped: the
   probe with both CPU-V2 bindings unset stops at collection with a clear
   `KeyError: 'SLAIF_CPU_V2_TEST_PACKAGES'` (1 error in 0.92 s, exit 4), and
   the probe with only `SLAIF_CPU_V2_TEST_ROOT` unset stops with a clear
   `KeyError: 'SLAIF_CPU_V2_TEST_ROOT'` (1 error in 0.93 s, exit 4); a
   separate call-time unset control after collection (strategic independent
   run) reached the resident encoder setup at line 364 and yielded the same
   clear `KeyError` for the required binding. The interpreter name, pinned
   fixture setup, worker lifecycle, both comparison receipts and every
   assertion are unchanged (single-path diff, no assertion, deadline or
   resource ceiling touched).
3. The exact matched integration test ran in the established resource box
   (wall 120 s, CPU 60 s, AS 1 GiB, single-threaded environment) on a
   private 0700 archive of the implementation head under `/dev/shm`, using
   the approved cached native and synthetic CPU fixtures with the known valid
   local values bound only through the environment: `1 passed in 27.26 s`
   (capture off) and `1 passed in 27.28 s` (capture on), no skipped required
   test. The exact fixed cohort (`m1`, `m2`), the two printed canonical JSON
   receipts, the paired source identity (`common_source
   sha256:15391ea3d3c15c332c5617439ef04dc27203b3743b8bdb48463f2fa6235b9c15`)
   and the paired result identity (`paired_result
   sha256:a604cee826daf5de3fff35bd7d26ef8933bc8f1e1c7d2bc6596896699f33c411`)
   were observed; the exact receipt bytes are recorded in Verification item
   2. The ordered collection inventories on the implementation head are
   1,684 unit A (digest `ae7635c8b5597af1d29ae80f282d13074298140700d3322c9d0a04e20681fec0`),
   2,061 unit B (digest
   `56cd3fd02e358550e5b7c8994a0c18057ce61c08cf621e875a7f618188dc1f67`) and
   1,371 integration (digest
   `04b44fea9610efa68097c39480e09911b8e4de421e84096183ba9d3585e8a0a2`),
   byte-equal to the 011-i recorded inventory (the 011-i receiving index
   `node_inventories`).
4. The immutable report is committed with the implementation head as sole
   parent and the report as sole changed path; the exact remote head, report
   bytes and report-only ancestry were verified after the push and before the
   original 011-j response (Verification items 6-7).

## Verification

Exact commands and results (implementation head
`5e43de06a29d96f8d2a0ddcae6dd20725efb2aec`, transcript
`966d3d639225cf768034e0c14816c686edebb6ab`, base
`9e8a1c0f88dfca6823ca0b242212fc2aa6247f47`):

1. `python3 oap/bin/check_state.py --repo-root .` (canonical repo): state
   ACTIVE, active `011-j`, report None,
   `activation_matches_current_governance: true`, manifest
   `27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc`.
2. The exact matched test in the established resource box on the private
   0700 archive of the implementation head under `/dev/shm`, with the
   portable fixture bindings bound only through the environment (no test
   source absolute paths):
   `SLAIF_NATIVE_TEST_ROOT=/home/janezp/.local/share/uv/python/cpython-3.12.15-linux-x86_64-gnu
   SLAIF_NATIVE_TEST_PYTHON=python3.12
   SLAIF_NATIVE_TEST_PACKAGES=/home/janezp/.oap-dev/native-test-backend-20261111/packages
   SLAIF_CPU_V2_TEST_ROOT=/home/janezp/.local/share/uv/python/cpython-3.12.15-linux-x86_64-gnu
   SLAIF_CPU_V2_TEST_PACKAGES=/tmp/slaif-root-011-synthetic-cpu-v2-654c6fa5/packages
   SLAIF_GPU_TEST_ROOT=/home/janezp/.oap-dev/gpu-test-runtime-20261221
   SLAIF_GPU_TEST_PACKAGES=/tmp/raggedized-root-gpu-fixture-c0e14e2c/packages`
   then, per run, `timeout -k 5 120 prlimit --cpu=60 --as=1073741824 --
   <repo>/.venv/bin/python -B -m pytest -o addopts= -p no:cacheprovider -q
   --basetemp=<run dir> tests/integration/test_contextual_comparison_run.py::test_matched_evaluation_fixture`
   (single-threaded environment: OPENBLAS/OMP/RAYON thread counts 1,
   TOKENIZERS_PARALLELISM=false, PYTHONDONTWRITEBYTECODE=1):
   `1 passed in 27.26 s` (capture off) and `1 passed in 27.28 s` (capture on,
   the exact observed receipts below). The two printed canonical JSON
   receipts, byte-exact as printed by the test (and byte-equal to the
   strategic expected-receipts log lines
   `Root-011-matched-software-evaluation-exact-7ec9904a.log`, 12,180 B,
   SHA-256 `d929512b67d5bf32ae39cceb66004674b9a55845cd398035fc28a52e5fa1c792`):
   fixture header line
   `matched evaluation fixture sha256:5bc5c455f69b8dd9781cb95ed141f8aebd5f5e7817b791fbdff3ac6b2307caa7 sha256:cf55c67036856345e3e0f0ec649dff3c3c9f7f73cd8a5f12f92cf013fe295ee2 sha256:bdac6a81f2c4939da9e914cdec2610431adfbae0c31ec38edde3faf372a229ba sha256:c31d82ef58378cbb67975bd0bed283d778011f7997c64f3680a364c008fbf0da 6979a427e0b4e69ba0042dce051b1c12312fe88fb0af183a47541c4b5803f744 6979a427e0b4e69ba0042dce051b1c12312fe88fb0af183a47541c4b5803f744`
   metric receipt
   `metric receipt {"aggregate":{"enriched":[{"defined":1,"k":1,"mean_ndcg":"1.0","mean_recall":"1.0","mrr":"1.0","total":2,"undefined":1},{"defined":1,"k":2,"mean_ndcg":"1.0","mean_recall":"1.0","mrr":"1.0","total":2,"undefined":1}],"raw":[{"defined":1,"k":1,"mean_ndcg":"1.0","mean_recall":"1.0","mrr":"1.0","total":2,"undefined":1},{"defined":1,"k":2,"mean_ndcg":"1.0","mean_recall":"1.0","mrr":"1.0","total":2,"undefined":1}]},"budget":{"address_bytes":1073741824,"cpu_seconds":60,"threads":1,"wall_seconds":120},"cases":[{"case_id":"m1","enriched":{"dense":[["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5",1,"0.03125"],["sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0",2,"0.03125"]],"fusion":[["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5",1,"0.03278688524590164",1,1],["sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0",2,"0.03225806451612903",2,2]],"gold":[["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5",3]],"lexical":[["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5",1,"1.3730915784835815"],["sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0",2,"0.6865457892417908"]],"query_id":"19a4734f8beef5be8f2a8d64aecfc00d07b64f462a00533c63b63c4cbd04f3d3","ranking":["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5","sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0"]},"raw":{"dense":[["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5",1,"0.03125"],["sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0",2,"0.03125"]],"fusion":[["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5",1,"0.03278688524590164",1,1],["sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0",2,"0.03225806451612903",2,2]],"gold":[["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5",3]],"lexical":[["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5",1,"1.3725687265396118"],["sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0",2,"0.6862843632698059"]],"query_id":"87ab01fb74272e275f7ffb3000dda1ad0eec26cbf5bf7b01a2ab41930ba4b681","ranking":["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5","sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0"]}},{"case_id":"m2","enriched":{"dense":[["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5",1,"0.03125"],["sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0",2,"0.03125"]],"fusion":[["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5",1,"0.01639344262295082",1,null],["sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0",2,"0.016129032258064516",2,null]],"gold":[],"lexical":[],"query_id":"2b7c2d3c8e099ff94a89c591c217674885134d1937a1f9f2aa59ddf77b0ad031","ranking":["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5","sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0"]},"raw":{"dense":[["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5",1,"0.03125"],["sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0",2,"0.03125"]],"fusion":[["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5",1,"0.01639344262295082",1,null],["sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0",2,"0.016129032258064516",2,null]],"gold":[],"lexical":[],"query_id":"1eb07f860fb8397108ac13cc8ecaeb316b7a1aa22e56f7578b87ad1ec8b521ac","ranking":["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5","sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0"]}}],"cohort":["m1","m2"],"cutoffs":[1,2],"gold_chunk":"sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5","lane":"PAR-011-MATCHED-EVALUATION-FIXTURE-A"}`
   normal paired metric receipt
   `normal paired metric receipt {"cohort":[["m1",[["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5",3]],"6979a427e0b4e69ba0042dce051b1c12312fe88fb0af183a47541c4b5803f744","0e23b918927133f909372f7362e07a9ccbcdae2a3b6a8b10ac256c601723be85",["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5","sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0"],["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5","sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0"]],["m2",[],"6979a427e0b4e69ba0042dce051b1c12312fe88fb0af183a47541c4b5803f744","0e23b918927133f909372f7362e07a9ccbcdae2a3b6a8b10ac256c601723be85",["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5","sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0"],["sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5","sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0"]]],"common_source":"sha256:15391ea3d3c15c332c5617439ef04dc27203b3743b8bdb48463f2fa6235b9c15","cutoff":[1,2,20,60],"dataset":"sha256:bdac6a81f2c4939da9e914cdec2610431adfbae0c31ec38edde3faf372a229ba","enriched":{"at_k":[{"defined_queries":1,"k":1,"mean_ndcg":1.0,"mean_recall":1.0,"mrr":1.0,"total_queries":2,"undefined_empty_gold_queries":1},{"defined_queries":1,"k":2,"mean_ndcg":1.0,"mean_recall":1.0,"mrr":1.0,"total_queries":2,"undefined_empty_gold_queries":1},{"defined_queries":1,"k":20,"mean_ndcg":1.0,"mean_recall":1.0,"mrr":1.0,"total_queries":2,"undefined_empty_gold_queries":1},{"defined_queries":1,"k":60,"mean_ndcg":1.0,"mean_recall":1.0,"mrr":1.0,"total_queries":2,"undefined_empty_gold_queries":1}],"defined_queries":1,"formula_version":"supplied-rank-metrics-v1","input_fingerprint":"sha256:95a10d5f48e77e41dd7fde7c9b62c09cfe95dd7881e824ff5df3766a2ec00d69","input_origin":"SUPPLIED_UNVERIFIED","qualification":"NOT_QUALIFIED","query_results":[{"at_k":[{"dcg":7.0,"idcg":7.0,"k":1,"ndcg":1.0,"recall":1.0,"reciprocal_rank":1.0,"relevant_returned":1,"returned_at_k":1,"undefined_reason":null},{"dcg":7.0,"idcg":7.0,"k":2,"ndcg":1.0,"recall":1.0,"reciprocal_rank":1.0,"relevant_returned":1,"returned_at_k":2,"undefined_reason":null},{"dcg":7.0,"idcg":7.0,"k":20,"ndcg":1.0,"recall":1.0,"reciprocal_rank":1.0,"relevant_returned":1,"returned_at_k":2,"undefined_reason":null},{"dcg":7.0,"idcg":7.0,"k":60,"ndcg":1.0,"recall":1.0,"reciprocal_rank":1.0,"relevant_returned":1,"returned_at_k":2,"undefined_reason":null}],"formula_version":"supplied-rank-metrics-v1","input_fingerprint":"sha256:f60a3f9115da3ae19b0a2fb622c7c4ec13d7b75b8c7268f2564f86258d6bcc37","input_origin":"SUPPLIED_UNVERIFIED","positive_gold_count":1,"qualification":"NOT_QUALIFIED","query_id":"m1","ranking_count":2,"relevance_unit":"SUPPLIED_UNIT_ID"},{"at_k":[{"dcg":0.0,"idcg":0.0,"k":1,"ndcg":null,"recall":null,"reciprocal_rank":null,"relevant_returned":0,"returned_at_k":1,"undefined_reason":"UNDEFINED_EMPTY_POSITIVE_GOLD"},{"dcg":0.0,"idcg":0.0,"k":2,"ndcg":null,"recall":null,"reciprocal_rank":null,"relevant_returned":0,"returned_at_k":2,"undefined_reason":"UNDEFINED_EMPTY_POSITIVE_GOLD"},{"dcg":0.0,"idcg":0.0,"k":20,"ndcg":null,"recall":null,"reciprocal_rank":null,"relevant_returned":0,"returned_at_k":2,"undefined_reason":"UNDEFINED_EMPTY_POSITIVE_GOLD"},{"dcg":0.0,"idcg":0.0,"k":60,"ndcg":null,"recall":null,"reciprocal_rank":null,"relevant_returned":0,"returned_at_k":2,"undefined_reason":"UNDEFINED_EMPTY_POSITIVE_GOLD"}],"formula_version":"supplied-rank-metrics-v1","input_fingerprint":"sha256:d62ff2bdd0225fe5c73f5b3dfe0847a59a5042579d38307558239b393abe7a48","input_origin":"SUPPLIED_UNVERIFIED","positive_gold_count":0,"qualification":"NOT_QUALIFIED","query_id":"m2","ranking_count":2,"relevance_unit":"SUPPLIED_UNIT_ID"}],"relevance_unit":"SUPPLIED_UNIT_ID","total_queries":2,"undefined_empty_gold_queries":1},"enriched_catalog":"sha256:6b07d407fe298998a39bf55c115a8391d95fdf132d15f7f36672936a76a4eedd","enriched_snapshot":"sha256:cf55c67036856345e3e0f0ec649dff3c3c9f7f73cd8a5f12f92cf013fe295ee2","gold_binding":"sha256:c31d82ef58378cbb67975bd0bed283d778011f7997c64f3680a364c008fbf0da","paired_result":"sha256:a604cee826daf5de3fff35bd7d26ef8933bc8f1e1c7d2bc6596896699f33c411","policy_epoch":"7777777777777777777777777777777777777777777777777777777777777777","qualification":"NOT_QUALIFIED","query_execution":"3b5c1051a69f64668f4a5a58c63bbe77247650e05a98ca0aac291e5fb44387ca","raw":{"at_k":[{"defined_queries":1,"k":1,"mean_ndcg":1.0,"mean_recall":1.0,"mrr":1.0,"total_queries":2,"undefined_empty_gold_queries":1},{"defined_queries":1,"k":2,"mean_ndcg":1.0,"mean_recall":1.0,"mrr":1.0,"total_queries":2,"undefined_empty_gold_queries":1},{"defined_queries":1,"k":20,"mean_ndcg":1.0,"mean_recall":1.0,"mrr":1.0,"total_queries":2,"undefined_empty_gold_queries":1},{"defined_queries":1,"k":60,"mean_ndcg":1.0,"mean_recall":1.0,"mrr":1.0,"total_queries":2,"undefined_empty_gold_queries":1}],"defined_queries":1,"formula_version":"supplied-rank-metrics-v1","input_fingerprint":"sha256:95a10d5f48e77e41dd7fde7c9b62c09cfe95dd7881e824ff5df3766a2ec00d69","input_origin":"SUPPLIED_UNVERIFIED","qualification":"NOT_QUALIFIED","query_results":[{"at_k":[{"dcg":7.0,"idcg":7.0,"k":1,"ndcg":1.0,"recall":1.0,"reciprocal_rank":1.0,"relevant_returned":1,"returned_at_k":1,"undefined_reason":null},{"dcg":7.0,"idcg":7.0,"k":2,"ndcg":1.0,"recall":1.0,"reciprocal_rank":1.0,"relevant_returned":1,"returned_at_k":2,"undefined_reason":null},{"dcg":7.0,"idcg":7.0,"k":20,"ndcg":1.0,"recall":1.0,"reciprocal_rank":1.0,"relevant_returned":1,"returned_at_k":2,"undefined_reason":null},{"dcg":7.0,"idcg":7.0,"k":60,"ndcg":1.0,"recall":1.0,"reciprocal_rank":1.0,"relevant_returned":1,"returned_at_k":2,"undefined_reason":null}],"formula_version":"supplied-rank-metrics-v1","input_fingerprint":"sha256:f60a3f9115da3ae19b0a2fb622c7c4ec13d7b75b8c7268f2564f86258d6bcc37","input_origin":"SUPPLIED_UNVERIFIED","positive_gold_count":1,"qualification":"NOT_QUALIFIED","query_id":"m1","ranking_count":2,"relevance_unit":"SUPPLIED_UNIT_ID"},{"at_k":[{"dcg":0.0,"idcg":0.0,"k":1,"ndcg":null,"recall":null,"reciprocal_rank":null,"relevant_returned":0,"returned_at_k":1,"undefined_reason":"UNDEFINED_EMPTY_POSITIVE_GOLD"},{"dcg":0.0,"idcg":0.0,"k":2,"ndcg":null,"recall":null,"reciprocal_rank":null,"relevant_returned":0,"returned_at_k":2,"undefined_reason":"UNDEFINED_EMPTY_POSITIVE_GOLD"},{"dcg":0.0,"idcg":0.0,"k":20,"ndcg":null,"recall":null,"reciprocal_rank":null,"relevant_returned":0,"returned_at_k":2,"undefined_reason":"UNDEFINED_EMPTY_POSITIVE_GOLD"},{"dcg":0.0,"idcg":0.0,"k":60,"ndcg":null,"recall":null,"reciprocal_rank":null,"relevant_returned":0,"returned_at_k":2,"undefined_reason":"UNDEFINED_EMPTY_POSITIVE_GOLD"}],"formula_version":"supplied-rank-metrics-v1","input_fingerprint":"sha256:d62ff2bdd0225fe5c73f5b3dfe0847a59a5042579d38307558239b393abe7a48","input_origin":"SUPPLIED_UNVERIFIED","positive_gold_count":0,"qualification":"NOT_QUALIFIED","query_id":"m2","ranking_count":2,"relevance_unit":"SUPPLIED_UNIT_ID"}],"relevance_unit":"SUPPLIED_UNIT_ID","total_queries":2,"undefined_empty_gold_queries":1},"raw_catalog":"sha256:1160fa31037cf19d82c3371811a7a18e68f69772e8af4c3c61ebdea41f4da299","raw_snapshot":"sha256:5bc5c455f69b8dd9781cb95ed141f8aebd5f5e7817b791fbdff3ac6b2307caa7","split":"sha256:ca5dade6dd19c724b1ef41108d1ef77d15e1003f5e3092c2e6d83ebe4f6dea71"}`
   phases line `phases=dataset:1,gold_bind:1,pair:1,selection:2,encode:2,rank:4,score_query:4,aggregate:2,oracle_query:8,held_pin:2,crossed_refusal:1,paired_entry:1,paired_oracle:6`
   The paired result identity in the paired receipt
   (`paired_result sha256:a604cee826daf5de3fff35bd7d26ef8933bc8f1e1c7d2bc6596896699f33c411`)
   equals the strategic independent proof's recorded `metrics.paired_result`;
   the direct and paired receipts are byte-equal per that proof. The same
   exact test bound only `SLAIF_CPU_V2_TEST_PACKAGES` to a byte-exact
   disposable copy of the verified packages fixture at a fresh 0700
   `/dev/shm` location (a disposable alternate path to the same verified
   fixture; the portable handoff contract): `1 passed in 27.28 s`, and the
   complete capture-on output log is byte-identical (SHA-256
   `584d1a9e9b3d80115efef68b51109b62d629673173c9049acef2c89c73b3dad3`) to the
   canonical run's capture-on log, i.e. the same fixture header, both
   canonical JSON receipts and the phases line.
3. Missing-binding negative probes (bounded, same box, same archive): with
   both `SLAIF_CPU_V2_TEST_ROOT` and `SLAIF_CPU_V2_TEST_PACKAGES` unset the
   probe fails clearly at collection with `KeyError: 'SLAIF_CPU_V2_TEST_PACKAGES'`
   (1 error in 0.92 s, exit 4, no skip); with only `SLAIF_CPU_V2_TEST_ROOT`
   unset it fails clearly with `KeyError: 'SLAIF_CPU_V2_TEST_ROOT'` (1 error
   in 0.93 s, exit 4, no skip). The strategic independent call-time control
   after collection reached the resident encoder setup at line 364 and
   yielded the same clear `KeyError` for the required binding
   (`missing-binding-test-call.log`, 4,963 B, SHA-256
   `2b01b1fc928599bf9b485ff4c807de3a31b93d70fcb518de7f69c26a9274d614`).
4. Scoped Ruff on the single changed object, single core under the same box
   (`taskset -c <core> ruff check --no-cache
   tests/integration/test_contextual_comparison_run.py`): `All checks passed!`
   (19 B log, SHA-256
   `82b3e6a6c090a57601d22943bd23fca9218d1031dbe5a7b754092f9a156b4f18`,
   byte-equal to the strategic proof's lint log).
5. Exact ordered collection on the implementation head archive with the
   established collector (`collect-010-inventories.py`): 1,684 unit A /
   2,061 unit B / 1,371 integration with the digests in Acceptance item 3,
   byte-equal to the 011-i recorded inventory
   (`cmp` of `node_inventories` exit 0); `git diff --check
   9e8a1c0f88dfca6823ca0b242212fc2aa6247f47..5e43de06a29d96f8d2a0ddcae6dd20725efb2aec`
   clean.
6. Remote publication (verified after the push, before this response): one
   exact branch push carries the transcript, implementation and report to PR
   13; the remote branch head and PR 13 `headRefOid` equal the report
   commit; the remote report bytes equal the local bytes; the report commit
   changes only
   `oap/reports/011-j-portable-matched-worker-fixture.md` with the
   implementation head as sole parent. `oap/bin/oap.py verify-report
   --repo-root . --role CODING --identifier 011-j` exits 0 (all of the above
   plus the exact strategic activation bytes at the implementation).
7. Strategic independent evidence (distinct from the local runs above, cited
   as received and not re-derived here):
   `audit/contextualization-order-preparation/Root-011-j-independent-portable-proof.json`
   (SHA-256
   `3977634ef552390726cc3d2c476b815caabeaf97db23013a1329fbe4b9fb01a2`,
   2,630 B) records decision
   `EXACT_PORTABLE_SYNTHETIC_CPU_PROOF_PASSED` over the exact base,
   transcript and implementation, the corrected test bytes (SHA-256
   `400da7f394ce95a6395b3666e1efc2f1bc628a0ea8d4ea224c5325e4b55a55d0`, 166
   preserved assertions), the alternate-fixture positive run
   (`positive.log`, 12,070 B, SHA-256
   `1cae29d5e3b8eab8e597008d9363235e58e3f2c2eb0979eea3e14f97f4ba8304`), the
   missing-binding call-time refusal, scoped lint, exact collection with the
   same 1,684/2,061/1,371 inventory digests, paired result
   `sha256:a604cee826daf5de3fff35bd7d26ef8933bc8f1e1c7d2bc6596896699f33c411`,
   `direct_and_paired_receipts_byte_equal: true`, baseline NOT_RUN, DHA NONE.

## Documentation impact

No behavioral documentation changed: the existing operator reproduction
already uses the portable environment variables (the workflow binds
`SLAIF_CPU_V2_TEST_ROOT`/`SLAIF_CPU_V2_TEST_PACKAGES` at lines 206-207), and
this correction only removes the test-local workstation paths and binds the
same variables the fixture always intended to consume. The module docstring
stays accurate: the approved cached native plus synthetic resident CPU
fixtures remain the only execution, all synthetic and offline.

## DHA and boundaries

Decision: NONE as declared by the order; no CRIT entry was appended or
reported and no register entry loaded. Preserved resources: unrelated
worktrees, private configuration, the cached 011-i fixtures and all prior
transcript bytes. No merge performed, no auto-merge, no release/tag/deploy,
no model/provider/profile change, no nested agents. The report cannot
certify its future push or the future hosted checks on the report head; a
separate post-publication receipt records the observed post-push facts and
strategic review records the required-check outcome on the exact current
head.

## Limitations and remaining work

No failures, skips or blockers in scope: the only bounded negative probes
are the deliberate missing-binding tests above, all of which fail clearly as
required. Representative baseline remains NOT_RUN (actual hardware, gateway
operations, representative evaluation, release and deployment are outside
this correction). Hosted required-check outcome on the new head is recorded
by strategy after this response; OK signals publication, not acceptance or
merge readiness.
