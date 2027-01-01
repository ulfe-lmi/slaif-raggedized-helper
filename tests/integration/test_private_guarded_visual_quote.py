"""One checked quote dispatch through the real Gateway adapter."""

from base64 import b64encode
from dataclasses import FrozenInstanceError, replace
from functools import partial
import json

import pytest

from slaif_raggedized_helper import private_page_transcription as guarded
from slaif_raggedized_helper import private_visual_quote as quote_protocol
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayRenderedBudgetObserverWithEnd,
    gateway_backend_fingerprint,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport, TransportTimeoutError
from slaif_raggedized_helper.schema import (
    Capability, CompletionOutcome, GeneratorPurpose, TextItem, UsageMetrics, fingerprint,
)
import test_private_page_observation as fixture

world = fixture.world
_QUESTION = 'What is "Flow"?\nRead the visible label.'
_LINE = "  Flow: 37 L/min  "
_EVENTS = ["authorize", "authorize", "budget", "authorize", "post", "authorize"]


def _quote(world, **overrides):
    options = dict(
        binding=world.binding, png=fixture._PNG, question=_QUESTION,
        request_id="synthetic-quote-1", model=world.model,
        projector_fingerprint=fixture._PROJECTOR, config=world.config,
        transport=world.transport, budget=world.budget, authorize=world.authorize, end=world.end,
    )
    return guarded.quote_page(**(options | overrides))


def _refused(world, **overrides):
    with pytest.raises(ValueError, match="^private visual quote refused$") as caught:
        _quote(world, **overrides)
    assert caught.value.__cause__ is caught.value.__context__ is None


def _record_result(world, request_id, outcome, usage, cutoff):
    world.trace.append(("result", cutoff, request_id, outcome, usage))
    return True


def _receipt(cutoff, usage):
    return ("result", cutoff, "synthetic-quote-1", CompletionOutcome.TERMINAL, usage)


@pytest.mark.parametrize(("line", "usage"), [(_LINE, {"output_tokens": 0}), (None, None)])
@pytest.mark.parametrize(("end", "cutoff"), [(120.0, 105.0), (103.0, 103.0)])
def test_exact_guarded_quote(world, line, usage, end, cutoff):
    world.reply = fixture._response(json.dumps({"quote": line}), usage=usage)
    quote = _quote(world, end=end)
    assert type(quote) is guarded.PageQuote and quote.quote == line
    assert fixture._events(world) == _EVENTS
    assert [event[1] for event in world.trace] == [cutoff] * 5 + [end]
    _, _, request, payload = world.trace[2]
    _, _, path, posted = world.trace[4]
    assert posted is payload and path == "/v1/responses"
    assert request == quote_protocol.build_visual_quote_request(
        world.binding, question=_QUESTION, request_id="synthetic-quote-1",
        model=world.model, max_output_tokens=64, deadline_seconds=cutoff - world.now,
    )
    assert request.purpose is GeneratorPurpose.ANSWER
    assert request.required_capabilities == {
        Capability.TEXT, Capability.VISION, Capability.JSON_MODE,
    }
    assert request.images == [world.binding.image_ref]
    prompt = request.items[0].text
    assert json.dumps(_QUESTION) in prompt and fixture._MARKER not in prompt
    assert "[unreadable] L/min" not in prompt and _LINE not in prompt
    assert json.loads(posted) == {
        "model": world.model.name, "store": False,
        "max_output_tokens": 64, "text": {"format": {"type": "json_object"}},
        "input": [{"type": "message", "role": "user", "content": [
            {"type": "input_text", "text": prompt},
            {"type": "input_image", "image_url":
             "data:image/png;base64," + b64encode(fixture._PNG).decode("ascii")},
        ]}],
    }
    assert quote.binding == world.binding and quote.request_id == request.request_id
    assert quote.model == world.model and quote.projector_fingerprint == fixture._PROJECTOR
    assert quote.backend_fingerprint == gateway_backend_fingerprint(world.config.route)
    assert quote.prompt_fingerprint == fingerprint(prompt)
    assert _LINE not in repr(quote) and _QUESTION not in repr(quote)
    if usage is None:
        assert quote.usage is None
    else:
        assert quote.usage.output_tokens == 0 and quote.usage.input_tokens is None
    with pytest.raises(FrozenInstanceError):
        quote.quote = "changed"


@pytest.mark.parametrize("usage", [None, {"output_tokens": 0}])
@pytest.mark.parametrize(("end", "cutoff"), [(120.0, 105.0), (103.0, 103.0)])
def test_attributed_result_precedes_parse_and_release(world, monkeypatch, usage, end, cutoff):
    world.reply = fixture._response(json.dumps({"quote": _LINE}), usage=usage)
    expected_usage = UsageMetrics(output_tokens=0) if usage is not None else None
    parse_quote = quote_protocol.parse_visual_quote

    def parse(text):
        assert fixture._events(world) == _EVENTS[:-1] + ["result"]
        assert world.trace[-1] == _receipt(cutoff, expected_usage)
        return parse_quote(text)

    monkeypatch.setattr(quote_protocol, "parse_visual_quote", parse)
    quote = _quote(world, end=end, record_result=partial(_record_result, world))
    assert quote.quote == _LINE and quote.usage == expected_usage
    assert fixture._events(world) == _EVENTS[:-1] + ["result", "authorize"]
    assert world.trace[-2:] == [_receipt(cutoff, expected_usage), ("authorize", end)]
    if expected_usage is not None:
        assert world.trace[-2][-1] is not quote.usage


@pytest.mark.parametrize("question", [None, " ", "Q" * 8193, "\ud800"])
def test_invalid_question_refuses_before_image_or_budget(world, question):
    _refused(world, question=question)
    assert world.trace == []


@pytest.mark.parametrize("with_result", [False, True])
@pytest.mark.parametrize("text", [
    '{"quote":"[unreadable]"}', '{"quote":"first","quote":"second"}', '{"quote":"two\\nlines"}',
])
def test_bad_quote_refuses_after_one_post(world, monkeypatch, text, with_result):
    world.reply = fixture._response(text, usage={"output_tokens": 0})
    parse_quote = quote_protocol.parse_visual_quote
    seen = []

    def parse(body):
        seen.append((body, world.trace.copy()))
        return parse_quote(body)

    monkeypatch.setattr(quote_protocol, "parse_visual_quote", parse)
    options = {"record_result": partial(_record_result, world)} if with_result else {}
    _refused(world, **options)
    expected_events = _EVENTS[:-1] + (["result"] if with_result else [])
    assert fixture._events(world) == expected_events
    assert seen == [(text, world.trace)]
    if with_result:
        assert world.trace[-1] == _receipt(105.0, UsageMetrics(output_tokens=0))


def test_budget_overflow_refuses_before_dispatch(world):
    world.count = 512 - world.config.output_reserve_tokens + 1
    _refused(world, record_result=partial(_record_result, world))
    assert fixture._events(world) == _EVENTS[:3]


@pytest.mark.parametrize(("phase", "expected"), [
    ("before-image", ["authorize"]),
    ("dispatch", _EVENTS[:4]),
    ("release", _EVENTS),
])
def test_authority_withdrawal(world, monkeypatch, phase, expected):
    world.reply = fixture._response(json.dumps({"quote": _LINE}))
    allowed = phase != "before-image"
    callback = world.authorize
    budget = world.budget.observe.callback
    parse_quote = quote_protocol.parse_visual_quote

    def authorize(binding, cutoff):
        callback(binding, cutoff)
        return allowed

    def observe(*args):
        nonlocal allowed
        result = budget(*args)
        if phase == "dispatch":
            allowed = False
        return result

    def parse(text):
        nonlocal allowed
        result = parse_quote(text)
        if phase == "release":
            allowed = False
        return result

    world.budget = replace(world.budget, observe=GatewayRenderedBudgetObserverWithEnd(observe))
    monkeypatch.setattr(quote_protocol, "parse_visual_quote", parse)
    _refused(world, authorize=authorize, record_result=partial(_record_result, world))
    if phase == "release":
        assert world.trace[-2:] == [_receipt(105.0, None), ("authorize", world.end)]
        expected = expected[:-1] + ["result", "authorize"]
    assert fixture._events(world) == expected


@pytest.mark.parametrize("behavior", ["false", "truthy", "error", "interrupted", "expired"])
def test_result_callback_refusal_stops_before_parse(world, monkeypatch, behavior):
    world.reply = fixture._response(json.dumps({"quote": _LINE}))
    interrupt = KeyboardInterrupt()

    def record(*receipt):
        _record_result(world, *receipt)
        if behavior == "error":
            raise OSError("synthetic result callback failure")
        if behavior == "interrupted":
            raise interrupt
        if behavior == "expired":
            world.now = receipt[-1]
        return {"false": False, "truthy": 1}.get(behavior, True)

    def unexpected_parse(text):
        pytest.fail("quote parsing ran after result callback refusal")

    monkeypatch.setattr(quote_protocol, "parse_visual_quote", unexpected_parse)
    if behavior == "interrupted":
        with pytest.raises(KeyboardInterrupt) as caught:
            _quote(world, record_result=record)
        assert caught.value is interrupt
    else:
        _refused(world, record_result=record)
    assert fixture._events(world) == _EVENTS[:-1] + ["result"]
    assert world.trace[-1] == _receipt(105.0, None)


@pytest.mark.parametrize("drift", ["prompt", "binding", "expiry"])
def test_budget_drift_refuses_before_post(world, drift):
    budget = world.budget.observe.callback

    def observe(request, *args):
        result = budget(request, *args)
        if drift == "prompt":
            request.items[0] = TextItem(text="changed question")
        elif drift == "binding":
            object.__setattr__(world.binding, "page_number", 3)
        else:
            world.now = 105.0
        return result

    world.budget = replace(world.budget, observe=GatewayRenderedBudgetObserverWithEnd(observe))
    _refused(world)
    assert fixture._events(world) == _EVENTS[:3]


@pytest.mark.parametrize("interrupted", [False, True])
def test_possible_dispatch_is_never_replayed(world, monkeypatch, interrupted):
    original_post = GatewayTransport.post_json
    fault = KeyboardInterrupt() if interrupted else TransportTimeoutError(
        "synthetic unknown completion", dispatched=True,
    )

    def post(*args, **kwargs):
        original_post(*args, **kwargs)
        raise fault

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    if interrupted:
        with pytest.raises(KeyboardInterrupt) as caught:
            _quote(world)
        assert caught.value is fault
    else:
        _refused(world)
    assert fixture._events(world) == _EVENTS[:-1]
