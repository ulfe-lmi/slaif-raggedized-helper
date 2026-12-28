# OAP Coding Report — 014-p

Identifier: 014-p
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Accepted main SHA: 1c7b2e9befa17a2fb8aee8997f46dddc03910139
Round base commit: ffcf5946b7e56dad0a30e8b45320bb1c7ba75048
Transcript commit: 0e47d30f835a5825f57118bac0be8cb624468ac5
Implementation head SHA: a09efe252c121ae66a8dfd594bf26dc1dc7e0334
Report publication commit: SELF

## Setup and acceptance evidence

1. `gh pr view 16`, the open PR listing and `git ls-remote origin` matched the
   unique open PR, its expected prior head and accepted main. The matched 014-o
   report had five successful hosted checks. The transcript is its sole child
   in this sequence and carries the byte-exact order, matching active pointer,
   receiving index and prior resolution. The index SHA-256 is
   `eb751a86ce73513d301e3f367d12d3d5fbd94210be5d68bb53e8a11e9c2f45e6`.
2. `/dev/shm/oap-014-verify-clean-receiving-transfer-v210.py` with the shared
   index, activated order and the above commit IDs confirmed the exact twelve
   regular files, prior blob identities, donor provenance and product-only
   equality to `03e38400601ebd3ede2a3859268917faa5f625e4`. The paths cover
   request head, input ownership, search compatibility, admitted search,
   response delivery and liveness/readiness. Locked Ruff 0.17.4 `check --no-cache`
   passed on all twelve paths. `git diff --check` passed.
3. The four exact-implementation runs below passed in private disposable
   archives. The composed socket case passed actual accepted input to the
   retained search owner, preserved request identity and the original deadline,
   recorded one application admission and delivered the complete staged HTTP
   bytes. Body-free liveness and unavailable readiness staged their fixed
   responses and left following bytes with the input owner. The inconsistent
   body observations produced fixed refusals with zero slot calls. Retained
   controls verified fixed refusal for shifted counts, a nonzero body-free
   prefix and a changed phase end, along with exactly one restoration attempt
   and completion withheld at the original deadline. The status tests covered
   partial handoffs, foreign ends and outcome faults before a complete stage.
4. The report is the sole report child. Strategic acceptance requires all five
   hosted checks and both product jobs’ complete ordered inventories on this
   exact report head. Hosted verification at this head is pending publication.

## Exact synthetic proof

From supervision, each invocation used
`python3 /dev/shm/oap-014-run-clean-receiving-proof-v210.py IMPLEMENTATION LOG MODE --python VERSION --core-offset CORE`.
`canonical` selects Python 3.14.4. The helper used one CPU core, 120 s wall,
60 s CPU and 1 GiB address-space limits per invocation. It added the reviewed
witnesses only inside the disposable archive after checking the exact committed
test preimages. Every run had zero skips.

| Mode | Python and core offset | Passed | Log SHA-256 |
| --- | --- | ---: | --- |
| `receiving-actual-input-owner` | `3.12` (3.12.15), 28 | 316 | `bd8cd14188168c0d282c5efbad0a23397aab988116e8625ba92e7b778c4e6127` |
| `receiving-actual-input-owner` | `canonical` (3.14.4), 29 | 316 | `7910d08fc58f40a4579140d91b23e4b35548a6e47e7558aec54e946be4de03ed` |
| `direct-search-and-status` | `3.12` (3.12.15), 30 | 5 | `0969c47bc504cd4f9fd7a21ad44e50205226172b23cab9836401eddf4c91f4ca` |
| `direct-search-and-status` | `canonical` (3.14.4), 31 | 5 | `19af770f480862db9dad297800a67ed5570fea3cb931061e664e949c73401c5c` |

## Scope and documentation

Software verification used synthetic fixtures and a local socket pair. The
order, index, resolution and this report document the exact transfer. The
normal guarded answer entry, original-source views, standalone private listener,
live qualification, hardware work and release remain separately scoped.
Publication is confined to the existing development branch. Protected services,
real data, hardware allocations and public exposure were preserved.

Baseline NOT_RUN. DHA NONE.
