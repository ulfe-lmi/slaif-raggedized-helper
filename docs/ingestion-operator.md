# Private native ingestion operator (candidate)

The installed `raggedized chunk` command accepts private original and derived store paths,
revision, adapter (`structured_text` or `pdf_extraction`), explicit profile, and optional query.
`structured_text` accepts plain text and Markdown.
For example, with an already admitted revision and a private derived directory:

```sh
raggedized chunk --original-store /private/original --derived-store /private/derived \
  --revision sha256:REVISION --adapter structured_text --profile /private/profile.json
raggedized chunk inspect --original-store /private/original --derived-store /private/derived \
  --bundle BUNDLE_ID
```

Replace the placeholders with the actual revision and bundle IDs. Profile syntax and limits are
in [ingestion-profile-api.md](parallel/ingestion-profile-api.md). The runtime must be a standalone
CPython installation, and its separately supplied native package directory must contain the pinned
backend; PDF extraction also requires its explicitly configured isolated runtime and PDF backend.
Declarations are not evidence that artifacts or dependencies exist or that their hashes match.

At chunk time, `--query` supplies an optional probe for reranker pair
token counts. The chunk policy identity includes a digest of the exact
probe input. A later search takes its own query. For document groups
that will share one enriched snapshot, use compatible chunking policies
and tokenizer definitions with identical probe bytes. Omit `--query`
consistently for the shared empty default, or use the same reviewed
probe throughout.

If a bundle used a mismatched probe or policy, rebuild it from the
approved original with the common settings. Regenerate its dependent
annotation and embedding artifacts for the new bundle and chunk IDs
before [publishing the corpus](parallel/document-preparation.md#3-produce-and-publish-an-enriched-candidate).
Keep the existing immutable evidence intact.

The operator reports bounded JSON without source text or query. `inspect` verifies a published
bundle against the retained original and does not load a profile or run tokenizers or PDF parsing.
An empty native result returns status `no_native_chunks`, a `source_status` explaining whether
text was complete or visual work is needed, no bundle ID, and exit 1. PDF native output may be
partial; `partial_visual_needed` is not a completeness claim. Invalid input or ingestion failure
returns a fixed error. A reported `published_bundle_id` means publication occurred before a later
verification, deadline, or cleanup failure; the caller can inspect that ID. If publication fails
without a known ID, its commit state is unknown. No rollback is implied. Canonical retries can
converge to the same ID when the same verified inputs remain available.

The overall 180-second budget is cooperative and cannot interrupt a blocked filesystem or stdout
operation. Interruptions propagate and owned resources are cleaned up where possible. Use private,
trusted stores and profiles; this tool does not establish producer authenticity, authorization,
model equivalence, or license clearance. Processing approval in admission metadata does not establish current serving authorization.
The installed route has focused owned-fixture proofs for structured text, PDF and integrity
refusals. Target hardware, model and 019 qualification, licenses, ICA, full visual coverage and
current authorization remain open; this is not a release or deployment claim.

The JSON overview contains revision and bundle IDs, adapter, status, coverage kind and counts
of blocks, chunks, neighbors and receipts. Successful preparation and inspection exit 0; an empty
native result or typed ingestion failure exits 1, and invalid input exits 2. For native publication
the two artifacts supply three roles: BGE body and representation, plus reranker pair. The profile
example in the linked reference lists every required policy field. Admission of the source revision
precedes these commands; paths and backend artifacts must be provisioned privately by the operator.
A coherently re-published container bound to another revision is refused by semantic validation,
which tests more than a changed manifest hash alone.

For an approved original that needs fewer source entries per annotation target, add
`"max_source_fragments": 16` to the complete policy object in the
[profile example](parallel/ingestion-profile-api.md). Run preparation with that profile and
inspect the new bundle before rebuilding its dependent evidence. Original bytes and earlier
bundles stay available under their existing identities and access checks. The cap can create
more chunks, and annotation and complete ranked evidence still have their own limits.

## List chunk targets in a verified bundle

Use a build with `raggedized chunk targets`. Set `ORIGINAL_STORE` and
`DERIVED_STORE` to the absolute paths of the existing private stores and
`BUNDLE_ID` to the bare lowercase 64-digit hexadecimal bundle ID reported
by preparation or inspection.

```sh
raggedized chunk targets --original-store "$ORIGINAL_STORE" \
  --derived-store "$DERIVED_STORE" --bundle "$BUNDLE_ID" --offset 0 --limit 16
```

Each call verifies the selected bundle against its retained original.
Exit 0 prints one JSON object with `bundle_id`, `revision_id`, `adapter`,
`status`, `total`, `offset`, `chunk_ids` and `next_offset`.
The adapter and status come from the verified bundle. IDs are unique and
listed in stored order. A bundle ID identifies the container. A chunk ID
identifies one chunk inside it and retains its `sha256:` prefix.

Offsets are zero-based and default to `0`. The limit defaults to `128`
and accepts `1` through `128`. Use canonical decimal integers without
signs or leading zeros. An out-of-range offset is refused. Offset `0`
is valid for an empty bundle and returns an empty list. When
`next_offset` is non-null, set `NEXT_OFFSET` to that value and continue
with the same bundle. A null value marks the end.

```sh
raggedized chunk targets --original-store "$ORIGINAL_STORE" \
  --derived-store "$DERIVED_STORE" --bundle "$BUNDLE_ID" \
  --offset "$NEXT_OFFSET" --limit 16
```

Invalid input exits 2 with `invalid_input`. Store or verification failure
exits 1 with `ingestion_failed`. Failures omit caller content. Keep store
paths, IDs and the output private. Listing performs no indexing, policy
evaluation or model work and grants no serving access. A partial PDF
can have verified chunk IDs without qualifying for native serving. See
[select a chunk for a private job](parallel/document-preparation.md#select-a-chunk-for-a-private-job)
for the approval and native PDF pin requirements.

## Verify a native PDF bundle

Use a build with `raggedized chunk verify-pdf`. Keep the absolute
`ORIGINAL_STORE` and `DERIVED_STORE` paths and the exact `BUNDLE_ID` from
[chunk target selection](#list-chunk-targets-in-a-verified-bundle). Set
`PROFILE` to the absolute path of the same reviewed ingestion profile used
to prepare the PDF bundle. It must include a non-null `pdf_runtime`.
Verification uses the same default `PdfPolicy` as PDF chunk preparation.

```sh
raggedized chunk verify-pdf --original-store "$ORIGINAL_STORE" \
  --derived-store "$DERIVED_STORE" --bundle "$BUNDLE_ID" --profile "$PROFILE"
```

The comparison re-extracts native text from the verified retained original
and checks it against the specific stored bundle. It requires native text on
every page and agreement with the stored text, page references, positions,
order and uncertainty. Agreement preserves reading-order uncertainty.
Partial or image-only PDFs do not pass this native comparison. This command
does not perform OCR or process scans.

Exit 0 prints one JSON object with exactly `bundle_id` and
`native_page_sha256`, both bare lowercase SHA-256 digests. The pin binds
the specific bundle to its retained original, revision and extraction.
Keep it with the independently approved bundle and target in protected
operator records. It establishes native agreement only. A downstream job
still needs a nonblank source title and version, current grants and
restrictions, and independent approval. See
[select a chunk for a private job](parallel/document-preparation.md#select-a-chunk-for-a-private-job).

Invalid flags, paths, bundle digests or profiles, including a missing
`pdf_runtime`, exit 2 with `invalid_input`. Store open, verification,
comparison, release and deadline failures exit 1 with `ingestion_failed`.
Errors omit caller content and paths. Keep the output private.
Verification does not index documents, evaluate policy, or dispatch a model.
