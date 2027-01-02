# OAP Coding Report — M001-a

Identifier: M001-a
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 118
Branch: oap/m001-security-traces
Base branch: main
Implementation head SHA: eecbc6402ce58f2e27013d7832f8f930a1c28278
Report publication commit: SELF

## Work and scope

The implementation commit above applies oap/orders/M001-a-security-traces.md
on 3123bb24d5ea125bb8ed13339fecccdd01b8483d. Its independently reviewed tree
dbc8cb779b5678716c45dd85559bc2a575a8b829 contains five guide changes plus
the supplied order, oap/maintenance/active and oap/reviews/M000-resolution.json.
Product behavior, interfaces, storage formats, tests, workflows and law are unchanged.

## Acceptance evidence

1. All five guide hashes matched. README links to docs/security-traces.md and
   test_checked_plan_rechecks_dispatch_authority at line 49 of
   tests/integration/test_private_online_serving_dispatch_withdrawal.py.
   The online owner enables require_dispatch_check. Generic generation defaults
   it off. The counter sees rendered bytes before the Gateway callback checks
   each attempt. Document withdrawal during first or retry counting yields zero
   Gateway receipts. Stable retry yields one. Both retry cases include a
   pre-send transport failure. The fixture retains principals, leaving reader-only
   withdrawal untested by these cases.
2. In tests/unit/test_derived_store.py:387–406 the fault-injection test
   test_final_directory_fsync_failure_may_commit observes refusal and a readable
   manifest. Members can precede a manifest and a failed unlink can leave staging
   files. Withdrawal, staged cleanup and historical copy retention have separate
   limits. The published-source journey supplies grants and rebinds builders.
   The overlap journey uses scripted replies. Literal span and scope assertions
   leave unchanged wiring and factual grounding unproven.
3. All local targets, line ranges and heading fragments checked successfully.
   STATUS retains dated baseline and tooling results, six navigation obstacles,
   both skims, the review queue and limitations. The LF pointer matched M001-a
   and the order matched the consumed receipt. Only the M000 resolution was
   added under reviews. Its hash matched.

## Verification

The following local checks passed during preparation.

~~~sh
python3 -B oap/bin/oap.py validate-order --repo-root . --track maintenance --source oap/orders/M001-a-security-traces.md
sha256sum -c <(grep -E '^[0-9a-f]{64}  ' oap/orders/M001-a-security-traces.md)
cmp oap/maintenance/active <(printf 'M001-a\n')
python3 -B oap/bin/check_state.py --repo-root . --track maintenance
python3 -B oap/bin/check_state.py --repo-root . --track product
git diff --cached --check
git diff --exit-code --cached b0c8b265 -- src tests/unit tests/integration
git write-tree
~~~

An inline python3 -B check resolved Markdown and HTML links relative to each
guide, checked tracked paths with git ls-files --error-unmatch, bounded line
ranges by file length and matched normalized Markdown headings. Source and
test inspection was local. No local product run or mutation exercise.

gh run view 53271894327 --json headSha,status,conclusion,jobs confirmed
success on all five implementation jobs. The supervisor verified checkout
0c1d97f61d0bc896dff5688f76be0adb127ac6a8 and all steps, with 129 OAP
tests per job and 5,933 unit plus 7,933 integration cases in each product
job on Python 3.12 and 3.14. The GitHub pull request API confirmed open
PR #118 at the implementation and base above before report publication.

## Documentation impact

README.md and docs/README.md lead to docs/security-traces.md.
docs/data-boundaries.md inventories sensitive flows and possible copies.
STATUS.md records measurements and open review questions.

## DHA and boundaries

Decision: NONE

No register change or new candidate. Product 014-am remains paused and
unresolved with its historical governance mismatch visible in the product
state check. No product signaling, private data, live models, GPU work,
service changes, deployment, release or merge.

## Limitations and remaining work

Synthetic results leave erasure, human auditability, legal compliance,
hardware qualification and release readiness unverified. Report publication
verification, report-head CI and strategic acceptance are separate gates.
