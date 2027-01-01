# Native ingestion store adapter

## Publish and load

`ingestion_store.publish(originals, derived, metadata, members)` verifies
the complete bundle against the original and publishes canonical bytes. It
returns a bare lowercase SHA-256 container ID. `ingestion_store.load(originals,
derived, container_id)` verifies storage integrity and revalidates the complete bundle
against the current original on every call. It returns an immutable
`ingestion_bundle.Validated`. Both calls require the exact trusted store objects,
which the caller owns and closes. The [bundle validator](ingestion-bundle-api.md)
and derived store set the component limits.

Both calls refuse with an input-free `IngestionStoreError`. Their additional
60-second deadline is cooperative and is checked between phases and at return.
It cannot interrupt blocked filesystem operations or guarantee memory use. A
failure after publication can leave a complete visible container. Retrying
unchanged canonical inputs converges while the original remains valid. The
adapter performs no deletion or rollback and follows the stores' existing
cleanup and concurrency rules.

This private API assumes a trusted producer, private stores and a pinned
container ID. Mechanical validation establishes neither producer authenticity
nor serving authorization. Loading parses the manifest and re-extracts
structured text. It performs no PDF parsing, inference, tokenization,
subprocess work or network I/O.

## Verified partition reads

The [verified partition reader](../../src/slaif_raggedized_helper/enriched_snapshot_partitions.py)
may reuse a parsed structured-text bundle for immediately adjacent rows in one
call. It holds a single entry with up to 512 blocks and 128 chunks. The exact
manifest, member payloads and original bytes together may occupy at most
512 KiB. The first row validates normally. The reader also validates normally
after a different bundle, a non-adjacent repeat, or a failed comparison on an
otherwise successful reread. PDF bundles and inputs beyond the reuse caps take
the full validation path.

Every row freshly verifies the container. A repeat must match the same store
objects and container ID, the full manifest bytes and every ordered member
name and payload. The reader then verifies the current revision, compares all
original bytes and recomputes the source scope. This reread and copy use a
five-second cooperative bound capped by the remaining ingestion load deadline.
A read failure or expiry refuses the row. The reader takes a deep copy when
saving the parse and gives each hit a separate deep copy. The slot is replaced
or discarded as rows change and cleared on exit, including failure or
interruption. It never survives into another call.

Each row binds its own target and source scope, rechecks current authorization
and policy, and verifies its plan, existing COMPLETE job, accepted member and
batch vector position. A parsed bundle supplies no grant or model output as
authority. The partition keeps its existing bounds and refuses the complete
result if a later row fails.

## Operator commands and proof

The installed `raggedized chunk` command prepares and publishes a bundle.
`raggedized chunk inspect` performs a fresh verified load against the retained
original. See the [ingestion guide](../ingestion.md) for the operator profile
and command setup.

The partition journey uses synthetic retained jobs to check fresh per-row
verification and a late policy refusal. That evidence is separate from the
installed command journey and PDF integration tests. Current CI and objective
019, model and domain qualification, license and independent audits, and the
full visual MVP remain separate work. The adapter does not establish deployment
readiness.
