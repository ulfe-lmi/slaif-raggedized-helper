"""Focused witnesses for the private bounded answer result projection
(objective 014).

One heavy integration case composes the genuine released normal
retained answer over the retained proof fixture under the
established provider, prompt and authority behavior, then projects
it: the candidate binds the exact trusted request and held snapshot,
carries the released citation short ID with the admitted document,
revision, title, approved selector scope version, original span and
the exact server-derived source reference of the reviewed
returned-citation join, the selected stage and no degradation label,
and exposes only the projected fields.  A mismatched bound request, a
mismatched held snapshot, a malformed caller binding, a foreign held
snapshot pack and selector, a detached rebuilt pack, a nominal
citation association, a non-admitted answer text and an unowned stage
or degradation combination each refuse without payload, the retained
empty evidence selection and the explicit insufficient outcomes yield
the honest bounded insufficient candidate, the synthetic
arbitrary-reason insufficient and provider results refuse without
returning the text, and the fixed provider-failure control carries
its content-safe reason.  Baseline NOT_RUN. DHA NONE.
"""
import json
from dataclasses import fields, replace

from test_evidence_original_support import (
    _authority,
    support_world,  # noqa: F401
)
from test_private_evidence_answer import (
    _blocks_by_id,
    _character_count,
    _expected_ordered,
    _key_x,
    _support_kwargs,
)
from test_private_evidence_retained_fixture import retained_proof_world  # noqa: F401
from test_private_ranked_originals import _excerpt_provider
from test_private_evidence_guarded_answer_fixture import (
    DEADLINE,
    HISTORY,
    MODEL,
    QUESTION,
    RESERVE,
    RESPONSES_PATH,
    _guarded_generator,
    count_units,
    expected_payload,
    gateway_backend_fingerprint,
    loopback_scenario,
    make_config,
    make_observe,
)

from slaif_raggedized_helper import (
    citation_registry as cr,
)
from slaif_raggedized_helper import (
    evidence_citation_pack as ecp,
)
from slaif_raggedized_helper import (
    private_evidence_answer as normal,
)
from slaif_raggedized_helper import (
    private_evidence_generation as generation,
)
from slaif_raggedized_helper import (
    private_evidence_pack as packs,
)
from slaif_raggedized_helper import (
    private_online_answer_result as projo,
)
from slaif_raggedized_helper import (
    raw_snapshot_query as query,
    rerank_result_ordering as ordering,
)
from slaif_raggedized_helper.schema import (
    GeneratorPurpose,
    GeneratorRequest,
    ModelIdentity,
    TextItem,
)

# A canonical held snapshot identity distinct from the fixture's, for
# the mismatched-snapshot, foreign-pack and light controls.
OTHER_SNAPSHOT = "sha256:" + "1" * 64
LIGHT_SNAPSHOT = "sha256:" + "0" * 64


def _wrapper(result, **changes):
    return replace(result, **changes)


def test_answered_projection(retained_proof_world, server):  # noqa: F811
    fixture = retained_proof_world
    world = fixture["world"]
    key = _key_x(fixture)
    provider = _excerpt_provider(
        {key: _authority(dict(rows=fixture["rows"]), "b0")})
    request_id = "request-014-answer-result-projection"
    _, expected_spans = _expected_ordered(fixture)
    native_blocks = _blocks_by_id(fixture)
    expected_parts = [
        native_blocks[b].text[start:end]
        for b, start, end, _ in expected_spans
    ]
    items = [TextItem(text=QUESTION)]
    items.extend(TextItem(text=f"[history:{role}] {text}") for role, text in HISTORY)
    version = world["scope_b"].version
    rendered = "\n".join(
        f"[E{index}] version {json.dumps(version, ensure_ascii=True)} "
        f"{text}"
        for index, text in enumerate(expected_parts, 1))
    items.append(TextItem(text="Evidence:\n" + rendered))
    expected_request = GeneratorRequest(
        request_id=request_id, purpose=GeneratorPurpose.ANSWER, items=items,
        model=ModelIdentity(name=MODEL), max_output_tokens=RESERVE,
        deadline_seconds=DEADLINE,
        # The fixed non-empty HISTORY of this fixture selects the
        # admitted follow-up trusted instruction bytes.
        instructions=generation.EVIDENCE_INSTRUCTIONS_FOLLOWUP,
    )
    response = json.dumps(dict(
        status="answered", answer="synthetic answer", citations=["E1"]))
    peer = loopback_scenario(server, answer_text=response)
    config = make_config(peer.url)
    exact_payload = expected_payload(expected_request, config)
    capacity = count_units(exact_payload) + RESERVE
    observe, attempts, counts = make_observe(
        capacity, gateway_backend_fingerprint(config.route))
    generator = _guarded_generator(config, observe=observe, capacity=capacity)

    def authorize(boundary, admission, identity):
        assert identity == key
        return provider(boundary, admission, identity)

    source_budget = sum(len(part) for part in expected_parts)
    result = normal.compose_normal_evidence_answer(
        fixture["result"], world["store"], world["derived"],
        str(fixture["root"]), fixture["owner"], authorize,
        count=1, end=fixture["end"], request_id=request_id,
        budget=source_budget, count_sequence=_character_count,
        question=QUESTION, history=HISTORY, generator=generator,
        output_reserve=RESERVE, deadline_seconds=DEADLINE,
        **_support_kwargs(fixture)
    )
    assert type(result) is normal.NormalEvidenceAnswer
    assert peer.count(RESPONSES_PATH) == 1
    assert peer.requests[0].body == exact_payload
    assert len(attempts) == 1 and counts == [
        (count_units(exact_payload), 0)]

    timing = query.RetainedQueryTiming(request_id, fixture["final"], 999_999, 13_999_999)
    candidate = projo.project_answer_result(
        result, request_id, fixture["final"], query_timing=timing)
    assert type(candidate) is projo.AnswerResultCandidate
    assert candidate.kind == projo.KIND_ANSWERED
    assert candidate.request_id == request_id
    assert candidate.snapshot_id == fixture["final"]
    assert candidate.answer == "synthetic answer"
    assert candidate.stage_kind == fixture["result"].stage.kind
    assert candidate.degradation_reason is None
    assert tuple(f.name for f in fields(candidate)) == (
        "kind", "request_id", "snapshot_id", "answer", "citations",
        "stage_kind", "degradation_reason", "usage", "query_timing", "generation_timing")
    assert candidate.query_timing is timing
    assert type(candidate.generation_timing) is generation.EvidenceGenerationTiming
    assert candidate.generation_timing is result.answer.generation_timing
    without_timings = replace(candidate, query_timing=None, generation_timing=None)
    assert without_timings == candidate and hash(without_timings) == hash(candidate)
    assert repr(without_timings) == repr(candidate)
    for bad_query, bad_generation in (
        (replace(timing, request_id="other"), result.answer.generation_timing),
        (replace(timing, snapshot_id=OTHER_SNAPSHOT), result.answer.generation_timing),
        (replace(timing, reranking_ns=None), result.answer.generation_timing),
        (replace(timing, retrieval_ns=True), result.answer.generation_timing),
        (timing, generation.EvidenceGenerationTiming("other", 0)),
        (timing, generation.EvidenceGenerationTiming(request_id, False)),
    ):
        invalid = replace(result.answer, generation_timing=bad_generation)
        refused = projo.project_answer_result(
            _wrapper(result, answer=invalid), request_id, fixture["final"], query_timing=bad_query)
        assert refused == projo.AnswerResultRefused(projo.KIND_REFUSED, projo.REASON_TIMING)
    usage = candidate.usage
    assert type(usage) is generation.EvidenceUsageObservation
    assert usage is result.answer.usage
    assert tuple(f.name for f in fields(usage)) == (
        "request_id", "input_tokens", "output_tokens")
    assert (usage.request_id, usage.input_tokens, usage.output_tokens) == (
        request_id, 5, 1)
    assert usage.input_tokens != counts[0][0]
    assert usage.output_tokens != RESERVE

    # The legacy constructor and invalid observation fixtures preserve
    # the complete checked answer with absent usage.
    absent = replace(candidate, usage=None)
    legacy = generation.EvidenceAnswer(result.answer.answer, result.answer.citations)
    assert projo.project_answer_result(
        _wrapper(result, answer=legacy), request_id, fixture["final"]) == absent
    for invalid in (
        replace(usage, request_id="request-014-other-observation"),
        replace(usage, input_tokens=True),
        replace(usage, output_tokens=1.0),
        replace(usage, input_tokens=-1),
        replace(usage, output_tokens=2**63),
        replace(usage, input_tokens=None, output_tokens=None),
        {"request_id": request_id, "input_tokens": 5, "output_tokens": 1},
    ):
        synthetic = _wrapper(result, answer=replace(result.answer, usage=invalid))
        assert projo.project_answer_result(
            synthetic, request_id, fixture["final"]) == absent

    assert len(candidate.citations) == 1
    citation = candidate.citations[0]
    assert tuple(f.name for f in fields(citation)) == (
        "short_id", "document_id", "revision_id", "title", "version",
        "block_id", "start", "end", "source_path")
    row = fixture["rows"]["b0"]
    assert citation.short_id == "E1"
    assert citation.document_id == row["document_id"]
    assert citation.revision_id == row["revision_id"]
    assert citation.title == world["rev_b"].source.title
    assert citation.version == world["scope_b"].version
    assert (citation.block_id, citation.start, citation.end) == (
        world["ml_block"].block_id, fixture["warning"].start,
        fixture["warning"].end)
    # The exact reviewed returned-citation join: the released verified
    # citation is the stored pack selector and excerpt by identity, the
    # server-derived source reference is the selector's own, and the
    # candidate carries the short ID in released order.
    released = result.answer.citations[0]
    stored = result.pack._registry._pack.selectors[0]
    assert released.association.selector is stored
    assert released.evidence is result.pack.excerpts[0]
    assert citation.source_path == cr.source_path(stored)
    prefix = f"/v1/sources/{row['revision_id']}/spans/"
    assert citation.source_path.startswith(prefix)
    assert len(citation.source_path) == len(prefix) + 64
    int(citation.source_path[len(prefix):], 16)

    # The actual authorized rerank degradation label is carried when
    # the owner supplied it, for the established RRF-only combination.
    degraded = _wrapper(
        result, stage_kind=ordering.KIND_RRF_ONLY,
        reason="deadline exceeded")
    candidate = projo.project_answer_result(
        degraded, request_id, fixture["final"])
    assert type(candidate) is projo.AnswerResultCandidate
    assert candidate.stage_kind == ordering.KIND_RRF_ONLY
    assert candidate.degradation_reason == "deadline exceeded"
    assert candidate.usage is usage

    # The unowned stage and degradation combinations refuse without
    # payload.
    for bad_stage, bad_reason in (
        (ordering.KIND_RERANKED, "reranker unavailable"),
        (ordering.KIND_RRF_ONLY, None),
        (ordering.KIND_RRF_ONLY, "synthetic degradation"),
        ("STAGE-UNKNOWN", None),
    ):
        refused = projo.project_answer_result(
            _wrapper(result, stage_kind=bad_stage, reason=bad_reason),
            request_id, fixture["final"])
        assert type(refused) is projo.AnswerResultRefused
        assert refused.reason == projo.REASON_UNKNOWN

    # The mismatched bound request, the mismatched held snapshot and
    # the malformed caller binding each refuse without payload.
    for bad_request, bad_snapshot in (
        ("request-014-mismatched-request", fixture["final"]),
        (request_id, OTHER_SNAPSHOT),
        ("", fixture["final"]),
        (1, fixture["final"]),
        (request_id, "sha256:XYZ"),
        (request_id, None),
    ):
        refused = projo.project_answer_result(
            result, bad_request, bad_snapshot)
        assert type(refused) is projo.AnswerResultRefused
        assert refused.reason == projo.REASON_BOUND
        assert tuple(f.name for f in fields(refused)) == ("kind", "reason")

    # The approved pack and every selector must belong to the same
    # trusted held snapshot and catalog carried by the normal answer:
    # a wrapper labeled with the current snapshot over a pack and
    # selector from a different snapshot refuses the binding.
    selector_other = replace(stored, snapshot_id=OTHER_SNAPSHOT)
    pack_other = cr.CitationPack((selector_other,))
    registry_other = cr.CitationRegistry(request_id, pack_other)
    pack_label_other = ecp.EvidenceCitationPack(
        result.pack.excerpts, OTHER_SNAPSHOT, result.pack.catalog_id,
        _registry=registry_other)
    misbound = _wrapper(result, pack=pack_label_other)
    refused = projo.project_answer_result(misbound, request_id, fixture["final"])
    assert type(refused) is projo.AnswerResultRefused
    assert refused.reason == projo.REASON_BOUND

    # The detached rebuilt pack: the identical selector order and pack
    # identity over distinct selector objects refuses the join.
    rebuilt = ecp.build_evidence_citation_pack(
        result.pack.excerpts, result.pack.snapshot_id,
        result.pack.catalog_id, request_id)
    assert rebuilt.pack_id == result.pack.pack_id
    assert rebuilt._registry._pack.selectors[0] is not stored
    detached = _wrapper(result, pack=rebuilt)
    refused = projo.project_answer_result(detached, request_id, fixture["final"])
    assert type(refused) is projo.AnswerResultRefused
    assert refused.reason == projo.REASON_CITATION_JOIN

    # The guarded producer requires at least one approved ID for an
    # answered result: the zero-length released citation tuple
    # refuses the join.
    empty_citations = _wrapper(
        result, answer=generation.EvidenceAnswer(
            answer=result.answer.answer, citations=()))
    refused = projo.project_answer_result(
        empty_citations, request_id, fixture["final"])
    assert type(refused) is projo.AnswerResultRefused
    assert refused.reason == projo.REASON_CITATION_JOIN

    # A nominal citation with the same fields but the wrong
    # association type refuses the join before any field read.
    class NominalAssociation:
        short_id = "E1"
        selector = stored
        source_path = citation.source_path

    nominal = _wrapper(
        result, answer=generation.EvidenceAnswer(
            answer=result.answer.answer,
            citations=(
                ecp.VerifiedCitation(
                    NominalAssociation(), result.pack.excerpts[0]),
            )))
    refused = projo.project_answer_result(nominal, request_id, fixture["final"])
    assert type(refused) is projo.AnswerResultRefused
    assert refused.reason == projo.REASON_CITATION_JOIN

    # The released answer text must be the bounded UTF-8 text.
    for bad_text in (
        "",
        "synthetic answer " + "x" * (generation.MAX_ANSWER_CHARS + 1),
        "synthetic-\ud800 answer",
    ):
        refused = projo.project_answer_result(
            _wrapper(result, answer=generation.EvidenceAnswer(
                answer=bad_text, citations=result.answer.citations)),
            request_id, fixture["final"])
        assert type(refused) is projo.AnswerResultRefused
        assert refused.reason == projo.REASON_CITATION_JOIN


def test_insufficient_and_provider_controls():
    request_id = "request-014-answer-result-controls"
    candidate = projo.project_answer_result(
        packs.NormalEvidenceEmpty(packs.KIND_EMPTY),
        request_id, LIGHT_SNAPSHOT)
    assert type(candidate) is projo.InsufficientResultCandidate
    assert candidate.kind == projo.KIND_INSUFFICIENT
    assert candidate.request_id == request_id
    assert candidate.snapshot_id == LIGHT_SNAPSHOT
    assert candidate.reason is None
    assert candidate.citations == ()
    assert tuple(f.name for f in fields(candidate)) == (
        "kind", "request_id", "snapshot_id", "reason", "citations")
    candidate = projo.project_answer_result(
        packs.NormalEvidenceInsufficient(
            packs.KIND_INSUFFICIENT, packs.INSUFF_SPAN),
        request_id, LIGHT_SNAPSHOT)
    assert type(candidate) is projo.InsufficientResultCandidate
    assert candidate.reason == packs.INSUFF_SPAN
    assert candidate.citations == ()
    candidate = projo.project_answer_result(
        generation.EvidenceInsufficient(), request_id, LIGHT_SNAPSHOT)
    assert type(candidate) is projo.InsufficientResultCandidate
    assert candidate.reason == packs.INSUFF_EVIDENCE
    assert candidate.citations == ()
    candidate = projo.project_answer_result(
        generation.EvidenceClarification(), request_id, LIGHT_SNAPSHOT)
    assert type(candidate) is projo.InsufficientResultCandidate
    assert candidate.reason == projo.CLARIFICATION_LIMITATION
    assert candidate.citations == ()
    candidate = projo.project_answer_result(
        generation.EvidenceProviderFailure(generation.PROVIDER_REASONS[2]),
        request_id, LIGHT_SNAPSHOT)
    assert type(candidate) is projo.ProviderFailureCandidate
    assert candidate.kind == projo.KIND_PROVIDER_FAILURE
    assert candidate.request_id == request_id
    assert candidate.snapshot_id == LIGHT_SNAPSHOT
    assert candidate.reason == "provider-failed"
    assert tuple(f.name for f in fields(candidate)) == (
        "kind", "request_id", "snapshot_id", "reason")
    # The synthetic arbitrary-reason results refuse without
    # returning the text.
    for arbitrary in (
        packs.NormalEvidenceInsufficient(
            packs.KIND_INSUFFICIENT, "synthetic arbitrary reason"),
        generation.EvidenceInsufficient("synthetic arbitrary reason"),
        generation.EvidenceProviderFailure("synthetic arbitrary reason"),
    ):
        refused = projo.project_answer_result(
            arbitrary, request_id, LIGHT_SNAPSHOT)
        assert type(refused) is projo.AnswerResultRefused
        assert refused.reason == projo.REASON_UNKNOWN
    # The bounded non-string reason controls refuse without payload.
    for non_string in (
        packs.NormalEvidenceInsufficient(
            packs.KIND_INSUFFICIENT, ["synthetic"]),
        generation.EvidenceInsufficient(["synthetic"]),
        generation.EvidenceProviderFailure(["synthetic"]),
        generation.EvidenceProviderFailure(1),
    ):
        refused = projo.project_answer_result(
            non_string, request_id, LIGHT_SNAPSHOT)
        assert type(refused) is projo.AnswerResultRefused
        assert refused.reason == projo.REASON_UNKNOWN
    # The unknown retained results refuse without payload.
    for unknown in (
        packs.NormalEvidenceRefused(packs.KIND_REFUSED, packs.REASON_OWNER),
        packs.NormalEvidenceSupportUnknown(packs.KIND_SUPPORT_UNKNOWN),
        object(),
    ):
        refused = projo.project_answer_result(
            unknown, request_id, LIGHT_SNAPSHOT)
        assert type(refused) is projo.AnswerResultRefused
        assert refused.reason == projo.REASON_UNKNOWN
    # The malformed caller binding refuses on the non-answer paths too,
    # including a bounded request identity that is not strict UTF-8.
    for bad_request, bad_snapshot in (
        ("", LIGHT_SNAPSHOT),
        ("request-\ud800", LIGHT_SNAPSHOT),
        (request_id, "not-a-snapshot"),
    ):
        refused = projo.project_answer_result(
            packs.NormalEvidenceEmpty(packs.KIND_EMPTY), bad_request,
            bad_snapshot)
        assert type(refused) is projo.AnswerResultRefused
        assert refused.reason == projo.REASON_BOUND
