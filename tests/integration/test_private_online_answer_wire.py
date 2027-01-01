"""Focused witnesses for the bounded 16.3 answer response wire
(objective 014, PAR-014-ANSWER-WIRE-A).

One heavy integration case composes the genuine released normal
retained answer over the retained proof fixture under the
established provider, prompt and authority behavior, projects it
through the reviewed answer result projector and stages the explicit
16.3 complete JSON: the staged document keeps the actual validated
text and the ordered server citation associations with the genuine
version association, the original offsets and the existing
server-owned source path for its exact revision and original span,
the established external application retrieval label and the
coherent degradation information,
and the unavailable usage and observations are explicit absence -
never estimates from character counts or timings from another
operation.  The distinct insufficient successful no-answer shape
and the provider boundary, the fixed content-free refusal
vocabulary, the bounded preflight refusal before source text or
list materialization and the exact encoded ceiling are witnessed
with the locked synthetic setup.  Baseline NOT_RUN. DHA NONE.
"""
import dataclasses
import json
from pathlib import Path

import pytest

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
from test_private_evidence_retained_fixture import (  # noqa: F401
    retained_proof_world,
)
from test_private_ranked_originals import _excerpt_provider

from slaif_raggedized_helper import (
    citation_registry as cr,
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
    private_online_answer_wire as awire,
)
from slaif_raggedized_helper import (
    private_online_search_result as sres,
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

_WORKTREE = Path(__file__).resolve().parents[2]

SNAPSHOT_ID = "sha256:" + "a" * 64
REVISION_ID = "sha256:" + "b" * 64
SOURCE_PATH = "/v1/sources/" + REVISION_ID + "/spans/" + "c" * 64
ALT_REVISION_ID = "sha256:" + "e" * 64
ALT_SOURCE_PATH = "/v1/sources/" + ALT_REVISION_ID + "/spans/" + "f" * 64

USAGE_ABSENT = {"source": None, "input_tokens": None,
                "output_tokens": None}
TIMINGS_ABSENT = {"retrieval": None, "reranking": None,
                  "generation": None}


def _refused(result, reason):
    # The bounded fixed content-free refusal: no staged bytes and no
    # candidate value, key, path or text content.
    assert type(result) is awire.AnswerWireRefused
    assert result.kind == awire.KIND_REFUSED
    assert result.reason == reason


def _citation(**overrides):
    values = {
        "short_id": "E1",
        "document_id": "doc-1",
        "revision_id": REVISION_ID,
        "title": "Reservation manual",
        "version": "2",
        "block_id": "block-1",
        "start": 0,
        "end": 106,
        "source_path": SOURCE_PATH,
    }
    values.update(overrides)
    return projo.AnswerCitationCandidate(**values)


def _candidate(**overrides):
    values = {
        "kind": projo.KIND_ANSWERED,
        "request_id": "request-1",
        "snapshot_id": SNAPSHOT_ID,
        "answer": "Explanation supported by the supplied passages [E1].",
        "citations": (_citation(),),
        "stage_kind": ordering.KIND_RERANKED,
        "degradation_reason": None,
    }
    values.update(overrides)
    return projo.AnswerResultCandidate(**values)


def _insufficient(reason=None, citations=(), request_id="request-1",
                  snapshot_id=SNAPSHOT_ID):
    return projo.InsufficientResultCandidate(
        projo.KIND_INSUFFICIENT, request_id, snapshot_id, reason,
        citations)


def test_module_origin_and_public_surface():
    # This lane's product module at its exact path in this
    # worktree, with the closed public surface and the fixed
    # refusal vocabulary.
    assert awire.__file__ == str(
        _WORKTREE / "src" / "slaif_raggedized_helper"
        / "private_online_answer_wire.py")
    assert awire.__all__ == (
        "AnswerWireRefused", "AnswerWireStaged",
        "stage_answer_response_wire")
    assert awire.KIND_STAGED == "STAGED"
    assert awire.KIND_REFUSED == "REFUSED"
    assert awire.STATUS_ANSWERED == "answered"
    assert awire.STATUS_INSUFFICIENT == "insufficient_evidence"
    assert [f.name for f in dataclasses.fields(awire.AnswerWireStaged)] \
        == ["kind", "payload"]
    assert [f.name for f in dataclasses.fields(awire.AnswerWireRefused)] \
        == ["kind", "reason"]
    staged = awire.AnswerWireStaged(awire.KIND_STAGED, b"{}")
    with pytest.raises(dataclasses.FrozenInstanceError):
        staged.kind = "X"


def test_genuine_answered_candidate_stages_the_16_3_document(
        retained_proof_world, server, monkeypatch):  # noqa: F811
    fixture = retained_proof_world
    world = fixture["world"]
    key = _key_x(fixture)
    provider = _excerpt_provider(
        {key: _authority(dict(rows=fixture["rows"]), "b0")})
    request_id = "request-014-answer-wire-staging"
    _, expected_spans = _expected_ordered(fixture)
    native_blocks = _blocks_by_id(fixture)
    expected_parts = [
        native_blocks[b].text[start:end]
        for b, start, end, _ in expected_spans
    ]
    items = [TextItem(text=QUESTION)]
    items.extend(
        TextItem(text=f"[history:{role}] {text}")
        for role, text in HISTORY)
    version = world["scope_b"].version
    rendered = "\n".join(
        f"[E{index}] version {json.dumps(version, ensure_ascii=True)} "
        f"{text}"
        for index, text in enumerate(expected_parts, 1))
    items.append(TextItem(text="Evidence:\n" + rendered))
    expected_request = GeneratorRequest(
        request_id=request_id, purpose=GeneratorPurpose.ANSWER,
        items=items, model=ModelIdentity(name=MODEL),
        max_output_tokens=RESERVE, deadline_seconds=DEADLINE,
        # The fixed non-empty HISTORY of this fixture selects the
        # admitted follow-up trusted instruction bytes.
        instructions=generation.EVIDENCE_INSTRUCTIONS_FOLLOWUP)
    response = json.dumps(dict(
        status="answered", answer="synthetic answer",
        citations=["E1"]))
    peer = loopback_scenario(server, answer_text=response)
    config = make_config(peer.url)
    exact_payload = expected_payload(expected_request, config)
    capacity = count_units(exact_payload) + RESERVE
    observe, _attempts, _counts = make_observe(
        capacity, gateway_backend_fingerprint(config.route))
    generator = _guarded_generator(
        config, observe=observe, capacity=capacity)

    def authorize(boundary, admission, identity):
        assert identity == key
        return provider(boundary, admission, identity)

    source_budget = sum(len(part) for part in expected_parts)
    monkeypatch.setattr(generation, "monotonic_ns", iter((50, 20_999_999)).__next__)
    result = normal.compose_normal_evidence_answer(
        fixture["result"], world["store"], world["derived"],
        str(fixture["root"]), fixture["owner"], authorize,
        count=1, end=fixture["end"], request_id=request_id,
        budget=source_budget, count_sequence=_character_count,
        question=QUESTION, history=HISTORY, generator=generator,
        output_reserve=RESERVE, deadline_seconds=DEADLINE,
        **_support_kwargs(fixture))
    assert type(result) is normal.NormalEvidenceAnswer
    assert peer.count(RESPONSES_PATH) == 1
    candidate = projo.project_answer_result(
        result, request_id, fixture["final"])
    assert type(candidate) is projo.AnswerResultCandidate
    assert candidate.kind == projo.KIND_ANSWERED
    assert candidate.degradation_reason is None
    stored = result.pack._registry._pack.selectors[0]
    row = fixture["rows"]["b0"]
    # The staged document: the explicit 16.3 field set, in order.
    staged = awire.stage_answer_response_wire(candidate, 1048576)
    assert type(staged) is awire.AnswerWireStaged
    assert staged.kind == awire.KIND_STAGED
    document = json.loads(staged.payload.decode("utf-8"))
    assert list(document) == [
        "request_id", "snapshot_id", "status", "answer", "citations",
        "retrieval_mode", "degraded", "limitations", "usage",
        "timings_ms",
    ]
    assert document["request_id"] == request_id
    assert document["snapshot_id"] == fixture["final"]
    assert document["status"] == "answered"
    # The genuine versioned text.
    assert document["answer"] == "synthetic answer"
    assert document["retrieval_mode"] == sres.MODE_RERANKED
    assert document["degraded"] is False
    assert document["limitations"] == []
    # The exact ordered source path linkage, checked against the
    # retained fixture data and the reviewed returned-citation join.
    citations = document["citations"]
    assert len(citations) == len(candidate.citations)
    for index, (doc_citation, citation) in enumerate(
            zip(citations, candidate.citations), 1):
        assert list(doc_citation) == [
            "id", "document_id", "document_revision", "title",
            "product_version", "source_spans", "source_path",
        ]
        assert doc_citation["id"] == f"E{index}"
        assert doc_citation["document_id"] == citation.document_id
        assert doc_citation["document_revision"] == citation.revision_id
        assert doc_citation["title"] == citation.title
        assert doc_citation["product_version"] == citation.version
        spans = doc_citation["source_spans"]
        assert len(spans) == 1
        assert list(spans[0]) == ["block_id", "start", "end"]
        assert spans[0] == {
            "block_id": citation.block_id,
            "start": citation.start,
            "end": citation.end,
        }
        assert doc_citation["source_path"] == citation.source_path
    citation = candidate.citations[0]
    assert citation.source_path == cr.source_path(stored)
    prefix = f"/v1/sources/{row['revision_id']}/spans/"
    assert citation.source_path.startswith(prefix)
    int(citation.source_path[len(prefix):], 16)
    # The genuine version association and the admitted identity.
    assert citation.version == world["scope_b"].version
    assert citation.title == world["rev_b"].source.title
    assert citation.document_id == row["document_id"]
    assert citation.revision_id == row["revision_id"]
    # Native offsets and the loopback provider's independent 5/1
    # observations retain their exact values. The guarded call has a
    # generation measurement and the projection has no query observation.
    assert citations[0]["source_spans"][0]["start"] == citation.start
    assert citations[0]["source_spans"][0]["end"] == citation.end
    if citation.start == 0:
        assert b'"start":0' in staged.payload
    assert document["usage"] == {
        "source": "gateway", "input_tokens": 5, "output_tokens": 1,
    }
    assert document["timings_ms"] == {"retrieval": None, "reranking": None, "generation": 20}
    assert b'"input_tokens":5' in staged.payload
    assert b'"output_tokens":1' in staged.payload
    assert b'"retrieval":null' in staged.payload
    # The exact ceiling: the document at its exact encoded length
    # stages and one less byte refuses.
    ceiling = len(staged.payload)
    exact = awire.stage_answer_response_wire(candidate, ceiling)
    assert type(exact) is awire.AnswerWireStaged
    assert exact.payload == staged.payload
    _refused(
        awire.stage_answer_response_wire(candidate, ceiling - 1),
        awire.REASON_CEILING)


@pytest.mark.parametrize(
    ("input_tokens", "output_tokens"),
    [(0, 1), (10, None), (None, 2**63 - 1)],
)
def test_observed_usage_fits_its_exact_encoded_ceiling(
        input_tokens, output_tokens, monkeypatch):
    legacy = _candidate(citations=(_citation(end=9),))
    absent = awire.stage_answer_response_wire(legacy, 4096)
    expected = json.loads(absent.payload)
    assert expected["usage"] == USAGE_ABSENT
    expected["usage"] = {
        "source": "gateway",
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
    }
    encoded = json.dumps(expected, ensure_ascii=False, separators=(",", ":")).encode()
    candidate = dataclasses.replace(
        legacy, usage=generation.EvidenceUsageObservation(
            legacy.request_id, input_tokens, output_tokens),
    )
    assert awire.stage_answer_response_wire(candidate, len(encoded)).payload == encoded

    def unexpected_payload(_candidate):
        pytest.fail("the structural preflight admitted a one-byte-short ceiling")

    monkeypatch.setattr(awire, "_payload", unexpected_payload)
    _refused(
        awire.stage_answer_response_wire(candidate, len(encoded) - 1),
        awire.REASON_CEILING,
    )


@pytest.mark.parametrize("usage", [
    {"input_tokens": 1},
    generation.EvidenceUsageObservation("other-request", 1, None),
    generation.EvidenceUsageObservation("request-1", None, None),
    generation.EvidenceUsageObservation("request-1", True, 1),
    generation.EvidenceUsageObservation("request-1", 1, 0.0),
    generation.EvidenceUsageObservation("request-1", -1, 1),
    generation.EvidenceUsageObservation("request-1", 1, 2**63),
])
def test_invalid_observed_usage_refuses_before_serialization(usage, monkeypatch):
    def unexpected_payload(_candidate):
        pytest.fail("invalid usage reached document materialization")

    monkeypatch.setattr(awire, "_payload", unexpected_payload)
    _refused(
        awire.stage_answer_response_wire(_candidate(usage=usage), 4096),
        awire.REASON_CANDIDATE,
    )


@pytest.mark.parametrize(("query_ns", "generation_ns", "degraded", "expected"), [
    pytest.param((0, 10_999_999), 2**63 - 1, False, (0, 10, 9_223_372_036_854),
                 id="measured-widths"),
    pytest.param((120_000_000_000, None), None, True, (120_000, None, None),
                 id="rrf-only"),
    pytest.param(None, 0, False, (None, None, 0), id="generation-only"),
    pytest.param(None, None, False, (None, None, None), id="all-absent"),
])
def test_observed_timings_fit_the_exact_encoded_ceiling(
        query_ns, generation_ns, degraded, expected, monkeypatch):
    legacy = _candidate(citations=(_citation(end=9),))
    if degraded:
        legacy = dataclasses.replace(
            legacy, stage_kind=ordering.KIND_RRF_ONLY,
            degradation_reason="reranker unavailable")
    absent = awire.stage_answer_response_wire(legacy, 4096)
    document = json.loads(absent.payload)
    assert document["timings_ms"] == TIMINGS_ABSENT
    document["timings_ms"] = dict(zip(("retrieval", "reranking", "generation"), expected))
    encoded = json.dumps(document, ensure_ascii=False, separators=(",", ":")).encode()
    candidate = dataclasses.replace(
        legacy,
        query_timing=None if query_ns is None else query.RetainedQueryTiming(
            legacy.request_id, legacy.snapshot_id, *query_ns),
        generation_timing=None if generation_ns is None else generation.EvidenceGenerationTiming(
            legacy.request_id, generation_ns),
    )
    assert awire.stage_answer_response_wire(candidate, len(encoded)).payload == encoded

    def unexpected_payload(_candidate):
        pytest.fail("the timing preflight admitted a one-byte-short ceiling")

    monkeypatch.setattr(awire, "_payload", unexpected_payload)
    _refused(
        awire.stage_answer_response_wire(candidate, len(encoded) - 1),
        awire.REASON_CEILING,
    )


@pytest.mark.parametrize(("field", "timing"), [
    pytest.param("query_timing", {"retrieval_ns": 10}, id="query-shape"),
    pytest.param("query_timing", query.RetainedQueryTiming("other", SNAPSHOT_ID, 0, 1),
                 id="query-request"),
    pytest.param("query_timing", query.RetainedQueryTiming("request-1", REVISION_ID, 0, 1),
                 id="query-snapshot"),
    pytest.param("query_timing", query.RetainedQueryTiming("request-1", SNAPSHOT_ID, 0, True),
                 id="query-bool"),
    pytest.param("query_timing", query.RetainedQueryTiming("request-1", SNAPSHOT_ID, 0, None),
                 id="query-stage"),
    pytest.param("generation_timing", generation.EvidenceGenerationTiming("other", 0),
                 id="generation-request"),
    pytest.param("generation_timing", generation.EvidenceGenerationTiming("request-1", -1),
                 id="generation-negative"),
])
def test_invalid_observed_timing_refuses_before_serialization(field, timing, monkeypatch):
    def unexpected_payload(_candidate):
        pytest.fail("invalid timing reached document materialization")

    monkeypatch.setattr(awire, "_payload", unexpected_payload)
    _refused(awire.stage_answer_response_wire(_candidate(**{field: timing}), 4096),
             awire.REASON_CANDIDATE)


def test_insufficient_keeps_the_distinct_no_answer_shape():
    # The genuinely empty path: the provider absence, no reason, no
    # citations and no fabricated evidence.
    staged = awire.stage_answer_response_wire(
        _insufficient(None), 4096)
    assert type(staged) is awire.AnswerWireStaged
    document = json.loads(staged.payload.decode("utf-8"))
    assert document["status"] == "insufficient_evidence"
    assert document["answer"] is None
    assert document["citations"] == []
    assert document["retrieval_mode"] is None
    assert document["degraded"] is None
    assert document["limitations"] == []
    assert document["usage"] == USAGE_ABSENT
    assert document["timings_ms"] == TIMINGS_ABSENT
    # The fixed observed reasons are the only limitations.
    for reason in ("span insufficient", "ceiling exceeded",
                   "bound insufficient", "insufficient-evidence"):
        staged = awire.stage_answer_response_wire(
            _insufficient(reason), 4096)
        document = json.loads(staged.payload.decode("utf-8"))
        assert document["status"] == "insufficient_evidence"
        assert document["answer"] is None
        assert document["citations"] == []
        assert document["limitations"] == [reason]
    # A synthetic arbitrary reason is not a fixed observed reason.
    _refused(
        awire.stage_answer_response_wire(
            _insufficient("synthetic arbitrary reason"), 4096),
        awire.REASON_CANDIDATE)
    # The no-answer shape carries no fabricated evidence.
    _refused(
        awire.stage_answer_response_wire(
            _insufficient(None, citations=(_citation(),)), 4096),
        awire.REASON_CANDIDATE)


def test_provider_failure_remains_eligible_for_the_refusal_projection():
    # The typed upstream failure is not staged as a successful 16.3
    # document: it remains eligible for the already reviewed fixed
    # refusal projection, and the projected refusal and the unknown
    # shapes are refused without staged bytes.
    for reason in generation.PROVIDER_REASONS:
        candidate = projo.ProviderFailureCandidate(
            projo.KIND_PROVIDER_FAILURE, "request-1", SNAPSHOT_ID,
            reason)
        _refused(awire.stage_answer_response_wire(candidate, 4096),
                 awire.REASON_CANDIDATE)
    _refused(awire.stage_answer_response_wire(
        projo.AnswerResultRefused(projo.KIND_REFUSED,
                                  projo.REASON_BOUND), 4096),
        awire.REASON_CANDIDATE)
    _refused(awire.stage_answer_response_wire(object(), 4096),
             awire.REASON_CANDIDATE)
    # The bound identity is re-admitted on the non-answer paths too.
    for bad_request in ("", "r" * 129, 7, None):
        _refused(awire.stage_answer_response_wire(
            _insufficient(None, request_id=bad_request), 4096),
            awire.REASON_CANDIDATE)
    _refused(awire.stage_answer_response_wire(
        _insufficient(None, request_id="r\ud800q"), 4096),
        awire.REASON_TEXT)
    _refused(awire.stage_answer_response_wire(
        _insufficient(None, snapshot_id="not-a-snapshot"), 4096),
        awire.REASON_CANDIDATE)
    # The fixed owner outcomes project to the same no-answer shape.
    for owner_result in (
            packs.NormalEvidenceEmpty(packs.KIND_EMPTY),
            packs.NormalEvidenceInsufficient(
                packs.KIND_INSUFFICIENT, packs.INSUFF_SPAN),
            generation.EvidenceInsufficient()):
        candidate = projo.project_answer_result(
            owner_result, "request-1", SNAPSHOT_ID)
        assert type(candidate) is projo.InsufficientResultCandidate
        staged = awire.stage_answer_response_wire(candidate, 4096)
        document = json.loads(staged.payload.decode("utf-8"))
        assert document["status"] == "insufficient_evidence"
        assert document["answer"] is None
        assert document["citations"] == []
        assert document["limitations"] == (
            [candidate.reason] if candidate.reason is not None else [])


def test_malformed_answered_candidate_refusals_are_fixed_and_safe():
    staged = awire.stage_answer_response_wire(_candidate(), 4096)
    assert type(staged) is awire.AnswerWireStaged
    # The approved private stage exposes the established external
    # application retrieval label.
    document = json.loads(staged.payload.decode("utf-8"))
    assert document["retrieval_mode"] == sres.MODE_RERANKED
    # The bound identity.
    for bad_request in ("", "r" * 129, 7, None):
        _refused(awire.stage_answer_response_wire(
            _candidate(request_id=bad_request), 4096),
            awire.REASON_CANDIDATE)
    _refused(awire.stage_answer_response_wire(
        _candidate(request_id="r\ud800q"), 4096),
        awire.REASON_TEXT)
    for bad_snapshot in ("", "sha256:" + "a" * 63,
                         "sha256:" + "A" * 64, 7):
        _refused(awire.stage_answer_response_wire(
            _candidate(snapshot_id=bad_snapshot), 4096),
            awire.REASON_CANDIDATE)
    # The kind and the answer text.
    _refused(awire.stage_answer_response_wire(
        _candidate(kind=projo.KIND_INSUFFICIENT), 4096),
        awire.REASON_CANDIDATE)
    for bad_answer in ("", "a" * (generation.MAX_ANSWER_CHARS + 1), 7, None):
        _refused(awire.stage_answer_response_wire(
            _candidate(answer=bad_answer), 4096),
            awire.REASON_CANDIDATE)
    _refused(awire.stage_answer_response_wire(
        _candidate(answer="a\ud800b"), 4096),
        awire.REASON_TEXT)
    # The citation tuple.
    for bad_citations in ((), list(_candidate().citations)):
        _refused(awire.stage_answer_response_wire(
            _candidate(citations=bad_citations), 4096),
            awire.REASON_CANDIDATE)
    _refused(awire.stage_answer_response_wire(
        _candidate(citations=(object(),)), 4096),
        awire.REASON_CANDIDATE)
    # The bounded citation identifier fields.
    for field in ("short_id", "document_id", "title", "block_id"):
        _refused(awire.stage_answer_response_wire(
            _candidate(citations=(_citation(**{field: ""}),)), 4096),
            awire.REASON_CANDIDATE)
    for field, limit in (("document_id", cr.MAX_DOCUMENT_ID),
                         ("title", 256), ("block_id", cr.MAX_BLOCK_ID)):
        _refused(awire.stage_answer_response_wire(
            _candidate(citations=(_citation(
                **{field: "d" * (limit + 1)}),)), 4096),
            awire.REASON_CANDIDATE)
    _refused(awire.stage_answer_response_wire(
        _candidate(citations=(_citation(short_id="E123"),)), 4096),
        awire.REASON_CANDIDATE)
    _refused(awire.stage_answer_response_wire(
        _candidate(citations=(_citation(short_id=7),)), 4096),
        awire.REASON_CANDIDATE)
    for bad_short in ("E0", "E17", "F1", "e1", "E", "E1x", "E01",
                      "E16 ", " E1"):
        _refused(awire.stage_answer_response_wire(
            _candidate(citations=(_citation(short_id=bad_short),)),
            4096), awire.REASON_CANDIDATE)
    # The allocated domain stages at its exact bound labels.
    for good_short in ("E1", "E16"):
        staged = awire.stage_answer_response_wire(
            _candidate(citations=(_citation(short_id=good_short),)),
            4096)
        assert type(staged) is awire.AnswerWireStaged
    _refused(awire.stage_answer_response_wire(
        _candidate(citations=(_citation(revision_id="x" * 72),)),
        4096), awire.REASON_CANDIDATE)
    for bad_version in (7, "v" * 257):
        _refused(awire.stage_answer_response_wire(
            _candidate(citations=(_citation(version=bad_version),)),
            4096), awire.REASON_CANDIDATE)
    _refused(awire.stage_answer_response_wire(
        _candidate(citations=(_citation(version="v\ud800"),)), 4096),
        awire.REASON_TEXT)
    # The exact native offset arithmetic.
    for bad_start in (True, False, "0", -1, 106, 107,
                      cr.MAX_BLOCK_CHARS, None):
        _refused(awire.stage_answer_response_wire(
            _candidate(citations=(_citation(start=bad_start),)),
            4096), awire.REASON_CANDIDATE)
    for bad_end in (True, False, "106", -1, 0, cr.MAX_BLOCK_CHARS + 1,
                    None):
        _refused(awire.stage_answer_response_wire(
            _candidate(citations=(_citation(end=bad_end),)), 4096),
            awire.REASON_CANDIDATE)
    # The existing server-owned source reference.
    for bad_path in (
            "", 7,
            "/v1/sources/" + REVISION_ID + "/spans/" + "c" * 63,
            "/v1/sources/" + REVISION_ID + "/spans/" + "C" * 64,
            "/v2/sources/" + REVISION_ID + "/spans/" + "c" * 64,
            "/v1/sources/sha256:" + "a" * 63 + "/spans/" + "c" * 64,
            "/v1/sources/" + REVISION_ID + "/spans/"
            + "c" * 32 + "g" * 32,
    ):
        _refused(awire.stage_answer_response_wire(
            _candidate(citations=(_citation(source_path=bad_path),)),
            4096), awire.REASON_CANDIDATE)
    # The bound canonical revision: the revision embedded in the
    # source path must equal the citation revision.
    _refused(awire.stage_answer_response_wire(
        _candidate(citations=(_citation(
            revision_id=ALT_REVISION_ID, source_path=SOURCE_PATH),)),
        4096), awire.REASON_CANDIDATE)
    # A regular well-formed alternate-revision reference stages.
    staged = awire.stage_answer_response_wire(
        _candidate(citations=(_citation(
            revision_id=ALT_REVISION_ID,
            source_path=ALT_SOURCE_PATH),)),
        4096)
    assert type(staged) is awire.AnswerWireStaged
    document = json.loads(staged.payload.decode("utf-8"))
    assert document["citations"][0]["document_revision"] == \
        ALT_REVISION_ID
    # The approved private stage and the coherent degradation.
    for bad_stage, bad_reason in (
            (ordering.KIND_RERANKED, "reranker unavailable"),
            (ordering.KIND_RRF_ONLY, None),
            (ordering.KIND_RRF_ONLY, "synthetic degradation"),
            ("STAGE-UNKNOWN", None),
            (7, None),
    ):
        _refused(awire.stage_answer_response_wire(
            _candidate(stage_kind=bad_stage,
                       degradation_reason=bad_reason), 4096),
            awire.REASON_STAGE)
    # The exact string kinds and the exact string-or-absent reason
    # fields are admitted before any finite set membership.
    _refused(awire.stage_answer_response_wire(
        _candidate(kind=7), 4096), awire.REASON_CANDIDATE)
    _refused(awire.stage_answer_response_wire(
        _candidate(degradation_reason=["reranker unavailable"]), 4096),
        awire.REASON_STAGE)
    _refused(awire.stage_answer_response_wire(
        projo.InsufficientResultCandidate(
            7, "request-1", SNAPSHOT_ID, None, ()),
        4096), awire.REASON_CANDIDATE)
    _refused(awire.stage_answer_response_wire(
        _insufficient({"synthetic": "reason"}), 4096),
        awire.REASON_CANDIDATE)
    _refused(awire.stage_answer_response_wire(
        _insufficient(["span insufficient"]), 4096),
        awire.REASON_CANDIDATE)
    _refused(awire.stage_answer_response_wire(
        _insufficient(None, citations=[]), 4096),
        awire.REASON_CANDIDATE)
    # The coherent RRF-only degradation stages with its fixed
    # reason and the distinct degraded flag, under the established
    # external application retrieval label.
    rrf_candidate = _candidate(
        stage_kind=ordering.KIND_RRF_ONLY,
        degradation_reason="deadline exceeded")
    staged = awire.stage_answer_response_wire(rrf_candidate, 4096)
    document = json.loads(staged.payload.decode("utf-8"))
    assert document["retrieval_mode"] == sres.MODE_RRF_ONLY
    assert document["degraded"] is True
    assert document["limitations"] == ["deadline exceeded"]
    assert list(document) == [
        "request_id", "snapshot_id", "status", "answer", "citations",
        "retrieval_mode", "degraded", "limitations", "usage",
        "timings_ms",
    ]
    # The exact ceiling and order are preserved under the label.
    ceiling = len(staged.payload)
    exact = awire.stage_answer_response_wire(rrf_candidate, ceiling)
    assert type(exact) is awire.AnswerWireStaged
    assert exact.payload == staged.payload
    _refused(awire.stage_answer_response_wire(
        rrf_candidate, ceiling - 1), awire.REASON_CEILING)


def test_preflight_refuses_before_source_text_materialization():
    # A ceiling below the finite structural lower bound refuses
    # before any source text or citation list is materialized.
    _refused(awire.stage_answer_response_wire(_candidate(), 1),
             awire.REASON_CEILING)
    _refused(awire.stage_answer_response_wire(_insufficient(None), 1),
             awire.REASON_CEILING)
    wide = _candidate(
        answer="a" * generation.MAX_ANSWER_CHARS,
        citations=tuple(
            _citation(
                document_id="d" * cr.MAX_DOCUMENT_ID,
                title="t" * 256,
                version="v" * 256,
                block_id="b" * cr.MAX_BLOCK_ID,
                start=0,
                end=cr.MAX_BLOCK_CHARS,
            )
            for _ in range(cr.MAX_PROPOSAL)),
    )
    _refused(awire.stage_answer_response_wire(wide, 4096),
             awire.REASON_CEILING)
    # The exact encoded ceiling over the wide document.
    staged = awire.stage_answer_response_wire(wide, 1048576)
    assert type(staged) is awire.AnswerWireStaged
    ceiling = len(staged.payload)
    exact = awire.stage_answer_response_wire(wide, ceiling)
    assert type(exact) is awire.AnswerWireStaged
    assert exact.payload == staged.payload
    _refused(awire.stage_answer_response_wire(wide, ceiling - 1),
             awire.REASON_CEILING)
    # The trusted positive transport byte ceiling is an int of at
    # least one; anything else refuses at the ceiling.
    for bad in (0, -1, True, 1.5, "1024", None):
        _refused(awire.stage_answer_response_wire(_candidate(), bad),
                 awire.REASON_CEILING)


def test_null_zero_fidelity_and_strict_utf8_round_trip():
    # The measured zero from the trusted stage keeps its exact
    # zero: the zero native offset stages as 0, never null.
    staged = awire.stage_answer_response_wire(_candidate(), 4096)
    document = json.loads(staged.payload.decode("utf-8"))
    assert document["citations"][0]["source_spans"][0]["start"] == 0
    assert b'"start":0' in staged.payload
    # The genuine version association and the explicit absence of
    # the unavailable one.
    assert document["citations"][0]["product_version"] == "2"
    staged = awire.stage_answer_response_wire(
        _candidate(citations=(_citation(version=None),)), 4096)
    document = json.loads(staged.payload.decode("utf-8"))
    assert document["citations"][0]["product_version"] is None
    # The ordered server citation associations keep released order.
    first = _citation(short_id="E1", block_id="block-1", start=0,
                      end=10)
    second = _citation(
        short_id="E2", block_id="block-2", start=20, end=40,
        source_path="/v1/sources/" + REVISION_ID + "/spans/" + "d" * 64)
    staged = awire.stage_answer_response_wire(
        _candidate(citations=(first, second)), 4096)
    document = json.loads(staged.payload.decode("utf-8"))
    assert [c["id"] for c in document["citations"]] == ["E1", "E2"]
    assert document["citations"][1]["source_path"].endswith("d" * 64)
    # Legitimate repeated associations keep their released order.
    staged = awire.stage_answer_response_wire(
        _candidate(citations=(_citation(), _citation())), 4096)
    document = json.loads(staged.payload.decode("utf-8"))
    assert [c["id"] for c in document["citations"]] == ["E1", "E1"]
    # The strict UTF-8 round trip keeps the exact code points of
    # the actual validated text.
    answer = "caf\u00e9 \u4e16\u754c \u2014 answer [E1]."
    staged = awire.stage_answer_response_wire(
        _candidate(answer=answer), 4096)
    document = json.loads(staged.payload.decode("utf-8"))
    assert document["answer"] == answer
    assert document["answer"].encode("utf-8") == answer.encode("utf-8")
    # No estimation: the unavailable usage and observations are
    # explicit absence in every staged document.
    assert document["usage"] == USAGE_ABSENT
    assert document["timings_ms"] == TIMINGS_ABSENT
