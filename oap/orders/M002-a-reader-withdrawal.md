# OAP Work Order — M002-a

Status: FINAL
Identifier: M002-a
PR mode: CREATE_NEW_PR
Branch: oap/m002-reader-withdrawal
Base commit: fb1c952f7894089ab8cd18c345bcaf37a88bf844
PR number: NEW
Expected active: M001-a
Provenance: H January 2 maintenance programme. I trace0, trace1 and trace118 reader-only evidence gap, skim118 attempts finding. A architecture §13.3.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 3aa31706f3fe90fc442a8249334a9a7de61d8af539252cae93ac2ae4c6edbc5c

## Objective
Shorten the trace from a reader losing a grant to zero Gateway receipts on the checked text route. Pin existing behavior only. An indexed source, its document membership and its revision remain unchanged. The reader, operation and grant are distinct from source membership. Counting itself exposes prompt bytes. The counter, transport and receipt observations must stay distinct.

## Dependencies and current state
M001 merged #118. 014-am paused unresolved. Use docs/OAP-RUNBOOK.md maintenance track and C01. Relevant guide docs/security-traces.md, private_online_answer_owner 504–528, private_evidence_answer 87–105 and 238, private_policy_request 131–154 and 225–238, model_clients/gateway 1460–1501. The selected publication change invalidates authorization even before interpreting the new grants.

## Allowed paths and scope
b1b1ca721b79996ce9e8818c6c2721fa50d53eec961b5022ceff08a7b1901cb2  tests/integration/test_private_online_serving_dispatch_withdrawal.py
2d3470e8f308206c6c7976ac721f04664d9ad805619229bb40f19f86afd5942c  tests/integration/test_private_online_serving_plan_withdrawal.py
c45f177192489206b9ca084ead4b7691ec8bd6957046e2995a1fe227bc43446d  docs/security-traces.md
13fd5ec68f0b4f8cc16628ae2dbb0a9fdd2592fe5569416b954614c2f6f5ed29  STATUS.md
Only these four files plus supplied active, exact order, exact oap/reviews/M001-resolution.json and ordered report. Keep test builder independent from production serialization. Prefer pure extension of existing fixture and existing parametrization with stable old node IDs. Do not copy the full journey.

## Non-goals
No product edits, behavior change, new public interfaces, model calls, policy format, approval, timing, mutable expectation or defensive check changes. No change to other fixture families, workloads or CI.

## Acceptance criteria
1. First characterize the reader-only change on the unchanged implementation. Prove the original fixture bytes and distinct valid installed publication differ solely in one answer principal grant dimension, preserving other principals, all document pairs, operations, verifier, source and snapshot. Do not substitute removal of document membership. Preserve all old test cases, identities and assertions.
2. Add first-count and retry-count reader cases, using the existing controlled loopback path. Pin indexed hit, successful pre-exposure, exact count and transport attempt ordering, no Gateway receipt or registration, exact refusal, cleanup and stable-retry control. No weakened expectations. A deliberately broken isolated version must fail the new tests at the intended boundary.
3. Update the dispatch trace with exact links/lines including adapter, measured attempts versus deliveries and explicit limitations. Do not imply recall, grant comparison at dispatch or all callers covered. Preserve other guarantees. Append strategic status bytes supplied by supervisor then measured current test lines, AST groups, outcomes and remaining limits. Report any behavior gap separately.

## Verification and negative evidence
Synthetic test-only change. Run both affected files on unchanged product on Python 3.12 and 3.14 with isolated fixtures and unchanged assertions. Inspect existing serialization boundary characterizations for č š ž, NaN, duplicate keys, wrong types and subclasses. Reuse pertinent checks where inputs are parsed. Do not create a parser or change any valid wire format to add irrelevant data to the dispatch test. Pin the new cases against an isolated deliberate change, record expected failure, preserve product tree. Both state checks, lint, diff whitespace and full hosted CI on implementation and report per docs/CI.md. Include exact counts. No reduction.

## Documentation
Only update the relevant text and links in the guide and STATUS. Include no machine-specific data in reports.

## Runtime and protected resources
No GPU, real records, model download, service changes, product signals, tmux or FIFO. Synthetic loopback tests and authorized GitHub repo operations only. Use temporary copies for mutation, no writes to source or installed tools.

## Deferred human adjudication
- Decision: NONE

## Publication and report
Return local staged candidate before publication for independent review. Publish implementation only on follow-up. Wait for successful hosted implementation CI and strategic follow-up for report. Verify SELF and report-only parent via maintenance runtime. Respond to isolated supervisor. No merge.
