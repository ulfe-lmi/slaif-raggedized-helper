# Reranker profile and readiness (012 bounded adapter)

`src/slaif_raggedized_helper/rerank_profile_readiness.py` owns a bounded
private reranker profile and readiness adapter. It is pure software: it
works over an already loaded trusted configuration
(`config.RaggedizedConfig`), a role-matched model manifest
(`schema.ModelManifest`, role `reranker`) and privately observed worker
facts (`WorkerObservation`) in memory. No connection or resource is
opened by the adapter; there is no installed model or configuration
edit, no actual device access and no release.

## Configuration versus observed readiness

Selection and readiness are reported separately.

- **Selection (configured identity).** The named online reranker
  profile and the resident query profile are selected explicitly from
  the existing `config.profiles`. The default names are `rerank-gpu`
  and `query-embed-cpu` from the shipped example; explicit trusted
  selectors may name equivalent profiles. The existing
  purpose/device/precision matrix is re-validated (online rerank is
  GPU FP16 only; online query embedding is CPU FP32 only), and the
  manifest must carry the exact `reranker` role. A missing profile
  yields the bounded `unavailable` outcome; a different-purpose,
  malformed-selector or non-config input yields the bounded `invalid`
  outcome. Selection never claims readiness.
- **Observed readiness.** Readiness requires, all at once:

  - a matching running and warmed worker, bound to the exact approved
    model identity (model revision and pinned artifact hash) and to
    the manifest tokenizer revision;
  - the worker's observed full native tokenizer definition
    fingerprint equal to the expected one carried by the trusted
    serving scope — revision text alone cannot establish the exact
    native definition accepted by the wire;
  - applicable actual qualification observations with an approved
    model lock, reusing `ModelManifest.evaluate` and its
    role/license/identity checks; any mock, missing, failed, unbound
    or pending qualification remains unready;
  - an explicitly trusted current serving scope
    (`TrustedServingScope`) supplied by the serving runtime
    independently of the records under review: the selected profile,
    the exact code and runtime identities under review, the pinned
    artifact and the expected full native tokenizer definition
    fingerprint; an absent scope stays unready and a malformed scope
    takes the content-free refusal;
  - explicit passing **live** evidence for both existing `RERANK-01`
    and `V100-MEM-01` gates, supplied by the trusted runtime as
    explicit named gate facts (the existing `QualificationRecord`
    shape keyed by the existing gate identifiers), each bound to the
    entire trusted serving scope: the record's `runtime_scope` equals
    the versioned canonical serving-scope identity derived from all
    five scope fields, its `code_scope` equals the scope's code
    identity, and its `model_scope` equals the pinned identity under
    review.

  A generic passing `ModelManifest` record and matching revisions
  therefore do **not** emit READY. Because the approved gate pair is
  bound to the trusted serving scope rather than to the records under
  review, an older runtime or code under the same selector, or a
  reused model revision with different pinned bytes, is
  distinguished; the same code and runtime labels over a changed
  pinned artifact or tokenizer definition no longer authorize the
  gate pair. A generic, missing, changed, unrelated-scope or mock
  gate evidence or scope keeps the ready status unready or refused.
  The synthetic positive in the tests simulates those declarations
  with explicit named gate facts and a matching scope and is reported
  only as a bounded test transition, not actual readiness.

The adapter preserves explicit typed distinctions:

| Distinction | Where it is reported |
|---|---|
| configuration | `SelectionReport` (status, configured identity, reason) |
| running reachability | `ReadinessAssessment.running` (plus the `worker not running` reason) |
| verified warmed status | `ReadinessAssessment.warmed` (plus the `worker not warmed` reason) |

A healthy listener is running reachability only; it is not a verified
warmed status. A supplied model name, an RRF-only policy, a CPU
fixture or a generic manifest record is never proof of V100
qualification: a CPU rerank profile is a configuration error under
the shape matrix, and a worker bound to any other profile is a
`worker profile mismatch`.

## How the serving runtime supplies trusted exact profile observations

The serving layer observes its resident private worker and supplies a
`WorkerObservation` at dispatch: the served profile name, the observed
model revision and artifact identity, the observed native tokenizer
revision, the observed full native tokenizer definition fingerprint
(`sha256:` plus 64 lowercase hex), the dispatch `epoch`, and the
explicit `running` / `warmed` flags. It also supplies the explicit
named gate facts for `RERANK-01` and `V100-MEM-01`, and one
explicitly trusted current serving scope
(`TrustedServingScope`) that the adapter treats independently of the
records under review: the selected profile, the exact code and
runtime identities under review, the pinned artifact and the expected
full native tokenizer definition fingerprint.

The adapter verifies the observation is bound to the `expected_epoch`
it is assessed against (`observation epoch mismatch` otherwise; an
invalid dispatch epoch takes the `epoch malformed` content-free
refusal), to the configured rerank profile, the manifest model
revision, the pinned artifact hash, the manifest tokenizer revision,
and to the scope's expected definition fingerprint (`tokenizer
definition mismatch` otherwise). The scope must match the selected
rerank profile (`serving scope profile mismatch`) and the lock's
pinned artifact (`serving scope artifact mismatch`). The versioned
canonical serving-scope identity is `serving-scope/v1:` plus the
SHA-256 hex digest of the canonical JSON array of the five exact
scope fields in fixed order (profile, code identity, runtime
identity, pinned artifact, expected definition fingerprint), each
field an escaped JSON string so no field value can be confused with
the array structure or another field; the identity helper validates
the scope fields before issuing the identity. Each gate fact must
bind
to the entire scope through it (the record's `runtime_scope` equals
that identity, `serving scope identity mismatch` otherwise) and
match the scope's code identity (`serving scope code mismatch`
otherwise). A coherent same-profile replacement of the pinned
artifact or of the tokenizer definition across the lock, the worker
and the scope therefore changes the identity: fresh matching gate
records preserve the current identity checks, while unchanged old
gate records refuse. The scope, being the trusted input side, is
what establishes the expected definition; matching observed values
alone cannot establish it. An absent scope stays unready
(`serving scope missing`, with the gate facts left unbound), and a
non-None scope that is not the exact `TrustedServingScope` type with
bounded fields takes the `serving scope malformed` content-free
refusal. The observation must be the exact `WorkerObservation` type;
a malformed observation takes the `observation malformed` content-free
refusal. The epoch, observation and scope checks run in the public
adapter before selection, so they are covered even when the selection
fails. The observation and the scope are bounded declarations, not
connections: nothing in this adapter talks to the worker, the GPU or
the network.

## The composed normal software path

`src/slaif_raggedized_helper/raw_snapshot_query.py` composes the
reviewed components into one fixed normal retained rerank path:
`search_retained_rerank_data` runs the guarded retained query kernel
(the fixed retained-query flow with the bounded rerank candidate
projection, the source-owned pair request over the exact native pair
admission, the strict wire response and the ordered per-request
result) and supplies the approved dispatch effect with the bound
private worker exchange - one owned AF_UNIX socket per exchange on
the reviewed local transport, under the one absolute query end
computed by the retained-query clock from before encoding. The
reviewed transport, native deadline, pair bridge, profile adapter and
result ordering modules are preserved intact, and the original
retained-query call signature, policy observations, return shape and
behavior are unchanged.

**Setup and readiness.** Worker readiness is established in one
separately scoped fixed trusted setup
(`prepare_retained_rerank_composition`) that may precede the query:
it runs the existing `assess_profile_readiness` over the manifest,
the exact trusted serving scope, the current dispatch epoch, the
trusted worker observation and both named gate facts, and only over a
selected profile and a ready assessment does it take the actual
bounded warmed observation on the same fixed `RerankLocalClient` that
performs the subsequent dispatch. The wire model fingerprint is the
consistent sha256 representation of the verified selected manifest
artifact, and the wire tokenizer fingerprint is bound to that
verified serving scope and to the actual native tokenizer definition;
a mismatched client or profile identity is refused before any
exposure. If the operation checks readiness afresh, it revalidates
the prepared bound state before the kernel's final pre-dispatch
held-pin and current-policy observations, and it makes no per-query
readiness socket call. A profile that requires reranking remains
unready without a qualified warmed worker.

**Stage behavior.** The stage owns only the exact candidates already
admitted by retrieval (the pair_cap-bounded fused prefix) and never
requests additional source data. It requires one finite relevance
score for every admitted ID through the bound carrier, preserves the
original fused identity, stage ranks, scope and citation bytes on the
original hit objects (the worker can never replace those values), and
orders by rerank score with deterministic ties in the original fused
order. The held source and the current reader policy revalidate
before the result is released, and the bounded stage result
preserves the observed worker identity and the observed queue and
compute timings (or the fixed reason with the absent scores for the
labeled degradation, or the absent stage for the distinct empty
interaction) for later evidence and latency accounting; the
first-stage and rerank measurements stay distinct. The normal caller
surface carries only the ordered retrieval evidence and the bounded
stage result; the private projection, the wire request and the
rendered pair material stay internal.

**Operator degradation choice.** The default fails on reranker
unavailability or an elapsed deadline. Only the explicit qualified
`rrf-only` operator policy retains the prior admitted fused order and
the original citations after the defined typed unavailable worker
outcome, exposing the reason and the absent rerank scores. A changed
policy observation, a source inconsistency, an invalid
correspondence, a scoped cancellation or a generic transport error
is never a degradation: those stay refusals. The empty retrieval
preserves the established empty outcome without opening a rerank
connection or starting a worker request, so the empty path has zero
per-query private socket activity.

**Gate status.** The composed path runs only on the test-owned
runtime in this projection: the cached synthetic CPU query encoder
fixture and the short local AF_UNIX scratch with the controlled
synthetic worker. Neither reference fixture scoring nor a local
socket satisfies actual model, license, V100 memory, real latency or
representative retrieval qualification, and the existing independent
source map remains the evidence basis for the gates. Both gates stay
`NOT_RUN` (RERANK-01, V100-MEM-01), and the CPU query encoder with
the target online FP16 reranker profile remains in the operator
contract.

## Fallback semantics

Unready or unavailable worker outcomes never silently rerank on CPU or
substitute another model. The default is a truthful per-request
failure. The existing explicit operator degradation policy may name
the fixed `rrf-only` step; only then do the typed unavailable wire
outcomes (reranker unavailable, deadline exceeded) yield the distinct
labeled RRF-only result, which preserves the admitted fused prefix and
all original evidence and carries no manufactured rerank scores or
timings (bounded result join lane). A malformed reply, a model/ID
mismatch, a pair budget failure, a `model not warmed` worker status or
a policy/source refusal supplies no RRF-only result, and the unready
worker status stays separate from the per-request result. Implicit
degradation remains a configuration error.

## Bounded batch/queue behavior (declared, not executed here)

The 012 private worker owns bounded pairs/batches/queues with
cancellation, health and tested CPU reference behavior. Declared
shape from the accepted sources: bounded queue, in-flight and batch
budgets with timeout; initial reranker batch candidate of 4
query/passage pairs with 1/2/4/8 measured; pair length started at
768 or 1,280 tokens under the reranker tokenizer with no silent
truncation of original facts; bounded IPC with private interface
access rejection. This lane records that declaration only; it opens
no worker and executes no batch.

## Evidence required for RERANK-01 and V100-MEM-01

Both gates stay `NOT_RUN` in the committed qualification projection
(live target authorization: `NONE`; real trials: `NOT_RUN`). No
topology, cache, speedup, quality, VRAM or license claim follows from
this software, and no adapter run changes the committed gate status.

- **RERANK-01** — 10/20/40/80 candidates at several pair lengths.
  Required: the 012 private worker, pair/batch controls, an authorized
  real GPU and measured experiments. Supplied-score parity analysis is
  a partial tool, not the experiment; the bounded local resource
  telemetry is own-process/devhost observation only.
- **V100-MEM-01** — Q6 vision 32k alone, then FP16 reranker batches
  1/2/4/8. Required: the 012 worker, 015 GPU ownership/mode
  operations, an authorized GPU and actual model processes, with the
  measured co-residency (Qwen + reranker in V100 32 GB VRAM) evidence.

Recovery for either gate is the operator's authorized
provisioning/ownership action plus a recorded qualification
observation in the existing `ModelManifest` shape (mode `live`,
status `pass`, `model_scope` matching the lock revision, approved
license and pinned artifact) and the explicit named gate facts the
trusted runtime then supplies to this adapter (mode `live`, status
`pass`, `test_name` equal to the gate identifier, `model_scope`
matching the lock revision, `runtime_scope` equal to the explicitly
trusted current serving scope's canonical identity, and
`code_scope` matching its code identity). This adapter re-evaluates
that evidence through
`ModelManifest.evaluate`, the gate facts and the trusted serving
scope, and creates no parallel qualification registry.

## Supplied synthetic test inputs

`tests/unit/test_rerank_profile_readiness.py` loads the shipped
example bytes and uses only bounded synthetic state and declarations:

- synthetic reranker manifest: role `reranker`, model
  `synthetic-reranker`, revision `synthetic-revision-1`, artifact
  `a` * 64 (64 lowercase hex), license `MIT` approved, tokenizer
  revision `synthetic-tokenizer-revision-1`; qualification record
  `synthetic-rerank-trial` recorded 2026-12-22 UTC, code scope
  `synthetic-code-scope`, runtime scope `synthetic-v100-fp16`, mode
  `live`, status `pass`.
- synthetic worker observation: profile `rerank-gpu`, epoch 7,
  `running` and `warmed` true, matching revision/artifact/tokenizer,
  and observed definition fingerprint `sha256:` + `c` * 64 (the
  mismatched controls use `sha256:` + `d` * 64 on the worker or on
  the scope side).
- explicitly trusted current serving scope: profile `rerank-gpu`,
  code identity `synthetic-code-scope`, runtime identity
  `synthetic-v100-fp16`, artifact `a` * 64 and expected definition
  fingerprint `sha256:` + `c` * 64.
- explicit named gate facts: one `QualificationRecord` per gate
  (`RERANK-01`, `V100-MEM-01`), `test_name` equal to the gate
  identifier, recorded 2026-12-22 UTC, code scope
  `synthetic-code-scope`, model scope `synthetic-revision-1`, runtime
  scope equal to the canonical serving-scope identity of the
  synthetic scope fields (the paired replacement controls recompute
  it for the replaced artifact or definition), mode `live`, status
  `pass`.
- The controlled matching readiness observation proves the adapter
  state machine only and is reported as a bounded test transition,
  not actual readiness; the independently absent representative
  (shipped example lock) and hardware evidence (gate projection
  `NOT_RUN`) are asserted in the same run.

## Exact source references

| Path | SHA-256 |
|---|---|
| `ARCHITECTURE.md` | `4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a` |
| `src/slaif_raggedized_helper/config.py` | `d060b64750a5e0a1a2161802128b1f97a20ff86c3bd276a6f0162fdf5153c7c2` |
| `src/slaif_raggedized_helper/schema.py` | `9fecd1043f6f62b263a78d5ff0726ce0dcb379ffcdaefa225b3c77dfaee736d2` |
| `src/slaif_raggedized_helper/qualification/gates.py` | `60dc079d0e79f50e6f9336876996e2a2bdb70005da91e2cec009b98e9ccdec92` |
| `config/examples/example-config.json` | `b871afbade89f8200d7d3c0fd50f0cc4d864901bd9ed1368c2bd583233913a44` |
| `config/examples/model-locks/example-reranker-unqualified.json` | `577b22195f95438fc4b18681e83d6f5ca3c4c78692e07a571b3405a966321c68` |
| `docs/READINESS.md` | `eeceb97751a45e6f4980a76587db3d3db449c17f1a814be4fce85675ac0542c1` |
| `docs/sources/IMPLEMENTATION-UPDATE-2026-11-01.md` | `fd60fbae2a20b58acecef2f97f550366f7a1160abb385eed42499550a3cfb773` |
| `oap/strategic-instructions/initial-orders/012-a-private-reranker-worker.md` | `86a5d50c91e79807a81aac6a99eb8a74f99d092f82cd1c30ac68c1cf04aa2ccb` |

The shipped example is illustrative: it establishes configured intent
(GPU FP16 reranking with CPU FP32 resident queries and an
unqualified reranker lock) and cannot mark an installed model or
device as tested.
