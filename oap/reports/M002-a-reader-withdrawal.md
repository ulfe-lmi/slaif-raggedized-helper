# OAP Coding Report — M002-a

Identifier: M002-a
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 119
Branch: oap/m002-reader-withdrawal
Base branch: main
Implementation head SHA: f28a708fb5057b3488500d3b4451717d7802c595
Report publication commit: SELF

## Work and scope

The implementation above applies oap/orders/M002-a-reader-withdrawal.md
on fb1c952f7894089ab8cd18c345bcaf37a88bf844. The reviewed tree
d12972e500340b95e99f121fcab432a5ddbb7200 contains the two integration
tests and two guides below, plus the supplied order, oap/maintenance/active
and oap/reviews/M001-resolution.json. Product source, policy format,
workflows and limits are unchanged.

## Acceptance evidence

1. In tests/integration/test_private_online_serving_plan_withdrawal.py
   lines 52–85, independent test framing reproduces the original policy
   bytes. The reader cases change the answer principal’s version from 1
   to 2. Strict byte pairing observes just 0x31 to 0x32. Identity, verifier,
   operations, corpus, labels, other principals and all document pairs
   are reused. The selected snapshot, source and revision stay fixed.
   Installation succeeds. Document withdrawal retains its original pair
   removal assertion. Collection preserved all five IDs and added only
   reader-first-count and reader-retry-count.
2. In tests/integration/test_private_online_serving_dispatch_withdrawal.py
   lines 48–79, 143–159 and 192–327, the indexed hit and pre-exposure
   approval precede withdrawal. Counts, transport calls and Gateway
   receipts were 1/0/0 on first-count and 2/1/0 on retry-count for both
   kinds of withdrawal. The first retry-path transport call fails before
   sending. Each changed selection yields "dispatch check refused", exact
   HTTP 500 route-internal bytes, no registration and full cleanup. Stable
   retry yields 2/2/1, an answer and registration. The counter sees the
   rendered prompt before the dispatch check.
3. The guide links the owner, provider adapter, selection mismatch,
   counter, Gateway and assertions. All 49 line references were in range.
   STATUS includes the exact strategic append and measured results.
   Python 3.14 counted 753 tracked Python test files, 341,512 lines,
   9,832 module-level functions and 307 identical AST groups covering
   1,037 functions. The affected files grew by 18 lines. No product
   behavior gap appeared at either tested cut.

## Verification

The four ordered file hashes matched before edits. In the synthetic test
environment, the following commands passed with python bound to each of
3.12.15 and 3.14.4 for the two affected files, seven cases per interpreter.

~~~sh
export PYTHONPATH=$PWD/src OPENBLAS_NUM_THREADS=1
files=(tests/integration/test_private_online_serving_{dispatch,plan}_withdrawal.py)
opts=(-B -m pytest -p no:cacheprovider -o pythonpath=tests/unit -q)
python "${opts[@]}" -vv --tb=short "${files[@]}"
~~~

Initial collection required the unit fixture import path and synthetic
worker settings. The following supporting checks passed on Python 3.14.

~~~sh
python "${opts[@]}" --collect-only -v "${files[@]}"
python "${opts[@]}" -v tests/unit/test_{policy_selection,supplied_policy_wire,private_operator_policy,private_selection_approval}.py tests/unit/test_private_online_http_response.py::test_multibyte_body_length_keeps_the_byte_count
ruff check --no-cache src tests/unit tests/integration
python -B oap/bin/check_state.py --repo-root . --track product
python -B oap/bin/check_state.py --repo-root . --track maintenance
git diff --cached --check
git diff --check
git write-tree
~~~

The 192 supporting cases include UTF-8 byte lengths for č, š and ž,
NaN, duplicate keys, wrong types and subclasses at their own boundaries.
An inline Python check measured tracked tests using the STATUS method.

An isolated copy of src with pyproject.toml and worker_profiles exercised
a deliberate change at model_clients/gateway.py line 1492. In that copy
only the deadline condition remained in the refusal branch. Initial setup
without the project metadata and worker profiles stopped before dispatch.
With those inputs present, the following Python 3.14 run had two expected
failures and three deselections.

~~~sh
PYTHONPATH="$temporary/src" python "${opts[@]}" -vv --tb=short "${files[0]}" -k reader
~~~

Line 195 observed two attempts instead of one on reader-first-count.
Line 196 observed two transport calls instead of one on reader-retry-count.

gh run view 53294364591 --json headSha,status,conclusion,jobs confirmed
success on all five implementation jobs. The supervisor verified checkout
c1434c2b0192216e73cd36f511108a18ab7e2faa and all steps, with 129 OAP
tests per job and 5,933 unit plus 7,935 integration cases in each product
job on Python 3.12 and 3.14. The GitHub pull request API confirmed open
PR #119 at the implementation and base above before report publication.

## Documentation impact

docs/security-traces.md distinguishes counting, transport and receipts
on the checked text route. STATUS.md records the prior checkpoint,
reader observations, test measurements and limits.

## DHA and boundaries

Decision: NONE

No register change or new candidate. Product 014-am remains paused and
unresolved with the historical governance mismatch visible in the product
state check. No product signals, real records, live models, downloads,
GPU work, service changes, release, deployment or merge.

## Limitations and remaining work

A changed publication invalidates admission before grant comparison.
These synthetic loopback cases leave new-request grant evaluation, other
callers, continuous monitoring, recall and hardware qualification outside
scope. Report publication verification, report-head CI and strategic
acceptance remain separate gates.
