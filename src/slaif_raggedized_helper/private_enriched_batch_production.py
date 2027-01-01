"""Produce one approved default enriched batch in a trusted offline process.

The caller holds the original and derived stores open, protects their roots
and the owner and embedding journals, and supplies current reader scope,
annotation policy observation and GPU batch authorization. The caller also
owns the GPU reservation and launch inputs. The producer owns its per-batch
resources and journal lifecycle. Its refusals and interruptions retain their
existing cleanup and reconciliation contracts.

Input is complete structured text or a fully native-text PDF. For PDF the
caller supplies a verified owner for each target, prepared with an independent
offline comparison pin. Production reopens the exact stored bundle and checks
its complete ordered blocks, native page coverage, dependency and owner binding
before the COMPLETE check. PDF extraction belongs to offline preparation.

The checked owner declarations can be passed with the result to
publish_enriched_batch. Publication rechecks the owners and requires a
current roster, withdrawals and a separately observed CPU query identity.
Snapshot selection, serving, real-model and hardware qualification, and
precision parity require separate evidence.
"""

from pathlib import Path

from . import (
    context_generation,
    context_worker,
    derived_store,
    embedding_batch_plan,
    enriched_embedding_batch_plan as enriched_plan,
    enriched_snapshot_partitions,
    gpu_embedding_producer,
    gpu_worker_protocol,
    ingestion_store,
    provenance_records as provenance,
)
from .source_admission import OriginalStore, Revision


class PreparationRefused(ValueError):
    """Fixed input-free refusal before the producer owns the batch."""


def _verify_complete(request, chunk, scope):
    with context_worker._owned_source_handoff_complete(
        request.journal_root,
        request.plan_bytes,
        request.builder,
        original=request.original,
        registry=request.registry,
        approved_blocks=request.approved_blocks,
        target=chunk,
        grants=request.grants,
        restrictions=request.restrictions,
        template_id=request.template_id,
        policy=request.policy,
        runtime=request.runtime,
        policy_observation=request.policy_observation,
        store=request.store,
    ) as owned:
        if owned.accepted.enriched_scope != scope:
            raise ValueError


def produce_enriched_batch(
    originals,
    derived,
    bundle_id,
    *,
    chunk_ids: tuple[str, ...],
    requests: tuple[enriched_plan.OwnerRequest, ...],
    grants: provenance.Grants,
    restrictions: provenance.Restrictions | None,
    template_id: str,
    policy: str,
    runtime: str | None,
    policy_observation,
    authorization_provider,
    manifest_bytes,
    artifact_root,
    embedding_definition,
    tokenizer_definition,
    expected_inventory_id,
    native_runtime,
    launch_inputs,
    reservation,
    journal_root,
) -> tuple[
    gpu_embedding_producer.Result, tuple[enriched_snapshot_partitions.OwnerDeclaration, ...]
]:
    """Return the producer result and matching declarations in caller-approved row order.

    Each request uses the shared grants, restrictions and observer objects
    and the same open derived store. The existing COMPLETE owner gate
    verifies each request before the producer starts its own lifecycle.
    """
    try:
        if (
            type(originals) is not OriginalStore
            or type(derived) is not derived_store.Store
            or type(chunk_ids) is not tuple
            or not 1 <= len(chunk_ids) <= 128
            or type(requests) is not tuple
            or len(requests) != len(chunk_ids)
            or type(grants) is not provenance.Grants
            or (restrictions is not None and type(restrictions) is not provenance.Restrictions)
            or type(template_id) is not str
            or not 1 <= len(template_id) <= 128
            or not callable(policy_observation)
            or not callable(authorization_provider)
        ):
            raise ValueError
        if (
            type(launch_inputs) is not gpu_embedding_producer.LaunchInputs
            or type(launch_inputs.wire_policy) is not gpu_worker_protocol.Policy
        ):
            raise ValueError
        max_rows = launch_inputs.wire_policy.max_rows
        if type(max_rows) is not int or not len(chunk_ids) <= max_rows <= 128:
            raise ValueError

        embedding_batch_plan._unprefix(policy)
        if runtime is not None:
            embedding_batch_plan._unprefix(runtime)
        for chunk_id in chunk_ids:
            embedding_batch_plan._unprefix(chunk_id)
        if len(set(chunk_ids)) != len(chunk_ids):
            raise ValueError

        bundle = ingestion_store.load(originals, derived, bundle_id)
        if (
            bundle.revision.source.processing_approved is not True
            or not provenance.reader_allows(bundle.scope, grants, restrictions)
        ):
            raise ValueError

        is_pdf = bundle.revision.source.media_type == "application/pdf"
        if is_pdf:
            if (
                bundle.adapter != "pdf_extraction"
                or bundle.coverage_kind != "pdf_pages"
                or bundle.status != "native_text"
                or not bundle.pages
                or not bundle.blocks
                or any(status != "native_text" for _, status in bundle.pages)
            ):
                raise ValueError
        elif bundle.adapter != "structured_text" or bundle.status != "complete_text":
            raise ValueError

        chunks = []
        for index, request in enumerate(requests):
            if (
                type(request) is not enriched_plan.OwnerRequest
                or type(request.original) is not Revision
                or type(request.target) is not provenance.Chunk
                or type(request.registry) is not provenance.Registry
                or type(request.approved_blocks) is not tuple
                or request.approved_blocks != bundle.blocks
                or type(request.journal_root) is not type(Path())
                or request.store is not derived
                or request.grants is not grants
                or request.restrictions is not restrictions
                or type(request.template_id) is not str
                or request.template_id != template_id
                or type(request.policy) is not str
                or request.policy != policy
                or type(request.runtime) is not type(runtime)
                or request.runtime != runtime
                or request.policy_observation is not policy_observation
            ):
                raise ValueError
            chunk = enriched_plan._bind_request(request, index, chunk_ids, bundle)
            if request.registry.bind_chunk(chunk) != bundle.scope:
                raise ValueError
            if is_pdf:
                builder = request.builder
                if (
                    type(builder) is not context_generation.ParentRequestBuilder
                    or not builder._matches_native_page(bundle.revision, bundle.blocks, chunk)
                    or builder._native_page.bundle_id != bundle_id
                    or builder._native_page.dependency != bundle.dependency
                ):
                    raise ValueError
            chunks.append(chunk)

        observed = policy_observation()
        if type(observed) is not str or observed != policy:
            raise ValueError
        for request, chunk in zip(requests, chunks, strict=True):
            _verify_complete(request, chunk, bundle.scope)
        owners = tuple(
            enriched_snapshot_partitions.OwnerDeclaration(
                chunk_id, request.journal_root, request.plan_bytes, request.builder
            )
            for chunk_id, request in zip(chunk_ids, requests, strict=True)
        )
    except Exception:
        raise PreparationRefused("enriched batch production preparation refused") from None

    produced = gpu_embedding_producer._produce_enriched(
        originals,
        bundle.metadata_json,
        bundle.members,
        chunk_ids,
        manifest_bytes,
        artifact_root,
        embedding_definition,
        tokenizer_definition,
        expected_inventory_id,
        native_runtime,
        launch_inputs,
        reservation,
        derived,
        journal_root,
        authorization_provider,
        requests=requests,
    )
    return produced, owners
