# Local source import and verified original read

The installed `raggedized source` command delegates to
`python -m slaif_raggedized_helper.source_cli`. Use either form with
`prepare`, `import`, `inspect` or `rule` and the same flags and exit codes.
`import --root ROOT --store STORE --manifest MANIFEST` imports a bounded
manifest from the explicitly approved local root into a private store.
`inspect --store STORE --revision sha256:...` verifies a revision and
prints its source metadata as JSON. Use `--help` for the flags.
These local tools do not authenticate the operator or authorize source
serving. They treat display URIs as metadata and keep original bytes out
of output.

## Prepare an approved source manifest

`raggedized source prepare --root ROOT --input FILE` measures the byte size
and SHA-256 of the named files under the explicitly approved root. The
equivalent module invocation is
`python -m slaif_raggedized_helper.source_cli prepare --root ROOT --input FILE`.

Supply an approved UTF-8 JSON manifest with `schema_version` set to `1`
and a `sources` array. Use the same metadata as for import, with both
`size` and `sha256` absent from every entry. Include explicit
`access_labels` and `processing_approved` set to `true`, and declare
redistribution rights independently. Empty access labels mean public.
The operator approves each original and supplies its metadata and rights.
Preparation checks the full manifest, root-relative paths, metadata and
approvals before opening any original. It reads only the named regular files
without following symlinks or discovering other files. The existing limits
are 256,000 bytes for the manifest, 1–128 entries and 64 MiB per original.

Exit 0 prints one compact UTF-8 import manifest with measured `size` and
lowercase `sha256`, no status envelope and no original content. Entry order
and supplied metadata are preserved, with access labels sorted under the
existing rules. Input or original-read failures exit 1 with the existing
input-free JSON on stderr, `stage` set to `prepare` and no success output.
A redirected output file can exist after failure, so check the exit code
before review or import.

The example uses a new private scratch directory and synthetic text. Run it
with the installed CLI in a private terminal. Review the measured manifest
before typing `yes` to import it.

```sh
(
  set -eu
  umask 077
  scratch=$(mktemp -d)
  mkdir "$scratch/originals"
  printf '%s\n' 'Synthetic flow record' > "$scratch/originals/flow.txt"
  cat > "$scratch/approved.json" <<'JSON'
{
  "schema_version": 1,
  "sources": [{
    "logical_id": "synthetic-flow",
    "relative_path": "flow.txt",
    "display_uri": "synthetic-flow.txt",
    "corpus": "scratch",
    "access_labels": ["staff"],
    "processing_approved": true,
    "redistribution_rights": "allowed",
    "media_type": "text/plain"
  }]
}
JSON
  raggedized source prepare --root "$scratch/originals" \
    --input "$scratch/approved.json" > "$scratch/measured.json"
  cat "$scratch/measured.json"
  printf 'Type yes to import this reviewed manifest into the scratch store. '
  if IFS= read -r decision && [ "$decision" = yes ]
  then
    raggedized source import --root "$scratch/originals" \
      --store "$scratch/store" --manifest "$scratch/measured.json"
  fi
)
```

Preparation is read-only. It creates no store and performs no network,
extraction or model work. Import rereads the originals and checks their
size and digest, so a change to the bytes after preparation causes refusal.
If the file changed intentionally, review it again before preparing a new
manifest. Keep the approved and measured manifests, paths and CLI output
private. Use the [source admission limits](source-admission-api.md) when
selecting the original root and store.

## Import and inspect originals

The manifest is read from a regular file descriptor with final symlinks refused, nonblocking open, a 256,000 byte cap, and before/after identity, size, mode and change-time checks. Input must be UTF-8 JSON with no duplicate keys, nonfinite constants, invalid Unicode, unknown schema fields or coercion; version 1 admits up to 128 sources. Every source must supply processing approval, rights, corpus and explicit ACL labels (empty means public). The CLI validates the entire manifest and approvals, approved root and store before starting source admission. Operator-supplied approval is metadata, not authentication or legal verification.

Success exits 0 and prints `status: complete` with ordered `revisions` on import or `revision` metadata on inspect. Failures exit 1 and print input-free JSON to stderr with `stage`, `completed_revisions` and `current_document`. On an import failure, completed IDs identify the records confirmed by earlier admissions in this invocation; `current_document: unknown` means the failing document may have left a blob or even a complete revision before the error. Import is per-document, not a batch transaction. Correct the problem and retry: existing objects are reused only after validation. Do not infer that an empty completed list means no object was published. Interruptions and output stream failures can prevent a complete status report; inspect the private store before deciding what to retry. Inspect may create a missing empty store and then fail to find the revision.

`OriginalStore.read_original(revision_id) -> bytes` verifies the revision record, metadata fingerprint and blob binding, then reads a bounded regular blob through the store's no-follow descriptor and validates the returned bytes against the revision's exact size and SHA-256. File metadata is checked before and after each descriptor read, ignoring atime. `inspect` uses the same verification. The returned original is internal data; it is not an ACL check, authentication, revocation, extraction or serving API. Opened stores must be closed with `close()`.

The store requires a private operator-controlled POSIX directory and a local filesystem supporting hard-link atomic publication and directory fsync; it assumes the store and its parent are protected against untrusted local mutation. Source traversal does not follow symlinks and validates descriptor changes and directory bindings. Atomicity is per immutable blob/revision, not across the manifest. Identical blobs can be shared while source revisions retain their independent metadata, rights and ACLs. Source contents, private paths and raw exceptions are omitted from routine CLI errors; explicit inspect output can contain sensitive operator metadata and should be protected accordingly. No network, models, corpus extraction, snapshot or live qualification is provided.

## Read a document rule

`raggedized source rule --store ABSOLUTE --revision sha256:...` uses the
existing-only store reader and a single cooperative monotonic cutoff of
30 seconds. It verifies the original, computes the canonical scope and closes
the private store before success. It creates no store or policy files.

Exit 0 prints one JSON object with `status` set to `complete` and exactly three
other fields. Use `document_id` as the logical document ID and the pair of
`revision_id` and `scope_digest` in the document rule. The revision retains
its `sha256:` prefix. The digest is the bare canonical
`embedding-source-scope-v1` fingerprint of the verified scope. A file checksum
identifies original file bytes, while this digest binds the revision and its
scope metadata. Protect the JSON as private operator metadata. Reading a rule
confers no authority.

The missing-store, changed-original, invalid-input, deadline and close-failure
cases exit 1 with the input-free failure document on stderr and no rule on
stdout. Interruptions propagate. See the [operator access guide](../operator-access.md)
for how the values enter a policy.
