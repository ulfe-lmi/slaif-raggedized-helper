# OAP Coding Report — 014-af

Identifier: 014-af
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Accepted main SHA: 1c7b2e9befa17a2fb8aee8997f46dddc03910139
Round base commit: 73494d2c38401f891e517b295f91802679969c0e
Transcript commit: b918240f63d7b221d3f574ce68a2683ccb142f5a
Implementation head SHA: ea4521b6c384511af3632f6e8c357e5e3709a8e8
Report publication commit: SELF

## Acceptance evidence

1. The sole wrapper recorded control consumption for 014-af. The dedicated
   checkout held the exact active pointer and one final order. GitHub showed
   one open objective PR at the indexed 014-ae report commit and the indexed
   main. The four-file transcript preserves the active pointer, final order,
   receiving index and prior resolution byte for byte. The order SHA-256 is
   `97be040cf4d7fe8e8c519c85adee919aa0615571d6c2afd0692e3523077021b5`,
   the index SHA-256 is `a532f13714ce0ac5561a44718066838f81959372884003f59f6b3bf023586920`,
   and the prior resolution SHA-256 is `5543a90cd8e2f004384d663b0e70a6484313fd9f4a3f71e885e09c76795b9603`.
2. The six regular preimages, 21 indexed absences and 31 stages from 15
   donors matched. Each donor stage matched its own implementation parent
   and postimage, and each final file matched the indexed mode, length,
   SHA-256 and Git blob. The implementation matches
   `afc1deab0a4ec3814b16e9a8eaedd835e5a6b1d1` outside `oap/`.
   Substituting the prior `oap/` subtree reproduces that exact tree.
   Scoped Ruff and Git diff check passed. The protected answer and CPU-v2
   fixtures retain blobs `f3aa5abfb09f786d65827c33d2ac356ec62eb5ea`
   and `c59be20d06a2efc493c856e0d0d7cc2c45cddd2d`.
   The inherited workflow retains blob `0679cca88124db6d9bc4790cc9be76f4e249198b`.
3. Both locked interpreters passed all 21 indexed receiving nodes with zero
   skips. All six fresh collections matched the expected ordered digests
   and counts. All 4,791 prior unit and 3,661 prior integration nodes retain
   their relative order on each interpreter. Group B adds seven nodes and
   integration adds 366.
4. This report is the sole addition in the final child. The separate
   execution receipt records remote verification. Five successful hosted
   jobs on the exact report head remain mandatory for strategic review.

## Resident worker transfer

The pair framing tests cover the complete native ID rows, their order and
count identity, and a maximum pair whose ID reply exceeds ordinary framing.
The scoring tests cover bounded batches, native masks and finite raw scores
in wire order. The interrupted-forward test observes the original exception
and context unwinding.

The completion tests show scores waiting for physical completion. The
unconfirmed-completion and interrupted-turn tests show resident ownership
held until explicit caller recovery. The warmup tests cover a full native
batch and confirm that warmth requires normal completion. The handoff test
observes the exact original work object after acknowledgement and bounded
backpressure. The drain tests show readiness withdrawn and earlier delivery
and pending settlement still reachable. The worker tests cover warmup
before listener startup, acknowledged work, a bounded close retry, serial
turns and coordinated stop.

`docs/reranker.md` records the caller's duties for physical completion,
recovery, listener settlement and the device lease. The caller owns model
loading, readiness publication and consumer lifecycle. Completion
uncertainty requires withdrawal of serving readiness and explicit recovery
with a fresh bounded physical observer. Listener settlement and joining the
consumer precede closing the resident and releasing caller-owned resources.

## Transfer identities

| Donor report commit | Indexed stages |
| --- | ---: |
| `2a0c4e4ddd9eff30ed89f0b042537647860181cd` | 2 |
| `2fb3833d20f207b0fabeafc2b2ccf5ec9d91febd` | 1 |
| `334cf10e72e9f08794b77511454aa33bbf8380b6` | 2 |
| `3dd5b8b5f01187d353e6f584df49bebc78a8910b` | 2 |
| `4204c02d80483f9813e34f1b936908fc62b7581c` | 2 |
| `47f5be5aeef88fdece3c3eb09db5bb57ede327c2` | 2 |
| `5f50ac63db70a69dfb42f762e12d180f18011960` | 2 |
| `98fec6eb2c4192b5bb09a4a269bbc1f8ff3f30e9` | 3 |
| `a473c54140dc4329f7e4d616042a1d55df9ba541` | 2 |
| `c237eec8ff656618ffc9c4aac661493237070004` | 2 |
| `c331792fc7c929b33a7678cc086cb123b9ae61b5` | 2 |
| `c5626ef55d53eb9c35f79e5484c2bf9b21b33b56` | 3 |
| `e37aa9efa9ed619821606dd030b9f45d07bd9438` | 2 |
| `f7d57e36a7090f462c849053077324564c3d0e07` | 2 |
| `fe456f5ab9ec9d87a755918f0ef53f5b54c27462` | 2 |

| Final path | Bytes | Git blob |
| --- | ---: | --- |
| `docs/reranker.md` | 23,052 | `cef302cc011775c1588377b5911bef88e41729d3` |
| `src/slaif_raggedized_helper/private_rerank_forward.py` | 6,092 | `2fa1a086957fa47085b34e5ba8360de2176f8259` |
| `src/slaif_raggedized_helper/private_rerank_handoff.py` | 9,200 | `34e3a710d337f57b849bd00e0bc3a41ee197ef57` |
| `src/slaif_raggedized_helper/private_rerank_native_scoring.py` | 5,543 | `ccf1bf7e815b5ade94596618afc4d83d983ea8a1` |
| `src/slaif_raggedized_helper/private_rerank_operation.py` | 11,752 | `8679f26e7747890628c48e80ae01ad5ca18ed940` |
| `src/slaif_raggedized_helper/private_rerank_process.py` | 3,739 | `93b712d8a4ab92784b99fad8d0cb8c445344e268` |
| `src/slaif_raggedized_helper/private_rerank_resident.py` | 9,918 | `e63dd67b2bee936e9aeff4d1e33a0b9117d01c46` |
| `src/slaif_raggedized_helper/private_rerank_scoring.py` | 8,424 | `02fa1d42da78c833429e36b35406b68305e1ac45` |
| `src/slaif_raggedized_helper/private_rerank_warmup.py` | 4,262 | `d848bf8504f04a32f18d99af4b2022fa43ca3aaa` |
| `src/slaif_raggedized_helper/private_rerank_worker.py` | 8,043 | `c0c2673029b5272b52ea9e9e88ccdb6e11d2954f` |
| `src/slaif_raggedized_helper/rerank_local_transport.py` | 84,397 | `3916b82e98824a7a9387fbf5549840b2fd26ada4` |
| `src/slaif_raggedized_helper/rerank_request_ownership.py` | 31,362 | `9d2047da3807c4fbe8d16a8928ce1dc53478e4d1` |
| `src/slaif_raggedized_helper/tokenizer_session.py` | 11,960 | `10196d8d05415a7505c3e9e142d3c41efa6364b5` |
| `src/slaif_raggedized_helper/tokenizer_session_worker.py` | 1,888 | `9cbb46c39ea35dc069d75feed1ef4e332c4ce8e9` |
| `tests/integration/test_private_rerank_drain.py` | 8,912 | `1013c932f61fe78251cfd5680684b3b17f0be8d6` |
| `tests/integration/test_private_rerank_forward.py` | 14,214 | `015ab18b091997d0aecbed6c37f3f8939a281722` |
| `tests/integration/test_private_rerank_handoff.py` | 17,330 | `be0c26e9ce6b6d64c691462d20738fbf1b9d43ea` |
| `tests/integration/test_private_rerank_native_scoring.py` | 15,233 | `8bae36ff66b535e93dc220628bf23a7e6c0b9bff` |
| `tests/integration/test_private_rerank_operation.py` | 19,509 | `ce630b3f478fee7e61fda8d0ebfea3080ba6fb64` |
| `tests/integration/test_private_rerank_pair_ids.py` | 10,591 | `df31de32b7bce79bb7b13d479cfa0030057b19d1` |
| `tests/integration/test_private_rerank_process.py` | 13,794 | `34c8c7fdb4f817a140630a0ac9f344a94a37f6fc` |
| `tests/integration/test_private_rerank_resident.py` | 17,303 | `07f783702955fe84d3ef6c63f2370e824236eba2` |
| `tests/integration/test_private_rerank_resident_operation.py` | 14,681 | `29dd8ac8964b574871edacbbf3f31745ee9d4da6` |
| `tests/integration/test_private_rerank_scoring.py` | 15,723 | `735bdbacf3519c89470e21d4ce19772a7afa0856` |
| `tests/integration/test_private_rerank_warmup.py` | 12,748 | `bb4c99c8038b5ac8646e58899804da53a69347f6` |
| `tests/integration/test_private_rerank_worker.py` | 18,893 | `cd0a44f166794b0b1fed3874b931c6596abe21ec` |
| `tests/unit/test_rerank_request_ownership.py` | 41,137 | `9ad2f98f3e10a3b12535fcab033bb51cf00593e2` |

All 27 final file modes are `100644`. The receiving index and local transfer
record bind each per-file SHA-256 and the full stage chain.

## Local verification

| Collection | Nodes per interpreter | Ordered node-list SHA-256 |
| --- | ---: | --- |
| A | 1,762 | `135e0533f8586d8f50da24120d078e5aaa70a17d418d00e4d21800b19c39e3da` |
| B | 3,036 | `a63d790459d9733c33902c733a63e44f4f676ea86bdc3179ddb297ad609ed8f7` |
| integration | 4,027 | `49c5d596a49d92967b3e29f529bb49a4abf1d0e6993562dcf49ee4b087f3d317` |

Python 3.12.15 on CPU 2 and Python 3.14.4 on CPU 3 passed the indexed nodes
individually using `python -B -m pytest -o addopts= -p no:cacheprovider
--basetemp <private-scratch>/p -v -ra NODE`. Fresh collections use
`--collect-only -q` and unit membership from `oap/bin/ci_unit_partition.py`.
Each invocation uses private disposable scratch, 120 s wall time, 60 s CPU
and 1 GiB address space. The scoped checks use `ruff check --no-cache`
over the 27 indexed paths and `git diff --cached --check`.

The round proof index SHA-256 is `d29c93279474dedc9350d78ecefa80a78b2f929ef882adcba08681c98eb753c1`.
It binds exact commands, logs, collected lists, stage identities and
bounded retry evidence. The first local transfer check stopped before
staging because it compared the prior product tree with the report tree.
The bounded retry verified the correct product projection and prior OAP
subtree. Commits use the authenticated GitHub account's existing public
commit identity through per-command settings.

## Evidence scope

Local evidence covers synthetic fixtures and the private test transport.
Real installation, physical hardware qualification and service readiness
remain unverified. Baseline NOT_RUN. DHA NONE. The original checkout was
preserved. PR 16 remains open.
