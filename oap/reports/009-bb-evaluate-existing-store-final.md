# OAP Coding Report — 009-bb

Identifier: 009-bb
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 11
Branch: oap/009-evaluation-baseline
Base branch: main
Implementation head SHA: 49cbbfae14028b8d86b267c40e8f654bdf4fb8fe
Report publication commit: SELF

## Work and scope

Exact Root FINAL order 009-bb (AMEND_EXISTING_PR on PR 11, round base
db144ade2d214b557cf61cb301938381012f0c0a — the exact 009-ba report head
whose bound prior resolution (SHA-256
35e9b81b328b1c89e318e95be9aa82e5ea10b2465363b782215d4efed17cf544)
recorded
ACCEPT_GOVERNANCE_SCOPE_CONTINUATION_ONLY_WITHHOLD_ORIGINALS_PRODUCT
at GitHub run
46173092893 attempt 1: all five required jobs
and every required
step successful at both Products, ordered 1,440
+ 1,998 units and
1,010 integrations each; remote main
5a7b41cc512cf883b5b2cb92d87554b4d24e685b).

GitHub reconciliation before any edit: PR 11 is
the unique open
non-draft PR with head branch
oap/009-evaluation-baseline at exactly the round
base (headRefOid
db144ade2d214b557cf61cb301938381012f0c0a, state
OPEN, mergeable
MERGEABLE, no auto-merge request, not
cross-repository); local HEAD equaled the remote
head, and the working
tree carried only the four approved control
paths (oap/active exactly 7 B
"009-bb" + LF from
"009-ba", and the new untracked order
byte-identical to the
strategic workorders copy, SHA-256
e9c3931b7f8cebb997da76b54f99853a3e5878bfc1d085e58
8ab513fe1c30945).
The bound receiving index was copied byte-exact
to
oap/reviews/009-bb-evaluate-existing-store-final-
index.json (SHA-256
57239ca458b9e57a980005aafb62000b154568e1802a489b2fb
475a6b6054a1e)
and the prior resolution to
oap/reviews/009-bb-prior-resolution.json
(SHA-256
35e9b81b328b1c89e318e95be9aa82e5ea10b2465363b782215d
4efed17cf544).

The withheld originals product, the fixed policy
end and the named
declaration are now received by exact content
transfer from the
three independently reviewed donors: the
originals/raw final
release correction (implementation
6091557fc634a0350bb72bc7de82df94b86bfa19
on the round base, report-only child
9859e70be16d5fe8785a2a27632a37451c158464, lane
report SHA-256
498ac55171c92423538fae83c56c08844ed05032727609af734
d4e3876a91e17,
lane PAR-009-EVALUATE-ORIGINALS-FINAL-A), the
fixed policy end
(implementation
7877c8a2ffb4a77b8cc754fafae4dd3ea770ba3f on
base
b0bed822c6f1724b702b962b3961a5f809baadf2,
report-only child
5cbd96d596f4e1e1f8e249a226bb2b6394d1f853, lane
PAR-009-EVALUATE-POLICY-END-A), and the named
declaration
(implementation
a181b73a59ed553dccb86b34ce470475fab00a6a on
base
1a56abcd479cd88b1556b94cb87ce61888806318,
report-only child
00a1ff0ca69b6b1838ad44e049e32a39bb713a87, lane
PAR-009-EVALUATE-NAMED-DECLARATION-A).
Each donor is retained as separate reviewed
evidence; no donor
ancestry was introduced (the three additive
paths were
verified absent at the round base).

Three linear single-parent commits:
transcript-first four-path commit
a72ce3e4e424e1359a8fa3dec77e8d6cbe50c3f2 (exact
order, oap/active
009-ba to 009-bb, both byte-exact review
copies); implementation
eight-path commit
49cbbfae14028b8d86b267c40e8f654bdf4fb8fe (the
eight
product content transfers, exact git-blob
extraction); this
report-only SELF child.

## Acceptance evidence

1. The exact existing-only originals final held
and rewalked identity,
owner and mode, both linked child checks, named
descriptor cleanup
and pending refusal are received byte-exact:
src/slaif_raggedized_
helper/source_admission.py (26,706 B, git
blob
07aa03e70509347b2051a6e0f5ce2215d2434fae,
SHA-256
7e4182d4ac4f8a201fd62ff480bf45d53903f2283b5674dd37a
c94b0e64e6c36)
and
src/slaif_raggedized_helper/raw_snapshot_
directory.py (9,198 B, git blob
0bc283b2b4484e9fb0d2ed7b7f08b4c380b2d4d4,
SHA-256
ceaeab11f19f236d009b59f2def0d8815420dc7650e0fd09b4
2cbd9d94052dcb)
plus the two bound test files
(38,252 B /
git blob c2b9f636922c03db51626a2fb2d55ced5207fa5a;
3,250 B / git
blob d6ad5f64a6e0d48d2d76c62486aaf6cb18dd1eb8).
The bounded ownership proofs (check-originals-
interruption.py,
check-raw-directory-release.py, run at the
implementation
tree under CPU60/AS1GiB/wall120/KILL5) observed:
the fault-
injection test changing the real final root
mode is refused
("originals changed final permissions:
refused"); the
OriginalStore caller recovery and close
uncertainty
fault path is refused with descriptor
accounting intact
("OriginalStore caller recovery and close
uncertainty:
refused"); the real first non-Exception
interruption
retains its identity through the later ordinary
close fault
("The actual first interruption retained
identity after the
later true-close fault."); and the adjacent raw
wrapper
refuses a detached result with the retained
actual unknown
reservation ("raw directory refused the
synthetic result and
retained pending cleanup"). The real revision/
blob work
reaches the genuine final release refusal during
caller
recovery, and no usable reader escapes either
fault path;
the ownership log is byte-identical to the
independent
preview record (SHA-256
91c90c73a115c788944bfb6f35e0b201b6fb834e3fc
0b422d5558b4af2dc48ac).

2. The true current-policy capture, decoder and
matcher, fresh
selected reread, the exact fixed original end
before any reader
work, bounded floor and expiry, stable actual
reads and the
permanent refusal after a real selection change
are received
byte-exact:
src/slaif_raggedized_helper/private_policy_
request.py (17,406 B, git blob
2ef55d00cd1896116b11106e1a4fb7a02e62f0e7,
SHA-256
58bd3687320c7c5e1bd9a22c33a06229502a7f5c005ac9b1f
ea5fc75159500ce)
and the additive composition
file
tests/integration/test_private_policy_fixed_end_
composition.py (12,734 B, git blob
ae43fcef19b15a0114e874056e8c8829384e3e9f,
SHA-256
aae402d08430bd7bb16ecbc68095a2358aad27973ebfd6a7
6a7c6f6a51ba3e11, absent at the round base).
The focused
policy unit suite (test_private_policy_request.py
among the 590
focused units) passed, and the genuine legacy
relative
entry and original private types are preserved
by the same
suite at the implementation head; the fixed-end
composition
file is one of the four exact native nodes
collected-only
locally (hosted execution remains authoritative).

3. The pure named byte admission is received
byte-exact:
src/slaif_raggedized_helper/private_evaluate_
declaration.py (10,775 B, git blob
ea379c07e0beb3dd4ed958ac5bcd550325a30a36,
SHA-256
37f22e8b6ab854e7530bcac71baa84c578dc4f38ef01f67db4
b51d7d203e6092)
and the additive
tests/unit/test_private_evaluate_declaration.py
(16,309 B, git blob
25d2f0053a62f85a4d9a23a2eabb855a39546f47,
SHA-256
1e4b79cd4098899abb4cd4e3fc0fcc09c7e75f3bd72257f
ee38b66d76c9ce521, absent at the round base).
The bounded
unit tests verify one strict decoder and closed
shape, the
65,536-byte cap, fixed bounded numeric hooks,
distinct
decoded keys, exact nominal DTOs/caps
independent of
JSON mapping order, the fixed diagnostic, the
original
interruption identity and no protected effect;
the two exact
new unit IDs
(tests/unit/test_private_evaluate_declaration.py
::test_valid_
declaration_proves_exact_dtos_and_immutable_
inputs and
::test_bounded_refusal_matrix) enter Group B
only, as verified
by the partition inventory below.

4. The exact combined receiving preview was run
independently
at the implementation tree: 590 focused local
units passed
(590 passed in 15.82 s), the four exact native
nodes
were collected only (4 tests collected in 0.96
s, no
execution), scoped Ruff reported "All checks
passed!"
(byte-identical ruff.log, SHA-256
82b3e6a6c090a57601d22943bd23fca9218d1031dbe5a7
b754092f9a156b4f18), the actual originals/raw
synthetic
checks and protected preimages passed, and the
partition
inventory reproduces the bound node files
byte-exact:
expected-A.nodes (167,816 B, 1,440 nodes,
SHA-256
14fe8402e9c6eb1154b76d642a19b9bddd7a915e4fec21039
42bd6eb66d0b8fb,
identical to the pre-round Group A inventory)
and
expected-B.nodes (195,612 B, 2,000 nodes,
SHA-256
94a4f922274c2467692b950af2dc62139de1dab91ccd1adb
fff47ff3d0310b69),
matching the index's
required_each_product ordered units
[1,440, 2,000]
and the 1,012 prospective integrations. The
exact transfer
checker (check-exact-transfer.py, SHA-256
cb884debbfac854b3c7b74f98ea62f6a6bc107bd9b343f4
957a3121c58d3d996)
verified the full chain: canonical base and
transcript
controls, all three donor bases/report parents/
report bytes
and order bytes, all eight transfers with mode/
blob/bytes/
SHA-256 equal to the index, exactly eight
implementation
paths, and all 50 protected preimages
byte-identical at
the base and at the implementation head (exit
0).

## Verification

Commands and results at the implementation head
49cbbfae14028b8d86b267c40e8f654bdf4fb8fe,
boxed /dev/shm scratch
oap-root-bb-combined.j7cOa7t0 (0700, private
TMPDIR,
separate basetemps,
timeout -k 5 120 prlimit --cpu=60
--as=1073741824,
PYTHONDONTWRITEBYTECODE=1,
OPENBLAS_NUM_THREADS=1,
RAYON_NUM_THREADS=1,
single pinned Ruff core):

- `bash audit/009-bb-combined-receiving/preview.sh`
  (script SHA-256
  9f807436260a30da2d0287dfa4e5782e99e44e49f846de64
  ca1daffd41969e23): 590 passed in 15.82 s; 4
  tests
  collected in 0.96 s; Ruff "All checks
  passed!"; four
  bounded ownership observations above;
  inventory A=1,440,
  B=2,000.
- `python3 audit/009-bb-combined-receiving/check-
  exact-transfer.py <repo> <strategic_home>
  49cbbfae14028b8d86b267c40e8f654bdf4fb8fe`:
  exit 0 with the
  full chain result (base, transcript,
  implementation,
  eight transfers, 50 preimages).
- `python3 -m unittest discover -s tests/oap -v`:
  92/92 OK in
  64.172 s (OAP scaffold inventory).
- `python3 oap/bin/check_state.py --repo-root .`:
  exit 0,
  state ACTIVE 009-bb, activation matches
  current
  governance (manifest SHA-256
  658fe7f9b00a14d1098fcb1c098a4a8cf79ce883efda0a
  8e88e26ad590159d90), declared 52,064 B,
  tokens
  UNMEASURED.

Mock/live distinction: every local check uses
owned
synthetic fixtures and fault-injection tests in
the boxed
scratch; the four native integration nodes are
collect-only
locally, so real native execution and the
ordered hosted
inventory remain the authoritative hosted job
logs.
Implementation-head CI already observed: none
started at
publication — the report-head run is PENDING
and is
expected to gate all five required jobs and
every
required step successful, exact ordered 1,440 +
2,000
units and 1,012 integrations in each Product
(recorded
for strategic review; base run 46173092893
attempt 1
was verified successful at 1,440 + 1,998 units
and 1,010
integrations). This report does not certify its
future
push or any future check.

## Documentation impact

No behavioral documentation changed: this round
is exact
source receipt only, and
docs/evaluation.md, STATUS.md,
ARCHITECTURE.md, the governance manifest and
the CI
workflow are protected preimages verified
byte-identical at
the base and at the implementation head. No
implemented
commands, measured performance, license
clearance or
readiness is claimed.

## DHA and boundaries

Decision: NONE. No ordered critical append and
no new
consequential candidate were produced; the
three donor
reports and their lane resolutions remain
protected by
the bound index. Preserved: dependency pins
(uv.lock,
pyproject.toml), runtime configuration, the
current PR
state, all 50 protected preimages and unrelated
work. No
merge, no auto-merge, no tag/release/deploy, no
model or
profile change, no nested or helper agents.

## Limitations and remaining work

- The report-head CI run is PENDING at
  publication;
  ordered acceptance requires all five required
  jobs and
  every required step successful with exact
  ordered 1,440
  + 2,000 units and 1,012 integrations in each
  Product.
- Local native integration nodes are
  collect-only;
  real native execution evidence comes from the
  hosted job
  logs.
- Derived-store repair, command wiring,
  representative
  evaluation and release follow their own gates
  and were
  not touched.
- Whole 009 remains PARTIAL; the baseline
  remains
  NOT_RUN.
