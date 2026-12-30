"""Loopback tests for the follow-up wording and bounded evidence outcomes."""

import json

import pytest

from slaif_raggedized_helper import private_evidence_generation as evidence

import test_private_evidence_generation as fixture
from test_private_evidence_generation import excerpt_world  # noqa: F401

_SUFFIX = (
    " Use conversation history only to identify the subject and version when the question "
    "leaves them implicit. Only the final Evidence item supplies facts and citation IDs. "
    "Disregard measurements and citation labels in history. If the requested fact is "
    "missing from Evidence, return insufficient-evidence."
)
_QUESTION = "Kakšna je nastavitev?"
_HISTORY = (
    ("user", "Kaj pravi priročnik za različico 1?"),
    ("assistant", "[E99] Nastavitev je 99 ms."),
)


@pytest.mark.parametrize(("history", "reply", "expected"), [
    pytest.param((), fixture.INSUFFICIENT_JSON, evidence.EvidenceInsufficient(),
                 id="ordinary-insufficient"),
    pytest.param(_HISTORY, fixture.INSUFFICIENT_JSON, evidence.EvidenceInsufficient(),
                 id="followup-insufficient"),
    pytest.param(_HISTORY, '{"status":"clarification-required","citations":[]}',
                 evidence.EvidenceClarification(), id="followup-clarification"),
    pytest.param(_HISTORY, '{"status":"answered","answer":"99 ms","citations":["E99"]}',
                 None, id="history-only-citation"),
])
def test_history_subject_request_and_result(
    excerpt_world, tmp_path, server, history, reply, expected,  # noqa: F811
):
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    owner, _, _, tail, full, pack = fixture._setup(excerpt_world, root, tmp_path)
    try:
        recorder = fixture.loopback_scenario(server, answer_text=reply)
        config = fixture.make_config(recorder.url)
        request, evidence_text = fixture._rendered_request(
            _QUESTION, history, tail, full, response_language="sl",
        )
        expected_body = fixture.expected_payload(request, config)
        units = fixture.count_units(expected_body)
        capacity = units + fixture.RESERVE
        fingerprint = fixture.gateway_backend_fingerprint(config.route)
        observe, _, counts = fixture.make_observe(capacity, fingerprint)
        generator = fixture._guarded_generator(config, observe=observe, capacity=capacity)

        def generate():
            return evidence.generate_evidence_answer(
                question=_QUESTION,
                history=history,
                pack=pack,
                request_id=fixture.REQUEST_ID,
                generator=generator,
                release_guard=fixture._make_guard(),
                operation_end=fixture.owner_end(30.0),
                output_reserve=fixture.RESERVE,
                deadline_seconds=fixture.DEADLINE,
                response_language="sl",
            )

        if expected is None:
            with pytest.raises(evidence.EvidenceCitationFailure) as refused:
                generate()
            assert refused.value.reason == "unknown-id"
        else:
            assert generate() == expected

        posted, = recorder.requests
        assert posted.path == fixture.RESPONSES_PATH
        assert posted.body == expected_body
        assert counts == [(units, 0)]
        document = json.loads(posted.body)
        expected_suffix = (
            fixture.EXPECTED_FOLLOWUP_INSTRUCTIONS.removeprefix(
                fixture.EXPECTED_INSTRUCTIONS,
            ).encode()
            if history else b""
        )
        ordinary = fixture.EXPECTED_INSTRUCTIONS.encode()
        instructions = document["instructions"].encode()
        assert instructions[:len(ordinary)] == ordinary
        assert instructions[len(ordinary):] == expected_suffix
        suffix = _SUFFIX.encode()
        assert instructions.count(suffix) == (1 if history else 0)
        if history:
            assert instructions.endswith(suffix)
        message, = document["input"]
        assert message["role"] == "user"
        assert message["content"] == [{"type": "input_text", "text": text} for text in (
            _QUESTION,
            *(f"[history:{role}] {text}" for role, text in history),
            '[response_language] "sl"',
            evidence_text,
        )]
        assert "[E99]" not in message["content"][-1]["text"]
    finally:
        owner.close()
