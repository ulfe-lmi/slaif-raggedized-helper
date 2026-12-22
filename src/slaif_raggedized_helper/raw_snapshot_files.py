"""Fresh complete raw snapshot DATA correspondence, without authority or IO publication.

The public raw entry admits only the complete declared file set of the
raw family and validates it against fresh original-backed historical
data.  The fixed private enriched entry (``validate_enriched_files``)
shares the same bounded whole-file shape, order, path, role, declared
byte count, total and digest evidence against the distinct enriched
core family: it chooses the exact enriched core, row-map and
source-membership binders in source (no cross-family
reinterpretation), calls the actual private fresh enriched source
validator and gives the ordered verified partition entry only
explicit trusted in-process owner declarations under the current
policy and scoped reader gate.  The declared ordinal and job, plan
and member digests never select a journal location; every verified
job ID, plan digest and member digest is compared to the ordinal in
the bound membership, and the dense and lexical bytes are rebuilt
through the actual shared verified partition, required byte-equal to
the supplied files.  The result is a bounded verified value with
explicit aggregate limits on the retained source and citation data:
no copied validator, no path lookup from the wire, no injectable
loader, no publication or raw fallback.  DHA NONE.
"""

from dataclasses import dataclass
import hashlib
import json
import re
import time
from pathlib import Path

from . import (
    context_generation,
    derived_store,
    enriched_retrieval,
    enriched_snapshot_partitions,
    raw_snapshot_dense,
    raw_snapshot_lexical,
    raw_snapshot_manifest,
    raw_snapshot_membership,
    raw_snapshot_rows,
    raw_snapshot_source_rows,
    technical_analyzer,
)
from . import provenance_records as p
from .source_admission import OriginalStore

_PLAN_BYTES = 131072
_MAX_ENRICHED_CHARS = 1000000
_MAX_ENRICHED_RENDERED_BYTES = 8 * 1048576


class SnapshotFilesError(ValueError):
    """Content-free whole snapshot refusal."""


@dataclass(frozen=True, slots=True)
class BoundPartition:
    partition_id: str
    row_map_sha256: str
    dense: raw_snapshot_dense.DensePartition
    lexical: raw_snapshot_lexical.LexicalPartition


@dataclass(frozen=True, slots=True)
class BoundSnapshotData:
    snapshot_id: str
    core_bytes: bytes
    row_map: raw_snapshot_rows.RawRowMap
    membership: raw_snapshot_membership.Membership
    partitions: tuple[BoundPartition, ...]


@dataclass(frozen=True, slots=True)
class BoundEnrichedPartition:
    """One admitted enriched partition of a whole file set.

    ``row_map_sha256`` is the checked exact partition subset digest;
    ``dense`` and ``lexical_bytes``/``lexical_sha256`` the rebuilt
    projections byte-equal to the supplied files; ``rows`` the ordered
    wire declarations, ``bound_rows`` the existing common bound row
    views (original citation evidence and the single enriched rendered
    input each) and ``owner_evidence`` the bounded verified owner
    observations matched to each partition row's ordinal.  This value
    is bounded verified data only: it is not a persisted format and
    confers no authority to admit an enriched snapshot.
    """

    partition_id: str
    row_map_sha256: str
    dense: raw_snapshot_dense.DensePartition
    lexical_bytes: bytes
    lexical_sha256: str
    rows: tuple[raw_snapshot_rows.Row, ...]
    bound_rows: tuple[raw_snapshot_source_rows.BoundRow, ...]
    owner_evidence: tuple[enriched_retrieval.VerifiedOwnerEvidence, ...]


@dataclass(frozen=True, slots=True)
class BoundEnrichedSnapshotData:
    snapshot_id: str
    core_bytes: bytes
    row_map: raw_snapshot_rows.EnrichedRowMap
    membership: raw_snapshot_membership.EnrichedMembership
    partitions: tuple[BoundEnrichedPartition, ...]


def _check(value):
    if not value:
        raise ValueError


def _file_evidence(core_bytes, files, parse_core, deadline):
    """Bounded whole-file shape, order, path, role, byte and digest evidence."""
    core = parse_core(core_bytes)
    deadline()
    obj = json.loads(core_bytes)
    _check(obj["validation"]["state"] != "failed")
    _check(type(files) is tuple and 2 <= len(files) <= 258 and len(files) == len(core.files))
    lookup = {}
    total = 0
    for item, descriptor in zip(files, core.files):
        deadline()
        _check(type(item) is tuple and len(item) == 2)
        path, data = item
        _check(type(path) is str and type(data) is bytes and path == descriptor.path)
        total += len(data)
        _check(total <= 96 * 1048576 and len(data) == descriptor.bytes)
        limit = {
            "row_map": 16 * 1048576,
            "source_membership": 8 * 1048576,
            "lexical_terms": 16 * 1048576,
            "dense": raw_snapshot_dense.POLICY.max_bytes,
        }[descriptor.role]
        _check(len(data) <= limit)
    for (path, data), descriptor in zip(files, core.files):
        deadline()
        _check(hashlib.sha256(data).hexdigest() == descriptor.sha256)
        lookup[path] = data
    deadline()
    return core, obj, lookup


def validate_files(originals, derived, core_bytes, files):
    """Validate all supplied bytes against fresh original-backed historical data."""
    try:
        return _validate(originals, derived, core_bytes, files)
    except Exception:
        raise SnapshotFilesError("snapshot files refused") from None


def _validate(originals, derived, core_bytes, files):
    end = time.monotonic() + 60

    def deadline():
        _check(time.monotonic() < end)

    _check(type(originals) is OriginalStore and type(derived) is derived_store.Store)
    deadline()
    core, obj, lookup = _file_evidence(core_bytes, files, raw_snapshot_manifest.parse, deadline)
    map_bytes = lookup[obj["row_map_path"]]
    membership_bytes = lookup[obj["membership_path"]]
    mapping = raw_snapshot_rows.bind(core_bytes, map_bytes)
    deadline()
    declared = raw_snapshot_membership.bind(core_bytes, map_bytes, membership_bytes)
    deadline()
    _check(
        len(mapping.rows) <= 4096
        and len(core.partitions) <= 128
        and len(declared.entries) <= 128
        and len({(r.bundle_container_id, r.batch_container_id) for r in mapping.rows}) <= 128
    )
    analyzer = technical_analyzer.analyzer_id(technical_analyzer.Policy())
    _check(
        type(analyzer) is str
        and re.fullmatch(r"sha256:[0-9a-f]{64}", analyzer)
        and obj["analyzer"]["fingerprint"] == analyzer[7:]
    )
    deadline()
    membership = raw_snapshot_membership.validate(
        originals, derived, core_bytes, map_bytes, membership_bytes
    )
    deadline()
    descriptors = {f.path: f for f in core.files}
    partitions = []
    for part in core.partitions:
        deadline()
        dense_bytes = lookup[part.dense_path]
        lexical_bytes = lookup[part.lexical_path]
        dense_desc = descriptors[part.dense_path]
        lexical_desc = descriptors[part.lexical_path]
        dense = raw_snapshot_dense.validate_partition(
            originals, derived, map_bytes, part.partition_id, dense_bytes, dense_desc.sha256
        )
        deadline()
        lexical = raw_snapshot_lexical.validate_partition(
            originals, derived, map_bytes, part.partition_id, lexical_bytes
        )
        deadline()
        selected = tuple(r for r in mapping.rows if r.partition_id == part.partition_id)
        _check(
            (
                dense.partition_id,
                dense.row_map_sha256,
                dense.space_id,
                dense.definition_fingerprint,
                dense.normalization_policy_id,
                dense.row_count,
                dense.container_bytes,
                dense.container_sha256,
                dense.codec_policy_fingerprint,
            )
            == (
                part.partition_id,
                part.row_map_sha256,
                mapping.space_id,
                mapping.definition_fingerprint,
                mapping.normalization_policy_id,
                part.row_count,
                dense_bytes,
                dense_desc.sha256,
                raw_snapshot_dense.POLICY.fingerprint(),
            )
        )
        _check(
            (
                lexical.partition_id,
                lexical.row_map_sha256,
                lexical.space_id,
                lexical.definition_fingerprint,
                lexical.normalization_policy_id,
                lexical.representation_policy_fingerprint,
                lexical.chunk_policy_fingerprint,
                lexical.analyzer_fingerprint,
                lexical.record_bytes,
                lexical.sha256,
                len(lexical.rows),
            )
            == (
                part.partition_id,
                part.row_map_sha256,
                mapping.space_id,
                mapping.definition_fingerprint,
                mapping.normalization_policy_id,
                mapping.representation_policy_fingerprint,
                mapping.chunk_policy_fingerprint,
                analyzer[7:],
                lexical_bytes,
                lexical_desc.sha256,
                part.row_count,
            )
        )
        _check(
            tuple(
                (r.ordinal, r.partition_row, r.chunk_id, r.representation_id, r.rendered_sha256)
                for r in lexical.rows
            )
            == tuple(
                (r.ordinal, r.partition_row, r.chunk_id, r.representation_id, r.rendered_sha256)
                for r in selected
            )
        )
        partitions.append(BoundPartition(part.partition_id, part.row_map_sha256, dense, lexical))
    deadline()
    return BoundSnapshotData(core.snapshot_id, core_bytes, mapping, membership, tuple(partitions))


def _declared_policy(value):
    return (
        type(value) is str
        and len(value) == 71
        and value.startswith("sha256:")
        and re.fullmatch(r"[0-9a-f]{64}", value[7:]) is not None
    )


def validate_enriched_files(
    originals,
    derived,
    core_bytes,
    files,
    *,
    owners,
    grants,
    restrictions,
    template_id,
    policy,
    runtime=None,
    policy_observation=None,
):
    """Validate the enriched file set against fresh originals and verified owners.

    The shared bounded whole-file evidence is completed before any
    source or annotation owner is opened.  The exact enriched core,
    row-map and source-membership binders are chosen in source and
    the actual private fresh enriched source validator is called; the
    ordered verified partition entry is then given only the explicit
    trusted in-process owner declarations under the current policy
    and scoped reader gate, on the fixed existing-COMPLETE route.
    The optional typed runtime declaration is forwarded unchanged
    (the exact trusted runtime the bound plans carry, when they bind
    one).
    The declared ordinal and job, plan and member digests never
    select a journal location; every verified job ID, plan digest and
    member digest is compared to the ordinal in the bound membership.
    The dense and lexical bytes are rebuilt through the actual shared
    verified partition and must be byte-equal to the supplied files,
    with exact agreement with their descriptor, ordered declarations,
    subset digest, encoder space, normalization and analyzer.  The
    result carries the bounded verified source and citation data with
    explicit aggregate limits; the entry performs no derived payload
    publication, invokes no tokenizer, session or model, and issues
    no new annotation transport on genuine verified inputs.
    """
    try:
        return _validate_enriched(
            originals,
            derived,
            core_bytes,
            files,
            owners,
            grants,
            restrictions,
            template_id,
            policy,
            runtime,
            policy_observation,
        )
    except Exception:
        raise SnapshotFilesError("snapshot files refused") from None


def _validate_enriched(
    originals,
    derived,
    core_bytes,
    files,
    owners,
    grants,
    restrictions,
    template_id,
    policy,
    runtime,
    policy_observation,
):
    end = time.monotonic() + 60

    def deadline():
        _check(time.monotonic() < end)

    # Boundary shapes: content-free, before any store or owner access.
    _check(type(originals) is OriginalStore and type(derived) is derived_store.Store)
    _check(type(owners) is tuple and 1 <= len(owners) <= 4096)
    for declaration in owners:
        _check(type(declaration) is enriched_snapshot_partitions.OwnerDeclaration)
        _check(
            type(declaration.chunk_id) is str
            and re.fullmatch(r"sha256:[0-9a-f]{64}", declaration.chunk_id) is not None
        )
        _check(type(declaration.journal_root) is type(Path()))
        _check(
            type(declaration.plan_bytes) is bytes
            and 1 <= len(declaration.plan_bytes) <= _PLAN_BYTES
        )
        _check(type(declaration.builder) is context_generation.ParentRequestBuilder)
    _check(type(grants) is p.Grants)
    _check(restrictions is None or type(restrictions) is p.Restrictions)
    _check(type(template_id) is str and 1 <= len(template_id) <= 128)
    _check(_declared_policy(policy))
    _check(runtime is None or _declared_policy(runtime))
    _check(policy_observation is None or callable(policy_observation))
    deadline()
    core, obj, lookup = _file_evidence(
        core_bytes, files, raw_snapshot_manifest._parse_enriched, deadline
    )
    map_bytes = lookup[obj["row_map_path"]]
    membership_bytes = lookup[obj["membership_path"]]
    mapping = raw_snapshot_rows._parse_enriched(map_bytes)
    declared = raw_snapshot_membership._bind_enriched(core_bytes, map_bytes, membership_bytes)
    deadline()
    _check(
        len(mapping.rows) <= 4096
        and len(core.partitions) <= 128
        and len(declared.entries) <= 128
        and len({(r.bundle_container_id, r.batch_container_id) for r in mapping.rows}) <= 128
    )
    # The owner declarations cover the exact wire rows one-to-one; no
    # path is derived from the wire and no declaration selects a
    # journal location.
    _check(len(owners) == len(mapping.rows))
    _check({d.chunk_id for d in owners} == {r.chunk_id for r in mapping.rows})
    analyzer = technical_analyzer.analyzer_id(technical_analyzer.Policy())
    _check(
        type(analyzer) is str
        and re.fullmatch(r"sha256:[0-9a-f]{64}", analyzer)
        and analyzer[7:] == obj["analyzer"]["fingerprint"]
    )
    deadline()
    membership = raw_snapshot_membership._validate_enriched(
        originals, derived, core_bytes, map_bytes, membership_bytes
    )
    deadline()
    by_ordinal = {reference.ordinal: reference for reference in membership.references}
    descriptors = {f.path: f for f in core.files}
    partitions = []
    total_chars = total_bytes = 0
    for part in core.partitions:
        deadline()
        partition_rows = tuple(r for r in mapping.rows if r.partition_id == part.partition_id)
        partition_chunks = {r.chunk_id for r in partition_rows}
        partition_owners = tuple(d for d in owners if d.chunk_id in partition_chunks)
        value = enriched_snapshot_partitions.load_verified_enriched_partition(
            originals,
            derived,
            map_bytes,
            part.partition_id,
            owners=partition_owners,
            grants=grants,
            restrictions=restrictions,
            template_id=template_id,
            policy=policy,
            runtime=runtime,
            space_id=mapping.space_id,
            definition_fingerprint=mapping.definition_fingerprint,
            policy_observation=policy_observation,
        )
        deadline()
        # Exact one-to-one owner observation coverage: every verified
        # job ID, plan digest and member digest is compared to the
        # ordinal in the bound membership.
        _check(
            len(value.rows) == len(partition_rows) and len(value.owner_evidence) == len(value.rows)
        )
        for row, observation in zip(value.rows, value.owner_evidence):
            reference = by_ordinal[row.ordinal]
            _check(
                reference.job_id == observation.job_id
                and reference.plan_sha256 == observation.plan_sha256
                and reference.member_sha256 == observation.accepted_member_sha256
            )
        dense_bytes = lookup[part.dense_path]
        lexical_bytes = lookup[part.lexical_path]
        dense_desc = descriptors[part.dense_path]
        lexical_desc = descriptors[part.lexical_path]
        record = raw_snapshot_lexical._record(
            value.lexical_bytes, raw_snapshot_lexical._ENRICHED_KIND
        )
        _check(
            value.dense.container_bytes == dense_bytes
            and value.lexical_bytes == lexical_bytes
            and value.dense.container_sha256 == dense_desc.sha256
            and value.lexical_sha256 == lexical_desc.sha256
            and part.row_map_sha256 == value.subset_sha256
            and value.dense.partition_id == part.partition_id
            and value.dense.row_map_sha256 == part.row_map_sha256
            and value.dense.row_count == part.row_count == len(partition_rows)
            and value.dense.space_id == mapping.space_id
            and value.dense.definition_fingerprint == mapping.definition_fingerprint
            and value.dense.normalization_policy_id == mapping.normalization_policy_id
            and record.partition_id == part.partition_id
            and record.row_map_sha256 == part.row_map_sha256
            and record.space_id == mapping.space_id
            and record.definition_fingerprint == mapping.definition_fingerprint
            and record.normalization_policy_id == mapping.normalization_policy_id
            and record.analyzer_fingerprint == analyzer[7:]
            and len(record.rows) == part.row_count
        )
        _check(
            tuple(
                (r.ordinal, r.partition_row, r.chunk_id, r.representation_id, r.rendered_sha256)
                for r in record.rows
            )
            == tuple(
                (r.ordinal, r.partition_row, r.chunk_id, r.representation_id, r.rendered_sha256)
                for r in partition_rows
            )
        )
        # The retained citation data stays under explicit aggregate
        # limits: the cumulative characters are checked before
        # encoding each row and the cumulative UTF-8 bytes before the
        # partition is retained.
        for bound in value.bound_rows:
            text = bound.rendered_text
            total_chars += len(text)
            _check(total_chars <= _MAX_ENRICHED_CHARS)
            total_bytes += len(text.encode("utf-8", "strict"))
            _check(total_bytes <= _MAX_ENRICHED_RENDERED_BYTES)
        partitions.append(
            BoundEnrichedPartition(
                part.partition_id,
                part.row_map_sha256,
                value.dense,
                value.lexical_bytes,
                value.lexical_sha256,
                value.rows,
                value.bound_rows,
                value.owner_evidence,
            )
        )
    deadline()
    return BoundEnrichedSnapshotData(
        core.snapshot_id, core_bytes, mapping, membership, tuple(partitions)
    )
