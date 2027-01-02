# OAP Work Order — M003-a

Status: FINAL
Identifier: M003-a
PR mode: CREATE_NEW_PR
Branch: oap/m003-policy-snapshot
Base commit: 41eb76c835f358b4b9542de95e6ebceb03960326
PR number: NEW
Expected active: M002-a
Provenance: H January 2 traceability maintenance. I baseline0 nine identical functions, skim0 authorization sequence, skim119 stale status. A §13.3.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 3aa31706f3fe90fc442a8249334a9a7de61d8af539252cae93ac2ae4c6edbc5c

## Objective
Give a reviewer one definition of how both query authority and pin eligibility reconstruct a fresh verified policy from an existing admission and bind the principal's grants. Keep the two distinct callers and all lifetime observations. The threat is diverging interpretations of the same captured permission or accidental trust in detached mutable values.

## Dependencies and current state
M002 merged #119. Product objective paused unresolved. Only behavior-preserving maintenance authorized. Read docs/OAP-RUNBOOK.md maintenance, docs/security-traces.md, private_policy_request admission contract, both consumers and relevant supplied_policy and raw_lexical_search contracts. Inspect other uses of the named private functions, especially monkeypatches in test_private_online_retained_request_query. Source and anchor tests follow.
7a29e90a0667eefa284dc6575ad949649d2a7b8005e9e5b3701bd718a25cc268  src/slaif_raggedized_helper/private_online_query_authority.py
e793bb1dee57a1a419ec412bc203d897af90888396b77b9974058e7560013448  src/slaif_raggedized_helper/private_policy_pin_eligibility.py
08b5d1c4350045d3f7aa91526430b778cac62f284ad1328736d0bcd8c5b33e98  tests/unit/test_private_policy_pin_eligibility.py
db7dacafb2937d70d6f52e594ce76d70ce515d6a029627ad57cc1b58d3630512  tests/integration/test_private_online_query_authority.py

## Allowed paths and scope
Only the two consumer source files above, new src/slaif_raggedized_helper/private_policy_snapshot.py and tests/unit/test_private_policy_snapshot.py, docs/security-traces.md, STATUS.md, exact maintenance pointer, order, M002 resolution and matching report. No edits to existing tests. No other modules.

## Non-goals
No product features, external behavior or formats, structural test edits, serialization helpers, hardware work, timing or authority redesign. Keep _genuine_recheck, _remaining_ms, _still_within and _borrowed_owner local with original clocks, locks, cutoffs and sequencing. Query-only operation checks and enriched capture and pin-only scope evaluation remain local. No generic framework.

## Acceptance criteria
1. BEFORE product edits, write characterization tests against both existing consumers and run those on unchanged source. Send evidence including test SHA and exact base. Freeze expectations. Verify isolated reconstruction and actual policy identity, fresh copy behavior, caller-specific refusal class, suppression, input type/subclass, restrictions None vs empty, principal mismatch, grant mutation and refusal precedence. Exercise č š ž, NaN, duplicate keys at actual wire boundaries via existing cases or additional tests where applicable. Do not invent a parser or alternate serializer.
2. Share only proven identical in-memory policy rules (_isolated_policy_snapshot, _admitted_principal_grants, _bounded_admission, _bound_grants, _validated_restrictions) where binding and behavior can be preserved. Keep local private signatures and collaborator seams, including _bound_grants calling the locally observable _bounded_admission. Retain all exact types, call order, counts, ownership, refusal construction, cause handling and identity comparisons at their original exception boundaries. Prefer direct shared functions with a caller-specific refusal type, narrow wrappers and explicit imports. No new broad catches, caches, timing reads or global settings. If a distinction precludes sharing, leave it and report. Do not change any expected value.
3. Check all affected call sites and replace duplicate implementation bodies with one definition per shared rule. Explain why isolation and repeated validation are necessary. Update affected links, including shifted code below helpers. Trace one definition to both consumers and characterization tests. Update the stale reader queue item to distinguish scoped M002 proof from fresh requests, preserve baseline history, append supplied status bytes and measured current metrics.

## Verification and negative evidence
Synthetic checks only. Run new tests before and after plus both anchor suites above, retained request query integration and relevant supplied wire and selection checks. Demonstrate new tests fail on isolated deliberate changes to identity and grant checks. Use both Python versions for focused checks. Inspect private imports, current source references, AST findings, links, Ruff, both state checks, whitespace and unchanged tests. Full hosted implementation and report CI per docs/CI.md. No weakening or skipping requirements.

## Documentation
Concise reader-facing guarantee → code → tests, explicit remaining distinctions and status. Record initial test hashes, final delta and strongest objections.

## Runtime and protected resources
Isolated synthetic fixtures, no real data, GPU, deployment, service mutation, external model, FIFO or tmux. Authorized repo operations only. No settings changes.

## Deferred human adjudication
- Decision: NONE

## Publication and report
Return staged candidate before publication for independent review. Publish only after follow-up. Wait for successful hosted implementation CI and strategic follow-up before immutable report. Use dedicated maintenance runtime to verify SELF. No merge.
