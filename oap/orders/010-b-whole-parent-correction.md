# OAP Work Order — 010-b

Status: FINAL
Identifier: 010-b
PR mode: AMEND_EXISTING_PR
Branch: oap/010-contextualization-jobs
Base commit: 1627c3a4075043c6146b2fa2ac89c1d2bae53222
PR number: 12
Expected active: 010-a
Provenance: H activated MVP, A ARCH 10.1–10.2 and 13.2, E an owned whole-parent request omitted the target's original block.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Require the complete approved extraction at the whole-parent request entry and
bound serialization work by the existing structural byte budget. Preserve the
stable-prefix loopback proof and independently check the absence of dispatch on an
incomplete-parent refusal.

## Dependencies and current state

The exact 010-a implementation accepts a contiguous supplied subset by checking each
row against its registry and adjacent orders, while the target binds against the
full registry. The independent owned fixture in
`audit/contextualization-order-preparation/Root-parent-incomplete-view-finding.json`
observed a usable request with only one of three parent blocks and with the target's
original fragments absent from the parent item. The 010-a PARTIAL report and consumed response are reconciled on the exact PR 12 head.
At disposition, report-head run 50765285452 attempt 1 was in_progress.
Copy the exact strategic disposition `workorders/010-b-prior-resolution.json`
SHA256 `361689554cc59591e9ae295c7b12d4ca93e6655966541d0a5fe6dbfa1e3239be` to
`oap/reviews/010-b-prior-resolution.json` in the same transcript commit as this
order and active LF. Baseline NOT_RUN. DHA NONE.

## Allowed paths and scope

- `src/slaif_raggedized_helper/context_generation.py`
- `tests/integration/test_parent_request_seam_composition.py`
- `docs/contextualization.md` only for precise whole-parent or budget wording.
- Exact order, active, prior disposition and immutable report.

## Non-goals

Section-plus-references, model qualification, response validation, durable jobs and
enriched retrieval remain separately scoped. The active sibling assignments continue.

## Acceptance criteria

1. The normal builder compares its supplied ordered view to the complete verified
   registry selection for the target revision and extraction before constructing any
   usable parent input. Reuse the registry's existing exact-revision/extraction
   identity semantics. The full view includes every target fragment. Same-revision
   blocks from other extractions remain ineligible.
2. The original structural budget counts the exact UTF-8 parent serialization
   while bounding materialization work and memory to the configured cap plus one
   individually bounded original block and marker. Reject a byte over the cap.
   The exact authorized successful view keeps stable serialization and changing
   original material invalidates the appropriate identities.
3. Execute an owned two-target loopback pass and an incomplete contiguous-parent
   refusal with no dispatch, including one subset that omits a target original and
   one that contains the target but omits another original block. Verify a precise
   parent-byte boundary. Preserve the existing scope, usage and fingerprint proofs.

## Verification and negative evidence

Use the existing synthetic source, provenance and loopback fixtures plus the
independently observed owned three-block source shape. Verify scoped Ruff and
new exact report-head hosted checks. Record the observed 010-a run state and
preserve its immutable result. A pending or superseded run is not passing evidence.

## Documentation

Describe the actual complete view check and structural budget. Record installed
token and semantic evidence under their respective gates.

## Runtime and protected resources

Use private test-owned fixtures and established CI. Live authority NONE.

## Deferred human adjudication

- Decision: NONE

## Publication and report

Use one transcript commit, one bounded implementation and one report-only sole
child on the same PR 12. Publish the exact report and complete the original
response protocol. Development acceptance remains strategic.
