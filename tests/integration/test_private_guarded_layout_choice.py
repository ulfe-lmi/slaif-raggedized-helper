"""One private choice dispatch through the existing guarded Gateway adapter."""

from base64 import b64encode
from dataclasses import FrozenInstanceError, replace
from functools import partial
import json

import pytest

from slaif_raggedized_helper import private_page_transcription as guarded
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayRenderedBudgetObserverWithEnd,
    gateway_backend_fingerprint,
)
from slaif_raggedized_helper.schema import (
    Capability, CompletionOutcome, GeneratorPurpose, UsageMetrics, fingerprint,
)
import test_private_page_observation as fixture
from test_private_guarded_visual_quote import _EVENTS, _record_result

world = fixture.world
_ID = "synthetic-layout-choice"
_QUESTION = 'What is "North"?\nChoose the printed rate.'
_USAGE = UsageMetrics(output_tokens=0)


@pytest.fixture
def choices():
    from slaif_raggedized_helper.private_layout_choices import layout_choices
    from slaif_raggedized_helper.private_page_layout import PageLayout, PageTable

    return layout_choices(PageLayout(
        lines=("Flow (L/min)", "Station", "Rate", "North", "37", "PUMP", "A", "B", "Open"),
        unreadable=False,
        tables=(PageTable(title=1, headers=(2, 3), rows=((4, 5),)),),
        arrows=((6, 7), (6, 8)),
    ))


def _choose(world, choices, **overrides):
    options = dict(
        binding=world.binding, png=fixture._PNG, question=_QUESTION, choices=choices,
        request_id=_ID, model=world.model,
        projector_fingerprint=fixture._PROJECTOR, config=world.config,
        transport=world.transport, budget=world.budget, authorize=world.authorize, end=world.end,
    )
    return guarded.choose_page(**(options | overrides))


def _refused(world, choices, **overrides):
    with pytest.raises(ValueError, match="^private visual layout choice refused$") as caught:
        _choose(world, choices, **overrides)
    assert caught.value.__cause__ is caught.value.__context__ is None


def _receipt(cutoff, outcome=CompletionOutcome.TERMINAL, usage=_USAGE):
    return ("result", cutoff, _ID, outcome, usage)


@pytest.mark.parametrize("choices", [None, (), [], (None,) * 65])
def test_unbounded_or_missing_choices_refuse_before_material(world, choices):
    _refused(world, choices)
    assert world.trace == []


@pytest.mark.parametrize(("selected", "end", "cutoff", "usage"), [
    (1, 120.0, 105.0, _USAGE), (None, 103.0, 103.0, None),
])
def test_exact_guarded_choice(world, choices, monkeypatch, selected, end, cutoff, usage):
    from slaif_raggedized_helper import private_layout_selection as protocol

    text = json.dumps({"choice": selected})
    world.reply = fixture._response(text, usage={"output_tokens": 0} if usage else None)
    parse_selection = protocol.parse_layout_selection

    def parse(body, *, count):
        assert body == text and count == len(choices)
        assert world.trace[-1] == _receipt(cutoff, usage=usage)
        assert fixture._events(world) == _EVENTS[:-1] + ["result"]
        return parse_selection(body, count=count)

    monkeypatch.setattr(protocol, "parse_layout_selection", parse)
    answer = _choose(world, choices, end=end, record_result=partial(_record_result, world))
    assert type(answer) is guarded.PageChoice and answer.choice == selected
    assert fixture._events(world) == _EVENTS[:-1] + ["result", "authorize"]
    assert [event[1] for event in world.trace] == [cutoff] * 6 + [end]
    _, _, request, payload = world.trace[2]
    _, _, path, posted = world.trace[4]
    assert posted is payload and path == "/v1/responses"
    assert request == protocol.build_layout_choice_request(
        world.binding, choices=choices, question=_QUESTION, request_id=_ID,
        model=world.model, max_output_tokens=64, deadline_seconds=cutoff - world.now,
    )
    assert request.purpose is GeneratorPurpose.ANSWER
    assert request.required_capabilities == {
        Capability.TEXT, Capability.VISION, Capability.JSON_MODE,
    }
    assert request.images == [world.binding.image_ref]
    prompt = request.items[0].text
    assert json.loads(prompt.rsplit("\n", 1)[1]) == {
        "question": _QUESTION,
        "choices": [
            {"cell": ["Flow (L/min)", "Station", "North", "Rate", "37"]},
            {"outgoing": ["PUMP", "A", "B"]}, {"line": "Open"},
        ],
    }
    assert json.loads(posted) == {
        "model": world.model.name, "store": False,
        "max_output_tokens": 64, "text": {"format": {"type": "json_object"}},
        "input": [{"type": "message", "role": "user", "content": [
            {"type": "input_text", "text": prompt},
            {"type": "input_image", "image_url":
             "data:image/png;base64," + b64encode(fixture._PNG).decode("ascii")},
        ]}],
    }
    assert answer.binding == world.binding and answer.request_id == _ID
    assert answer.model == world.model and answer.projector_fingerprint == fixture._PROJECTOR
    assert answer.backend_fingerprint == gateway_backend_fingerprint(world.config.route)
    assert answer.prompt_fingerprint == fingerprint(prompt)
    assert answer.usage == usage
    if usage is not None:
        assert world.trace[-2][-1] is not answer.usage
    assert _QUESTION not in repr(answer) and "North" not in repr(answer)
    with pytest.raises(FrozenInstanceError):
        answer.choice = 2


def test_bad_typed_choice_never_reaches_materialization(world, choices):
    bad = replace(choices[0], positions=(True, *choices[0].positions[1:]))
    _refused(world, (bad, *choices[1:]))
    assert world.trace == []


@pytest.mark.parametrize("text", [
    '{"choice":0}', '{"choice":4}', '{"choice":true}', '{"choice":1.0}',
    '{"choice":1,"choice":2}', '{"quote":"private-label"}',
])
def test_malformed_choice_is_accounted_once(world, choices, text):
    world.reply = fixture._response(text, usage={"output_tokens": 0})
    _refused(world, choices, record_result=partial(_record_result, world))
    assert fixture._events(world) == _EVENTS[:-1] + ["result"]
    assert world.trace[-1] == _receipt(105.0)


@pytest.mark.parametrize("case", ["incomplete", "expired", "mutated"])
def test_accounted_result_refuses_before_parsing(world, choices, monkeypatch, case):
    from slaif_raggedized_helper import private_layout_selection as protocol

    status = "incomplete" if case == "incomplete" else "completed"
    world.reply = fixture._response('{"choice":1}', usage={"output_tokens": 0}, status=status)

    def record(*receipt):
        _record_result(world, *receipt)
        if case == "expired":
            world.now = receipt[-1]
        elif case == "mutated":
            # Swapping exact positions leaves the serialized choice text unchanged.
            object.__setattr__(choices[0], "positions", choices[0].positions[::-1])
        return True

    def unexpected_parse(*args, **kwargs):
        pytest.fail("layout selection parsed an incomplete or stale result")

    monkeypatch.setattr(protocol, "parse_layout_selection", unexpected_parse)
    _refused(world, choices, record_result=record)
    assert fixture._events(world) == _EVENTS[:-1] + ["result"]
    outcome = CompletionOutcome.INCOMPLETE if case == "incomplete" else CompletionOutcome.TERMINAL
    assert world.trace[-1] == _receipt(105.0, outcome=outcome)


def test_cutoff_and_mutated_choices_stop_dispatch(world, choices):
    _refused(world, choices, end=world.now)
    assert world.trace == []
    budget = world.budget.observe.callback

    def observe(request, *args):
        result = budget(request, *args)
        object.__setattr__(choices[0], "positions", choices[0].positions[::-1])
        return result

    world.budget = replace(world.budget, observe=GatewayRenderedBudgetObserverWithEnd(observe))
    _refused(world, choices, record_result=partial(_record_result, world))
    assert fixture._events(world) == _EVENTS[:3]


def test_withdrawal_after_parse_withholds_choice(world, choices, monkeypatch):
    from slaif_raggedized_helper import private_layout_selection as protocol

    world.reply = fixture._response('{"choice":1}', usage={"output_tokens": 0})
    parse_selection = protocol.parse_layout_selection

    def parse(body, *, count):
        assert world.trace[-1] == _receipt(105.0)
        selected = parse_selection(body, count=count)
        world.authorize_result = False
        return selected

    monkeypatch.setattr(protocol, "parse_layout_selection", parse)
    _refused(world, choices, record_result=partial(_record_result, world))
    assert fixture._events(world) == _EVENTS[:-1] + ["result", "authorize"]
    assert world.trace[-2:] == [_receipt(105.0), ("authorize", world.end)]
