# OAP Work Order — 014-m

Status: FINAL
Identifier: 014-m
PR mode: AMEND_EXISTING_PR
Branch: oap/014-authenticated-answer-api
Base commit: 2d978230d5701a3ccbdbcb95e83f969d29811d28
PR number: 16
Expected active: 014-l
Provenance: H activated development. A 13.3–13.4, 16.1–16.4 and 19.5. I exact local candidate reviews and complete 014-l receipt. E the bounded short-receive and finite refusal status fixtures.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective

Receive the reviewed request body, readiness projection and finite transport
refusal components on PR 16. Preserve the accepted request identity, original
absolute end, byte limits, finite status codes and public content boundaries.
Keep the isolated serving fixtures independent of installed model capability.

- `online-serving-status-projection`
- `online-serving-fixed-body-read`
- `online-serving-transport-refusal`

## Dependencies and current state

The exact receiving base is the 014-l report `2d978230d5701a3ccbdbcb95e83f969d29811d28`. Accepted main is
`1c7b2e9befa17a2fb8aee8997f46dddc03910139`. All five required hosted checks succeeded on that head, including
the complete ordered unit inventories and both integration runs. The review
record `workorders/014-l-receiving-resolution.json` has SHA256 20b0dd0464feda26105ecee71a8110e74edba7187ec664396e58978c344c50d2.
The index `workorders/014-m-serving-receiving-index.json` has SHA256 01742c732702d5801ebb5e85e62a6e2e3a7a80098eb3d3ad73749b5cd022b29a. The verified
product-only tree is `4a192dd3c1ed4ddef77adcc6cff51170192e9d6b`. Its bounded same-process proof has SHA256
717e7772db12a547ac87f4bc7e45a5458a440051768d1a919f9157e0bc5a16ce.

## Allowed paths and scope

The transcript changes only `oap/active`, this exact order under
`oap/orders/`, the unchanged index under `oap/reviews/`, and
`oap/reviews/014-l-receiving-resolution.json`. The implementation child owns
exactly these indexed product paths. Commit one report-only child.

- `src/slaif_raggedized_helper/private_online_http_body_read.py`
- `src/slaif_raggedized_helper/private_online_refusal_wire.py`
- `src/slaif_raggedized_helper/private_online_serving_status.py`
- `tests/integration/test_private_online_http_body_read.py`
- `tests/unit/test_private_online_authentication_outcome.py`
- `tests/unit/test_private_online_refusal_wire.py`
- `tests/unit/test_private_online_serving_status.py`

The body test postimage includes the exact independently checked short-receive
patch in the index. The test records the actual bytes delivered per owned
receive and checks the requested bound, delivered count, byte equality and
restored timeout. The earlier bounded case returns each full body while the old
fixture assumes full-length chunks. The corrected fixture passed the bounded
short-receive case. The finite status expectation changes its existing closed
set to include the reviewed 429 outcome. All other indexed bytes come from the
exact independent donor reports.

## Non-goals

The normal serving handler, live qualification, real data and service setup
remain separately scoped.

## Acceptance criteria

1. Reconcile exact main, PR head and the original consumed control. Commit the
   strategic transcript unchanged in one child.
2. Stage the indexed regular blobs unchanged from the verified product-only
   tree. Check every preimage, the two ordered test changes, complete changed
   path set, scoped Ruff and clean diff. Record the exact retained source
   and fixture identities.
3. Prove the fixed serving availability and refusal boundaries, owned finite
   413, 429 and 504 outcomes, incomplete nominal outcomes, body completion
   and following-byte preservation in bounded synthetic fixtures. Run
   the same combined receiving order on Python 3.14 and 3.12 with zero skips.
4. Commit the immutable SELF report as the implementation's sole report child.
   Push on the same numeric PR and verify the exact remote report and topology.
   The receiving gate requires all five hosted checks, both ordered unit
   inventories and both complete integration inventories on that exact head.

## Verification and negative evidence

Use the locked synthetic setup and private short Unix-socket scratch.
Bound each targeted group to wall 120 s, CPU 60 s and AS 1 GiB. Keep
the required workflows and product acceptance outside the fixture correction.

```bash
strategic=/home/janezp/codex-supervision/slaif-raggedized-helper
python3 -B /dev/shm/oap-014-verify-continuation-transfer-v4.py \
  "$strategic/workorders/014-m-serving-receiving-index.json" "$strategic/workorders/014-m-reviewed-serving-receiving.md" \
  "$transcript_sha" "$implementation_sha"
```

## Documentation

Record Setup, verification, exact Git identities, scope limits and remaining
normal entry work in the canonical report.

## Runtime and protected resources

Baseline NOT_RUN. The current authorized scope is isolated software
verification and same-PR publication. Preserve protected resources,
external visibility, service setup and release state.

## Deferred human adjudication

- Decision: NONE

## Publication and report

Report the literal `Implementation head SHA: <sha>` and
`Report publication commit: SELF` lines. DHA NONE. Use the original canonical
response helper once from the canonical repository after the report reaches
the exact remote head. The designated strategic wrapper consumes and verifies
that response.
