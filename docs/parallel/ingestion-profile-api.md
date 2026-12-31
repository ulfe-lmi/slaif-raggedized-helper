# Operator ingestion profile

`parse_profile(bytes)` and `load_profile(operator_path)` return a frozen `Profile` or raise the
fixed input-free `ProfileError`. The path is explicitly selected by an operator, never by a
source document. Loading admits one non-symlink regular file through a nonblocking descriptor,
checks its identity and timestamps before and after reading, and closes it. Parsing performs no
filesystem access. Both operations have a cooperative five-second deadline; a blocked filesystem
call cannot be forcibly interrupted by this deadline.

The exact JSON object has `schema_version` (integer 1), `native_runtime` (exact keys `root`,
`packages`, `python`), `bge`, `reranker`, `pdf_runtime`, and `chunk_policy`. Runtime python is
`python3.12` or `python3.14`. Each tokenizer record has exactly `artifact`, `sha256` (64 lowercase
hex characters), `backend_version` (`0.21.4`), `model_revision`, and `preprocessing` (each 1–256
valid Unicode characters). Paths are absolute, 1–4096 valid Unicode characters, without NUL.
`pdf_runtime` is null or an object with exactly `runtime_dir` and `packages_dir` paths.
`chunk_policy` must explicitly contain every field of `chunking.Policy`. The only optional
key is `max_source_fragments`, a JSON integer from 1 through 16. With the key present,
the parser returns a frozen `chunking.FragmentPolicy` for that mapping. With the key absent,
it returns the existing `Policy`. No defaults are inserted. JSON is UTF-8, at most 65536 bytes,
without duplicate keys or nonfinite numbers, at most depth 16 and 10000 nodes.

The BGE record creates separate fixed `bge_body` and `bge_representation` definitions; the
reranker record creates `reranker_pair`. Preparation and native production revalidate the
exact policy type and fields as typed snapshots. Native production and bundle reopening bind the
same verified policy values into the policy identity. The Python object can be a fresh instance.
Paths and declarations do not establish artifact
existence, hashes, backend or model equivalence, preprocessing, serving, or licensing. Actual
hash and count validation remains a later producer step. Target hardware, 019, model and domain qualification, license, ICA, current serving authorization,
and full visual MVP remain open.

A toy example can be constructed by supplying arbitrary owned absolute paths and explicitly
serializing every field from `dataclasses.asdict(chunking.Policy())`; those toy paths are not
configured runtime or model recommendations.

The following toy declaration illustrates the profile shape.

```json
{
  "schema_version": 1,
  "native_runtime": {"root": "/toy/runtime", "packages": "/toy/packages", "python": "python3.12"},
  "bge": {"artifact": "/toy/bge", "sha256": "0000000000000000000000000000000000000000000000000000000000000000", "backend_version": "0.21.4", "model_revision": "toy", "preprocessing": "toy"},
  "reranker": {"artifact": "/toy/reranker", "sha256": "0000000000000000000000000000000000000000000000000000000000000000", "backend_version": "0.21.4", "model_revision": "toy", "preprocessing": "toy"},
  "pdf_runtime": null,
  "chunk_policy": {"target": 512, "soft_max": 768, "representation_max": 1024, "pair_max": 1280, "query_reserve": 64, "max_blocks": 4096, "max_chars": 1000000, "max_chunks": 4096, "max_calls": 20000, "max_work_chars": 20000000, "deadline_ms": 15000}
}
```

To opt in with a complete schema-1 profile, add `"max_source_fragments": 16` inside the existing
`chunk_policy` object and keep every other policy field. Use the approved original revision and
run [private chunk preparation](../ingestion-operator.md) deliberately with the updated profile.
Inspect the new bundle, then review and rebuild any dependent annotation plans, embeddings and
snapshots for that bundle before selecting it. The opt-in changes policy and chunk identities
even when the split is unchanged. Earlier profiles and bundles keep their existing identities and
reopen under their recorded policy.

All bundles participating in one enriched snapshot must share the same chunk policy identity.
Match whether the option is present, its value when enabled, and the exact query probe bytes
along with the other inputs to that identity. Combining older bundles with opted-in bundles in
one snapshot can require preparing the other bundles again under the same policy.

The cap counts each original source entry, including blank runs and repeated headers or overlap.
Synthetic separators do not count. An ordinary 18-entry input can produce chunks of 16 and 2 when
safe boundaries and the other budgets allow it. Indivisible units still require all applicable
limits to fit. See [structural chunking](structural-chunking-api.md#source-fragment-cap).
