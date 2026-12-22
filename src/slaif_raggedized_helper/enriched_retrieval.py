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

Both adapters consume one shared private context manager
(``_owned_enriched_components``) that performs the original-owner reopen
once and yields the verified enriched components while the exact owner
is still open: the same current reader gate on the record's restrictive
effective scope, the exact accepted-member digest derived within the
live context and the exact component assembly (the same admitted
original's source record and title, the handoff target's exact heading
path and complete original text, and the same accepted record's
description and restrictive scope) are shared between the counted and
the count-free adapters without copying the authorization and
provenance path.  The counted adapter
(``_owned_enriched_render``) executes the native count inside that
scope; the read-side adapter (``_owned_enriched_text``) re-derives the
same render evidence from the actual accepted owner without starting a
tokenizer or an annotation transport, returning only the read-side
render evidence needed by the later original-backed row reader.  The
The COMPLETE-only read-side adapter
(``_owned_enriched_text_complete``) consumes the same shared
components through the fixed existing-COMPLETE verification path
(``context_worker._owned_source_handoff_complete``): the journal is
neither initialized nor modified, every state other than a verified
COMPLETE refuses before any repair, append, annotation transport or
output publication, and the same count-free render evidence is
returned together with the bounded verified owner observation
(``VerifiedOwnerEvidence``): the verified job ID of the journal the
fixed route re-opened, the bare SHA-256 of the exact plan bytes the
live owner admitted and the bare SHA-256 of the verified accepted
member, all captured once inside the live context and reused without
another annotation open.  The observation carries no path, builder or
accepted object and confers no authority.  The
versioned render and identity both adapters consume are the shared pure
seam (``retrieval_representation._enriched_render_evidence``) that the
counted seam uses, so the counted representation and the read-side
evidence cannot diverge.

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
added.  The read-side entry writes no durable data and invokes no
tokenizer, session or model.  DHA NONE.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
import hashlib

from . import context_artifacts as ca
from . import context_worker as cw
from . import provenance_records as p
from . import retrieval_representation as rr


@dataclass(frozen=True, slots=True)
class VerifiedOwnerEvidence:
    """Bounded per-row observation of a verified existing-COMPLETE reopen.

    ``job_id`` is the verified job ID of the journal the fixed
    existing-COMPLETE route re-opened, ``plan_sha256`` the bare
    SHA-256 of the exact plan bytes that live owner admitted and
    ``accepted_member_sha256`` the bare SHA-256 of the verified
    accepted member (the canonical re-encoding digest the shared
    components derive within the live context).  The value carries
    no path, builder, accepted object or wire value and confers no
    authority: the fixed owner route that produced it is the only
    annotation authority, and no owner path is resolved from it.
    """

    job_id: str
    plan_sha256: str
    accepted_member_sha256: str


@contextmanager
def _owned_enriched_components(handoff, *, original, grants, restrictions):
    """Yield the verified enriched components while the exact owner is open.

    ``handoff`` is the exact owner handoff context manager (the
    ordinary owner path ``context_worker._owned_source_handoff`` or
    the fixed existing-COMPLETE verification path
    ``context_worker._owned_source_handoff_complete``).  The shared
    original-owner reopen: the exact owner path re-verifies
    the durable accepted evidence inside its live ownership and yields
    the bound record-to-chunk carrier (the actual independently verified
    COMPLETE record and the exact live target through the existing
    worker); this context applies the same current reader gate on the
    record's restrictive effective scope, derives the exact
    accepted-member digest within the live context and assembles the
    exact enriched components once, so the counted and the count-free
    adapters consume the same verified data while the actual owner is
    still open, without copying the authorization and provenance path.
    The carrier and the components confer no authority outside this
    live context; a bounded wrong target, stale or rejected owner
    refuses through the actual owner gate before any yield.
    """
    with handoff as owned:
        if not p.reader_allows(owned.accepted.enriched_scope, grants, restrictions):
            raise cw.ContextWorkerError("scope") from None
        annotation_digest = hashlib.sha256(ca.encode_accepted(owned.accepted)).hexdigest()
        yield rr.EnrichedComponents(
            revision_id=owned.target.revision_id,
            extraction_id=owned.target.extraction_id,
            chunk_id=owned.target.chunk_id,
            title=original.source.title,
            heading_path=owned.target.heading_path,
            description=owned.accepted.context,
            chunk_text=owned.target.text,
            source=original.source,
            scope=owned.accepted.enriched_scope,
            annotation_digest=annotation_digest,
        ), owned.job_id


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

    Consumes the shared original-owner context
    (``_owned_enriched_components``) and executes the native count inside
    that scope while the exact owner remains open: the same admitted
    original's source record and title, the handoff target's exact
    heading path and complete original text, and the same accepted
    record's description and restrictive scope, with the current reader
    gate applied before any tokenizer invocation and the annotation
    provenance the digest of the canonical re-encoding of the accepted
    member from that exact owner.  Returns the verified private enriched
    representation with its exact count receipt.
    """
    handoff = cw._owned_source_handoff(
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
    )
    with _owned_enriched_components(
        handoff, original=original, grants=grants, restrictions=restrictions
    ) as (components, _):
        return rr._build_enriched(components, definition, native_runtime, enriched_policy)


def _owned_enriched_text(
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
    runtime=None,
    policy_observation=None,
    enriched_policy=None,
):
    """Re-derive one owner-verified enriched render evidence, no count.

    The private original-owner read-side reopen.  Consumes the shared
    original-owner context (``_owned_enriched_components``): the same
    verified components the counted adapter consumes, re-derived from
    the actual independently verified COMPLETE record and the exact
    live target while the actual owner is still open.  The shared pure
    bounded render and the single pinned enriched identity from
    ``retrieval_representation._enriched_render_evidence`` produce the
    exact versioned component order, rendered bytes, canonical input
    and representation identity the counted adapter verifies.

    Returns only the read-side render evidence (no count).  No tokenizer,
    session or model invocation happens at this entry; no new durable
    data is written; no detached accepted record or caller-supplied
    digest participates; no annotation transport is issued.  A bounded
    wrong target, stale or rejected owner and a reader whose grants do
    not cover the restrictive scope refuse through the actual owner gate
    before any render evidence is handed back.
    """
    handoff = cw._owned_source_handoff(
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
    )
    with _owned_enriched_components(
        handoff, original=original, grants=grants, restrictions=restrictions
    ) as (components, _):
        return rr._enriched_render_evidence(components, enriched_policy)


def _owned_enriched_text_complete(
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
    runtime=None,
    policy_observation=None,
    enriched_policy=None,
):
    """Re-derive one owner-verified enriched render evidence, COMPLETE only.

    The fixed existing-COMPLETE verification path.  Consumes the
    shared original-owner context (``_owned_enriched_components``)
    through the COMPLETE-only handoff
    (``context_worker._owned_source_handoff_complete``): the journal's
    existing owner lease, bounded descriptor handling and exact
    plan/state validation are reused, the journal directory and job
    record are never initialized, and every state other than a
    verified COMPLETE refuses before any repair, append, annotation
    transport or output publication.  The verified COMPLETE evidence
    is revalidated through the same shared logic as the counted and
    the ordinary count-free adapters, and the same pure bounded render
    and the single pinned enriched identity produce the exact
    versioned component order, rendered bytes, canonical input and
    representation identity.

    Returns the read-side render evidence (no count) together with
    the bounded verified owner observation (``VerifiedOwnerEvidence``):
    the verified job ID from the live handoff, the bare SHA-256 of
    the exact plan bytes that same live owner admitted and the bare
    SHA-256 of the verified accepted member the shared components
    already derive within the live context.  The observation reuses
    that evidence without another annotation open; it carries no
    path, builder or accepted object and confers no authority.  No
    tokenizer, session or model invocation happens at this entry; no
    journal or durable data is written or modified; no detached
    accepted record or caller-supplied digest participates; no
    annotation transport is issued.  A bounded wrong target, stale or
    rejected owner and a reader whose grants do not cover the
    restrictive scope refuse through the actual owner gate before any
    render evidence is handed back.
    """
    handoff = cw._owned_source_handoff_complete(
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
    )
    with _owned_enriched_components(
        handoff, original=original, grants=grants, restrictions=restrictions
    ) as (components, job_id):
        evidence = rr._enriched_render_evidence(components, enriched_policy)
        observation = VerifiedOwnerEvidence(
            job_id,
            hashlib.sha256(plan_bytes).hexdigest(),
            components.annotation_digest,
        )
    return evidence, observation
