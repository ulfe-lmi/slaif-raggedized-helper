# OAP Coding Report — M003-a

Identifier: M003-a
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 120
Branch: oap/m003-policy-snapshot
Base branch: main
Implementation head SHA: c595387bdb7f34da2d64ffc8e0f21c0c30e3c5ef
Report publication commit: SELF

## Work and scope

The single implementation commit applies oap/orders/M003-a-policy-snapshot.md
on 41eb76c835f358b4b9542de95e6ebceb03960326. Its reviewed tree is
5977479578d0dc562d5e277bcf9db0614c9235ba. The nine files comprise the
order, oap/maintenance/active, oap/reviews/M002-resolution.json, three
source modules, one new unit test file and two guides. External policy
formats, public behavior and existing tests are unchanged.

## Acceptance evidence

1. All four initial source and test hashes matched the order. Before
   source edits, tests/unit/test_private_policy_snapshot.py passed 14
   cases on both interpreters. The frozen 145-line SHA256 was
   a3c39062af15abd128d33cc6af3475a45698b98aad1c74c8409c02a0bd3a72c5.
   Independent review found those checks alone could miss a shared
   refusal class. A separate class identity and module check was appended
   with the original prefix intact. The final 151-line SHA256 is
   52151e353b6a41e248fb8fd7b2af2549b2a909f8faa1b3df94a50ad0656e5666.
   All 15 passed first against an archive of the unchanged base, then
   against the candidate on both interpreters. The existing supplied wire
   fixture and real decoder carry č, š and ž. The real selection parser
   refuses NaN and duplicate generation keys beside a valid control.
   Other checks cover fresh copies, recomputed identity, principal mismatch,
   exact types and subclasses, absent and empty restrictions, detached
   mutation, suppression and reconstruction failure before ID comparison.
2. In src/slaif_raggedized_helper/private_policy_snapshot.py lines 10–61,
   five functions rebuild and verify policy, locate the principal, bound
   grants and restrictions, and compare the detached grants. The retained
   objects can change without a recorded ID change. Rebuilding isolates the
   policy and a second grant comparison catches changes during observation.
   private_online_query_authority.py and private_policy_pin_eligibility.py
   pass their own collaborators and refusal types through the original
   signatures. The local _bound_grants delegates with the local
   _bounded_admission. A counting test observes each call. Normalizing the
   refusal name gave equal AST bodies for all five rules in both original
   consumers. Remaining definitions matched their original trees, including
   clocks, borrowing, selection, operation and scope checks.
3. Source and test references include direct imports in evidence authority,
   pin helper calls in evaluation, ranking and hybrid search, and the counted
   pin reconstruction in retained request query. All keep their local entry
   points. No existing test file changed. Strategic inventory comparison
   found 15 additions and zero removals. The guide links both consumers
   and their shifted checks. Local targets and line ranges were checked
   across 64 guide and 41 status links.

## Verification

Synthetic Python 3.12.15 and 3.14.4 runs used the local CPU-v2 and native
fixture settings. The focused run on 3.12 passed 313 cases with the initial
collection. The appended test passed in the separate 15-case run. Python
3.14 passed 314 cases in the focused run. No skipped cases. The initial
3.14 run warned about a relative interpreter prefix. Later invocations
used the canonical absolute path.

~~~sh
export PYTHONPATH=$PWD/src OPENBLAS_NUM_THREADS=1
opts=(-B -m pytest -o pythonpath=tests/unit -p no:cacheprovider)
testfile=tests/unit/test_private_policy_snapshot.py
python "${opts[@]}" "$testfile" --tb=short
python "${opts[@]}" "$testfile" tests/unit/test_{private_policy_pin_eligibility,supplied_policy_wire,policy_selection,private_policy_selection}.py tests/integration/test_{private_online_query_authority,private_online_retained_request_query}.py --tb=short
head -145 "$testfile" | sha256sum
sha256sum "$testfile"
ruff check --no-cache src tests/unit tests/integration
python -B oap/bin/check_state.py --repo-root .
python -B oap/bin/check_state.py --repo-root . --track maintenance
git diff --cached --check
git diff --cached --name-status tests
git write-tree
~~~

In separate Python 3.14 processes an in-memory copy of the shared module
used admission.policy.policy_id in place of snapshot.policy_id, or tested
only candidate is None. The first variant failed both consumers at line 67
and the second failed both at line 129 because the expected refusal was
absent. A third process aliased the pin refusal to the query refusal and
failed at line 149. Each process used pytest.main with the unit path,
cache disabled, the new file and --tb=short, selecting respectively
-k reconstruction_checks_actual_identity, -k detached_grants_revalidated_each_time
and -k refusal_classes. No variant was written to product source.

Ruff, both state checks and whitespace passed. The product state still
reports its historical governance mismatch. The maintenance state matches.
The GitHub pull request API confirmed open PR #120 at the exact base and
implementation above. The implementation check used
gh run view 53318472905 --json conclusion,headSha,jobs and confirmed five
successful jobs. Strategy verified the hosted checkout
2d1a714aa62e402d3ede833f4443eb0c35c5bdf7 and all steps, including 129 OAP
tests per job and 5,948 unit plus 7,935 integration cases in each product job.

## Documentation impact

docs/security-traces.md follows one policy check to both callers and the
test boundaries. STATUS.md contains the supplied checkpoint and separates
M002 withdrawal on an existing admission from fresh request evaluation.
Python 3.14 using the recorded tracked-file method measured 348 source
files, 139,281 lines, 2,284 module-level functions and 69 identical AST
groups covering 186 functions. Tests measured 754 files, 341,663 lines,
9,842 functions and 307 groups covering 1,037 functions.

## DHA and boundaries

Decision: NONE

No register change or new candidate. Product 014-am remains paused.
No real records, GPU work, external models, service or settings changes,
product signals, release, deployment or merge.

## Limitations and remaining work

The strongest objection is extra indirection. Each wrapper adds a call
frame and the five wrapper pairs still match in the AST count. Preserving
local collaborators and distinct refusals keeps existing callers observable
while reviewers can check each rule once. Source shrank by 31 lines.
Synthetic coverage establishes neither hardware qualification nor continuous
access monitoring. Report verification, report-head CI and strategic
acceptance remain separate gates.
