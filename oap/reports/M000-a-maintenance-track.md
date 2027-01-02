# OAP Coding Report — M000-a

Identifier: M000-a
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 117
Branch: oap/m000-maintenance-track
Base branch: main
Base commit: b0c8b26591d78d60ea617eb49a1a0c84ed5240c7
Implementation head SHA: e654f6a95ffa6de3a46f36b68c3b3a9aa1df0c91
Report publication commit: SELF

## Work and scope

The implementation commit includes the strategic order
`oap/orders/M000-a-maintenance-track.md` (SHA256
`c206edb88e43fc95a520d1923631be492a95e613441dcfb49cfb1422a3ffdd22`)
and `oap/maintenance/active` unchanged. The other four paths are
`oap/bin/oaplib.py`, `tests/oap/test_maintenance.py`, `docs/OAP-RUNBOOK.md`
and `oap/governance/MANIFEST.json`. All six matched the independent review
digests before and after the implementation commit.

## Acceptance evidence

1. Explicit `--track maintenance` selects validation, publication, inspection
   and report verification. The dedicated runtime must match. The synthetic
   CLI and runtime tests cover operation selection, duplicate fields, nonfinite
   input, authority types and the explicit human-stop gate. Default product
   inspection still selects 014-am, including in a disposable depth-one checkout.
2. The maintenance tests exercise dry-run, partial and identical publication,
   immutable bytes, exact LF, current and base hashes, unique PR, open OAP
   exclusion, continuation from a verified SELF head, prior live merged and
   abandoned dispositions, and report-only parent and activation checks.
   The stale-checkout test reproduced a missing refusal with a matching open
   PR before correction. It now confirms recovery without republication.
   The test with 101 historical product PRs leaves maintenance independent.
3. Four product characterization tests passed before helper edits at helper
   SHA256 `74aa59ae22d6937012fbcf7068eb3582de248fa98b231f023cdd89c113610058`.
   Their unchanged source prefix hashes to
   `06faba80af6233979318a79fcb607dce04483eda36e5a86bfe93140010f430e5`.
   Cases include malformed IDs, č š ž, NaN, duplicate metadata and type
   distinctions including a string subclass. In five separate disposable helper
   copies, each single omitted check produced exit 1 and one missing-refusal
   failure with unchanged expectations. The cases were implementation pointer
   equality (`test_implementation_pointer`), product pointer coverage
   (`test_implementation_product_change`), product review coverage
   (`test_product_resolution_is_reserved`), live merge identity
   (`test_resolution`) and base digest equality
   (`test_activation_digest_and_report_binding`).
4. The runbook gives the isolated supervisor procedure and two reviewer
   commands. The maintenance check validates activation hashes against the
   original base. The updated manifest has SHA256
   `3aa31706f3fe90fc442a8249334a9a7de61d8af539252cae93ac2ae4c6edbc5c`.
   The order retains its original governance digest.

## Verification

- `python3 -B -m unittest discover -s tests/oap -p test_maintenance.py`
  passed 21 tests on the final candidate.
- `python3 -B -m unittest discover -s tests/oap` passed 129 tests in
  91.419 seconds. An earlier run overlapped edits and recorded a stale fixture
  hash and a disposable transport timeout. The stable rerun passed unchanged.
  Existing diagnostic tests emitted resource warnings.
- `python3 -B oap/bin/check_state.py --repo-root . --track product`
  and `python3 -B oap/bin/check_state.py --repo-root . --track maintenance`
  passed for 014-am and M000-a. `git diff --check` and
  `git diff --cached --check` passed.
- `gh run view 53252396629 --json headSha,status,conclusion,jobs`
  confirmed success for all five implementation jobs and their steps.
  The PR merge checkout was `26ba03d06ab6c5046b536fcfdaaf199ddf218745`.
  Strategy independently reconciled 129 OAP tests in each job, plus 5,933
  unit and 7,933 integration tests in each Python 3.12 and 3.14 product job.
  Live GitHub PR and ref inspection confirmed the unchanged open PR, base
  and implementation head before report publication.

## Documentation impact

The runbook records bootstrap, numbering, branch and pointer conventions,
runtime selection, one-use locked control and response receipts, recovery,
common refusals and review commands. No product client changes.

## DHA and boundaries

Decision NONE. No critical append or new D1 candidate. Product 014-am remains
paused and unresolved. Only disposable synthetic fixtures and authorized
repository operations were used. No live product signaling, GPU, model,
real data, service change, release, deployment or merge.

## Limitations and remaining work

Report-head publication evidence and checks belong in the separate receipt
and strategic review. Development acceptance and human gates remain open.
