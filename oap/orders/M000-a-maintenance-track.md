# OAP Work Order — M000-a

Status: FINAL
Identifier: M000-a
PR mode: CREATE_NEW_PR
Branch: oap/m000-maintenance-track
Base commit: b0c8b26591d78d60ea617eb49a1a0c84ed5240c7
PR number: NEW
Expected active: NONE
Provenance: H 2027-01-02 separate OAP maintenance track authorization and traceability mandate. E product transition refuses both missing resolution and duplicate 014.
Architecture SHA256: 4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
Governance SHA256: 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc

## Objective
Make the trace from a maintenance order to its unique reviewed PR, implementation and report independently inspectable. Remove the obstacle of 101 historical product PRs without changing product sequencing or implying product acceptance. Human-authorized maintenance bootstrap. Use fresh assigned subagents with scoped one-use control and response receipts instead of the paused product client. No product FIFO actions.

## Dependencies and current state
Verified main as above, product 014-am paused unresolved after #116. Maintenance starts empty. Single maintenance active pointer oap/maintenance/active, IDs M000-a through M999-zz, branches oap/mNNN-slug, shared orders and reports with M-prefixed filenames, oap/reviews/MNNN-resolution.json. Preserve separate product paths, parsing and validation. Product remains the default. Do not select a track by incidental filesystem state.

## Allowed paths and scope
oap/bin/oaplib.py and optionally a focused oap/bin/maintenance.py, tests/oap/test_maintenance.py, docs/OAP-RUNBOOK.md, oap/governance/MANIFEST.json for exact changed governance hashes. Include unchanged strategic oap/orders/M000-a-maintenance-track.md and oap/maintenance/active. Report only in oap/reports/M000-a-maintenance-track.md. Existing helper hash 74aa59ae22d6937012fbcf7068eb3582de248fa98b231f023cdd89c113610058.

## Non-goals
No edits to product, past activation, checks, workflows, law, settings, product clients or 014. No new release, hardware, network service or data authority.

## Acceptance criteria
1. Keep the existing default behavior. Add explicit maintenance selection for validation, publication, check and report verification. Use shared checks. A maintenance runtime must opt in explicitly and match its track. Never route maintenance to product waiters, prompts or product active. Document isolated fresh-subagent control/response transport under supervisor lock with immutable one-use OK and consumed receipts, no direct product pipe use. Strategy owns control and independent remote verification. No change to product signaling.
2. Enforce immutable order, LF pointer, exact base, current hashes, suffix and successor, unique PR, live prior resolution and report-only SELF including activation bytes. Product history cannot count toward maintenance. Keep concurrent open OAP exclusion. Reject cross-track IDs, branches, expected active and report confusion. Both transcripts remain checkable. Keep DHA NONE for maintenance, no weakening human gates.
3. Pin product behavior first using new synthetic tests that pass on unchanged base before maintenance changes. Include malformed IDs, Unicode č š ž, NaN, duplicate metadata, types and subclasses where applicable. Then test maintenance publication, dry-run, replay, transition, ambiguity, disposition and report failures, activation preservation. Use disposable fixtures, isolated mutation evidence and unchanged expectations. Explain threats where checks matter.
4. Reducing the trace to one named command for inspection and one report verifier resolves the programme provenance obstacle. Document examples, common failures and explicit bootstrap path in runbook. No exception for this PR in shipped validation.

## Verification and negative evidence
Use C01 compact context, synthetic tests only, python3 -B -m unittest discover -s tests/oap, both state checks, git diff --check and independent review. Capture actual counts and isolated failing mutation results. Full hosted .github/workflows/oap.yml for implementation then report heads per docs/CI.md. No skipped required jobs. No changing expected values or weakening guards.

## Documentation
Explain branch, numbering, pointer, runtime isolation, receipts, paused product and both reviewer commands. Source and manifest must agree. Keep the original activation digest anchored to the base.

## Runtime and protected resources
No real data, GPU, service, external model, deployment, release, FIFO, tmux or unrelated files. Local synthetic tests and authorized GitHub repo operations only. Use existing GitHub noreply identity for this repository per prior merge history. No Git settings changes.

## Deferred human adjudication
- Decision: NONE

## Publication and report
First return local candidate, exact changed paths and tests to strategy. Only on follow-up publish reviewed implementation to the named branch and PR. After successful implementation CI, publish sole report per C06, verify remote and respond through assigned maintenance supervisor. Do not merge. No superseding activation.
