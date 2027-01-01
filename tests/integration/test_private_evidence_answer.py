"""Focused end-to-end witness for the private normal retained evidence
answer entry (objective 013).

One joined integration case over the reviewed normal retained answer
entry (``private_evidence_answer.compose_normal_evidence_answer``) and the
cited-original reopen entry it binds (``private_citation_source.
open_answer_citation_source``): genuine retained rank output with an
accepted original support member under one held catalog, a reranked top
distinct from fused-first, and the complete original warning qualifier.
Each phase compares independent literal bytes and offsets, then checks the
exact whole-group source admission and separately the full rendered payload
seen by the controlled gateway.  A one-under required source count yields
insufficient evidence with zero gateway calls, a one-under full rendered
count also yields zero gateway calls, an allowable attempt yields linked
approved citation IDs, a fabricated ID is refused, a fresh disallowance
before gateway exposure yields zero POSTs, a fresh disallowance after
completion yields no released answer or citations, and a later source open
is tied to the exact approved row with the independent same-content
replacement refusal.
"""
import json
import time

import pytest

import test_contextualization_owned_reuse as v2
from test_evidence_original_support import (
    DOC,
    GRANTS_DENIED,
    _authority,
    support_world,  # noqa: F401
)
from test_parent_request_seam_composition import TEMPLATE_ID
from test_private_citation_source import (
    SUPPLIED,
    _install_policy_world,
    _policy_scope_digest,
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
    private_citation_source as source,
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
    provenance_records as p,
)
from slaif_raggedized_helper import (
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper.schema import (
    GeneratorPurpose,
    GeneratorRequest,
    ModelIdentity,
    TextItem,
)


def _character_count(sequence):
    """The trusted count operation: the strict UTF-8 character count of
    the complete exact ordered candidate evidence sequence."""
    return sum(len(text) for group in sequence for text in group)


def _blocks_by_id(f):
    d = f["world"]
    deadline_ms = int((f["end"] - time.monotonic()) * 1000)
    loaded = catalog.load_retained_enriched_catalog(
        f["owner"], d["store"], d["derived"], str(f["root"]),
        deadline_ms=deadline_ms)
    blocks_by_id = {}
    for raw_block in loaded.blocks:
        block = p.admit_record("Block", raw_block)
        blocks_by_id.setdefault(block.block_id, block)
    return blocks_by_id


def _key_x(f):
    row = f["rows"]["b0"]
    return (row["document_id"], row["revision_id"], row["scope_sha256"])


def _unit_intervals(f):
    d = f["world"]
    return {
        d["ml_block"].block_id: [(f["warning"].start,
                                  f["warning"].end)],
        d["alpha_block"].block_id: [(d["alpha_start"],
                                     d["alpha_end"])],
    }


def _covered_by_unit(f, block_id, start, stop):
    for unit_start, unit_end in _unit_intervals(f).get(block_id, ()):
        if unit_start <= start and stop <= unit_end:
            return True
        if unit_start < stop and start < unit_end:
            return "partial"
    return False


def _b0_spans(f):
    """Literal inventory of this fixture's original and retained b0."""
    heading = "# Café guide\n"
    warning = "Café\u0301 résumé: naïve café. 世界你好. Привет свет.\n"
    following = "alpha beta gamma delta epsilon. " * 179 + "world"
    assert DOC.encode("utf-8") == (heading + "\n" + warning + "\n" + following).encode("utf-8")

    blocks = _blocks_by_id(f)
    chunk = f["world"]["chunk_b0"]
    fragments = chunk.fragments
    assert len(fragments) == 4
    records = (
        (0, "section:1/line:1", "heading", 13, heading),
        (1, "section:1/line:2", "text", 1, "\n"),
        (2, "section:1/line:3", "text", 45, warning),
        (3, "section:1/line:4", "text", 1, "\n"),
    )
    for fragment, (order, anchor, kind, stop, text) in zip(fragments, records, strict=True):
        assert type(fragment) is p.SourceFragment
        block = blocks[fragment.block_id]
        assert block.revision_id == chunk.revision_id
        assert (block.order, block.anchor, block.kind, block.origin) == (
            order, anchor, kind, "native",
        )
        assert (fragment.start, fragment.end, len(block.text)) == (0, stop, stop)
        assert fragment.copied_text.encode("utf-8") == block.text.encode("utf-8") == text.encode(
            "utf-8"
        )

    alpha = blocks[f["world"]["alpha_block"].block_id]
    assert (alpha.order, alpha.anchor) == (4, "section:1/line:5")
    assert alpha.text.encode("utf-8") == following.encode("utf-8")
    assert all(fragment.block_id != alpha.block_id for fragment in fragments)

    # The first blank sits between the complete heading and prose records.
    # The second is terminal in b0 after the complete prose record.
    # The following partial contributor spans are accounted for separately.
    return tuple((fragments[i].block_id, 0, records[i][3]) for i in (0, 2))


def _expected_ordered(f):
    d = f["world"]
    b0_spans = _b0_spans(f)
    states = [
        _covered_by_unit(f, b, s, e) for (b, s, e) in b0_spans
    ]
    assert all(state is False or state is True for state in states)
    expected = [
        (d["ml_block"].block_id, f["warning"].start,
         f["warning"].end, d["chunk_b0"].chunk_id)
    ]
    expected += [
        (d["alpha_block"].block_id, fragment.start, fragment.end,
         d["chunk_b3"].chunk_id) for fragment in d["b3_alpha_frags"]
    ]
    expected += [
        (b, s, e, d["chunk_b0"].chunk_id)
        for (b, s, e), state in zip(b0_spans, states)
        if not state
    ]
    return b0_spans, expected


def _support_kwargs(f):
    return dict(
        support_plan=f["plan"],
        annotation_owner=f["annotation_owner"],
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
        warning=f["warning"],
    )


@pytest.mark.parametrize(
    "phase", ("pass", "source_under", "render_under",
              "deny_before", "deny_after", "invalid_id")
)
def test_normal_composition(
        retained_proof_world, tmp_path, monkeypatch, server, phase):  # noqa: F811
    fixture = retained_proof_world
    world = fixture["world"]
    key = _key_x(fixture)
    provider = _excerpt_provider({key: _authority(dict(rows=fixture["rows"]), "b0")})
    request_id = "request-013-retained-bridge"
    _, expected_spans = _expected_ordered(fixture)
    native_blocks = _blocks_by_id(fixture)
    expected_parts = [native_blocks[b].text[start:end] for b, start, end, _ in expected_spans]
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
        # The fixed non-empty HISTORY of this module selects the
        # admitted follow-up trusted instruction bytes.
        instructions=generation.EVIDENCE_INSTRUCTIONS_FOLLOWUP,
    )
    citation = "E999" if phase == "invalid_id" else "E1"
    response = json.dumps(dict(status="answered", answer="synthetic answer", citations=[citation]))
    peer = loopback_scenario(server, answer_text=response)
    config = make_config(peer.url)
    exact_payload = expected_payload(expected_request, config)
    capacity = count_units(exact_payload) + RESERVE - (phase == "render_under")
    observe, attempts, counts = make_observe(capacity, gateway_backend_fingerprint(config.route))
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
    requested_stages = {"deny_before": "before_exposure", "deny_after": "after_completion"}
    observations = []

    def authorize(boundary, admission, identity):
        assert identity == key
        observations.append((boundary, identity, admission.snapshot_id, admission.core_sha256))
        if requested_stages.get(phase) == boundary:
            return _authority(dict(rows=fixture["rows"]), "b0", grants=GRANTS_DENIED)
        return provider(boundary, admission, identity)

    source_budget = sum(len(part) for part in expected_parts) - (phase == "source_under")

    def invoke():
        return normal.compose_normal_evidence_answer(
            fixture["result"], world["store"], world["derived"],
            str(fixture["root"]), fixture["owner"], authorize,
            count=1, end=fixture["end"], request_id=request_id,
            budget=source_budget, count_sequence=_character_count,
            question=QUESTION, history=HISTORY, generator=generator,
            output_reserve=RESERVE, deadline_seconds=DEADLINE,
            **_support_kwargs(fixture)
        )

    if phase in requested_stages:
        with pytest.raises(generation.EvidenceGenerationRefused) as exc:
            invoke()
        assert exc.value.reason == ("guard" if phase == "deny_before" else "release")
        assert peer.count(RESPONSES_PATH) == (phase == "deny_after")
        return
    if phase == "invalid_id":
        with pytest.raises(generation.EvidenceCitationFailure) as exc:
            invoke()
        assert exc.value.reason == "unknown-id"
        assert peer.count(RESPONSES_PATH) == 1
        return
    result = invoke()
    if phase == "source_under":
        assert type(result) is packs.NormalEvidenceInsufficient
        assert result.reason == packs.INSUFF_EVIDENCE
        assert peer.count(RESPONSES_PATH) == 0
        assert attempts == []
        return
    if phase == "render_under":
        assert type(result) is generation.EvidenceProviderFailure
        assert peer.count(RESPONSES_PATH) == 0
        return
    assert type(result) is normal.NormalEvidenceAnswer
    answer, pack = result.answer, result.pack
    assert type(answer) is generation.EvidenceAnswer
    assert answer.citations[0].evidence is pack.excerpts[0]
    assert peer.count(RESPONSES_PATH) == 1
    assert peer.requests[0].body == exact_payload
    assert len(attempts) == 1 and counts == [(count_units(exact_payload), 0)]
    assert [observation[0] for observation in observations[-2:]] == [
        "before_exposure", "after_completion",
    ]
    old_scope, changed_scope = world["scope_b"], world["scope_t"]
    assert old_scope.document_id == changed_scope.document_id
    assert old_scope.revision_id != changed_scope.revision_id
    assert world["rev_b"].source.sha256 == world["rev_t"].source.sha256

    def open_warning(scope, scope_patch, name):
        documents = [(scope.document_id, [(scope.revision_id, _policy_scope_digest(scope))])]
        _, _, reader, counts = _install_policy_world(
            tmp_path, scope_patch, name, versions=(scope.version,), documents=documents
        )
        return counts, lambda: source.open_answer_citation_source(
            answer, pack, request_id, "E1", world["store"], world["derived"],
            str(fixture["root"]), fixture["owner"], reader, SUPPLIED,
            end=time.monotonic() + 20.0
        )

    with monkeypatch.context() as allowed_patch:
        counts, action = open_warning(old_scope, allowed_patch, "reader-allowed")
        record = action()
        assert record.span_bytes == fixture["oracle"]["warning_bytes"]
        assert (record.snapshot_id, record.revision_id, record.block_id) == (
            fixture["final"], old_scope.revision_id, world["ml_block"].block_id
        )
        assert (record.start, record.end) == (fixture["warning"].start, fixture["warning"].end)
        assert counts["match_operations"] == [("sources:read",)]
    with monkeypatch.context() as denied_patch:
        counts, action = open_warning(changed_scope, denied_patch, "reader-newer")
        with pytest.raises(source.CitationSourceError, match="answer citation source refused"):
            action()
        assert counts["match_operations"] == [("sources:read",)]
    assert fixture["owner"].check() == fixture["held"]
