"""Construct unqualified snapshot DATA files from borrowed source stores.

The public raw entry and its returned bytes stay raw-specific and
byte-stable, with the separate fresh whole-file validation of
``raw_snapshot_files.validate_files``.  The fixed private enriched
entry builds a canonical in-memory staged candidate from the exact
selected enriched row map, the actual verified partition projections
and the freshly reloaded original-backed source membership: the same
bounded query-context admission, canonical manifest construction,
descriptor order/size/digest accounting and deterministic file naming
where identical, the exact enriched role schemas, the existing
normalized FP32 dense schema and the actual admitted exact subset
digests.  The candidate manifest encodes validation state unproven
with a null validator fingerprint and the existing qualification
limit; the independent whole-file validator must revalidate the
candidate before any future publication, and the later final
publication identity remains a separate proof stage.  Neither entry
publishes, selects or qualifies anything.
"""

from dataclasses import dataclass
import hashlib
import json
import re
import time

from . import (
    derived_store,
    enriched_snapshot_partitions,
    raw_snapshot_dense,
    raw_snapshot_files,
    raw_snapshot_lexical,
    raw_snapshot_manifest,
    raw_snapshot_membership,
    raw_snapshot_rows,
    technical_analyzer,
)
from .source_admission import OriginalStore


class SnapshotBuildError(ValueError):
    """Content-free snapshot construction refusal."""


@dataclass(frozen=True, slots=True)
class BuiltSnapshotFiles:
    core_bytes: bytes
    files: tuple[tuple[str, bytes], ...]
    snapshot_id: str
    row_count: int
    partition_count: int
    member_count: int
    validation_policy_fingerprint: str
    execution_origin: str = "SUPPLIED_UNVERIFIED"
    qualification: str = "NOT_QUALIFIED"


def _json(value):
    return json.dumps(
        value, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False
    ).encode("ascii")


_POLICY = dict(
    schema=1,
    kind="slaif-raw-snapshot-build-validation-policy-v1",
    core_schema="slaif-raw-snapshot-core-v1",
    row_map_schema="slaif-raw-row-map-v1",
    membership_schema="slaif-raw-source-membership-v1",
    dense_schema="slaif-normalized-fp32le-d1024-npy-v1",
    lexical_schema="slaif-raw-lexical-terms-v1",
    validator="raw_snapshot_files.validate_files-v1",
    qualification="NOT_QUALIFIED",
)
VALIDATION_POLICY_FINGERPRINT = hashlib.sha256(_json(_POLICY)).hexdigest()


def _check(value):
    if not value:
        raise ValueError


def _hex(value, prefix=""):
    _check(type(value) is str and re.fullmatch(re.escape(prefix) + r"[0-9a-f]{64}", value))


def _ids(value, limit, prefix):
    _check(type(value) is tuple and len(value) <= limit)
    for item in value:
        _hex(item, prefix)
    _check(tuple(sorted(set(value))) == value)


def _context(data, kind):
    _check(type(data) is bytes and 0 < len(data) <= 4096)

    def pairs(items):
        result = {}
        for k, v in items:
            _check(k not in result)
            result[k] = v
        return result

    def reject(_):
        raise ValueError

    obj = json.loads(
        data.decode("ascii"), object_pairs_hook=pairs, parse_float=reject, parse_constant=reject
    )
    _check(
        type(obj) is dict
        and set(obj)
        == {
            "schema",
            "kind",
            "space_id",
            "definition_fingerprint",
            "query_policy_fingerprint",
            "query_execution_fingerprint",
            "precision_qualification_ref",
        }
        and _json(obj) == data
    )
    _check(type(obj["schema"]) is int and obj["schema"] == 1 and obj["kind"] == kind)
    for k in ("space_id", "query_policy_fingerprint", "query_execution_fingerprint"):
        _hex(obj[k])
    _hex(obj["definition_fingerprint"], "sha256:")
    if obj["precision_qualification_ref"] is not None:
        _hex(obj["precision_qualification_ref"], "sha256:")
    return obj


def _deadline_scope(deadline_ms):
    """The shared bounded elapsed deadline for both file families."""
    start = time.monotonic()
    _check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
    end = start + deadline_ms / 1000

    def deadline():
        _check(time.monotonic() < end)

    deadline()
    return deadline


def _admit_mapping(originals, derived, data, ids, withdrawn, query, kind, parse, deadline):
    """The shared bounded entry, query-context and mapping admission for
    both file families; the variant's fixed context kind and row-map
    parser are explicit arguments."""
    deadline()
    _check(type(originals) is OriginalStore and type(derived) is derived_store.Store)
    _check(type(data) is bytes and type(query) is bytes)
    _ids(ids, 128, "")
    _ids(withdrawn, 1024, "sha256:")
    context = _context(query, kind)
    deadline()
    mapping = parse(data)
    deadline()
    _check(
        context["space_id"] == mapping.space_id
        and context["definition_fingerprint"] == mapping.definition_fingerprint
    )
    _check(len({(r.bundle_container_id, r.batch_container_id) for r in mapping.rows}) <= 128)
    _check({r.bundle_container_id for r in mapping.rows} <= set(ids))
    return context, mapping


class _StagedFiles:
    """Bounded descriptor order/size/digest accounting shared by both
    file families: each payload is admitted only under its role limit
    and the running family total limit, descriptors accumulate in
    addition order and the emitted files are the exact admitted
    payloads."""

    def __init__(self, deadline, max_files=258, max_total_bytes=96 * 1048576):
        self._deadline = deadline
        self._max_files = max_files
        self._max_total_bytes = max_total_bytes
        self._total = 0
        self._payloads = []
        self._descriptors = []

    def add(self, path, role, schema, blob, limit):
        self._deadline()
        _check(
            type(blob) is bytes
            and len(blob) <= limit
            and len(self._payloads) < self._max_files
        )
        self._total += len(blob)
        _check(self._total <= self._max_total_bytes)
        digest = hashlib.sha256(blob).hexdigest()
        self._deadline()
        self._payloads.append((path, blob))
        self._descriptors.append(
            dict(path=path, role=role, schema=schema, bytes=len(blob), sha256=digest)
        )

    @property
    def descriptors(self):
        return sorted(self._descriptors, key=lambda d: d["path"])

    def files(self):
        return tuple(sorted(self._payloads))


def _analyzer_block():
    """The compiled analyzer identity and its fixed family record."""
    analyzer = technical_analyzer.analyzer_id(technical_analyzer.Policy())
    _hex(analyzer, "sha256:")
    return dict(
        fingerprint=analyzer[7:],
        backend="bm25s-lucene",
        bm25s_version="0.2.14",
        numpy_version="2.5.4",
        scipy_version="1.18.1",
    )


def _active_revisions(member, withdrawn):
    """The shared active-revision derivation and withdrawn conflict refusal."""
    active = sorted(e.revision_id for e in member.entries)
    _check(not set(active) & set(withdrawn))
    return active


def _core_record(
    kind,
    representation,
    analyzer,
    mapping,
    context,
    active,
    withdrawn,
    files,
    partitions,
    validation,
):
    """The shared canonical core record; each family keeps its fixed
    kind, representation and validation state explicit at the call
    site."""
    return dict(
        schema=1,
        kind=kind,
        representation=representation,
        embedding=dict(
            space_id=mapping.space_id,
            definition_fingerprint=mapping.definition_fingerprint,
            query_policy_fingerprint=context["query_policy_fingerprint"],
            query_execution_fingerprint=context["query_execution_fingerprint"],
            corpus_execution_fingerprints=sorted({r.execution_fingerprint for r in mapping.rows}),
            normalization_policy_id=mapping.normalization_policy_id,
            precision_qualification_ref=context["precision_qualification_ref"],
        ),
        analyzer=analyzer,
        chunk_policy_fingerprint=mapping.chunk_policy_fingerprint,
        representation_policy_fingerprint=mapping.representation_policy_fingerprint,
        sources=dict(active_revisions=active, withdrawn_revisions=list(withdrawn)),
        row_count=len(mapping.rows),
        row_map_path="map",
        membership_path="members",
        files=files,
        partitions=partitions,
        validation=validation,
    )


def _sealed_core(core, staged, parse, deadline):
    """The shared canonical core sealing: the exact core bytes, the
    emitted files and the declared-to-emitted file identity; returns
    ``(core_bytes, files, candidate_id)``."""
    core_bytes = _json(core)
    _check(len(core_bytes) <= 262144)
    files = staged.files()
    deadline()
    manifest = parse(core_bytes)
    deadline()
    candidate_id = "sha256:" + hashlib.sha256(core_bytes).hexdigest()
    _check(manifest.snapshot_id == candidate_id)
    _check(
        tuple((d.path, d.bytes, d.sha256) for d in manifest.files)
        == tuple((p, len(b), hashlib.sha256(b).hexdigest()) for p, b in files)
    )
    return core_bytes, files, candidate_id


def build(
    originals,
    derived,
    row_map_bytes,
    active_bundle_ids,
    withdrawn_revisions,
    query_context_bytes,
    *,
    deadline_ms=30000,
):
    """Build and independently validate selected DATA; never publish or qualify it."""
    try:
        return _build(
            originals,
            derived,
            row_map_bytes,
            active_bundle_ids,
            withdrawn_revisions,
            query_context_bytes,
            deadline_ms,
        )
    except Exception:
        raise SnapshotBuildError("snapshot construction refused") from None


def _build(originals, derived, data, ids, withdrawn, query, deadline_ms):
    deadline = _deadline_scope(deadline_ms)
    context, mapping = _admit_mapping(
        originals,
        derived,
        data,
        ids,
        withdrawn,
        query,
        _RAW_QUERY_CONTEXT_KIND,
        raw_snapshot_rows.parse,
        deadline,
    )
    member = raw_snapshot_membership.build(originals, derived, data, ids, withdrawn)
    deadline()
    active = _active_revisions(member, withdrawn)
    analyzer = _analyzer_block()
    staged = _StagedFiles(deadline)
    staged.add("map", "row_map", "slaif-raw-row-map-v1", data, 16 * 1048576)
    staged.add(
        "members",
        "source_membership",
        "slaif-raw-source-membership-v1",
        member.membership_bytes,
        8 * 1048576,
    )
    parts = []
    for i, (part, digest) in enumerate(sorted(mapping.partition_hashes)):
        deadline()
        dense = raw_snapshot_dense.build_partition(originals, derived, data, part)
        deadline()
        staged.add(
            f"z/{i}dense",
            "dense",
            "slaif-normalized-fp32le-d1024-npy-v1",
            dense.container_bytes,
            raw_snapshot_dense.POLICY.max_bytes,
        )
        del dense
        deadline()
        terms = raw_snapshot_lexical.build_partition(originals, derived, data, part)
        deadline()
        staged.add(
            f"z/{i}terms", "lexical_terms", "slaif-raw-lexical-terms-v1", terms, 16 * 1048576
        )
        del terms
        parts.append(
            dict(
                partition_id=part,
                row_count=sum(r.partition_id == part for r in mapping.rows),
                row_map_sha256=digest,
                dense_path=f"z/{i}dense",
                lexical_path=f"z/{i}terms",
            )
        )
    core = _core_record(
        "slaif-raw-snapshot-core-v1",
        "raw",
        analyzer,
        mapping,
        context,
        active,
        withdrawn,
        staged.descriptors,
        parts,
        dict(state="passed", validator_fingerprint=VALIDATION_POLICY_FINGERPRINT),
    )
    core_bytes, files, snapshot_id = _sealed_core(
        core, staged, raw_snapshot_manifest.parse, deadline
    )
    bound = raw_snapshot_files.validate_files(originals, derived, core_bytes, files)
    deadline()
    _check(bound.snapshot_id == snapshot_id and bound.core_bytes == core_bytes)
    result = BuiltSnapshotFiles(
        core_bytes,
        files,
        snapshot_id,
        len(mapping.rows),
        len(parts),
        len(member.entries),
        VALIDATION_POLICY_FINGERPRINT,
    )
    del bound
    deadline()
    return result


_RAW_QUERY_CONTEXT_KIND = "slaif-raw-snapshot-query-context-v1"
_ENRICHED_QUERY_CONTEXT_KIND = "slaif-enriched-snapshot-query-context-v1"


@dataclass(frozen=True, slots=True)
class BuiltEnrichedSnapshotFiles:
    """One canonical in-memory enriched staged candidate; not admitted.

    ``core_bytes`` is the exact enriched core with validation state
    unproven and a null validator fingerprint, ``files`` the staged
    (path, bytes) payloads and ``candidate_id`` is derived from those
    exact core bytes.  The independent whole-file validator and the
    later final publication identity remain separate proof stages:
    this value is staged in memory only, is not a persisted format and
    confers no authority to admit, publish or qualify an enriched
    snapshot.
    """

    core_bytes: bytes
    files: tuple[tuple[str, bytes], ...]
    candidate_id: str
    row_count: int
    partition_count: int
    member_count: int
    validation_state: str = "unproven"
    validator_fingerprint: None = None
    execution_origin: str = "VERIFIED_EXISTING_COMPLETE"
    qualification: str = "NOT_QUALIFIED"


def build_enriched(
    originals,
    derived,
    row_map_bytes,
    active_bundle_ids,
    withdrawn_revisions,
    query_context_bytes,
    *,
    owners,
    grants,
    restrictions,
    template_id,
    policy,
    runtime=None,
    policy_observation=None,
    deadline_ms=30000,
):
    """Build a canonical in-memory enriched staged candidate; never qualify it.

    The exact enriched row map and the trusted local owner inventory
    are selected under the current reader and policy gate; every
    selected row is bound through the fixed verified partition route
    (the journal's fixed existing-COMPLETE verification path is the
    only owner path and the journal is never initialized or modified).
    The actual ordered per-row owner observations build the fresh
    original-backed enriched membership with precisely those
    ordinal/job/plan/member values, including an explicitly selected
    original with no enriched row.  No caller-supplied rendered text,
    vector, membership reference, digest or staged file grants
    authority, and no journal path, builder or accepted object is
    serialized.  The staged manifest encodes validation state unproven
    with a null validator fingerprint and the existing qualification
    limit; the separate whole-file validator must revalidate this
    candidate before any future publication.
    """
    try:
        return _build_enriched_stage(
            originals,
            derived,
            row_map_bytes,
            active_bundle_ids,
            withdrawn_revisions,
            query_context_bytes,
            owners,
            grants,
            restrictions,
            template_id,
            policy,
            runtime,
            policy_observation,
            deadline_ms,
        )
    except Exception:
        raise SnapshotBuildError("snapshot construction refused") from None


def _build_enriched_stage(
    originals,
    derived,
    data,
    ids,
    withdrawn,
    query,
    owners,
    grants,
    restrictions,
    template_id,
    policy,
    runtime,
    policy_observation,
    deadline_ms,
):
    deadline = _deadline_scope(deadline_ms)
    context, mapping = _admit_mapping(
        originals,
        derived,
        data,
        ids,
        withdrawn,
        query,
        _ENRICHED_QUERY_CONTEXT_KIND,
        raw_snapshot_rows._parse_enriched,
        deadline,
    )
    deadline()
    # The trusted local owner inventory covers the selected targets of
    # the whole map as a bijection; the wire carries no path and none
    # is derived from it.  The declarations confer no authority: the
    # fixed verified owner route is the only annotation authority.
    _check(type(owners) is tuple and len(owners) == len(mapping.rows))
    for declaration in owners:
        _check(type(declaration) is enriched_snapshot_partitions.OwnerDeclaration)
    declared_chunks = [d.chunk_id for d in owners]
    _check(len(set(declared_chunks)) == len(declared_chunks))
    _check(set(declared_chunks) == {r.chunk_id for r in mapping.rows})
    by_chunk = {d.chunk_id: d for d in owners}
    deadline()
    staged = _StagedFiles(deadline)
    references = []
    parts = []

    for i, (part, subset_sha) in enumerate(sorted(mapping.partition_hashes)):
        # The existing fixed verified partition route for the selected
        # rows: the exact private enriched wire subset, the actual
        # original-backed source and scope verification, the stored
        # positional vectors, the count-free verified render and both
        # projections, plus the bounded per-row verified owner
        # observations in the wire row order.
        selected = tuple(r for r in mapping.rows if r.partition_id == part)
        verified = enriched_snapshot_partitions.load_verified_enriched_partition(
            originals,
            derived,
            data,
            part,
            owners=tuple(by_chunk[r.chunk_id] for r in selected),
            grants=grants,
            restrictions=restrictions,
            template_id=template_id,
            policy=policy,
            space_id=mapping.space_id,
            definition_fingerprint=mapping.definition_fingerprint,
            runtime=runtime,
            policy_observation=policy_observation,
        )
        deadline()
        # The actually admitted exact subset digest and the actual
        # ordered per-row owner observations captured in the wire row
        # order (each observation matched to the exact partition row's
        # ordinal).
        _check(verified.subset_sha256 == subset_sha)
        _check(len(verified.owner_evidence) == len(selected))
        for row, observation in zip(selected, verified.owner_evidence):
            references.append(
                (
                    row.ordinal,
                    observation.job_id,
                    observation.plan_sha256,
                    observation.accepted_member_sha256,
                )
            )
        # Retain only this partition's two staged payloads and the
        # owner digests; release its transient full row and render
        # evidence before deriving the next partition.
        dense_bytes = verified.dense.container_bytes
        terms_bytes = verified.lexical_bytes
        del verified
        staged.add(
            f"z/{i}dense",
            "dense",
            "slaif-normalized-fp32le-d1024-npy-v1",
            dense_bytes,
            raw_snapshot_dense.POLICY.max_bytes,
        )
        del dense_bytes
        deadline()
        staged.add(
            f"z/{i}terms",
            "lexical_terms",
            "slaif-enriched-lexical-terms-v1",
            terms_bytes,
            16 * 1048576,
        )
        del terms_bytes
        parts.append(
            dict(
                partition_id=part,
                row_count=len(selected),
                row_map_sha256=subset_sha,
                dense_path=f"z/{i}dense",
                lexical_path=f"z/{i}terms",
            )
        )
    staged.add("map", "row_map", "slaif-enriched-row-map-v1", data, 16 * 1048576)
    references.sort()
    _check(tuple(v[0] for v in references) == tuple(range(len(mapping.rows))))
    member = raw_snapshot_membership._build_enriched(
        originals,
        derived,
        data,
        ids,
        withdrawn,
        tuple(raw_snapshot_membership.OwnerReference(*value) for value in references),
    )
    deadline()
    staged.add(
        "members",
        "source_membership",
        "slaif-enriched-source-membership-v1",
        member.membership_bytes,
        8 * 1048576,
    )
    active = _active_revisions(member, withdrawn)
    analyzer = _analyzer_block()
    core = _core_record(
        "slaif-enriched-snapshot-core-v1",
        "enriched",
        analyzer,
        mapping,
        context,
        active,
        withdrawn,
        staged.descriptors,
        parts,
        dict(state="unproven", validator_fingerprint=None),
    )
    core_bytes, files, candidate_id = _sealed_core(
        core, staged, raw_snapshot_manifest._parse_enriched, deadline
    )
    result = BuiltEnrichedSnapshotFiles(
        core_bytes,
        files,
        candidate_id,
        len(mapping.rows),
        len(parts),
        len(member.entries),
    )
    deadline()
    return result
