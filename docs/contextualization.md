# Contextualization — whole-parent request construction (010 slice)

This document describes the ACTUAL behavior of
`src/slaif_raggedized_helper/context_generation.py` as implemented and
tested in objectives 010-a/010-b (branch `oap/010-contextualization-jobs`):
bounded whole-parent contextualization request construction with the
complete approved extraction required at the whole-parent entry (010-b
correction of the 010-a contiguous-window admission gap). It is a contract
excerpt, not the full architecture (A05–A12, V2-02/V2-04). The 010 scope so
far addresses whole-parent request construction only; the result-validation
and job-recovery lanes own the sibling 010 scope, and later 010 suffixes
cover section-plus-references, installed profile qualification and measured
cache use. Nothing in this file claims those gates.

## Source and scope preconditions

A whole-parent annotation request is built for ONE target chunk over ONE
stable parent view:

- **Structurally validated original.** The parent view is the ordered
  original block records of one exact revision + extraction, as produced by
  the real structured text extraction adapter (bounded, literal,
  code-point-accurate). At the whole-parent entry (010-b) the builder
  requires the COMPLETE approved extraction: before any usable parent input
  is constructed it compares the supplied ordered view against the complete
  verified registry selection for the target's exact revision + extraction,
  reusing the registry's exact revision/extraction identity semantics. The
  view must be that complete selection — every verified block of that exact
  revision + extraction, each record registry-identical, in registry order.
  A contiguous subset is refused with a fixed input-free error, including a
  subset that omits a target original and one that contains the target but
  omits another original block. Because the bound target's fragments are
  verified against the same exact revision/extraction blocks, the complete
  view includes every target fragment. Same-revision blocks from other
  extractions are not part of the selection and remain ineligible.
- **Bound target.** The target chunk must bind through
  `Registry.bind_chunk` (exact revision/extraction dependency, exact
  original spans, reconstructed text and content digest, canonical chunk
  ID). A chunk that does not bind is refused with a fixed input-free error.
- **All-labels scope gate.** The scope returned by `bind_chunk` is the
  all-labels scope of the chunk's revision. The caller's `Grants` (and
  optional `Restrictions`) are explicit builder arguments and are checked
  with the existing `reader_allows` all-labels scope check BEFORE any
  generation input is serialized. Scope rejection raises a fixed
  `ContextualizationError` and produces no usable request and no gateway
  call; restrictions narrow only and can never widen.
- **No generated source.** The target serialization is built only from the
  bound chunk's original source fragments (block, half-open code-point
  span, copied text) and separators, plus the chunk text. No previously
  generated output, annotation or derived record is ever a source of a
  contextualization request.

## Request shape

The nominal annotation `GeneratorRequest` carries:

- one trusted instruction (the versioned annotation template; trusted
  operator configuration, never derived from source or query content);
- exactly two ordered semantic items:
  1. the deterministic complete approved parent serialization
     (`slaif-parent-v1`: revision/extraction header then each ordered block
     record under a bounded marker line) — the stable prefix;
  2. the target serialization (`slaif-target-v1`: chunk ID, revision,
     extraction, policy, then each original source fragment with
     block/span, then the chunk text) — the varying suffix.

  The existing gateway item ordering preserves that separation in the wire
  envelope (one `input_text` part per item, in order); the owned loopback
  witness asserts the preserved prefix bytes and the distinct suffixes on
  recorded bodies.
- the explicit model/adapter identity (which must declare `JSON_MODE`),
  `response_format: json_object`, an explicit finite deadline
  (`deadline_seconds`, structural bound 3600 s), and the capped requested
  output (`max_output_tokens`, ceiling 160 per A12's ~160 annotation cap).

## Identity and fingerprints

- **Parent fingerprint** (`parent_fingerprint`, versioned canonical
  `fingerprint()` digest): bound to the exact revision + extraction and the
  ordered block records (block ID, order, kind, anchor, text SHA-256).
  Stable across targets; a changed original view (content, order, block
  set, revision or extraction) invalidates it.
- **Generation fingerprint** (`generation_fingerprint`): binds the parent
  fingerprint, the target chunk identity (chunk ID + text digest) and the
  explicit generation dependencies — model name/adapter/revision,
  annotation template ID + instruction digest, and sampling
  (temperature, top_p, max_output_tokens). A changed generation dependency
  invalidates the generation identity without touching the parent digest.
- The `GeneratorRequest.request_id` is derived deterministically from the
  generation fingerprint (stable per target and dependency set).

## Established structural budget

- The first budget is **inspectable UTF-8 bytes**, not tokens: the parent
  serialization is checked as the EXACT UTF-8 byte count of the complete
  approved serialization against `max_parent_bytes` (default 65,536 bytes;
  any configured value is bounded by the existing schema per-item limit
  `MAX_INPUT_CHARS`, and UTF-8 bytes are never fewer than code points, so
  the `TextItem` character bound holds). The serialization is built
  incrementally so that materialization work and memory are bounded to the
  configured cap plus one individually bounded original block and its
  marker: a byte over the cap is refused with the fixed error and zero
  gateway calls, and the exact authorized successful view keeps the stable
  serialization unchanged (verified at the exact parent-byte boundary:
  at-cap builds, one byte over is refused). The target serialization is
  checked against the same schema limit.
- The requested output is capped at `ANNOTATION_OUTPUT_CAP_TOKENS` (160);
  this is a capped REQUEST, never a measured token count.
- Byte budgets and the deterministic chunk-counter fixture counts
  (`SUPPLIED_UNVERIFIED` provenance) stay in their actual categories: they
  are NOT installed tokenizer observations, and no profile or rendered
  token observation is claimed by this slice.

## Verification

`tests/integration/test_parent_request_seam_composition.py` runs ONE owned
combined seam (owned manifest -> `OriginalStore` -> real structured text
extraction -> `Registry` -> deterministic chunk-counter fixture chunks ->
`ParentRequestBuilder` -> pinned gateway envelope on owned 127.0.0.1
loopback HTTP, synthetic canary key only):

- the two-target loopback witness (preserved prefix bytes, one request per
  valid target, observed usage surfaced unchanged, no prior generated
  output in any envelope, and — 010-b — the supplied view asserted to be
  the complete verified selection including every target fragment);
- scope denial with zero requests (all-labels grant gap and explicit
  restrictions);
- structural budget denial with zero requests, plus the 010-b exact
  parent-byte boundary (at-cap view builds with the stable serialization
  and exact byte count; one byte over is refused with zero dispatch) and
  the bounded-materialization witness (a ~4.1 MB synthetic parent refused
  at a 1000-byte cap materializes at most the cap plus one individually
  bounded original block and its marker);
- the 010-b incomplete contiguous parent refusal over the independently
  observed owned three-block source shape, all with zero dispatch: a
  subset omitting a target original, the observed finding shape (one of
  three blocks, target fragments absent), a subset containing the target
  but omitting another original block, and a same-revision other-extraction
  block swapped into the view;
- the identity-binding and builder-boundary cases.

All synthetic and offline: no external network, product services, real
keys, GPU or model downloads.

## Gates outside this slice (separate evidence, NOT RUN here)

- **section_plus_references.** An oversized parent must be contextualized
  as a coherent section with original references (mode
  `section_plus_references`), never as an invented whole-document claim.
  This slice constructs whole-parent requests only; the section-plus-
  references mode is a later 010 scope.
- **Installed token accounting.** Measured token observations (installed
  profile, serving GGUF/template, actual rendered prompt/output/vision
  counts) are a separate qualification gate; this slice budgets inspectable
  UTF-8 bytes and keeps supplied counts SUPPLIED_UNVERIFIED.
- **Validation/reuse.** Annotation result validation (schema/length/
  support/ACL/version/identifiers/numbers/negation), rejected-annotation
  handling and job-keyed reuse/resume (parent revision, span, policies,
  model/template/sampling identity) are owned by the sibling 010
  result-validation and job-recovery lanes.
- **Cache measurement.** Prompt-cache efficiency (evaluated prefill
  tokens/time at measured sizes; a reported zero is not proof) requires the
  measured-cache-use 010 scope; no cache behavior is claimed here.
