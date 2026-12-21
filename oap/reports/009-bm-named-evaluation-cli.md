# OAP Coding Report — 009-bm

Identifier: 009-bm
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 11
Branch: oap/009-evaluation-baseline
Base branch: main
Implementation head SHA: 7509b2f3089d99fc2d6e7b7285a28442a9b6067a
Report publication commit: SELF

## Work and scope

Exact Root FINAL order 009-bm (AMEND_EXISTING_PR on PR 11, round base
90d6dd3054e3735a48d29a746afea5664f71fec6 — the 009-bl report head whose
bound prior resolution (SHA-256
f4de1cc5de10851b4adf090261002a140129328785037f39e959b683eb086387, 6,576 B)
recorded ACCEPT_EXACT_RECEIVING_SCOPE_CONTINUATION_ONLY for GitHub run
50729488634 attempt 1: all five required jobs and every expected step
passed, with 1,462 + 2,041 exact ordered units and 1,020 integration
marks on both Products; remote main
5a7b41cc512cf883b5b2cb92d87554b4d24e685b).

GitHub reconciliation before any edit: PR 11 is the unique open non-draft
PR with head branch oap/009-evaluation-baseline at exactly the round base
(headRefOid 90d6dd3054e3735a48d29a746afea5664f71fec6, state OPEN,
mergeable MERGEABLE, base main, no auto-merge request); the remote branch
ref, the remote PR 11 head ref and local HEAD all equaled the round base.
The working tree carried only the approved control paths (oap/active
exactly 7 B "009-bm" + LF from "009-bl", and the new untracked order
byte-identical to the strategic workorders copy, SHA-256
0f023b378af58bb2ce966a985d27f56dc4d5ca07f5498674d2b9a7826342aa57, 4,884 B).
The bound receiving index was copied byte-exact to
oap/reviews/009-bm-named-evaluation-cli-index.json (SHA-256
002c10bc0d34d4a710c78a3afeaea908a95f538ced1566bbb9adf1e3df5b4219, 51,350
B, binding the seven exact product objects with their preimages, the four
donor components, all 158 protected receiving preimages and the ordered
inventories 1,462 + 2,061 units and 1,023 integration marks) and the
prior resolution to oap/reviews/009-bm-prior-resolution.json (SHA-256
f4de1cc5de10851b4adf090261002a140129328785037f39e959b683eb086387, 6,576
B). The bound preview script SHA-256
d95352060c6ecf6535cb1f08e268212d3a1d586eab4cf1fbd3fd9b61cba51c64, the
bound exact checker SHA-256
8b1bb3010cc70ea8f1d53073d9c36fd00a9b0e20a80e9b4f16654d0f1d322483 and the
bound preview log SHA-256
37324d34ee49f0cd54455ec44dde49189a47405a5bf4169b8d0b7d080b01d4d8 (221
passed, "All checks passed!", {"A": 1462, "B": 2061, "integration":
1023}) all matched their ordered SHA-256 before any mutation.

The exact local donor identities (independent local donor review and exact
receiving proof per order provenance I):

- PAR-009-NAMED-EVALUATION-WITNESS-INPUTS-A, worktree
  /home/janezp/codex-supervision/slaif-raggedized-helper/worktrees/slaif-raggedized-helper-named-evaluation-witness-inputs
  (branch oap/parallel-009-named-evaluation-witness-inputs): donor base
  cfac16929503e194a75c507a46521877a48e944d equal to the effective base
  (no preparation heads), implementation
  09d11e84b1f455a3af1740869ddc74af6ecb1e8a, report-only child
  c248742e4847f02e444c909623f9bedc3b4ece75; donor report
  oap/parallel/reports/PAR-009-NAMED-EVALUATION-WITNESS-INPUTS-A.json
  (SHA-256 3458236ad2269f6c3658f2b490f54221a551b153e5c61099555503c936204f5f,
  13,712 B, result COMPLETE, report publication SELF, implementation head
  09d11e84b1f455a3af1740869ddc74af6ecb1e8a); donor order
  oap/parallel/orders/PAR-009-NAMED-EVALUATION-WITNESS-INPUTS-A.md
  (SHA-256 dd3caf02259e501766c9197670b47d747c9669fdd6d757b05798306ca661c7a9,
  3,344 B); bound local resolution
  audit/009-named-evaluation-witness-inputs-local-resolution.json
  (SHA-256 df092e73857c18e622fa825d59263016e8a37bbea7a08360138d04e611294d64,
  6,064 B, decision
  APPROVE_EXACT_PRODUCT_OBJECTS_AS_CONDITIONAL_RECEIVING_INPUTS; scope:
  one reusable test-only materializer and one hosted named input witness,
  with the exact owned-file proof confirming the real readers, matching
  policy admission and fixture worker policy).
- PAR-009-NAMED-EVALUATION-CLI-WITNESS-A, worktree
  /home/janezp/codex-supervision/slaif-raggedized-helper/worktrees/slaif-raggedized-helper-named-evaluation-cli-witness
  (branch oap/parallel-009-named-evaluation-cli-witness): donor base
  cfac16929503e194a75c507a46521877a48e944d, effective base
  4bce27628bf4deabf175ae95d4f1fd099118fde2 (preparation heads
  384ddfc6c77740586633c3723285c581591c2b44 and
  4bce27628bf4deabf175ae95d4f1fd099118fde2), implementation
  c3cd839fa084b620bbfcdc2a1c952cd510e64cac, report-only child
  30060c68dba7dcc1675ba4b45a72f8a10fce6d59; donor report
  oap/parallel/reports/PAR-009-NAMED-EVALUATION-CLI-WITNESS-A.json
  (SHA-256 49616bec92f213d2ee40e98dd77b02f76c448d70a30c080747195b81399b1bfe,
  6,155 B, result COMPLETE, report publication SELF, implementation head
  c3cd839fa084b620bbfcdc2a1c952cd510e64cac); donor order
  oap/parallel/orders/PAR-009-NAMED-EVALUATION-CLI-WITNESS-A.md
  (SHA-256 f3a636863f958640cd0c1b6a12910a2f8d47f0102d0bfdc9558bf100cfd9387c,
  5,490 B); bound local resolution
  audit/009-named-evaluation-cli-witness-local-resolution.json
  (SHA-256 410f5cb070fa3418d25955b75f4449f05810c6232609e01570d4163b8341a387,
  4,617 B, same decision; scope: two actual CLI witnesses in one
  integration module, existing native node IDs preserved in order and two
  new IDs added, both archives agreeing after stripping one non-node blank
  line from the coding log).
- PAR-009-NAMED-EVALUATION-OPERATOR-DOCS-A, worktree
  /home/janezp/codex-supervision/slaif-raggedized-helper/worktrees/slaif-raggedized-helper-named-evaluation-operator-docs
  (branch oap/parallel-009-named-evaluation-operator-docs): donor base
  90d6dd3054e3735a48d29a746afea5664f71fec6 equal to the effective base
  (no preparation heads), implementation
  3cf028b6d7dedd42a0fc1d2bd8b834eadfcf1681, report-only child
  e408f61b2abd66c95d34171a65dad414774db87f; donor report
  oap/parallel/reports/PAR-009-NAMED-EVALUATION-OPERATOR-DOCS-A.json
  (SHA-256 a91be6d20040a2a9da064484ce999e8776c93c72c664e6e29eaf0c991bf602ca,
  6,634 B, result COMPLETE, report publication SELF, implementation head
  3cf028b6d7dedd42a0fc1d2bd8b834eadfcf1681); donor order
  oap/parallel/orders/PAR-009-NAMED-EVALUATION-OPERATOR-DOCS-A.md
  (SHA-256 d21b19b9e357ce6c9c734b6f6e59b4c5365e056d8bdb1cdfed52cbddc580a668,
  3,084 B); bound local resolution
  audit/009-named-evaluation-operator-docs-local-resolution.json
  (SHA-256 5d8b7c6314e3806280c3c265b9563c24a1d80149119eb0564fbc3b12fcb3269e,
  2,798 B, same decision; scope: two exact operator documentation objects,
  both historical texts byte-preserved with the expected selection,
  agreed CLI outcomes and unchanged representative measurement state).
- PAR-009-NAMED-EVALUATION-COMMAND-A, worktree
  /home/janezp/codex-supervision/slaif-raggedized-helper/worktrees/slaif-raggedized-helper-named-evaluation-command
  (branch oap/parallel-009-named-evaluation-command): donor base
  cfac16929503e194a75c507a46521877a48e944d, effective base
  ca32319b593a24cf59d629d25161746523b9733d (preparation head
  ca32319b593a24cf59d629d25161746523b9733d), implementation
  2405dbc8cb54deb0152ee5f577d093b7b6310407, report-only child
  a262e7fccf0610dc49bba7b112367b6bb0e2bf93; donor report
  oap/parallel/reports/PAR-009-NAMED-EVALUATION-COMMAND-A.json
  (SHA-256 47985b3709fcffa86f0b00635be1ffced501945f544f53795b07a09c3840f5dc,
  13,120 B, result COMPLETE, report publication SELF, implementation head
  2405dbc8cb54deb0152ee5f577d093b7b6310407); donor order
  oap/parallel/orders/PAR-009-NAMED-EVALUATION-COMMAND-A.md
  (SHA-256 185f3f7984a212b1a27307f24fb00c0910187d9130a5ee8067c3d378d0675843,
  7,279 B); bound local resolution
  audit/009-named-evaluation-command-local-resolution.json
  (SHA-256 e742dec1c814c7f7f4892146cf4e95393c12945d2709bf4f1ed2100568b06e3d,
  4,371 B, same decision; scope: actual CLI and private orchestration over
  the reviewed named owners, with the exact independent local proof
  covering 60 focused units including 20 command cases and separately
  verified owned release truth and interruption-frame cleanup).

Three linear single-parent commits: transcript-first four-path commit
9683a1e400ac3f63ffcda5b2072a163ff287d65f (exact order, oap/active 009-bl
to 009-bm, bound index and prior resolution, all byte-verified),
implementation seven-path commit
7509b2f3089d99fc2d6e7b7285a28442a9b6067a (only the seven ordered product
paths — exact content transfer of the four reviewed donors' implementation
objects, canonical donor ancestry retained, no donor ancestry adopted),
and this report-only child. The transfer scope:

- tests/integration/test_named_evaluate_input_witness.py, mode 100644,
  blob 1563dc69f0bad73d39fae92ef9e79ce35868b113, 16,136 B, SHA-256
  b0d2d796a075ad9170a047216e2a35466db437b21f35b9542b990a3e1eb9a6fa (new
  file, absent at the round base).
- tests/integration/test_named_evaluate_cli_composition.py, mode 100644,
  blob 3004c4d9ee573f0878f388de0a2314d46de6a12f, 25,002 B, SHA-256
  fa31dff635392ad68da07472a3367416be36caa06d541b9872b2b90771cf4de5 (new
  file, absent at the round base).
- docs/evaluation.md, mode 100644, blob 251ba195d3bf3e5f1879fba046f790e4fc595343,
  254,459 B, SHA-256
  43391bfe58c913edb1679cfba45c89382e39e39346c522bd01f13ad5a31b0d79
  (replaces preimage blob 2046026d1e1a0fc12ea0b5e1af7e69316f42b7b6,
  248,627 B, SHA-256
  ea31b13c264e03159b55e59ac44b71429f3c4f46fa3b623e65f4d864eb1863e6).
- docs/benchmarks/raw-baseline.md, mode 100644, blob
  1ff3a034d14475b9218bb1af0306bde90dc70a7a, 9,515 B, SHA-256
  594e4513d3ecc5b29d5236930c85ff6153717bc0f7c969a99f4f836ec259a59d
  (replaces preimage blob 29843c70896cc351acee2dc03d290aaeca78d3b0,
  8,529 B, SHA-256
  afb581998da8942863900b2e254b8cb323dbd5ef43180626aa62d36a415501f3).
- src/slaif_raggedized_helper/private_evaluate_command.py, mode 100644,
  blob 7e6ddbbe99d32580604271f5b5476c9cc3917170, 16,102 B, SHA-256
  eb4ad29113f8e2e00c9d65d35c3d2e03c942f3b5eb91341778f0b8e36b976274 (new
  file, absent at the round base).
- src/slaif_raggedized_helper/cli.py, mode 100644, blob
  a56439c396cc3eb4a0ee52fe4c47892653daabf6, 52,451 B, SHA-256
  dcbfba073493e978104e29bc650662d727dfa5eb9cce8232552646e12f7b9295
  (replaces preimage blob c2e3a0f08f4244f25b86ee4fac2231235d5b2b4f,
  50,135 B, SHA-256
  97f321e8b9ba1829500f625fab8228a107f60095577ec02bdcf6818ad33843f5).
- tests/unit/test_private_evaluate_command.py, mode 100644, blob
  95bf9edebbf42118b81c141a7b2d4f62b03b7b4f, 36,598 B, SHA-256
  b2a0efb2873691747e16d55b1f55fa670409da1cb185d78ce80759be04109528 (new
  file, absent at the round base).

## Acceptance evidence

1. The exact identified product blobs were received in the indexed disjoint
   transfer; the original donor preparation identities, exact byte hashes
   and canonical transcript, implementation and report-only topology were
   verified (acceptance criterion 2 below), every target preimage and all
   158 protected receiving blobs matched at the round base, and the
   existing PR and branch were preserved. The received named CLI
   components, as proven by the additive ordered test nodes:
   - named-evaluation-command (20 additive unit nodes in
     tests/unit/test_private_evaluate_command.py): the received command
     proves the parser behavior refusals, the real load refusals with zero
     protected work at the missing-declaration and wrong-plan-id seams,
     the real setup and resident refusals with zero later work, the real
     pin refusal at the locked pointer comparison, the exact dispatch flow
     with the original end and receipt in both PUBLISHED and EXISTING
     states, the late real phase at the bounded seam with zero later work,
     the grade refusal releasing acquired owners in reverse order, the
     publisher refusal states (NOT_PUBLISHED-CLEAN, CONFLICT-CLEAN,
     POSSIBLY_PUBLISHED-PENDING, DURABLE-CLEAN), the durable receipt
     pending release refusal without success stdout, the durable receipt
     close-entry fault retaining durable pending, the durable receipt
     late final-check refusal without success stdout, and the
     interruption identities preserved from the phase and across close
     faults. Indexed observation: actual CLI and private orchestration
     over the reviewed named owners, 60 focused units including 20
     command cases, owned release truth and interruption-frame cleanup
     separately verified.
   - named-evaluation-witness-inputs (1 additive integration mark,
     test_named_input_witness_materializes_and_loads_exact_inputs): the
     reusable owned materializer writes the six exact named inputs into
     one test-owned 0700 root with bounded single-link leaves (the named
     input files at 0600 and the supplied leaf at 0400), the one hosted
     input witness then exercises the genuine private plan and encoder
     loaders with the exact requested plan and snapshot, and the genuine
     fixed-end supplied admission over the declared policy root, all under
     the one original exact finite float monotonic end established only
     after all fixture-building work, verifying the admitted nominal
     values and exact retained bytes with every test-owned resource
     released and both real children reaped.
   - named-evaluation-cli-witness (2 additive integration marks,
     test_named_evaluate_cli_publishes_and_repeated_existing and
     test_named_evaluate_cli_guarded_selection_refusal): the two actual
     CLI witnesses exercise the actual accepted entry with the approved
     test-owned positive receipt, private report, actual owner release
     and zero-later-work observations, and the expected-selection refusal
     witness preserves the exact JSON receipt and typed states. Existing
     native node IDs are preserved in order with the two new IDs added.
   - named-evaluation-operator-docs: both operator documentation objects
     record the exact source provenance, phase evidence, tested
     inventories and limitations; both historical texts remain
     byte-preserved with the expected selection, agreed CLI outcomes and
     unchanged representative measurement state.
   All four bound local resolutions carry the decision
   APPROVE_EXACT_PRODUCT_OBJECTS_AS_CONDITIONAL_RECEIVING_INPUTS with the
   recorded holds (exact CPU receiving and fresh hosted qualification;
   exact canonical receiving and hosted evidence at the demonstrated
   scope).
2. The exact transcript and implementation topology was verified with the
   indexed checker (exit 0, recorded below): base
   90d6dd3054e3735a48d29a746afea5664f71fec6, transcript
   9683a1e400ac3f63ffcda5b2072a163ff287d65f, implementation
   7509b2f3089d99fc2d6e7b7285a28442a9b6067a, index SHA-256
   002c10bc0d34d4a710c78a3afeaea908a95f538ced1566bbb9adf1e3df5b4219, the
   full donor chain for all four lanes (donor base, effective base and
   preparation heads, implementation, report-only child, donor report
   COMPLETE/SELF/implementation head, donor order bytes, donor scope
   exactly the transfers plus the donor order), the seven exact
   implementation blobs and all 158 protected preimages byte-exact at the
   round base and the implementation head.
3. The exact scoped units, one-core Ruff, owned-input compatibility proof
   and ordered collections reproduced against the committed receiving
   source: 221 focused canonical-boxed units passed in 9.45 s; scoped
   one-core Ruff "All checks passed!"; the exact owned-input
   compatibility proof printed
   named_and_encoder_loads=True actual_policy_admission=True
   supplied_mode=0400 matches_intended_fixture_policy=True; 1,462 Group A
   nodes (SHA-256
   4b7c4cc38115da929d1027226dbce01b33bd4210ada4a8bf3dde72d16a4867cc, no
   additions over the prior 1,462) plus 2,061 Group B nodes (SHA-256
   56cd3fd02e358550e5b7c8994a0c18057ce61c08cf621e875a7f618188dc1f67,
   exactly the 20 additive named command nodes over the prior 2,041) and
   1,023 native integration nodes (SHA-256
   d8e5bf1f69e1cd9dcbfe9acef0e1739d075c18765d2f97a10cae2a66fcb72328,
   exactly the 3 additive named CLI and input witness marks over the
   prior 1,020) — all byte-identical to the bound inventories with the
   baseline node order preserved. Both Products must pass the exact
   ordered 1,462 + 2,061 units and 1,023 integration pass marks; all
   five hosted required jobs and every expected step at the exact report
   head are PENDING at publication (not certified by this report) and are
   recorded for the separate post-publication receipt and strategic
   review.
4. The strongest reason to withhold larger acceptance, recorded as
   ordered: the actual installed evaluation and the representative
   baseline remain separately authorized and qualified; the software
   scope of this transfer does not authorize or certify an actual
   baseline, and the remaining live installed capability and
   representative data gates stay open.

## Verification

Local receiving reproduction (bounded, synthetic, offline): the bound
frozen base preview (preview.py SHA-256
d95352060c6ecf6535cb1f08e268212d3a1d586eab4cf1fbd3fd9b61cba51c64) was
executed against the round base before activation, with bound evidence
log SHA-256 37324d34ee49f0cd54455ec44dde49189a47405a5bf4169b8d0b7d080b01d4d8
("221 passed in 9.50s", "All checks passed!",
{"A": 1462, "B": 2061, "integration": 1023}); its focus, Ruff,
owned-input proof and ordered collection commands were reproduced by
this coding round against the committed receiving source (implementation
commit 7509b2f3089d99fc2d6e7b7285a28442a9b6067a) with canonical boxed
Python (repository venv Python 3.14.4), 0700 /dev/shm scratch with umask
077, TMPDIR inside the scratch and independent basetemps, every unit
under CPU60/AS1GiB/wall120/KILL5 (timeout -k 5 120 prlimit --cpu=60
--as=1073741824), one Ruff core (taskset to the lowest CPU affinity),
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1 and
pytest -o addopts= -p no:cacheprovider: 221 focused units passed in 9.45
s (the transferred command unit file plus the preserved query embedding,
isolated CPU, policy pin eligibility, raw snapshot pin, named input
loading, named resource setup and named resident preparation unit
files), scoped one-core Ruff "All checks passed!" over the five
transferred Python paths, the exact owned-input compatibility proof as
in criterion 3, and the ordered collections byte-identical to the bound
inventories as in criterion 3. Exact transfer checker on the real commits
(SHA-256 8b1bb3010cc70ea8f1d53073d9c36fd00a9b0e20a80e9b4f16654d0f1d322483):
exit 0, base 90d6dd3054e3735a48d29a746afea5664f71fec6, transcript
9683a1e400ac3f63ffcda5b2072a163ff287d65f, implementation
7509b2f3089d99fc2d6e7b7285a28442a9b6067a, index SHA-256
002c10bc0d34d4a710c78a3afeaea908a95f538ced1566bbb9adf1e3df5b4219, the
full donor chains (four lanes), the seven exact implementation blobs and
all 158 protected preimages byte-exact at the round base and the
implementation head (result recorded locally). OAP scaffold: python3 -m
unittest discover -s tests/oap ran 92 tests OK in 65.597 s; check_state
reports ACTIVE 009-bm, activation_matches_current_governance true,
declared context 52,375 B, UNMEASURED exact model tokens, governance
manifest SHA-256
27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc. Mock/live
distinction: every local proof is synthetic owned fixture work with no
network, keys, GPU, model download or live model request; the 1,023
integration marks' native test bodies execute only in the fresh hosted
workflow on Python 3.12/3.14. The exact report-head CI is PENDING at
publication; the required hosted gate is observed at the report head and
is recorded for the separate post-publication receipt and strategic
review. This report certifies no future push, check or merge result; a
separate post-publication receipt and the strategic review record those
facts.

## Documentation impact

The received operator documentation objects are inside the ordered
seven-path scope: docs/evaluation.md (248,627 B to 254,459 B) and
docs/benchmarks/raw-baseline.md (8,529 B to 9,515 B) record exact source
provenance, phase evidence, tested inventories and limitations, with
both historical texts byte-preserved, the expected selection and agreed
CLI outcomes, and the unchanged representative measurement state. No
public command, interface or product behavior was introduced beyond the
received named CLI wiring; no measured baseline, performance figure or
readiness claim was added — the representative measurement state remains
NOT RUN as documented.

## DHA and boundaries

Order 009-bm declares Decision: NONE; no critical entry was appended and
no consequential D1 candidate is reported. Preserved resources: the four
donor worktrees and their full chains, the strategic home (workorders,
audit, parallel), all other worktree/branch state, the unrelated
working-tree files and the round base. No merge performed, no
auto-merge enabled, no release, tag or deployment; protected resources,
installed hardware, production and baseline remain outside this order.
Baseline NOT_RUN; whole 009 PARTIAL; DHA NONE.

## Limitations and remaining work

The exact report-head CI is PENDING at publication (all five hosted
required jobs and every expected step, ordered 1,462 + 2,061 units and
1,023 integrations per Product), recorded for the separate
post-publication receipt and strategic review; no local native or
integration body execution was performed. The actual installed
evaluation and the representative baseline remain separately authorized
and qualified; the live installed capability and representative data
gates stay open. No failures, skips, scope deviations or deviations from
the bound bytes occurred in this round.
