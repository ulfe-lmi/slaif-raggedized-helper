"""Fresh owner-bound enriched stored-row correspondence (private internal seam).

Freshly binds one enriched row to the actual original bundle, the live
accepted annotation owner, the exact stored batch and its positional
vector, exposing the existing common bound-row view to the later dense
and lexical composition.

The entry consumes the actual original-backed ingestion store
(``ingestion_store.load`` on the caller's stores) and binds the selected
original target, revision, extraction, original metadata and chunk
policy to the internal expected row declaration.  A native PDF row also
requires the trusted builder's exact checked bundle and full reopened
native page coverage before either owner route opens the journal.  That
check uses the verified stored records without running PDF extraction.
The entry then opens the already verified row's accepted owner through the count-free read-side
adapter (``enriched_retrieval._owned_enriched_text``) with the current
policy observation and reader scope, on the caller's trusted builder
registry and receiving the actual source bundle values (the loaded
bundle's admitted revision, dependency, blocks and the selected
chunk).  The owner admission correlates the builder registry with the
builder by identity, rebinds the reopened selected chunk against it and
authoritatively rebuilds the plan, so a rebuilt nominally equal
registry confers no trust; no alternate text, detached accepted record,
digest or arbitrary replacement callable confers trust: the adapter's
live-owner path is the only annotation authority and the entry accepts
no rendered text, accepted record or identity value as input; the
bounded zero-argument policy observation only declares the current
policy the owner gate checks against the bound plan.

The exact complete expected batch metadata is checked with the existing
store admission (``embedding_batch_store.load``) and the declared vector
position is revalidated as an exact non-negative integer within the
stored row count (the nominal Row admits no parser, so a negative or
Boolean position is a content-free refusal).  The exact embedding
space/definition/policy expectations are the caller's expected space ID
and definition fingerprint bound against the stored batch dependencies
as at the raw group admission, together with the pinned distinct
enriched representation policy identity, the normalization policy and
the row's execution fingerprint.  The row's partition ID is bound to
the original reopened authorized scope with the same partition formula
as the raw group.  The freshly owned representation identity, the
canonical native input digest, the rendered digest and the restrictive
scope are bound to the same eight batch-row fields the stored row
occupies; the native count is the previously admitted stored value, and
the fresh rendering invents no count or neural proof.

The return value reuses the existing original-backed bound row view
(``raw_snapshot_source_rows.BoundRow``) with the enriched rendered text
as the single representation input for the later dense and lexical
consumers, and carries the exact positional dense row bytes for the
dependent group/index builder.  The original citation evidence
(canonical chunk, source and scope bytes) is preserved and the existing
raw formats and entry stay unchanged: the internal expected row is not
a new persisted format or authority to admit an enriched snapshot, and
no enriched data is labeled through the raw wire.  No deployed inference
or CLI is added: the entry itself performs no derived payload
publication, invokes no tokenizer, session or model, and issues no new
annotation transport.  Its owner lease follows the existing journal
behavior unchanged: the owner admission revalidates the verified
COMPLETE evidence with no new transport invocation, while the owner's
own lease still permits initializing an absent journal record as
PENDING and completing a verified RUNNING output to COMPLETE through
the existing repair path.  This seam is for owner-authorized offline
assembly: the ordinary entry keeps the established journal behavior,
and the fixed verified entry (``load_verified_enriched_row``)
reopens the same stored-row binding, count-free rendering and exact
positional vector checks through the journal's fixed
existing-COMPLETE verification route without initializing or
modifying the durable annotation journal, and additionally returns
the bounded verified owner observation
(``enriched_retrieval.VerifiedOwnerEvidence``: the verified job ID,
the bare SHA-256 of the exact admitted plan bytes and the bare
SHA-256 of the verified accepted member) captured inside the live
owner context.  The observation carries no path, builder or accepted
object and confers no authority.  DHA NONE.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import hashlib
import json
import re
import time
from pathlib import Path

from . import context_generation
from . import derived_store
from . import embedding_batch_plan
from . import embedding_batch_store
from . import embedding_vectors
from . import enriched_retrieval
from . import ingestion_store
from . import provenance_records as p
from . import raw_snapshot_rows
from . import raw_snapshot_source_rows as raw_rows
from . import retrieval_representation
from . import schema
from .source_admission import OriginalStore

#: Pinned distinct policy identity of the enriched batch dependencies.
ENRICHED_POLICY_KIND = 'embedding-enriched-representation-policy-v1'
_HEX = re.compile(r'[0-9a-f]{64}\Z')
_PLAN_BYTES = 131072


class EnrichedSourceRowsError(ValueError):
    """Content-free refusal of the owned enriched row."""


@dataclass(frozen=True, slots=True)
class OwnedEnrichedRow:
    """One freshly bound enriched row for the dependent group/index builder.

    ``bound_row`` is the existing common bound-row view
    (``raw_snapshot_source_rows.BoundRow``): the internal expected row
    declaration, the canonical original chunk/source/scope citation
    evidence and the single enriched rendered input.  ``vector_bytes``
    are the exact positional dense row bytes of the stored batch row.
    ``batch_metadata`` and ``normalization_policy_id`` are the stored
    batch declaration values for the dependent assembly.  This value is
    not a persisted format and confers no authority to admit an
    enriched snapshot.  ``owner_evidence`` is the bounded verified
    owner observation (``enriched_retrieval.VerifiedOwnerEvidence``,
    verified job ID in the journal's declared sha256-prefixed form,
    bare SHA-256 of the exact admitted plan bytes and bare SHA-256 of
    the verified accepted member) carried only by the fixed verified
    entry; the ordinary offline entry keeps it unset.  The
    observation carries no path, builder or accepted object and is
    excluded from value comparison, so the two entries' carriers stay
    comparable on the shared bound-row fields.
    """

    bound_row: raw_rows.BoundRow
    vector_bytes: bytes
    batch_metadata: bytes
    normalization_policy_id: str
    owner_evidence: enriched_retrieval.VerifiedOwnerEvidence | None = field(
        default=None, compare=False)


def _check(condition):
    if not condition:
        raise ValueError


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _unprefixed_hex(value):
    return type(value) is str and _HEX.fullmatch(value) is not None


def _declared_digest(value):
    return (type(value) is str and len(value) == 71
            and value.startswith('sha256:') and _HEX.fullmatch(value[7:]) is not None)


def load_owned_enriched_row(originals, derived, row, *, journal_root, plan_bytes, builder,
                            grants, restrictions, template_id, policy,
                            space_id, definition_fingerprint,
                            runtime=None, policy_observation=None):
    """Freshly bind one enriched row; refuse content-free otherwise.

    The actual original-backed ingestion store loads and revalidates the
    bundle behind the row declaration; the selected original target,
    revision, extraction, original metadata and chunk policy are bound
    to the internal expected row, and the row's partition ID is bound to
    the original reopened authorized scope.  A PDF or a builder with a
    native page binding must pass the shared checked PDF bundle admission
    before the owner can open the journal.  The already verified
    row's accepted owner is opened through the count-free read-side
    adapter with the current policy observation and reader scope on the
    actual source bundle values, on the caller's trusted builder
    registry bound to the reopened bundle (the owner admission
    correlates it with the builder by identity and authoritatively
    rebuilds the plan).  The exact complete expected batch
    metadata is checked with the existing store admission, the declared
    vector position is revalidated as an exact non-negative integer
    within the stored row count, and the caller's expected space ID and
    definition fingerprint are bound against the stored dependencies as
    at the raw group admission.  The freshly owned representation
    identity, canonical native input digest, rendered digest and
    restrictive scope are bound to the same eight batch-row fields with
    the native count as the previously admitted stored value.  The
    result reuses the existing original-backed bound row view with the
    exact positional dense row bytes; the entry performs no derived
    payload publication, invokes no tokenizer, session or model, and
    issues no new annotation transport.  The owner lease follows the
    existing journal behavior unchanged: the verified COMPLETE evidence
    is revalidated with no new transport invocation, while the owner's
    own lease still permits initializing an absent journal record as
    PENDING and completing a verified RUNNING output to COMPLETE
    through the existing repair path.
    """
    try:
        return _load_enriched_row(originals, derived, row, journal_root,
                                  plan_bytes, builder, grants, restrictions,
                                  template_id, policy, space_id,
                                  definition_fingerprint, runtime,
                                  policy_observation, complete_only=False)
    except Exception:
        raise EnrichedSourceRowsError('enriched source row refused') from None


def load_verified_enriched_row(originals, derived, row, *, journal_root, plan_bytes, builder,
                               grants, restrictions, template_id, policy,
                               space_id, definition_fingerprint,
                               runtime=None, policy_observation=None):
    """Freshly bind one enriched row through the fixed verified route.

    The same stored-row binding, count-free rendering and exact
    positional vector checks as ``load_owned_enriched_row``, with the
    already verified row's accepted owner revalidated only through the
    journal's fixed existing-COMPLETE verification route (the shared
    owner admission and lifecycle in its fixed existing-COMPLETE mode
    and the COMPLETE-only count-free read-side adapter): the journal
    directory and job record are never initialized, and every state
    other than a verified COMPLETE refuses before any repair, append,
    annotation transport or output publication.  The result also
    carries the bounded verified owner observation (verified job ID,
    bare SHA-256 of the exact admitted plan bytes and bare SHA-256 of
    the verified accepted member) captured inside the live owner
    context and matched to this row.  The route reaches
    verified row evidence only: no tokenizer, session or model
    invocation, no derived payload publication, and no detached
    accepted record or caller-supplied digest becomes authority.
    """
    return _load_verified_partition_row(
        originals, derived, row, journal_root=journal_root, plan_bytes=plan_bytes,
        builder=builder, grants=grants, restrictions=restrictions, template_id=template_id,
        policy=policy, space_id=space_id, definition_fingerprint=definition_fingerprint,
        runtime=runtime, policy_observation=policy_observation,
    )


def _load_verified_partition_row(originals, derived, row, *, journal_root, plan_bytes, builder,
                                 grants, restrictions, template_id, policy, space_id,
                                 definition_fingerprint, runtime, policy_observation,
                                 scratch=None):
    try:
        return _load_enriched_row(originals, derived, row, journal_root,
                                  plan_bytes, builder, grants, restrictions,
                                  template_id, policy, space_id,
                                  definition_fingerprint, runtime,
                                  policy_observation, complete_only=True, scratch=scratch)
    except Exception:
        raise EnrichedSourceRowsError('enriched source row refused') from None


def _load_enriched_row(originals, derived, row, journal_root, plan_bytes, builder,
                       grants, restrictions, template_id, policy, space_id,
                       definition_fingerprint, runtime, policy_observation,
                       complete_only, scratch=None):
    end = time.monotonic() + 30

    def check_time():
        _check(time.monotonic() < end)

    # Boundary shapes: content-free, before any store access.
    _check(type(originals) is OriginalStore and type(derived) is derived_store.Store)
    _check(type(row) is raw_snapshot_rows.Row)
    _check(type(row.batch_row) is int)
    # The established concrete path preflight convention
    # (``embedding_batch_plan._path``); the owner path consumes the
    # supplied value unchanged.
    _check(type(journal_root) is type(Path()) and
           embedding_batch_plan._path(journal_root) is not None)
    _check(type(plan_bytes) is bytes and 1 <= len(plan_bytes) <= _PLAN_BYTES)
    _check(type(builder) is context_generation.ParentRequestBuilder)
    _check(type(grants) is p.Grants)
    _check(restrictions is None or type(restrictions) is p.Restrictions)
    _check(type(template_id) is str and 1 <= len(template_id) <= 128)
    _check(_declared_digest(policy))
    _check(_unprefixed_hex(space_id))
    _check(_declared_digest(definition_fingerprint))
    _check(runtime is None or _declared_digest(runtime))
    _check(policy_observation is None or callable(policy_observation))
    check_time()

    # 1. The actual original-backed ingestion store and the row binding:
    #    the selected original target, revision, extraction, original
    #    metadata and chunk policy on the internal expected row, with
    #    the partition ID bound to the original reopened authorized
    #    scope (the same partition formula as the raw group).
    load_bundle = ingestion_store.load if scratch is None else scratch.load
    bundle = load_bundle(originals, derived, row.bundle_container_id)
    check_time()
    _check(row.revision_id == bundle.revision.revision_id
           and row.extraction_id == bundle.dependency.extraction_id
           and row.bundle_metadata_sha256 == _digest(bundle.metadata_json))
    chunks = {c.chunk_id: c for c in bundle.chunks}
    _check(len(chunks) == len(bundle.chunks) and row.chunk_id in chunks)
    chunk = chunks[row.chunk_id]
    _check(chunk.revision_id == row.revision_id and chunk.extraction_id == row.extraction_id)
    binding = builder._native_page
    is_pdf = bundle.revision.source.media_type == 'application/pdf'
    if is_pdf or binding is not None:
        _check(is_pdf and bundle.adapter == 'pdf_extraction'
               and bundle.coverage_kind == 'pdf_pages'
               and bundle.status == 'native_text' and bool(bundle.pages) and bool(bundle.blocks)
               and all(status == 'native_text' for _, status in bundle.pages)
               and builder._matches_native_page(bundle.revision, bundle.blocks, chunk)
               and binding.bundle_id == row.bundle_container_id
               and binding.dependency == bundle.dependency)
        check_time()
    metadata = json.loads(bundle.metadata_json)
    definitions = [d for d in metadata['chunking']['definitions']
                   if d['role'] == 'bge_representation']
    _check(len(definitions) == 1)
    _check(chunk.policy_id == metadata['chunking']['policy_id'])
    scope = bundle.scope.model_dump(mode='json')
    partition = schema.fingerprint(dict(schema=1, corpus=scope['corpus'],
                                        version=scope['version'], labels=scope['labels']))
    _check(row.partition_id == partition)
    check_time()

    # 2. The live accepted owner through the count-free adapter (the
    #    established owner lease, or the fixed existing-COMPLETE
    #    verification route in the verified entry), with the actual
    #    source bundle values, the current policy observation and the
    #    reader scope.  The trusted configuration is the caller's
    #    builder registry itself, bound to the reopened bundle (the
    #    reopened selected chunk must bind fully in it and the
    #    registry's scope for the reopened revision must equal the
    #    bundle's own scope); the owner admission then correlates it
    #    with the builder by identity, rebinds the chunk and
    #    authoritatively rebuilds the plan.
    registry = builder._registry
    _check(type(registry) is p.Registry)
    _check(registry.bind_chunk(chunk) == bundle.scope)
    if complete_only:
        evidence, owner_evidence = enriched_retrieval._owned_enriched_text_complete(
            journal_root, plan_bytes, builder,
            original=bundle.revision, registry=registry, approved_blocks=bundle.blocks,
            target=chunk, grants=grants, restrictions=restrictions,
            template_id=template_id, policy=policy, runtime=runtime,
            policy_observation=policy_observation, store=derived,
        )
        # The bounded verified owner observation: the verified job ID
        # in the journal's declared sha256-prefixed form and the bare
        # SHA-256 of the exact admitted plan bytes and of the verified
        # accepted member.  It carries no path, builder or accepted
        # object.
        _check(type(owner_evidence) is enriched_retrieval.VerifiedOwnerEvidence
               and _declared_digest(owner_evidence.job_id)
               and _unprefixed_hex(owner_evidence.plan_sha256)
               and _unprefixed_hex(owner_evidence.accepted_member_sha256))
    else:
        evidence = enriched_retrieval._owned_enriched_text(
            journal_root, plan_bytes, builder,
            original=bundle.revision, registry=registry, approved_blocks=bundle.blocks,
            target=chunk, grants=grants, restrictions=restrictions,
            template_id=template_id, policy=policy, runtime=runtime,
            policy_observation=policy_observation, store=derived,
        )
        owner_evidence = None
    check_time()
    _check(evidence.revision_id == chunk.revision_id
           and evidence.extraction_id == chunk.extraction_id
           and evidence.chunk_id == chunk.chunk_id)
    _check(evidence.source == bundle.revision.source
           and evidence.scope == registry.bind_chunk(chunk))
    rendered = _digest(evidence.text.encode('utf-8'))
    input_hash = _digest(json.dumps([evidence.text, None], ensure_ascii=True,
                                    separators=(',', ':')).encode('ascii'))
    scope_hash = schema.fingerprint(dict(kind='embedding-source-scope-v1',
                                         scope=evidence.scope.model_dump(mode='json')))[7:]
    _check((evidence.rendered_sha256, evidence.input_sha256) == (rendered, input_hash))
    # The newly owned values bind to the same eight batch-row fields.
    _check((row.chunk_id, row.revision_id, row.extraction_id, row.representation_id,
            row.rendered_sha256, row.source_scope_sha256, row.input_sha256)
           == (chunk.chunk_id, chunk.revision_id, chunk.extraction_id,
               evidence.representation_id, rendered, scope_hash, input_hash))
    check_time()

    # 3. The existing store admission of the exact stored batch: the
    #    complete expected metadata, the declared vector position, the
    #    caller-expected space/definition binding against the stored
    #    dependencies, the embedding policy expectations and the
    #    previously admitted stored count.
    snapshot = derived.load(row.batch_container_id)
    check_time()
    manifest = derived_store._parse(snapshot.manifest)
    batch_metadata = derived_store._encode(manifest['metadata'])
    _check(row.batch_metadata_sha256 == _digest(batch_metadata))
    batch = embedding_batch_store.load(derived, row.batch_container_id, batch_metadata)
    check_time()
    obj = embedding_batch_store._metadata(batch.metadata)
    deps = obj['dependencies']
    policy_hash = schema.fingerprint(dict(kind=ENRICHED_POLICY_KIND,
                                          enriched_policy=asdict(
                                              retrieval_representation.EnrichedPolicy()),
                                          batch_policy=asdict(
                                              retrieval_representation.BatchPolicy())))[7:]
    _check(deps['space_id'] == space_id
           and 'sha256:' + deps['definition_fingerprint'] == definition_fingerprint
           and deps['representation_policy_fingerprint'] == policy_hash
           and deps['normalization_policy_id'] == embedding_vectors.POLICY_ID
           and deps['tokenizer_sha256'] == definitions[0]['artifact_sha256']
           and row.execution_fingerprint == deps['execution_fingerprint'])
    # Revalidate the declared vector position: an exact non-negative
    # integer within the stored row count.
    _check(0 <= row.batch_row < len(obj['rows']))
    _check(raw_rows._corresponds(row, obj['rows'][row.batch_row]))
    check_time()

    # 4. The existing common bound-row view (original citation evidence
    #    and the single enriched rendered input) with the exact
    #    positional dense row bytes.
    source = bundle.revision.source.model_dump(mode='json')
    bound_row = raw_rows.BoundRow(row,
                                  raw_rows._canonical(chunk.model_dump(mode='json')),
                                  raw_rows._canonical(source), raw_rows._canonical(scope),
                                  evidence.text)
    vector_bytes = batch.matrix[row.batch_row].tobytes(order='C')
    _check(len(vector_bytes) == 1024 * 4)
    check_time()
    return OwnedEnrichedRow(bound_row, vector_bytes, batch_metadata,
                            deps['normalization_policy_id'], owner_evidence)
