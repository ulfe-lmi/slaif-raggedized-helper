# OAP Coding Report — 014-ac

Identifier: 014-ac
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Accepted main SHA: 1c7b2e9befa17a2fb8aee8997f46dddc03910139
Round base commit: af3cb6c6157c86eb3f3aa0daa45377a4d4f17001
Transcript commit: 6eca2e5bccf3008ab54c4bcf68601b96281c68aa
Implementation head SHA: e9f1cddd826ec736663d9423b4b98d3e4a128a61
Report publication commit: SELF

## Acceptance evidence

1. The sole wrapper recorded control consumption for 014-ac. The exact active
   pointer and final order matched the authorized activation. GitHub showed
   one open objective PR at the 014-ab report commit, the indexed main and
   five successful checks on that prior head. The four transcript files
   preserve the active pointer, final order, index and 014-ab resolution.
   Order SHA-256 `15a0272505e8bf711d73e7cbc8bb4592b6a885689cf596b0f9631bab3554bad9`,
   index SHA-256 `ac290758dc752d649e92ab53814987a461f5eba9ab3d47d40e046cfe75d78cee` and
   prior resolution SHA-256 `565aa697b53fdfe102ad36b406e3d0da58adb0da174d8a7d8c62af35d139bc95`.
2. The 14 regular and two absent preimages matched. All 20 stages in four
   donor commits matched the stage record and receiving index. The final
   files match the indexed regular mode, byte count, SHA-256 and Git blob.
   The implementation matches tested tree `d59f5be472f0bf7bc5273c0c3fd54f89fde78b46` outside
   `oap/`. With the prior `oap/` subtree, the product tree is
   `3eb876150d376e258d755880f9db533aaca92d3a`. Scoped Ruff and Git diff check passed.
   The retained answer fixture, CPU-v2 fixture and hosted workflow match
   blobs `f3aa5abfb09f786d65827c33d2ac356ec62eb5ea`,
   `c59be20d06a2efc493c856e0d0d7cc2c45cddd2d` and
   `505ed8f49d56d449fd17a0b591aad9d4147eebf8`, respectively.
3. Python 3.12.15 and 3.14.4 each passed all 19 indexed receiving cases
   with zero skips. Fresh collections matched the indexed counts and SHA-256
   digests on each interpreter. Every prior unit and integration node
   retained its relative order. The updated integration inventory added
   44 nodes, including the newly scoped cases.
4. This is the report-only child of the implementation commit. Publication
   and remote verification use the separate execution receipt.
   Five hosted checks on this exact report head remain required for strategic review.

## Request ownership

An answer staged for publication stays local until its own store settlement
confirms close. The bounded tests cover confirmed close, the original
deadline cutoff, settlement retry and pending-pair priority. A retry can
settle a pending pair for future work. Publication requires confirmation
from the request's own settlement. The policy-withdrawal test confirms the
generic refusal after staging.

The retained-span path uses current authorization and the original deadline.
The bounded tests cover release following successful settlement, cutoff and
a later retry after an earlier unconfirmed settlement. The configured
search tests carry the same caller-owned holder through startup, the process
and the actual connected request over synthetic loopback. The pending and
uncertain close cases preserve the caller's ownership across retry.

## Exact transfer

| Path | Git blob | SHA-256 | Bytes |
| --- | --- | --- | ---: |
| `src/slaif_raggedized_helper/private_online_answer_route.py` | `e4f7f7fb6f9aaedbe3a958852fd6135a76876ce9` | `52ae4e71614b1246ff3108100030a03f2d20c412e7e5dd34071a2ab2b5f69707` | 69,532 |
| `src/slaif_raggedized_helper/private_online_serving_answer.py` | `f0e02a7ae0a99e082ea379cdf2eb7a00f8e3de97` | `37f3064a9826003305c7a85f4d7a468efcfefa5a1d67fadc8014326bc13760dd` | 30,039 |
| `src/slaif_raggedized_helper/private_online_serving_connection.py` | `c6e45d66dbf2f73132eed6e63b1f51885dae8a75` | `f6bf88f22346e8959fb8022517051a801222fa50e483994a15dade33091c1205` | 41,483 |
| `src/slaif_raggedized_helper/private_online_serving_entry.py` | `3060980b1af444ea2f73214e05c480f660e90508` | `aee5b044441321960a01953784766a7c6c00ad0235611a6d9fab0e7b4054e0da` | 42,368 |
| `src/slaif_raggedized_helper/private_online_serving_process.py` | `016123d9f7c6b06eb1e0ddc4e33f5fc720c91d90` | `248550d66b10730d9a0a0fb0c9d36b283ef0cd1c5fdca3f5af3fcf3d6433bf53` | 16,623 |
| `src/slaif_raggedized_helper/private_online_serving_source_span.py` | `bb50c43a9e7b607db7433ac559b618518cf05504` | `7161cac10f20aa45ecb8a37eaec128fa37501d49b52fbc029788510cfab0097c` | 19,011 |
| `src/slaif_raggedized_helper/private_online_serving_stores.py` | `0bfe6f8905579d469b1263ca0373a1c5ebf2ce04` | `9f3454ec826b308ce3fb90f2fc63aede8d47ed31cf98f5bb148fe8808ae234f9` | 14,526 |
| `src/slaif_raggedized_helper/private_online_serving_turn.py` | `719e2902f554a9d358955d0df981a197941e2be0` | `e19529665719ea116812da91dace14eb0494df09e65cbda8dbf04170dfa42535` | 14,633 |
| `src/slaif_raggedized_helper/private_online_source_route.py` | `9f4f1d3eef32182324ce69adc4497510e4bc41ce` | `45f76f2dc7243f17a11b9236322d1c6dbb39574f2d43774cd234b6ce1720f049` | 29,236 |
| `tests/integration/test_private_online_owned_store_span.py` | `742bdf6eece95c76c58350172375af03fd39e4ca` | `dd2d4a671dd813817944c8fd7dad0e2a44abcbdb0e1bfe511ee604b7ae684b15` | 71,069 |
| `tests/integration/test_private_online_serving_answer_store_pair.py` | `c63882d27187317158c8efb2f771ed8132b6fa0d` | `399c43a8eb586e2c45bbed638c910ad716cdf5fc889c9774353b8201966ac472` | 86,347 |
| `tests/integration/test_private_online_serving_configured_search_custody.py` | `8c06533cdacfb5260a96049b1f073f5ac2585eaf` | `950ff93fbfcc5243b072aab94f280178ae6236e1b676aa124e176b60b5a7d9a6` | 29,253 |
| `tests/integration/test_private_online_serving_connection.py` | `e1a7cb3cf18af359b1c5e912df6320a9abda2fbf` | `7b4b7f70126ad1f9145563604c7927e05780a918b207ee46b5e28cbcab2e8353` | 97,397 |
| `tests/integration/test_private_online_serving_entry.py` | `55ff193e7f06af67cc7797c43eaa0be5c776ed3e` | `678e52c967384afd20ab8e4939c665f66816c6b64b06a897ea85453fa23147ed` | 155,528 |
| `tests/integration/test_private_online_serving_process.py` | `9606eeb9ec6c74fe1869c166027e63ac078f972a` | `8f582d6082d9e62d2171150be5a9906bf6050c51cb12c73785827af90374ca7e` | 48,468 |
| `tests/integration/test_private_online_serving_turn.py` | `acb8f9f1d20333af4c1dabd06814dad2ba235cdd` | `7df36c1c441b0e46bac127aedd22dc77bfaf74f2f1d523978310b2cb557ebbe8` | 55,259 |

## Local verification

| Collection | Nodes per interpreter | Ordered node-list SHA-256 |
| --- | ---: | --- |
| A | 1,762 | `135e0533f8586d8f50da24120d078e5aaa70a17d418d00e4d21800b19c39e3da` |
| B | 3,029 | `3090e4a28582389b95f0a022a1d6b894801c190a26ecfd910fd8ffe474e3c3fd` |
| integration | 3,416 | `5d6c58af2774754492a1004496f721a69da5577b53f55dce8efaac692a3a364a` |

The scoped checks use `ruff check --no-cache` over the 16 indexed paths
and `git diff --cached --check`. The two locked interpreters use
`python -B -m pytest -o addopts= -p no:cacheprovider` with private
`--basetemp`, `-v -ra` and the indexed receiving IDs. Slow nodes run
individually. The two unit groups come from `oap/bin/ci_unit_partition.py`
and use `--collect-only -q`, as does `tests/integration`. Each
invocation uses the dedicated receiving checkout as its source, CPU 2
for Python 3.12 or CPU 3 for Python 3.14, 120 s wall time, 60 s CPU time
and 1 GiB address space.

The round proof index SHA-256 is `3eaee314cc9b0183af30a923156d6735b5439289e89aee2d2340012afda0edab`. It binds the
exact commands, test logs, ordered node lists, transfer verification
and recorded retries. The prior-report helper compared the already
activated pointer against the prior round. The prior report was
independently verified using its GitHub commit, exact report bytes
and the historical pointer. Two preflight verifier retries corrected
tree reconstruction and path parsing. The first transcript commit
attempt required a per-command author identity. The retry used the
prior commits' published GitHub identity, verified against the
authenticated account.

## Documentation and limits

The order scopes documentation to this report. Configured answer and span
forwarding remain separate work. The verification used synthetic fixtures
and a controlled local loopback. Baseline NOT_RUN. DHA NONE. The original
checkout was preserved and PR 16 remains open for review.
