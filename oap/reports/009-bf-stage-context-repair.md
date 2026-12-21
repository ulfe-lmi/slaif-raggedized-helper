# OAP Coding Report — 009-bf

Identifier: 009-bf
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 11
Branch: oap/009-evaluation-baseline
Base branch: main
Implementation head SHA: 2ca076d4ad8b671d9969f23b623e53c4110a87a9
Report publication commit: SELF

## Work and scope

Exact Root FINAL order 009-bf (AMEND_EXISTING_PR on PR 11, round base
620effb5c46b4adfeea05ffccaab8d07f2289295 — the exact 009-be report head whose
bound prior resolution (SHA-256
d66c3c8a67ae185a59093b7139495404ffd6858d636b46141bdf39fbc65f291f, 6,275 B)
recorded WITHHOLD_009BE_ACCEPTANCE_CONTINUE_SAME_OBJECTIVE_REPAIR_ONLY for
GitHub run 46212743039 attempt 1: the same six integration failures on
Python 3.12 and 3.14, both Products matching the ordered 1,444 + 2,004 units
with 1,010 successful and six failed integration marks; remote main
5a7b41cc512cf883b5b2cb92d87554b4d24e685b).

GitHub reconciliation before any edit: PR 11 is the unique open non-draft PR
with head branch oap/009-evaluation-baseline at exactly the round base
(headRefOid 620effb5c46b4adfeea05ffccaab8d07f2289295, state OPEN, mergeable
MERGEABLE, base main, not cross-repository); local HEAD equaled the remote
head, and the working tree carried only the approved control paths (oap/active
exactly 7 B "009-bf" + LF from "009-be", and the new untracked order
byte-identical to the strategic workorders copy, SHA-256
a72ee2228f6be3595f6603c04cb241716356f0585c91127c37e2090e2a6b4c32, 5,460 B).
The bound receiving index was copied byte-exact to
oap/reviews/009-bf-stage-context-repair-index.json (SHA-256
95c89afbb7a40e610b8d764a4692f299c2bf51af93bc9b754fa8a60ec422f1db, 27,402 B)
and the prior resolution to oap/reviews/009-bf-prior-resolution.json
(SHA-256 d66c3c8a67ae185a59093b7139495404ffd6858d636b46141bdf39fbc65f291f,
6,275 B). At the round base the product preimage verified byte-exact (blob
f992023c1e3f751cee0ab2457dc7938d60210113, 13,694 B, SHA-256
6206a6b5b43d0d3b65bfc8aca507d11090d2a44f42ff6597ca3ba8c223e4642a) and all 97
protected preimages verified.

Root cause of the original six failures. At the failed head the public
`embedding_staging.stage` was a thin @contextmanager wrapper whose generator
body ran `with _stage_at_deadline(...) as staged: yield staged`. The five
existing observation sites — the six original native ownership witnesses
(three in tests/integration/test_isolated_cpu_embedding_composition.py and
three in tests/integration/test_query_embedding_composition.py) — read the
returned context's own suspended generator frame
(`obj._stage.gen.gi_frame.f_locals["stage_path"]`). The wrapper's suspended
frame held only `staged` and `deadline`; the actual `stage_path` belonged to
the inner implementation's frame, so every witness lookup failed and the six
native integration tests failed on both Products.

Real repair path. The single real staging context now lives in one shared
decorated owner, `_stage_at_deadline`, whose generator body performs the exact
relative timeout validation (type in (int, float), finite, 0 < timeout <= 120)
and one `deadline = time.monotonic() + timeout` lazily before any inventory
work, then holds the owned `entries`, `parent_fd`, `root`, `stage_path` and
`staged_space` as its own locals across setup, the suspended yield and the
release (finally + earliest-fault tail). The public relative entry `stage`
keeps its exact call shape and returns that owner's context manager directly,
so the suspended owning frame is the one the witnesses observe. The private
`_stage_fixed_end` keeps its exact end validation and delegates to the same
owner with the exact absolute `end` (no relative re-derivation, no drift) and
end-boundary observation. This restores the previously qualified shape (last
qualified head 1cc5f5eb99713b3e27bcb7e40aa3b85696c7d3a8) while preserving the
009-be hardening: earliest-fault selection, BaseException-safe descriptor
release, cleanup continuity and one-attempt owned release.

Pre-publication follow-up. Root-prepublication-followup.json (decision
REPAIR_MEASURED_OWNERSHIP_HANDOFF_WITHIN_EXISTING_ORDER_BEFORE_PUBLICATION,
at 2026-11-29T03:43:27Z, bound proof: script Root-check-stage-owner-transfer.py
1,629 B SHA-256 d15142afd8defe8ada255a182f4b8121f4f60a1956c4da3b93800842463e2eef,
observation log 181 B SHA-256
fffd5a9371b7af75fbc597686a544f6c886308e8ec9bb906827c82519ba50ccb, exact
implementation record 557 B SHA-256
fc4df16619e55f1c0e8d495d37905c651e2261cd309cbd8b75faec2b6a0b39ff) measured a
bounded synthetic trace fault at the first implementation's `_staged_body`
resource-tuple return: the preserved first interruption and one owned stage
directory still present after public context unwind, because the caller had no
entries assignment yet and the callee's successful path had stopped retaining
cleanup. Nothing had been published at that time (the remote branch head was
re-verified at the round base 620effb... before the rework). The implementation
commit was amended inside the same active order, one-file implementation, same
transcript, same report topology, to the one-owning-generator shape, and every
local proof below was re-run on the amended bytes.

Three linear single-parent commits: transcript-first four-path commit
51cc3e15e1975552f3a3a64b0c1311fc67a45883 (exact order, oap/active 009-be to
009-bf, bound index and prior resolution, all byte-verified), implementation
one-path commit 2ca076d4ad8b671d9969f23b623e53c4110a87a9 (only
src/slaif_raggedized_helper/embedding_staging.py, new blob
b0039e9925257e3662f28ed663a292b1a3feea94, 13,823 B, SHA-256
1c3a00e39a932d48000fb631562ea78968d8b13f4cdfbccc30968e7557990763), and this
report-only child.

## Acceptance evidence

1. The single real staging context manager returned directly from the public
relative entry. `stage(...)` keeps the exact public call shape
(`stage(manifest_bytes, artifact_root, definition, tokenizer_definition,
expected_inventory_id, *, parent=None, timeout=120)`) and returns the shared
decorated owner's context manager directly. The owned generator body performs
the exact relative timeout validation and one deadline creation lazily before
inventory work — the genuine legacy probe records no clock call and zero
directory creation before `__enter__`, then observes
`owner.gen.gi_frame.f_locals["stage_path"]` equal to the actual verified
`observed.path` (a real directory) with the owned stage removed after exit
("Actual legacy owned generator exposes the same verified stage path: True",
exit 0). Copy, inventory, path association and cleanup have one genuine owner:
the resource state is a local of the owning generator; there is no test hook
and no duplicated path variable in any outer wrapper.
2. The existing private fixed entry, earliest interruption and
cleanup-continuity behavior, fixed ordinary refusal, original end and
one-attempt owned release are preserved. `_stage_fixed_end` keeps its exact
end validation (float type, finite, 0 < end - monotonic() <= 120, otherwise
StagingRefused), admits the exact absolute end as the owner's deadline (no
drift), and observes the end boundaries (after the first admission, after the
manifest reparse, at name-loop preparation and after the staged admission).
The unchanged focused suite passes all 28 staging units, including
test_fixed_end_validation_and_late_first_refusal and
test_fixed_end_stable_slices_and_late_staged_refusal with the exact slice
assertions ([20.0, 18.0], each slice plus its clock equal to the end), and the
five independent owned proofs report the ordered True lines (Verification
below). All scoped product and test bytes outside the one repair path are
unchanged (97 protected preimages plus the test inventories).
3. The exact scoped proofs were repeated locally. The exact 182 focused
synthetic tests pass with one installed-fixture deselection ("182 passed,
1 deselected in 4.69s" in the official preview); scoped one-core Ruff is clean
("All checks passed!"); the prior five independent proofs are ordered-True
(fixed stage, release continuity, priority and creation, local descriptor
release, tokenizer startup boundaries); the new genuine legacy owner
observation is True with exit 0. The exact ordered collection from the
implementation head reproduces Group A 1,444 units (SHA-256
0a01e81b911a2801a972db5c407e64bbfc3c14d9cb506108c7f223961c021dcf) and Group B
2,004 units (SHA-256
97cc62898fd0cb8212840472afdd886b300c93fbfc374cca087b78689bd7088a), both
byte-identical to the bound inventories with zero added or removed IDs, and
1,016 native integration nodes byte-identical to the bound inventory (cmp exit
0); the genuine source-derived tokenizer identity under the same owned
synthetic filesystem fixture is
sha256:16f4e22a76022cd545f1b785d046f0fb6d10c01164bd4f9457e757397754a350 with
the predicted record matching the earlier tokenizer-only preview. Native test
bodies run only in the fresh hosted workflow.
4. The ordered transcript, implementation and report topology, the one-file
implementation and the 97 protected preimages were independently verified.
check-exact-repair.py (SHA-256
35e9aad7ee92dc75a28eca84d858f4fac58ba38bcef02a21d1338615db6a347d) exits 0:
base 620effb..., transcript 51cc3e1... with parent exactly the base and diff
exactly the four control paths at exact bytes (oap/active b"009-bf\n", the
order, the index and the prior resolution), implementation 2ca076d... with
diff against the transcript exactly the staging module (blob b0039e99...,
13,823 B, SHA-256 1c3a00e3...), and all 97 protected preimages verified at the
round base and the implementation head. The report-only child has the
implementation as first parent and changes only
oap/reports/009-bf-stage-context-repair.md (verified with the checker's
--report phase and the post-push recheck). The official preview
(preview-exact-repair.sh, SHA-256
ba905dafbc5a2c392ad39a5bc7f2b10cc20074a6f3c1af7c415275c6a50b526f) exits 0 over
a fresh archive of the exact implementation commit. Fresh exact report-head
qualification still requires all five jobs and every required step successful,
each Product matching the ordered 1,444 + 2,004 units and completing 1,016
integration pass marks, with the six original owner observations retained
through their unmodified tests.
5. The measured ownership handoff was repaired. Bounded synthetic
interruptions at the former handoff boundary — a fault at the resource value
construction after verified stage creation, and a trace fault at the owning
generator's suspended yield line that witnessed one genuine stage directory
immediately before the interruption — both preserve the original interruption
and leave zero owned stage directories after unwinding
(HANDOFF-INTERRUPTION-CLEAN, exit 0). The actual owned resource state stays in
one genuine owning context-manager generator through successful setup,
suspended yield and release.

## Verification

Exact local proof, all under the ordered envelope (boxed Python from the
repository .venv over the physical source, fresh private 0700 /dev/shm
scratch, private TMPDIR, separate basetemps, CPU60/AS1GiB/wall120/KILL5, one
Ruff core, PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
RAYON_NUM_THREADS=1, pytest -o addopts= -p no:cacheprovider):

- `bash audit/009-bf-stage-context-repair/preview-exact-repair.sh
  2ca076d4ad8b671d9969f23b623e53c4110a87a9` (strategic home copy, exit 0,
  fresh scratch /dev/shm/oap-root-bf-stage-repair.OPtXwOXI): "182 passed,
  1 deselected in 4.69s"; scoped Ruff "All checks passed!"; the five
  independent owned scripts (fixed stage, stage release continuity, stage
  priority and creation, stage local descriptor release, tokenizer startup
  boundaries) report the ordered True/correct lines, including both
  parent-inference and path-observation end lines 0, the first interruption
  retained through true source-root and stage-close faults, both owned
  source-root and parent releases after close uncertainty, actual expiry
  during bounded name preparation stopping directory creation, and the
  tokenizer startup correct error=True with owner released at zero private
  temp creation and zero readiness reads; the genuine legacy owner
  observation True with exit 0; Group A/Group B collect-only node lists
  byte-identical to the bound expected inventories (1,444/2,004, SHA-256
  0a01e81b.../97cc6289..., zero added); the genuine source-derived tokenizer
  identity matches the tokenizer-only preview; the native integration
  collect-only node list byte-identical to the bound 1,016-node inventory.
- `python3 -B audit/009-bf-stage-context-repair/check-exact-repair.py
  <repo> <strategic_home> 2ca076d4ad8b671d9969f23b623e53c4110a87a9` (exit 0):
  base 620effb..., transcript 51cc3e1..., implementation 2ca076d..., index
  SHA-256 95c89afb..., 97 preimages, one-file implementation blob identity as
  recorded above.
- Bounded handoff interruption check on the amended file (working-tree run,
  same envelope): value-construction interruption preserved with 0 owned
  stage directories remaining; yield-line trace fault witnessing 1 genuine
  stage directory before the interruption with 0 remaining after unwinding
  (HANDOFF-INTERRUPTION-CLEAN, exit 0).
- OAP scaffold: `python3 -B -m unittest discover -s tests/oap` = OK;
  `python3 -B oap/bin/check_state.py --repo-root .` = state ACTIVE, active
  009-bf, activation matches current governance, declared context 52,064 B,
  manifest SHA-256 658fe7f9b00a14d1098fcb1c098a4a8cf79ce883efda0a8e88e26ad590159d90.

Mock/live distinction: every local proof is synthetic and offline (owned
fixtures, actual local descriptors and an owned synthetic process handle; no
network, keys, GPU, model download or live model request). The six original
native ownership witnesses and the 1,016 integration marks execute only in
the fresh hosted CI on Python 3.12/3.14. Report-head CI is PENDING at
publication, and this report certifies no future push, check or merge result;
a separate post-publication receipt and the strategic review record those
facts.

## Documentation impact

As ordered, this report records why the returned context manager caused the
original six ownership witnesses to fail (Root cause section above), the real
repair path, the changed blob identity (b0039e9925257e3662f28ed663a292b1a3feea94,
13,823 B, SHA-256 1c3a00e39a932d48000fb631562ea78968d8b13f4cdfbccc30968e7557990763)
and the exact local evidence. No documentation file changed: the sole
implementation path is the staging module. The behavioral description of
`embedding_staging.stage` in docs/embedding.md (actual source admission, owned
0700 private directory, second actual staged admission, pinned-parent
no-follow checks, 120 s shared deadline, inode-identity-verified cleanup,
input-free StagingRefused) matches the repaired module — the repair restores
exactly that documented behavior; the document's blob reference (958aece8 /
fc321415) predates the 009-be refactor and remains for the strategic
documentation lane, unchanged by this order. The prior 009-be report erratum
and the failed run 46212743039 remain in the bound review
(oap/reviews/009-bf-prior-resolution.json).

## DHA and boundaries

Ordered Decision: NONE; no critical entry appended and no consequential
candidate reported. Protected operator data and services, installed resource
access, hardware, production, deployment and release stayed untouched; no
merge, release, tag or auto-merge performed; PR 11 remains open. No
nested/helper agents and no model/provider/profile change in this round.

## Limitations and remaining work

Report-head CI is PENDING at publication (not certified by this report); the
fresh hosted run is the final regression proof of the six native ownership
witnesses (native bodies do not run locally). The docs/embedding.md blob
reference remains as of the pre-009-be object (strategic documentation lane).
Whole 009 PARTIAL; baseline NOT_RUN. No next work was chosen by this round.
