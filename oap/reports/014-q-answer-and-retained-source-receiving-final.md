# OAP Coding Report — 014-q

Identifier: 014-q
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Accepted main SHA: 1c7b2e9befa17a2fb8aee8997f46dddc03910139
Round base commit: b1a5396cd6992ebbd6e5d24318f06c2686082645
Transcript commit: 5c7f5353dae23e5523fe66e796c63d2cc514ac01
Implementation head SHA: 994d1c5dfcc4980056348b712c953667e71e9359
Report publication commit: SELF

## Setup and acceptance evidence

1. `gh pr view 16`, the open PR listing and `git ls-remote origin` matched
   the unique PR, the prior report head and accepted main. The exact prior
   hosted run, `52204613773` attempt 2, had five successful jobs. The
   transcript carries the exact order, matching active pointer, receiving
   index and prior resolution. The index SHA-256 is
   `b32366cc213d4fba2917428ca256b90bc697dfcbeec3c537444cb1add56fbb89`.
2. The exact verifier matched all 14 regular files, prior identities and
   donor bytes to product tree `7c6882087214fd1ac76994f63659b05b9dc85d44`.
   The authorized invocation of
   `/dev/shm/oap-014-verify-clean-receiving-transfer-v226.py` (SHA-256
   `d7dd991f8c80268d71c4dea38d91bd0c8706a4a500c3d1358323cef6dbc3d968`)
   interpreted ten indexed `null` preimages as physically absent paths and
   checked four carried 014-p records against their exact prior bytes. Those
   records are absent from the prospective tree. The activation and index
   bytes match their shared originals. Locked Ruff 0.17.4 `check --no-cache`
   passed on all 14 paths, and `git diff --check` passed.
3. Both interpreters passed 268 targeted cases with zero skips. The accepted
   answer cases exercised the owned slot, exact bound handoff, original end
   and complete answered and insufficient responses. The policy-withdrawal
   test reached the real staged bytes and withheld the result and address
   publication. The cutoff test reached the final transaction boundary and
   returned the fixed 504. Retained source cases exercised revision provenance,
   metadata and exact span responses. Source and input refusals kept their
   fixed content-free outcomes. The isolated withdrawal tests used the
   unchanged original 30-second end.
4. This report is the sole report child. Strategic acceptance requires five
   hosted checks and both complete product inventories on this exact report
   head. Report-head hosted verification is pending publication.

## Exact synthetic proof

Each exact implementation test ran from supervision with
`python3 -B /dev/shm/oap-014q-clean-receiving-proof-v217.py IMPLEMENTATION LOG MODE --python VERSION --core-offset CORE`.
Mode names below take the `prospective-receiving-` prefix. Heavy nodes used
`--shard SHARD --shards 100`. Python 3.12.15 used core offsets 28 for owner,
views and refusal, 30 for withdrawal and cutoff, and 31 for address. The
`canonical` Python 3.14.4 owner, views and refusal used 29, and its route
and address cases used 31. The initial Python 3.12 cutoff child's log also
recorded a pass after its surrounding shell terminated. The table cites
its repeat with a completed wrapper exit. Each invocation used a disposable
synthetic archive and the existing 120 s wall, 60 s CPU and 1 GiB
address-space limits.

| Witness | Mode | Shard | Passed per version | Python 3.12 log SHA-256 | Python 3.14 log SHA-256 |
| --- | --- | --- | ---: | --- | --- |
| Retained source views | `source-views` | Full selection | 62 | `6868cd855d37a5bd73863bc868c78993cebefd024ebae734c91c469c21352f01` | `13de5e1fd1fb4e532ae4b4a72963f2a3d98975589c900dd084ac5664e074039b` |
| Guarded address | `address` | Full selection | 7 | `b4b4816300ee9f122f2d9ab1c8a226516badfff8810bb5d5bae16f0d3ac0b180` | `5dfe23448d2d5d4d17fb0160fd7a123e087f83ac6df176a6625e1819d1bac0ad` |
| Serving-input refusal | `refusal` | Full selection | 195 | `fc2407b5ee014bd138af10d1eb83d8ea37b55297f543d0705057a94c5b754cd7` | `50056c9372641279a6916a69e16a0c573657a320fc277e19a5280275a09a79fc` |
| Accepted answered result | `answer-owner` | `0/100` | 1 | `2710e2f549aa23317527af32ce2ab86757d624b8151a24fefafc44e3b2f46a9b` | `04e3588874f7ecdd56787c641eabda3e6db615f675bf8999bc59b7ebdb028cd7` |
| Accepted insufficient result | `answer-owner` | `1/100` | 1 | `2d697cf127b10aaba6bdb68b448407d5ba97c1e5d653b6bc2a6cd0cfc3a50350` | `9301d66f8923c493248449a421083aaca61e13019ace0b5bf5dffdcaa220ba00` |
| Staged policy withdrawal | `answer-route` | `3/100` | 1 | `6aca23426032a175c911b06460f70fc6da1a48b676f9b2f512d922d6f0fcb02e` | `54fac4dbcd065b27f806d4a6f1d1605f1d792d664d0f159dcb0559081533fd56` |
| Final transaction expiry | `answer-route` | `4/100` | 1 | `049cdf3b2a712716ebb8873e7be0dc09638844d76116994c95fafeb9f311ebe9` | `671bc47a4ededccb5b18cef7ffc0f6a596db31700258ab0bd12fafb0cff1767f` |

## Scope and documentation

The order, index, resolution and this report document the exact receiving
change. The normal serving connection and private listener, server-owned
search mode, runtime observations, live qualification and release are
separate. Publication is confined to the existing development branch.
The original checkout, protected services and hardware settings were preserved.

Baseline NOT_RUN. DHA NONE.
