"""Immutable unexecuted enriched embedding batch plans (private internal seam).

Composes the verified owner-to-render adapter
(``enriched_retrieval._owned_enriched_render``) with the verified counted-row
projection (``embedding_batch_plan._project_enriched_counted_row``) and the
canonical plan/spec assembly, producing an immutable, unexecuted enriched
batch plan from an exact validated original bundle.

Each exact owner request is bound to the revalidated bundle's exact admitted
revision and full target value (including the original fragments and
coordinates) before any count; the private authoritative rendering route
then uses that validated row, the original source and the current reader
policy, together with the request's current annotation runtime declaration
and bounded current-policy observation.  The representation's identity --
including the canonical verified accepted-member digest the exact owner's
re-encoding produced -- is the only annotation binding retained in the plan,
and the enriched scope remains the restrictive owner scope.  The exact
enriched and batch policies are bound into the dependencies under a pinned
distinct policy identity.

Authority: only the owner gate verified inside the live handoff context is
authority for an accepted annotation; no accepted record, caller-provided
digest or detached rendered-text input enters this module.  Both the trusted
internal caller and the live-owner path remain preconditions.  No production
caller exists in this local candidate: no encoder dispatch, batch
publication, snapshot, GPU, CLI or deployment change is added, no
persistent authority carrier is invented, and one live annotation ownership
is held at a time, sequentially.  A later dispatch/reload must re-establish
current trusted admission.  DHA NONE.
"""

from dataclasses import asdict, dataclass
import json
from pathlib import Path

from . import context_generation
from . import derived_store
from . import embedding_batch_plan
from . import embedding_space
from . import embedding_vectors
from . import enriched_retrieval
from . import ingestion_bundle
from . import provenance_records
from . import retrieval_representation
from . import schema
from .source_admission import Revision

Prepared = embedding_batch_plan.Prepared
_path = embedding_batch_plan._path
_unprefix = embedding_batch_plan._unprefix
_PLAN_BYTES = 131072


class PlanError(embedding_batch_plan.PlanError):
    """A content-free refusal of the entire enriched plan."""


@dataclass(frozen=True)
class OwnerRequest:
    """One exact owner request: the admitted original and its handoff target.

    The caller owns the derived store's lifetime; the builder consumes the
    request through the live owner path one request at a time.
    """

    journal_root: object
    plan_bytes: bytes
    builder: context_generation.ParentRequestBuilder
    original: Revision
    registry: provenance_records.Registry
    approved_blocks: tuple
    target: provenance_records.Chunk
    grants: provenance_records.Grants
    restrictions: object
    template_id: str
    policy: str
    #: Current annotation runtime declaration (a digest); None normalizes to
    #: the bound plan's absent runtime.  Kept separate from the native
    #: tokenizer runtime supplied to the plan build.
    runtime: object
    #: Bounded zero-argument current-policy observation, or None (the
    #: adapter default: the supplied current policy).
    policy_observation: object
    store: derived_store.Store


def _preflight_enriched(
    store,
    metadata,
    members,
    ids,
    manifest,
    root,
    d,
    t,
    expected,
    runtime,
    purpose,
    enriched,
    bp,
    requests,
):
    embedding_batch_plan._preflight(
        store,
        metadata,
        members,
        ids,
        manifest,
        root,
        d,
        t,
        expected,
        runtime,
        purpose,
        retrieval_representation.Policy(),
        bp,
    )
    # The request container and its exact cardinality are bound before
    # any request is iterated; individual block admission is the
    # verified owner preflight's job on the actual route.
    if (
        type(enriched) is not retrieval_representation.EnrichedPolicy
        or type(enriched.max_tokens) is not int
        or not 1 <= enriched.max_tokens <= 1024
        or type(enriched.version) is not str
        or enriched.version != "enriched-v1"
        or type(enriched.separator) is not str
        or enriched.separator != "\n\n"
        or type(enriched.max_codepoints) is not int
        or enriched.max_codepoints != 100000
        or type(enriched.max_request_bytes) is not int
        or enriched.max_request_bytes != 200000
        or type(requests) is not tuple
        or not 1 <= len(requests)
        or len(requests) != len(ids)
    ):
        raise ValueError
    for request in requests:
        if (
            type(request) is not OwnerRequest
            or type(request.journal_root) is not type(Path())
            or not _path(request.journal_root)
            or type(request.plan_bytes) is not bytes
            or not 1 <= len(request.plan_bytes) <= _PLAN_BYTES
            or type(request.builder) is not context_generation.ParentRequestBuilder
            or type(request.original) is not Revision
            or type(request.registry) is not provenance_records.Registry
            or type(request.approved_blocks) is not tuple
            or not request.approved_blocks
            or type(request.target) is not provenance_records.Chunk
            or type(request.grants) is not provenance_records.Grants
            or (
                request.restrictions is not None
                and type(request.restrictions) is not provenance_records.Restrictions
            )
            or type(request.template_id) is not str
            or not 1 <= len(request.template_id) <= 128
            or not _unprefix(request.policy)
            or (
                request.runtime is not None
                and (type(request.runtime) is not str or not _unprefix(request.runtime))
            )
            or (request.policy_observation is not None and not callable(request.policy_observation))
            or type(request.store) is not derived_store.Store
        ):
            raise ValueError


def _bind_request(request, index, ids, validated):
    """Bind the exact admitted bundle revision and the full target value to
    one exact owner request before any count; the original bytes stay fixed.

    The full target value includes the original fragments and coordinates,
    not just the heading path and text.  The validated bundle row is the
    row used for the owner call.
    """
    target = request.target
    chunk_id = ids[index]
    if (
        request.original.model_dump(mode="json") != validated.revision.model_dump(mode="json")
        or target.revision_id != validated.revision.revision_id
        or target.chunk_id != chunk_id
    ):
        raise ValueError
    matches = [c for c in validated.chunks if c.chunk_id == chunk_id]
    if len(matches) != 1:
        raise ValueError
    chunk = matches[0]
    if target.model_dump(mode="json") != chunk.model_dump(mode="json"):
        raise ValueError
    return chunk


def _wire_bytes(text):
    """The exact pinned count-request wire length of the enriched seam."""
    return (
        len(
            json.dumps(
                {
                    "text": text,
                    "pair": None,
                    "nonce": "0" * 32,
                    "role": "bge_representation",
                    "artifact": 0,
                },
                ensure_ascii=True,
                separators=(",", ":"),
            ).encode("utf-8")
        )
        + 1
    )


def _enriched_policy_fingerprint(enriched, bp):
    """The reviewed enriched representation policy formula, unprefixed."""
    return _unprefix(
        schema.fingerprint(
            {
                "kind": "embedding-enriched-representation-policy-v1",
                "enriched_policy": asdict(enriched),
                "batch_policy": asdict(bp),
            }
        )
    )


def build(
    original_store,
    bundle_metadata_bytes,
    bundle_members,
    chunk_ids,
    manifest_bytes,
    artifact_root,
    embedding_definition,
    tokenizer_definition,
    expected_inventory_id,
    runtime,
    *,
    requests,
    purpose="prepare",
    enriched_policy=None,
    batch_policy=None,
):
    """Revalidate source and artifacts and return an immutable, unexecuted
    enriched plan."""
    try:
        enriched = (
            retrieval_representation.EnrichedPolicy()
            if enriched_policy is None
            else enriched_policy
        )
        bp = retrieval_representation.BatchPolicy() if batch_policy is None else batch_policy
        _preflight_enriched(
            original_store,
            bundle_metadata_bytes,
            bundle_members,
            chunk_ids,
            manifest_bytes,
            artifact_root,
            embedding_definition,
            tokenizer_definition,
            expected_inventory_id,
            runtime,
            purpose,
            enriched,
            bp,
            requests,
        )
        validated = ingestion_bundle.validate(original_store, bundle_metadata_bytes, bundle_members)
        space = embedding_space.admit(
            manifest_bytes,
            artifact_root,
            embedding_definition,
            tokenizer_definition,
            expected_inventory_id,
        )
        if (
            type(space) is not embedding_space.AdmittedSpace
            or space.inventory_id != expected_inventory_id
            or space.tokenizer_sha256 != tokenizer_definition.sha256
            or space.preprocessing != tokenizer_definition.preprocessing
            or space.definition_fingerprint != embedding_definition.fingerprint()
        ):
            raise ValueError
        # Every exact owner request is bound to the selected ordered source
        # and chunk values before any planning or rendering.
        chunks = [
            _bind_request(request, index, chunk_ids, validated)
            for index, request in enumerate(requests)
        ]
        rows = []
        texts = []
        total_chars = total_wire = 0
        for index, request in enumerate(requests):
            chunk = chunks[index]
            # The private authoritative rendering route: one live annotation
            # ownership at a time, using the validated row, the original
            # source, the current reader policy and the request's current
            # annotation runtime and policy observation declarations.
            rep = enriched_retrieval._owned_enriched_render(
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
                definition=tokenizer_definition,
                native_runtime=runtime,
                enriched_policy=enriched,
            )
            if (
                type(rep) is not retrieval_representation.EnrichedRepresentation
                or rep.revision_id != chunk.revision_id
                or rep.extraction_id != chunk.extraction_id
                or rep.chunk_id != chunk.chunk_id
                or rep.source != validated.revision.source
                or rep.scope != request.registry.bind_chunk(chunk)
            ):
                raise ValueError
            row, text = embedding_batch_plan._project_enriched_counted_row(
                rep,
                chunk.chunk_id,
                enriched,
                space,
                tokenizer_definition,
                embedding_definition,
                rep.representation_id,
            )
            rows.append(row)
            texts.append(text)
            total_chars += len(text)
            total_wire += _wire_bytes(text)
            if total_chars > bp.max_total_codepoints or total_wire > bp.max_total_request_bytes:
                raise ValueError
        dependencies = dict(
            space_id=space.space_id,
            inventory_id=space.inventory_id,
            definition_fingerprint=_unprefix(space.definition_fingerprint),
            execution_fingerprint=_unprefix(
                schema.EmbeddingExecution(
                    definition=embedding_definition, device="cpu", dtype="fp32"
                ).fingerprint()
            ),
            tokenizer_sha256=space.tokenizer_sha256,
            normalization_policy_id=embedding_vectors.POLICY_ID,
            representation_policy_fingerprint=_enriched_policy_fingerprint(enriched, bp),
        )
        return embedding_batch_plan._assemble(purpose, dependencies, rows, texts)
    except Exception:
        raise PlanError("enriched batch plan refused") from None
