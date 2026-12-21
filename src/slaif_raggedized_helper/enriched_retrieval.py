"""Owner-verified enriched representation composition (private internal seam).

Composes the two verified internal interfaces: the 011-a owner-verified
source handoff (``context_worker._owned_source_handoff``) and the verified
private enriched render/count seam
(``retrieval_representation._build_enriched``).  The exact owner path
re-verifies the durable accepted evidence inside its live ownership and
yields the bound record-to-chunk carrier; this module renders the
versioned enriched text (Architecture 11.1 order: trusted title, trusted
heading path, validated contextual description, original chunk text) and
counts it at the native seam while the exact owner remains open.

Authority: the owner gate verified inside the live handoff context is the
only authority for the pairing; the carrier, the nominal types and every
value consumed here supply no admission authority.  The annotation
provenance is the digest of the canonical re-encoding of the accepted
member from that exact owner; no detached record input or caller-supplied
digest becomes provenance.  The current reader gate on the record's
restrictive effective scope is re-applied at the moment of representation
use, before any tokenizer invocation.  The native/runtime declarations
(``definition``, ``native_runtime``) stay separate from the annotation
policy/runtime declarations (``policy``, ``runtime``,
``policy_observation``).

No production caller exists in this local candidate: no new annotation
transport, CLI wiring, encoder dispatch, row or snapshot admission is
added.  DHA NONE.
"""

from __future__ import annotations

import hashlib

from . import context_artifacts as ca
from . import context_worker as cw
from . import provenance_records as p
from . import retrieval_representation as rr


def _owned_enriched_render(
    journal_root,
    plan_bytes,
    builder,
    *,
    original,
    registry,
    approved_blocks,
    target,
    grants,
    restrictions,
    template_id,
    policy,
    store,
    definition,
    native_runtime,
    runtime=None,
    policy_observation=None,
    enriched_policy=None,
):
    """Render and count one owner-verified enriched representation.

    Consumes the handoff within its live ownership: the same admitted
    original's source record and title, the handoff target's exact heading
    path and complete original text, and the same accepted record's
    description and restrictive scope.  The current reader gate on the
    record's restrictive effective scope is applied before any tokenizer
    invocation, and the annotation provenance is the digest of the
    canonical re-encoding of the accepted member from that exact owner.
    Returns the verified private enriched representation with its exact
    count receipt.
    """
    with cw._owned_source_handoff(
        journal_root,
        plan_bytes,
        builder,
        original=original,
        registry=registry,
        approved_blocks=approved_blocks,
        target=target,
        grants=grants,
        restrictions=restrictions,
        template_id=template_id,
        policy=policy,
        runtime=runtime,
        policy_observation=policy_observation,
        store=store,
    ) as handoff:
        if not p.reader_allows(handoff.accepted.enriched_scope, grants, restrictions):
            raise cw.ContextWorkerError("scope") from None
        annotation_digest = hashlib.sha256(ca.encode_accepted(handoff.accepted)).hexdigest()
        components = rr.EnrichedComponents(
            revision_id=handoff.target.revision_id,
            extraction_id=handoff.target.extraction_id,
            chunk_id=handoff.target.chunk_id,
            title=original.source.title,
            heading_path=handoff.target.heading_path,
            description=handoff.accepted.context,
            chunk_text=handoff.target.text,
            source=original.source,
            scope=handoff.accepted.enriched_scope,
            annotation_digest=annotation_digest,
        )
        return rr._build_enriched(components, definition, native_runtime, enriched_policy)
