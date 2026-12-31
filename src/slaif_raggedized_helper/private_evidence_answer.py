"""Composed private normal retained evidence answer entry (objective
013).

One private bounded entry that composes the reviewed 013 parts for the
normal retained evidence answer path over the actual ordered rerank
composition output: the reviewed normal pack owner
(``private_evidence_pack.project_normal_evidence_pack``) over the
selected stage under the caller-owned held enriched pin, the reviewed
held-pack release guard
(``private_evidence_release.build_release_guard``) built for the exact
assembled pack, PinData and catalog under the same end, and the reviewed
guarded gateway consumer
(``private_evidence_generation.generate_evidence_answer``) with the
configured server generator.  Only an admitted, nonempty, coherent pack
reaches the trusted configured gateway; the released answer preserves
the approved pack and its admitted source accounting, the selected stage
and the honest degradation, and the later cited-original reopen entry
(``private_citation_source.open_answer_citation_source``) resolves the
same server-owned registry association for the exact authorized
request/pack and short ID, passing the associated approved excerpt's
exact retained chunk and representation IDs to the existing opener
under its own fresh source-read authorization and fixed end, so a
different revision sharing the same verified blob cannot fulfill the
earlier citation.

The one trusted owner ``authorization_provider`` is adapted so each
fresh boundary receives the same explicit bounded
document/revision/scope identity: the pack owner observes it through its
reviewed source-bound key and the release guard through its explicit
per-document admission, and no externally supplied policy object,
selector, generator destination, tool or model configuration grants
authority.  The actual configured source counter admission (the pack
owner's coherent evidence budget) and the actual full rendered gateway
count are separate.  Every ordinary failure emits only bounded safe
results and diagnostic reasons: the pack owner's distinct unavailable,
insufficient and refusal outcomes and the guarded consumer's explicit
insufficient and provider-failure outcomes pass through untouched, and
the fixed generation and citation error vocabulary propagates.  The
entry borrows the caller's pin and never closes it.  Baseline NOT_RUN.
DHA NONE.
"""
from __future__ import annotations

import time
from dataclasses import dataclass

from . import evidence_citation_pack as ecp
from . import private_evidence_generation as pegen
from . import private_evidence_pack as nep
from . import private_evidence_release as per
from . import private_ranked_originals as projo
from . import raw_snapshot_pin as pin
from . import source_evidence as se
from .model_clients.gateway import GatewayGenerator

# The fixed result kind of the released normal retained answer, distinct
# from the pack owner's PACK kind and the guarded consumer's outcome
# kinds, so the assembled software result carries its own bounded shape.
KIND_ANSWERED = "ANSWERED"


@dataclass(frozen=True, slots=True)
class NormalEvidenceAnswer:
    """The released normal retained evidence answer: the guarded
    consumer's bounded answer with its registry-owned verified
    citations, the exact trusted request identity and the approved
    citation pack, and the admitted source accounting, selected stage
    and honest degradation carried from the normal pack owner."""

    kind: str
    answer: pegen.EvidenceAnswer
    request_id: str
    pack: ecp.EvidenceCitationPack
    admitted_total: int
    groups: tuple
    stage_kind: str
    reason: str | None
    snapshot_id: str
    catalog_id: str
    sources: tuple
    support_reason: str | None
    neighbor_chunk_ids: tuple
    warning_status: str | None
    warning_reason: str | None
    qualifier_bytes: bytes | None

def _guard_authorization_provider(authorization_provider, held):
    """Adapt the trusted three-argument owner provider to the release
    guard's two-argument callback: each fresh guard boundary passes the
    observed document/revision/scope tuple and the held snapshot/core
    admission to the same trusted provider, so the guard observes the
    exact same bounded source identity the pack owner binds."""
    snapshot_id = held.pointer.snapshot_id
    core_sha256 = held.pointer.core_sha256

    def guard_provider(stage, admission):
        key = (admission.document_id, admission.revision_id,
               admission.scope_sha256)
        return authorization_provider(
            stage, se.ExcerptAdmission(snapshot_id, core_sha256), key)

    return guard_provider



def compose_normal_evidence_answer(
    composition,
    originals,
    derived,
    store_root,
    owner,
    authorization_provider,
    *,
    count,
    end,
    request_id,
    budget,
    count_sequence,
    question,
    history,
    generator,
    output_reserve,
    deadline_seconds,
    response_language=None,
    support_plan=None,
    annotation_owner=None,
    template_id=None,
    policy=None,
    policy_observation=None,
    warning=None,
    runtime=None,
    clock=None,
):
    """Compose the normal retained evidence-backed answer through the
    reviewed normal pack owner, the held-pack release guard and the
    guarded gateway consumer, under the caller's one held enriched pin
    and one unchanged absolute end.

    Returns the released :class:`NormalEvidenceAnswer` for an admitted,
    nonempty, coherent pack, the pack owner's distinct unavailable,
    insufficient and refusal outcomes and the guarded consumer's explicit
    insufficient and provider-failure outcomes for the degraded and
    unavailable paths; a guarded-consumer guard, release, end, pack,
    question, history, request or result refusal and a returned-citation
    failure refuse with the fixed typed errors, releasing nothing.

    The optional admitted response language is forwarded to the
    guarded consumer as bounded data; existing callers without it
    use the question-language default.
    """
    if clock is None:
        clock = time.monotonic
    if not callable(clock):
        raise pegen.EvidenceGenerationRefused("request")
    # The guarded consumer's content-free admissions, before any
    # retained read or observation: the bounded question, the
    # optional response language, history, request identity,
    # deadline, output reserve and the one absolute end, plus the
    # configured server generator identity.
    pegen._admit_question(question)
    pegen._admit_response_language(response_language)
    pegen._admit_history(
        history, extra_items=1 if response_language is not None else 0)
    pegen._admit_request_id(request_id)
    pegen._admit_deadline(deadline_seconds)
    pegen._admit_reserve(output_reserve)
    pegen._admit_end(end, clock)
    if type(generator) is not GatewayGenerator or generator.identity is None:
        raise pegen.EvidenceGenerationRefused("request")

    # The exact held enriched boundary, content-free: the prospective
    # held PinData identity is retained for the release guard capture
    # after the owner shape check, with no catalog assembly read - the
    # pack owner performs the bounded admission and verifies the actual
    # catalog.
    if not projo._admit_owner(originals, derived, store_root, owner,
                              authorization_provider):
        return nep._refused(nep.REASON_OWNER)
    if not projo._admit_end(end):
        return nep._refused(nep.REASON_END)
    held = owner.value
    if type(held) is not pin.PinData:
        return nep._refused(nep.REASON_BINDING)

    # The real normal pack owner over the selected stage: only an
    # admitted, nonempty, coherent pack reaches the trusted gateway.
    pack_result = nep.project_normal_evidence_pack(
        composition, originals, derived, store_root, owner,
        authorization_provider, count=count, end=end,
        request_id=request_id, budget=budget, count_sequence=count_sequence,
        support_plan=support_plan, annotation_owner=annotation_owner,
        template_id=template_id, policy=policy,
        policy_observation=policy_observation, warning=warning,
        runtime=runtime)
    if type(pack_result) is not nep.NormalEvidencePack:
        return pack_result

    # The release guard built for the exact assembled pack, the
    # prospective PinData and the pack's verified catalog under the same
    # end: the capture rechecks the current owner identity and each
    # stage revalidates the held pin, so a malformed capture or a
    # changed pin is the fixed content-free refusal.
    try:
        guard = per.build_release_guard(
            pin_owner=owner, held_value=held,
            catalog_id=pack_result.catalog_id, pack=pack_result.pack,
            operation_end=end,
            authorization_provider=_guard_authorization_provider(
                authorization_provider, held))
    except per.PrivateEvidenceReleaseError:
        return nep._refused(nep.REASON_RELEASE)

    # The guarded gateway consumer: a released answer wraps the approved
    # pack's admitted source accounting, selected stage and honest
    # degradation; the explicit insufficient and provider-failure
    # outcomes pass through, and the fixed generation and citation error
    # vocabulary propagates.
    outcome = pegen.generate_evidence_answer(
        question=question, history=history, pack=pack_result.pack,
        request_id=request_id, generator=generator, release_guard=guard,
        operation_end=end, output_reserve=output_reserve,
        deadline_seconds=deadline_seconds,
        response_language=response_language, clock=clock)
    if type(outcome) is pegen.EvidenceAnswer:
        return NormalEvidenceAnswer(
            KIND_ANSWERED, outcome, request_id, pack_result.pack,
            pack_result.admitted_total, pack_result.groups,
            pack_result.stage_kind, pack_result.reason,
            pack_result.snapshot_id, pack_result.catalog_id,
            pack_result.sources, pack_result.support_reason,
            pack_result.neighbor_chunk_ids, pack_result.warning_status,
            pack_result.warning_reason, pack_result.qualifier_bytes)
    return outcome
