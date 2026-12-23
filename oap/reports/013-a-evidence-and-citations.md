# OAP Coding Report — 013-a

Identifier: 013-a
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 15
Branch: oap/013-evidence-and-citations
Base branch: main
Round base commit: 12a41a2734cfd0f99a3a5e5d1bb7a1b9c941bfdb
Transcript commit: 6a7723604e0a79b55ac81775d1b3614510733dd0
Implementation head SHA: 05ff38bc809200d45f7685a518c33715b0fd3248
Report publication commit: SELF

## Work and scope

Order 013-a (FINAL, PR mode CREATE_NEW_PR) receives the reviewed bounded source
evidence and rendered-budget foundations on the single new 013 development PR.
GitHub was reconciled before any mutation: `origin/main` verified equal to
`12a41a2734cfd0f99a3a5e5d1bb7a1b9c941bfdb` (the order's exact base commit), no
existing 013 branch or PR on the remote, and the previous software resolution
`workorders/012-resolution.json` byte-exact (SHA-256
`9abfe1c05f6050555165c692b4172531bb246c734e5084ada007c8e82ab70487`). The
original control receipt `.oap-state/control-consumed-013-a.json` (state
`CONSUMED_BEFORE_WAKE`) was reconciled once by the sole wrapper and neither
re-read nor replayed. Canonical starting state contained only the three
strategic transcript paths (order, active pointer, prior disposition) and no
other dirt.

Commits pushed before this report, on branch `oap/013-evidence-and-citations`
(unique PR 15, base main):

- Transcript `6a7723604e0a79b55ac81775d1b3614510733dd0`, sole child of the
  base, changing exactly the strategic transcript: `oap/active`
  (`013-a\n`), `oap/orders/013-a-evidence-and-citations.md`,
  `oap/reviews/013-a-evidence-receiving-index.json` (SHA-256
  `419a20b4c40006e0978779d0ee07f52fe728e49985c1033ea9cd698f74e725f0`) and
  `oap/reviews/012-resolution.json`, all byte-exact against the strategic
  workorder copies.
- Implementation `05ff38bc809200d45f7685a518c33715b0fd3248`, sole child of
  the transcript, changing exactly the nine indexed product paths, staged
  byte-unchanged from the verified product-only tree
  `fd4268209a04e59803c1360f49917ce6bd64c868` (no substitutions, no donor
  ancestry; the existing generator and held-search behavior and the CI matrix
  are unchanged).

The four received private seams and their bounded trusted inputs:

1. `evidence-citation-registry` (donor report
   `8343f88ead3c117ff9ed4e2d98f97a51c5b56911`):
   `src/slaif_raggedized_helper/citation_registry.py` and
   `tests/unit/test_citation_registry.py`. Request-local citation registry:
   deterministic ordered allocation, exact pack/registry binding to
   request/selector/snapshot/scope identity, in-pack exact revision/span
   resolution, frozen selector records, and typed refusals for unknown,
   malformed, mismatched, out-of-range and supplied-path inputs.
2. `evidence-original-excerpts` (donor report
   `253b7e05e9543982dc82945f3e9c2eae7fe5ee89`):
   `src/slaif_raggedized_helper/source_evidence.py` and
   `tests/integration/test_source_evidence.py`. Exact original excerpt
   admission and release of the literal original bytes, with bounded
   release/boundary refusals for malformed, out-of-bounds or unbound inputs.
3. `evidence-gateway-budget` (donor report
   `c2b95b7b319c3c80691bec2912eacca19c9605c0`):
   `src/slaif_raggedized_helper/model_clients/gateway.py` and
   `tests/integration/test_gateway_rendered_budget_witness.py`. Guarded
   gateway rendered-budget entry: exact-fit admission with the identical
   payload, one-unit-over and missing-observation refusal at zero posts,
   stale payload/request/template/tokenizer/capacity/visual binding refusal,
   per-permitted-render fresh observation across retries, guarded owner-end
   expiry behavior, and preservation of existing behavior on unconfigured
   routes.
4. `evidence-source-read-policy` (donor report
   `3e5293469eeb34d384e7db61bbd7866f7f4a926a`):
   `src/slaif_raggedized_helper/private_policy_request.py`,
   `src/slaif_raggedized_helper/private_source_read.py` and
   `tests/integration/test_private_source_read.py`. Fresh source-read
   authorization: source-only permission and binding admission, scope/reader/
   rule denial, newer-pair admission with old-pair absence, recheck of
   changed selection and elapsed end, restriction admission with narrow
   refusal, plus the retained
   `tests/integration/test_private_policy_fixed_end_composition.py`
   regression (stable original end, permanent fixed-end refusal, invalid-end
   and supplied-shape refusals).

Dependent owner work: normal evidence pack entry, original support expansion,
ranked-stage handoff and public source opening remain the subsequent 013
scopes; product operator documentation and endpoint claims remain with the
later composed evidence owner proof.

## Acceptance evidence

1. GitHub reconciliation, clean canonical start, active receipt, previous
   resolution and unique new 013 branch/PR: `git fetch origin --prune` then
   `git rev-parse origin/main` = `12a41a2734cfd0f99a3a5e5d1bb7a1b9c941bfdb`
   (order base); `gh pr list --state all` showed no 013 PR and `git branch -r`
   no 013 branch; new branch created from `origin/main`; PR 15
   "Reviewed indexed evidence and citation foundations (013-a)" created
   OPEN, base `main`, head `oap/013-evidence-and-citations`. Active receipt
   `control-consumed-013-a.json` reconciled once (CONSUMED_BEFORE_WAKE).
   `sha256sum` of the strategic `012-resolution.json` matches the order and
   index binding. The transcript commit is one child of main changing exactly
   the four strategic transcript paths (verified below).
2. Indexed blobs staged unchanged: `git checkout fd4268209a04e59803c1360f49917ce6bd64c868 --
   <nine indexed paths>` produced the implementation child; the transfer
   verifier (exact command below) checked, per path, exact preimage at the
   base (`ABSENT` for the seven new paths; gateway.py preimage
   `4df60e9a9611c0c115b34c93a7e5904e68b96172`; private_policy_request.py
   preimage `2ef55d00cd1896116b11106e1a4fb7a02e62f0e7`), exact blob identity
   at the implementation, every donor report commit and the product-only
   tree, byte length and SHA-256, regular source mode 100644, transcript
   byte equality for all four transcript paths, product-only tree equality
   (the `git diff` of the product tree to the implementation touches only the
   transcript paths), and `git diff --check` clean. Output:
   `{"identifier": "013-a", "base": "12a41a27...", "transcript":
   "6a772360...", "implementation": "05ff38bc...", "objects": 9,
   "product_tree": "fd4268209a04e59803c1360f49917ce6bd64c868"}`.
3. Bounded receiving proof re-run on the indexed bytes (exact command and
   results under Verification): reviewed receiving group 56 passed in
   21.62 s; ordinary gateway regression group 129 passed in 67.38 s;
   required skips 0; decision `QUALIFIED_EXACT_013_RECEIVING_TREE`. Cutoff
   behavior: `test_expired_owner_end_covers_the_observation_step`,
   `test_expired_owner_end_before_observation_refuses`,
   `test_shorter_owner_end_limits_dispatch`,
   `test_spent_owner_end_starts_zero_effects`,
   `test_guarded_end_expiry_between_resolver_entries`. Original-source and
   current-allowance tests: `test_retained_excerpt_releases_the_literal_original_bytes`
   (source_evidence) with `test_excerpt_release_refusals` /
   `test_excerpt_boundary_refusals`, and the fixed-end composition pair
   (`test_fixed_end_admission_stable_original_end_permanent_refusal`,
   `test_fixed_end_refusal_invalid_ends_and_credential_shapes`). Exact
   citation binding: `test_in_pack_exact_revision_span_resolution`,
   `test_replaced_ordered_selector_changes_the_pack_binding`,
   `test_changed_snapshot_or_scope_changes_the_binding_and_is_retained`,
   `test_bound_scope_identity_must_match_the_selector`. Guarded payload,
   rendered count, retry: `test_exact_fit_admits_one_post_with_identical_payload`,
   `test_one_unit_over_refuses_with_zero_posts`,
   `test_fresh_observation_follows_each_permitted_render`,
   `test_stale_second_observation_refuses_across_identical_retries`; ordinary
   gateway regression is the unchanged 129-case `test_gateway_generator.py`
   suite.
4. Immutable SELF report: this file, one report-only child of the
   implementation commit; canonical transfer verified by the transfer
   verifier (step 2 output) and re-run with `--report` after this commit;
   exact remote head, report bytes, report-only diff and first-parent
   identity verified from the remote state before the response. Merge is left
   to the authorized strategic expected-head path after the full objective
   and required checks.

## Verification

Exact commands from the canonical repository root, with
`strategic=/home/janezp/codex-supervision/slaif-raggedized-helper`,
`transcript_sha=6a7723604e0a79b55ac81775d1b3614510733dd0`,
`implementation_sha=05ff38bc809200d45f7685a518c33715b0fd3248`:

```bash
strategic=/home/janezp/codex-supervision/slaif-raggedized-helper
python3 -B /dev/shm/oap-013a-verify-canonical-transfer.py \
  "$strategic/workorders/013-a-evidence-receiving-index.json" \
  "$strategic/workorders/013-a-evidence-and-citations.md" \
  "$transcript_sha" "$implementation_sha"
proof_dir=$(mktemp -d /dev/shm/oap-013a-canonical-proof.XXXXXXXX)
python3 -B /dev/shm/oap-013a-proof-receiving.py \
  "$strategic/workorders/013-a-evidence-receiving-index.json" "$proof_dir/receiving-proof.json"
```

- Transfer verifier (pre-report): exit 0 with the step-2 JSON above
  (identifier 013-a, 9 objects, product-tree equality, whitespace check
  clean).
- Bounded receiving proof: the runner archived product-only tree
  `fd4268209a04e59803c1360f49917ce6bd64c868` to an isolated /dev/shm tree and
  ran, per group, under `timeout -k 5 120 prlimit --cpu=60
  --as=1073741824 -- taskset -c <pinned core>` with single-threaded BLAS and
  the repository venv interpreter:
  - `reviewed_receiving` (the five indexed test files, including the
    retained fixed-end composition suite): `56 passed in 21.62s`.
  - `ordinary_gateway_regression` (`tests/integration/test_gateway_generator.py`):
    `129 passed in 67.38s (0:01:07)`.
  - No skipped, xfailed, xpassed or failed cases; `required_skips: 0`.
  - Proof record: `/dev/shm/oap-013a-canonical-proof.wR7rFRJf/receiving-proof.json`
    (decision `QUALIFIED_EXACT_013_RECEIVING_TREE`, baseline `NOT_RUN`, dha
    `NONE`), log `/dev/shm/oap-013a-canonical-proof.wR7rFRJf/receiving-proof.log`
    (682 B, SHA-256
    `d90b758a36f0b3f91b0e593c9f27dda9898b19003cb8cd0325f49d1b54d77ade`).
    /dev/shm is ephemeral; the record content is reproduced here and the
    proof re-runs exactly from the committed tree.
- Mock/live distinction: all cases are synthetic, offline and fixture-owned
  (owned loopback sockets/disposable stores under /dev/shm); no installed
  service, gateway access, model execution, GPU, real corpus or protected
  resource was touched. These results are local fixture-only findings, not
  installed-operation or real-route qualification.
- Implementation-head CI at PR 15 is read from live required-check policy by
  the strategic expected-head path; this report does not certify this report
  commit's future push or checks. A separate post-publication receipt
  records the observed remote state.

## Documentation impact

No product operator documentation changed in this round. Per the order,
documentation of the four received private seams is carried here, and product
operator documentation and endpoint claims remain with the later composed
evidence owner proof. The CI matrix is unchanged.

## DHA and boundaries

Decision: NONE; no critical append was ordered and none was made. Preserved:
unrelated files, private configuration, other worktrees, existing generator
and held-search behavior, and the CI matrix. No merge performed, no auto-
merge enabled, no release/tag/deployment, no model/profile/provider change,
no nested agents, and no other consumer started.

## Limitations and remaining work

Baseline NOT_RUN. Remaining 013 scopes (normal evidence pack entry, original
support expansion, ranked-stage handoff, public source opening) and installed
gateway access, model execution, GPU resources, real corpus, release and
deployment are outside this round. The bounded proof ran on one pinned core
under the ordered wall/CPU/AS limits; no broader suite was re-run. COMPLETE
describes execution of this order only, not acceptance or release readiness.
