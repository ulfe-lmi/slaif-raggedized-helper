"""Immutable, original-backed conversion of one explicitly named snapshot.

The public raw entry and its result, identity and errors stay byte-stable.
The fixed private enriched entry materializes a bounded original-backed
enriched catalog from the enriched directory reader and the live
COMPLETE-owner evidence, reusing the shared bounded budget, provenance
serialization and row encoding while keeping the raw path untouched and
granting no query authority.
The fixed private retained entry materializes the same exact catalog
through one active held enriched pin, revalidating the held data before
and after materialization, while granting no query authority.
The fixed private historical entry materializes the same exact
catalog through one active source-only historical capture,
borrowing the owner guard continuously across the protected work,
confirming the active state and borrowed binding under the held
guard before any revalidation or association, capturing the
actual held envelope, its authorization with its own stored end,
the held value and their common finite original end under the
guard before the first revalidation, starting the relative cap at
entry and clipping the work to the preserved original end,
revalidating the held source-only state under that original end
before protected work and again after the exact catalog is
staged, keeping the captured envelope, admission, authorization
and bound end by identity at both observations and the final
decision, with the authorization's own stored end required to
stay the captured original end at every guarded cut - before the
first observation, before the protected work, before the
terminal observation and at the final decision - requiring the
captured source-span admission's registered snapshot identity to
equal the exact held snapshot identity at every guarded cut as
well, checking the same effective deadline immediately before
the terminal observation as well as after it, and requiring the
rebuilt catalog identity to equal the registered one read from
the captured envelope, while granting no query authority.
"""

from dataclasses import asdict, dataclass
import hashlib
import json
import re
import time
import unicodedata
from pathlib import Path

from . import context_generation, derived_store, enriched_snapshot_partitions, ingestion_store
from . import provenance_records, raw_snapshot_dense
from . import raw_snapshot_directory, raw_snapshot_files, raw_snapshot_lexical
from . import raw_snapshot_pin as pin, raw_snapshot_selection as selection
from . import raw_snapshot_source_rows
from .source_admission import OriginalStore


class CatalogError(ValueError):
    """Content-free catalog refusal."""


@dataclass(frozen=True, slots=True)
class CatalogRow:
    declaration_bytes: bytes
    chunk_bytes: bytes
    source_bytes: bytes
    scope_bytes: bytes
    rendered_bytes: bytes
    representation_id: str
    vector_bytes: bytes
    terms: tuple[tuple[str, int, int, str], ...]


@dataclass(frozen=True, slots=True)
class Catalog:
    snapshot_id: str
    core_bytes: bytes
    row_map_bytes: bytes
    revisions: tuple[bytes, ...]
    dependencies: tuple[bytes, ...]
    blocks: tuple[bytes, ...]
    rows: tuple[CatalogRow, ...]
    catalog_id: str


def _json(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'),
                      allow_nan=False).encode('utf-8')


def _digest(value):
    return hashlib.sha256(value).hexdigest()


def _check(value):
    if not value:
        raise ValueError


class _Budget:
    def __init__(self):
        self.total = 0

    def retain(self, data):
        self.total += len(data)
        _check(self.total <= 32 * 1048576)
        return data


def _insert(table, key, value, limit, budget):
    data = _json(value.model_dump(mode='json'))
    if key in table:
        _check(table[key][0] == data)
    else:
        _check(len(table) < limit)
        table[key] = (budget.retain(data), value)


def load_catalog(originals, derived, store_root, snapshot_id, *, deadline_ms=120000):
    """Load DATA, borrowing both stores; this does not establish query authority."""
    try:
        return _load(originals, derived, store_root, snapshot_id, deadline_ms)
    except Exception:
        raise CatalogError('catalog refused') from None


def _load(originals, derived, root, snapshot_id, deadline_ms):
    _check(type(originals) is OriginalStore and type(derived) is derived_store.Store)
    _check(type(root) is str and root.startswith('/') and root != '/'
           and len(root.encode('utf-8')) <= 4096
           and all(unicodedata.category(c) != 'Cc' for c in root)
           and all(p not in ('', '.', '..') for p in root[1:].split('/')))
    _check(type(snapshot_id) is str and re.fullmatch(r'sha256:[0-9a-f]{64}', snapshot_id))
    _check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
    end = time.monotonic() + deadline_ms / 1000

    def deadline():
        _check(time.monotonic() < end)

    budget = _Budget()
    retain = budget.retain

    deadline()
    snapshot = raw_snapshot_directory.load_directory(originals, derived, root, snapshot_id)
    deadline()
    _check(snapshot.snapshot_id == snapshot_id)
    mapping = snapshot.row_map
    _check(len(mapping.rows) <= 4096 and len(snapshot.partitions) <= 128)
    groups = sorted({(r.bundle_container_id, r.batch_container_id) for r in mapping.rows})
    bundles = sorted({r.bundle_container_id for r in mapping.rows})
    _check(len(groups) <= 128 and len(bundles) <= 128)
    core = retain(snapshot.core_bytes)
    map_bytes = retain(mapping.map_bytes)
    retain(snapshot_id.encode())
    revisions, dependencies, blocks = {}, {}, {}

    for bundle_id in bundles:
        deadline()
        bundle = ingestion_store.load(originals, derived, bundle_id)
        deadline()
        _insert(revisions, bundle.revision.revision_id, bundle.revision, 128, budget)
        _insert(dependencies, (bundle.dependency.revision_id, bundle.dependency.extraction_id),
                bundle.dependency, 128, budget)
        for block in bundle.blocks:
            deadline()
            _insert(blocks, block.block_id, block, 4096, budget)
        del bundle
    registry = None
    if mapping.rows:
        registry = provenance_records.Registry(
            tuple(revisions[k][1] for k in sorted(revisions)),
            tuple(dependencies[k][1] for k in sorted(dependencies)),
            tuple(blocks[k][1] for k in sorted(blocks)))
    parts = {p.partition_id: p for p in snapshot.partitions}
    _check(len(parts) == len(snapshot.partitions))
    result = {}
    for bundle_id, batch_id in groups:
        deadline()
        bundle = ingestion_store.load(originals, derived, bundle_id)
        deadline()
        group = raw_snapshot_source_rows.load_group(originals, derived, map_bytes,
                                                     bundle_id, batch_id)
        deadline()
        selected = tuple(r for r in mapping.rows if (r.bundle_container_id, r.batch_container_id)
                         == (bundle_id, batch_id))
        _check(tuple(r.declaration for r in group.rows) == selected
               and group.row_map_sha256 == _digest(map_bytes)
               and group.bundle_container_id == bundle_id and group.batch_container_id == batch_id
               and group.bundle_metadata == bundle.metadata_json
               and len(group.vector_payload) == len(selected) * 4096)
        chunks = {c.chunk_id: c for c in bundle.chunks}
        _check(len(chunks) == len(bundle.chunks))
        decoded_parts = {}
        for partition_id in {r.partition_id for r in selected}:
            deadline()
            part = parts[partition_id]
            decoded_parts[partition_id] = raw_snapshot_dense.parse(
                part.dense.container_bytes, part.dense.container_sha256, part.dense.row_count)
        for position, bound in enumerate(group.rows):
            deadline()
            row = bound.declaration
            chunk = chunks[row.chunk_id]
            scope = registry.bind_chunk(chunk)
            _check(scope == bundle.scope
                   and bound.scope_bytes == _json(scope.model_dump(mode='json'))
                   and bound.source_bytes == _json(bundle.revision.source.model_dump(mode='json'))
                   and bound.chunk_bytes == _json(chunk.model_dump(mode='json')))
            part = parts[row.partition_id]
            lexical = part.lexical.rows[row.partition_row]
            _check((lexical.ordinal, lexical.partition_row, lexical.chunk_id,
                    lexical.representation_id, lexical.rendered_sha256)
                   == (row.ordinal, row.partition_row, row.chunk_id, row.representation_id,
                       row.rendered_sha256))
            decoded = decoded_parts[row.partition_id]
            vector = group.vector_payload[position * 4096:(position + 1) * 4096]
            _check(vector == decoded.matrix[row.partition_row].tobytes(order='C'))
            terms = tuple((t.text, t.start, t.end, t.derivation) for t in lexical.terms)
            declaration = retain(_json(asdict(row)))
            chunk_bytes = retain(bound.chunk_bytes)
            source_bytes = retain(bound.source_bytes)
            scope_bytes = retain(bound.scope_bytes)
            rendered = retain(bound.rendered_text.encode('utf-8'))
            retain(_json(terms))
            retain(row.representation_id.encode())
            _check(row.ordinal not in result and len(vector) == 4096)
            result[row.ordinal] = CatalogRow(declaration, chunk_bytes, source_bytes, scope_bytes,
                                             rendered, row.representation_id, vector, terms)
            del decoded
        del group, bundle, decoded_parts
    _check(set(result) == set(range(len(mapping.rows))))
    rows = tuple(result[i] for i in range(len(result)))
    rev = tuple(revisions[k][0] for k in sorted(revisions))
    dep = tuple(dependencies[k][0] for k in sorted(dependencies))
    blk = tuple(blocks[k][0] for k in sorted(blocks))
    identity = {'version': 1, 'snapshot_id': snapshot_id, 'core': _digest(core),
                'row_map': _digest(map_bytes), 'revisions': list(map(_digest, rev)),
                'dependencies': list(map(_digest, dep)), 'blocks': list(map(_digest, blk)),
                'rows': [[_digest(r.declaration_bytes), _digest(r.chunk_bytes),
                          _digest(r.source_bytes), _digest(r.scope_bytes),
                          _digest(r.rendered_bytes), r.representation_id,
                          _digest(r.vector_bytes), r.terms] for r in rows]}
    catalog_id = 'sha256:' + _digest(_json(identity))
    retain(catalog_id.encode('utf-8'))
    deadline()
    fresh = raw_snapshot_directory.load_directory(originals, derived, root, snapshot_id)
    deadline()
    _check(fresh == snapshot)
    return Catalog(snapshot_id, core, map_bytes, rev, dep, blk, rows, catalog_id)


@dataclass(frozen=True, slots=True)
class EnrichedCatalog:
    snapshot_id: str
    core_bytes: bytes
    row_map_bytes: bytes
    membership_bytes: bytes
    revisions: tuple[bytes, ...]
    dependencies: tuple[bytes, ...]
    blocks: tuple[bytes, ...]
    rows: tuple[CatalogRow, ...]
    catalog_id: str


def _declared_policy(value):
    return (type(value) is str and len(value) == 71
            and value.startswith('sha256:')
            and re.fullmatch(r'[0-9a-f]{64}', value[7:]) is not None)


def _enriched_catalog_identity(
    snapshot_id, core, map_bytes, membership_bytes, revisions, dependencies, blocks, rows
):
    """The canonical enriched catalog identity over the materialized data."""
    identity = {
        "version": 1,
        "snapshot_id": snapshot_id,
        "core": _digest(core),
        "row_map": _digest(map_bytes),
        "membership": _digest(membership_bytes),
        "revisions": list(map(_digest, revisions)),
        "dependencies": list(map(_digest, dependencies)),
        "blocks": list(map(_digest, blocks)),
        "rows": [
            [
                _digest(r.declaration_bytes),
                _digest(r.chunk_bytes),
                _digest(r.source_bytes),
                _digest(r.scope_bytes),
                _digest(r.rendered_bytes),
                r.representation_id,
                _digest(r.vector_bytes),
                r.terms,
            ]
            for r in rows
        ],
    }
    return "sha256:" + _digest(_json(identity))


def load_enriched_catalog(originals, derived, store_root, snapshot_id, *, owners, grants,
                          restrictions, template_id, policy, deadline_ms=120000, runtime=None,
                          policy_observation=None):
    """Load a bounded original-backed enriched catalog; this grants no query authority."""
    try:
        return _load_enriched(originals, derived, store_root, snapshot_id, owners, grants,
                              restrictions, template_id, policy, deadline_ms, runtime,
                              policy_observation)
    except Exception:
        raise CatalogError('catalog refused') from None


def _load_enriched(originals, derived, root, snapshot_id, owners, grants, restrictions,
                   template_id, policy, deadline_ms, runtime, policy_observation):
    # Boundary shapes: content-free, before any store, owner or loader access.
    _check(type(originals) is OriginalStore and type(derived) is derived_store.Store)
    _check(type(root) is str and root.startswith('/') and root != '/'
           and len(root.encode('utf-8')) <= 4096
           and all(unicodedata.category(c) != 'Cc' for c in root)
           and all(p not in ('', '.', '..') for p in root[1:].split('/')))
    _check(type(snapshot_id) is str and re.fullmatch(r'sha256:[0-9a-f]{64}', snapshot_id))
    _check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
    _check(type(owners) is tuple and 1 <= len(owners) <= 4096)
    for declaration in owners:
        _check(type(declaration) is enriched_snapshot_partitions.OwnerDeclaration)
        _check(type(declaration.chunk_id) is str
               and re.fullmatch(r'sha256:[0-9a-f]{64}', declaration.chunk_id) is not None)
        _check(type(declaration.journal_root) is type(Path()))
        _check(type(declaration.plan_bytes) is bytes
               and 1 <= len(declaration.plan_bytes) <= 131072)
        _check(type(declaration.builder) is context_generation.ParentRequestBuilder)
    _check(type(grants) is provenance_records.Grants)
    _check(restrictions is None or type(restrictions) is provenance_records.Restrictions)
    _check(type(template_id) is str and 1 <= len(template_id) <= 128)
    _check(_declared_policy(policy))
    _check(runtime is None or _declared_policy(runtime))
    _check(policy_observation is None or callable(policy_observation))
    end = time.monotonic() + deadline_ms / 1000

    def deadline():
        _check(time.monotonic() < end)

    budget = _Budget()
    deadline()

    def read_enriched():
        return raw_snapshot_directory.load_enriched_directory(
            originals, derived, root, snapshot_id, owners=owners, grants=grants,
            restrictions=restrictions, template_id=template_id, policy=policy,
            runtime=runtime, policy_observation=policy_observation)

    snapshot = read_enriched()
    deadline()
    _check(type(snapshot) is raw_snapshot_files.BoundEnrichedSnapshotData
           and snapshot.snapshot_id == snapshot_id)
    (core, map_bytes, membership_bytes, revisions, dependencies, blocks, rows) = \
        _materialize_enriched(originals, derived, snapshot, budget, deadline)
    deadline()
    catalog_id = _enriched_catalog_identity(
        snapshot_id, core, map_bytes, membership_bytes, revisions, dependencies, blocks, rows
    )
    budget.retain(catalog_id.encode('utf-8'))
    deadline()
    fresh = read_enriched()
    deadline()
    _check(fresh == snapshot)
    return EnrichedCatalog(snapshot_id, core, map_bytes, membership_bytes, revisions,
                           dependencies, blocks, rows, catalog_id)


def _materialize_enriched(originals, derived, snapshot, budget, deadline):
    """Bounded original-backed enriched row materialization, reusable in-process."""
    retain = budget.retain
    mapping = snapshot.row_map
    core = retain(snapshot.core_bytes)
    map_bytes = retain(mapping.map_bytes)
    membership_bytes = retain(snapshot.membership.membership_bytes)
    retain(snapshot.snapshot_id.encode())
    _check(len(mapping.rows) <= 4096 and len(snapshot.partitions) <= 128
           and len(snapshot.membership.entries) <= 128
           and len({(r.bundle_container_id, r.batch_container_id) for r in mapping.rows}) <= 128)
    bundles = sorted({e.bundle_container_id for e in snapshot.membership.entries})
    _check(len(bundles) <= 128)
    expected_metadata = {}
    for entry in snapshot.membership.entries:
        _check(expected_metadata.setdefault(entry.bundle_container_id,
                                            entry.bundle_metadata_sha256)
               == entry.bundle_metadata_sha256)
    _check({r.bundle_container_id for r in mapping.rows} <= set(bundles))
    revisions, dependencies, blocks = {}, {}, {}
    scope_by_bundle = {}
    source_by_bundle = {}
    for bundle_id in bundles:
        deadline()
        bundle = ingestion_store.load(originals, derived, bundle_id)
        deadline()
        _check(hashlib.sha256(bundle.metadata_json).hexdigest() == expected_metadata[bundle_id])
        _insert(revisions, bundle.revision.revision_id, bundle.revision, 128, budget)
        _insert(dependencies, (bundle.dependency.revision_id, bundle.dependency.extraction_id),
                bundle.dependency, 128, budget)
        for block in bundle.blocks:
            deadline()
            _insert(blocks, block.block_id, block, 4096, budget)
        scope_by_bundle[bundle_id] = retain(_json(bundle.scope.model_dump(mode='json')))
        source_by_bundle[bundle_id] = retain(_json(bundle.revision.source.model_dump(mode='json')))
        del bundle
    registry = None
    if mapping.rows:
        registry = provenance_records.Registry(
            tuple(revisions[k][1] for k in sorted(revisions)),
            tuple(dependencies[k][1] for k in sorted(dependencies)),
            tuple(blocks[k][1] for k in sorted(blocks)))
    parts = {p.partition_id: p for p in snapshot.partitions}
    _check(len(parts) == len(snapshot.partitions))
    result = {}
    for partition_id, part in parts.items():
        deadline()
        decoded = raw_snapshot_dense.parse(part.dense.container_bytes,
                                           part.dense.container_sha256, part.dense.row_count)
        deadline()
        record = raw_snapshot_lexical._record(part.lexical_bytes,
                                              raw_snapshot_lexical._ENRICHED_KIND)
        _check(len(part.rows) == len(part.bound_rows) == part.dense.row_count == len(record.rows))
        for row, bound, lexical in zip(part.rows, part.bound_rows, record.rows):
            deadline()
            _check((lexical.ordinal, lexical.partition_row, lexical.chunk_id,
                    lexical.representation_id, lexical.rendered_sha256)
                   == (row.ordinal, row.partition_row, row.chunk_id,
                       row.representation_id, row.rendered_sha256)
                   and bound.declaration == row and row.partition_id == part.partition_id)
            chunk = provenance_records.admit_record('Chunk', bound.chunk_bytes)
            _check(chunk.chunk_id == row.chunk_id and chunk.revision_id == row.revision_id
                   and chunk.extraction_id == row.extraction_id
                   and bound.chunk_bytes == _json(chunk.model_dump(mode='json')))
            scope = registry.bind_chunk(chunk)
            _check(bound.scope_bytes == scope_by_bundle[row.bundle_container_id]
                   and scope_by_bundle[row.bundle_container_id]
                   == _json(scope.model_dump(mode='json'))
                   and bound.source_bytes == source_by_bundle[row.bundle_container_id])
            vector = retain(decoded.matrix[row.partition_row].tobytes(order='C'))
            terms = tuple((t.text, t.start, t.end, t.derivation) for t in lexical.terms)
            declaration = retain(_json(asdict(row)))
            chunk_bytes = retain(bound.chunk_bytes)
            source_bytes = retain(bound.source_bytes)
            scope_bytes = retain(bound.scope_bytes)
            rendered = retain(bound.rendered_text.encode('utf-8'))
            retain(_json(terms))
            retain(row.representation_id.encode())
            _check(row.ordinal not in result and len(vector) == 4096)
            result[row.ordinal] = CatalogRow(declaration, chunk_bytes, source_bytes, scope_bytes,
                                             rendered, row.representation_id, vector, terms)
        del decoded, record
    _check(set(result) == set(range(len(mapping.rows))))
    rows = tuple(result[i] for i in range(len(result)))
    rev = tuple(revisions[k][0] for k in sorted(revisions))
    dep = tuple(dependencies[k][0] for k in sorted(dependencies))
    blk = tuple(blocks[k][0] for k in sorted(blocks))
    return core, map_bytes, membership_bytes, rev, dep, blk, rows


def load_retained_enriched_catalog(owner, originals, derived, store_root, *, deadline_ms=120000):
    """Load DATA through one active held enriched pin; this grants no query authority."""
    try:
        return _load_retained_enriched(owner, originals, derived, store_root, deadline_ms)
    except Exception:
        raise CatalogError("catalog refused") from None


def _load_retained_enriched(owner, originals, derived, root, deadline_ms):
    # Boundary shapes: content-free, before any revalidation or load.
    _check(type(owner) is pin.PinOwner)
    _check(owner.state == "ACTIVE")
    _check(owner.op.kind == selection._ENRICHED_KIND)
    _check(owner.originals is originals and owner.derived is derived)
    _check(
        type(root) is str
        and root.startswith("/")
        and root != "/"
        and len(root.encode("utf-8")) <= 4096
        and all(unicodedata.category(c) != "Cc" for c in root)
        and all(p not in ("", ".", "..") for p in root[1:].split("/"))
    )
    _check(root == owner.op.path)
    _check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
    end = time.monotonic() + deadline_ms / 1000

    def deadline():
        _check(time.monotonic() < end)

    # The first bounded revalidation of the exact held target and
    # pinned snapshot identity, inside the same cooperative deadline
    # as the final one.
    deadline()
    remaining_ms = int((end - time.monotonic()) * 1000)
    _check(1 <= remaining_ms)
    held = owner.check(deadline_ms=min(remaining_ms, deadline_ms))
    deadline()
    _check(held is owner.value)
    pointer, data = held.pointer, held.data
    _check(
        type(pointer) is selection.Pointer
        and type(data) is raw_snapshot_files.BoundEnrichedSnapshotData
    )
    snapshot_id = pointer.snapshot_id
    _check(data.snapshot_id == snapshot_id)
    budget = _Budget()
    (core, map_bytes, membership_bytes, revisions, dependencies, blocks, rows) = (
        _materialize_enriched(originals, derived, data, budget, deadline)
    )
    deadline()
    catalog_id = _enriched_catalog_identity(
        snapshot_id, core, map_bytes, membership_bytes, revisions, dependencies, blocks, rows
    )
    budget.retain(catalog_id.encode("utf-8"))
    # The same held PinData freshly revalidates before the detached
    # result is released.
    remaining_ms = int((end - time.monotonic()) * 1000)
    _check(1 <= remaining_ms)
    deadline()
    held2 = owner.check(deadline_ms=min(remaining_ms, deadline_ms))
    deadline()
    _check(held2 is owner.value and held2.data == data)
    return EnrichedCatalog(
        snapshot_id,
        core,
        map_bytes,
        membership_bytes,
        revisions,
        dependencies,
        blocks,
        rows,
        catalog_id,
    )


def load_historical_source_catalog(owner, originals, derived, store_root, *, deadline_ms=120000):
    """Load DATA through one source-only historical capture; grants no query authority."""
    try:
        return _load_historical_source_catalog(owner, originals, derived, store_root, deadline_ms)
    except Exception:
        raise CatalogError("catalog refused") from None


def _load_historical_source_catalog(owner, originals, derived, root, deadline_ms):
    # Boundary shapes: content-free, before any revalidation or load.
    _check(type(owner) is pin.SourceOnlyPinOwner)
    _check(owner.state == "ACTIVE")
    _check(owner.originals is originals and owner.derived is derived)
    _check(
        type(root) is str
        and root.startswith("/")
        and root != "/"
        and len(root.encode("utf-8")) <= 4096
        and all(unicodedata.category(c) != "Cc" for c in root)
        and all(p not in ("", ".", "..") for p in root[1:].split("/"))
    )
    _check(root == owner.op.path)
    _check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
    # The optional relative cap starts at entry: the first held
    # observation and every later check count against it.
    entry_cap = time.monotonic() + deadline_ms / 1000
    # The continuous borrow of the existing source-only owner guard:
    # the nonblocking creator guard is held across the protected
    # work and released on every exit, preserving the caller-owned
    # lifetime.  A failed or busy borrow leaves the control and the
    # state unchanged.
    owner._enter()
    try:
        # Under the actual held guard, before any revalidation or
        # association: the borrowed owner is still the exact active
        # capture for these stores and root.
        _check(owner.state == "ACTIVE")
        _check(owner.originals is originals and owner.derived is derived)
        _check(root == owner.op.path)
        # The actual held envelope, its authorization, the held
        # value and their common finite original end, captured
        # under the guard before the first revalidation.
        envelope_ref = owner.value
        _check(type(envelope_ref) is pin.SourceOnlyPinData)
        data_ref = envelope_ref.data
        _check(type(data_ref) is raw_snapshot_files.BoundEnrichedSnapshotData)
        snapshot_id = envelope_ref.snapshot_id
        _check(data_ref.snapshot_id == snapshot_id)
        admission_ref = owner.source_admission
        authorization_ref = admission_ref.authorization
        original_end = envelope_ref.end
        _check(original_end == owner.op.end)
        # The expected catalog identity is read from the captured
        # envelope.
        expected_catalog_id = admission_ref.catalog_id
        # The registered snapshot identity of the captured
        # admission is the exact held snapshot identity.
        _check(admission_ref.snapshot_id == snapshot_id)
        # The exact finite original end carried by the held value
        # bounds the work, further tightened by the relative cap
        # started at entry.
        end = min(entry_cap, original_end)

        def deadline():
            _check(time.monotonic() < end)

        # Before the first observation: the captured envelope,
        # admission, authorization with its own stored end, and
        # their exact bound end.
        _check(
            owner.value is envelope_ref
            and owner.source_admission is admission_ref
            and admission_ref.snapshot_id == snapshot_id
            and owner.source_admission.authorization is authorization_ref
            and owner.source_admission.authorization._end == original_end
            and owner.value.end == original_end
            and owner.op.end == original_end
        )
        deadline()
        # The first bounded revalidation of the exact held
        # source-only target and its fresh source authority, under
        # the preserved original end, inside the same continuous
        # guard span as the terminal one.
        held = owner._historical_held_revalidation()
        _check(held is envelope_ref)
        # After the first observation: the same binding, with the
        # authorization's own stored end, checked immediately
        # before any protected work.
        _check(
            owner.value is envelope_ref
            and owner.source_admission is admission_ref
            and admission_ref.snapshot_id == snapshot_id
            and owner.source_admission.authorization is authorization_ref
            and owner.source_admission.authorization._end == original_end
            and owner.value.end == original_end
        )
        deadline()
        budget = _Budget()
        (core, map_bytes, membership_bytes, revisions, dependencies, blocks, rows) = (
            _materialize_enriched(originals, derived, data_ref, budget, deadline)
        )
        deadline()
        catalog_id = _enriched_catalog_identity(
            snapshot_id, core, map_bytes, membership_bytes, revisions, dependencies, blocks, rows
        )
        # The rebuilt catalog identity must equal the registered
        # one read from the captured envelope.
        _check(catalog_id == expected_catalog_id)
        budget.retain(catalog_id.encode("utf-8"))
        # The exact catalog is staged with the computed identity,
        # which is reused without another full identity scan after
        # the terminal observation.
        result = EnrichedCatalog(
            snapshot_id,
            core,
            map_bytes,
            membership_bytes,
            revisions,
            dependencies,
            blocks,
            rows,
            catalog_id,
        )
        # Before the terminal observation: the original envelope,
        # admission and authorization are still the live binding,
        # with the authorization's own stored end still the
        # captured exact original end, so the terminal genuine
        # read runs only under the exact original admission.
        _check(
            owner.value is envelope_ref
            and owner.source_admission is admission_ref
            and admission_ref.snapshot_id == snapshot_id
            and owner.source_admission.authorization is authorization_ref
            and owner.source_admission.authorization._end == original_end
            and owner.value.end == original_end
        )
        # The same effective deadline immediately before the
        # terminal observation, after the staged construction.
        deadline()
        # The terminal genuine held/current observation runs after
        # the staged construction.
        held2 = owner._historical_held_revalidation()
        _check(held2 is envelope_ref and held2.data is data_ref)
        # The final decision: the captured identities, the exact
        # bound end, the authorization's own stored end and the
        # cutoff.
        _check(
            owner.value is envelope_ref
            and owner.source_admission is admission_ref
            and admission_ref.snapshot_id == snapshot_id
            and owner.source_admission.authorization is authorization_ref
            and owner.source_admission.authorization._end == original_end
            and owner.value.end == original_end
            and owner.op.end == original_end
        )
        deadline()
        return result
    finally:
        owner.guard.release()
