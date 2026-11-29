# OAP Coding Report — 009-bc

Identifier: 009-bc
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 11
Branch: oap/009-evaluation-baseline
Base branch: main
Implementation head SHA: f0cc900f5bfdf806d5000245183da785b55858e5
Report publication commit: SELF

## Work and scope

Exact Root FINAL order 009-bc (AMEND_EXISTING_PR on PR 11, round base
5ed896b7b747a0093080f2d3de5754431174863a — the exact 009-bb report head whose
bound prior resolution (SHA-256
25b61bb1b1fd12148457d173ae08641cd3fb0051cc84d0ee0be1d93afaa6e592) recorded
ACCEPT_EXACT_RECEIVING_SCOPE_CONTINUATION_ONLY at GitHub run 46184150001
attempt 1: all five required jobs and every required step successful at both
Products, ordered 1,440 + 2,000 units and 1,012 integrations each; remote
main 5a7b41cc512cf883b5b2cb92d87554b4d24e685b).

GitHub reconciliation before any edit: PR 11 is the unique open non-draft PR
with head branch oap/009-evaluation-baseline at exactly the round base
(headRefOid 5ed896b7b747a0093080f2d3de5754431174863a, state OPEN, mergeable
MERGEABLE, no auto-merge request, not cross-repository); local HEAD equaled
the remote head, and the working tree carried only the approved control
paths (oap/active exactly 7 B "009-bc" + LF from "009-bb", and the new
untracked order byte-identical to the strategic workorders copy, SHA-256
5f94ebc623199ec6e5005f107a9a6e4117ec363397dd9f1fbf55aeac530aa352). The bound
receiving index was copied byte-exact to
oap/reviews/009-bc-evaluate-supplied-and-derived-index.json (SHA-256
ab86bc9edb178a7adb265b4e797598907feb5313bcd150641f63e547b4c6427f) and the
prior resolution to oap/reviews/009-bc-prior-resolution.json (SHA-256
25b61bb1b1fd12148457d173ae08641cd3fb0051cc84d0ee0be1d93afaa6e592).

The four exact product objects for bounded supplied ingress and corrected
existing-only derived observations are received by exact content transfer
from the two independently reviewed donors: the supplied-lifecycle lane
PAR-009-EVALUATE-SUPPLIED-LIFECYCLE-A (implementation
038f77021d7801219d6030e3d35ee06dcf4248a8 on base
5cbd96d596f4e1e1f8e249a226bb2b6394d1f853, report-only child
e63fdc04e5a6c0fe44eaa912a4de31f1ebd0eff4, lane report SHA-256
f11b8185f0305c28e7d7dff9209ec7f62f2170e097c6574fc5359dd5ebd39610) and the
corrected derived lane PAR-009-EVALUATE-DERIVED-FINAL-A (implementation
de402153c58bb1eac868c572aa59da34a4a3c206 on base
b81b82ac9ffc92d10438144e7c06951f4969f67d — itself the exact report-only child
of the predecessor PAR-009-EVALUATE-EXISTING-DERIVED-A implementation
01c51536558623298fe1570ba4651777e16656df on base
b0bed822c6f1724b702b962b3961a5f809baadf2 — report-only child
8455afacaf231cad186bb79b609fcfd4c740637e, lane report SHA-256
3cb6dea3e94875562c1243e542f3250b86dcfdb4f28893bfecd50d53faea5600,
independent correction resolution SHA-256
77d123d6644e0a016f37877d4a8575e2a85a005858ba555e8710963dc1b986f7). Each
donor is retained as separate reviewed evidence; no donor ancestry was
introduced (the three additive paths were verified absent at the round base;
the single replaced path preserves the canonical receiving preimage).

Three linear single-parent commits: transcript-first four-path commit
d445dfdd7aeba3c6800503fb85950394cb31ad4d (exact order, oap/active 009-bb to
009-bc, both byte-exact review copies); implementation four-path commit
f0cc900f5bfdf806d5000245183da785b55858e5 (the four product content transfers,
exact git-blob extraction); this report-only SELF child.

## Acceptance evidence

1. The genuine strict fixed-end supplied admission and raw grammar are
received byte-exact: src/slaif_raggedized_helper/private_evaluate_credential.
py (17,105 B, git blob 7db70bb305fd27683b5e1607b286f136fa7e3fad, SHA-256
babe217dd9afb4f2ab264ca90042d10ebc48ce7875c0951f129a17f741c534c7) and the
additive composition file
tests/integration/test_private_evaluate_credential_file_composition.py
(41,547 B, git blob 61ea9adc7b5584452f178c56b31aafcfb6e28884, SHA-256
a7965f0c84fd9554c5b65146b8300c172bab0e008989ec8b97f9440ded02460e, absent at
the round base). The received source retains the strict fixed-end admission
and raw grammar, stable owned file and directory associations, bounded reads,
the unchanged original policy end, policy work only after the file cleanup
proof, the fixed ordinary refusal, interruption identity, and clearing of
adapter-owned raw references; the full guarded publisher and the policy
request remain at their protected receiving preimages (verified
byte-identical at the base and at the implementation head among the 66
protected preimages). The combined preview's actual owned checks observed:
caller recovery preserved the actual interruption and the physically closed
pending reservation, and the bounded grammar interruption propagated
unchanged with adapter-owned bytes references cleared.

2. The genuine existing-only derived opening and loading, held root and
linked file associations, fresh final inspection and exact owned known and
pending results are received byte-exact:
src/slaif_raggedized_helper/derived_store.py (28,618 B, git blob
1a6282fd53ee98cfc512c08921817c6c14a6ca66, SHA-256
4ef710ba998499f656eb210c6d28ddc4a6a8aea15eb297efa974bf3042a3082d, replacing
the round-base version) and the additive composition file
tests/integration/test_evaluate_existing_derived_store_composition.py
(50,828 B, git blob d0bffaa75b17e2b86cde476dea82705d7ba9f19e, SHA-256
3c46ea5036a983714316d20ea52bac30feb6c6376fc29740057f07a9249eaed2, absent at
the round base). The independently owned interruption checks preserve the
first actual interruption through a separate later close interruption during
real setup and stable read ("Actual derived setup keeps its first
interruption: True"; "Actual derived read keeps its first interruption:
True"), the store caller recovery and close uncertainty fault path is
refused ("Store caller recovery and close uncertainty: refused"), and the
native refusal cases affirm that no usable result leaves with pending state
while the known close operations remain individually accounted. The shared
raw owner and the qualified originals implementation remain at their
protected receiving preimages, and the shared-owner prefix check passed in
the bound preview.

3. The exact combined preview and checker were run independently at the
implementation head. The bound preview (preview.sh, SHA-256
f29acd56e9a5a5238599fee3e3c600f71d0529ff41a4f4ed1eb1cb0c9e2645d4) passed 341
focused units (341 passed in 8.46 s), collected the eight exact native nodes
only (8 tests collected in 1.30 s, no execution), passed scoped Ruff ("All
checks passed!"), and verified the actual owned setup, read and supplied
cleanup checks with observations byte-identical to the independent preview
record (ownership log SHA-256
81229d96198188443ee0aca4169d8b49ad1fcee63f71360c0c103afc47ff3fe7, transfer
record SHA-256
62cc4b70b9df8ce0eadbb98c2c6ac02f3741919198704db9649bf5f747cb5a1d, Ruff log
SHA-256 82b3e6a6c090a57601d22943bd23fca9218d1031dbe5a7b754092f9a156b4f18).
Local native bodies are reserved for hosted CI: the four supplied and derived
native nodes were collected only. The isolated derived coder's earlier local
run of the native refusal body, contrary to that isolation rule, is excluded
entirely from qualification by the independent deviation record bound in the
index (parallel/evaluate-derived-final/Root-native-local-scope-finding.json,
SHA-256 c2b35bd5402e711b09fe4e452b4e911212518e495d915d6101b58ee9d9ea250e);
fresh hosted execution at the exact receiving report head is required.

4. The exact transfer checker (check-exact-transfer.py, SHA-256
1e68d4f92c6c21687c1c7ade6c6b440673509b99d498430713202d79b67e75a6) verified
the full chain at the implementation head (exit 0): canonical base and
transcript controls (exact order, active LF, both review copies), all three
donor bases, report parents, report bytes and order bytes, all four
transfers with mode/blob/bytes/SHA-256 equal to the index, exactly four
implementation paths, and all 66 protected preimages byte-identical at the
base and at the implementation head. Hosted acceptance at the exact published
report head requires all five required CI jobs and every required step
successful, each Product passing its exact ordered 1,440 + 2,000 unit
inventory and 1,016 integration cases including the exact two supplied and
two derived native node IDs from the receiving preview, with reference
protected objects, transcript/implementation/report-only ancestry and current
head verified before asserting scoped development evidence.

## Verification

Commands and results at the implementation head
f0cc900f5bfdf806d5000245183da785b55858e5, boxed /dev/shm scratch
oap-root-bc-combined.9FJCmUML (0700, private TMPDIR, separate basetemps,
timeout -k 5 120 prlimit --cpu=60 --as=1073741824,
PYTHONDONTWRITEBYTECODE=1, OPENBLAS_NUM_THREADS=1, RAYON_NUM_THREADS=1,
single pinned Ruff core):

- `bash audit/009-bc-combined-receiving/preview.sh` (script SHA-256
  f29acd56e9a5a5238599fee3e3c600f71d0529ff41a4f4ed1eb1cb0c9e2645d4):
  341 passed in 8.46 s; 8 tests collected in 1.30 s (collect-only); Ruff
  "All checks passed!"; five bounded owned observations (above).
- `python3 audit/009-bc-combined-receiving/check-exact-transfer.py <repo>
  <strategic_home> f0cc900f5bfdf806d5000245183da785b55858e5`: exit 0 with
  the full chain record (base 5ed896b7..., transcript d445dfdd...,
  implementation f0cc900f..., four transfers, 66 preimages).
- `python3 -m unittest discover -s tests/oap -v`: 92/92 OK in 64.018 s
  (OAP scaffold inventory).
- `python3 oap/bin/check_state.py --repo-root .`: exit 0, state ACTIVE
  009-bc, activation matches current governance (manifest SHA-256
  658fe7f9b00a14d1098fcb1c098a4a8cf79ce883efda0a8e88e26ad590159d90), declared
  52,064 B, tokens UNMEASURED.

Mock/live distinction: every local check uses owned synthetic fixtures and
fault-injection tests in the boxed scratch; the eight native integration
nodes are collect-only locally, so real native execution and the ordered
hosted inventories remain the authoritative hosted job logs.
Implementation-head CI already observed: none started at publication — the
report-head run is PENDING and is expected to gate all five required jobs
and every required step successful, exact ordered 1,440 + 2,000 units and
1,016 integrations in each Product (recorded for strategic review; base run
46184150001 attempt 1 was verified successful at 1,440 + 2,000 units and
1,012 integrations). This report does not certify its future push or any
future check.

## Documentation impact

No behavioral documentation changed: this round is exact source receipt
only, and docs/evaluation.md, STATUS.md, ARCHITECTURE.md, the governance
manifest and the CI workflow are protected preimages verified byte-identical
at the base and at the implementation head. No implemented commands, measured
performance, license clearance or readiness is claimed.

## DHA and boundaries

Decision: NONE. No ordered critical append and no new consequential
candidate were produced; the two donor reports, the predecessor lane report
and the independent correction/deviation records remain protected by the
bound index. Preserved: dependency pins (uv.lock, pyproject.toml), runtime
configuration, the current PR state, all 66 protected preimages and
unrelated work. No merge, no auto-merge, no tag/release/deploy, no model or
profile change, no nested or helper agents.

## Limitations and remaining work

- The report-head CI run is PENDING at publication; ordered acceptance
  requires all five required jobs and every required step successful with
  exact ordered 1,440 + 2,000 units and 1,016 integrations in each Product,
  including the exact two supplied and two derived native node IDs.
- Local native integration nodes are collect-only; the isolated derived
  coder's earlier local native refusal runs are excluded from qualification
  by the independent deviation record, and real native execution evidence
  comes from the hosted job logs.
- The named command, installed runtime qualification and representative
  evaluation remain separately gated and were not touched.
- Whole 009 remains PARTIAL; the baseline remains NOT_RUN.
