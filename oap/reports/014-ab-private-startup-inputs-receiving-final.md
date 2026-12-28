# OAP Coding Report — 014-ab

Identifier: 014-ab
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Accepted main SHA: 1c7b2e9befa17a2fb8aee8997f46dddc03910139
Round base commit: 908984c8166269e7d183e2299627d41353b89235
Transcript commit: 3a2300800ebe8bb88fba2dc048e71af8381fbe6a
Implementation head SHA: 7031bf6eb7e71d145e015a8cc76f32faaa4c3157
Report publication commit: SELF

## Acceptance evidence

1. PR 16 matched the exact prior report and accepted main. The authorized
   transcript contains the active pointer, final order, receiving index
   and accepted 014-aa resolution. Order SHA-256 `ea04889fc9fb01c8379a56792302de3f62dec36e4fd3e7880a2dd88d79432854`,
   index SHA-256 `a4b5c61bace0662d8d4c403d8752f6b0b61c2bbafab87fec69fb91497dc2b31f` and prior resolution SHA-256 `50c9ffebc21ab6f0102ca6320d7946374b2c5af45c0c7ab125d7b8f4443c1abc`.
2. Verifier v211 confirmed all eight absent preimages, regular modes and
   donor bytes, and exact product tree `c738aa15acd7346f970712c7fd3c88dd54a4c647`.
   Scoped Ruff and Git diff check passed. The inherited workflow blob is
   `505ed8f49d56d449fd17a0b591aad9d4147eebf8`. The protected answer fixture blob is `f3aa5abfb09f786d65827c33d2ac356ec62eb5ea`
   and the corrected CPU-v2 fixture blob is `c59be20d06a2efc493c856e0d0d7cc2c45cddd2d`.
3. Python 3.12.15 and 3.14.4 each passed all 60 ordered scoped cases across
   the four groups below, with zero skips. Fresh exact implementation
   collections matched both locked previews at 1,762 and 3,029 ordered
   unit nodes and 3,372 ordered integration nodes. All original nodes
   retained their relative order. The eight paths add 89 integration nodes.
4. This is the immutable report-only child. Expected-head publication
   and remote verification have a separate execution receipt. All five
   required hosted checks apply to this exact report head.

## Exact transfer

| Path | Git blob | SHA-256 |
| --- | --- | --- |
| `src/slaif_raggedized_helper/private_online_serving_job_batch_file.py` | `e88c1697c9428d8563902962636e14a8ea018096` | `62091a3476e16b1741d9ccff3b50b5062cf7a8883b07c6060550491d33b7e0c0` |
| `src/slaif_raggedized_helper/private_online_serving_job_inputs.py` | `50abc0f6e9068c613e959d372a48f894e9a793c6` | `876485e965900b0ca275c7d5050ccb8043f3efb3d799e571e8bd2ebbfe29a423` |
| `src/slaif_raggedized_helper/private_online_serving_operator_resources.py` | `9bf6952fa393019e9fba5f678db05f742cd9a82f` | `d0e1250ffb9ece15c4aea8672db0fdd377cf9191f8054f103bf2f6634c87ee22` |
| `src/slaif_raggedized_helper/private_online_serving_stop.py` | `2980f713bf2b7afc8bd31b00c45689f52922ded8` | `f5081708a6f77d4c1b14d7f09c9e34feb0713c36e0413053ac4522a98c8ce18c` |
| `tests/integration/test_private_online_serving_job_batch_file.py` | `bcbd71bcc178a1789bb1a0fceed079a0d47d1b4d` | `bdf5d6ebe2a2d7896f75a2a0ed1963f0f27022f4c7b1175af369a9e2275c15c4` |
| `tests/integration/test_private_online_serving_job_inputs.py` | `d9cd4e9601d9675f83317f3879f28172ff0e7dba` | `10a51cd469b396a7472d6772a6dd95837436e16641318260c5b49dc5c3623422` |
| `tests/integration/test_private_online_serving_operator_resources.py` | `585b986fc23f18150015d33a2c5cb4f5f95a7e59` | `67bd88d84491836f40437ef128de6f9fd80f3d2d8544663ce7cde013e8d66784` |
| `tests/integration/test_private_online_serving_stop.py` | `10ac2a5cf45f63ea19e062c79828383f857fddd3` | `b2713003f221337baaab35e715401cb27f9c48f01fdd83d73a28389a65314a00` |


## Scoped evidence

| Mode | Cases per version | Python 3.12 raw log SHA-256 | Python 3.14 raw log SHA-256 |
| --- | ---: | --- | --- |
| `approved-job-file-real-startup` | 8 | `b3bd9ddc23c4a9605d65669a2431feb5ccea09a2a1bc1449ed8018ca3bce80fc` | `da94ee730f3ac7dcb38c5bfe2119c5d2a5a72647866e611e4f3878122ce501c6` |
| `approved-job-real-startup` | 26 | `e9c0abb2d6fa9eab3231f26e47ff597f446b24a6cd4f76bc43e1894ff6e39b81` | `9970cdd8778ed6627dace1f10871ef0c16ee6d2e084ab09d4e826dcd8d803888` |
| `operator-resource-composition` | 9 | `782ba0a4217b47cd12d6d650a5dec1fc26ded147c899b17e9489b52eda8c70b1` | `b08d1c978fa750c1034df56aa9e386258fdff329ed98bf29595bc3f1309a93e3` |
| `stop-owner-real-process` | 17 | `1d0608b24811bf5b1fa6e07a409f883a8fb57fe71423458cd6298042d3533e69` | `625b4896548856e78944f58b8c813a6ab447d579b07ccf6b23f8d8b59bc23e4e` |


The checked batch file admits at most 5 MiB and 128 rows, with exact
raw bytes pinned by the independently supplied digest. The checked
reader uses one caller end and the closed decoder validates row and
model fields. Approval and association with selected startup belong
to the caller. The ordered job preparation preserves that end and the
exact admitted store roots. It binds the approved job, plan and
retained bundle to one expected snapshot and generation. The selected
loader owns current membership and COMPLETE evidence.

The startup preparation binds the loaded application, policy reader,
slots, unopened resident encoder and existing-store pair to the caller
under the original startup end. The stop scope owns the main-thread
SIGINT and SIGTERM dispositions. Its handlers set a local latch and the
existing serving loop owns the listener and accepted-turn cleanup. The
bounded synthetic cases preserve the prior dispositions, first applicable
interruption and resource closure.

## Exact proof

The regular proof is `/dev/shm/oap-014ab-native-coding.0Tg0qfxg/exact-implementation-proof.json`, SHA-256 `032013b63a5fb14782cf14d31b7a9ca0079d913cd349a47cdab1ff65a9b4ca5c`.
It binds the reviewed modes, exact implementation, ordered nodes and
raw logs. The synthetic subprocess fixtures use the existing private
placement, 120-second wall limit, 60-second CPU limit and 1 GiB
address-space limit on CPUs 12 and 13. Integration suite coverage in this
round consists of the scoped executions and exact full collection.

Configured forwarding, the single loaded configuration handoff, installed
resource authority and live qualification have separate scope. Root owns
strategic review and merge. Baseline NOT_RUN. DHA NONE.
