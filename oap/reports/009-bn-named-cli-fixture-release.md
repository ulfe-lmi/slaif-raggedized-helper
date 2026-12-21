# OAP Coding Report — 009-bn

Identifier: 009-bn
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 11
Branch: oap/009-evaluation-baseline
Base branch: main
Implementation head SHA: c2565a947868a92b3260679534b4f3f729ba989f
Report publication commit: SELF

## Work and scope

Exact Root FINAL order 009-bn (AMEND_EXISTING_PR on PR 11, round base
1a496b822214c362bc7b7b70edf526fb4626c37d — the exact 009-bm report head
whose bound prior resolution (SHA-256
dee772a1939a3797f9f11f86d84163f7d4ef552f8a4adacab2d745b2553b06d2, 2,623 B)
recorded FAILED_EXACT_HOSTED_GATE_CONTINUE_SAME_009 for GitHub run
50743338815 attempt 1).

GitHub reconciliation before any edit: PR 11 is the unique open non-draft PR
with head branch oap/009-evaluation-baseline at exactly the round base
(headRefOid 1a496b822214c362bc7b7b70edf526fb4626c37d, state OPEN, base
main, no auto-merge request); the remote branch ref, the remote PR 11 head
ref and local HEAD all equaled the round base. Run 50743338815 attempt 1
failed only the "Integration test suite (owned loopback HTTP/SSE)" step of
both Product jobs (Python 3.12 and 3.14): in each leg the two actual named
CLI witnesses (test_named_evaluate_cli_publishes_and_repeated_existing and
test_named_evaluate_cli_guarded_selection_refusal) failed with
OSError [Errno 9] Bad file descriptor in _release_fixture at line 308
(ctx.originals.close()) during the old test-exit finally release after the
same preparatory release had already run inside the test body. All three
OAP jobs succeeded at the round base.

The working tree carried only the approved control paths: oap/active exactly
7 B "009-bn" + LF from "009-bm" (the order's expected active), and the new
untracked order byte-identical to the strategic workorders copy (SHA-256
6a0aa51e92a9f6c8593fe42f0a18213b6374398c9bd62999e9a6657748ff49df, 4,762 B).
Source hashes matched the order before any mutation: ARCHITECTURE.md
SHA-256 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a,
governance MANIFEST.json SHA-256
27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc, and the
single implementation path preimage
tests/integration/test_named_evaluate_cli_composition.py SHA-256
fa31dff635392ad68da07472a3367416be36caa06d541b9872b2b90771cf4de5 (25,002 B).

Transcript-first three-path commit
8ce467ee8a428568820a08b75edcd38456970802 (parent exactly the round base):
the exact order, the unchanged prior resolution copied byte-exact to
oap/reviews/009-bn-prior-resolution.json, and oap/active replaced to exactly
"009-bn" + LF. Implementation one-path commit
c2565a947868a92b3260679534b4f3f729ba989f (parent exactly the transcript):
tests/integration/test_named_evaluate_cli_composition.py from 25,002 B to
25,365 B (SHA-256 6d13c9c940e4ea3d76ff85a53989f71f20b32927fc47cedd9096662a553d210e)
— one added from contextlib import ExitStack module import, the
_release_fixture docstring updated to describe the actual single-release
ownership, and in each of the two test functions the old try/finally
replaced by one with ExitStack() as stack: scope whose first statement
registers stack.callback(_release_fixture, fx), whose pre-CLI release point
now calls stack.close(), with the old outer finally release removed. Test
names, test IDs, assertions, fixture values and runner contracts are
byte-exact outside the ordered fixture-ownership change (exact AST topology
proof below).

## Acceptance evidence

1. The first release precedes command ownership in both tests and runs
   exactly once per fixture under every exit path; the actual command
   owners still meet all original assertions. The
   with ExitStack() as stack: scope registers
   stack.callback(_release_fixture, fx) as its first statement, and the
   pre-CLI stack.close() runs that callback once before any seam
   installation or _run_cli command ownership; an earlier interruption
   before the pre-CLI close releases the owned fixture exactly once through
   the stack exit path, and an exit after the pre-CLI close runs no
   duplicate callback because the callback list is already empty. The
   bounded one-shot probe (criterion 3) proves exactly one fixture release
   on real owned stores for both tests under normal and early-interruption
   exits, and the exact AST topology proof (criterion 2) shows every
   statement after the new context block preserved in order with the
   original assertions, test names, actual exercised path,
   expected-selection refusal and repeated EXISTING witness unchanged.
2. Only the described fixture ownership changes and the one exact
   implementation path were committed and verified. The exact repair
   checker (check-exact-repair.py, SHA-256
   38c5e94e757bd8a0401a8ec59556b47f920c272ff668b294ff63c702c305c4fb, 4,456 B)
   exited 0 on the real commits: base
   1a496b822214c362bc7b7b70edf526fb4626c37d, transcript
   8ce467ee8a428568820a08b75edcd38456970802 changing exactly
   {oap/active, oap/orders/009-bn-named-cli-fixture-release.md,
   oap/reviews/009-bn-prior-resolution.json} with the order and resolution
   bytes verified against the strategic workorders copies, implementation
   c2565a947868a92b3260679534b4f3f729ba989f changing exactly
   {tests/integration/test_named_evaluate_cli_composition.py}, the preimage
   SHA-256 fa31dff635392ad68da07472a3367416be36caa06d541b9872b2b90771cf4de5
   at the round base, exactly one added from contextlib import ExitStack,
   both test functions preserved statement-for-statement except the fixture
   release point (one stack.close() replacing the preparatory release,
   callback first), and the helper body unchanged with its docstring
   replaced. All production sources and every other test, fixture and
   runner path stay byte-exact at the implementation head.
3. Scoped Ruff and Python syntax passed, the ordered collections are
   identical, and the bounded single-release proof reproduced the bound
   causal structure:
   - repository venv Python 3.14.4 ast.parse of the committed file: syntax
     OK;
   - scoped one-core Ruff (taskset to the lowest CPU affinity, --no-cache)
     over the single ordered path: "All checks passed!";
   - ordered collections from the implementation-commit archive in the
     existing test-owned envelope: 1,462 Group A nodes (SHA-256
     4b7c4cc38115da929d1027226dbce01b33bd4210ada4a8bf3dde72d16a4867cc),
     2,061 Group B nodes (SHA-256
     56cd3fd02e358550e5b7c8994a0c18057ce61c08cf621e875a7f618188dc1f67) and
     1,023 native integration nodes (SHA-256
     d8e5bf1f69e1cd9dcbfe9acef0e1739d075c18765d2f97a10cae2a66fcb72328) —
     byte-identical to the bound inventories of
     oap/reviews/009-bm-named-evaluation-cli-index.json with the baseline
     node order preserved, and both expected integration IDs
     (test_named_evaluate_cli_publishes_and_repeated_existing,
     test_named_evaluate_cli_guarded_selection_refusal) present in the
     1,023-node inventory;
   - bounded single-release proof against the committed file: the strategic
     one-shot probe (probe-one-shot.py, SHA-256
     ce4b13d8583a52db2b52a88ac10b2e7a51dfca8af5b7f9cb09b190f49b8b20c4,
     3,431 B) exercised the committed fixture scopes with actual owned
     ordinary stores and printed fixture_closes=1 for all four cases
     (both tests, early_interrupt False and True), with the original store
     descriptor proven closed (fstat EBADF) after the single release; the
     test-owned legacy duplicate-close probe (SHA-256
     37d141cf24860d8cdffd2b1b2fc8b4d5532b56811465b1134551bbac577bd1a8)
     reproduced the old structure on real owned stores — the first fixture
     release clean and the second release raising OSError errno 9 (EBADF),
     the exact legacy SECOND_FIXTURE_RELEASE_EBADF result. Together these
     distinguish the old duplicate-close result from the corrected
     exactly-once fixture lifecycle recorded in the bound independent
     audit/009-named-cli-fixture-release/Root-causal-probe.json (SHA-256
     398979c7cb73dc0040a90dab1655651e3ba1ed693dae5fd78c9f27089d1ddf42,
     141 B: legacy SECOND_FIXTURE_RELEASE_EBADF; one fixture-release each
     for normal and early-interruption).
   The two genuine native witnesses' run bodies remain mandatory at the
   exact final report head for both Product jobs; local proof of this
   module is collection only, as the module docstring states.

## Verification

Local bounded synthetic offline reproduction against the committed
implementation commit (implementation head
c2565a947868a92b3260679534b4f3f729ba989f), in the existing test-owned
archive/scratch envelope: 0700 owned /dev/shm scratch
(oap-exact-009-bn.6YLqfm0d) with umask 077, the implementation commit
archived and extracted read-only, single-thread local package environment
(OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1), no bytecode
(PYTHONDONTWRITEBYTECODE=1, -B) and no pytest cache (-o addopts= -p
no:cacheprovider, --basetemp inside the scratch), wall 120 s, CPU 60 s and
AS 1 GiB per pytest/Ruff/probe invocation (timeout -k 5 120 prlimit
--cpu=60 --as=1073741824), one Ruff core (taskset to the lowest CPU
affinity), native integration collection over empty private fixture
directories (SLAIF_CPU_V2_TEST_ROOT and SLAIF_CPU_V2_TEST_PACKAGES empty
0700 directories), repository venv Python 3.14.4, TMPDIR inside the
scratch. Observed results: ast.parse of the committed test file syntax OK;
scoped one-core Ruff "All checks passed!"; one-shot probe four
fixture_closes=1 observations (both test names, early_interrupt False and
True); legacy duplicate-close probe first fixture release clean, second
release OSError errno 9 (EBADF), original store descriptor closed after
the first release; ordered collections byte-identical to the bound
inventories as in criterion 3 (1,462 + 2,061 units, 1,023 integrations);
OAP scaffold python3 -m unittest discover -s tests/oap ran 92 tests OK in
65.554 s at the implementation head; check_state reports ACTIVE 009-bn,
activation_matches_current_governance true, governance manifest SHA-256
27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc.

Mock/live distinction: every local proof is synthetic owned fixture work
with no network, keys, GPU, model download or live model request; the
1,023 integration marks' native test bodies execute only in the fresh
hosted workflow on Python 3.12/3.14, and the two genuine native witnesses
of this module are among those hosted marks. The exact report-head CI is
PENDING at publication; the required hosted gate (all five jobs and every
expected step, with each Product leg at the exact ordered 1,462 + 2,061
units and 1,023 integration pass marks) is observed at the report head and
recorded for the separate post-publication receipt and strategic review.
This report certifies no future push, check or merge result; a separate
post-publication receipt and the strategic review record those facts.

## Documentation impact

No behavioral documentation changed. The ordered path is one test file: the
_release_fixture docstring now describes the actual single-release
ownership (each test registers the callback with its one ExitStack, the
pre-CLI stack close runs it once, and a later exit performs no duplicate
release), and the module docstring's existing description — the fixture's
preparatory owners released independently before the actual command owns
its resources — remains accurate. No public command, interface or product
behavior was introduced; no measured baseline, performance figure or
readiness claim was added. The prior report (009-bm) is retained
unchanged.

## DHA and boundaries

Order 009-bn declares Decision: NONE; no critical entry was appended and no
consequential D1 candidate is reported. Preserved resources: the strategic
home (workorders, audit, parallel, runtime), all other worktree/branch
state, the round base and the full 009-bm chain, the unrelated
working-tree files, and every protected path outside the ordered one. No
merge performed, no auto-merge enabled, no release, tag or deployment;
protected resources, installed hardware, production and baseline remain
outside this order. Baseline NOT_RUN; whole 009 PARTIAL; DHA NONE.

## Limitations and remaining work

The exact report-head CI is PENDING at publication (all five hosted
required jobs and every expected step, ordered 1,462 + 2,061 units and
1,023 integrations per Product), recorded for the separate
post-publication receipt and strategic review; no local native or
integration body execution was performed for this module (collection-only
local proof). The actual installed evaluation and the representative
baseline remain separately authorized and qualified; the live installed
capability and representative data gates stay open. No failures, skips,
scope deviations or deviations from the ordered bytes occurred in this
round.
