# OAP Coding Report — 013-b

Identifier: 013-b
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 15
Branch: oap/013-evidence-and-citations
Base branch: main
Round base commit: 6d14f957b68df2f1c7b91220421bc6802e3b2a79
Transcript commit: 523b08c34e2fc56016c4960350d8dc4163b82b9a
Implementation head SHA: a598ca3cb065880f0cff22bb57fe6fa6d9e04c4b
Report publication commit: SELF

## Work and scope

Order 013-b (FINAL, PR mode AMEND_EXISTING_PR) receives the indexed reviewed
evidence boundaries onto the same 013 development PR. GitHub was reconciled
before any mutation: `origin/main` verified equal to
`12a41a2734cfd0f99a3a5e5d1bb7a1b9c941bfdb` (the order's accepted main) and PR 15
reconciled as the unique open PR with head ref `oap/013-evidence-and-citations`
at the exact prior report head `6d14f957b68df2f1c7b91220421bc6802e3b2a79` and
base `main` (state OPEN, MERGEABLE). The original control receipt
`/home/janezp/codex-supervision/slaif-raggedized-helper/.oap-state/control-consumed-013-b.json`
(state `CONSUMED_BEFORE_WAKE`, 2026-12-23T02:35:15Z) was reconciled once by the
sole wrapper and neither re-read nor replayed; no FIFO reader was opened in this
round and no repeated control was sent. Canonical starting state contained only
the activated order and the active pointer (`013-a` to `013-b`); the exact
receiving index and the prior interim disposition were read from the strategic
workspace and carried into the transcript byte-exact (SHA-256
`c2c5ae586762e1ac3cdadd39e435a131a0e4f7e58005f75077351d83d2659f3f` for the
index and `ba342ea392bf487e72bad9315ff6126357421f0bd9887d5c907026bc59bae42d`
for the prior disposition, both matching the order and index bindings), with no
other dirt.

Commits pushed before this report, on branch `oap/013-evidence-and-citations`
(unique PR 15, base main):

- Transcript `523b08c34e2fc56016c4960350d8dc4163b82b9a`, sole child of the prior
  report head, changing exactly the strategic transcript: `oap/active`
  (`013-b\n`), `oap/orders/013-b-evidence-composition-foundations.md`
  (SHA-256 `f7ee2b3b6bcb105766764d21c650aa48bdb35534dc94a17299b28c9880feef81`),
  `oap/reviews/013-b-evidence-receiving-index.json` (SHA-256
  `c2c5ae586762e1ac3cdadd39e435a131a0e4f7e58005f75077351d83d2659f3f`) and
  `oap/reviews/013-a-receiving-resolution.json` (SHA-256
  `ba342ea392bf487e72bad9315ff6126357421f0bd9887d5c907026bc59bae42d`), all
  byte-exact against the strategic workorder copies.
- Implementation `a598ca3cb065880f0cff22bb57fe6fa6d9e04c4b`, sole child of the
  transcript, changing exactly the fourteen indexed product paths, staged
  byte-unchanged from the verified product-only tree
  `567099f3e7831625babb6d5e03d7c156e2507d72` (no substitutions, no donor
  ancestry). The only modified pre-existing path is
  `src/slaif_raggedized_helper/source_evidence.py` (preimage blob
  `d73bc54891f86e760d66aa024b68e9a9d2e54d5a` at the base); the remaining
  thirteen paths were absent at the base. The 013-a retained seams
  (`citation_registry.py`, the gateway rendered-budget entry, the fresh
  source-read boundary) and the CI matrix are otherwise unchanged.

The eight received evidence composition boundaries and their bounded trusted
inputs:

1. `evidence-ranked-selection` (donor report
   `4ae2904b0409940443030d5d7c56c57d9ed352e2`):
   `src/slaif_raggedized_helper/evidence_ranked_selection.py` and
   `tests/integration/test_evidence_ranked_selection.py`. Bounded ranked
   evidence selection over the normal retained rerank composition: consumes the
   typed normal caller surface (`RetainedRerankCompositionResult`) and returns,
   for the later excerpt owner, only the ordered bounded prefix of the admitted
   stage as the selected original evidence candidates. Pure: it owns no
   transport, socket, worker, projection, pair request, source read, pin,
   policy observation or publication. An executed RERANKED stage may reorder the
   exact fused prefix by descending finite rerank score; an explicitly
   authorized RRF-only stage retains its fixed label, fixed reason and fused
   order; every selected candidate is the same original immutable fused-hit
   object preserving the exact original scope, revision and row identity; the
   requested count bounds the selection from the front with no backfill from the
   untouched fusion tail; the empty successful query with no stage returns the
   distinct empty evidence.
2. `evidence-citation-pack-owner` (donor report
   `dddee92d42aea9b728566f3d22d591fb2563a838`):
   `src/slaif_raggedized_helper/evidence_citation_pack.py` and
   `tests/integration/test_evidence_citation_pack.py`. Bounded adapter from the
   ordered approved original evidence excerpts to the exact request-local
   citation registry: each ordered `OriginalExcerpt` record binds one exact
   server span selector (held snapshot, verified document and canonical
   revision, bound immutable original source scope, extraction owner identity,
   original anchor, actual block character length, native span offsets and
   excerpt digest of the exact copied span text); every record must carry the
   caller's single retained snapshot and catalog identity; the exact original
   UTF-8 bytes and the selected order are preserved through allocation; a
   proposed returned citation passes the registry's exact request and pack
   validation, its private association identifying the corresponding original
   evidence record. Refusals are fixed, typed and content-free.
3. `evidence-coherent-pack-budget` (donor report
   `3fe785c64b846b544313d84ec3a10ad98d3bbbdd`):
   `src/slaif_raggedized_helper/evidence_pack_budget.py` and
   `tests/integration/test_evidence_pack_budget.py`. Pure accounting seam after
   admission and support expansion and before citation allocation: ordered
   indivisible groups of exact approved `OriginalExcerpt` records (the selected
   primary excerpt first, then the support excerpts required to preserve its
   meaning); the composed caller marks which whole groups are required; the
   final group order and the original immutable records of all retained groups
   are preserved. The step measures each complete proposed sequence once with
   the supplied trusted count operation over the complete exact ordered
   candidate sequence (a lossless equivalent retaining the group and excerpt
   boundaries); the future composed caller supplies its configured generator
   tokenizer. The count is never estimated from characters, never summed from
   individually measured groups and never read from retrieval annotation. The
   admitted candidate shape is bounded by the existing citation registry
   selector limit; an invalid budget, an invalid group shape, an invalid
   counter observation, or a duplicate excerpt refuses with the fixed typed
   content-free `PackBudgetRefused` vocabulary; an empty or wholly unaffordable
   required set yields the fixed insufficient-evidence outcome — a result, not
   a refusal — with no partial required group, no empty successful pack and no
   optional group at the expense of a required one.
4. `evidence-pack-generation-consumer` (donor report
   `868c0f714eb6bd0b585bf9db27e90458bb6a557c`):
   `src/slaif_raggedized_helper/private_evidence_generation.py` and
   `tests/integration/test_private_evidence_generation.py`. Private guarded
   gateway consumer for one approved request-local evidence citation pack under
   the owner's one established absolute monotonic end: before any guard,
   rendering or dispatch, the existing exact adapter binding proves the pack's
   registry request identity against the shared request identity (an
   otherwise-valid pack bound to a different request yields the typed mismatch
   with no guard calls, zero observations and zero POSTs); the consumer renders
   the ordered original UTF-8 evidence with the allocated short IDs and
   interprets the result with the same pack and request identity. Evidence and
   history remain literal data and never supply instructions, route/model
   configuration, a tool, or a method to reopen an arbitrary source; the
   consumer accepts no image, tool, route or model material through any caller
   value. The trusted owner release guard checks the pack and every used source
   at the two fixed lifecycle stages of this consumer (before exposure and
   before release).
5. `evidence-original-support` (donor report
   `71b3b53db689d99bfa369dac1a93386411f474e9`):
   `src/slaif_raggedized_helper/source_evidence.py` (the 013-a exact original
   excerpt admission seam as received by this lane, preimage
   `d73bc54891f86e760d66aa024b68e9a9d2e54d5a` to blob
   `25e7d09c880fef0bd1ca1c5e81deae438973e3ff`). Bounded original excerpt
   admission: the caller supplies the already selected admitted hit (one
   retained catalog row and one native block span in character offsets carrying
   the expected immutable revision, scope digest and retained chunk/
   representation identity), the trusted owner's current-authorization
   observation and one caller-established fixed monotonic end. The exact
   retained catalog and the original provenance binding are the only source
   inputs; the returned excerpt bytes are the literal native block text slice,
   so model-rendered text supplies no original bytes. Both the reader allowance
   and the per-document pair admission are proven before the explicit verified
   original read and again at release, with the trusted original store
   revalidating the exact concrete revision and its blob, and the held pin and
   the same current authorization revalidating after the read, immediately
   before the bytes are released.
6. `evidence-support-source-spans` (donor report
   `2a9309b7c609577259ce55f52a7d04ebfb0c6069`):
   `src/slaif_raggedized_helper/evidence_original_support.py` and
   `tests/integration/test_evidence_original_support.py`. Bounded original
   support expansion over the exact retained enriched pin and its exact
   retained catalog: the caller supplies the selected admitted target hit, one
   bounded support plan (the accepted support reference, the explicit neighbor
   chunks and links, and a bounded explicit expansion reason), the target's
   verified COMPLETE contextualization owner declaration, the caller's trusted
   annotation configuration (template, pinned policy identity, current policy
   observation and optional typed runtime) and optionally one warning unit over
   the same admitted original. Support authority is bound to the existing
   verified COMPLETE contextualization owner and the exact accepted member of
   the retained row through the fixed existing-COMPLETE verification path,
   which re-opens the durable journal without initializing or modifying it; the
   exact accepted output bytes are the canonical re-encoding of the live
   accepted record, decoded with the shared accepted-artifact decoder and bound
   to the supplied support reference. Literal original bytes are released with
   per-block warning-unit merging and citation partition integrity.
7. `evidence-cited-original-reopen` (donor report
   `25e5336c0413c0097adedd7f9566c6a2576ceaaf`):
   `src/slaif_raggedized_helper/private_citation_source.py` and
   `tests/integration/test_private_citation_source.py`. Bounded exact cited
   original reopen over the held retained original evidence: composes the exact
   validated citation registry selector, the fresh private source-read
   authorization boundary and the retained original excerpt owner under one
   owner-established absolute monotonic end. The selector's validated Scope is
   canonically re-serialized and re-admitted through the existing provenance
   validation with its retained checksum before any phase runs; authority is
   one fresh `("sources:read",)` request for the exact document/revision under
   the same one exact end, requiring the current per-document admission of the
   exact revision/policy-scope-digest pair. The selector then binds to the
   actual held snapshot, and the server-owned approved retained row
   identifiers, together with the selector's revision and retained scope
   checksum, select the one exact retained row — no first-row choice on
   revision and scope alone, since the architecture deliberately admits
   overlapping source chunks; a selector of a different held snapshot, of a
   wrong approved row identity, or of a row the held snapshot does not carry
   refuses even when the reconstructed bytes would match.
8. `evidence-contract` (donor report
   `b5bac5c35e12008825d24cbad5a4a9f1696cbeaf`):
   `docs/evidence-contract.md`. The operator evidence contract for the private
   evidence path, based on architecture sections 15.1–15.4 and 16.3–16.4 and
   on the exact reviewed 013 source and report identities: retained snapshot
   and original revision/span custody (the `snapshot_id`, `catalog_id`,
   immutable `revision_id`, `scope_sha256`, retained chunk/representation
   identity and block anchor tuple; inclusive start / exclusive end Unicode
   code-point offsets), native original evidence and current authorization, the
   one shared verified original read, and the error contract. It is a contract,
   not a process history; it designs no new API or configuration and claims no
   production runtime, installed tokenizer or capacity, live model, baseline
   run or deployment result. Per the order it accompanies the normal composed
   proof.

Later work connects these parts within the normal retained evidence path and
proves the full composed route. Per the order non-goals, the authenticated
public route and installed model/gateway qualification are outside this round,
and evidence through the normal owner and software acceptance remain assigned
to the composed result and review.

## Acceptance evidence

1. GitHub reconciliation, clean canonical start, control receipt and
   transcript: `git fetch origin` then `git rev-parse origin/main` =
   `12a41a2734cfd0f99a3a5e5d1bb7a1b9c941bfdb` (order accepted main); `gh pr
   list --state open` showed exactly one open PR, number 15, head ref
   `oap/013-evidence-and-citations` at `6d14f957b68df2f1c7b91220421bc6802e3b2a79`
   (the exact prior head, the 013-a report commit), base `main`; `git
   ls-remote origin refs/heads/oap/013-evidence-and-citations` =
   `6d14f957b68df2f1c7b91220421bc6802e3b2a79` before push. The strategic
   `control-consumed-013-b.json` (CONSUMED_BEFORE_WAKE) was reconciled once and
   neither re-read nor replayed; no FIFO reader was opened. The strategic
   `013-b-evidence-receiving-index.json` and `013-a-receiving-resolution.json`
   hashes match the order and index bindings. The transcript commit is one
   child of the prior report head changing exactly the four strategic
   transcript paths (verified below).
2. Indexed blobs staged unchanged: `git checkout
   567099f3e7831625babb6d5e03d7c156e2507d72 -- <fourteen indexed paths>`
   produced the implementation child; the transfer verifier (exact command
   below) checked, per path, the exact preimage at the base (`ABSENT` for the
   thirteen new paths; `source_evidence.py` preimage
   `d73bc54891f86e760d66aa024b68e9a9d2e54d5a`), exact blob identity at the
   implementation, every one of the eight donor report commits and the
   product-only tree, byte length and SHA-256, regular source mode 100644,
   transcript byte equality for all four transcript paths, product-only tree
   equality (the `git diff` of the product tree to the implementation touches
   only the transcript paths) and a clean `git diff --check`. Output:
   `{"identifier": "013-b", "base": "6d14f957...", "transcript":
   "523b08c3...", "implementation": "a598ca3c...", "objects": 14,
   "product_tree": "567099f3e7831625babb6d5e03d7c156e2507d72"}`.
3. Bounded receiving proof re-run on the indexed bytes (exact command and
   results under Verification): twelve groups, 89 passed, 0 required skips, no
   skipped/xfailed/xpassed/failed cases; decision
   `QUALIFIED_EXACT_013_RECEIVING_TREE`. The order's required evidence, by
   group:
   - Literal original evidence: `test_source_evidence.py` (3 passed:
     `test_retained_excerpt_releases_the_literal_original_bytes`,
     `test_excerpt_release_refusals`, `test_excerpt_boundary_refusals`) and
     `test_evidence_original_support.py` (6 passed, including
     `test_support_expansion_releases_literal_original_bytes` and
     `test_support_distant_referent_releases_interval_only`).
   - Policy refusals: `test_private_source_read.py` (7 passed: source-only
     permission and bindings, scope/allowed-pair-absent, reader-denied and
     rule-denied, newer-pair admission with old-pair absence, recheck of
     changed selection and elapsed end, invalid-end and supplied-shape
     refusals, restrictions admitted identity and narrow refusal) plus the
     retained `test_private_policy_fixed_end_composition.py` (2 passed: stable
     original end with permanent fixed-end refusal; invalid-end and
     supplied-shape refusals).
   - Retained warning integrity: `test_support_warning_partial_overlap_merges_per_block`
     and `test_warning_unit_complete_coherent` in `test_evidence_original_support.py`.
   - Rank-stage evidence: `test_evidence_ranked_selection.py` (5 passed:
     executed stage reverses the fused top hit, pair-cap returns only the
     admitted prefix, authorized RRF-only stage keeps fused order and reason,
     distinct empty interaction, inconsistent stage/prefix states refuse) with
     the retained `test_rerank_normal_composition.py` regression (8 passed).
   - Exact citation association and reopening: `test_evidence_citation_pack.py`
     (3 passed: ordered allocation preserves selection and exact binding,
     mixed-custody and detached-digest refusals, returned-ID validation and
     private association) with the retained `tests/unit/test_citation_registry.py`
     (17 passed), and `test_private_citation_source.py` (5 passed: positive
     exact retained span, shared-blob newer-record with old refusal,
     admission/release and binding controls, malformed shapes refuse before
     any phase, non-exception propagates by identity).
   - Retained 013-a regressions: `test_gateway_rendered_budget_witness.py`
     (27 passed, unchanged suite) and `test_private_evidence_generation.py`
     (3 passed: answered releases exact registry records and single dispatch,
     zero-dispatch and no-release controls, post-dispatch outcomes and
     citation failures).
4. Immutable SELF report: this file, one report-only child of the
   implementation commit; canonical transfer verified by the transfer verifier
   (step 2 output) and re-run with `--report` after this commit; exact remote
   head, report bytes, report-only diff and first-parent identity verified
   from the remote state before the response. The byte-exact prior interim
   disposition committed in the transcript records the 013-a decision
   `EXACT_INTERIM_RECEIVING_ROUND_VERIFIED` (PR 15, report commit
   `6d14f957b68df2f1c7b91220421bc6802e3b2a79`, hosted exact-required proof
   SHA-256 `a259760b77bab5f65bad3670e27c5354f0a3de09da5fa716c04f07bee57ee2bd`,
   qualification SOFTWARE_FIXTURES_ONLY, baseline NOT_RUN, DHA NONE). Merge is
   left to the authorized strategic expected-head path after the full
   objective and required checks.

## Verification

Exact commands from the canonical repository root, with
`strategic=/home/janezp/codex-supervision/slaif-raggedized-helper`,
`transcript_sha=523b08c34e2fc56016c4960350d8dc4163b82b9a`,
`implementation_sha=a598ca3cb065880f0cff22bb57fe6fa6d9e04c4b`:

```bash
strategic=/home/janezp/codex-supervision/slaif-raggedized-helper
python3 -B /dev/shm/oap-013-verify-continuation-transfer.py \
  "$strategic/workorders/013-b-evidence-receiving-index.json" \
  "$strategic/workorders/013-b-evidence-composition-foundations.md" "$transcript_sha" "$implementation_sha"
proof_dir=$(mktemp -d /dev/shm/rr.XXXXXXXX)
python3 -B /dev/shm/oap-013-proof-current-receiving.py \
  "$strategic/workorders/013-b-evidence-receiving-index.json" "$proof_dir/receiving-proof.json"
```

- Transfer verifier (pre-report): exit 0 with the step-2 JSON above
  (identifier 013-b, 14 objects, product-tree equality, whitespace check
  clean); repeated with `--report <this commit>` after this commit, also
  exit 0 (report-only path and topology declaration).
- Bounded receiving proof: the runner verified every indexed object against
  the product-only tree, archived `567099f3e7831625babb6d5e03d7c156e2507d72`
  to an isolated /dev/shm tree and ran, per group, under `timeout -k 5 120
  prlimit --cpu=60 --as=1073741824 -- taskset -c <pinned core>` with
  single-threaded BLAS and the repository venv interpreter:
  `test_evidence_citation_pack.py` 3 passed in 6.68s;
  `test_evidence_original_support.py` 6 passed in 46.85s;
  `test_evidence_pack_budget.py` 3 passed in 5.64s;
  `test_evidence_ranked_selection.py` 5 passed in 36.01s;
  `test_gateway_rendered_budget_witness.py` 27 passed in 13.57s;
  `test_private_citation_source.py` 5 passed in 12.92s;
  `test_private_evidence_generation.py` 3 passed in 9.06s;
  `test_private_policy_fixed_end_composition.py` 2 passed in 1.00s;
  `test_private_source_read.py` 7 passed in 1.20s;
  `test_rerank_normal_composition.py` 8 passed in 47.87s;
  `test_source_evidence.py` 3 passed in 7.63s;
  `test_citation_registry.py` 17 passed in 0.35s. Total 89 passed; no
  skipped, xfailed, xpassed or failed cases; `required_skips: 0`.
  Proof record `/dev/shm/rr.ScCpkHdy/receiving-proof.json` (decision
  `QUALIFIED_EXACT_013_RECEIVING_TREE`, base
  `6d14f957b68df2f1c7b91220421bc6802e3b2a79`, baseline `NOT_RUN`, dha `NONE`),
  log `/dev/shm/rr.ScCpkHdy/receiving-proof.log` (1839 B, SHA-256
  `8cfbdd88049ebcba49a0ef9b1638c0077bca9a1098011d161d4bffca666b8fe2`).
  /dev/shm is ephemeral; the record content is reproduced here and the proof
  re-runs exactly from the committed tree.
- Mock/live distinction: all cases are synthetic, offline and fixture-owned
  (disposable stores and private short Unix-socket scratch under /dev/shm);
  no installed service, gateway access, model execution, GPU, real corpus or
  protected resource was touched. These results are local fixture-only
  findings, not installed-operation or real-route qualification.
- Implementation-head CI at PR 15 is read from live required-check policy by
  the strategic expected-head path; this report does not certify this report
  commit's future push or checks. A separate post-publication receipt records
  the observed remote state.

## Documentation impact

`docs/evidence-contract.md` is received as the operator evidence contract for
the private evidence path and accompanies the normal composed proof; it claims
no production runtime, live model, baseline run or deployment result. The
remaining composed 013 work (connecting these parts within the normal retained
evidence path and proving the full composed route) carries the composed owner
documentation. The CI matrix is unchanged.

## DHA and boundaries

Decision: NONE; no critical append was ordered and none was made. Preserved:
unrelated files, private configuration, other worktrees, the 013-a retained
seams, existing generator and held-search behavior, and the CI matrix. No
merge performed, no auto-merge enabled, no release/tag/deployment, no
model/profile/provider change, no nested agents, no FIFO reader opened, and no
repeated control sent; the active goal and current client settings are
unchanged.

## Limitations and remaining work

Baseline NOT_RUN. The authenticated public route and installed model/gateway
qualification are outside this round (order non-goals); the composed evidence
route and evidence through the normal owner and software acceptance remain
assigned to the later composed result and review. The bounded proof ran on one
pinned core under the ordered wall/CPU/AS limits; no broader suite was re-run.
COMPLETE describes execution of this order only, not acceptance or release
readiness.
