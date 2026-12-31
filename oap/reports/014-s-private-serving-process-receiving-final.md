# OAP Coding Report — 014-s

Identifier: 014-s
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Accepted main SHA: 1c7b2e9befa17a2fb8aee8997f46dddc03910139
Round base commit: e5b4d60142700e6c266b155e4bdb909cf68c4e91
Transcript commit: 36facbb79ec548c4fdcf202799fc0e5e2aabc6e6
Implementation head SHA: de769bf23169172a2c0d2ea7bead87c9d8fe3643
Report publication commit: SELF

## Setup and acceptance evidence

1. `gh pr view 16`, the open PR listing and `git ls-remote origin` matched
   the unique PR, the prior report head and accepted main. Run `52219632794`
   attempt 1 recorded all five successful jobs on the accepted 014-r head.
   The transcript contains the exact order, matching active pointer, reviewed
   index and prior resolution. The index SHA-256 is
   `f4eb5104a9daa81c90d28716bb9a3741d391a1b6020036d2a5840f3900f684e0`.
2. `/dev/shm/oap-014-verify-clean-receiving-transfer-v210.py` matched all 18
   prior identities, regular modes and donor blobs and confirmed product-only
   equality to `d9dad48f6a12529a6c08f2e8b3eafb392a190df1`. The carried
   014-r fixture retains blob `f3aa5abfb09f786d65827c33d2ac356ec62eb5ea`.
   Locked Ruff 0.17.4 passed on the 16 changed Python paths and
   `git diff --check` passed.
3. Both interpreters passed all 256 targeted cases with zero skips. The
   file-backed loopback witness loaded the owned private configuration,
   reached the actual listener and served two turns with the exact framed
   `200 alive` and `503 unavailable` responses. It verified that the two
   turns used the configured operation duration and the listener closed
   once. The retained configuration, listener and process cases exercised
   distinct accept and operation bounds.
   The retained revision cases exercised the exact input owner, deadline,
   bounded result and source ownership. Malformed configuration and route
   refusals retained their fixed results. Both the corrected staged withdrawal
   and existing final cutoff witnesses passed on the carried fixture.
4. This report is the sole report child. Five hosted checks and both complete
   product inventories on this exact head are the strategic acceptance gate.
   The reviewed preview collected unit partitions of 1,722 and 2,918 and
   2,648 integration cases per interpreter. Hosted verification on this report
   head is pending publication.

## Exact synthetic proof

From supervision each group used
`python3 -B /dev/shm/oap-014s-clean-receiving-proof.py IMPLEMENTATION LOG MODE --python VERSION --core-offset CORE`.
Python 3.12.15 used `3.12` on offset 6. Python 3.14.4 used `canonical` on
offset 7. The isolated withdrawal retries used offsets 28 and 29 with
idle sibling threads. Each group ran in a disposable archive under 120 s wall, 60 s
CPU and 1 GiB address-space bounds. The composed witness was loaded from
its reviewed fixture bytes only inside the disposable archive.

The first withdrawal attempts shared physical cores with concurrent collection
on SMT sibling pairs 6/26 and 7/27. The Python 3.12 test recorded a fixed
refusal in the earlier direct owner before staging. The Python 3.14 proof
ended with `SIGKILL` before a pytest summary. Both initial logs were preserved.
The table uses the isolated retries of the unchanged committed fixture under
the same resource limits.

| Witness | Mode | Passed per version | Python 3.12 log SHA-256 | Python 3.14 log SHA-256 |
| --- | --- | ---: | --- | --- |
| Configured entry | `private-serving-configured-entry-scoped` | 15 | `94186f04b3477e0bb11a638522b3d6addbc1ffdb37a886f4b60ef1a45b400ab9` | `d4cf141253fddaa514b53cf8660587138beef2c12c1a5a4a41bc7fc97fe37dc1` |
| Retained configuration, listener and process | `private-serving-configured-entry-retained` | 199 | `17fe20b16764b468a3448d0dfa059eb175a42217dfddf7acea5695346faaf077` | `658fecdb209e4aa5e8229124842e04291ddabe0b2c7b9394bc777200205719ce` |
| Real configured loopback | `private-serving-configured-loopback` | 1 | `fd85f9412c6a7050f56f00df35eb6b20e25b1cc0cb0dc1a95f0976c0fb3c4692` | `8a054ce50d1efe10a0b3a0cea95d12fc799f5b4c94cbd036c2eea4e60d6d3dbc` |
| Retained revision input | `private-serving-revision-scoped` | 39 | `b108708155f467d0a5e97cc2372f7a8d55f4ca536240f6f38219d5c12d4c98fa` | `268842ebde70a2e5351945cd7fab1637dd55d560200028446aa99f2711d089e4` |
| Staged withdrawal | `withdrawal-expiry-route` | 1 | `f4a93676c2c26d7799d9d2ea1a864153a36857517d3060f195809c33a572b110` | `68119afa93a6232fdb4fe30bc0951cb97f59b805c6480d0980c0c40e6d4445de` |
| Final transaction expiry | `withdrawal-expiry-final-cutoff` | 1 | `9a93c2ce60a2b63fa620a5a8ac089d29b3d2abfb3abc70aba9231ae7d15e5978` | `2e4ab6be2a4e331555169ac232146bea393e7ccb5eb7c96684d06aab09a436f8` |

## Scope and documentation

The transferred configuration schema and private listener guide document the
private process and its bounds. The operator command, later startup and
readiness facts, live qualification and release are separate. Publication is
confined to the existing development branch. Protected services, hardware and
the original checkout were preserved.

Baseline NOT_RUN. DHA NONE.
