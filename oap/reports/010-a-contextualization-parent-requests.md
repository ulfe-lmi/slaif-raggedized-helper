# OAP Coding Report — 010-a

Identifier: 010-a
Result: PARTIAL
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 12
Branch: oap/010-contextualization-jobs
Base branch: main
Round base commit: bc927a5f65cb78946fc1a5be8754683d7db4fa98
Transcript commit: e82e9ea60e44d308a39b2b0de930d041e746fc81
Implementation head SHA: 81ec125811bc2696e1809c1605a05ef01a129ec3
Report publication commit: SELF

## Work and scope

Order 010-a (FINAL, CREATE_NEW_PR) on exact verified main `bc927a5f`
(origin/main at activation; five required checks success on that commit,
run 50754337956 per the order's dependency record). PR 12 is the unique 010
PR for this lane (base main `bc927a5f`, head branch
`oap/010-contextualization-jobs`, no auto-merge, not draft).

Transcript `e82e9ea6` (sole parent `bc927a5f`), 5 paths, all byte-verified
against the strategy workorders/audit sources before commit:
- `oap/orders/010-a-contextualization-parent-requests.md` (unchanged FINAL
  order bytes, identical to the workorders copy);
- `oap/active` = `010-a` + LF (6 B, exact);
- `oap/reviews/009-resolution.json` (3,475 B, SHA-256
  9cb58d22369961630ccbea2c2448036309799b47f845118264a2437d6816d8f5,
  byte-identical to the strategy `audit/009-resolution.json`);
- `oap/reviews/010-a-source-inputs.json` (SHA-256
  396943da2763eb42489005521429069fcb9381923db3aebc5acd698eaf80dd6b, exact);
- `oap/reviews/010-a-009-software-scope-replan.md` (SHA-256
  07333e057374347f4dc0d35076d9c21dffe5e2b05079d0907e370fe34e372a7b, exact).

Implementation `81ec1258` (sole parent `e82e9ea6`), 3 allowed paths, all
new: `src/slaif_raggedized_helper/context_generation.py`
(`ParentRequestBuilder`, `Sampling`, `ParentView`,
`ParentAnnotationRequest`, parent/target serializations, versioned parent
and generation fingerprints), `tests/integration/
test_parent_request_seam_composition.py` (4 tests), `docs/
contextualization.md`. No other path touched; no merge, no order/active
byte change, no next-order authoring, no model/profile change.

The result is PARTIAL, not COMPLETE: a Root independent owned fixture
verified against this exact implementation candidate that the whole-parent
entry returns a usable request for a contiguous block subset that omits the
target chunk's block (see DHA and boundaries; the limitation is recorded,
the correction is deferred to a later ordered suffix per the current human
instruction, and the implementation commit is retained unchanged).

## Acceptance evidence

Criterion 1 (validated original, scope gate before usable input):
`tests/integration/test_parent_request_seam_composition.py` composes ONE
owned journey — owned manifest -> `OriginalStore` -> REAL structured text
extraction (`structured_text.extract`) -> `provenance.Registry` -> target
chunks built by the EXISTING deterministic chunk-counter fixture
(`chunking.Counters` whitespace-split, SUPPLIED_UNVERIFIED provenance, no
tokenizer/model/network) -> `ParentRequestBuilder`. Every target binds
through `Registry.bind_chunk`; the all-labels scope check is the existing
`reader_allows` with explicit caller grants (and optional explicit
restrictions). `test_scope_denied_before_any_generation_input` shows: a
registry-bound target whose all-labels scope lacks the granted label is
refused with the fixed `scope refused` error and ZERO loopback requests;
an explicit corpus restriction excluding the scope is likewise refused with
zero further requests; the covering-grants control dispatches exactly one
request. `test_identity_binding_and_builder_boundaries` adds a
different-revision target (`target outside parent scope`) and a forged
chunk (`target chunk binding refused`), all before any generation input.
GAP (recorded, not fixed in this round): the window check enforces
registry membership and strict contiguity but not completeness of the
approved block set, so a contiguous subset omitting the target's block is
accepted — see the D1 candidate evidence below.

Criterion 2 (trusted instruction + two ordered items; no generated
source): the nominal request carries the trusted versioned instruction
(`context-annotation-template-v1`) and exactly two `TextItem`s: item 1 the
deterministic complete approved parent serialization (`slaif-parent-v1`),
item 2 the target ID, original source fragments (block, half-open span,
copied text) and chunk text (`slaif-target-v1`). The witness parses the
RECORDED loopback bodies: both content parts are `input_text` in that
order, item 2 contains the exact `chunk_id=`, per-fragment
`block_id=... start=... end=...` lines and fragment texts, and the
first request's generated marker (`010a-marker-1`) appears in neither
envelope item (no prior generated output becomes source).

Criterion 3 (identity + budget): the versioned canonical parent fingerprint
is identical across the two targets and equals the standalone
`parent_fingerprint`; the per-target generation fingerprint is distinct and
equals the explicit `generation_fingerprint` over (parent fp, target,
model/adapter/revision, template ID + instruction digest, sampling).
Changed original view (one block text changed; different revision)
invalidates the parent digest; a changed generation dependency (temperature
0.2 -> 0.4) invalidates only the generation identity. The budget is
inspectable UTF-8 bytes (`max_parent_bytes`, default 65,536, bounded by the
existing schema `MAX_INPUT_CHARS`; target likewise), with the explicit
finite deadline (30.0 s asserted on the request; structural bound 3600 s)
and the capped requested output (160, asserted on the request and the wire).
Byte budgets and SUPPLIED_UNVERIFIED fixture counts are kept in their actual
categories; no token observation is claimed.

Criterion 4 (owned loopback witness + hosted verification): the witness ran
against owned 127.0.0.1 loopback with the pinned gateway envelope (two
distinct target suffixes, preserved prefix bytes asserted on the raw
recorded bodies, exactly one request per valid target, observed usage
surfaced unchanged: input_tokens 111/112, output_tokens 6/7; credential
only in the header; pinned path `/v1/responses`; `store: false`;
`json_object` output format; no `prompt_cache_key`). Local scoped Ruff:
`uv run ruff check src tests/unit tests/integration` -> All checks passed
(exit 0) on the implementation commit. Hosted jobs on the implementation
head (run 50763031336): OAP tests 3.12/3.13/3.14 completed SUCCESS at
report writing; Product tests 3.12/3.14 were still in progress (PENDING)
at report writing. The mandatory hosted qualification is at the FINAL
REPORT HEAD; that run's outcome is recorded by the separate post-
publication receipt and strategic review, not by this report.

## Verification

Local (implementation head, owned environment, all synthetic/offline):
- `uv run pytest tests/integration/test_parent_request_seam_composition.py
  -v` -> 4 passed (2.35 s, Python 3.14.4, pytest 8.4.2);
- `uv run ruff check src tests/unit tests/integration` -> All checks
  passed (exit 0);
- `python3 -m compileall -q` on the two changed Python files -> clean;
- `python3 oap/bin/check_state.py --repo-root .` -> exit 0 (governance
  valid with the 010-a active pointer and order present);
- `python3 -m unittest discover -s tests/oap` -> Ran 92 tests, OK.

Implementation-head hosted CI (actually observed at report writing,
2026-12-21T08:58Z, run 50763031336 on `81ec1258`): OAP tests (Python 3.12)
success, OAP tests (Python 3.13) success, OAP tests (Python 3.14) success,
Product tests (Python 3.12) PENDING (in progress), Product tests (Python
3.14) PENDING (in progress). No claim is made about this report's future
push/CI; the separate post-publication receipt and strategic review record
the report-head qualification.

Mock/live distinction: every test uses owned synthetic originals, the
deterministic chunk-counter fixture (SUPPLIED_UNVERIFIED counts, not
qualified tokenizer measurements) and owned loopback HTTP with a unique
synthetic canary key. No live model, real corpus, product service, GPU or
download was used. The representative 009 baseline remains NOT_RUN with its
gate retained (per the committed 009 software-scope replan).

## Documentation impact

`docs/contextualization.md` (new): source and scope preconditions, request
shape, identity/fingerprint binding, the established structural budget
(UTF-8 bytes within the existing schema limits, 160 output cap, finite
deadline) and the separate NOT-RUN gates for section_plus_references,
installed token accounting, validation/reuse and cache measurement. No
behavioral documentation of other modules changed.

## DHA and boundaries

Order DHA: NONE; no ordered append; no register entry touched.

D1 candidate (reported with evidence; classification, entry ID and exact
text owned by strategy): a Root independent owned fixture verified against
this exact implementation candidate `81ec1258` that the whole-parent entry
returns a usable request for a contiguous block subset that omits the
target chunk's block. Evidence: supervision
`audit/contextualization-order-preparation/Root-parent-incomplete-view-
finding.json` (SHA-256
1b71071fbf7148622ea4233a97e484d3a4c9d55d660ce3b5c8c8d3e5beb84498) with
`full_parent_blocks: 3`, `incomplete_parent_blocks: 1`,
`target_fragments_in_incomplete_parent: false`, `actual: "A usable request
was returned for the contiguous subset."`, `expected: "The whole-parent
entry requires the complete approved block set."`, `transport_calls: 0`,
`synthetic_only: true`; producing fixture
`audit/contextualization-order-preparation/owned-parent-fixture.py`
(SHA-256
0e86a2897ce6ef8584aa6a036970cbaf43d0b11339e7a2908ce81f68820e716c).
Consequence: criterion 1's "whole parent" precondition is not fully
enforced (window completeness and target-fragment coverage are missing
checks). Bounded, synthetic, zero-transport finding. Per the current human
instruction the implementation commit is retained unchanged; the correction
awaits a later ordered suffix. This report records the limitation; it does
not classify it.

Preserved resources: sibling 010 parallel branches/worktrees, `derived/`,
`policy/`, `store/`, `.oap-state/`, private config, all unrelated files.
No merge performed, no auto-merge enabled, no tag/deploy, no next-order
authoring, no model/profile/provider change, no live inference.

## Limitations and remaining work

- Whole-parent window gap (D1 candidate above): a contiguous block subset
  omitting the target's block yields a usable request; the complete
  approved block set (and target-fragment coverage within the window) is
  not enforced. Deferred to a later ordered suffix; NOT fixed in this
  round.
- Implementation-head Product tests (Python 3.12/3.14) were PENDING at
  report writing; the mandatory hosted qualification is at the final report
  head and is recorded separately.
- 010 scope remains partial overall: section_plus_references, installed
  profile qualification, result validation/reuse and measured cache use
  are later ordered scope (sibling lanes own result validation and job
  recovery).
- No enrichment-quality, profile-support, cache-efficiency, readiness or
  release claim is made; all evidence is synthetic/offline.
