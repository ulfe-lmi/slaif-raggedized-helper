# OAP Coding Report — 009-be

Identifier: 009-be
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 11
Branch: oap/009-evaluation-baseline
Base branch: main
Implementation head SHA: 24cfaf0160ee911c46fc029ee6ce49fcfc09fe78
Report publication commit: SELF

## Work and scope

Exact Root FINAL order 009-be (AMEND_EXISTING_PR on PR 11, round base
1cc5f5eb99713b3e27bcb7e40aa3b85696c7d3a8 — the exact 009-bd report head whose
bound prior resolution (SHA-256
cc99f62741498d6ca8e80c8f264ffbb04fb1753eec33408cc1408e5ef6152dd7) recorded
ACCEPT_EXACT_RECEIVING_SCOPE_CONTINUATION_ONLY at GitHub run 46206902214
attempt 1: all five required jobs and every required step successful at both
Products, ordered 1,440 + 2,004 units and 1,016 integrations each; remote
main 5a7b41cc512cf883b5b2cb92d87554b4d24e685b).

GitHub reconciliation before any edit: PR 11 is the unique open non-draft PR
with head branch oap/009-evaluation-baseline at exactly the round base
(headRefOid 1cc5f5eb99713b3e27bcb7e40aa3b85696c7d3a8, state OPEN, mergeable
MERGEABLE, merge state CLEAN, base main, not cross-repository); local HEAD
equaled the remote head, and the working tree carried only the approved
control paths (oap/active exactly 7 B "009-be" + LF from "009-bd", and the
new untracked order byte-identical to the strategic workorders copy, SHA-256
bc46fc4d9bd617b8e11b4714e158573f9ba0688a356c9769616a494ab1cc3372, 5,185 B).
The bound receiving index was copied byte-exact to
oap/reviews/009-be-encoder-startup-index.json (SHA-256
4aa1d257e9bd15267046173fa3a79a5d930002d16ee06d493973b71e2953184a, 27,696 B)
and the prior resolution to oap/reviews/009-be-prior-resolution.json
(SHA-256 cc99f62741498d6ca8e80c8f264ffbb04fb1753eec33408cc1408e5ef6152dd7,
4,022 B). At the round base the three original transfer objects verified
byte-exact against their indexed preimages and the additive
tests/unit/test_embedding_tokenizer_startup.py was verified absent, and all
88 protected preimages verified.

The four exact product objects for the encoder staging end and the tokenizer
startup end are received by exact content transfer from the two
independently reviewed donors: the encoder-staging-end lane
PAR-009-ENCODER-STAGING-END-A (implementation
e9c799d4827239c107b9a07273d3ac21b5b5861f on base
5ed896b7b747a0093080f2d3de5754431174863a, report-only child
2471479c4e10a71ec0035f45c3276271fa116db6, lane report SHA-256
6c7d8ff282c4c3d7d92a23069d1cb276210148a2e6a95a542d7c7887d83ef992, local
resolution SHA-256 455c9c625ab311f3b9c90ccef8603dc76a8922087cd231ffc330f2cd053f8d3e)
and the encoder-tokenizer-startup-end lane
PAR-009-ENCODER-TOKENIZER-STARTUP-END-A (implementation
7cb40d0ce82a66d4a32c57e440cd8cd94e5fbe80 on the same base, report-only
child 7edd4e0eeffa3f40917a39f3374b8be0c1d8d24a, lane report SHA-256
6473797a68c93cd21603465d5b354b7f856e25056e798d9ab3520d3736501892, local
resolution SHA-256 e71bc6df606a4163814950fe493f37400c2507763f28fefa6e8f579de796f45b).
Both local resolutions carry decision
APPROVE_EXACT_PRODUCT_OBJECTS_AS_CONDITIONAL_RECEIVING_INPUTS and bind the
exact receiving inputs; the staging lane's report transport recovered
through verified regular files from the retired coordinator (recovery record
903 B, SHA-256 6b9fa7631940f9887b1a61c4048dee027681d8f97985f3591054e15c8bd3478a).
Each donor is retained as separate reviewed evidence; no donor ancestry was
introduced into the canonical branch (canonical Git blob identities were
retained and the one additive path was verified absent at the round base).

Three linear single-parent commits: transcript-first four-path commit
07c8331f8bccc735bad3845d7c45be5f8efe6e2f (exact order, oap/active 009-bd to
009-be, bound index and prior resolution, all byte-verified), implementation
four-path commit 24cfaf0160ee911c46fc029ee6ce49fcfc09fe78 (only the four
product paths), and this report-only child.

## Acceptance evidence

1. One original finite end through actual owned staging. The 182 scoped
local units pass, including the two additive staging nodes
(test_fixed_end_validation_and_late_first_refusal,
test_fixed_end_stable_slices_and_late_staged_refusal); the fixed path checks
the bounded preparation, inventory, genuine copy and usable return. The
independent owned checks (all five script logs byte-identical to the bound
lane records) report the one-attempt uncertain close without retries, the
release of the newly owned descriptor, and first interruption identity
retained through later true release faults: fixed-stage.log 307 B (SHA-256
8fd82b4da2d54c60dc6485c824e225194ce76d0aeefe78a0fa5eb10706424d11, both
parent-inference and path-observation end lines 0), stage-release.log 397 B
(SHA-256 41227324a020c67aa2ed211e321018279a4cf3b784df824ca608fa727b8b56b2,
uncertain close reported during caller recovery with both owned
source-root and parent releases after it), stage-priority.log 372 B
(SHA-256 fe6f26d7eb62fd242b9c47a19b29439d631b8a46db8b7f1e71868376461f6a26,
first interruption surviving later true stage-close and copy-close
interruptions), stage-local-release.log 319 B (SHA-256
8e607b11fa9b1e816ee898dbfa5fa63019d3cc3b35d48cf7e47c1336190eef70, both
initial clock faults observed as correct error=True with the owner
released). The legacy staging entry is preserved unchanged by the transfer.
2. The original end through the existing genuine tokenizer startup, capped
by its own phase and lifetime. The independent owned check (tokenizer.log
298 B, SHA-256
d8ea6b043ac42a901a73cce7d701c0c3ebfef1005177ac14cc5b226c3587b3c5) reports
the actual late artifact read preceding zero private temp creation and the
owned child initialization reaching the end before zero readiness reads;
the 182 scoped units include the two additive startup nodes
(test_invalid_and_late_artifact_or_preparation_refusal,
test_fixed_end_priority_and_readiness) covering initial observation,
bounded artifact acquisition, child setup, readiness and owned cleanup.
The exact product source determines the tokenizer identity: under the same
owned synthetic filesystem fixture the genuine source-derived fingerprint
is sha256:16f4e22a76022cd545f1b785d046f0fb6d10c01164bd4f9457e757397754a350
with the predicted record matching the earlier tokenizer-only preview
(matches_tokenizer_only_preview true in
/dev/shm/oap-root-be-receive.J6o3vwUr/tokenizer-identity.json), i.e. the
synthetic filesystem probe preserves the tokenizer-only predicted record
when composed with staging. Public construction and the existing runtime
and child source (embedding_tokenizer_worker.py, native_tokenizers.py,
embedding_native_identity.py) remain the indexed protections.
3. Exact transfer graph, source preimages and protected objects.
check-exact-transfer.py (SHA-256
909a9c5ce4cbf7d4e798d2949da3563df0f83590487bd932fdc5986341a9fd1a) exits 0:
base 1cc5f5eb..., transcript 07c8331f..., implementation 24cfaf01..., index
SHA-256 4aa1d257..., both donor report-only children verify (result
COMPLETE, SELF, implementation head identity, order bytes unchanged), the
four transfer paths verify at base preimage, donor implementation and
receiving implementation (one additive path verified absent at base, donor
base and transcript), and all 88 protected preimages verify at the round
base and the implementation head. The 182 scoped local units pass in the
independent receiving preview (preview-exact-receiving.sh SHA-256
b6d8e52623666e5cf7eae9f3c0f5d176c2b71bf07e0a489b59c321e6ec6421a8, "182
passed, 1 deselected in 4.72s"); scoped one-core Ruff is clean
byte-identical to the lane record (19 B "All checks passed!", SHA-256
82b3e6a6c090a57601d22943bd23fca9218d1031dbe5a7b754092f9a156b4f18); the
exact ordered unit collection from this base reproduces Group A 1,444 units
(SHA-256 0a01e81b911a2801a972db5c407e64bbfc3c14d9cb506108c7f223961c021dcf)
and Group B 2,004 units (SHA-256
97cc62898fd0cb8212840472afdd886b300c93fbfc374cca087b78689bd7088a), both
byte-identical to the bound expected inventories, with the four added unit
IDs entering Group A only. The hosted gate requires all five required jobs
and every required step successful at the exact published report head, each
Product passing its exact ordered 1,444 + 2,004 unit inventory and 1,016
integrations: PENDING at publication, recorded for strategic review.
4. Strongest reason to withhold larger acceptance: the received objects are
fixed entry points that remain unused by the named command, and the local
startup evidence uses test-owned resources (owned synthetic files, actual
local descriptors and an owned synthetic process handle). Actual caller
composition, installed runtime qualification and representative evaluation
remain pending, and the baseline stays NOT_RUN; only the exact receiving
scope is certified.

## Verification

Exact local proof, all under the ordered envelope (boxed Python with the
physical source, fresh private 0700 /dev/shm scratch
/dev/shm/oap-root-be-receive.J6o3vwUr, private TMPDIR, separate basetemps,
CPU60/AS1GiB/wall120/KILL5, one Ruff core, PYTHONDONTWRITEBYTECODE=1
OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1):

- `bash audit/009-be-encoder-startup-receiving/preview-exact-receiving.sh
  1cc5f5eb99713b3e27bcb7e40aa3b85696c7d3a8` (strategic home copy, exit 0):
  donor chain, read preimages, transfer preimage/absence and byte identity
  verified; focused synthetic run "182 passed, 1 deselected in 4.72s";
  scoped Ruff "All checks passed!"; the five independent owned scripts
  (fixed stage, stage release continuity, stage priority and creation,
  stage local descriptor release, tokenizer startup boundaries) report the
  ordered True/correct lines with logs byte-identical to the bound lane
  records; the genuine source-derived tokenizer identity matches the
  tokenizer-only preview; collect-only Group A/Group B node lists
  byte-identical to the bound expected inventories (counts 1,444/2,004,
  SHA-256 0a01e81b.../97cc6289..., four added IDs in Group A only).
- `python3 -B
  audit/009-be-encoder-startup-receiving/check-exact-transfer.py <repo>
  <strategic_home> 24cfaf0160ee911c46fc029ee6ce49fcfc09fe78` (exit 0):
  base 1cc5f5eb..., transcript 07c8331f..., implementation 24cfaf01...,
  index 4aa1d257..., four exact transfers, 88 preimages.
- OAP scaffold: `python3 -m unittest discover -s tests/oap` = 92/92 OK in
  64.759 s; `python3 oap/bin/check_state.py --repo-root .` = ACTIVE 009-be,
  52,064 B declared context, tokens UNMEASURED, activation matches current
  governance (manifest SHA-256
  658fe7f9b00a14d1098fcb1c098a4a8cf79ce883efda0a8e88e26ad590159d90).

Mock/live distinction: every local proof is synthetic and offline (owned
fixtures, actual local descriptors and an owned synthetic process handle,
no network, keys, GPU, model download or live model request); local native
bodies are reserved for hosted CI. Report-head CI is PENDING at publication
and this report certifies no future push, check or merge result; a
separate post-publication receipt and the strategic review record those
facts.

## Documentation impact

No behavioral documentation changed: the four received objects are private
pure in-package prerequisites without CLI, public API or configuration
behavior. Recorded for the review record: the staging regular-file report
recovery (the staging lane's report transport recovered through verified
regular files from the retired coordinator, recovery record 903 B SHA-256
6b9fa7631940f9887b1a61c4048dee027681d8f97985f3591054e15c8bd3478a bound by
the local resolution) and the source-derived tokenizer identity
consequence (the tokenizer identity is derived from the exact product
source, fingerprint sha256:16f4e22a76022cd545f1b785d046f0fb6d10c01164bd4f9457e757397754a350
under the same owned synthetic fixture, preserving the tokenizer-only
predicted record when composed with staging). The existing architecture,
dependency locks, admitted source, publication and existing native witness
objects remain the indexed protections verified unchanged.

## DHA and boundaries

Ordered Decision: NONE; no critical append performed and no consequential
candidate reported. Protected operator data and services, installed
resource access, hardware, production, deployment and release stayed
untouched; no merge, release or tag performed; PR 11 remains open.

## Limitations and remaining work

Report-head CI PENDING at publication (not certified by this check);
actual CLI, resource wiring, installed encoder runtime, representative
evaluation, deployment, merge and release remain separately gated.
Whole 009 PARTIAL; baseline NOT_RUN. No next work was chosen by this round.
