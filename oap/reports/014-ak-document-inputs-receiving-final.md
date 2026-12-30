# OAP Coding Report — 014-ak

Identifier: 014-ak
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Implementation head SHA: 2a285f356f17b72785a8ee98301e2dd2a1f07e27
Report publication commit: SELF

## Work and scope

The order `014-ak-document-inputs-receiving-final.md` transferred the reviewed private workflow from approved originals through Gateway annotation, verified COMPLETE readback, typed producer requests, publication, explicit snapshot selection and job inventory. Native PDF answers cite verified original page text under current permissions. Gateway access, routing, quota and accounting stay with the configured Gateway. The helper owns original evidence, reader permissions and citation checks.

- Accepted main `1c7b2e9befa17a2fb8aee8997f46dddc03910139`
- Prior PR head and receiving base `820871f09124a2dd6dd38f38aed7c9d1f778e467`
- Four-file transcript commit `245cc11a3d3ccbd943e505095e0ee80c5ec9939f`
- 28-path implementation commit `2a285f356f17b72785a8ee98301e2dd2a1f07e27`
- Tested product tree projected with the base `oap` subtree `17f8401f1ba89bfc9a6aa158c1a880df2d19f1f2`

## Acceptance evidence

1. The durable receipt identifies `014-ak` as consumed before wake. The dedicated checkout had the exact active bytes and matching final order. GitHub showed one open objective PR, with accepted main and the ordered prior head. The only working changes at start were the activation pointer and final order. The transcript preserves the order SHA-256 `fd611da6de9275ff1bd337d302dda67d784623f2bc0f8a233904d4df2ec9f117`, review index SHA-256 `9680f66adbb96e6ba344dc9b2d62f9335d1303f4c9c7511941a704bc36f56c24` and prior resolution SHA-256 `d333d5de2fc64982d66a8adf1290a8d084643a10bcda6dc7f079f466cb4f22a8`.
2. The document guard and Git checks verified 28 regular preimages or absences, all 35 stages from 20 report-only donors, and 47 repeated supplied inputs against earlier indexed stages. The two intermediate preimages for production and native readback matched the preceding indexed stage and their proof sources. The intermediate blobs were `e38a92a29de29f45642f5e253cb37b61ed8b1606` for `src/slaif_raggedized_helper/private_enriched_batch_production.py` and `300fb289b7a7fe1a32aaa05f92aa15348dae3c8a` for `tests/integration/test_private_native_batch_production.py`. All 20 reports were COMPLETE for local review. Final modes, byte counts, SHA-256 digests and Git blobs matched. Restoring the base `oap` subtree reproduced the tested tree exactly, including all paths outside `oap`. Ruff and Git diff check passed.
3. Both locked interpreters passed all 30 ordered cases with zero skips. Fresh unit A, unit B and integration collections matched the indexed counts and SHA-256 digests. Both legs preserved all 5,244 prior integration IDs in order, and integration added 200 IDs. Both native PDF demo cases also passed on each interpreter with exact citation, page anchor, offsets and literal excerpt in the transcript.
4. The transcript and implementation are direct children in the ordered sequence. The report is the sole addition in the final child. Post-push evidence belongs in the execution receipt. Five exact-head hosted jobs are required for strategic review.

## Verification

| Interpreter | CPU | Ordered cases passed | Skipped |
| --- | ---: | ---: | ---: |
| 3.12.15 | 2 | 30 | 0 |
| 3.14.4 | 3 | 30 | 0 |

| Ordered collection | Count on each interpreter | SHA-256 on each interpreter |
| --- | ---: | --- |
| Unit A | 1,762 | `135e0533f8586d8f50da24120d078e5aaa70a17d418d00e4d21800b19c39e3da` |
| Unit B | 3,284 | `04374143a58eaa54e5676cad260c9dd9999452eeab7c7b4ac2a7b8125b076c4e` |
| Integration | 5,444 | `863c200c2e40db70cd7509646ff06a0659078ca793ca8490415b6250d9213b42` |

The command records capture the locked interpreters, working directory, exact synthetic fixture paths, argv and receiving source identity. The existing `ci_unit_partition.py` selected both unit partitions. Each collection used `pytest --collect-only -q`. Each receiving ID ran separately using `pytest -v -ra NODE` under a 220-second wall bound, 150-second CPU bound and 1 GiB address-space bound, with isolated disposable scratch on CPUs 2 and 3. The application deadlines were retained. `ruff check --no-cache` passed for all 26 listed Python paths, and `git diff --check 820871f09124a2dd6dd38f38aed7c9d1f778e467 2a285f356f17b72785a8ee98301e2dd2a1f07e27` returned exit 0. Both legs completed on their first execution. The separate demo checks used the same bounds and captured output with `pytest -s -v -ra NODE`.

The initial log verifier flagged 6 passing test summaries because pytest included a second duration in clock format. The retained logs confirmed exit 0, one collected and passed case, and zero skips for each flagged node. The proof retains both the initial local-results.json and verified-local-results.json. No test rerun was needed.

The prior `014-aj` hosted run `52832025333` attempt 1 passed all five jobs. The indexed local review also covers 200 new and 31 inherited cases in affected modules. The corpus test uses fresh stores, and four heavy cases in the strategic review had a 95-second CPU allowance per case. The receiving proof uses the ordered local limits above.

The supplied synthetic Q6 retest accepted JSON mode over HTTP 200. The exact annotation fixture reached its 160-token limit and the helper refused the incomplete result. A separate diagnostic with compact references completed. Controlled fixture results establish local software behavior. Operational model qualification remains open.

The private proof directory `logs/recovery-1230/worker-24/014-ak` contains `transfer.json`, `proof-index.json`, `ruff.command.json`, the raw command and result records, ordered node lists, and logs. The proof index SHA-256 is `39fab6c466ce8b1321b233c372b96ce2a6fe4687b07d683e9802dfd21c36f39e`.

## Documentation impact

The document preparation guide records what an operator approves and retains, including the verified stores, journal, exact plan, native page pin, Gateway and count declaration, publication inputs and independently approved selection. The demo guide records both native PDF page cases and their transcript checks.

## DHA and boundaries

DHA NONE. Baseline NOT_RUN. The original checkout was preserved and PR 16 stays open. Synthetic development fixtures supplied local verification. Hardware, model parity, installed service qualification and deployment remain separate. The native text path covers the approved page extraction and reopening workflow.

The inherited workflow retained exact mode `100644`, blob `7b11545dcaa9c75e4860ede9b835729fe522da20` and SHA-256 `4cde1f3568ebe8f6159fe210b3d6241d890f323fa821f7dbff33a204fb9492d6`, with the 10-minute OAP and 180-minute Product allowances, commands and full test selection. The protected unit fixture retained blob `c59be20d06a2efc493c856e0d0d7cc2c45cddd2d`. The protected route fixture retained blob `de1e3a2d5d2e3be30cc79caab2cf7f60ede6b9a8`. In both the base and tested final product bytes, the undecorated `test_route_withdrawn_policy_after_staging_refuses_generically` source segment has SHA-256 `010867b4d634e59e623030d8f57830342b5443e5cff990d6ddfc513ccc6ab47b`.

## Donor identities

| Donor report | Implementation | Implementation parent | Result |
| --- | --- | --- | --- |
| `d18db68b98c6f88f62239b7e21f7e526e031b286` | `e944f2a7f9ac8d37aece6c30222e03378b8ece1b` | `0d8849cf7a35e70c7d06ea97d6548d0cb32a7ef9` | COMPLETE |
| `42bcd178d634204ff9626f53ea95ee0d9303aef9` | `5f001507e1c5e523fcbdf67ea53d9ece458060cb` | `0d8849cf7a35e70c7d06ea97d6548d0cb32a7ef9` | COMPLETE |
| `cd3c820be049d6785fa56b228106b28a4a0e0e2f` | `ea2bca9dbe1373db7ec43ba8ea7fe3ee6e64a1f2` | `0d8849cf7a35e70c7d06ea97d6548d0cb32a7ef9` | COMPLETE |
| `8874713476749cb35ee7dfcb3832e91f65213a88` | `05d3333ed27199a269b1f24b179d54edaec7abb8` | `42bcd178d634204ff9626f53ea95ee0d9303aef9` | COMPLETE |
| `4559d6b4d7546a7f71c6fbef347a0ab205386068` | `6f8d1a5370365f52b97a2e1c228ce64436a0f856` | `0d8849cf7a35e70c7d06ea97d6548d0cb32a7ef9` | COMPLETE |
| `9186c15d98fd446408c39acadeb28f764b980ce6` | `d0e8e2ac561c5ba5309d23d888cca59f3f0fc3ee` | `0d8849cf7a35e70c7d06ea97d6548d0cb32a7ef9` | COMPLETE |
| `5d31e63e4ce1071588d6c906b21fea76a87b9030` | `75902426c328d277bc75a64eebf6e29dc81d7f67` | `9186c15d98fd446408c39acadeb28f764b980ce6` | COMPLETE |
| `2d7262aa0940478c86e1443544116a83efff0974` | `92d494916783d265b366d001dea1f08dcbc90a1d` | `d18db68b98c6f88f62239b7e21f7e526e031b286` | COMPLETE |
| `80f437981f56fe4c7f5fec52e0c8934fa0fe948b` | `7e7bb9b519416557d43dd8c4751217f33beeaf5b` | `5d31e63e4ce1071588d6c906b21fea76a87b9030` | COMPLETE |
| `eba3bf4486e13c85537e12694d3452b713b6fa76` | `e68aa364e51db74b72bd9bc51cfa770be61ee3ed` | `d18db68b98c6f88f62239b7e21f7e526e031b286` | COMPLETE |
| `75e5f022db6ee0bc11aff28e38624fce51c0e845` | `082a84031842b4186ff08f93a8c4f7a0c74b1e20` | `80f437981f56fe4c7f5fec52e0c8934fa0fe948b` | COMPLETE |
| `f9a0ea413bc896c3f055be70b990fe3072d1ebf1` | `364ca431c0475f84d5708d1d4d7735f8d41392d2` | `75e5f022db6ee0bc11aff28e38624fce51c0e845` | COMPLETE |
| `86d58000db45d35f059b2e56326044887bffca22` | `bf0a1eac587b5562985b18783bb7c73ca44d47f1` | `f9a0ea413bc896c3f055be70b990fe3072d1ebf1` | COMPLETE |
| `61f016808837f19018084e132eda0f20a328b525` | `c27bc8d3b4d36ad98016b0eabe794822cac3834c` | `75e5f022db6ee0bc11aff28e38624fce51c0e845` | COMPLETE |
| `9f32549b4ab1f5baca03194b466c4e149921a15c` | `42502b336de47293e96eb99d61fe1809485a44fd` | `eba3bf4486e13c85537e12694d3452b713b6fa76` | COMPLETE |
| `42b305b0cb8afd8977b1ddc3272d7a570d6922a8` | `0171c47c99366343fa3b2288cbd6df48c07f9522` | `86d58000db45d35f059b2e56326044887bffca22` | COMPLETE |
| `95c83410ba90306a248c93101b6b347a18d5b1ac` | `43265cc2a15438a40fe84558b175924b348bacd9` | `820871f09124a2dd6dd38f38aed7c9d1f778e467` | COMPLETE |
| `53c0c56f2e7158b70fe122d25f8e8f1e9b46d155` | `d53cd4a3acfb88cf20c8fb74d7e8cd4ea0ab2499` | `42b305b0cb8afd8977b1ddc3272d7a570d6922a8` | COMPLETE |
| `b8fb655cd2bf466958124e48f747f18ca53071d1` | `b9e85537101ab330f63d20947a58cab2a8f84951` | `9f32549b4ab1f5baca03194b466c4e149921a15c` | COMPLETE |
| `ca8653c81ee4e4cfa66c546030620d5d51c9cacf` | `b3fcaf474c2e35e499e95aea744840e0a76ff363` | `8874713476749cb35ee7dfcb3832e91f65213a88` | COMPLETE |

## Final product blobs

All listed paths use mode `100644`. The stage ledger retains each intermediate identity and the repeated supplied-input references.

| Path | Git blob | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `src/slaif_raggedized_helper/private_enriched_batch_publication.py` | `fb3260bce6f99035dd232b50c167e0950fe2772f` | 13493 | `3f3f0cef41b7dccfd1369c3caa07f4a7ea5e69f2f294cbb121f1ad9d2d29f678` |
| `tests/integration/test_private_enriched_batch_publication.py` | `e88521a7ab678f39cc918db7883a0c9598d628c2` | 15381 | `810e681b0df3764a96eef12cc04f075a3321ea4286f82ac643c1b2fc80bb8bff` |
| `src/slaif_raggedized_helper/evidence_original_support.py` | `4ead808750a7d558692045caed3aea5111c93f0e` | 46708 | `9c569f3e8fdd8ff50b2623faf6a95a628627f7d4b19edf4d87636702da54c79e` |
| `tests/integration/test_private_online_serving_native_page.py` | `23db0e58fb0749af5a635a3f08f8edce4eadd2f8` | 35234 | `7258a76029bf50b3c0727f688536a1b69b355775b7c37611191b3f3871a7712d` |
| `src/slaif_raggedized_helper/private_evidence_generation.py` | `78a1d53b9e98cc6ad2206f93fd84ca6e768b8234` | 32119 | `afe35e6f502270bbd1bd510287d850a419e7c8315b676400a49665f3670d06c0` |
| `tests/integration/test_private_evidence_generation.py` | `0779dd56df46832d3431cca1102e78b834caf13c` | 51163 | `cc923fcb13dcc2ac38e91ae52c3bc7599edcdcea74aea5f32edef6ecb81316f0` |
| `src/slaif_raggedized_helper/context_resume.py` | `e039a65961046970edb796b660e325e9987fad0c` | 32029 | `3689c4a66d18da63dc9a533352cf7936b8af1b7111022f65a3e8cfcc0c452af3` |
| `tests/integration/test_contextualization_owned_resume.py` | `65bffdea6d7cd3d553e43dd3841c107cd7181320` | 44727 | `cb84ff013ca2cdb157120d1bc5064ffc3f8787e25547b1f8460e270a87765d7a` |
| `src/slaif_raggedized_helper/context_model_route.py` | `e07f02dcffe859bf3c7b71f9ad742c5e7dc4491b` | 14594 | `785e8b682b0264552b56cfc6d14f844295bb160758af037fabfddf69b282b6f9` |
| `tests/integration/test_contextualization_model_route.py` | `5ada364afe113f4f432c1c87118a278cfa08984e` | 37219 | `bd96d0acf69c6d11cd47bc5b0448c2b300ceea13086499be1a6a90cdbee6e0f1` |
| `src/slaif_raggedized_helper/private_online_serving_document_annotation.py` | `f741a8d95631a9be5d2ddfe20d6549b42dff6e20` | 12980 | `3fcbfa5daf06e4262dd5b502541668cff5bac6d3488a346798dc43af080cf39f` |
| `tests/integration/test_private_online_serving_document_annotation.py` | `79647225d4ff3702fbf4aa714a0fdae7c48c86a0` | 21139 | `def2704e3d9ced829038fa16bf5af2554e2be10d4f04ea88e7c028d04a390766` |
| `tests/integration/test_private_enriched_selection_journey.py` | `5f2568a18926035b3dbf00f7ea218e08ffe34058` | 6355 | `4b88dc852206e1b57ab3a5e8b3a7e7c98f764de03aacfce471b3f58763457c5b` |
| `tests/integration/test_private_native_annotation_journey.py` | `bd70d7116811ad3d35e64a857e3179473b927ae5` | 13285 | `66ef5531bd0af7cbee2c180433bb7959927e0dfe5b8a344ed09519860cd66bb7` |
| `src/slaif_raggedized_helper/private_enriched_batch_production.py` | `8663a12267eb89248b9c7280bc989bf69a6c8044` | 8111 | `45ff2c1d2252dc6fc8d60ee22e2c9eab09b14908bb029e28e14521d6eaa26ff2` |
| `tests/integration/test_private_enriched_batch_production.py` | `99c3eb58576307818914cc83fab5b908c9b94386` | 25255 | `06e6352a60c05cfe1e16b703761c8d3b18c95e5c80944c94cb383949216d3841` |
| `src/slaif_raggedized_helper/private_document_batch_owner.py` | `02ee73aa91d5c593a986287961440fa3bd6ff2e7` | 12290 | `5e2746f545cf173a83b62b16bb322a9aa42a39c54b974db71631d0fb94b9057c` |
| `tests/integration/test_private_document_batch_owner.py` | `d1e73360acdef711938953a6511dcb2d4d9bdf74` | 12415 | `124c2b82ca9c21bde6c21aa2dc5f877efcbc6343a73ad81475e82c56ff0e6876` |
| `tests/integration/test_private_document_batch_group.py` | `ae85eaa1e0a9941406eae53b2694260f990f102c` | 13576 | `1c2f6bc41d557391a7bfd94a051e1d0d9ee0d980a54d9dab75ffc3e471f6ac0c` |
| `tests/integration/test_private_document_operation_observation.py` | `f7f0a4a57deb356eec9e2863f30df63d6a4eb9d6` | 11347 | `a2932827ada2edc239a718072c245d272da7c042a8dda746f4560b5e3d0da62f` |
| `tests/integration/test_private_native_batch_production.py` | `997eabbca5c4851a34cb11a3776f46617fb339fe` | 19986 | `6461de420015107e4f252f5fd6fc92c11e740d797cf87ed624659c6d8373f714` |
| `tests/integration/test_private_enriched_corpus_publication.py` | `92882db3f7d4e27fdc7c739594c9c50a80759fbb` | 16720 | `baa88810d2cc7637f6233fb9bfbe185203223a5bd890cd317959d81748a879ff` |
| `src/slaif_raggedized_helper/private_online_serving_document_packet.py` | `bc75011461fda9d12294c8d35d6be2df8ef28195` | 7430 | `4fdbeca17e6523b535936b135e868a5f754f302cc1ab88b32c05b7910a5df84c` |
| `tests/integration/test_private_online_serving_document_packet.py` | `ff9d69ef6648e39b0948a527a13856c06d3bca32` | 10624 | `c51501ce89ed1e45ec105b8c932df18db25a6119a376c7680412d3d72a600c0f` |
| `src/slaif_raggedized_helper/private_online_serving_job_batch_wire.py` | `fa7fe53739f08fa18c1554697f3d5f09ea7eb138` | 3560 | `81b6321e6555aa7160e59e0599145c72275fb1543484340c053f29c19d2a54f3` |
| `tests/integration/test_private_online_serving_job_batch_wire.py` | `26a2be8bf2ab4c1381f9912c8e346c30a9084acd` | 9035 | `eada1875717756c003fa1c6e105f83362af7fd1d42858585869832858a173b36` |
| `docs/parallel/document-preparation.md` | `931cd466ed8ad26ec156181c04b5718cc6db80b2` | 13041 | `ce97ca1f0b3db22eb0168804179e4f3349e1fbd547e3a5a06568656376a57696` |
| `docs/parallel/text-demo.md` | `1903a6cc3d09ce0d39d40ddd753b725d556722c2` | 2241 | `e8cdcdf4ad4d3b3cf3837e1d9b3269c553dac6545b75b79f63cd43d62194c47d` |
