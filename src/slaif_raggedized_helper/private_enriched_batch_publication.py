"""Publish approved, already produced enriched batches on the same host.

The trusted caller supplies the existing open stores, the approved snapshot
root, active bundle roster and withdrawals, the checked current owner
declarations and scope, and the current annotation policy and observation.
The caller supplies each producer result and a query result
actually observed from the intended resident CPU encoder. These result objects
carry identities. Fresh store reads and the existing owner and publication
checks establish the evidence used for publication.

Preparation and construction share a cooperative elapsed-time budget. The
existing constructor owns publication and its uncertainty; the caller must
reconcile an uncertain outcome. This entry leaves selection to the operator.
The separate CPU and GPU execution identities describe provenance. Precision
parity and runtime, hardware, serving and retrieval qualification remain
unestablished.
"""

import hashlib
import json
import time

from . import (
    cpu_execution_contract,
    derived_store,
    embedding_batch_plan,
    embedding_batch_store,
    enriched_snapshot_partitions,
    gpu_embedding_producer,
    ingestion_store,
    isolated_gpu_embedding,
    provenance_records,
    query_embedding,
    raw_snapshot_construction as construction,
    raw_snapshot_file_builder as files,
    raw_snapshot_publication as publication,
    raw_snapshot_row_builder as row_builder,
    schema,
)
from .source_admission import OriginalStore


class PreparationRefused(ValueError):
    """Fixed content-free refusal before construction."""


def _batch_metadata(derived, produced):
    if (
        type(produced) is not gpu_embedding_producer.Result
        or type(produced.batch) is not embedding_batch_store.ValidatedBatch
        or type(produced.reused) is not bool
        or type(produced.batch.metadata) is not bytes
    ):
        raise ValueError
    batch_id = produced.batch.container_id
    files._hex(batch_id)
    files._hex(produced.output_ref, "sha256:")
    files._hex(produced.job_id, "sha256:")
    files._hex(produced.execution_fingerprint)
    fresh = embedding_batch_store.load(derived, batch_id, produced.metadata)
    if (
        produced.output_ref != "sha256:" + fresh.container_id
        or produced.batch.metadata != fresh.metadata
        or type(produced.batch.row_ids) is not tuple
        or produced.batch.row_ids != fresh.row_ids
    ):
        raise ValueError

    metadata = embedding_batch_store._metadata(fresh.metadata)
    dependencies = metadata["dependencies"]
    isolated_gpu_embedding.validate_record(
        produced.execution_record, produced.native_runtime_record
    )
    execution = json.loads(produced.execution_record)
    if (
        hashlib.sha256(produced.execution_record).hexdigest() != produced.execution_fingerprint
        or produced.execution_fingerprint != dependencies["execution_fingerprint"]
        or execution["space_id"] != dependencies["space_id"]
        or execution["definition_fingerprint"] != "sha256:" + dependencies["definition_fingerprint"]
        or execution["worker"]["record"]["inventory_id"] != dependencies["inventory_id"]
        or execution["native"]["artifact_sha256"] != dependencies["tokenizer_sha256"]
    ):
        raise ValueError
    # The producer's supported job purposes have distinct canonical IDs.
    # Durable batch rows and dependencies supply the inputs to the existing plan contract.
    if not any(
        embedding_batch_plan._assemble(purpose, dependencies, metadata["rows"], ()).spec.job_id
        == produced.job_id
        for purpose in ("prepare", "evaluate")
    ):
        raise ValueError
    return fresh.container_id, metadata


def _query_context(query, declaration, dependencies):
    files._hex(query.execution_fingerprint, "sha256:")
    cpu = cpu_execution_contract._validate(query.execution_record)
    if (
        type(query.space_id) is not str
        or query.space_id != cpu["space"]
        or query.space_id != declaration["space_id"]
        or type(query.definition_fingerprint) is not str
        or query.definition_fingerprint != cpu["definition"]
        or query.definition_fingerprint != declaration["definition_fingerprint"]
        or cpu["native"]["artifact_sha256"] != dependencies["tokenizer_sha256"]
        or type(query.intended_execution_fingerprint) is not str
        or query.intended_execution_fingerprint
        != schema.fingerprint(
            dict(
                version=schema.FINGERPRINT_VERSION,
                kind="embedding-execution",
                space=cpu["definition"],
                device="cpu",
                dtype="fp32",
            )
        )
        or query.execution_fingerprint
        != schema.fingerprint({"kind": "isolated-cpu-embedding-execution-v2", **cpu})
        or type(query.query_policy_id) is not str
        or query.query_policy_id != query_embedding.POLICY_ID
        or type(query.payload) is not bytes
        or len(query.payload) != 4096
        or type(query.payload_sha256) is not str
        or hashlib.sha256(query.payload).hexdigest() != query.payload_sha256
    ):
        raise ValueError
    return files._json(
        dict(
            schema=1,
            kind=files._ENRICHED_QUERY_CONTEXT_KIND,
            space_id=query.space_id,
            definition_fingerprint=query.definition_fingerprint,
            query_policy_fingerprint=query.query_policy_id,
            query_execution_fingerprint=query.execution_fingerprint[7:],
            precision_qualification_ref=None,
        )
    )


def _prepare_group(originals, derived, bundle_id, produced, owners, query, withdrawals, remaining):
    remaining()
    batch_id, metadata = _batch_metadata(derived, produced)
    remaining()
    bundle = ingestion_store.load(originals, derived, bundle_id)
    remaining()
    dependencies = metadata["dependencies"]
    definitions = json.loads(bundle.metadata_json)["chunking"]["definitions"]
    (tokenizer,) = (d for d in definitions if d["role"] == "bge_representation")
    if tokenizer["artifact_sha256"] != dependencies["tokenizer_sha256"]:
        raise ValueError
    chunks = {chunk.chunk_id: chunk for chunk in bundle.chunks}
    selected = tuple(chunks[row["chunk_id"]] for row in metadata["rows"])
    (chunk_policy,) = {chunk.policy_id for chunk in selected}
    files._hex(chunk_policy, "sha256:")
    if (
        len(owners) != len(selected)
        or {owner.chunk_id for owner in owners} != {chunk.chunk_id for chunk in selected}
        or bundle.revision.revision_id in withdrawals
    ):
        raise ValueError
    scope_hash = schema.fingerprint(
        dict(kind="embedding-source-scope-v1", scope=bundle.scope.model_dump(mode="json"))
    )[7:]
    declaration = dict(
        schema=1,
        kind=row_builder._ENRICHED_DECLARATION_KIND,
        space_id=dependencies["space_id"],
        definition_fingerprint="sha256:" + dependencies["definition_fingerprint"],
        representation_policy_fingerprint=dependencies["representation_policy_fingerprint"],
        chunk_policy_fingerprint=chunk_policy[7:],
        normalization_policy_id=dependencies["normalization_policy_id"],
    )
    declaration_bytes = row_builder._wire(declaration)
    header, _ = row_builder._admit_declaration(declaration_bytes, enriched=True)
    for chunk, record in zip(selected, metadata["rows"], strict=True):
        row_builder._check_record(chunk, record, bundle, header, scope_hash)
    return batch_id, (declaration_bytes, _query_context(query, declaration, dependencies))


def publish_enriched_batch(
    originals,
    derived,
    store_root,
    bundle_id,
    produced,
    query,
    *,
    active_bundle_ids,
    withdrawn_revisions,
    owners,
    grants,
    restrictions,
    template_id,
    policy,
    runtime=None,
    policy_observation=None,
    deadline_ms=120000,
):
    """Prepare canonical declarations and return the actual enriched construction result."""
    return _publish(
        originals,
        derived,
        store_root,
        ((bundle_id, produced, owners),),
        query,
        active_bundle_ids,
        withdrawn_revisions,
        grants,
        restrictions,
        template_id,
        policy,
        runtime,
        policy_observation,
        deadline_ms,
        exact_roster=False,
    )


def publish_enriched_corpus(
    originals,
    derived,
    store_root,
    groups,
    query,
    *,
    active_bundle_ids,
    withdrawn_revisions,
    grants,
    restrictions,
    template_id,
    policy,
    policy_observation,
    runtime=None,
    deadline_ms=120000,
):
    """Publish one local candidate from an explicitly approved roster.

    Each tuple entry is (bare bundle ID, producer result, owner declarations).
    The 1..128 distinct bundles must exactly cover the active roster, with
    at most 4096 stored rows in all. The batches share a declaration, the
    observed CPU query context, and the caller's current policy observer.
    The constructor verifies authority and publishes the candidate under
    the remaining preparation budget. Snapshot selection is separate.
    """
    return _publish(
        originals,
        derived,
        store_root,
        groups,
        query,
        active_bundle_ids,
        withdrawn_revisions,
        grants,
        restrictions,
        template_id,
        policy,
        runtime,
        policy_observation,
        deadline_ms,
        exact_roster=True,
    )


def _publish(
    originals,
    derived,
    store_root,
    groups,
    query,
    active_bundle_ids,
    withdrawn_revisions,
    grants,
    restrictions,
    template_id,
    policy,
    runtime,
    policy_observation,
    deadline_ms,
    *,
    exact_roster,
):
    try:
        if type(deadline_ms) is not int or not 1 <= deadline_ms <= 120000:
            raise ValueError
        end = time.monotonic() + deadline_ms / 1000

        def remaining():
            left = int((end - time.monotonic()) * 1000)
            if left < 1:
                raise ValueError
            return min(left, deadline_ms)

        if (
            type(originals) is not OriginalStore
            or type(derived) is not derived_store.Store
            or type(query) is not query_embedding.QueryEmbedding
            or type(groups) is not tuple
            or not 1 <= len(groups) <= 128
            or type(grants) is not provenance_records.Grants
            or (
                restrictions is not None
                and type(restrictions) is not provenance_records.Restrictions
            )
            or type(template_id) is not str
            or not 1 <= len(template_id) <= 128
            or (
                (exact_roster or policy_observation is not None)
                and not callable(policy_observation)
            )
        ):
            raise ValueError
        publication._path_check(store_root)
        files._ids(active_bundle_ids, 128, "")
        files._ids(withdrawn_revisions, 1024, "sha256:")
        files._hex(policy, "sha256:")
        if runtime is not None:
            files._hex(runtime, "sha256:")
        by_bundle = {}
        row_count = 0
        for group in groups:
            if type(group) is not tuple or len(group) != 3:
                raise ValueError
            bundle_id, produced, owners = group
            files._hex(bundle_id)
            if (
                bundle_id in by_bundle
                or bundle_id not in active_bundle_ids
                or type(owners) is not tuple
                or not 1 <= len(owners) <= 128
                or any(
                    type(owner) is not enriched_snapshot_partitions.OwnerDeclaration
                    for owner in owners
                )
            ):
                raise ValueError
            row_count += len(owners)
            if row_count > 4096:
                raise ValueError
            by_bundle[bundle_id] = (produced, owners)
        bundle_ids = tuple(sorted(by_bundle))
        if exact_roster and bundle_ids != active_bundle_ids:
            raise ValueError

        common = None
        pairs, matched_owners = [], []
        for bundle_id in bundle_ids:
            produced, owners = by_bundle[bundle_id]
            batch_id, identity = _prepare_group(
                originals,
                derived,
                bundle_id,
                produced,
                owners,
                query,
                withdrawn_revisions,
                remaining,
            )
            if common is not None and common != identity:
                raise ValueError
            common = identity
            pairs.append((bundle_id, batch_id))
            matched_owners.extend(owners)
        declaration_bytes, context_bytes = common
        deadline = remaining()
    except Exception:
        scope = "corpus" if exact_roster else "batch"
        raise PreparationRefused(f"enriched {scope} publication preparation refused") from None

    return construction.build_publish_enriched_data(
        originals,
        derived,
        store_root,
        declaration_bytes,
        tuple(pairs),
        active_bundle_ids,
        context_bytes,
        withdrawn_revisions,
        owners=tuple(matched_owners),
        grants=grants,
        restrictions=restrictions,
        template_id=template_id,
        policy=policy,
        runtime=runtime,
        policy_observation=policy_observation,
        deadline_ms=deadline,
    )
