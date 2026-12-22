"""Construct bounded row-map DATA from selected, freshly validated stored batches.

The public raw entry (``build``) and the private enriched entry
(``_build_enriched``) share the bounded declaration and group admission,
the actual original-bundle and stored-batch opening, the exact dependency
and scope correspondence, the per-record selection and the canonical row
numbering.  Variant selection is fixed by the entry: the raw entry keeps
the raw declaration kind, the raw representation policy, the raw wire
kind, its exact bytes and its existing final raw source-group
revalidation, while the private enriched entry uses the fixed enriched
representation policy and the existing private enriched wire kind,
attributing each stored record to the pair whose original bundle owns
its chunk and retaining every selected whole-batch position exactly
once.  The enriched result is bounded candidate metadata only: no
trusted render, accepted response or vector data is accepted from a
caller as proof, the first accepting consumer still freshly verifies the
actual durable original, annotation and batch evidence and both
projections through the owner and projection stages, and nothing here
is snapshot or query authority.
"""

from dataclasses import asdict, dataclass
import hashlib
import json
import re
import time

from . import (
    derived_store,
    embedding_batch_store,
    enriched_embedding_batch_plan,
    ingestion_store,
    raw_snapshot_rows,
)
from . import raw_snapshot_source_rows, retrieval_representation, schema
from .source_admission import OriginalStore


class BuildError(ValueError):
    """Content-free construction refusal."""


@dataclass(frozen=True, slots=True)
class BuiltRowMap:
    map_bytes: bytes
    map_sha256: str
    row_count: int
    group_count: int
    execution_origin: str = "SUPPLIED_UNVERIFIED"
    qualification: str = "NOT_QUALIFIED"


_RAW_DECLARATION_KIND = "slaif-raw-row-map-build-declaration-v1"
_ENRICHED_DECLARATION_KIND = "slaif-enriched-row-map-build-declaration-v1"
_MAX_ROWS = 4096


def _check(value):
    if not value:
        raise ValueError


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        _check(key not in result)
        result[key] = value
    return result


def _reject(_value):
    raise ValueError


def _wire(value):
    return json.dumps(
        value, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False
    ).encode("ascii")


def _hash(value):
    return hashlib.sha256(value).hexdigest()


def build(originals, derived, declaration_bytes, groups, *, deadline_ms=30000):
    """Build DATA for explicit whole batches; does not establish rights or qualification."""
    start = time.monotonic()
    try:
        return _build(originals, derived, declaration_bytes, groups, deadline_ms, start)
    except Exception:
        raise BuildError("row map build refused") from None


def _build_enriched(originals, derived, declaration_bytes, groups, *, deadline_ms=30000):
    """Private fixed enriched row-map construction for explicit whole batches.

    The bounded declaration and group admission, the actual
    original-bundle and stored-batch opening, the exact dependency and
    scope correspondence and the canonical row numbering are shared with
    the public raw entry.  The fixed enriched representation policy and
    the existing private enriched wire kind select the variant; each
    selected record binds the actual stored representation, rendered and
    count receipt identities, the metadata digests and its positional
    index from the stored batch.  The result is bounded candidate
    metadata only: no trusted render, accepted response or vector data
    is accepted from a caller as proof, the first accepting consumer
    still freshly verifies the actual durable original, annotation and
    batch evidence and both projections through the owner and projection
    stages, and nothing here is snapshot or query authority.
    """
    start = time.monotonic()
    try:
        return _build_variant(
            originals, derived, declaration_bytes, groups, deadline_ms, start, enriched=True
        )
    except Exception:
        raise BuildError("enriched row map build refused") from None


def _build(originals, derived, declaration_bytes, groups, deadline_ms, start):
    return _build_variant(
        originals, derived, declaration_bytes, groups, deadline_ms, start, enriched=False
    )


def _admit_groups(groups):
    captured = []
    for pair in groups:
        _check(type(pair) is tuple and len(pair) == 2)
        _check(all(type(x) is str and re.fullmatch(r"[0-9a-f]{64}", x) for x in pair))
        captured.append((pair[0], pair[1]))
    captured = tuple(captured)
    _check(tuple(sorted(captured)) == captured and len(set(captured)) == len(captured))
    return captured


def _admit_declaration(declaration_bytes, enriched):
    headers = raw_snapshot_rows._HEADER
    if enriched:
        kind = _ENRICHED_DECLARATION_KIND
        map_kind = raw_snapshot_rows._ENRICHED_KIND
        parse_map = raw_snapshot_rows._parse_enriched
        policy_hash = enriched_embedding_batch_plan._enriched_policy_fingerprint(
            retrieval_representation.EnrichedPolicy(),
            retrieval_representation.BatchPolicy(),
        )
    else:
        kind = _RAW_DECLARATION_KIND
        map_kind = raw_snapshot_rows._RAW_KIND
        parse_map = raw_snapshot_rows.parse
        policy_hash = schema.fingerprint(
            dict(
                kind="embedding-representation-policy-v1",
                policy=asdict(retrieval_representation.Policy()),
                batch_policy=asdict(retrieval_representation.BatchPolicy()),
            )
        )[7:]
    declaration = json.loads(
        declaration_bytes.decode("ascii"),
        object_pairs_hook=_pairs,
        parse_float=_reject,
        parse_constant=_reject,
    )
    _check(type(declaration) is dict and set(declaration) == set(headers) | {"schema", "kind"})
    _check(type(declaration["schema"]) is int and declaration["schema"] == 1)
    _check(declaration["kind"] == kind)
    _check(_wire(declaration) == declaration_bytes)
    _check(declaration["representation_policy_fingerprint"] == policy_hash)
    obj = {key: declaration[key] for key in headers}
    obj.update(schema=1, kind=map_kind, rows=[])
    parse_map(_wire(obj))
    return obj, policy_hash


def _open_group(originals, derived, bundle_id, batch_id, obj, policy_hash, check_time):
    bundle = ingestion_store.load(originals, derived, bundle_id)
    check_time()
    snapshot = derived.load(batch_id)
    check_time()
    manifest = derived_store._parse(snapshot.manifest)
    metadata = derived_store._encode(manifest["metadata"])
    batch = embedding_batch_store.load(derived, batch_id, metadata)
    check_time()
    batch_obj = embedding_batch_store._metadata(metadata)
    deps = batch_obj["dependencies"]
    _check(
        deps["space_id"] == obj["space_id"]
        and "sha256:" + deps["definition_fingerprint"] == obj["definition_fingerprint"]
        and deps["representation_policy_fingerprint"] == policy_hash
        and deps["normalization_policy_id"] == obj["normalization_policy_id"]
    )
    bundle_obj = json.loads(bundle.metadata_json)
    definitions = [
        d for d in bundle_obj["chunking"]["definitions"] if d["role"] == "bge_representation"
    ]
    _check(len(definitions) == 1 and definitions[0]["artifact_sha256"] == deps["tokenizer_sha256"])
    scope = bundle.scope.model_dump(mode="json")
    partition = schema.fingerprint(
        dict(schema=1, corpus=scope["corpus"], version=scope["version"], labels=scope["labels"])
    )
    scope_hash = schema.fingerprint(dict(kind="embedding-source-scope-v1", scope=scope))[7:]
    chunks = {c.chunk_id: c for c in bundle.chunks}
    _check(len(chunks) == len(bundle.chunks))
    return dict(
        bundle=bundle,
        batch=batch,
        batch_obj=batch_obj,
        snapshot=snapshot,
        metadata=metadata,
        deps=deps,
        partition=partition,
        scope_hash=scope_hash,
        chunks=chunks,
        records=batch_obj["rows"],
        bundle_hash=_hash(bundle.metadata_json),
        batch_hash=_hash(metadata),
    )


def _check_record(chunk, record, bundle, obj, scope_hash):
    _check(
        chunk.revision_id == record["revision_id"] == bundle.revision.revision_id
        and chunk.extraction_id == record["extraction_id"] == bundle.dependency.extraction_id
        and chunk.policy_id == "sha256:" + obj["chunk_policy_fingerprint"]
        and record["source_scope_sha256"] == scope_hash
    )


def _row(record, index, partition, bundle_id, bundle_hash, batch_id, batch_hash, deps):
    return dict(
        record,
        partition_id=partition,
        bundle_container_id=bundle_id,
        bundle_metadata_sha256=bundle_hash,
        batch_container_id=batch_id,
        batch_metadata_sha256=batch_hash,
        batch_row=index,
        execution_fingerprint=deps["execution_fingerprint"],
    )


def _build_variant(originals, derived, declaration_bytes, groups, deadline_ms, start, enriched):
    _check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
    end = start + deadline_ms / 1000

    def check_time():
        _check(time.monotonic() < end)

    check_time()
    _check(type(originals) is OriginalStore and type(derived) is derived_store.Store)
    _check(type(declaration_bytes) is bytes and 1 <= len(declaration_bytes) <= 4096)
    _check(type(groups) is tuple and len(groups) <= 128)
    captured = _admit_groups(groups)
    if not enriched:
        # The raw variant selects each whole batch through exactly one
        # original-bundle pair.
        _check(len({p[1] for p in captured}) == len(captured))
    obj, policy_hash = _admit_declaration(declaration_bytes, enriched)
    check_time()
    rows = []
    expected_counts = {}
    row_counts = {}
    chunks_seen, reps_seen = set(), set()
    for bundle_id, batch_id in captured:
        check_time()
        group = _open_group(originals, derived, bundle_id, batch_id, obj, policy_hash, check_time)
        records = group["records"]
        if not enriched:
            # The raw variant charges the whole batch up front.
            _check(len(rows) + len(records) <= _MAX_ROWS)
        attributed = 0
        for index, record in enumerate(records):
            check_time()
            if enriched:
                # The enriched variant attributes each stored record to
                # the pair whose original bundle owns its chunk; the
                # whole-batch coverage below still requires every
                # selected batch position exactly once.
                chunk = group["chunks"].get(record["chunk_id"])
                if chunk is None:
                    continue
            else:
                chunk = group["chunks"][record["chunk_id"]]
            _check_record(chunk, record, group["bundle"], obj, group["scope_hash"])
            _check(
                record["chunk_id"] not in chunks_seen
                and record["representation_id"] not in reps_seen
            )
            chunks_seen.add(record["chunk_id"])
            reps_seen.add(record["representation_id"])
            _check(len(rows) + 1 <= _MAX_ROWS)
            rows.append(
                _row(
                    record,
                    index,
                    group["partition"],
                    bundle_id,
                    group["bundle_hash"],
                    batch_id,
                    group["batch_hash"],
                    group["deps"],
                )
            )
            attributed += 1
        if enriched:
            previous = row_counts.get(batch_id)
            _check(previous is None or previous == len(records))
            row_counts[batch_id] = len(records)
            # A declared pair must contribute at least one stored row;
            # an extra unrelated pair beside otherwise complete
            # coverage refuses.
            _check(attributed >= 1)
            expected_counts[(bundle_id, batch_id)] = attributed
        else:
            expected_counts[(bundle_id, batch_id)] = len(records)
        del group
    rows.sort(key=lambda r: (r["partition_id"], r["chunk_id"], r["representation_id"]))
    counts = {}
    for index, row in enumerate(rows):
        part = row["partition_id"]
        row.update(ordinal=index, partition_row=counts.get(part, 0))
        counts[part] = counts.get(part, 0) + 1
    _check(len(counts) <= 128)
    obj["rows"] = rows
    data = _wire(obj)
    if enriched:
        parsed = raw_snapshot_rows._parse_enriched(data)
    else:
        parsed = raw_snapshot_rows.parse(data)
    check_time()
    _check(len(parsed.rows) == len(rows))
    if enriched:
        # The existing enriched codec retained the exact canonical rows;
        # each pair kept its attributed count and every selected whole
        # batch keeps every stored position exactly once.
        positions = {}
        for row in parsed.rows:
            positions.setdefault(row.batch_container_id, set()).add(row.batch_row)
        for bundle_id, batch_id in captured:
            check_time()
            bound = tuple(
                r
                for r in parsed.rows
                if r.bundle_container_id == bundle_id and r.batch_container_id == batch_id
            )
            _check(len(bound) == expected_counts[(bundle_id, batch_id)])
        for batch_id in tuple(row_counts):
            check_time()
            _check(positions.get(batch_id, set()) == set(range(row_counts[batch_id])))
    else:
        for bundle_id, batch_id in captured:
            check_time()
            bound = raw_snapshot_source_rows.load_group(
                originals, derived, data, bundle_id, batch_id
            )
            check_time()
            _check(len(bound.rows) == expected_counts[(bundle_id, batch_id)])
            _check({r.declaration.batch_row for r in bound.rows} == set(range(len(bound.rows))))
            del bound
    result = BuiltRowMap(data, _hash(data), len(parsed.rows), len(captured))
    check_time()
    return result
