# OAP Coding Report — 011-f

Identifier: 011-f
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 13
Branch: oap/011-contextual-index-evaluation
Base branch: main
Round base commit: 18354533a97d0a27ee31b7d450251e850093267f
Transcript commit: f881af96dd6b953a5376f957670864e817167742
Implementation head SHA: 8d3d436a6a1ddc27d1dbd00df246934eea4a4a44
Report publication commit: SELF

## Work and scope

Order 011-f (FINAL, PR mode AMEND_EXISTING_PR) restores the raw
fresh-membership causal control after the 011-e enriched validator
introduced a second occurrence of the same equality expression, and
receives the separately qualified stored-row-map and typed token-
overflow components in the same Product CI run, on the existing PR 13
over the exact round base `18354533a97d0a27ee31b7d450251e850093267f`
(the published 011-e report head). GitHub was reconciled before any
mutation: PR 13 OPEN, base `main`, `headRefName
oap/011-contextual-index-evaluation` with `headRefOid
18354533a97d0a27ee31b7d450251e850093267f` equal to the local branch and
`origin/oap/011-contextual-index-evaluation`; `git rev-parse
origin/main` reports `89a62ba6ad2991803b1862270bcf09ac6dc6c1a3`, the
exact 010 merge commit declared by the order and prior disposition.
Declared order hashes verify: Architecture SHA-256
`4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a`
equals `sha256sum ARCHITECTURE.md`, and Governance SHA-256
`27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc`
equals the `manifest_sha256` reported by
`python3 oap/bin/check_state.py --repo-root .`
(`activation_matches_current_governance: true`, state ACTIVE, active
`011-f`, report None at observation).

The sole external control wrapper had already consumed the official
control signal once at round start; it was not re-read, no signal was
replayed, and no new waiter or second reader was started. At round
start the branch head equaled the 011-e report head and the working
tree carried only the activated order bytes (the untracked FINAL order
file and the advanced `oap/active` pointer), both byte-verified before
commit. The prior disposition
`FAILED_REQUIRED_PRODUCT_CHECKS_CORRECT_WITHIN_011` (byte-exact
transcript copy `oap/reviews/011-f-prior-disposition.json`, SHA-256
`bf6336cba21c1a0e058b77c22663261f4500fa67cc29869d534dc86ebca67eb2`)
records the 011-e report consumed and reviewed: hosted run
50960461609 attempt 1 failed both Product jobs (3.12 and 3.14) in
`tests/integration/test_raw_snapshot_membership_composition.py::test_
actual_fresh_correspondence_control` with `assert 2 == 1` while all
three OAP jobs passed; every declared evidence file (run/jobs terminal,
both Product failure logs, both boxed raw-membership reproduction logs)
re-verifies byte- and SHA-256-equal against the prior disposition.

Donor reconciliation (the two indexed reports, implementations and
effective bases; only the indexed final objects enter canonical Git,
donor-only orders, reports and preparation ancestry stay local). Every
donor topology (report sole child of its implementation,
implementation sole child of its effective base) and every indexed
preimage and postimage were verified before transfer:

- lane enrichment-stored-row-map: report commit
  `6fc15872fdf24eb746044c482439ca1590a3ff1b`, implementation
  `0d8abf36469147e5db7bf553e180fd8e5f638765`, effective base
  `b5773a35289888f84dcd8852f6be13f0d5a100f4`, no preparation heads.
- lane enrichment-token-overflow: report commit
  `2ad750f949a1d23629d88f8e31d693e64d8c3b56`, implementation
  `ff27977c9db4ecbe66f7af8d675ab605daec248c`, effective base
  `b5773a35289888f84dcd8852f6be13f0d5a100f4`, no preparation heads.

Every declared canonical preimage at the round base equals the index
(including the named causal test, preimage blob
`be9b90f6890061f9a9e19b85409c38553e18e67a`, SHA-256
`30b99997c16e8965924987560a225570bbc6d1d55cb1226d0ea3ba345fe70f8d`),
and each exact postimage blob (git blob ID, byte count and SHA-256) was
verified against the donor implementation commit before transfer.

Transcript `f881af96dd6b953a5376f957670864e817167742` (sole parent
`18354533a97d0a27ee31b7d450251e850093267f`), exactly 4 paths, all
byte-verified against the strategy workorders sources before commit:
- `oap/orders/011-f-membership-control-and-bound-receiving.md` (the
  exact FINAL order bytes, byte-identical to the strategy workorders
  source, SHA-256
  `3c978612736c0b02301f84fb6eec1aca02e703e45e4685c3e87590f89e1baca0`)
- `oap/active` (bytes `011-f` + LF)
- `oap/reviews/011-f-prior-disposition.json` (SHA-256
  `bf6336cba21c1a0e058b77c22663261f4500fa67cc29869d534dc86ebca67eb2`)
- `oap/reviews/011-f-membership-control-and-bound-receiving-index.json`
  (SHA-256
  `8fe066713b98cb285d781fa3634f7df62999a2058c947d6ab7a5aa65a1f4da08`)

Implementation `8d3d436a6a1ddc27d1dbd00df246934eea4a4a44` (sole parent
the transcript) changes exactly the six ordered paths: the five
indexed donor objects, byte-exact (no donor ancestry), plus the named
causal test.

- `src/slaif_raggedized_helper/raw_snapshot_row_builder.py` (blob
  `68ed20e79639e45b3cb305f3afd4365a7dd34c7b`, 14,158 B, SHA-256
  `112612799d360ef8c2ee5c44ae355a036ac4d32387cffa6c3515d9852a8c92e9`):
  the fixed private enriched row-map construction entry sharing the
  public raw entry's bounded declaration and group admission, the
  actual original-bundle and stored-batch opening, the exact
  dependency and scope correspondence and canonical row numbering,
  per-pair stored-record attribution, whole-batch coverage and the row
  bound on actual admitted rows, with the mixed-family, wrong-source,
  unrelated-pair, duplicate-record, wrong-tokenizer and out-of-budget
  refusals; the public raw entry and its exact bytes stay untouched.
- `tests/integration/test_enriched_stored_row_map_composition.py`
  (new, blob `994b8f63485d26c68e6412296abfbe9e7feca8e5`, 18,502 B,
  SHA-256 `fd5da9ef23b77d7d07d5884782941f3fa8eaaeab90437a55e291bf3da0a7fc1d`):
  the owned ten-case stored-row-map composition suite (the real
  two-row positive over the exact stored original-backed rows with
  raw parity and frozen raw before/after, plus the bounded
  content-free refusals).
- `src/slaif_raggedized_helper/retrieval_representation.py` (blob
  `4f8c530bcbdfc1f4cb7a854474d271314e89be7c`, 23,269 B, SHA-256
  `5bc5d6370a17c23a51e76519fabc259d368f2c7503735c6a51f7c0450bb2994a`):
  the private typed token-budget outcome for the exact enriched owner
  render and verified native receipt: a valid count and completed
  session close follow the established path, while a bad receipt or
  close gives the established refusal.
- `tests/unit/test_enriched_retrieval_representation.py` (blob
  `0dc47d89d12e60f7df0d2b740cbb3d463841859e`, 28,295 B, SHA-256
  `8f6972e6d9c119d69c6b0b0b09509c007002b8cf121ffd93038b334b2cd2e43a`):
  the token-budget outcome boundaries, including the added
  `test_token_budget_outcome_boundaries` case.
- `tests/integration/test_enriched_retrieval_composition.py` (blob
  `17c4d5447def162f8c0c5ffc21893ff1ae3f965f`, 50,966 B, SHA-256
  `3ddab482cf08499163694aed7445d9b2ab3e5ee1bc18f5fd3dca8fafd6598c2f`):
  the owned render overflow composition carrying the documented
  one-node name substitution
  `test_owned_enriched_render_count_overflow_refuses_after_owner_
  reopen` ->
  `test_owned_enriched_render_count_overflow_typed_after_owner_reopen`.
- `tests/integration/test_raw_snapshot_membership_composition.py`
  (preimage blob `be9b90f6890061f9a9e19b85409c38553e18e67a`): the
  restored causal control. The defective whole-module occurrence
  assertion (`source.count(old) == 1` over the complete module source,
  which sees both the raw and the newly introduced enriched checks)
  is replaced by a scoped control: the test reads the actual public
  raw `m.validate` function's exact source span
  (`inspect.getsourcelines`), verifies exactly one occurrence of
  `b"_check(rebuilt.membership_bytes == membership_bytes)"` there,
  and substitutes that one occurrence within that span only. The
  owned isolated test module remains the complete module source
  differing only at that one raw expression; the production module
  and the second enriched validator (`_validate_enriched`) stay
  byte-exact, and the original synthetic fixture, structural bind
  assertion, real public validation refusal, controlled raw result
  byte equality, complete-module source and control digests, the five
  existing raw test identities and the ordered collection are all
  retained.

No non-goal was touched: raw membership product logic, any additional
transfer, deployment, hardware qualification, live services and the
representative baseline are unchanged.

## Acceptance evidence

1. Exact remote PR, active order, prior report and clean Git state
   reconciled before mutation (Work and scope): PR 13 OPEN at the
   exact 011-e report head, branch and origin equal, `main` at the
   exact 010 merge; order/active bytes and both review records
   byte-verified; working tree at round start carried only the
   activated order bytes. The existing PR and the exact 011-e report
   were used as base; no new PR or objective identity was created.
2. The causal control locates the original equality expression within
   the actual public raw `validate` function and verifies one
   occurrence there: the span is lines 648-657 (1-based) of
   `src/slaif_raggedized_helper/raw_snapshot_membership.py` at the
   implementation head (span SHA-256
   `238cb96a8b925e3f5df39aa14befcfaadc34835f19b4be59b1e6dd86d4197848`),
   contains exactly one occurrence while the complete module contains
   two. The owned isolated control module (complete-module source
   SHA-256
   `40594056721c8b808e9703ccc2526da534af03176e4d9723a204bed8c9ca219c`,
   control SHA-256
   `73e6a4af33d2501dcb7f5164ac278ce28c08af10e0ab732be2e7f823080e7a53`)
   differs from the production module at exactly one contiguous byte
   range (the 52-byte expression at module offset 23089, substituted
   by the 12-byte `_check(True)` call), so the production module and
   the second enriched function (line 673) stay byte-exact; the
   production module itself was not changed in this round.
3. The restored control keeps the original synthetic fixture (the
   empty-row mapping over the actual original-backed stores), the
   structural bind assertion (`m.bind(c, data, forged_bytes) ==
   declared`), the real public validation refusal
   (`pytest.raises(m.MembershipError)` on `m.validate` over the
   coherently rehashed synthetic disagreement), and the controlled raw
   result byte equality (the owned control module's `validate`
   returns the freshly rebuilt membership whose `membership_bytes`
   equal the real member's). The complete-module source and control
   digest prints are retained, and the five existing raw test
   identities and the ordered collection are preserved (the
   integration collection differs from base only by the ten added
   stored-row-map nodes and the one documented rename, at the same
   positions; Verification item 3).
4. The five indexed objects were received byte-exactly from stored-
   row-map report `6fc15872fdf24eb746044c482439ca1590a3ff1b` and
   token-overflow report `2ad750f949a1d23629d88f8e31d693e64d8c3b56`;
   both reports and their single implementation parents
   (`0d8abf36469147e5db7bf553e180fd8e5f638765` and
   `ff27977c9db4ecbe66f7af8d675ab605daec248c`), every declared
   preimage and each exact postimage blob were reconciled (Work and
   scope). The normal raw row-map parity and scoped enriched limits
   carry over (row-map group: 32 boxed cases, including the frozen
   raw before/after positive and the mixed-family, wrong-source and
   out-of-budget refusals). Typed overflow follows a valid count and
   completed session close, and a bad receipt or close gives the
   established refusal (token-budget group: 93 boxed cases, including
   the renamed typed overflow node and the added boundaries).
5. All 139 boxed tests and scoped Ruff re-ran from the indexed groups
   on the exact implementation head (Verification item 2): 14 + 32 +
   93 passed, Ruff clean on the six indexed paths, and the exact
   ordered inventories are 1,679 unit A / 2,061 unit B / 1,270
   integration byte-equal to the receiving index (Verification item
   3). The documented one-node name substitution and the 11 indexed
   additions (1 unit A, 10 integration) are the only collection
   differences from base, and the one causal test edit preserves its
   existing case identity
   `test_actual_fresh_correspondence_control`.
6. One exact transcript, one implementation and one report-only child
   are committed and pushed to the existing branch and PR once
   (a single branch push carrying all three commits). Remote
   publication (remote branch head and PR 13 `headRefOid` equal to
   the report commit, remote report bytes equal to the local bytes,
   the report commit changing only the report path with the
   implementation head as sole parent) is verified with the
   `oap.py respond` verification path immediately after the push and
   before the original response; the separate post-publication
   receipt records those facts. This report does not certify its own
   future push or checks.

## Verification

Exact commands and results (implementation head
`8d3d436a6a1ddc27d1dbd00df246934eea4a4a44`, transcript
`f881af96dd6b953a5376f957670864e817167742`, base
`18354533a97d0a27ee31b7d450251e850093267f`):

- `python3 oap/bin/check_state.py --repo-root .` (canonical repo):
  state ACTIVE, active `011-f`, report None,
  `activation_matches_current_governance: true`, manifest
  `27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc`.
- `SLAIF_NATIVE_TEST_ROOT=/home/janezp/.local/share/uv/python/cpython-
  3.12.15-linux-x86_64-gnu
  SLAIF_NATIVE_TEST_PYTHON=python3.12
  SLAIF_NATIVE_TEST_PACKAGES=/home/janezp/.oap-dev/native-test-backend-
  20261111/packages TOKENIZERS_PARALLELISM=false
  OMP_NUM_THREADS=1 bash
  audit/contextualization-order-preparation/check-011-selected-
  receiving-proof.sh
  workorders/011-f-membership-control-and-bound-receiving-index.json
  8d3d436a6a1ddc27d1dbd00df246934eea4a4a44` (strategic home;
  selected-case helper SHA-256
  `2320f50190e25690e54c1b09b283c87f299b3fa918ece7682866c5d27b40a2a7`):
  exit 0 — fresh resource box per group on a private archive of the
  implementation head under `/dev/shm` (wall 120 s, CPU 60 s, AS 1
  GiB, one thread per group): `14 passed in 37.25s` (member-causal:
  the five raw membership cases including the restored causal control
  plus the nine enriched fresh-membership cases), `32 passed in
  21.82s` (row-map), `93 passed in 12.54s` (token-budget); 139
  focused cases total, scoped Ruff `All checks passed!` on the six
  indexed paths, node inventories byte-equal to the index, and
  `git diff --check base..implementation` clean.
- Order-preserving collection against the exact 011-e base
  collection (reused private archives, no re-run): base 1,678 unit A
  (digest `89d9e1f4bcffd468f8227734bb0f1cf0aab0541da8280c37a4bad6f18880fbf0`),
  2,061 unit B (digest
  `56cd3fd02e358550e5b7c8994a0c18057ce61c08cf621e875a7f618188dc1f67`),
  1,260 integration (digest
  `d0d2ff20047d57e408e4d43db0d9365f9caef63b19222c2a567033c313dcf612`).
  The implementation collection (1,679 / 2,061 / 1,270, digests
  `cadb26758f580938983214900e16d6b21eb2be6da1496f93883fd0241d09631d`,
  `56cd3fd02e358550e5b7c8994a0c18057ce61c08cf621e875a7f618188dc1f67`,
  `93fce6e70dbc1e78923e27b6302e3de2e1ce857dc65cccdf99f669235163315a`)
  is an exact order-preserving extension: removing the single added
  unit A node
  `tests/unit/test_enriched_retrieval_representation.py::test_token_
  budget_outcome_boundaries` leaves the base Unit A list byte-
  identical, Unit B is byte-identical (same digest at base and
  implementation), and removing the ten added
  `test_enriched_stored_row_map_composition.py` nodes leaves the base
  integration list identical with exactly the documented one-node
  rename (`..._overflow_refuses_after_owner_reopen` ->
  `..._overflow_typed_after_owner_reopen`) at the same position.
- Causal-control source spans and digests at the implementation head
  (computed from the committed tree): raw `validate` span lines
  648-657 (1-based), span SHA-256
  `238cb96a8b925e3f5df39aa14befcfaadc34835f19b4be59b1e6dd86d4197848`
  with one occurrence of the equality expression (two in the complete
  module); complete-module source SHA-256
  `40594056721c8b808e9703ccc2526da534af03176e4d9723a204bed8c9ca219c`;
  owned control module SHA-256
  `73e6a4af33d2501dcb7f5164ac278ce28c08af10e0ab732be2e7f823080e7a53`,
  differing from the production module only at the single raw
  expression (one contiguous byte range, offset 23089).
- Negative evidence, bounded: the defective whole-module occurrence
  assertion reproduces on the exact 011-e preimage — hosted run
  50960461609 attempt 1 fails both Product legs in
  `test_actual_fresh_correspondence_control` with `assert 2 == 1`
  before the isolated test-only causal control, and the independent
  boxed reproduction on the exact 011-e implementation shows `1
  failed, 4 passed` where the same isolated run on 011-d showed `5
  passed` (evidence files byte- and SHA-256-equal to the prior
  disposition). On the implementation head the same isolated group
  shows the normal refusal, the structural bind and the actual scope
  of the test-only control: 14 passed with the restored case
  identity.
- OAP scaffold: `python3 -m unittest discover -s tests/oap` -> "Ran
  92 tests in 68.053s ... OK"; `python3 oap/bin/check_state.py
  --repo-root .` as above.
- Mock/live distinction: the only real execution is the bounded
  native tokenizer work (isolated token counts) on the cached
  synthetic native fixtures; the received row-map and token-overflow
  suites run on synthetic owned owner fixtures with zero tokenizer
  startup beyond those counts, no worker start, no live model, no
  network, no GPU and no model download.

## Documentation impact

- No behavioral documentation changed: the received components are
  documented in their donor lane reports, the only non-transfer
  change is a test-only causal-control scoping correction with no
  product behavior change, and the production module is untouched.
- No CLI, codec, receipt or operator documentation changed; no
  implemented command, measured performance, license clearance or
  readiness is claimed.

## DHA and boundaries

- Order Decision: NONE; no ordered append was made. No consequential
  candidate requiring adjudication was observed in scope.
- Preserved resources: installed services and artifacts, existing
  client settings, both donor worktrees (untouched; donor-only
  orders, reports and preparation ancestry stay local), sibling
  worktrees, real data, the original readers and private
  configuration are untouched; no protected change, tag, deploy,
  release or auto-merge.
- No merge performed; PR 13 remains OPEN for strategic disposition.
  Development merge remains strategic after the complete 011 scope
  has passed exact review and applicable gates.

## Limitations and remaining work

- This order ends at the membership-control correction and the two
  qualified component transfers: raw membership product logic, any
  additional transfer, deployment, hardware qualification, live
  services and the representative baseline remain out of scope
  (order non-goals). No actual model, physical GPU use, protected
  service change or representative result attaches to this slice.
- Representative measurement NOT_RUN; installed runtime UNPROVEN;
  baseline NOT_RUN.
- Fresh hosted required checks on the exact new head are pending at
  publication and are certified separately (post-publication receipt
  / strategic review); this report cannot certify its own future
  push or checks.
