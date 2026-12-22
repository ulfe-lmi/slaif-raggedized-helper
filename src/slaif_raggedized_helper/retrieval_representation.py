"""Source-bound raw retrieval representations with isolated native counts."""
from dataclasses import asdict, dataclass
import hashlib
import json
import re

from . import ingestion_bundle, native_tokenizers, provenance_records, source_admission
from .tokenizer_session import Session


class RepresentationError(ValueError):
    """Content-free refusal of a representation."""


@dataclass(frozen=True)
class Policy:
    max_tokens: int = 1024
    version: str = 'raw-v1'
    separator: str = '\n\n'
    max_codepoints: int = 100000
    max_request_bytes: int = 200000


@dataclass(frozen=True)
class Representation:
    revision_id: str
    extraction_id: str
    chunk_id: str
    scope: object
    source: object
    variant: str
    policy: Policy
    rendered_sha256: str
    representation_id: str
    text: str
    count: native_tokenizers.Count


def build(store, metadata_json_bytes, members, chunk_id, definition, runtime, policy=None):
    """Validate source and count the exact raw representation."""
    return build_many(store, metadata_json_bytes, members, (chunk_id,), definition,
                      runtime, policy)[0]


@dataclass(frozen=True)
class BatchPolicy:
    version: str = 'raw-batch-v1'
    max_items: int = 128
    max_total_codepoints: int = 1000000
    max_total_request_bytes: int = 4000000


def _format_raw(title, heading_path, body, policy, remaining_chars=100000):
    """Render and preflight the exact native count request; no source authority."""
    components = [title, *heading_path, body]
    if any(x is not None and type(x) is not str for x in components):
        raise ValueError
    components = [x for x in components[:-1] if x] + [components[-1]]
    length = sum(len(x) for x in components) + 2 * (len(components) - 1)
    if length > 100000 or length > remaining_chars:
        raise ValueError
    text = policy.separator.join(components)
    text.encode('utf-8', errors='strict')
    wire = json.dumps({'text': text, 'pair': None, 'nonce': '0' * 32,
                       'role': 'bge_representation', 'artifact': 0}, ensure_ascii=True,
                      separators=(',', ':')).encode() + b'\n'
    if len(wire) > 200000:
        raise ValueError
    return text, len(wire)


def build_many(store, metadata_json_bytes, members, chunk_ids, definition, runtime,
               policy=None, batch_policy=None):
    """Build ordered representations with one source validation and native session."""
    try:
        bp = BatchPolicy() if batch_policy is None else batch_policy
        policy = Policy() if policy is None else policy
        if (type(bp) is not BatchPolicy or type(bp.version) is not str
                or bp.version != 'raw-batch-v1'
                or any(type(v) is not int or not 1 <= v <= limit for v, limit in (
                    (bp.max_items, 128), (bp.max_total_codepoints, 1000000),
                    (bp.max_total_request_bytes, 4000000)))
                or type(chunk_ids) not in (list, tuple) or not 1 <= len(chunk_ids) <= bp.max_items
                or any(type(x) is not str or not 1 <= len(x) <= 71 for x in chunk_ids)
                or len(set(chunk_ids)) != len(chunk_ids)
                or type(policy) is not Policy or type(policy.max_tokens) is not int
                or not 1 <= policy.max_tokens <= 1024 or type(policy.version) is not str
                or policy.version != 'raw-v1' or type(policy.separator) is not str
                or policy.separator != '\n\n' or type(policy.max_codepoints) is not int
                or policy.max_codepoints != 100000 or type(policy.max_request_bytes) is not int
                or policy.max_request_bytes != 200000
                or type(definition) is not native_tokenizers.Definition
                or definition.role != 'bge_representation' or definition.backend_version != '0.21.4'
                or type(definition.sha256) is not str
                or not re.fullmatch('[0-9a-f]{64}', definition.sha256)
                or any(type(x) is not str or not 1 <= len(x) <= 256
                       for x in (definition.model_revision, definition.preprocessing))
                or type(runtime) is not native_tokenizers.Runtime):
            raise ValueError
        definition.model_revision.encode('utf-8', errors='strict')
        definition.preprocessing.encode('utf-8', errors='strict')
        validated = ingestion_bundle.validate(store, metadata_json_bytes, members)
        selected = []
        total_chars = total_wire = 0
        for chunk_id in chunk_ids:
            matches = [c for c in validated.chunks if c.chunk_id == chunk_id]
            if len(matches) != 1:
                raise ValueError
            chunk = matches[0]
            text, wire_bytes = _format_raw(validated.revision.source.title,
                                           chunk.heading_path, chunk.text, policy,
                                           bp.max_total_codepoints - total_chars)
            total_chars += len(text)
            total_wire += wire_bytes
            if (total_chars > bp.max_total_codepoints
                    or total_wire > bp.max_total_request_bytes):
                raise ValueError
            selected.append((chunk, text))
        results = []
        with Session((definition,), runtime) as session:
            for chunk, text in selected:
                digest = hashlib.sha256(text.encode('utf-8')).hexdigest()
                input_digest = hashlib.sha256(json.dumps([text, None], ensure_ascii=True,
                                              separators=(',', ':')).encode()).hexdigest()
                count = session.count('bge_representation', text)
                if (type(count) is not native_tokenizers.Count or type(count.count) is not int
                        or not 0 <= count.count <= policy.max_tokens
                        or count.artifact_sha256 != definition.sha256
                        or count.backend_version != definition.backend_version
                        or count.role != definition.role
                        or count.model_revision != definition.model_revision
                        or count.preprocessing != definition.preprocessing
                        or count.input_sha256 != input_digest
                        or count.mode != 'single' or count.serialization !=
                        'utf8-json-v1;no-truncation;no-padding;special-tokens'):
                    raise ValueError
                identity = dict(revision_id=validated.revision.revision_id,
                                extraction_id=chunk.extraction_id, chunk_id=chunk.chunk_id,
                                source=validated.revision.source.model_dump(mode='json'),
                                scope=validated.scope.model_dump(mode='json'), variant='raw',
                                policy=asdict(policy), rendered_sha256=digest)
                rid = hashlib.sha256(json.dumps(identity, sort_keys=True, ensure_ascii=True,
                                     separators=(',', ':')).encode()).hexdigest()
                results.append(Representation(chunk.revision_id, chunk.extraction_id,
                               chunk.chunk_id,
                               validated.scope, validated.revision.source, 'raw', policy,
                               digest, rid, text, count))
        return tuple(results)
    except Exception:
        raise RepresentationError('retrieval representation refused') from None


#: Pinned enrichment provenance: the contextual description is admitted by the
#: live owner-verified contextualization acceptance (the still-developing 011-a
#: owner handoff). This private seam confers no source authority and no
#: detached context authorizes enrichment by itself.
ENRICHMENT_PROVENANCE = 'owner-verified-contextual-description-v1'


@dataclass(frozen=True)
class EnrichedPolicy:
    max_tokens: int = 1024
    version: str = 'enriched-v1'
    separator: str = '\n\n'
    max_codepoints: int = 100000
    max_request_bytes: int = 200000


@dataclass(frozen=True)
class EnrichedComponents:
    """Trusted in-process values the 011-a owner adapter will supply.

    Every value is consumed as supplied at this pure internal seam; nothing
    here re-derives, re-validates or authorizes original source material.
    The nominal Source/Scope types help the adapter; they confer no
    authorization.
    """
    revision_id: str
    extraction_id: str
    chunk_id: str
    title: object
    heading_path: object
    description: str
    chunk_text: str
    source: source_admission.Source
    scope: provenance_records.Scope
    #: Canonical verified accepted-member digest: sha256 hex of the encoded
    #: accepted codec record whose payload binds generation, original view,
    #: model/request and support identity. Supplied by the 011-a owner
    #: adapter from the live owner path; this seam only binds it.
    annotation_digest: str


@dataclass(frozen=True)
class EnrichedRepresentation:
    revision_id: str
    extraction_id: str
    chunk_id: str
    scope: object
    source: object
    variant: str
    provenance: str
    annotation_digest: str
    policy: EnrichedPolicy
    rendered_sha256: str
    representation_id: str
    text: str
    count: native_tokenizers.Count


@dataclass(frozen=True)
class EnrichedTextEvidence:
    """Read-side render evidence: the shared pure bounded render result.

    The exact versioned component order, rendered bytes, canonical input
    digest, source identity, restrictive scope, accepted-member digest,
    policy and representation identity, with no count.  Produced only by
    the shared pure seam ``_enriched_render_evidence``; a later stored-row
    reader independently binds this verified text to the previously
    admitted native count and declared vector row.
    """
    revision_id: str
    extraction_id: str
    chunk_id: str
    scope: object
    source: object
    variant: str
    provenance: str
    annotation_digest: str
    policy: EnrichedPolicy
    rendered_sha256: str
    input_sha256: str
    representation_id: str
    text: str


@dataclass(frozen=True)
class _EnrichedTokenOverflowEvidence:
    """Bounded token-budget evidence for the private typed refusal.

    Only the immutable original, exact input and accepted-member
    identities and the bounded budget values the recovery route needs:
    the verified count, the applicable limit, the revision, extraction
    and chunk identity, the rendered byte digest, the canonical input
    digest, the accepted-member digest and the exact enriched
    representation identity.  No rendered text, count receipt, policy,
    full source or scope object or annotation record is carried, and
    the evidence itself grants no authority for a retry, plan or
    journal change.
    """
    count: int
    limit: int
    revision_id: str
    extraction_id: str
    chunk_id: str
    rendered_sha256: str
    input_sha256: str
    annotation_digest: str
    representation_id: str


class _EnrichedTokenOverflowError(RepresentationError):
    """Private typed token-budget refusal; the ordinary content-free message.

    The private classification raised by ``_build_enriched`` when the
    exact verified native receipt's count is above the declared bounded
    token policy.  It is a RepresentationError carrying the exact
    existing content-free message, so it propagates through the
    existing owner path and existing callers still see the ordinary
    refusal with no counted result.  The count reached the refusal only
    after the exact nonnegative bounded token count (the actual 200,000
    upper bound enforced by the existing
    ``tokenizer_session.Session.count`` receipt validation, consistent
    with the pinned ``native_tokenizers.Policy.max_count = 200_000``
    cap) and every other verified receipt field - input digest, role,
    artifact, backend, model revision, preprocessing, mode and
    serialization - were checked, and after the ordinary worker
    closure completed successfully at the existing boundary, so
    unrelated worker or closing failures cannot masquerade as
    overflow.  A receipt at the exact limit stays the ordinary counted
    success; a malformed, mismatched, unavailable or failed receipt, a
    closing failure and the pre-count render byte/character bounds,
    invalid source or stale/current scope refusals remain ordinary
    content-free refusals without the typed evidence.
    """

    def __init__(self, evidence):
        super().__init__('enriched representation refused')
        self.evidence = evidence


def _format_enriched(components, policy):
    """Render Architecture 11.1 order and preflight the exact count request.

    Order: trusted title, trusted heading path, admitted description, complete
    original chunk text. Character and canonical escaped byte bounds refuse
    before any worker startup; overflow never trims or rechunks.
    """
    parts = [components.title, *components.heading_path, components.description,
             components.chunk_text]
    if any(x is not None and type(x) is not str for x in parts):
        raise ValueError
    parts = [x for x in parts[:-1] if x] + [parts[-1]]
    length = sum(len(x) for x in parts) + 2 * (len(parts) - 1)
    if length > policy.max_codepoints:
        raise ValueError
    text = policy.separator.join(parts)
    text.encode('utf-8', errors='strict')
    wire = json.dumps({'text': text, 'pair': None, 'nonce': '0' * 32,
                       'role': 'bge_representation', 'artifact': 0}, ensure_ascii=True,
                      separators=(',', ':')).encode() + b'\n'
    if len(wire) > policy.max_request_bytes:
        raise ValueError
    return text


def _enriched_render_evidence(components, policy=None):
    """Shared pure bounded render and enriched identity; no worker or count.

    The single versioned render and identity computation consumed by both
    the counted seam and the read-side original-owner reopen.  Validates
    the component and pinned policy shapes, renders the exact Architecture
    11.1 order within the pinned character and canonical escaped byte
    bounds, and derives the rendered byte digest, the canonical input
    digest and the single pinned enriched representation identity binding
    source+target, restrictive scope, enrichment provenance, encoding
    policy, the exact accepted-annotation member digest and exact rendered
    bytes.  No second identity formula exists: the counted adapter and the
    read-side reopen both consume this one result.  No tokenizer, session,
    model or transport is involved.
    """
    try:
        policy = EnrichedPolicy() if policy is None else policy
        if (type(components) is not EnrichedComponents
                or any(type(x) is not str or not 1 <= len(x) <= 71
                       for x in (components.revision_id, components.extraction_id,
                                 components.chunk_id))
                or components.title is not None and type(components.title) is not str
                or type(components.heading_path) is not tuple
                or not 0 <= len(components.heading_path) <= 64
                or any(type(x) is not str for x in components.heading_path)
                or type(components.description) is not str
                or not components.description.strip()
                or type(components.chunk_text) is not str or not components.chunk_text
                or type(components.source) is not source_admission.Source
                or type(components.scope) is not provenance_records.Scope
                or components.scope.revision_id != components.revision_id
                or type(components.annotation_digest) is not str
                or not re.fullmatch('[0-9a-f]{64}', components.annotation_digest)
                or type(policy) is not EnrichedPolicy or type(policy.max_tokens) is not int
                or not 1 <= policy.max_tokens <= 1024 or type(policy.version) is not str
                or policy.version != 'enriched-v1' or type(policy.separator) is not str
                or policy.separator != '\n\n' or type(policy.max_codepoints) is not int
                or policy.max_codepoints != 100000 or type(policy.max_request_bytes) is not int
                or policy.max_request_bytes != 200000):
            raise ValueError
        text = _format_enriched(components, policy)
        digest = hashlib.sha256(text.encode('utf-8')).hexdigest()
        input_digest = hashlib.sha256(json.dumps([text, None], ensure_ascii=True,
                                      separators=(',', ':')).encode()).hexdigest()
        identity = dict(revision_id=components.revision_id,
                        extraction_id=components.extraction_id,
                        chunk_id=components.chunk_id,
                        source=components.source.model_dump(mode='json'),
                        scope=components.scope.model_dump(mode='json'),
                        variant='enriched', provenance=ENRICHMENT_PROVENANCE,
                        annotation_digest=components.annotation_digest,
                        policy=asdict(policy), rendered_sha256=digest)
        rid = hashlib.sha256(json.dumps(identity, sort_keys=True, ensure_ascii=True,
                             separators=(',', ':')).encode()).hexdigest()
        return EnrichedTextEvidence(components.revision_id, components.extraction_id,
                          components.chunk_id, components.scope, components.source,
                          'enriched', ENRICHMENT_PROVENANCE,
                          components.annotation_digest, policy, digest,
                          input_digest, rid, text)
    except Exception:
        raise RepresentationError('enriched render evidence refused') from None


def _build_enriched(components, definition, runtime, policy=None):
    """Count one owner-supplied enriched representation at the private seam.

    Local candidate for later exact composition with the authoritative 011-a
    handoff: the adapter supplies trusted title, heading path, admitted
    description and complete original chunk text after live ownership
    verification. No production caller exists in this local candidate; the
    name is private. Reuses the actual native representation definition and
    Session discipline, the exact input and receipt identity checks and the
    existing bounds. The versioned render and identity come from the shared
    pure seam ``_enriched_render_evidence``, so the counted representation
    and the read-side render evidence cannot diverge; this entry adds the
    native count receipt over that exact result. The pinned provenance name
    and the annotation digest together distinguish accepted annotations with
    identical rendered text and scope. A verified receipt exactly at the
    declared bounded token limit stays the ordinary counted success; a
    verified receipt above it raises the private content-free
    _EnrichedTokenOverflowError refusal - a RepresentationError carrying
    the exact existing content-free message and the bounded evidence: the
    exact bounded count, the applicable limit and the immutable original,
    exact input and accepted-member identities, no full source or scope
    objects - after the valid receipt checks and the successful Session
    closure, so it propagates through the existing owner path and
    existing callers still see the ordinary refusal with no counted
    result.  A malformed, mismatched, unavailable or failed receipt, a
    closing failure and the pre-count render byte/character bounds,
    invalid source or stale/current scope refusals remain the existing
    ordinary content-free refusal; the ordinary worker closure completes
    at the existing boundary in every case.  Synthetic fixture values are
    the only execution admitted to this candidate; no ingest, CLI,
    persisted-job or other normal product entry is added.
    """
    try:
        if (type(definition) is not native_tokenizers.Definition
                or definition.role != 'bge_representation' or definition.backend_version != '0.21.4'
                or type(definition.sha256) is not str
                or not re.fullmatch('[0-9a-f]{64}', definition.sha256)
                or any(type(x) is not str or not 1 <= len(x) <= 256
                       for x in (definition.model_revision, definition.preprocessing))
                or type(runtime) is not native_tokenizers.Runtime):
            raise ValueError
        definition.model_revision.encode('utf-8', errors='strict')
        definition.preprocessing.encode('utf-8', errors='strict')
        evidence = _enriched_render_evidence(components, policy)
        with Session((definition,), runtime) as session:
            count = session.count('bge_representation', evidence.text)
            # The exact nonnegative bounded token count: the existing
            # Session receipt validation enforces the actual 200,000
            # upper bound (tokenizer_session.Session.count:
            # 0 <= result['count'] <= 200_000), consistent with the
            # pinned native_tokenizers.Policy.max_count = 200_000 cap.
            # Every other verified receipt field is checked before the
            # count can reach the typed budget outcome below.
            if (type(count) is not native_tokenizers.Count or type(count.count) is not int
                    or not 0 <= count.count <= 200_000
                    or count.artifact_sha256 != definition.sha256
                    or count.backend_version != definition.backend_version
                    or count.role != definition.role
                    or count.model_revision != definition.model_revision
                    or count.preprocessing != definition.preprocessing
                    or count.input_sha256 != evidence.input_sha256
                    or count.mode != 'single' or count.serialization !=
                    'utf8-json-v1;no-truncation;no-padding;special-tokens'):
                raise ValueError
    except Exception:
        raise RepresentationError('enriched representation refused') from None
    # The token-budget classification is placed below the Session
    # validation try/except: only the exact verified count with the
    # completed ordinary close can reach the typed refusal, so an
    # unrelated worker or closing failure cannot masquerade as a
    # token overflow.
    if count.count > evidence.policy.max_tokens:
        raise _EnrichedTokenOverflowError(
            _EnrichedTokenOverflowEvidence(
                count.count, evidence.policy.max_tokens,
                evidence.revision_id, evidence.extraction_id,
                evidence.chunk_id, evidence.rendered_sha256,
                evidence.input_sha256, evidence.annotation_digest,
                evidence.representation_id,
            )
        )
    return EnrichedRepresentation(evidence.revision_id,
                       evidence.extraction_id, evidence.chunk_id,
                       evidence.scope, evidence.source, 'enriched',
                       evidence.provenance, evidence.annotation_digest,
                       evidence.policy, evidence.rendered_sha256,
                       evidence.representation_id, evidence.text, count)
