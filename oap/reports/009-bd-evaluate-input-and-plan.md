# OAP Coding Report — 009-bd

Identifier: 009-bd
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 11
Branch: oap/009-evaluation-baseline
Base branch: main
Implementation head SHA: 73193c06c3e698bd6929e1fabefa032ac92b4877
Report publication commit: SELF

## Work and scope

Exact Root FINAL order 009-bd (AMEND_EXISTING_PR on PR 11, round base
44ee78dcbae228b0a89377cd3d5288d318d53164 — the exact 009-bc report head whose
bound prior resolution (SHA-256
63746fc909138556dab7ac545e40b18aa0a40f67d7f8079a47faaf0f0ec4ed03) recorded
ACCEPT_EXACT_RECEIVING_SCOPE_CONTINUATION_ONLY at GitHub run 46202511632
attempt 1: all five required jobs and every required step successful at both
Products, ordered 1,440 + 2,000 units and 1,016 integrations each; remote
main 5a7b41cc512cf883b5b2cb92d87554b4d24e685b).

GitHub reconciliation before any edit: PR 11 is the unique open non-draft PR
with head branch oap/009-evaluation-baseline at exactly the round base
(headRefOid 44ee78dcbae228b0a89377cd3d5288d318d53164, state OPEN, mergeable
MERGEABLE, no auto-merge request, not cross-repository); local HEAD equaled
the remote head, and the working tree carried only the approved control paths
(oap/active exactly 7 B "009-bd" + LF from "009-bc", and the new untracked
order byte-identical to the strategic workorders copy, SHA-256
42514d712c60465a90a052be56857d40694a544f4f7aa0fb9a7b8e79fec9b1b3, 5,068 B).
The bound receiving index was copied byte-exact to
oap/reviews/009-bd-evaluate-input-and-plan-index.json (SHA-256
6da23242dec69bc03d5b8259c49d3bae7d0b2970a05bff923cfacee13c157e2c, 22,891 B)
and the prior resolution to oap/reviews/009-bd-prior-resolution.json
(SHA-256 63746fc909138556dab7ac545e40b18aa0a40f67d7f8079a47faaf0f0ec4ed03,
4,470 B).

The four exact product objects for the bounded named input file and the Plan
concordance are received by exact content transfer from the two independently
reviewed donors: the named-input lane PAR-009-EVALUATE-INPUT-FILE-A
(implementation e4080c20a5de49ed4b9b0d809c7a8ad4c02346dc on base
5ed896b7b747a0093080f2d3de5754431174863a, report-only child
ad2ae4826957c09a1e1fdd5b46ba98579c20a2c0, lane report SHA-256
99d750f54ad8096c4e21e0a87b9807bd12094e8c666857b88e7fe34127cef90a) and the
plan-prelude lane PAR-009-EVALUATE-PLAN-PRELUDE-A (implementation
469743ad5c26127dfc9a7ae7c19c3ef880686ab0 on the same base, report-only child
f1a574ab05bad67abdafad9a5cfc973ef9a9a557, lane report SHA-256
a9da11c054a2a7f9ed015ccb642d3ff885d88818dc1f3e27a94bf0d228294f3d). Each donor
is retained as separate reviewed evidence; no donor ancestry was introduced
(the four additive paths were verified absent at the round base and the
canonical Git blob identities were retained).

Three linear single-parent commits: transcript-first four-path commit
f615bb493da09e95c2452f4b603f14f6beb75755 (exact order, oap/active 009-bc to
009-bd, bound index and prior resolution, all byte-verified), implementation
four-path commit 73193c06c3e698bd6929e1fabefa032ac92b4877 (only the four
additive product paths), and this report-only child.

## Acceptance evidence

1. Bounded named file inputs. The 415 scoped local units pass, including the
two additive input-file nodes; the independent owned and terminal checks
observe the actual late release reaching the identical original end and
refusing bytes, the after-read first interruption surviving a later true close
fault with the pending reservation truth retained, the terminal clock faults
after all known closure (ordinary and interrupted) with the fixed ordinary
refusal or the actual interruption identity respectively, and the
adapter-owned byte references cleared from the retained failure frames
(owned.log 286 B: all four lines True; terminal.log 155 B: both observations
correct error=True, cleared owned bytes=True).
2. Genuine two-parser concordance. The 415 scoped local units pass, including
the two additive plan nodes proving the consistent selected IDs/generation,
the exact nominal cohort and the per-case encoder declarations under
filesystem sentinels and bounded forbidden execution seams; the independent
refusal-display check measures all seven displayed refusal cases (invalid
request grammar, entry expiry, genuine declaration name mismatch, genuine Plan
snapshot mismatch, expiry after genuine Plan admission and result assembly,
and the two genuine parser refusals) with the fixed content-free display
suppressed during unrelated caller recovery (display.log 494 B: all seven
"suppressed contextual display = True"); the actual parser interruptions stay
unchanged.
3. Exact transfer graph, protected preimages and ordered collection.
check-exact-transfer.py (SHA-256
8c1961e35cd57efdd66ffb6e68e742808272149e4f5ec157a7182f826f2c7311) exits 0:
transcript parent is the round base, implementation parent is the transcript,
both donor report-only children verify (result COMPLETE, SELF, implementation
head identity, order bytes unchanged), the four transfer paths verify
absent-at-base and byte-exact at both donor implementation and receiving
implementation, and all 74 protected preimages verify at the round base and
the implementation head. The 415 scoped local units pass in the independent
receiving preview (preview-exact-receiving.sh SHA-256
1d9c88e07e0e8a79874b9f4672f198e2f7c2e34983a2b41455a0cf971188638d, "415 passed
in 17.18s"); scoped one-core Ruff is clean byte-identical to the lane record
(19 B "All checks passed!", SHA-256
82b3e6a6c090a57601d22943bd23fca9218d1031dbe5a7b754092f9a156b4f18); the exact
ordered unit collection from this base reproduces Group A 1,440 units
(SHA-256 14fe8402e9c6eb1154b76d642a19b9bddd7a915e4fec2103942bd6eb66d0b8fb,
byte-identical to the 009-bc hosted expected) and Group B 2,004 units (SHA-256
97cc62898fd0cb8212840472afdd886b300c93fbfc374cca087b78689bd7088a), with the
four added unit IDs entering Group B only. The hosted gate requires all five
required jobs and every required step successful at the exact published report
head, each Product passing its exact ordered 1,440 + 2,004 unit inventory and
1,016 integrations: PENDING at publication, recorded for strategic review.
4. Strongest reason to withhold larger acceptance: the received evidence is
pure byte and DTO transfer proof over synthetic fixtures; it provides no
selected-source, hardware, authority or representative-baseline result. The
existing product obligations and native tests stay intact and unchanged at the
implementation head.

## Verification

Exact local proof, all under the ordered envelope (boxed Python with the
physical source, fresh private 0700 /dev/shm scratch
/dev/shm/oap-root-bd-receive.hwXG6eHp, private TMPDIR, separate basetemps,
CPU60/AS1GiB/wall120/KILL5, one Ruff core, PYTHONDONTWRITEBYTECODE=1
OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1):

- `bash audit/009-bd-named-input-receiving/preview-exact-receiving.sh
  44ee78dcbae228b0a89377cd3d5288d318d53164` (strategic home copy, exit 0):
  donor chain, read preimages, transfer absence and byte identity verified;
  focused synthetic run "415 passed in 17.18s"; scoped Ruff "All checks
  passed!"; the three independent synthetic checks (plan refusal display,
  final input read, terminal input clock) all report the ordered True/correct
  lines; collect-only Group A/Group B node lists byte-identical to the bound
  expected inventories (counts 1,440/2,004, SHA-256 14fe8402.../97cc6289...).
- `python3 -B
  audit/009-bd-named-input-receiving/check-exact-transfer.py <repo>
  <strategic_home> 73193c06c3e698bd6929e1fabefa032ac92b4877` (exit 0): base
  44ee78dc..., transcript f615bb4..., implementation 73193c0..., four exact
  transfers, 74 preimages.
- OAP scaffold: `python3 -m unittest discover -s tests/oap` = 92/92 OK in
  64.499 s; `python3 oap/bin/check_state.py --repo-root .` = ACTIVE 009-bd,
  52,064 B declared context, tokens UNMEASURED, activation matches current
  governance (manifest SHA-256
  658fe7f9b00a14d1098fcb1c098a4a8cf79ce883efda0a8e88e26ad590159d90).

Mock/live distinction: every local proof is synthetic and offline (owned
fixtures, no network, keys, GPU, model download or live model request); local
native bodies are reserved for hosted CI. Report-head CI is PENDING at
publication and this report certifies no future push, check or merge result;
a separate post-publication receipt and the strategic review record those
facts.

## Documentation impact

No behavioral documentation changed: the four received objects are private
pure in-package prerequisites without CLI, public API or configuration
behavior; the existing architecture, evaluation and runtime documents,
dependency locks, selected pin, store, publication and native evidence remain
the indexed protections verified unchanged.

## DHA and boundaries

Ordered Decision: NONE; no critical append performed and no consequential
candidate reported. Protected operator data and services, installed resource
access, hardware, production, deployment and release stayed untouched; no
merge, release or tag performed; PR 11 remains open.

## Limitations and remaining work

Report-head CI PENDING at publication (not certified by this check); actual
CLI, resource wiring, installed encoder runtime, representative evaluation,
deployment, merge and release remain separately gated. Whole 009 PARTIAL;
baseline NOT_RUN. No next work was chosen by this round.
