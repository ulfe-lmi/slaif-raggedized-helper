# OAP Coding Report — 014-ag

Identifier: 014-ag
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Accepted main SHA: 1c7b2e9befa17a2fb8aee8997f46dddc03910139
Round base commit: f076546af7c50899c8ba02f1687e320d3b0466af
Transcript commit: 5681c1897c70b0298c424e3d808ad0deaeea8c74
Implementation head SHA: 6eb982eed81d265852d148f046f76d21c411e178
Report publication commit: SELF

## Acceptance evidence

1. The sole wrapper recorded control consumption for 014-ag. The dedicated
   checkout held the exact active pointer and one final order. GitHub showed
   one open objective PR at the indexed 014-af report commit and accepted
   main. The prior resolution binds five successful jobs on that prior
   head. The four-file transcript preserves the active pointer, final order,
   receiving index and prior resolution byte for byte. The order SHA-256 is
   `4b925dff315edd9683820ce64a8d46fd06dba5f7df3b19fa93111b33125023ce`,
   the index SHA-256 is `a86c3df62f302afc2a9e5f8d1b3757ce3c546b598472bcb7097702b5850dfe84`,
   and the prior resolution SHA-256 is `b99ca53bbef2186f0b7d8d0d2a3a698ba87935db04dadc6e1d63ce7c3db5f749`.
2. The 31 regular base preimages, six indexed absences and 68 stages from
   23 donors matched. Donor implementation parents and receiving stage
   chains matched the indexed preimages, including the two recorded
   differences. Every final path matched its mode, length, SHA-256 and Git
   blob. The sole product difference from donor tree
   `460451aa8e40c7b1f0666589b56314192b5df7a1` is the indexed workflow scalar.
   Substituting this round's base `oap/` subtree gives the product tree
   `e0dd2ff1468c04354338ca8f58e22dfdfa97134c`. The actual implementation tree
   `4ce89c93cf9e6e722701acc70c43dcf7ef4c1724` carries the four-file transcript.
   Scoped Ruff and Git diff check passed.
3. Both locked interpreters passed all 24 indexed receiving nodes with zero
   skips. All six fresh collections matched the expected ordered digests
   and counts. All 8,825 prior nodes retain their order and partition on
   each interpreter. Group A retains 1,762 nodes, Group B adds 13 and
   integration adds 144.
4. This report is the sole addition in the final child. The separate
   execution receipt records remote verification. Five successful hosted
   jobs on the exact report head remain mandatory for strategic review.

## Serving observations

The indexed API guide documents the search `retrieval_ms` and
`reranking_ms` stage durations separately from worker-reported queue and
compute durations. Retrieval ends at candidate projection and reranking
ends at the validated ranking. The durations use whole milliseconds. An
observed zero stays zero. A missing or invalid observation yields null
stage values, and empty search and authorized RRF-only degradation leave
the reranking duration null. The timing object counts toward the byte
ceilings.

For answered results, the guard measures the logical generation call,
including admitted retries, and the response carries the validated
same-request query and generation stages. Final release checks and HTTP
delivery occur outside those measurements. Valid input and output token
counts belong to the terminal Gateway response that produced the released
answer. Unavailable counts stay null, and observed zeros remain zeros.
No-answer outcomes leave usage and timings null. The bounded tests cover
same-request identity, exact wire ceilings, the attributable worker refusal
and the RRF-only path. The withdrawal tests observe the final policy check
under the same original operation end.

The checked chunk projection takes one fresh deep snapshot per public bind
or identifier operation. The evidence tests cover cutoff checks through
measurement and allocation boundaries. The answer disclosure instructions
require the evidence version for each fact and both cited values when
synthetic same-version sources disagree. The operator and socket tests
cover acknowledged work, orderly worker stop, retained cleanup ownership
and connected delivery with owned fixtures.

## Preimage and fixture proof

The partial search status report
`105545f3983825334ea471e005737a317f0495eb` remains PARTIAL. The
standalone bounded composition test records an assertion failure. For
`raw_snapshot_query.py` its donor-parent preimage
`2e7df1707daf7165eebd78e93519c79d6c475dac` differs from the receiving
stage `73d06f42035a02df8562da165b790ad5ef538c8f`. The latter comes from the
indexed query timing prerequisite. Joint tree `7de73a3bb7a8d606c9c2a4c3e7824c8a5c7b330b`
binds the partial donor postimage
`1f1532727774208676db06fffcfbc0b359e6a5fc` with both mandatory timing tests.
`test_rerank_normal_composition.py` binds blob
`fd0b5ef33eecb626cdf95da1f4a73761047a886d` and
`test_private_answer_query_durations.py` binds
`94509c8aed54b6194e99e2dc48f61a6c4cafc293`. The joint review records
70 distinct status and timing cases per interpreter. Both test blobs
match in the joint and receiving trees.

The final search timing donor
`8684c4999c6eb470bd79881fb69a82a161186c32` has `docs/api.md` absent in its
implementation parent. The ordered receiving preimage
`577134cdcfb8e4746944cf08967e5bbc56f61fef` matches the supplied 16,246-byte
preview. The resulting document changes only the search timing paragraph
relative to that preview.

The CPU-v2 fixture retains blob `c59be20d06a2efc493c856e0d0d7cc2c45cddd2d`.
The base answer-route test file is
`f3aa5abfb09f786d65827c33d2ac356ec62eb5ea` and the final postimage is
`de1e3a2d5d2e3be30cc79caab2cf7f60ede6b9a8`.
The UTF-8 bytes from `ast.get_source_segment` for the undecorated
`test_route_withdrawn_policy_after_staging_refuses_generically` match
SHA-256 `010867b4d634e59e623030d8f57830342b5443e5cff990d6ddfc513ccc6ab47b`
at the base, each indexed preimage and postimage, and the final tree.

The Product job allowance changes from 120 to 180 minutes on workflow
line 70. One byte changes at offset 2,616. The previous 3.12 job was
still in integration after 109 minutes. The archived groups for 144 added
integration cases took 1,313.65 and 1,224.39 seconds locally. The separate
499-case preview took 1,145.04 and 948.64 seconds locally. The elapsed
sums include setup in separate groups. Hosted duration remains unknown.

## Transfer identities

| Donor report commit | Indexed stages |
| --- | ---: |
| `07f986233c10ac68bc62e4b83483346da7a17481` | 4 |
| `105545f3983825334ea471e005737a317f0495eb` | 7 |
| `2417ed3cdb1423850faba3ae4b73db88a0c51f2f` | 1 |
| `34548b4ec67975258ddd7306679b301283d75c1d` | 2 |
| `45247bb4f9d84daa031913525830042738389b69` | 3 |
| `4dc85446956c766df1d328b1506cb443c83d1c7a` | 4 |
| `54292a0f3f279b60f66e021605a8f9e92e0cc163` | 1 |
| `5ea7a61523fcc96379643a9de40a457d904d9193` | 2 |
| `7aebf60800506db6c4c99c0c9c5a4d9d5b7ca9ec` | 2 |
| `7c2c55d449e170ecd48461fac74e799302cb3bcb` | 6 |
| `80b6825fd10f33c6facef316e4c8fea203901c01` | 1 |
| `82988e36020cefb76ed5f781a4c0e311074f5563` | 2 |
| `83aa2db9070c2ed61beba57df247cfc392faf1ce` | 1 |
| `8684c4999c6eb470bd79881fb69a82a161186c32` | 6 |
| `93891ce63a56368fcf7a8f3dca5690bf5b5c0930` | 2 |
| `97d2f5f247e0d02ae78fd3fdaf8d8345434127c6` | 4 |
| `cefa1c8b27dd21e4e5f8ce74fd3ff81d7dcc542f` | 1 |
| `e344df9b09443fbd4ad07965104cc50f1bd39e02` | 1 |
| `efeacd567c4fd0daf402fbf486fd5c63b5bf05ad` | 10 |
| `f0d4be3e34c6ee4cd54326b864a0790b702a3f59` | 3 |
| `f110fc05c36a928f015e6640f3bfd10a0da1b118` | 2 |
| `f5fce9ba24b042c8e2f887e9b2242c2edc0ef058` | 1 |
| `fdeb5674eb23b15e6cb42006e628e1ab6beb8e36` | 2 |

| Final path | Bytes | Git blob |
| --- | ---: | --- |
| `.github/workflows/oap.yml` | 14,236 | `7b11545dcaa9c75e4860ede9b835729fe522da20` |
| `docs/api.md` | 17,130 | `1f45de652fd665c592d9f86f046e0611daf9dbf6` |
| `src/slaif_raggedized_helper/evidence_pack_budget.py` | 10,777 | `d6b09bfd3c30ff5bccb985a06e37afa3cb00c17c` |
| `src/slaif_raggedized_helper/private_evidence_generation.py` | 30,015 | `e91f92026f8659181a680792bb56357c1d6765ae` |
| `src/slaif_raggedized_helper/private_evidence_pack.py` | 40,499 | `e05eb75e6b8e3c95a99e6c596224a61699c3755b` |
| `src/slaif_raggedized_helper/private_online_answer_owner.py` | 27,814 | `33e58bedd9499c1fb7739fff48feac7236fa7a04` |
| `src/slaif_raggedized_helper/private_online_answer_result.py` | 15,278 | `a35e7e3de94424270db5655ec1d7a0171405378c` |
| `src/slaif_raggedized_helper/private_online_answer_route.py` | 72,912 | `dac4cd7a7c2ec49d276a7e2c603873345c37318b` |
| `src/slaif_raggedized_helper/private_online_answer_wire.py` | 22,728 | `6d6b581ec4ae2c1bdb57ffb9730dbcca61cfd0d0` |
| `src/slaif_raggedized_helper/private_online_query_request.py` | 14,920 | `57d3a5ecb88cbd747feec620081da63630df8017` |
| `src/slaif_raggedized_helper/private_online_search_owner.py` | 21,413 | `0bfbae1c797ba98675fc4ecf9c9abe534dd5ea47` |
| `src/slaif_raggedized_helper/private_online_search_result.py` | 25,802 | `0b571e0e9aa5bd2c32e7c548400e321b59195927` |
| `src/slaif_raggedized_helper/private_online_search_route.py` | 39,260 | `6891630df38f12df13a3dee6e4da32926adc53a0` |
| `src/slaif_raggedized_helper/private_online_search_wire.py` | 21,716 | `563898ea75b16c044c13b487729649ca7a8f78d4` |
| `src/slaif_raggedized_helper/private_online_serving_connection.py` | 43,889 | `6ee64910f63c33b8b27cbfc8e7b2d7332e2a3a90` |
| `src/slaif_raggedized_helper/private_online_serving_operator_supply.py` | 14,125 | `3005655cbb05557f6488b8643b814300c22abc24` |
| `src/slaif_raggedized_helper/provenance_records.py` | 20,103 | `0edfdef4b621195bac7ba4ccf27ecc950ff083b8` |
| `src/slaif_raggedized_helper/raw_snapshot_query.py` | 57,192 | `1f1532727774208676db06fffcfbc0b359e6a5fc` |
| `src/slaif_raggedized_helper/rerank_local_transport.py` | 84,766 | `6100ff33b1c1684158b888892973753c272cd3a8` |
| `tests/integration/test_evidence_pack_budget.py` | 26,934 | `b69b20ea51f511f681f0f9cca1c996de9d537bd6` |
| `tests/integration/test_private_answer_generation_duration.py` | 9,002 | `c8c6f1e4abbf805500de7595b8149fcb69dc70e4` |
| `tests/integration/test_private_answer_query_durations.py` | 10,567 | `94509c8aed54b6194e99e2dc48f61a6c4cafc293` |
| `tests/integration/test_private_evidence_generation.py` | 45,137 | `9d3fd0b039f6fe8e88fbdbe325b6295477055ae6` |
| `tests/integration/test_private_evidence_pack.py` | 46,368 | `b2545c23d7257d0f05778574e87846e54e78bc12` |
| `tests/integration/test_private_online_answer_result.py` | 19,895 | `70ebeff9d72c35038223292c4ea9ffc44092bd28` |
| `tests/integration/test_private_online_answer_route.py` | 150,681 | `de1e3a2d5d2e3be30cc79caab2cf7f60ede6b9a8` |
| `tests/integration/test_private_online_answer_wire.py` | 33,949 | `7596ea632cf768d063aaac4dae20a3b032442ab5` |
| `tests/integration/test_private_online_followup_clarification.py` | 71,845 | `8ac3e807b4a6f2868d2f2e113aa561dc473209e6` |
| `tests/integration/test_private_online_search_result.py` | 61,287 | `2e103b2d0227a1934a6560a2dfdf4fa1c64d6608` |
| `tests/integration/test_private_online_search_route.py` | 123,136 | `41a0faa29e822bc2406d5481b1a5740d9eefdab2` |
| `tests/integration/test_private_online_serving_configured_answer_and_span_custody.py` | 57,568 | `5adbd811b758bda0aab5a319f629155eb01b1fa9` |
| `tests/integration/test_private_online_serving_operator_supply.py` | 48,681 | `a536c68eddd95694bcffc17093fa3e8818b90956` |
| `tests/integration/test_private_online_serving_rerank_process.py` | 18,472 | `70d1ea8f06d0feef6b71c051288842856d5c19f8` |
| `tests/integration/test_private_online_serving_resident_rerank.py` | 17,488 | `76b94c0ec482cc9adf170edbc1d4a762d4b6666e` |
| `tests/integration/test_private_online_serving_search.py` | 131,221 | `7de1a81fa4a65c911c80d9a72a30fe0e2354e71e` |
| `tests/integration/test_private_online_serving_supply_journey.py` | 20,487 | `2ea9155e51a2db53381d841edbd2ea6a0200e309` |
| `tests/integration/test_rerank_normal_composition.py` | 74,339 | `fd0b5ef33eecb626cdf95da1f4a73761047a886d` |
| `tests/unit/test_provenance_records.py` | 15,933 | `7b49490f6f3d1d710473acd59fbe0d5199da7441` |

All 38 final file modes are `100644`. The receiving index and local
transfer record bind each per-file SHA-256 and the full stage rows,
including the original preimages and their supporting proof references.

## Local verification

| Collection | Nodes per interpreter | Ordered node-list SHA-256 |
| --- | ---: | --- |
| A | 1,762 | `135e0533f8586d8f50da24120d078e5aaa70a17d418d00e4d21800b19c39e3da` |
| B | 3,049 | `8cda5be18b21a5cc5ec12d676ad900843ff05e68f851405c0bbb90633fe7fd00` |
| integration | 4,171 | `cb00f44af0a41a67d0807b8be3b98e9991f533c89c6d2a0260994c889456235d` |

Python 3.12.15 on CPU 2 and Python 3.14.4 on CPU 3 passed the indexed nodes
individually using `python -B -m pytest -o addopts= -p no:cacheprovider
--basetemp <private-scratch>/p -v -ra NODE`. Fresh collections use
`--collect-only -q` and `oap/bin/ci_unit_partition.py` supplies the two
unit groups. Every invocation uses the receiving source, private scratch,
a 120-second wall limit, a 60-second CPU limit and a 1 GiB address-space
limit. The scoped checks use `ruff check --no-cache` over the 36 Python
paths and `git diff --cached --check` over all staged paths.

The round proof index SHA-256 is
`b5739712c635146ae722db61131fa00970e4a59348b1669542972aa5e4c1f4c9`.
It binds exact commands, logs, collected lists, stages and retries. The
initial prior-report helper check stopped on the new active pointer.
Independent verification reconciled the prior committed pointer and report
topology. Two read-only transfer checks stopped on the parallel report
location and the four dependency paths. The verified retry accounts for
the parallel report receipts and those exact dependency blobs. After
the transcript commit, the first Ruff invocation treated the explicit
Markdown and YAML paths as Python. The bounded retry verified their
indexed bytes, ran Ruff on the Python files, and checked Git diffs for all
paths. Commits use the authenticated GitHub account’s existing public
commit identity through per-command settings.

## Evidence scope

Local evidence covers synthetic fixtures and the private test transport.
Real installation, physical hardware qualification and service readiness
remain unverified. Baseline NOT_RUN. DHA NONE. The original checkout was
preserved. PR 16 remains open.
