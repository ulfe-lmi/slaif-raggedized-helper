"""Synthetic evidence-owner timing through the guarded Gateway path."""

import json
from dataclasses import FrozenInstanceError, replace

import pytest
from test_gateway_rendered_budget_witness import (
    RESPONSES_PATH,
    _guarded_generator,
    _PreSendFailOnceTransport,
    _real_transport,
    count_units,
    expected_payload,
    gateway_backend_fingerprint,
    make_config,
    make_observe,
    owner_end,
)
from test_private_evidence_generation import (
    ANSWER_TEXT,
    ANSWERED_JSON,
    DEADLINE,
    HISTORY,
    INSUFFICIENT_JSON,
    QUESTION,
    REQUEST_ID,
    RESERVE,
    _gateway,
    _make_guard,
    _rendered_request,
    _setup,
    _usage_scenario,
    excerpt_world,  # noqa: F401
)

from slaif_raggedized_helper import private_evidence_generation as pegen


@pytest.fixture
def answer_context(excerpt_world, tmp_path):  # noqa: F811
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    owner, _, _, ex_tail, ex_full, pack = _setup(excerpt_world, root, tmp_path)
    try:
        yield pack, ex_tail, ex_full
    finally:
        owner.close()


def _answer(pack, generator, guard):
    return pegen.generate_evidence_answer(
        question=QUESTION,
        history=HISTORY,
        pack=pack,
        request_id=REQUEST_ID,
        generator=generator,
        release_guard=guard,
        operation_end=owner_end(),
        output_reserve=RESERVE,
        deadline_seconds=DEADLINE,
    )


def test_guarded_elapsed_includes_retry_and_excludes_owner_work(
    answer_context, server, monkeypatch,
):
    pack, ex_tail, ex_full = answer_context
    peer = _usage_scenario(server, {"input_tokens": 5, "output_tokens": 1})
    config = make_config(peer.url, max_retries=1)
    request, _ = _rendered_request(QUESTION, HISTORY, ex_tail, ex_full)
    payload = expected_payload(request, config)
    capacity = count_units(payload) + RESERVE
    observe, calls, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route))

    elapsed_clock = 100
    events = []

    def step(event, ns):
        nonlocal elapsed_clock
        events.append(event)
        elapsed_clock += ns

    def sample():
        events.append("sample")
        return elapsed_clock

    def timed_observe(*args, **kwargs):
        step("gateway observation", 11)
        return observe(*args, **kwargs)

    transport = _PreSendFailOnceTransport(_real_transport(peer))
    post = transport.post_json

    def timed_post(*args, **kwargs):
        step("gateway transport", 19)
        return post(*args, **kwargs)

    monkeypatch.setattr(transport, "post_json", timed_post)
    generator = _guarded_generator(
        config, observe=timed_observe, capacity=capacity, transport=transport,
    )
    render = pegen._render_items
    interpret = pegen._strict_json_object

    def timed_render(*args, **kwargs):
        step("owner rendering", 101)
        return render(*args, **kwargs)

    def timed_interpret(text):
        step("owner interpretation", 103)
        return interpret(text)

    def guard(stage, checked_pack):
        assert checked_pack is pack
        step(stage, 107)
        return True

    monkeypatch.setattr(pegen, "monotonic_ns", sample)
    monkeypatch.setattr(pegen, "_render_items", timed_render)
    monkeypatch.setattr(pegen, "_strict_json_object", timed_interpret)
    result = _answer(pack, generator, guard)

    assert events == [
        "owner rendering", "before_exposure", "sample",
        "gateway observation", "gateway transport",
        "gateway observation", "gateway transport", "sample",
        "after_completion", "owner interpretation",
    ]
    assert len(calls) == 2
    assert calls[0][0] == calls[1][0] == payload
    assert peer.count(RESPONSES_PATH) == 1
    assert peer.requests[0].body == payload
    assert type(result) is pegen.EvidenceAnswer
    assert result.answer == ANSWER_TEXT
    assert tuple(c.association.short_id for c in result.citations) == ("E1", "E2")
    assert result.citations[0].evidence is ex_tail
    assert result.citations[1].evidence is ex_full
    assert result.usage == pegen.EvidenceUsageObservation(REQUEST_ID, 5, 1)
    assert result.generation_timing == pegen.EvidenceGenerationTiming(REQUEST_ID, 60)
    assert result.generation_timing.is_valid_for(REQUEST_ID)


def test_zero_elapsed_with_missing_usage(answer_context, server, monkeypatch):
    pack, ex_tail, ex_full = answer_context
    peer = _usage_scenario(server, None)
    generator, _, _, _, _ = _gateway(peer, QUESTION, HISTORY, ex_tail, ex_full)
    monkeypatch.setattr(pegen, "monotonic_ns", lambda: 10)

    result = _answer(pack, generator, _make_guard())

    assert peer.count(RESPONSES_PATH) == 1
    assert result.usage is None
    assert result.generation_timing == pegen.EvidenceGenerationTiming(REQUEST_ID, 0)
    assert result.generation_timing.is_valid_for(REQUEST_ID)


def test_invalid_samples_leave_answer_and_usage_available(
    answer_context, server, monkeypatch,
):
    pack, ex_tail, ex_full = answer_context
    peer = _usage_scenario(server, {"input_tokens": 0, "output_tokens": 1})
    generator, _, _, _, _ = _gateway(peer, QUESTION, HISTORY, ex_tail, ex_full)
    cases = (
        (None, 10), (10, None), (True, 10), (0, False),
        (0.0, 10), (0, float("nan")), (0, float("inf")),
        (-1, 10), (10, 9), (0, 2**63),
    )
    for pair in cases:
        samples = iter(pair)
        monkeypatch.setattr(pegen, "monotonic_ns", samples.__next__)
        result = _answer(pack, generator, _make_guard())
        assert type(result) is pegen.EvidenceAnswer
        assert result.answer == ANSWER_TEXT
        assert result.usage == pegen.EvidenceUsageObservation(REQUEST_ID, 0, 1)
        assert result.generation_timing is None
        with pytest.raises(StopIteration):
            next(samples)
    assert peer.count(RESPONSES_PATH) == len(cases)


def test_nonanswers_have_no_timing(answer_context, server, monkeypatch):
    pack, ex_tail, ex_full = answer_context
    cases = (
        (INSUFFICIENT_JSON, "completed", pegen.EvidenceInsufficient),
        (json.dumps({"status": "clarification-required", "citations": []}),
         "completed", pegen.EvidenceClarification),
        (ANSWERED_JSON, "incomplete", pegen.EvidenceProviderFailure),
    )
    for reply, status, expected_type in cases:
        peer = _usage_scenario(
            server, {"input_tokens": 5, "output_tokens": 1},
            answer_text=reply, status=status,
        )
        generator, _, _, _, _ = _gateway(peer, QUESTION, HISTORY, ex_tail, ex_full)
        samples = iter((10, 15))
        monkeypatch.setattr(pegen, "monotonic_ns", samples.__next__)
        result = _answer(pack, generator, _make_guard())
        assert peer.count(RESPONSES_PATH) == 1
        assert type(result) is expected_type
        assert not hasattr(result, "generation_timing")


def test_guarded_interruption_propagates(answer_context, server, monkeypatch):
    pack, ex_tail, ex_full = answer_context
    peer = _usage_scenario(server, None)
    config = make_config(peer.url)
    request, _ = _rendered_request(QUESTION, HISTORY, ex_tail, ex_full)
    capacity = count_units(expected_payload(request, config)) + RESERVE

    def interrupted_observation(*args, **kwargs):
        raise KeyboardInterrupt

    generator = _guarded_generator(
        config, observe=interrupted_observation, capacity=capacity)
    guard = _make_guard()
    samples = iter((10,))
    monkeypatch.setattr(pegen, "monotonic_ns", samples.__next__)

    with pytest.raises(KeyboardInterrupt):
        _answer(pack, generator, guard)

    assert peer.count(RESPONSES_PATH) == 0
    assert guard.stages == [("before_exposure", pack)]


@pytest.mark.parametrize("duration", [None, False, -1, 0.0, float("nan"), float("inf"), 2**63])
def test_timing_validation_rejects_malformed_duration(duration):
    assert not pegen.EvidenceGenerationTiming(REQUEST_ID, duration).is_valid_for(REQUEST_ID)


def test_observation_identity_bounds_and_answer_compatibility():
    class DerivedRequestId(str):
        pass

    timing = pegen.EvidenceGenerationTiming(REQUEST_ID, 2**63 - 1)
    assert timing.is_valid_for(REQUEST_ID)
    assert not timing.is_valid_for("other-request")
    assert not timing.is_valid_for(DerivedRequestId(REQUEST_ID))
    for invalid_id in ("", "r" * 129, DerivedRequestId(REQUEST_ID), True):
        assert not replace(timing, request_id=invalid_id).is_valid_for(invalid_id)
    assert not hasattr(timing, "__dict__")
    with pytest.raises(FrozenInstanceError):
        timing.generation_ns = 0

    usage = pegen.EvidenceUsageObservation(REQUEST_ID, 3, 5)
    prior = pegen.EvidenceAnswer(ANSWER_TEXT, (), usage)
    measured = replace(prior, generation_timing=timing)
    assert prior.generation_timing is None
    assert measured == prior
    assert hash(measured) == hash(prior) == hash((ANSWER_TEXT, (), usage))
    assert repr(measured) == repr(prior)
    assert "generation_timing" not in repr(measured)
