# OAP Coding Report — 011-a

Identifier: 011-a
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 13
Branch: oap/011-contextual-index-evaluation
Base branch: main
Round base commit: 89a62ba6ad2991803b1862270bcf09ac6dc6c1a3
Transcript commit: b39a5af44bf21f81301a8495b884a3eb5eb3c3af
Implementation head SHA: 2c8dde5fec7e2cd52f8fd3752a1bed23207bb120
Report publication commit: SELF

## Work and scope

Order 011-a (FINAL, CREATE_NEW_PR) on the exact merged base
`89a62ba6ad2991803b1862270bcf09ac6dc6c1a3` (the 010 merge commit;
`origin/main` verified equal to it before any mutation). GitHub was
reconciled first: PR 12 (010) MERGED and the newest, no open PRs, no
`oap/011*` ref on the remote, and the canonical checkout tree at the
accepted 010-j report head equal to the merge-base tree before the
activation records. The declared order hashes verify against the
committed projection: Architecture SHA-256
`4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a`
equals `sha256sum ARCHITECTURE.md`, and Governance SHA-256
`27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc`
equals the `manifest_sha256` reported by
`python3 oap/bin/check_state.py --repo-root .`
(`activation_matches_current_governance: true`, state ACTIVE, active
`011-a`, report None at observation).

This round is the explicit same-context continuation of the same
unfinished 011-a round after the startup client tool-declaration
failure (observed `codex_0162_tool_declaration` before any
implementation began, the same recovery pattern as 010-j). The sole
control wrapper had already consumed the exact 011-a control before
wake (strategic receipt `.oap-state/control-consumed-011-a.json`); it
was not re-read, no signal was replayed, no waiter or second reader
was started, and no response had previously been attempted.

A trusted strategic clarification arrived before publication
(`audit/contextualization-order-preparation/Root-011-a-internal-handoff-clarification.txt`,
SHA-256
`5b65032796558ba4c92cd08b49260c1d5a801a738b177541d685b324540e5978`,
verified; same scope and existing control): keep the ordinary reuse
result shape and public exports, and take the new internal handoff
data only from the actual live owner entry. The final implementation
follows it: a private owner-scoped entry yields the bound carrier
inside the live verified reuse context, the ordinary
`OwnedReuseOutcome` shape and `__all__` are unchanged, and the
negative authority comes from the actual owner gate.

Transcript `b39a5af44bf21f81301a8495b884a3eb5eb3c3af` (sole parent
`89a62ba6ad2991803b1862270bcf09ac6dc6c1a3`), exactly 3 paths, all
byte-verified against the strategy sources before commit:
- `oap/orders/011-a-owner-verified-source-handoff.md` (exact FINAL
  order bytes, 6,607 B, SHA-256
  `9575685ee0647c37cf459363ddd3eb03f86dc23c65b9c1213524da66fb918be6`,
  byte-identical to the strategy workorders source);
- `oap/active` = `011-a` + LF (6 B, exact);
- `oap/reviews/010-resolution.json` (4,158 B, SHA-256
  `4a683dc06dcd86ed732448231394c40521c6a4054170a2eb5ce9583862c6b615`,
  matching the order's declared digest; byte-exact copy of the
  strategy workorders record carrying decision MERGED /
  `ACCEPTED_010_CONTEXTUALIZATION_SOFTWARE_WITH_EXACT_MERGED_SOURCE_ICA`
  for 010, PR 12, merge commit
  `89a62ba6ad2991803b1862270bcf09ac6dc6c1a3`).

Implementation `2c8dde5fec7e2cd52f8fd3752a1bed23207bb120` (parent
`b39a5af44bf21f81301a8495b884a3eb5eb3c3af`), exactly the three
allowlisted paths, 527 insertions, 0 deletions (purely additive):
- `src/slaif_raggedized_helper/context_worker.py` (+99): the
  private owner-scoped entry `_owned_source_handoff` (a context
  manager mirroring the reuse boundary exactly) invokes the existing
  verified reuse context `owned_annotation_reuse` on the same
  authoritative source and target and yields the private
  record-to-chunk carrier `_SourceHandoff` (job_id, the live original
  target `p.Chunk`, the durably verified `AcceptedContext`) only
  inside that live context. No new gate, I/O, transport, public
  export or parallel verifier; the carrier's construction or nominal
  type supplies no admission authority.
- `tests/integration/test_contextualization_owned_reuse.py` (+316):
  the two new v2 witnesses below.
- `tests/integration/test_contextualization_section_owned_worker.py`
  (+112): the new v3 witness below.

No merge was performed; strategy owns development disposition and any
merge. The 010 closure and future installed/representative gate
evidence are retained untouched.

## Acceptance evidence

1. The internal handoff exposes the exact admitted current
   source/target identity and original chunk with the durably verified
   accepted record and restrictive scope. The trusted owner path
   establishes the pairing within its ownership lifetime. Both
   existing v2 whole-parent and v3 section plans retain their normal
   independent checks. The new input path never initiates an
   annotation dispatch. The existing outputs, including the
   content-free command receipt, retain their shape.
   - The carrier is constructed only from the outcome of the verified
     live-owner path at its yield, inside the reuse context manager's
     `with` block (ownership lifetime); the entry performs the same
     admission, the journal COMPLETE verification, the verified
     durable artifact load, the bounded codec decode, the fresh typed
     re-verification and the final current-policy observation through
     `owned_annotation_reuse` unchanged.
   - The carrier holds `job_id`, the live `target` chunk (the exact
     original target chunk; both positive witnesses assert
     `handoff.target is <the admitted chunk>`) and the exact
     `AcceptedContext` (target chunk ID, generation and
     original-view fingerprints, request identity, model, context
     text, support block IDs and `enriched_scope`, the restrictive
     effective scope re-bound to the source/support registry).
   - v2/v3 independent checks: all 19 existing tests of the two
     suites re-run unchanged and pass (list in Verification).
   - No dispatch on the new input path: the entry signature carries
     no generator (asserted in the bounded-refusals test) and only
     invokes the reuse context; the counted transport stays 1 across
     completion, reopen and handoff in both positive witnesses.
   - Shape preservation: the positive witness asserts
     `dataclasses.fields(cw.OwnedReuseOutcome)` is exactly
     `[job_id, status, accepted, revision, journal]` and
     `cw.__all__` the unchanged closed six-name list;
     `context_command.py` (the fixed content-free machine receipt) is
     not in the changed paths and the receipt's inputs are
     unchanged.
2. A real owned synthetic case shows exact target, generation,
   original view, support scope and text across completion/reopen/
   reuse, with positive handoff through both admitted construction
   versions and a counted no-new-transport observation, under the
   actual trusted current declarations and the existing observation
   and reader gates.
   - v2 whole-parent:
     `test_owned_reuse_source_handoff_binds_verified_record_to_target`
     runs dispatch (RUNNING) -> publish (COMPLETE, CONTEXT_ACCEPTED)
     -> reopen -> the private entry with the bound current
     declarations and `policy_observation=lambda: POLICY` (the
     existing live observation gate); asserts the live target chunk
     identity, `generation_fingerprint == built.generation_fingerprint`,
     `original_view_fingerprint == built.parent.fingerprint`,
     `support_block_ids == (support.block_id,)`,
     `enriched_scope == registry.bind_chunk(target1)` and
     `context == ctx1`; transport count observed 1 before and after.
   - v3 section:
     `test_section_owned_reuse_source_handoff_binds_verified_record_to_target`
     does the same over the genuine admitted
     section_plus_references construction (asserting
     `original_view_fingerprint == adapted.section.fingerprint`,
     the section generation, and the section support pair of exposed
     section support plus referenced body); transport count observed
     1 before and after.
   - Selected/supplied versus observed: the original, target,
     registry, grants/restrictions, template, policy and runtime
     declarations are supplied by the caller and verified by the
     existing admission against the trusted builder configuration
     (supplied, observed at admission); the record identity
     (target, generation, original view, support scope and text) is
     observed at the fresh re-verification during reuse, where the
     existing reader gate (`reader_allows` over the re-bound
     restrictive effective scope) runs; the transport count is
     observed on the owned loopback server (1 throughout); original
     raw availability is observed via SHA-256 match plus
     re-extraction equality in both witnesses.
3. Bounded cases show fixed refusal for a detached codec record or
   ordinary caller-supplied values, wrong target/view or incompatible
   generation, changed current policy/runtime, and a terminal
   rejected or uncertain job. Existing PENDING/RUNNING refusal and
   the verified repair path keep their existing behavior. No rejected
   or uncertain output is promoted and original raw availability is
   preserved.
   - `test_owned_reuse_source_handoff_bounded_refusals`: the closed
     entry surface is asserted exactly (the private entry mirrors the
     reuse boundary; no parameter accepts a detached decoded record,
     an accepted value or a carrier) — no detached `AcceptedContext`
     admission path exists; the durable member's out-of-band
     `decode_accepted` returns the same value but no entry accepts
     it; a wrong caller-supplied target over the verified COMPLETE
     evidence is the fixed pre-journal `"plan"` refusal through the
     actual owner gate; an incompatible generation (changed sampling
     recomputing the generation) is the fixed `"plan"` refusal; after
     the refusals the journal state, the verified locator and the
     member bytes are unchanged, the transport count stays 1 and the
     raw availability is preserved.
   - Wrong view: the decodable member whose original-view identity
     differs leaves its retained RUNNING uncompleted with the fixed
     `"artifact"` refusal (existing
     `test_owned_reuse_altered_original_view_retains_running`,
     re-run and passed).
   - Changed current policy (`"retry"`) and changed runtime
     declaration (`"retry"`): existing
     `test_owned_reuse_changed_current_policy_no_retry` and
     `test_owned_reuse_changed_runtime_declaration_no_retry`,
     re-run and passed.
   - Terminal rejected or uncertain: the foreign-support /
     review-required fixture persists the fixed distinct REJECTED
     terminal raw-only state with no reusable accepted evidence
     (`test_owned_reuse_foreign_support_and_review_raw_availability`),
     and the uncertain transport result persists
     UNKNOWN_COMPLETION with the durable attempt identity and no
     retry (`test_owned_reuse_uncertain_result_durable_identity`),
     both re-run and passed; PENDING/CLAIMED and a RUNNING without a
     verified locator keep the fixed no-retry refusal
     (`test_owned_reuse_running_without_locator_no_retry`), and the
     verified repair path keeps its behavior
     (`test_owned_reuse_interrupted_recover_one_call`,
     `test_owned_reuse_changed_policy_observation_between_repair_checks`,
     `test_section_owned_interrupted_publish_repaired_reuse`),
     all re-run and passed.
4. One exact activation transcript, bounded implementation and
   report-only publication; all allowlisted object changes verified;
   exact current remote PR identity and focused evidence.
   - The transcript is exactly the 3 paths listed above with
     byte-verified unchanged content; the implementation touches
     exactly the three allowlisted paths (implementation commit stat:
     3 files, +527/-0).
   - Remote PR identity at observation: PR 13 OPEN, not draft,
     `headRefOid 2c8dde5fec7e2cd52f8fd3752a1bed23207bb120` equal to
     the pushed branch head, base `main`, `autoMergeRequest null`,
     `mergeStateStatus UNSTABLE` (hosted checks in progress at
     observation).
   - This report is the only change of its commit (verified at
     publication: report-only diff, first parent the implementation
     head).

## Verification

Exact commands and results (implementation head
`2c8dde5fec7e2cd52f8fd3752a1bed23207bb120`):
- Bounded focused suite on the exact committed source (private
  detached worktree at the implementation head, cached local venv
  Python 3.14.4, private scratch under `/dev/shm/oap-011a-verify-1`,
  synthetic inputs only):
  `/home/janezp/codex-work/slaif-raggedized-helper/.venv/bin/python /dev/shm/oap-audit-010-owner-witness-1/box.py /dev/shm/oap-011a-verify-1/src /dev/shm/oap-011a-verify-1/basetemp tests/integration/test_contextualization_owned_reuse.py tests/integration/test_contextualization_section_owned_worker.py`
  with the audit box (SHA-256
  `5cc1f665c892e5fac86a7359559b7e155d07435459e84f6526ebfa0d3630c960`:
  `RLIMIT_CPU (60, 60)`, `RLIMIT_AS` 1 GiB, SIGALRM wall 120 s,
  `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=<worktree>/src`,
  `pytest -q -p no:cacheprovider -rA --basetemp <scratch>`):
  exit 0, 19 passed in ~12 s wall / ~2.8 s CPU, all 19 cases listed
  PASSED (`test_owned_reuse_interrupted_recover_one_call`,
  `test_owned_reuse_clean_publish_then_reuse`,
  `test_owned_reuse_source_handoff_binds_verified_record_to_target`,
  `test_owned_reuse_source_handoff_bounded_refusals`,
  `test_owned_reuse_substituted_witness_cannot_publish`,
  `test_owned_reuse_foreign_support_and_review_raw_availability`,
  `test_owned_reuse_uncertain_result_durable_identity`,
  `test_owned_reuse_generation_and_job_identity_recompute`,
  `test_owned_reuse_altered_original_view_retains_running`,
  `test_owned_reuse_running_without_locator_no_retry`,
  `test_owned_reuse_changed_current_policy_no_retry`,
  `test_owned_reuse_changed_runtime_declaration_no_retry`,
  `test_owned_reuse_changed_policy_observation_between_repair_checks`,
  `test_section_owned_dispatch_publish_and_reuse`,
  `test_section_owned_reuse_source_handoff_binds_verified_record_to_target`,
  `test_section_owned_interrupted_publish_repaired_reuse`,
  `test_section_plan_grants_no_source_authority`,
  `test_section_hidden_block_support_refused_raw_only`,
  `test_whole_parent_entry_preserved`); raw output 2,508 B, SHA-256
  `c129d08a4945010b3dc6b4dd85b2b2c3d128831b4e1705dcb39b341ef8ef8659`
  (private scratch, retained at publication).
- Scoped Ruff (the changed files, the product lint rule set E/F/W):
  `.venv/bin/ruff check src/slaif_raggedized_helper/context_worker.py tests/integration/test_contextualization_owned_reuse.py tests/integration/test_contextualization_section_owned_worker.py`
  -> "All checks passed!"; the full CI lint scope
  `.venv/bin/ruff check src tests/unit tests/integration` ->
  "All checks passed!".
- OAP scaffold: `python3 -m unittest discover -s tests/oap` -> "Ran
  92 tests ... OK"; `python3 oap/bin/check_state.py --repo-root .` ->
  state ACTIVE, active `011-a`,
  `activation_matches_current_governance true`, report None.
- Mock/live distinction: all test evidence is synthetic and offline
  (owned 127.0.0.1 loopback gateway with a unique synthetic canary
  key, deterministic owned fixtures, recorded exact
  paths/bodies); no external network, product services, real keys,
  GPU, model downloads or live model requests; no representative
  measurement was taken (NOT_RUN). No skipped, pending, missing or
  blocked case in the focused suite.
- Hosted CI: the required workflow checks must qualify on the exact
  immutable report head; this report cannot certify its future
  push/checks. At observation the implementation-head run of PR 13 is
  in progress (`mergeStateStatus UNSTABLE`); the separate
  post-publication receipt and strategic review record the terminal
  outcome.

## Documentation impact

- `src/slaif_raggedized_helper/context_worker.py` module docstring:
  new "Owner-verified source handoff (this slice)" section stating
  the internal consumer contract: what must be verified before an
  accepted description can enter a later rendering operation — the
  later renderer obtains the carrier from the real private owner
  entry while that context is live, takes original text from the
  live target (the record binds the target by ID, never the reverse),
  and re-checks the current reader gate on the record's restrictive
  effective scope before any representation use; the handoff is not
  authorization beyond the verified moment, and configuration drift
  converts availability into the existing fixed refusals (no
  cross-generation or post-reconfiguration claim).
- The carrier and entry docstrings document the authority boundary
  (construction/nominal type supplies no admission authority; no
  parameter accepts a detached record; no parallel verifier).
- No CLI, codec, receipt or operator documentation changed; no
  implemented command, measured performance, license clearance or
  readiness is claimed.

## DHA and boundaries

- Order Decision: NONE; no ordered append was made. No consequential
  candidate requiring adjudication was observed in scope.
- Preserved resources: installed services, the actual corpus, client
  selections, user settings, GPU allocations and network exposure are
  untouched; no protected change, tag, deploy, release or auto-merge;
  the 010 closure and future installed/representative gate evidence
  are retained.
- No merge performed; PR 13 remains OPEN for strategic disposition.

## Limitations and remaining work

- Representative baseline NOT_RUN; no measured retrieval or
  enrichment gain attaches to this software slice (009 disposition
  retained).
- Rendering of the versioned enriched representation
  (ARCHITECTURE 11.1), its distinct variant identity, native counting
  and the dense/lexical shared admitted representation remain later
  ordered slices (order non-goals).
- Handoff authority is the verified state at the yield of the live
  context only; any configuration drift (identity, request, plan,
  scope, current declaration, artifact) is an existing fixed refusal
  with no repair or retry.
- Hosted CI on the exact report head is pending at publication and is
  certified separately (post-publication receipt / strategic
  review).
