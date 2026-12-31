# OAP Coding Report — 014-b

Identifier: 014-b
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Round base commit: 1c7b2e9befa17a2fb8aee8997f46dddc03910139
Transcript commit: 60a5edc52e2109f80bd933f742d57febf32d0c55
Implementation head SHA: 4352ee51081bff20ad36d94bfbf06cd98ad7583f
Report publication commit: SELF

## Work and scope

Order 014-b (FINAL, PR mode AMEND_EXISTING_PR, unique PR 16) rebinds the
single selected-policy frozen dependency test anchor in
`tests/unit/test_private_policy_selection.py` to the reviewed shared
supplied-policy source already received by 014-a, keeping the byte-exact
guard intact at the reviewed source identity. GitHub was reconciled before
any mutation: `git fetch origin` then `git ls-remote origin
refs/heads/main` = `1c7b2e9befa17a2fb8aee8997f46dddc03910139` (the order's
exact round base, the merge of PR 15), `gh pr view 16` showed PR 16 OPEN
with head ref `oap/014-authenticated-answer-api` at
`ca906eed6b1aeba58d4fdecfc7c551fedb7a0053` (the order's exact open PR
head, the 014-a report SELF commit), and the previous exact immutable
report `oap/reports/014-a-online-admission-and-search-foundations.md` was
present at that head (implementation head
`663fc7db104addc84d52635ba8faff1bb692f3f1`). This round resumed the
already-consumed original control for 014-b; no control was replayed and no
FIFO reader was opened by this conversation.

The prior detached correction for this round was preserved in a detached
worktree and never pushed. Both preserved commits were re-attached to the
canonical branch without re-creation: the canonical working tree carried
only the pending transcript bytes (modified `oap/active`, untracked order
file), and their object hashes were verified equal to the transcript
commit's blobs before the duplicates were dropped and the chain was
fast-forwarded onto the canonical branch.

Commits on branch `oap/014-authenticated-answer-api` (unique PR 16, base
main):

- Transcript `60a5edc52e2109f80bd933f742d57febf32d0c55`, sole child of the
  014-a report head, changing exactly the strategic transcript:
  `oap/active` (`014-b\n`, blob
  `62714abb8032605861a0be48f22e7a803e959bc5`),
  `oap/orders/014-b-online-policy-evidence-anchor.md` (blob
  `9fddf6862a75e35b4081e7e3988d7d73d9e418fb`) and
  `oap/reviews/014-a-receiving-resolution.json` (SHA-256
  `0b9fda4fb156f985fdedb9669ad343d67cb98d6975b974879796427d453ae4f5`,
  matching the order's exact disposition binding and byte-equal to the
  supervision workorder copy).
- Implementation `4352ee51081bff20ad36d94bfbf06cd98ad7583f`, sole child of
  the transcript, changing exactly one line in
  `tests/unit/test_private_policy_selection.py`: the unique expected
  digest for `src/slaif_raggedized_helper/supplied_policy.py` rebound from
  `7e59a94b98ee9b58af53bd4f350b992dbb0b91c547fd428b31b43b7009927195` to
  `6371a24dc5c2231fe6ed1ad536b173d8959702a4864309e9a09f773d24d8510c`. The
  original complete test-file digest (preimage) is
  `c88323b595e785816f534110c04c99ceddded78b1b074ce60ff0017baacf1592` and
  the corrected complete-file digest (postimage) is
  `79caefd78f434b6e98ddcbd12edd9969e613bc5d16c506d095bd5ccd56344595`. The
  matcher code, CI workflow, test commands, required checks and all other
  frozen dependency entries are byte-exact unchanged.

Later work is the expected-head strategic development gate (independent
code review, the required hosted checks and the authorized expected-head
merge decision). This correction authorizes no model operation, release or
deployment; the later route, prompt and retained-source donors remain
separately reviewed.

## Acceptance evidence

1. Reconcile and transcript: exact main, PR 16 head and previous
   immutable report reconciled before any mutation (commands and values
   under Verification). The exact strategic transcript is one child of the
   previous report head, changing exactly the three ordered transcript
   paths with byte-exact content (hash evidence under Verification).
2. Test rebind: the reviewed source was independently hashed at the
   ordered new digest (`sha256sum src/slaif_raggedized_helper/supplied_policy.py`
   = `6371a24dc5c2...d8510c`); the preimage complete-file digest was
   verified at the base (`c88323b5...f1592`) before committing and the
   postimage after (`79caefd7...595`); the commit diff is exactly the one
   expectation line and the corrected test still checks all nine exact
   values through its existing single assertion loop.
3. Bounded verification: the existing fixed byte-exact test plus the three
   policy regression suites pass under the approved locked setup with all
   280 expected focused cases, zero required skips; scoped Ruff and
   `git diff --check` are clean (exact results under Verification).
4. SELF report: this report is committed as the sole child of the
   implementation head and the exact new PR head was reconciled before the
   original response; its full required hosted jobs remain the strategic
   review gate.

## Verification

Exact commands from the canonical repository root
(`/home/janezp/codex-work/slaif-raggedized-helper`), with
`strategic=/home/janezp/codex-supervision/slaif-raggedized-helper`:

```bash
git fetch origin
git ls-remote origin refs/heads/main \
  refs/heads/oap/014-authenticated-answer-api
gh pr view 16 --json number,state,headRefName,baseRefName,headRefOid
git hash-object oap/active            # 62714abb8032605861a0be48f22e7a803e959bc5
git hash-object oap/orders/014-b-online-policy-evidence-anchor.md
                                       # 9fddf6862a75e35b4081e7e3988d7d73d9e418fb
sha256sum "$strategic/workorders/014-a-receiving-resolution.json"
                                       # 0b9fda4fb156f985fdedb9669ad343d67cb98d6975b974879796427d453ae4f5
git merge --ff-only 4352ee51081bff20ad36d94bfbf06cd98ad7583f
sha256sum tests/unit/test_private_policy_selection.py
                                       # 79caefd78f434b6e98ddcbd12edd9969e613bc5d16c506d095bd5ccd56344595
sha256sum src/slaif_raggedized_helper/supplied_policy.py
                                       # 6371a24dc5c2231fe6ed1ad536b173d8959702a4864309e9a09f773d24d8510c
uv sync --locked
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
timeout -k 5 120 prlimit --cpu=60 --as=1073741824 -- .venv/bin/python -m pytest \
  tests/unit/test_private_policy_selection.py -q \
  -k test_frozen_dependency_objects_byte_exact --tb=line -p no:cacheprovider
timeout -k 5 120 prlimit --cpu=60 --as=1073741824 -- .venv/bin/python -m pytest \
  tests/unit/test_private_policy_selection.py tests/unit/test_supplied_policy.py \
  tests/unit/test_private_policy_request.py \
  tests/unit/test_private_online_operation_admission.py -v -p no:cacheprovider
uv run ruff check tests/unit/test_private_policy_selection.py
uv run ruff check src tests/unit tests/integration
git diff --check
```

- Reconciliation: `origin/main` = `1c7b2e9befa17a2fb8aee8997f46dddc03910139`;
  `origin/oap/014-authenticated-answer-api` =
  `ca906eed6b1aeba58d4fdecfc7c551fedb7a0053` before this round's push; PR 16
  OPEN, base `main`, head ref `oap/014-authenticated-answer-api`, head OID
  `ca906eed...`; the previous immutable 014-a report is present at that
  head and is preserved unchanged.
- Transcript byte-exactness: the canonical working tree's pending
  `oap/active` and order-file bytes hashed equal to the transcript
  commit's blobs (`62714abb...`, `9fddf686...`); the review copy's
  SHA-256 equals the order's exact disposition binding and the supervision
  workorder copy. The preserved detached chain
  (`60a5edc52e2109f80bd933f742d57febf32d0c55`,
  `4352ee51081bff20ad36d94bfbf06cd98ad7583f`) was fast-forwarded onto the
  canonical branch (`Updating ca906ee..4352ee5`); after the merge the
  working tree was clean and the postimage digest held.
- Negative observation (bounded): with the preimage test file (the
  `ca906ee` bytes, digest `c88323b5...f1592`) temporarily in place in the
  canonical checkout, the fixed anchor test fails exactly at the ordered
  assertion — `test_frozen_dependency_objects_byte_exact` fails on
  `src/slaif_raggedized_helper/supplied_policy.py` with the observed source
  digest `6371a24dc5c2...d8510c` against the old expectation
  `7e59a94b98ee...27195` (exit 1, one failed case; log 496 B, SHA-256
  `4a996b9fc2f2df97cf123d53e59cb9a8360280c31658b51d5f9fc524cf9f262d`,
  under `/dev/shm` scratch). The postimage was then restored and
  re-verified at `79caefd7...595`. Under the ordered 1 GiB address-space
  cap the default multithreaded OpenBLAS buffer reservation cannot start
  (the bounded test prints `OpenBLAS error: Memory allocation still failed
  after 10 retries, giving up` and exits 1 with no test output), so the
  single-threaded BLAS environment above is applied, the same pattern the
  014-a bounded runner used.
- Focused suites (bounded, postimage): `test_private_policy_selection.py`
  68, `test_supplied_policy.py` 124, `test_private_policy_request.py` 45,
  `test_private_online_operation_admission.py` 43 — total 280 passed in
  9.68 s, exit 0, with no skipped, xfailed, xpassed or failed cases and
  zero required skips (collection counts 68/124/45/43 sum to 280; log
  1070 B, SHA-256
  `92fa1d99efccaae515d31970d9e5898eab2b59144c2b2a0bd9d81d284d6f6cfe`).
  Each run used the existing isolated locked setup (`uv sync --locked`
  clean, checked 21 packages) and the private disposable `/dev/shm`
  scratch under wall 120 s, CPU 60 s and AS 1 GiB per bounded proof.
- Lint and whitespace: `uv run ruff check
  tests/unit/test_private_policy_selection.py` → `All checks passed!`; the
  full product lint scope `uv run ruff check src tests/unit
  tests/integration` → `All checks passed!`; `git diff --check` clean.
- Mock/live distinction: all cases are synthetic, offline and
  fixture-owned; no installed service, gateway access, model execution,
  GPU, real corpus or protected resource was touched. These results are
  local fixture-only findings, not installed-operation or real-route
  qualification.
- Hosted checks at the new head are read from live required-check policy
  by the strategic expected-head path; this report does not certify this
  report commit's future push or checks. A separate post-publication
  receipt records the observed remote state.

## Documentation impact

No documentation path is changed: the historical 009-ac provenance and the
previous 014-a report are preserved, and the order requires no product
documentation update for this exact test rebind. The byte-exact guard
stays intact at the reviewed source identity; baseline remains NOT_RUN.

## DHA and boundaries

Decision: NONE; no critical append was ordered and no consequential D1
candidate is reported. Preserved resources: the locked virtual
environment, all unrelated worktrees and lanes, the detached worktree
holding the preserved commits (read-only), prior reports, reviews, the
009-ac freeze history and all other frozen dependency entries. No merge,
auto-merge, release, tag or deployment was performed; no other objective,
consumer or model/provider/profile change was started.

## Limitations and remaining work

The full required hosted jobs on the exact new PR head remain the
strategic review gate and are NOT CERTIFIED BY THIS CHECK; this report
certifies only local bounded evidence observed at the implementation
head. The `/dev/shm` proof logs are ephemeral; their sizes and SHA-256
values are recorded above and the proofs re-run exactly from the committed
tree. No scope deviation or skip occurred in this round.
