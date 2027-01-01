# Private evidence path: operator contract (013 local candidate)

This is a small operator contract for developers and operators of the
private evidence path. It is based on sections 15.1-15.4 (evidence,
answers and citations) and 16.3-16.4 (answer request and result, error
contract) of [ARCHITECTURE.md](../ARCHITECTURE.md) and on the exact
reviewed 013 source and report identities in
[Provenance](#provenance-and-exact-identities) at the end. It uses the
architecture's existing terminology. It is a contract, not a process
history, and it designs no new API or configuration. The described
scope is the private, synthetic and offline donor base; it claims no
production runtime, installed tokenizer or capacity, live model,
baseline run or deployment result.

## Retained snapshot and original revision/span custody

The evidence path works over one active held enriched pin and its exact
retained catalog, borrowed from the operator-owned store while the
caller retains exclusive lifetime ownership; the ordinary query entry
stays untouched. Custody is the identity tuple the released records
carry: `snapshot_id`, `catalog_id`, the immutable `revision_id`, the
source-scope digest (`scope_sha256`), the retained chunk/representation
identity, and the block identity with its anchor. Spans are inclusive
start / exclusive end Unicode code-point offsets into the unmodified
extracted block text - not UTF-8 byte offsets, tokenizer positions or
PDF coordinates (architecture 7.2). The released records are the frozen
`OriginalExcerpt`, `OriginalSpan` and `OriginalSupportUnit` of
`src/slaif_raggedized_helper/evidence_original_support.py` and
`src/slaif_raggedized_helper/source_evidence.py`; each released byte is
bound to that tuple plus the observed authority hash. No query
authority is granted and no catalog, publication or store mutation is
made.

## Native original evidence and current authorization

The released excerpt bytes are the literal native block text slice. The
retained span is re-proven against the held catalog blocks and its bound
native source fragment; a substring search over the reopened blob is not
the proof. The explicit verified original read
(`source_evidence.verify_original_read`) is the one shared read path of
the excerpt and support seams, bounded to the exact declared source size
and happening exactly once per release; model-rendered text supplies no
original bytes.

Current authorization is observed only through the trusted owner's
`authorization_provider`: `before_read` before the protected read,
`before_read` again after the retained materialization, and
`before_return` at release. Each observation carries the current reader
allowance plus the bounded per-document current admission for the
selected document - the exact revision and the source-scope digest - and
the same authority hash must hold at every observation; the first
observation governs, the later ones must agree, and the reader
allowance and the per-document admission are proven under the
observation before the explicit verified read and again under the fresh
release observation. The held pin revalidates immediately before the
bytes are released. The original artifact itself is admitted under the
in-tree contract
[docs/parallel/source-admission-api.md](parallel/source-admission-api.md)
(`src/slaif_raggedized_helper/source_admission.py`): bounded manifest
admission, digest-named blob and versioned revision record, exact
verification on inspect.

## Ranked original spans and standalone prose layout

The ranked projection serves complete groups of eligible native spans in
selected-hit order and original fragment order. Synthetic separators and
visual transcriptions supply no literal selectors. Search and answer apply the
same span-selection rules. Answer packing then applies its own support and
token-budget checks.

A blank run can be omitted from ranked exposure only when an exact whole-block
fragment copies a verified structured-text block made of ASCII spaces, tabs,
CR or LF with at least one line break. In a group with content, the preceding
fragment must be a complete literal prose or heading block ending in a line
break. A following fragment must also be a complete literal prose or heading
block. The inspected fragments and original blocks must be consecutive, and a
trailing run must end the chunk. Leading layout in mixed groups and ambiguous
joins stay literal, including boundaries interrupted by a synthetic separator
or an excluded fragment. The rule preserves clipped fragments, meaningful
Unicode whitespace, indented or fenced code, lists, table structure, PDF text
and uncertain or protected warning and procedure boundaries.

A hit with no eligible original span, including a layout-only hit, yields
insufficient evidence. The ranked limit is 16 selectors across the complete
selected groups. Seventeen eligible spans yield insufficiency before excerpt
exposure. The projection never clips a group to fit. This limit is separate
from the stored chunk record's 256-fragment maximum and the contextualization
job's 16-fragment maximum, which still counts the admitted job fragments.
Stored layout and coverage are untouched. Released spans keep the exact UTF-8
bytes of the extracted block slice and its start-inclusive, end-exclusive
Unicode code-point positions. An issued citation still reopens its exact
retained revision and span under current source-read authorization.

[Ranked projection](../src/slaif_raggedized_helper/private_ranked_originals.py) ·
[Contextualization job bounds](../src/slaif_raggedized_helper/jobs.py) ·
[Citation reopening](#reopening-current-source-authorization-and-retained-immutable-revision-identity)

## Accepted support expansion and qualifier integrity

Support expansion happens only over the selected target's existing
verified COMPLETE contextualization owner and its exact accepted member,
bound through the retained membership reference: the bounded verified
owner observation (verified job ID plus the bare SHA-256 of the exact
admitted plan bytes and of the verified accepted member) must equal the
retained reference for the selected row ordinal, and the exact accepted
output bytes must be the canonical re-encoding of the live accepted
record. A detached support text, a relation that does not admit the
selected relation, a different-revision support, a fabricated or
mis-anchored link, a different-revision neighbor or a tampered neighbor
fragment yields no evidence (donor report
`oap/parallel/reports/PAR-013-ORIGINAL-SUPPORT-A.json`;
`test_support_refusals`).

The neighbor chunks must be the exact verified chunks of the target's
retained original bundle and exact retained contributor rows of the
held catalog - none of them the target itself - and the supplied links
must be the actual retained original-bundle neighbor records, one
anchored at the target. The unit starts with the literal selected
interval only; the authorized additions are the verified native source
fragments of the bound neighbor chunks whose blocks the accepted support
reference admits, repeated and partially overlapping ranges merging per
block so repeated original text appears exactly once.

A released warning joins the unit only as its deliberate coherent
addition: its own verified span, its exact qualifier bytes (the
`WarningUnit` qualifier boundaries) and its recorded reason stay
together in the same coherent unit (`test_warning_unit_complete_coherent`).
The released unit also carries the approved `OriginalExcerpt` citation
records for its finished coherent unit: one or more disjoint
citation-safe pieces per merged interval by the deterministic advancing
cursor partition, every piece bound to the actual authorized retained
row of a bound chunk whose verified native source fragment for that row
covers the cursor, a gap staying a fixed refusal, and the projected
pieces backstopped by exact byte equality with the unit's source bytes
(donor report
`oap/parallel/reports/PAR-013-SUPPORT-SOURCE-SPANS-A.json`;
`test_citation_partition_partial_overlap_and_containment`).

## Trusted source-evidence accounting and full rendered gateway admission

These are distinct admission layers (architecture 15.1). The trusted
source-evidence token accounting of the pack - initial targets 4k-6k
source-evidence tokens - is separate from the full rendered input
admission - at most roughly 12k total input including instructions and
bounded conversation history and around 1536 output tokens - and the
actual visual overhead and the configured server limit are additional
admission conditions. The reviewed seams deliberately leave token
accounting and short-ID allocation to the later composed owner (donor
report `oap/parallel/reports/PAR-013-SUPPORT-SOURCE-SPANS-A.json`); the
request-local `EvidencePack` of architecture 15.1 is where token counts
and the finite citation registry live. That composed owner is now the
private normal retained answer entry, where the normal pack owner
(`project_normal_evidence_pack` in
`src/slaif_raggedized_helper/private_evidence_pack.py`) applies the
coherent source-evidence budget and allocates the request-local citation
IDs and the guarded gateway consumer (`generate_evidence_answer` in
`src/slaif_raggedized_helper/private_evidence_generation.py`) applies the
separate full rendered admission, assembled by
`compose_normal_evidence_answer` in
`src/slaif_raggedized_helper/private_evidence_answer.py`. The donor
seams retain their limited per-seam coverage, and the assembled
end-to-end software witness is
`tests/integration/test_private_evidence_answer.py`. The seams
grant no query authority: gateway admission is full-rendered admission
under the configured server limits, not a property of the released
evidence bytes.

## Request-local short-ID citation association

The server assigns short request-local evidence IDs (`E1`, `E2`) mapped
to exact snapshot/document/span records; the model may cite these IDs
but may not construct arbitrary filesystem paths or source URLs
(architecture 15.2). Validation rejects an unknown citation ID and
ensures the cited evidence was actually in the pack, and the final
response contains the server-owned source references (architecture 15.2
and the citation shape of architecture 16.3). The IDs are
request-local: they grant no cross-request or cross-principal authority,
and their allocation is downstream of the reviewed seams: the composed
normal retained answer owner allocates them at the pack step
(`project_normal_evidence_pack`) and the guarded gateway consumer
validates the returned IDs against the server-owned registry
(`generate_evidence_answer`), as proved by
`tests/integration/test_private_evidence_answer.py`.

## Reopening: current source authorization and retained immutable revision identity

Opening a cited excerpt or span performs current authorization and
resolves the retained immutable revision (architecture 15.2). The
immutable snapshot is data history; current authorization is a separate
atomic policy view with a revision/epoch (architecture 13.3). Token
revocation or removed principal labels narrows access immediately at the
next authorization boundary without rebuilding vectors, and rolling back
to an older snapshot cannot restore a revoked token, unblock a withdrawn
source or undo the current policy epoch.

Identity, not content, is the custody key: a retained row binds the
exact `revision_id`, the source-scope digest and the retained
chunk/representation identity, and a different revision with identical
content is not the retained original. The donor base proves the identity
checks at the seams as related evidence: the indexed excerpt and support
fixtures refuse a current revision mismatch for an existing selection
(`test_excerpt_release_refusals`, `test_support_refusals`; the donor
reports cited in Provenance), which shows the identity checks on an
already selected retained row; the donor seams alone do not prove the
composed normal citation reopen entry or a withdrawn retained revision
with identical replacement content. That composed proof is now provided:
the private reopen entry `open_answer_citation_source` in
`src/slaif_raggedized_helper/private_citation_source.py` resolves the
same server-owned registry association for the exact authorized
request/pack and short ID and passes the associated approved excerpt's
exact retained chunk and representation IDs to the existing
cited-original opener under its own fresh source-read authorization and
fixed end, and the joined witness
`tests/integration/test_private_evidence_answer.py` proves the exact-row
reopen and the same-content replacement refusal, where a different
revision that shares the verified blob is refused. The withdrawn-revision
scenario remains the required architecture behavior: missing or withdrawn
evidence produces an explicit unavailable/denied result, not a link to a
newer document with different content (architecture 15.2, and the
non-disclosing 404 policy of architecture 16.4).

## Insufficient evidence and unsupported or contradictory versions

If necessary evidence cannot fit, the pack selects a smaller coherent
set or reports insufficient evidence; an answer must not lose a
qualifying exception merely to preserve a desired number of chunks
(architecture 15.1). The answer-generation policy requires use of only
the supplied evidence and disclosure of insufficient or contradictory
evidence (architecture 15.3). Supported successful outcomes include
`answered` and `insufficient_evidence`, and a source-only result is
explicitly identified as such rather than disguised as an answer
(architecture 16.3). An insufficient-evidence answer is not a transport
failure: it is a supported successful outcome represented separately
from an unavailable backend (architecture 16.3 and 16.4). The
error-body fields - a stable code, a safe message and a request ID,
with internal model responses, private source names/paths and
credentials kept out of errors - attach specifically to the separate
error bodies of architecture 16.4, not to the successful
insufficient-evidence result.

## Citation linkage versus independent factual support

Citation ID validation is linkage, not entailment: it ensures the cited
evidence was actually in the pack; it does not establish that every
sentence is entailed by its citation. That is a separate evaluation
obligation with gold source spans and human inspection (architecture
15.2).

## Original page/crop references: text-only versus visual

The block record carries the original page/crop references (`page_ref`,
`crop_ref`) and an origin of `native` or `visual_transcription`
(`provenance_records.Block`). Native text, literal visual transcription
and model interpretation are different origins; a described diagram
connection is not silently promoted to native text, and a model
description does not create a bounding box (architecture 7.4).

The reviewed seams and their fixtures are text-only: the admitted
surface is the native non-visual block and its verified native source
fragment. Text-only fixture findings are not actual visual support and
must not be read as such. The architecture binds the eventual visual
surface separately: the original approved page/crop bytes with safe
content headers under current source/image authorization (architecture
16.1, `GET /v1/images/{image_id}`; the citation registry's
"original page 12 and optional crop C", architecture 15.2).

## Future surface, and the in-tree deployment and service authority contracts

The route names of architecture 16.1 (`/v1/search`, `/v1/answer`,
`/v1/sources/{document_revision}`,
`/v1/sources/{document_revision}/spans/{span_id}`,
`/v1/images/{image_id}`) and the answer/citation result shapes of
architecture 16.3 are published architecture names for the eventual
external surface. This local candidate neither implements nor operates
those endpoints, and this document is not an operator command to invoke
them. Index building, activation, credential provisioning and GPU
process control remain private CLI operations (architecture 16.1).

Deployment and service authority are governed by the in-tree contracts:
processes and deployment profiles (architecture 5), service contracts
(architecture 6.3 - `AuthorizationService` returns the immutable request
scope and policy epoch and a caller restriction can only narrow operator
authority; `EvidenceBuilder` expands only authorized original supports;
`AnswerService` yields the validated answer/abstention/failure
outcome), and identity, authorization and revocation (architecture 13,
including 13.3 current policy and immediate restriction).

## Test evidence at the described boundary

Actual reviewed test evidence at the boundary, at the exact identities
below:

- Excerpt boundary (013-a), `tests/integration/test_source_evidence.py`
  (SHA256 `19119ea41673cecb8c13ccbbbd7342f30bf1c514caf759fcc015ccc8cabee4f1`):
  `test_retained_excerpt_releases_the_literal_original_bytes` (literal
  native bytes at non-ASCII multi-code-point offsets with the exact
  scope and anchor), `test_excerpt_release_refusals` (changed current
  allowance, current different admitted revision or scope digest,
  unavailable original at the held pin revalidation - held pin and
  durable evidence unchanged), `test_excerpt_boundary_refusals` (wrong
  store, wrong root, escaped span, non-callable provider, malformed
  fixed ends - before any read).
- Support boundary (013-b/c),
  `tests/integration/test_evidence_original_support.py` (SHA256
  `4543ed5aea23d309ecc97298b197c10f1755a4ed4f1d8a7fb19706c3fa576b6e`):
  the six focused cases, among them the literal released original bytes
  with the independently asserted line `b'world'` absent from the target
  chunk text released exactly once through the actual verified
  contributor row's bound neighbor chunk, the warning
  partial-overlap merge with the complete qualifier in the same
  coherent unit, the content-free structural refusals after the
  retained materialization under the two `before_read` observations
  with the explicit verified read never reached, the final current
  authority refusal yielding no unit and therefore no projection, and
  the direct partition oracle for partial overlap, containment and
  gap.
- Owner/accepted-member side,
  `tests/unit/test_contextualization_accepted_artifact.py` (SHA256
  `20847d5c45aac64f0b786f13300a8d2359ff9c667a10010713a9010b8997c625`):
  `test_only_accepted_exposes_member_and_raw_path` (only the accepted
  owner declaration exposes its member); and
  `tests/integration/test_provenance_records_composition.py` (SHA256
  `96a41c2d80cd29da423bb9df3b761349a89cb3e32899105fea87f9de821d29af`):
  `test_real_store_to_provenance`.

The reviewed immutable reports at the exact base are
`oap/parallel/reports/PAR-013-ORIGINAL-EXCERPTS-A.json` (SHA256
`ea3e5f56d7854e024ffa1df129e5f5ddff327844a4f86b5ff4d9e577fcd57a70`),
`oap/parallel/reports/PAR-013-ORIGINAL-SUPPORT-A.json` (SHA256
`7fb454e0cffa2af778235c4b8c9a3ee01696d3f56d5e191b33653afeb6e84fea`) and
`oap/parallel/reports/PAR-013-SUPPORT-SOURCE-SPANS-A.json` (SHA256
`0e4eb2309097c306ca3e0de4248cc762cc2a2d5163e0b45fca7a88e6740f2625`);
their witness lists bind every source statement above to reviewed
bytes.

## Provenance and exact identities

Every statement in this contract traces to a named architecture section
or to the exact bytes below, as indexed by the lane's
`source-inputs.json` (source index SHA256
`046c5f6417295b51821614125acbcc67aef9efe96d7aef22cb276572a94cf487`,
recorded by the lane control) and the audit resolutions it lists under
`audit/contextualization-order-preparation/`. The numeric 013 mandate
(`oap/strategic-instructions/initial-orders/013-a-evidence-and-citations.md`,
SHA256 `1d52abcb70c612a14fbfccd6d5f521343f901ac6dd4e83624d25b6b70ce06967`)
is the mandate for numeric 013, of which this lane is the
LOCAL_CANDIDATE. Lane process state: Baseline NOT_RUN; DHA Decision
NONE.

| Artifact | SHA256 |
|---|---|
| `ARCHITECTURE.md` | `4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a` |
| `src/slaif_raggedized_helper/evidence_original_support.py` | `0b4842ad3c5ae70a6c4efdf2fb96f59ae52fc91b3bafb860533495c7652052c5` |
| `src/slaif_raggedized_helper/source_evidence.py` | `cecf5baea27d9ab284ecfa64cdacc985e70f03b2f558b61377c39a826c5e410f` |
| `src/slaif_raggedized_helper/source_admission.py` | `7e4182d4ac4f8a201fd62ff480bf45d53903f2283b5674dd37ac94b0e64e6c36` |
| `src/slaif_raggedized_helper/provenance_records.py` | `88d3edfcfbfd7cb44a7d2a3fbd84d6fd01525a11e5c07a4416a6a316a57178a9` |
| `src/slaif_raggedized_helper/raw_snapshot_catalog.py` | `f92103ae9d06299e48648dd0d784a268c3767f2d60ad6aaea1869413badccbb7` |
| `src/slaif_raggedized_helper/source_bound_ranking.py` | `b0eeaa261705e98252912e7ddd9fceef3d0ae4b4e6577494a1d89660d0967e9e` |
| `src/slaif_raggedized_helper/context_generation.py` | `294d31c373b01e24e795a9e89baa74ef87e67736c81ecead79a60f3b413b8953` |
| `src/slaif_raggedized_helper/context_artifacts.py` | `2d1164ec2ddcc17e83eb114b6e495fd4962b221ca3330acb7cabd76ea1ac6fef` |
| `tests/integration/test_evidence_original_support.py` | `4543ed5aea23d309ecc97298b197c10f1755a4ed4f1d8a7fb19706c3fa576b6e` |
| `tests/integration/test_source_evidence.py` | `19119ea41673cecb8c13ccbbbd7342f30bf1c514caf759fcc015ccc8cabee4f1` |
| `tests/integration/test_provenance_records_composition.py` | `96a41c2d80cd29da423bb9df3b761349a89cb3e32899105fea87f9de821d29af` |
| `tests/unit/test_contextualization_accepted_artifact.py` | `20847d5c45aac64f0b786f13300a8d2359ff9c667a10010713a9010b8997c625` |
