# OAP Work Order — 010-a

Status: FINAL
Identifier: 010-a
PR mode: CREATE_NEW_PR
Branch: oap/010-contextualization-jobs
Base commit: bc927a5f65cb78946fc1a5be8754683d7db4fa98
PR number: NEW
Expected active: 009-bn
Provenance: H activated MVP, A ARCH 7.3, 8.2, 10.1–10.2, 13.2 and 17, I exact parent-input and validation-resume source maps.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Construct a bounded original-backed text annotation request over a stable parent
view, with two target chunks witnessed through the established loopback gateway.
Bind generation identity to the original view, target and explicit generation
dependencies. This first software scope addresses whole-parent request construction.

## Dependencies and current state

PR 11 merged through the expected-head check and exact main tree verification.
Main CI run 50754337956 qualified the exact merge tree. The Root-authored `oap/reviews/009-resolution.json` is already present untracked, byte-identical to `audit/009-resolution.json` SHA256 `9cb58d22369961630ccbea2c2448036309799b47f845118264a2437d6816d8f5`. Include it in the first transcript. Copy the exact shared source index `workorders/010-a-source-inputs.json` SHA256 `396943da2763eb42489005521429069fcb9381923db3aebc5acd698eaf80dd6b` to the identically named file under `oap/reviews/` in that commit. Copy the exact software-scope disposition and retained live gate in `workorders/010-a-009-software-scope-replan.md` SHA256 `07333e057374347f4dc0d35076d9c21dffe5e2b05079d0907e370fe34e372a7b` to the identically named file under `oap/reviews/` in that same transcript. The representative baseline remains NOT_RUN and
its gate is retained for authorized comparative work. The separate result and
job lanes prepare source changes on the same verified base.

## Allowed paths and scope

- `src/slaif_raggedized_helper/context_generation.py`
- `tests/integration/test_parent_request_seam_composition.py`
- `docs/contextualization.md`
- The strategic prior resolution, source index, order, active pointer and immutable coding report.

## Non-goals

The sibling lanes own result validation and job recovery. A later scope covers
section-plus-references, installed profile qualification and measured cache use.
Production actions require separate authority.

## Acceptance criteria

1. Use a structurally validated structured-text original, the exact revision and
   extraction, ordered original block records and one target chunk from that
   same scope. Reuse `Registry.bind_chunk` and the existing all-labels scope check.
   The caller grants and restrictions are explicit. Scope rejection occurs before
   generation input becomes usable, with no gateway call. The portable owned proof
   can use real structured-text extraction and the existing deterministic chunk
   counter fixture. Any native-bundle proof uses the established hosted runtime.
2. The nominal annotation `GeneratorRequest` carries a trusted instruction and
   two ordered semantic items. The first is the deterministic complete approved
   parent serialization, the second is the target ID, original source fragments
   and text. Existing gateway item ordering preserves that separation in the
   actual owned loopback envelope. No prior generated output becomes source.
3. Use a versioned canonical internal parent fingerprint and a separate per-target
   generation fingerprint, with explicit model/adapter, template and sampling
   dependencies. The parent digest remains stable across two targets; a changed
   original view or generation dependency invalidates relevant identity. Scope
   the first budget to inspectable UTF-8 bytes with the existing schema limits,
   an explicit finite deadline and a capped requested output. Keep profile and
   rendered token observations in their actual categories.
4. Execute the actual owned loopback witness with two distinct target suffixes.
   Observe preserved prefix bytes, one request per valid target, zero requests
   after denied scope or structural budget, and actual safe usage reporting.
   Verify scoped Ruff and the complete required hosted jobs on the report head.

## Verification and negative evidence

Use the existing synthetic source, provenance and gateway fixtures. Compare actual
recorded requests, not only constructed DTOs. Admit no real model or corpus use.
Keep declared authorizations, test-local accounting and qualified route claims separate.

## Documentation

Record source and scope preconditions and the established structural budget.
Describe the distinct gates for section-plus-references, installed token accounting,
validation/reuse, and cache measurements.

## Runtime and protected resources

Boxed local tests use test-owned files and loopback transport. Use the existing
hosted CI and the activated OAP response protocol. Live authority NONE.

## Deferred human adjudication

- Decision: NONE

## Publication and report

After final activation, create a unique 010 PR from exact verified main. Commit
the strategic transcript first and the allowed implementation second. The one
immutable coding report is a sole child of the implementation, binds literal
implementation SHA and SELF, and carries actual observed evidence. Publish the
exact remote head and use the original response wrapper once.
