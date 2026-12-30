# OAP Coding Report — 014-ae

Identifier: 014-ae
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Accepted main SHA: 1c7b2e9befa17a2fb8aee8997f46dddc03910139
Round base commit: fe49be977464a51e23c901bdf1ea59ef695a8e9a
Transcript commit: 3b0add17d6505b3a1c6abd8bd845814d575f9c32
Implementation head SHA: 244c08cb6148d73556bed7b36b1f2657e245c109
Report publication commit: SELF

## Acceptance evidence

1. The sole wrapper recorded control consumption for 014-ae. The dedicated
   checkout held the exact active pointer and one final order. GitHub showed
   one open objective PR at the indexed 014-ad report commit and the indexed
   main. The four-file transcript preserves the active pointer, final order,
   receiving index and prior resolution byte for byte. The order SHA-256 is
   `a3783398df631c4cba9765a85ced3618d9f65111b96b5096e595a2d2c673dc44`,
   the index SHA-256 is `1afa6cb2319d5124c4a90311a1dd49b25580c2ef5c84c2e90834bdb07dd4109c`,
   and the prior resolution SHA-256 is `d30e4c3b27e9ed219c1facd44701a739122caf70cab132933889cb16d3cef8b3`.
2. The two regular preimages, eight indexed absences and 19 stages from 12
   donors matched. Each donor stage matched its own implementation parent
   and postimage, and each final file matched the indexed mode, length,
   SHA-256 and Git blob. The implementation matches
   `5e2e7f6bd3315838f65b3b4641724fb214cafa69` outside `oap/`.
   Substituting the prior `oap/` subtree reproduces that exact tree.
   Scoped Ruff and Git diff check passed. The protected answer and CPU-v2
   fixtures retain blobs `f3aa5abfb09f786d65827c33d2ac356ec62eb5ea`
   and `c59be20d06a2efc493c856e0d0d7cc2c45cddd2d`.
   The inherited workflow retains blob `0679cca88124db6d9bc4790cc9be76f4e249198b`.
3. Both locked interpreters passed all 19 indexed receiving nodes with zero
   skips. All six fresh collections matched the expected ordered digests
   and counts. All 4,791 prior unit and 3,478 prior integration nodes retain
   their relative order on each interpreter. Integration adds 183 nodes.
4. This report is the sole addition in the final child. The separate
   execution receipt records remote verification. Five successful hosted
   jobs on the exact report head remain mandatory for strategic review.

## Checked launch and current observations

The prepared application and approved inventory enter the checked private
launch in the effective reranked mode. The launch tests cover health,
readiness, search, validated answer release, an owned literal span and
bounded follow-up outcomes using supplied history. The overlapping-request
test shows independent input bindings and diagnostics. The incompatible-mode
test shows refusal before owned work.

Current gateway and rerank readers admit exact approved bytes under the
original startup end, capped at 16 KiB and 32 KiB respectively. Startup
owners assess the records against their independently held scope and
readiness requirements. The absent-observation test shows configured
health and answer gating. The rerank attachment test shows the supplied
worker and qualification facts reaching the private preparation boundary.
The operator supply cases cover configured and caller-supplied inputs,
file readiness and unavailable input using the bounded test transport.

## Journal deadline observation

Run 52558220848 attempt 1 passed the three OAP checks and both ordered unit
groups. Python 3.12 completed all 3,478 integration tests. One Python 3.14
journal case failed with no verification marker. Earlier controlled-delay
tests showed that the time limit could expire before verification on both
versions. The actual hosted runner cause remains unproven.

The reviewed test-local clock reaches 50 ms at the observed callback,
commit return or verification return. The precommit case observes the
original journal revision, and both postcommit cases observe persisted
COMPLETE state. The commit-boundary test confirms verification stays
unreached when the deadline has already elapsed. The verification-boundary
test observes verification before expiry is reported. The implementation
uses the test-local clock only for these journal observations.

## Transfer identities

| Donor report commit | Indexed stages |
| --- | ---: |
| `03f1a2f1ce065c89202d6d0ea5d4761889197b29` | 2 |
| `2c3be9684de621d64d605ad819f1dc23fca049a2` | 2 |
| `2fa1828cefdbfcf3bed30c538cd4ed2741270350` | 2 |
| `4c042b781eb3b43e16af39e13794ed3a5c13ab7f` | 2 |
| `521a0e36bf8ffa854b1b144485622ada2564e2d1` | 1 |
| `61b067f8684d086fed9f5055ae732e51860018fc` | 2 |
| `840d404f678a3ff2f1d3fab7a9488496264a3c36` | 2 |
| `9e29ba3ae2ef329fa0da8b6d8101870dbeb0f1b3` | 1 |
| `b007963113572fefa09fe2b9dfc4e0f3d231e3de` | 1 |
| `dbc3601f720d9ccc7e63e75e24e69d244677fd1b` | 1 |
| `e9cc1584bd6ae5be4a6a95f68fa6c203e23b4b99` | 1 |
| `f39e19e2b19716016f3ea5fcf53bbb8d2fbefdbf` | 2 |

| Final path | Bytes | Git blob |
| --- | ---: | --- |
| `src/slaif_raggedized_helper/private_online_serving_gateway_current_file.py` | 3,530 | `c5b3c8b16af917419cae84c8edf36505049c9948` |
| `src/slaif_raggedized_helper/private_online_serving_launch.py` | 9,350 | `840f334d9d7616c4a146080fc45830f02ba08a1e` |
| `src/slaif_raggedized_helper/private_online_serving_operator_supply.py` | 9,929 | `1a8f6a1708515c03b19da9910b68e17c2d54f6ab` |
| `src/slaif_raggedized_helper/private_online_serving_rerank_current_file.py` | 4,723 | `3526bae7ab607a7a337cb1f0d4f0f71949ce8324` |
| `tests/integration/test_embedding_output_repair_composition.py` | 21,183 | `524bb1bd58c099e238edb71547ce5a21e5e7dfc5` |
| `tests/integration/test_private_online_serving_gateway_current_file.py` | 17,815 | `48f37eb9993aed7e214731c57fe3379327614cc4` |
| `tests/integration/test_private_online_serving_input.py` | 53,095 | `8411b1082cdcf53863fa78d2b9671b3397844424` |
| `tests/integration/test_private_online_serving_launch.py` | 68,554 | `da4b6ec1903dbc88a63e490fda03ef430a4a6be2` |
| `tests/integration/test_private_online_serving_operator_supply.py` | 36,311 | `c846fda0a484e4a22abbe74b881f56ca69aeee14` |
| `tests/integration/test_private_online_serving_rerank_current_file.py` | 14,216 | `ae1d13e9fc65d97855f5a0f9173b60c23df0f308` |

All ten file modes are `100644`. The receiving index and local transfer
record bind each per-file SHA-256 and the full stage chain.

## Local verification

| Collection | Nodes per interpreter | Ordered node-list SHA-256 |
| --- | ---: | --- |
| A | 1,762 | `135e0533f8586d8f50da24120d078e5aaa70a17d418d00e4d21800b19c39e3da` |
| B | 3,029 | `3090e4a28582389b95f0a022a1d6b894801c190a26ecfd910fd8ffe474e3c3fd` |
| integration | 3,661 | `8c60cc54e85e7217b1b7ded7f736b5a76098ba799dc2f0a8aa807fea356d95a0` |

Python 3.12.15 on CPU 2 and Python 3.14.4 on CPU 3 run the indexed nodes
individually using `python -B -m pytest -o addopts= -p no:cacheprovider
--basetemp <private-scratch>/p -v -ra NODE`. Fresh collections use
`--collect-only -q` and unit membership from `oap/bin/ci_unit_partition.py`.
Each invocation uses private disposable scratch, 120 s wall time, 60 s CPU
and 1 GiB address space. The scoped checks use `ruff check --no-cache`
over the ten product paths and `git diff --cached --check` at each commit.

The round proof index SHA-256 is `5b01b17e284d792bcbbaa05d9019d3fdf91b379cd70ed98ebe2c7b07e4ccc41e`.
It binds exact commands, logs, collected lists, stage identities and
bounded retry evidence. Two local validation attempts stopped before
staging while the checker was corrected for the order list and preimage
fields. The first transcript commit attempt required an author identity.
The bounded retry used the existing public commit identity after verifying
it against the authenticated GitHub account.

## Documentation and limits

The order scopes documentation to this report. The local proof used
synthetic fixtures and owned loopback. Live serving, hardware and the
five exact hosted checks remain pending. Baseline NOT_RUN. DHA NONE.
The original checkout was preserved. PR 16 remains open.
