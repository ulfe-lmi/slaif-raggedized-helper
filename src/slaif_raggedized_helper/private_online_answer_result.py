"""Private bounded answer result projection for the online route
(objective 014).

One private bounded projection of the trusted owner result into a
transport-neutral candidate for the later bounded answer response: the
released normal retained answer
(``private_evidence_answer.NormalEvidenceAnswer``) is re-bound to the
exact trusted request identifier and the held snapshot identity
supplied by the caller and joined once through the exact existing
returned-citation join
(``evidence_citation_pack.EvidenceCitationPack.validate_returned``)
with the reviewed per-position membership binding, so each released
citation carries only the admitted document, revision, title,
approved selector scope version, original span and the server-derived
source reference of its exact registry association.  Only the
established fixed owner vocabularies may enter the candidates: the
approved pack and every selector must belong to the same trusted held
snapshot and catalog carried by the normal answer, the selected stage
and degradation label must be an established fixed stage and reason
combination, and the insufficient and provider-failure reasons must
be their fixed owner reasons, so a synthetic arbitrary-reason result
refuses without returning the text.  The explicit
insufficient-evidence outcomes stay a separate honest bounded
insufficient candidate, a genuine empty retained evidence selection
included, and the guarded consumer's provider failure carries its
fixed content-safe reason.  Every other retained result, a wrong
bound request or snapshot, a malformed caller binding, a malformed
carrier, or a detached citation association refuses without payload.
The actual authorized rerank degradation label is carried when, and
only when, the owner supplied one. The answered candidate can carry
the private Gateway usage observation after the normal checks and
only with a valid observation bound to the same admitted request.
The same-request query and generation timings retain their private
observation identities for the guarded response.
Baseline NOT_RUN. DHA NONE.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import citation_registry as cr
from . import evidence_citation_pack as ecp
from . import private_evidence_answer as owner_answer
from . import private_evidence_generation as pegen
from . import private_evidence_pack as pack_owner
from . import raw_snapshot_query as query
from . import rerank_result_ordering as ordering

# The fixed candidate result kinds, distinct from the owner result
# kind and the pack owner and guarded consumer outcome kinds.
KIND_ANSWERED = "ANSWERED"
KIND_INSUFFICIENT = "INSUFFICIENT"
KIND_PROVIDER_FAILURE = "PROVIDER_FAILURE"
KIND_REFUSED = "REFUSED"

# The fixed content-free refusal reasons.
REASON_BOUND = "bound identity refused"
REASON_CITATION_JOIN = "citation join refused"
REASON_UNKNOWN = "unknown result refused"
REASON_TIMING = "answer timing refused"

# The fixed outward limitation label of the bounded
# clarification-required outcome: the model's unresolved follow-up
# referent, a fixed content-safe vocabulary entry the model cannot
# supply.
CLARIFICATION_LIMITATION = "unresolved_referent"

# The canonical retained snapshot identity.
_SNAPSHOT_ID_RE = re.compile(r"sha256:[0-9a-f]{64}")

# The fixed insufficient-evidence reason vocabularies: the reviewed
# pack owner's fixed reasons and the guarded consumer's single fixed
# reason.
_PACK_INSUFFICIENT_REASONS = frozenset({
    pack_owner.INSUFF_BOUND,
    pack_owner.INSUFF_SPAN,
    pack_owner.INSUFF_CEILING,
    pack_owner.INSUFF_EVIDENCE,
})
_CONSUMER_INSUFFICIENT_REASONS = frozenset({pack_owner.INSUFF_EVIDENCE})

# The fixed clarification-required reason of the guarded consumer.
_CONSUMER_CLARIFICATION_REASONS = frozenset({"clarification-required"})

# The established fixed stage label and degradation reason
# combinations of the reviewed retained rerank stage: a normal
# reranked selection carries no degradation reason and an explicitly
# authorized RRF-only selection carries its exact fixed reason.
_STAGE_REASONS = {
    ordering.KIND_RERANKED: frozenset(),
    ordering.KIND_RRF_ONLY: frozenset(
        {"reranker unavailable", "deadline exceeded"}),
}


def _admit_request_id(request_id):
    """The bounded UTF-8 trusted request identity."""
    if (type(request_id) is not str
            or not 1 <= len(request_id) <= cr.MAX_REQUEST_ID):
        return False
    try:
        request_id.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        return False
    return True


def _admit_snapshot_id(snapshot_id):
    """The canonical retained snapshot identity."""
    return (type(snapshot_id) is str
            and _SNAPSHOT_ID_RE.fullmatch(snapshot_id) is not None)


def _admit_stage(stage_kind, reason):
    """One established fixed stage label and degradation reason
    combination."""
    if type(stage_kind) is not str:
        return False
    if reason is None:
        return stage_kind == ordering.KIND_RERANKED
    return (type(reason) is str
            and reason in _STAGE_REASONS.get(stage_kind, frozenset()))


def _admit_answer_text(answer_text):
    """The bounded UTF-8 released answer text."""
    if (type(answer_text) is not str
            or not 1 <= len(answer_text) <= pegen.MAX_ANSWER_CHARS):
        return False
    try:
        answer_text.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        return False
    return True


def _admit_timings(query_timing, generation_timing, request_id, snapshot_id, stage_kind):
    """Validate the optional observations against their producer bindings."""
    return (
        (query_timing is None or (
            type(query_timing) is query.RetainedQueryTiming
            and query_timing.is_valid_for(request_id, snapshot_id)
            and (query_timing.reranking_ns is not None)
            == (stage_kind == ordering.KIND_RERANKED)
        ))
        and (generation_timing is None or (
            type(generation_timing) is pegen.EvidenceGenerationTiming
            and generation_timing.is_valid_for(request_id)
        ))
    )


@dataclass(frozen=True, slots=True)
class AnswerCitationCandidate:
    """One released citation projected to its exact registry
    association: the released short ID, the admitted document and
    revision, the approved title and selector scope version, the
    original span, and the server-derived source reference.  No source
    body, chunk, representation, row, catalog or policy identity
    enters the fields."""

    short_id: str
    document_id: str
    revision_id: str
    title: str
    version: str | None
    block_id: str
    start: int
    end: int
    source_path: str


@dataclass(frozen=True, slots=True)
class AnswerResultCandidate:
    """The projected released normal answer: the existing bounded
    answer text and the released citation candidates in released
    order, bound to the exact trusted request and held snapshot,
    carrying the selected stage and the actual authorized rerank
    degradation label when the owner supplied one. The optional usage
    holds only same-request Gateway input and output counts. The
    optional timings are the original private observations."""

    kind: str
    request_id: str
    snapshot_id: str
    answer: str
    citations: tuple
    stage_kind: str
    degradation_reason: str | None
    usage: pegen.EvidenceUsageObservation | None = None
    query_timing: query.RetainedQueryTiming | None = field(
        default=None, repr=False, compare=False)
    generation_timing: pegen.EvidenceGenerationTiming | None = field(
        default=None, repr=False, compare=False)


@dataclass(frozen=True, slots=True)
class InsufficientResultCandidate:
    """The honest bounded insufficient candidate: the explicit
    insufficient-evidence outcome with its fixed reason, the bounded
    clarification-required outcome with its fixed limitation label,
    or the genuine empty retained evidence selection with no reason
    and no citations, bound to the exact trusted request and held
    snapshot."""

    kind: str
    request_id: str
    snapshot_id: str
    reason: str | None
    citations: tuple = ()


@dataclass(frozen=True, slots=True)
class ProviderFailureCandidate:
    """The projected guarded-consumer provider failure: its fixed
    content-safe reason, bound to the exact trusted request and held
    snapshot, with no payload."""

    kind: str
    request_id: str
    snapshot_id: str
    reason: str


@dataclass(frozen=True, slots=True)
class AnswerResultRefused:
    """The fixed content-free refusal: no result payload crosses the
    projection boundary."""

    kind: str
    reason: str


def project_answer_result(result, request_id, snapshot_id, *, query_timing=None):
    """Project one trusted owner result into the private bounded
    answer result candidate for the exact caller-supplied request and
    held snapshot binding.

    Returns the released answer candidate, the honest bounded
    insufficient candidate, the provider failure candidate, or the
    fixed content-free refusal; a misbound, detached, malformed or
    unknown result releases no payload. An invalid or misbound usage
    observation leaves the checked answer with absent usage.
    """
    if not _admit_request_id(request_id):
        return AnswerResultRefused(KIND_REFUSED, REASON_BOUND)
    if not _admit_snapshot_id(snapshot_id):
        return AnswerResultRefused(KIND_REFUSED, REASON_BOUND)
    if type(result) is owner_answer.NormalEvidenceAnswer:
        return _project_answer(result, request_id, snapshot_id, query_timing)
    if type(result) is pack_owner.NormalEvidenceEmpty:
        return InsufficientResultCandidate(
            KIND_INSUFFICIENT, request_id, snapshot_id, None)
    if type(result) is pack_owner.NormalEvidenceInsufficient:
        if (type(result.reason) is not str
                or result.reason not in _PACK_INSUFFICIENT_REASONS):
            return AnswerResultRefused(KIND_REFUSED, REASON_UNKNOWN)
        return InsufficientResultCandidate(
            KIND_INSUFFICIENT, request_id, snapshot_id, result.reason)
    if type(result) is pegen.EvidenceInsufficient:
        if (type(result.reason) is not str
                or result.reason not in _CONSUMER_INSUFFICIENT_REASONS):
            return AnswerResultRefused(KIND_REFUSED, REASON_UNKNOWN)
        return InsufficientResultCandidate(
            KIND_INSUFFICIENT, request_id, snapshot_id, result.reason)
    if type(result) is pegen.EvidenceClarification:
        if (type(result.reason) is not str
                or result.reason not in _CONSUMER_CLARIFICATION_REASONS):
            return AnswerResultRefused(KIND_REFUSED, REASON_UNKNOWN)
        # The bounded clarification outcome rides the existing
        # no-answer carrier with its fixed outward limitation.
        return InsufficientResultCandidate(
            KIND_INSUFFICIENT, request_id, snapshot_id,
            CLARIFICATION_LIMITATION)
    if type(result) is pegen.EvidenceProviderFailure:
        if (type(result.reason) is not str
                or result.reason not in pegen.PROVIDER_REASONS):
            return AnswerResultRefused(KIND_REFUSED, REASON_UNKNOWN)
        return ProviderFailureCandidate(
            KIND_PROVIDER_FAILURE, request_id, snapshot_id, result.reason)
    return AnswerResultRefused(KIND_REFUSED, REASON_UNKNOWN)


def _project_answer(result, request_id, snapshot_id, query_timing):
    """Project the released normal answer through the exact existing
    returned-citation join and the reviewed per-position membership
    binding, refusing without payload on any detach or unowned field."""
    if (result.request_id != request_id
            or result.snapshot_id != snapshot_id):
        return AnswerResultRefused(KIND_REFUSED, REASON_BOUND)
    if not _admit_stage(result.stage_kind, result.reason):
        return AnswerResultRefused(KIND_REFUSED, REASON_UNKNOWN)
    answer = result.answer
    pack = result.pack
    if (type(answer) is not pegen.EvidenceAnswer
            or type(pack) is not ecp.EvidenceCitationPack
            or not _admit_answer_text(answer.answer)):
        return AnswerResultRefused(KIND_REFUSED, REASON_CITATION_JOIN)
    # The approved pack and every selector must belong to the same
    # trusted held snapshot and catalog carried by the normal answer;
    # the wrapper label alone cannot bind a foreign pack.
    if (pack.snapshot_id != result.snapshot_id
            or pack.catalog_id != result.catalog_id):
        return AnswerResultRefused(KIND_REFUSED, REASON_BOUND)
    for association in pack.allocate():
        if (type(association) is not cr.CitationAssociation
                or type(association.selector) is not cr.CitationSpanSelector
                or association.selector.snapshot_id != result.snapshot_id):
            return AnswerResultRefused(KIND_REFUSED, REASON_BOUND)
    released = answer.citations
    if (type(released) is not tuple
            or not 1 <= len(released) <= cr.MAX_PROPOSAL):
        return AnswerResultRefused(KIND_REFUSED, REASON_CITATION_JOIN)
    for citation in released:
        if (type(citation) is not ecp.VerifiedCitation
                or type(citation.association) is not cr.CitationAssociation):
            return AnswerResultRefused(KIND_REFUSED, REASON_CITATION_JOIN)
    short_ids = tuple(citation.association.short_id for citation in released)
    try:
        verified = pack.validate_returned(
            result.request_id, pack.pack_id, short_ids)
    except ValueError:
        return AnswerResultRefused(KIND_REFUSED, REASON_CITATION_JOIN)
    if type(verified) is not tuple or len(verified) != len(released):
        return AnswerResultRefused(KIND_REFUSED, REASON_CITATION_JOIN)
    citations = []
    for citation, checked in zip(released, verified):
        association = checked.association
        if (type(checked) is not ecp.VerifiedCitation
                or citation.association != association
                or citation.association.selector is not association.selector
                or citation.evidence is not checked.evidence):
            return AnswerResultRefused(KIND_REFUSED, REASON_CITATION_JOIN)
        selector = association.selector
        citations.append(AnswerCitationCandidate(
            association.short_id,
            selector.document_id,
            selector.revision_id,
            checked.evidence.title,
            selector.scope.version,
            selector.block_id,
            selector.start,
            selector.end,
            association.source_path,
        ))
    usage = answer.usage
    if (type(usage) is not pegen.EvidenceUsageObservation
            or not usage.is_valid_for(request_id)):
        usage = None
    generation_timing = answer.generation_timing
    if not _admit_timings(
            query_timing, generation_timing, request_id, snapshot_id, result.stage_kind):
        return AnswerResultRefused(KIND_REFUSED, REASON_TIMING)
    return AnswerResultCandidate(
        KIND_ANSWERED, request_id, snapshot_id, answer.answer,
        tuple(citations), result.stage_kind, result.reason, usage=usage,
        query_timing=query_timing, generation_timing=generation_timing)
