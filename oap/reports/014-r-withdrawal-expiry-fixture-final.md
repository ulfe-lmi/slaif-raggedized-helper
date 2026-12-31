# OAP Coding Report — 014-r

Identifier: 014-r
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Accepted main SHA: 1c7b2e9befa17a2fb8aee8997f46dddc03910139
Round base commit: 3299b07bd678e11755f31c82ed91c038ecee0690
Transcript commit: 2bc2218b7c11882d3a4dc72d91ab7800ff1941c4
Implementation head SHA: eced8297268c0d560cf83d1c87b6d87a1418143f
Report publication commit: SELF

## Setup and acceptance evidence

1. `gh pr view 16`, the open PR listing and `git ls-remote origin` matched
   the unique PR, its prior report head and accepted main. Run `52212881686`
   attempt 1 failed the same later direct-record latch assertion on Python
   3.12 and 3.14. Both reached genuine staged withdrawal, the expected
   response refusal and the route policy observation counts. The earlier
   record’s first manual recheck observed a live-record decision and
   latched invalid, exposing the fixture’s assumption about elapsed time.
   Each hosted version passed 2,315 integration cases and both unit groups.
   The transcript holds the exact order, matching active pointer, reviewed
   fixture index and prior nonpass resolution.
2. The exact scope verifier confirmed one implementation path and the
   fixture preimage `522860c340b74800ba6f2ce270d466463a0cce37`. After the
   actual route, a scoped `ppr.time` monotonic proxy returns the direct
   record’s original `end` for its two manual rechecks. The test verifies
   both rechecks refuse before a selection read and the latch stays clear.
   It retains the stored end, exact counts, absent published address and
   slot assertions. The live route uses its independent original end and
   the process clock throughout. The fixture blob is
   `f3aa5abfb09f786d65827c33d2ac356ec62eb5ea`.
3. The focused cases below passed on both locked interpreters with zero
   skips. The existing final transaction cutoff witness retained its fixed
   504. Scoped and full collection Ruff passed with locked Ruff 0.17.4.
   `git diff --check` passed. Both full collections matched the prior ordered
   unit counts of 1,701 and 2,918 and integration count of 2,316, with zero
   added or removed nodes and all three hashes unchanged.
4. This report is the sole report child. Five hosted checks and both complete
   product inventories on this exact report head remain the strategic
   acceptance gate. Report-head hosted verification is pending publication.

## Exact synthetic proof

`/dev/shm/oap-014r-withdrawal-expiry-fixture-proof.py IMPLEMENTATION LOG MODE`
ran from supervision with `--python 3.12` (3.12.15) and `--python canonical`
(3.14.4). Modes below take the `withdrawal-expiry-` prefix. Route and policy
used core offsets 28 and 29. Cutoff used 30 and 31. Each targeted group ran
in a disposable archive under 120 s wall, 60 s CPU and 1 GiB address-space
bounds. Only owned synthetic fixtures were used.

| Witness | Mode | Passed per version | Python 3.12 log SHA-256 | Python 3.14 log SHA-256 |
| --- | --- | ---: | --- | --- |
| Staged withdrawal | `route` | 1 | `684a55424118a3e142117a806256390154f259f62784d428c928db282b6a872a` | `e2c7891d7017d47c4237ac43cf26efd48986b91a8346e1a4eb7e3c5d9b1267eb` |
| Final transaction expiry | `final-cutoff` | 1 | `74944121a924f6f1cdd3730fb5d8f5f4544bd2fc49a6db07d90bfab1477ab0d9` | `af7296df29e526aac1f2427b0eada71606edf95859e5e60f166a0cf297482f5b` |
| Policy request unit suite | `policy-rechecks` | 45 | `04e1be2e6b64b8a9ff03211f133ac2fcf3cc84318549e43c4c2dd5283f4ac47f` | `9c45050bb2cbf0b18b9454228c8c0e9cf4688c94daad726ca3c08375d241aa7b` |

`/dev/shm/oap-014r-withdrawal-expiry-fixture-inventories.py IMPLEMENTATION OUTPUT`
verified the complete collections using `--python 3.12` and `--python 3.14`.

- Python 3.12 collection identity SHA-256 `956c4e57b9f48ad2ab5d6a44b98716557d7c41b0f91f643990c63b5e887a717d`.
- Python 3.14 collection identity SHA-256 `596902469d0d528f6bc9792368ce76b65d0866a9d1ed9492e8aea022fa6440a9`.

`/dev/shm/oap-014r-verify-withdrawal-expiry-fixture.py` verified the shared
index and order, exact transcript and one-file scope. The prior nonpass
remains recorded. The private serving process is separately scoped.

Baseline NOT_RUN. DHA NONE.
