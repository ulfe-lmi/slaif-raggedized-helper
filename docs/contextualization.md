# Contextualization — bounded whole-parent and section annotation software (010 slice)

This document describes the ACTUAL behavior of the 010 contextualization
modules implemented and tested in objectives 010 (branch
`oap/010-contextualization-jobs`): `context_generation.py` (bounded
whole-parent request construction with the complete approved extraction
required at the whole-parent entry — the 010-b correction of the 010-a
contiguous-window admission gap — and the admitted section-plus-
references construction), `context_job_plan.py` (the v2/v3 one-target
admission plans), `context_bundle_inputs.py` (the verified one-target
bundle input), `context_worker.py` (the owned dispatch, publish, reuse
and repair lower worker) and `context_resume.py` (the bounded whole-
parent resume), together with the reviewed whole-parent operator
command component inputs (trusted declaration loading and trusted
command reconstruction) as separately gated component inputs.
It is a contract excerpt, not the full architecture (A05–A12,
V2-02/V2-04). The reviewed whole-parent operator command over these
components, and the reviewed explicit section command selection on
the same normal entry, are documented in the operator section below.

## Source and scope preconditions

A whole-parent annotation request is built for ONE target chunk over
ONE stable parent view:

- **Structurally validated original.** The parent view is the ordered
  original block records of one exact revision + extraction, as
  produced by the real structured text extraction adapter (bounded,
  literal, code-point-accurate). At the whole-parent entry (010-b) the
  builder requires the COMPLETE approved extraction: before any usable
  parent input is constructed it compares the supplied ordered view
  against the complete verified registry selection for the target's
  exact revision + extraction, reusing the registry's exact
  revision/extraction identity semantics. The view must be that
  complete selection — every verified block of that exact revision +
  extraction, each record registry-identical, in registry order. A
  contiguous subset is refused with a fixed input-free error, including
  a subset that omits a target original and one that contains the
  target but omits another original block. Because the bound target's
  fragments are verified against the same exact revision/extraction
  blocks, the complete view includes every target fragment. Same-
  revision blocks from other extractions are not part of the selection
  and remain ineligible.
- **Bound target.** The target chunk must bind through
  `Registry.bind_chunk` (exact revision/extraction dependency, exact
  original spans, reconstructed text and content digest, canonical
  chunk ID). A chunk that does not bind is refused with a fixed
  input-free error.
- **All-labels scope gate.** The scope returned by `bind_chunk` is the
  all-labels scope of the chunk's revision. The caller's `Grants` (and
  optional `Restrictions`) are explicit builder arguments and are
  checked with the existing `reader_allows` all-labels scope check
  BEFORE any generation input is serialized. Scope rejection raises a
  fixed `ContextualizationError` and produces no usable request and no
  gateway call; restrictions narrow only and can never widen.
- **No generated source.** The target serialization is built only from
  the bound chunk's original source fragments (block, half-open code-
  point span, copied text) and separators, plus the chunk text. No
  previously generated output, annotation or derived record is ever a
  source of a contextualization request.
- **Source/ACL equality (ARCHITECTURE 10.1).** The parent material must
  have the same approved source-access boundary as the target. The
  worker's broader filesystem privileges do not authorize feeding
  private background into a public chunk's context request, and a
  mismatched source/ACL input is rejected before generation, not left
  for the model to keep secret. The approved parent-view identity is
  part of the generation fingerprint and cache grouping. The
  stable trusted parent serialization is the stable prefix shared
  across the eligible requests over one parent view, with only the
  target suffix varying per target; earlier generated annotations
  never become source material for later annotations.

## Request shape

The nominal annotation `GeneratorRequest` carries:

- one trusted instruction (the versioned annotation template; trusted
  operator configuration, never derived from source or query content);
- exactly two ordered semantic items:
  1. the deterministic complete approved parent serialization
     (`slaif-parent-v1`: revision/extraction header then each ordered
     block record under a bounded marker line) — the stable prefix;
  2. the target serialization (`slaif-target-v1`: chunk ID, revision,
     extraction, policy, then each original source fragment with
     block/span, then the chunk text) — the varying suffix.

  The existing gateway item ordering preserves that separation in the
  wire envelope (one `input_text` part per item, in order); the owned
  loopback witness asserts the preserved prefix bytes and the distinct
  suffixes on recorded bodies.
- the explicit model/adapter identity (which must declare `JSON_MODE`),
  `response_format: json_object`, an explicit finite deadline
  (`deadline_seconds`, structural bound 3600 s), and the capped
  requested output (`max_output_tokens`, ceiling 160 per A12's ~160
  annotation cap).

## Section-plus-references construction (v3)

The builder's adaptive entry `build_adapted_request` is the actual
section-plus-references construction (ARCHITECTURE 10.2). The actual
configured builder validates the original identity, the target binding,
the access boundary and the complete registered sequence BEFORE
choosing a smaller view: when the exact whole-parent serialization
fits the whole-parent structural budget, the returned request is the
legacy whole-parent construction itself, byte-identical. Only a
genuine whole-parent UTF-8 structural overflow selects the smaller
view:

- the actual unchanged navigator runs on the exact admitted original
  (exact complete sequence, binding, scope, coherent section, verified
  title provenance, contents, references and destination bodies); the
  section view carries the parent's title, heading hierarchy and
  extracted table of contents and resolves necessary explicit
  references to original blocks from the SAME parent, and an
  unresolved or ambiguous supported reference prevents admission;
- the admitted fact view (selected section plus the deduplicated
  referenced bodies) must be an actual smaller original view — fewer
  original blocks than the complete registered sequence; a no-sections
  original has no smaller section and cannot enter the mode; a
  generated overview may aid navigation but cannot replace absent
  original facts (ARCHITECTURE 10.2);
- the exact admitted section serialization is re-derived from the
  view's own records through the existing bounded serializer and must
  fit the explicit structural section envelope — the separate
  `max_section_bytes` (default 32,768) — with any overflow refused
  without trimming source facts;
- unsupported input, an omitted block, a mismatched source, a denied
  scope or a foreign extraction cannot select the smaller view: they
  are refused before the selection with fixed input-free reasons, and
  unsupported source media refuses before any adaptation is requested.

The section request keeps the two ordered semantic items — the stable
admitted section serialization (the `section_plus_references` mode and
its exact admitted bytes) and the repeated target serialization.
`build_section_job_plan` translates one built section request and its
exact target chunk into the nominal admitted v3 one-target plan
carrying the explicit mode, the section-view fingerprint and the bound
revision/extraction; the job identity is the one the parser derives
from the plan, and the plan is returned only after its calculated
generation matches the actual exact section builder generation
fingerprint (the parity oracle); a mismatch or unsupported input
yields a fixed input-free refusal. In the shared worker admission the
supplied plan's exact wire format selects the established whole-parent
entry or the admitted section entry; a data-only plan or digest grants
no source authority, because the mode and the view are always read
from the builder's actual reconstruction, never from the supplied
plan. The v3 section handling's explicit resume and its explicit CLI
selection are reviewed and documented in the operator section below.

## Identity and fingerprints

- **Parent fingerprint** (`parent_fingerprint`, versioned canonical
  `fingerprint()` digest): bound to the exact revision + extraction
  and the ordered block records (block ID, order, kind, anchor, text
  SHA-256). Stable across targets; a changed original view (content,
  order, block set, revision or extraction) invalidates it.
- **Generation fingerprint** (`generation_fingerprint`): binds the
  parent fingerprint, the target chunk identity (chunk ID + text
  digest) and the explicit generation dependencies — model
  name/adapter/revision, annotation template ID + instruction digest,
  and sampling (temperature, top_p, max_output_tokens). A changed
  generation dependency invalidates the generation identity without
  touching the parent digest.
- The `GeneratorRequest.request_id` is derived deterministically from
  the generation fingerprint (stable per target and dependency set).
- The v3 section plan carries the section-view fingerprint — the
  admitted view's own identity, proven against the view's records and
  its serialization — in place of the whole-parent parent-view
  fingerprint.

## Established structural budget

- The first budget is **inspectable UTF-8 bytes**, not tokens: the
  parent serialization is checked as the EXACT UTF-8 byte count of the
  complete approved serialization against `max_parent_bytes` (default
  65,536 bytes; any configured value is bounded by the existing schema
  per-item limit `MAX_INPUT_CHARS`, and UTF-8 bytes are never fewer
  than code points, so the `TextItem` character bound holds). The
  serialization is built incrementally so that materialization work
  and memory are bounded to the configured cap plus one individually
  bounded original block and its marker: a byte over the cap is refused
  with the fixed error and zero gateway calls, and the exact
  authorized successful view keeps the stable serialization unchanged
  (verified at the exact parent-byte boundary: at-cap builds, one byte
  over is refused). The target serialization is checked against the
  same schema limit. The adaptive entry instead checks the admitted
  section serialization against the separate `max_section_bytes`
  structural envelope (default 32,768 bytes, bounded by the same
  per-item limit).
- The requested output is capped at `ANNOTATION_OUTPUT_CAP_TOKENS`
  (160); this is a capped REQUEST, never a measured token count.
- Byte budgets and the deterministic chunk-counter fixture counts
  (`SUPPLIED_UNVERIFIED` provenance) stay in their actual categories:
  they are NOT installed tokenizer observations.

## Owned annotation worker

The lower owned worker (`context_worker.py`) runs trusted annotation
jobs on one durable journal, the only state, under the same configured
builder. There is no automatic retry anywhere in the module.

**Pre-journal admission (shared by dispatch, reuse and resume).** The
supplied plan must be the complete admission plan of the gated
`context_job_plan` translation for the actual bound request/target
with the exact job identity; the supplied `Registry`, `Grants` and
`Restrictions` must be the same trusted objects the configured builder
carries, so the producer-entry scope gate and the receiving validation
gate are one gate; the supplied original must be the exact approved
structured-text original of the built target parent, authenticated by
the existing provenance catalogue, with scope exactly equal to the
built parent scope; and the exact trusted template/policy/runtime
declarations must match.

**Dispatch.** The dispatch additionally requires, before the journal
is opened, the normal generator adapter boundary: the nominal
generator identity must be the route serving the construction's
model (same name and adapter; a missing adapter revision cannot
attest a required specific model revision). The worker opens the
caller's owned journal handle on
the exact admitted plan bytes and requires, before any claim, the
fresh PENDING state: an existing active or terminal attempt has no
dispatch. It then persists CLAIMED, then RUNNING with the exact owned
attempt identity, and performs ONE actual adapter invocation. The
returned nominal result is validated with the same configured builder
and the exact input records; the accepted result yields the exact
typed accepted context with the journal retained RUNNING (no artifact,
no COMPLETE) and establishes the bounded publish closure on the
outcome.

**Genuine journal publication.** The publish closure captures the
exact accepted result, the actually available usage, the live handle,
the attempt identity and the dispatch revision as its own lexical
variables, and its public callable takes only the store: no accepted
or outcome value is accepted as proof of the dispatch result, the
callable has no replaceable record shape, and a caller-substituted
nominal witness cannot drive the publication. Inside the caller's held
owned dispatch context it publishes the canonical typed
representation (the accepted codec) through the exact job-specific
immutable store, attaches its durable locator under the same RUNNING
revision, and only then — on a clean exit of the publish context —
promotes the attempt to COMPLETE bound to the retained verified
locator, preserving the actually available usage — genuinely missing
counts stay null and are never invented — and the terminal attempt
record carries
the fixed `CONTEXT_ACCEPTED` diagnostic. A controlled interruption
after the durable attach leaves a recoverable RUNNING, and the first
interruption propagates with the retained publish outcome attached.
Every non-accepted result instead persists its fixed terminal raw-only
state and carries no publish operation.

**Typed annotation checks.** The receiving validator
(`context_validation.py`) re-checks the nominal result against the
same trusted construction (ARCHITECTURE 10.3): the response parses to
the declared schema; the target and support IDs exist in the permitted
original material — for a section request the support boundary is
exact, only the actually selected sections and the deduplicated
referenced fact blocks exposed by the reconstruction may support the
context; the protected-fact rules (version, identifiers, numbers,
units and negation) are defined conservative string rules against
the bound target chunk's original text that cover only the supported
syntax named in each rule and may over-refuse; length and
representation budgets
must fit, checked as fixed refusal conditions — this software does not
automatically shorten, regenerate or re-chunk; supporting permissions
are consistent, with derived permissions never weaker than any
contributor; and `needs_review` or contradictory source context is
kept out of the accepted enriched index. These checks establish
structural consistency and detect important failure classes; they do
not prove semantic entailment.

**Durable terminal evidence.** The validator's closed status set maps
to fixed terminal states and fixed diagnostic codes persisted with the
typed attempt record: `refused` to REJECTED/CONTEXT_REFUSAL,
`needs_review` to REJECTED/CONTEXT_NEEDS_REVIEW, `rejected` to
REJECTED/CONTEXT_REJECT_<reason>, `incomplete` to
REJECTED/CONTEXT_INCOMPLETE, `failed` to FAILED/CONTEXT_FAILED, and
`unknown_completion` to UNKNOWN_COMPLETION/CONTEXT_UNKNOWN_COMPLETION.
The attempt record carries the exact safe request/attempt identity,
the genuinely available usage counters, the fixed diagnostic, and no
raw model data. A rejected or held
result exposes no accepted artifact and never modifies the registry,
the view, the target chunk or the original text: the original chunk
stays eligible on its existing raw path — original-only retrieval when
the result is rejected.

**No-call verified reuse and repair.** `owned_annotation_reuse` is the
fresh-owner recovery and reuse entry. A COMPLETE state with verified
durable evidence returns the exact accepted record with NO new
transport invocation, only after the store member bytes, the bounded
codec decode and the fresh typed re-verification (the whole record,
including the original-view fingerprint, compared against the fresh
trusted accepted). A retained RUNNING with exactly one verified
locator is repaired under a typed member review that gates the repair
epoch, with the live current-policy observation as the last caller
observation of each epoch, near the CAS; a decodable payload whose
original-view identity differs leaves the retained RUNNING uncompleted.
A RUNNING without a verified locator, a terminal non-accepted state,
or a changed current policy/runtime declaration is left retained
without transport. Reuse cannot widen current scope: the same trusted
scope gate re-runs on the fresh re-verification.

**Bounded whole-parent resume.** `context_resume.owned_annotation_resume` composes the dispatch/reuse/repair entries
under one bounded call budget (exactly zero or one, rejected before
any journal state or invocation) and the caller's single outer
monotonic end, observed before each local phase; its expiry stops the
operation with the fixed deadline refusal and the last verified
partial facts. It routes on the exact durable state: a fresh PENDING
with a one-call allowance reaches one existing owned attempt through
the dispatch entry, publishing an accepted result only through the
dispatch's bounded publish closure with the caller's separate already-
owned writable output store; a COMPLETE state and a RUNNING state with
exactly one verified locator use the existing fresh-owner reuse and
typed repair entries with the current policy observation passed
through; a fresh PENDING with a zero allowance, a non-fresh or
retained state, and every terminal non-accepted state stay retained
under the inspect path with no attempt and no transport invocation.
A reuse, artifact or integrity refusal propagates unchanged — no
generic fallback. The yielded receipt is fixed and content-free
(phase, exact durable status after the operation, adapter
invocations, observed usage, canonical verified durable locator); no
accepted payload or content field enters it.

**Retained and uncertain work.** Retained states are inspected, never
re-dispatched or retried; a later dispatch on the same journal is
refused while the state is not fresh PENDING. When the durable
evidence cannot be read, the resume receipt reports the fixed
UNREADABLE marker instead of inventing state. A generator call
whose completion is unknown persists the UNKNOWN_COMPLETION
terminal evidence with the preserved request/attempt identity and
prior completed artifacts, and the current owned entry provides no
retry of that attempt — there is no exactly-once claim
(ARCHITECTURE 21.1).

## What the counts mean

Five different quantities are kept in their actual categories:

1. **Structural byte budget.** The deterministic inspectable UTF-8
   byte gate of the established structural budget: exact byte counts
   of the admitted serialization against `max_parent_bytes` (whole
   parent) or the separate `max_section_bytes` envelope (section),
   bounded by the per-item limit `MAX_INPUT_CHARS`. Not a token
   measure.
2. **Actual rendered observations.** Measured prompt tokens and
   prefill under the installed qualified tokenizer/runtime
   (ARCHITECTURE 10.2/10.4); the suggested soft parent-text budgets
   (160k for the established ~190k V100 profile, 80k for the ~100k
   RTX profile) and actual admission follow that qualified
   accounting.
3. **Consumed transport/adapter allowance.** Declared operator
   budget, not runtime authority: the transport allowance is one to
   sixteen, the adapter allowance independently zero or one (the no-
   call inspect/reuse case). The resume receipt's
   `adapter_invocations` counts only actual adapter invocations, and
   only when observed (zero or one); model requests and transport or
   template traffic are separate quantities that remain unavailable
   there.
4. **Observed usage.** The actually observed optional usage counters
   of a dispatch result, preserved unchanged; missing counters stay
   null.
5. **Actual model executions.** Never claimed by this slice.

## Reviewed whole-parent command component inputs

The first whole-parent operator program composes, in order: the
trusted local command input (the named declaration and the exact
prepare plan, admitted before the verified bundle is opened), the
verified one-target bundle input, the trusted command reconstruction,
and the owned dispatch/reuse/resume lower worker. The two command
components are reviewed component inputs, cited at their exact source
commits:
`src/slaif_raggedized_helper/context_command_input.py` at commit
`adecf1802aa6c802c2d5a3ec266a16f29ad2cd62`, and
`src/slaif_raggedized_helper/context_command_builder.py` at commit
`f40abc124ade922d4678573f534658351603e30e`.

**Declaration (command input).** `load_command_input` reads one
explicitly selected trusted declaration with the shipped named-file
reader (`private_evaluate_input_file.read`) under the caller's one
original exact finite float monotonic end, and admits a bounded
versioned strict JSON shape — the exact top-level field set and
nothing else:

- `schema` (int, exact value 1) and `mode` (`gateway` or `direct`);
- `config` and `paths` with exactly `original`, `bundle`, `output`,
  `journal` and `plan`;
- `bundle`: the actual stored bundle identity — the bare 64-character
  lowercase hex container selector; a prefixed parent-view identifier
  is a different namespace and is refused when substituted for it;
- `parent_view_fingerprint`: the plan's parent-view fingerprint, the
  separate prefixed digest namespace matched against the admitted
  plan;
- `target`: the one exact target chunk identity digest, matched
  against the plan;
- `grants` and `restrictions`: the existing provenance record
  admission with its current semantics;
- `policy` and `runtime`: the declared current declarations, matched
  against the bound plan;
- `adapter_allowance` (exactly zero or one) and `transport_allowance`
  (one to sixteen), independently valid: the transport bound exists
  because the selected client requires a positive dispatch budget, and
  the zero adapter allowance is the no-call inspect/reuse case.

Duplicate decoded keys, malformed fields, a prefixed identifier
substituted for the bare bundle identity, nonstandard constants, float
tokens, invalid declared paths and invalid declared budgets refuse
before the plan read. The one prepared plan file is then read exactly
once through the same named-file reader under the same caller end and
admitted with the strict shipped v2 whole-parent plan and JobSpec
admission (`jobs.make_spec`), which requires the expected job
identity, the plan's one exact target matching the declared target
identity, the prepare purpose, and the matching declared current
policy and runtime; a wrong job, wrong target, non-prepare purpose,
mismatched scope or current declaration, multi-target plan or v3 plan
refuses at this entry. The named-input boundary is cooperative and
finite: the caller's end must keep positive remaining time of at most
30 seconds exactly as the named reader admits, is observed after every
actual phase and before the usable return, and is never extended or
reset. The returned `CommandInput` is one closed immutable typed
record holding the pre-admitted inputs, the actual admitted raw plan
bytes preserved for the owning worker, and the original end still
binding the scope; it confers no service authority or source rights.
Every ordinary refusal, including an invalid or late end, normalizes
to the one fixed content-free `CommandInputError` with a fixed public
message and no partial result returned, and the actual first
non-ordinary interruption keeps its identity unchanged. No CLI,
route, store, journal, transport, generator or policy writer is opened
by this component.

**Trusted reconstruction (command builder).**
`rebuild_command(bundle, plan_bytes, *, model, policy, runtime,
output_reserve, end, clock)` rebuilds the real whole-parent
`ParentRequestBuilder` from the already verified one-target
`BundleInputs` and proves it through the existing pure worker
admission. The admitted plan is DATA ONLY: the trusted configuration
(verified registry, exact original, ordered blocks, target) comes from
the verified bundle; the exact model/adapter/revision identity comes
from the selected route's nominal identity (the prepared client's);
the annotation template and instruction are the shipped versioned
template ID and instruction digest; no raw instruction, model
capabilities, scope or target content is sourced from the plan. The
command requires the v2 whole-parent wire, the prepare purpose,
exactly one target, the exact selected identity, the trusted template
ID and instruction digest, and the plan's nominal sampling supported
and within the route's actual output reserve. The shared pure worker
admission compares every rebuilt plan byte and the actual JobSpec
identity over the verified original/registry/blocks/target; the same
caller end is reasserted before the builder is constructed, at the
admission boundary (an end passed by then is refused with zero pure
admission calls) and after the pure admission; the builder deadline is
only the finite positive remaining duration bounded by the current
request schema. The separate output state is the caller's separate
already-owned writable output store consumed later by the dispatch's
publish closure, and the independent call allowances are the
caller's. No config, file, store, journal or transport activity
happens in the command; a refusal provisions no owner and produces no
request for dispatch, with the closed fixed codes identity, expired,
plan, request, scope and output. The v3 section handling stays
outside this v2 component (its reviewed section counterpart is
documented in the operator section below); the reviewed whole-parent
operator command that composes it is the ARCHITECTURE 20.2 entry
documented in the operator section below.

The reviewed compositions confirm that the real bundle reopens from
the captured input with the exact target and current scope, and that
the actual reconstruction composes with the verified route, the true
bundle owner and the durable resume to one dispatch and no-call
reuse.

## Reviewed whole-parent operator command

The reviewed normal entry (ARCHITECTURE 20.2) composes the reviewed
components above into one bounded operator command. The whole-parent
composition is cited at its exact reviewed source commit
`e45bcc7742ba48b9b0a40769664957447a9d1b28`, with the owned CLI
witness `tests/integration/test_contextualize_cli.py` at the same
commit; the current normal entry — that same whole-parent composition
with its v2 route unchanged, plus the reviewed explicit section
command selection documented in the section selection below — is
cited at its exact reviewed source commit
`3b6ab14743e33764738b6cbb937e5a8d3c8811ba`:
`src/slaif_raggedized_helper/cli.py` and
`src/slaif_raggedized_helper/context_command.py`. Whole 010 PARTIAL
and baseline NOT_RUN: no installed rendering, cache or token-
efficiency claim attaches to this section, and installed token and
prefix-efficiency claims require the real qualification of the final
section.

**Interface and offline help.**

    raggedized contextualize --resume --declaration FILE \
        --job ID --deadline-seconds N [--construction C]

The four required arguments are unchanged; `--construction` is the
optional explicit construction selection with the exact choices
`whole_parent` and `section_plus_references`, omitted by default.
`--resume` explicitly requests the resume/reconcile of the one named
annotation job selected by the construction choice (whole-parent by
default, or the explicit section selection). `--declaration` selects
the trusted named declaration file: the `schema` 1 declaration for
the omitted selection and explicit `whole_parent` (its covered field
set is the declaration above — the actual stored bare bundle
selector, the separate parent-view digest, the original private paths
and the distinct pre-existing output and journal directories), and
the `schema` 2 section declaration for the explicit section
selection, documented in the section selection below. `--job` is the
expected job ID in the exact `sha256:<64 lowercase hex>` digest form
and must be the prepared one-target job's identity for the selected
construction; a wrong expected job is refused at the declaration
boundary with zero transport and no journal created.
`--deadline-seconds` is a positive finite duration of at most 30 s,
the existing cooperative input/verified-bundle bound; a non-finite,
non-positive or over-bound value is refused at the parser boundary.
Help and import stay offline, and the top-level help lists
`contextualize` as "run/reconcile one bounded named annotation job
(the established whole-parent route by default, or the explicit
section_plus_references selection) over the explicitly selected
trusted declaration (fixed content-free machine receipt)".

The subcommand's offline help is `raggedized contextualize --help`.

**What one invocation runs.** One bounded named whole-parent v2 job
by default, or — with the explicit `--construction
section_plus_references` selection — one bounded named v3 section
job, as documented in the section selection below.
Under one monotonic end established at command entry from the
deadline and used through every phase without being extended or
reset, the command admits the declaration and the prepared plan,
captures the bounded regular config and validates the typed
configuration, selects the declared route mode (gateway or direct)
over the actual admitted configuration with its exact JSON-capable
nominal identity and the selected route's actual output reserve
retained — preparation spends no allowance and observes no transport,
and direct selection applies only under its actual admitted configured
private offline diagnostic profile — then admits the verified bundle,
rebuilds the trusted command, opens the explicit writable output
store and runs the owned resume. The declared output destination must
not select the original or the bundle root and the journal root stays
disjoint from all three, admitted as actual pre-existing directories
with pairwise distinct real identities before any owner opens — an
exact match or an alias of an existing root identity is refused
independently of path string identity — and the source owners stay
read-only with the output store and the journal separate. The
declared transport budget stays positive (one to
sixteen) in every mode, because the selected client requires a
positive dispatch budget. No implicit plan creation, fallback, retry
or config discovery exists in the entry, and the actual first
non-ordinary interruption (body or release) keeps its identity
through later ordinary or non-ordinary release faults.

**Fixed observed outcomes.**

- **One-call dispatch.** A successful fresh dispatch is one call,
  with at most one adapter invocation for the allowance overall; the
  accepted result publishes the exact owned artifact and the terminal
  COMPLETE is bound to the retained verified locator, the distinct
  durable state of a verified accepted publication.
- **Zero adapter allowance.** A fresh job with the zero allowance
  stays retained under the inspect path: no attempt and no transport
  invocation, still under the positive declared transport budget.
- **Verified reuse.** A COMPLETE state with verified durable evidence
  re-verifies the same durable locator with NO new transport
  invocation, and the receipt prints the same verified locator: a
  fresh process observes the same container and the recording gateway
  observes nothing, and the receipt does not emit the accepted
  annotation record.
- **Retained and uncertain work.** A retained result (a terminal
  rejected job with `container_id` null) and a verified accepted
  publication are different durable states; a rejected result and an
  unknown completion are retained and never silently dispatched again
  — the owned entry provides no retry (ARCHITECTURE 21.1).

**Fixed machine receipt and exit meanings.** Every complete or
honestly retained observation prints the one fixed content-free
machine receipt on stdout: `outcome` (complete or retained),
`resume_path` (the verified dispatch, reuse, repair or inspect path),
`durable_status` (the exact durable state after the operation),
`job_id`, `container_id` (the verified held locator only, null
otherwise), `adapter_invocations` (zero or one),
`actual_model_executions` (always `unavailable`), `usage` (the
observed optional input, output, prefill and cache-hit counters with
genuinely unavailable values null, never invented as zero, or null
where no usage was observed), `outer_end_expired`, `cleanup` (the
genuine observed release state — `clean`, `pending`, or null where
unobserved, never invented as `clean`) and `boundary`
(the selected client's safe transport categories — attempted template
work, attempted model calls, definite pre-dispatch failures, known
responses, ambiguous dispatches and remaining dispatches — or null
where none was observed). No network URL, path, source, supplied
reference bytes, exception message or response text enters the
receipt.

The fixed exit meanings: 0 for the receipt over the durable
observation (complete or honestly retained); 1 for one fixed coarse
refusal line on stderr — `contextualize refused: <code>` with the
closed status vocabulary declaration, config, output, route,
deadline, bundle, rebuild, store, resume, optionally annotated with
the observed cleanup state — and 2 for a parser-boundary argument
refusal with no work. The fixed issue exit retains an available
verified receipt when the output or read-owner release reports a
fault, or the end is observed expired at the final read or across the
normal owned release: the intact receipt stays in stdout with the
available route and usage facts and the genuine cleanup state,
together with the fixed issue line.

## Reviewed explicit section command selection

The reviewed explicit section command selection (ARCHITECTURE
10.1–10.4, 20.2 and 21.1) is the same normal `contextualize` entry
with the optional `--construction` flag, cited at its exact reviewed
source commit `3b6ab14743e33764738b6cbb937e5a8d3c8811ba`
(`src/slaif_raggedized_helper/cli.py` and
`src/slaif_raggedized_helper/context_command.py`). This section
documents the actual normal-entry scope only: the entry selects the
shipped section component triple — the section declaration input
loader, the section command reconstruction and the section owned
resume — as one exact set, while those component APIs remain
separately gated components. The established v2 whole-parent route is
unchanged: the omitted flag and explicit `whole_parent` keep the
`schema` 1 declaration, the v2 plan admission and the v2 owned
resume documented above.

**Selection and declaration.**

    raggedized contextualize --resume --declaration FILE \
        --job ID --deadline-seconds N \
        --construction section_plus_references

The same four required arguments apply and the flag is omitted by
default. The section choice admits the `schema` 2 declaration with
the explicit `section_plus_references` construction,
`section_view_fingerprint` in place of the parent-view field, the
same four pinned paths and prepared plan, the actual stored bare
bundle selector (still distinct from the view fingerprint), the same
grants/restrictions and policy/runtime admission and the same
allowances; its prepared plan is the v3 one-target section job plan
and its expected `--job` is that prepared v3 section job's identity.
The transport `mode` in the declaration independently selects
gateway or direct, and the section data alone grants no source or
route authority. Each entry admits its own exact declaration and
plan: a `schema` 1 declaration or a v2 plan at the section entry, a
`schema` 2 declaration or a v3 plan at the whole-parent entry. The
refusals are separate and fixed: an invalid `--construction`
argument is refused at the parser boundary with no file work; a
declaration shape or version mismatch is refused with the fixed
declaration issue after the declaration read and before the plan
read; and a plan version mismatch is refused with the fixed
declaration issue after the chosen plan read, always before the
journal is acquired and before any transport call. A refusal never
changes the mode or falls back to the other construction, and the
entry's own construction selection is exact: the omitted selection
and the two exact choice strings are admitted, and any other
direct-call value refuses with the fixed declaration issue before
the end is established and before any read or loader observation.
The section-plus-references
construction and its default-cap behavior are the v3 construction
and the established structural budget documented above, which this
section points to rather than repeats, and the same bounded
ownership, root admission, reverse release semantics and fixed
machine receipt and exit meanings of the operator section apply
without change.

**Reviewed normal-entry evidence.** Over privately owned genuine
published synthetic source with the default parent cap — 87,308
bytes of owned original source, whose serialized whole parent
exceeds the 65,536-byte default cap and selects the admitted
section, whose actual serialization is 12,392 bytes — the exact
normal entry was exercised in fresh CLI processes:

- one genuine default-cap dispatch with a valid original-reference
  support: a single transport call, the accepted publication bound
  to the retained verified locator and the durable COMPLETE;
- a verified no-call fresh-process reopen at zero adapter allowance
  re-verifies the same resulting locator with no new transport
  invocation;
- a retained rejection for an unexposed original block: the terminal
  rejected job stays retained, and a later reopen with allowance to
  call inspects with no new transport invocation;
- a retained uncertain completion: the ambiguous dispatch stays
  under the durable UNKNOWN_COMPLETION with the actual usage
  absence null, and a later reopen with allowance to call makes no
  second transport invocation.

All evidence is synthetic and offline: no installed token,
model-execution, cache or capability qualification attaches to this
section, and whole 010 stays PARTIAL with the baseline NOT_RUN. The
separate witness lane's committed section CLI tests and the exact
hosted receiving qualify product delivery separately.

## Verification

`tests/integration/test_parent_request_seam_composition.py` runs ONE
owned combined seam (owned manifest -> `OriginalStore` -> real
structured text extraction -> `Registry` -> deterministic chunk-counter
fixture chunks -> `ParentRequestBuilder` -> pinned gateway envelope on
owned 127.0.0.1 loopback HTTP, synthetic canary key only):

- the two-target loopback witness (preserved prefix bytes, one request
  per valid target, observed usage surfaced unchanged, no prior
  generated output in any envelope, and — 010-b — the supplied view
  asserted to be the complete verified selection including every
  target fragment);
- scope denial with zero requests (all-labels grant gap and explicit
  restrictions);
- structural budget denial with zero requests, plus the 010-b exact
  parent-byte boundary (at-cap view builds with the stable
  serialization and exact byte count; one byte over is refused with
  zero dispatch) and the bounded-materialization witness (a ~4.1 MB
  synthetic parent refused at a 1000-byte cap materializes at most the
  cap plus one individually bounded original block and its marker);
- the 010-b incomplete contiguous parent refusal over the
  independently observed owned three-block source shape, all with zero
  dispatch: a subset omitting a target original, the observed finding
  shape (one of three blocks, target fragments absent), a subset
  containing the target but omitting another original block, and a
  same-revision other-extraction block swapped into the view;
- the identity-binding and builder-boundary cases.

The received 010-g base links the witnessed integration files for the
sibling slices, all under `tests/integration/`:
`test_contextualization_section_request.py`,
`test_contextualization_section_job_plan.py`,
`test_contextualization_section_owned_worker.py`,
`test_contextualization_section_navigation.py`,
`test_contextualization_section_selection.py`,
`test_contextualization_bundle_inputs.py`,
`test_contextualization_owned_dispatch.py`,
`test_contextualization_owned_reuse.py` and
`test_contextualization_owned_resume.py`. The two command components
are cited at their exact source commits above, and the reviewed
operator command's owned CLI witness
(`tests/integration/test_contextualize_cli.py`) is cited at its exact
source commit in the operator section. All evidence is
synthetic and offline: no external network, product services, real
keys, GPU or model downloads.

## Installed measurements still needed

The installed token accounting (installed profile, serving
GGUF/template, actual rendered prompt/output/vision counts against
the qualified soft parent-text budgets), the prompt-cache cold/warm
identical-prefix proof at the 8k, 32k, 80k and near-budget parent
sizes with actually evaluated prompt tokens and prefill time, and the
manual review of random samples and high-risk contexts
(ARCHITECTURE 10.3/10.4) remain separate qualification gates. This
document changes no product code or workflow.
