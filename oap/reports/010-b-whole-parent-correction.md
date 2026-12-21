# OAP Coding Report — 010-b

Identifier: 010-b
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 12
Branch: oap/010-contextualization-jobs
Base branch: main
Round base commit: 1627c3a4075043c6146b2fa2ac89c1d2bae53222
Transcript commit: 34b53b80f460458d3dcd21e2f3e38074130f42ec
Implementation head SHA: 45990d1b6e75ad3d3a787f54d34a87cacc19863c
Report publication commit: SELF

## Work and scope

Order 010-b (FINAL, AMEND_EXISTING_PR) on the exact verified 010-a report
head `1627c3a4` (order base commit; PR 12, head branch
`oap/010-contextualization-jobs`, base `main`, no auto-merge, not draft;
GitHub reconciled at activation with the local branch at that exact head).
The order corrects the 010-a PARTIAL finding: the whole-parent entry
returned a usable request for a contiguous block subset that omitted the
target's original block.

Transcript `34b53b80` (sole parent `1627c3a4`), 3 paths, byte-verified
against the strategy sources before commit:
- `oap/orders/010-b-whole-parent-correction.md` (exact FINAL order bytes,
  SHA-256 608896041ab026f6955593822adc6f5596f3f958f69e28a94e810a099da60a8c);
- `oap/active` = `010-b` + LF (6 B, exact);
- `oap/reviews/010-b-prior-resolution.json` (SHA-256
  361689554cc59591e9ae295c7b12d4ca93e6655966541d0a5fe6dbfa1e3239be,
  byte-identical to the strategy `workorders/010-b-prior-resolution.json`
  carrying decision
  `PARTIAL_KNOWN_APPROVED_PARENT_COMPLETENESS_GAP_CONTINUE_SAME_010`,
  baseline NOT_RUN, DHA NONE).

Implementation `45990d1b` (sole parent `34b53b80`), exactly the 3 allowed
implementation paths:
- `src/slaif_raggedized_helper/context_generation.py`: the builder's
  `_check_parent_window` is replaced by `_check_complete_parent_view`,
  which requires the supplied ordered view to equal the complete verified
  registry selection for the target's exact revision + extraction
  (registry identity semantics reused: the exact `(revision_id,
  extraction_id)` key selection over the registry's verified blocks,
  registry order, per-record identity). A new module function
  `bounded_parent_serialization` builds the complete v1 serialization
  incrementally, counting the exact UTF-8 bytes and refusing once the
  exact running count goes over `max_parent_bytes`, so materialization
  work and memory stay bounded to the configured cap plus one
  individually bounded original block and its marker; `_build_request`
  uses both, with the stable at-cap serialization unchanged.
- `tests/integration/test_parent_request_seam_composition.py`: the four
  preserved 010-a witnesses (the two-target loopback witness gains the
  complete-view/fragment-coverage assertion) plus three new owned
  witnesses over the independently observed three-block source shape.
- `docs/contextualization.md`: precise whole-parent and budget wording
  only.

No other path touched; no merge, no order/active byte change beyond the
transcript, no next-order authoring, no model/profile change.

## Acceptance evidence

Criterion 1 (complete approved extraction at the whole-parent entry):
`_check_complete_parent_view` runs after the existing bind/scope gates and
BEFORE any generation input is serialized. It selects every verified
registry block whose exact `(revision_id, extraction_id)` equals the
target's (the registry's existing identity semantics), sorts by registry
`order`, and requires the supplied view to have the same length with each
record `type(...) is p.Block` and registry-identical in registry order;
any deviation raises the fixed input-free `parent view incomplete`.
Same-revision blocks of another extraction are not in the selection and
remain ineligible. `Registry.bind_chunk` (unchanged, existing) already
verified every target fragment against the same exact revision/extraction
blocks, so the complete view includes every target fragment — asserted
directly: the preserved two-target loopback witness now asserts, for both
targets, that the built parent view's block-ID set equals the complete
selection's and strictly contains the target's source-fragment block-ID
set. The new
`test_incomplete_contiguous_parent_refused_without_dispatch` over the
observed owned three-block shape (paragraph/separator/paragraph; target 1
spans blocks 0+1, target 2 spans block 2) shows the fixed refusal with
ZERO recorded loopback requests after each case: (a) the contiguous
one-block view that omits a target original (chunk 1's block 1); (b) the
independently observed finding shape — one of three blocks with the
target's original fragments absent (chunk 2 over block 0); (c) the
contiguous two-block view that contains both chunk 1 originals but omits
block 2, another original of the same approved extraction; (d) the view
that swaps the final record for the copied block of a same-revision second
extraction. The positive control (complete view) builds and dispatches
exactly one loopback request.

Criterion 2 (exact structural byte budget with bounded materialization):
`bounded_parent_serialization` returns the complete serialization and its
EXACT UTF-8 byte count; it appends header, marker and block-text lines
incrementally, recomputes the exact running byte total after each line,
and raises `parent budget exceeded` the moment the exact count goes over
`max_parent_bytes` — having materialized at most the cap plus one
individually bounded original block and its marker. For the authorized
successful view the returned text is byte-identical to
`parent_serialization` (same line construction and join).
`test_parent_byte_boundary_exact` verifies the precise parent-byte
boundary: with `max_parent_bytes` set to the exact serialization byte
count the view builds with `serialization_bytes` equal to that count and
the stable serialization, and with one byte less the test observes the
fixed refusal with zero recorded loopback requests.
`test_budget_rejection_bounded_materialization` composes a synthetic
owned registry of 512 blocks (~4.1 MB of original text) plus a
registry-bound target, sets the cap to 1000 bytes, and under `tracemalloc`
observes the fixed refusal with a traced peak asserted below
`min(parent_text_bytes // 8, 262144)` — the full parent is not assembled
(an isolated pre-commit sanity run measured the traced peak at 8,559 B
against 4,098,450 B of original text). Identity behavior is preserved by
the unchanged witness: the altered-original test shows one block text
changed invalidates the parent digest, and a changed generation
dependency (temperature 0.2 -> 0.4) invalidates only the generation
identity while the parent digest stays stable.

Criterion 3 (owned loopback pass, incomplete-parent refusal, boundary,
preserved proofs): the owned two-target loopback pass is the preserved
`test_whole_parent_two_target_loopback_witness` — pinned gateway envelope
on owned 127.0.0.1 loopback, exactly one recorded request per valid
target, preserved prefix bytes asserted on the raw recorded bodies, two
distinct target suffixes, observed usage surfaced unchanged (input_tokens
111/112, output_tokens 6/7), credential only in the header, no prior
generated output in any envelope item. The incomplete contiguous-parent
refusals run in the same seam with zero dispatch (Criterion 1 cases
a-d). The precise parent-byte boundary and the bounded-materialization
witness complete the criterion. The existing scope, usage and fingerprint
proofs (scope denial with zero requests, structural budget denial,
identity binding and builder boundaries) are preserved unchanged and
pass.

## Verification

Local (implementation head, owned environment, all synthetic/offline):
- `uv run pytest tests/integration/test_parent_request_seam_composition.py
  -v` -> 7 passed (3.36 s, Python 3.14.4, pytest 8.4.2);
- `uv run ruff check src tests/unit tests/integration` -> All checks
  passed (exit 0);
- `python3 oap/bin/check_state.py --repo-root .` -> exit 0 (ACTIVE 010-b,
  order and prior-resolution review present, governance valid);
- `python3 -m unittest discover -s tests/oap` -> Ran 92 tests, OK.

Broad local suite context (honest environment record; the mandatory hosted
qualification is at the final report head and is recorded separately):
- `tests/integration` minus the 10 files that require the DEV-only pinned
  backends provisioned by product CI (documented in TESTING.md T13/T14/
  T15 to fail explicitly, never skip, when absent): 506 FAILED/ERROR
  lines, all from the documented backend-env refusals
  (`SLAIF_NATIVE_TEST_ROOT/PACKAGES/PYTHON`, PDF/CPU/GPU backends). The
  identical command against a detached worktree of the base commit
  `34b53b80` (its own src forced on `PYTHONPATH`) produces the same 506
  lines — the diff is empty apart from 10 installed-CLI lines that fail
  only in the worktree invocation because the venv `bin` dir was not on
  PATH (`shutil.which("raggedized")` is None there); no new failure is
  attributable to this change.
- A pre-existing order-dependent native segfault in
  `tests/unit/test_embedding_artifacts.py::test_unicode_admission_and_
  privacy` (JSON decoder frame with the numpy extension loaded) was
  reproduced IDENTICALLY on the base commit in the same detached
  worktree and passes in isolation on both copies; no module shared with
  this change is involved.
- Long full-suite processes on this shared multiplexed host were
  terminated externally (SIGTERM/SIGKILL) several times; per C04 the broad
  suite belongs to the ordered hosted gate, and these host terminations
  are recorded truthfully, not as test failures.

Observed 010-a run state (preserved immutable result): implementation
head `81ec1258` run 50763031336 is completed/cancelled (superseded by the
010-a report-head push under the workflow's cancel-in-progress
concurrency on the same branch ref). Report head `1627c3a4` run
50765285452 attempt 1 was in_progress at disposition; it is now observed
completed/success with all five required jobs success (OAP tests
3.12/3.13/3.14, Product tests 3.12/3.14), observed 2026-12-21T09:52Z.
Per the order, a pending or superseded run is not passing evidence: the
mandatory hosted gate for THIS correction is the new run on the exact
corrected report head, which is PENDING at this report's publication and
cannot be certified by the report; the separate post-publication receipt
and strategic review record its terminal outcome.

Mock/live distinction: every test uses owned synthetic originals, the
deterministic chunk-counter fixture (SUPPLIED_UNVERIFIED counts, not
qualified tokenizer measurements), owned 127.0.0.1 loopback HTTP with a
unique synthetic canary key, and one synthetic in-memory registry for the
bounded-materialization witness. No live model, real corpus, product
service, GPU or download was used.

## Documentation impact

`docs/contextualization.md` (allowed wording only): the source/scope
precondition now states the complete-approved-extraction requirement
(complete verified registry selection, fixed refusal for contiguous
subsets, same-revision other-extraction ineligibility, target-fragment
coverage), and the structural budget section states the exact UTF-8 byte
count, the cap-plus-one-block-and-marker materialization bound, the
over-cap refusal and the stable at-cap serialization. The verification
section lists the three new witnesses. No other behavioral documentation
changed.

## DHA and boundaries

Order DHA: NONE; no ordered append; no register entry touched. The
010-a D1 candidate is resolved by this correction: the recorded finding
(supervision
`audit/contextualization-order-preparation/Root-parent-incomplete-view-
finding.json`, SHA-256
1b71071fbf7148622ea4233a97e484d3a4c9d55d660ce3b5c8c8d3e5beb84498) is
reproduced as the bounded zero-dispatch negative test over the same
observed three-block shape and now refuses.

Preserved resources: sibling 010 parallel branches/worktrees, `derived/`,
`policy/`, `store/`, `.oap-state/`, private config, all unrelated files
(the 010-a implementation commit and immutable report are retained
unchanged on the PR history). No merge performed, no auto-merge enabled,
no tag/deploy, no next-order authoring, no model/profile/provider change,
no live inference.

## Limitations and remaining work

- The new exact report-head hosted checks are PENDING at publication; the
  report certifies no future push/checks. The mandatory hosted
  qualification on the exact corrected report head is recorded by the
  separate post-publication receipt and strategic review.
- The broad product suite is qualified by hosted CI (dev-only pinned
  backends provisioned per run); local broad runs are limited by the
  backend absence, the pre-existing order-dependent segfault above and
  shared-host process terminations, all recorded in Verification.
- 010 scope remains partial overall: section_plus_references, installed
  profile qualification, result validation/reuse and measured cache use
  are later ordered scope (sibling lanes own result validation and job
  recovery).
- No enrichment-quality, profile-support, cache-efficiency, readiness or
  release claim is made; all evidence is synthetic/offline. Development
  acceptance remains strategic.
