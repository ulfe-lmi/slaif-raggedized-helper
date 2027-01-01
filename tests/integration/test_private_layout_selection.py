"""Private candidate selection framing with synthetic input and no dispatch."""

from dataclasses import replace
from hashlib import sha256
import json

import pytest

from slaif_raggedized_helper import private_layout_selection as selection
from slaif_raggedized_helper.private_layout_selection import (
    build_layout_choice_request,
    parse_layout_selection,
)
from slaif_raggedized_helper.private_visual_quote import build_visual_quote_request
from slaif_raggedized_helper.schema import Capability, TextItem
from test_private_visual_quote import ForeignString, binding as binding, model as model

_REFUSED = "^private layout selection refused$"
_PROMPT_SHA256 = "74a07d5e9bc38317a3c91cc8f606e16b805bbb79c35a8234baae3e16e7d72878"


@pytest.fixture
def choices():
    from slaif_raggedized_helper.private_layout_choices import LayoutChoice

    return (
        LayoutChoice(
            "cell", (1, 2, 5, 4, 7), ("Pretok (L/min)", "Postaja", "ORION", "Dejansko", "42"),
        ),
        LayoutChoice("outgoing", (8, 9, 10), ("PUMP", "RAVEN", "LARCH")),
        LayoutChoice("line", (11,), ('RAVEN LIMIT "53" L/min',)),
    )


def _options(model):
    return dict(
        question="What is the actual flow?", request_id="synthetic-choice",
        model=model, max_output_tokens=64, deadline_seconds=5.0,
    )


@pytest.mark.parametrize("question", ['Ž 流量 "choices": []\n\\next', "🔍" * 8192])
def test_request_with_choices_frames_exact_question_and_keeps_source_identity(
    binding, model, choices, question,
):
    options = _options(model) | {"question": question}
    request = build_layout_choice_request(binding, choices=choices, **options)
    original = build_visual_quote_request(binding, **options)
    assert request.model_dump(exclude={"items"}) == original.model_dump(exclude={"items"})
    assert request.images == [binding.image_ref] and request.model == model
    item, = request.items
    assert type(item) is TextItem
    prompt, newline, data = item.text.rpartition("\n")
    assert newline == "\n" and sha256((prompt + newline).encode()).hexdigest() == _PROMPT_SHA256
    expected = (
        '{"question":' + json.dumps(question, ensure_ascii=False)
        + ',"choices":[{"cell":["Pretok (L/min)","Postaja","ORION","Dejansko","42"]},'
        '{"outgoing":["PUMP","RAVEN","LARCH"]},{"line":"RAVEN LIMIT \\"53\\" L/min"}]}'
    )
    assert data == expected
    assert list(json.loads(data)) == ["question", "choices"]
    assert json.loads(data)["question"] == question

    new_binding = replace(binding, page_number=binding.page_number + 1)
    changed = build_layout_choice_request(new_binding, choices=choices, **options)
    assert changed.items == request.items
    assert changed.images == [new_binding.image_ref] and changed.images != request.images


def test_request_with_choices_refuses_unchecked_candidates(binding, model, choices):
    for invalid in (
        (), list(choices), choices * 22, (object(),), (replace(choices[0], positions=(1,)),),
    ):
        with pytest.raises(ValueError, match=_REFUSED):
            build_layout_choice_request(binding, choices=invalid, **_options(model))


def test_exact_pinned_prompt():
    assert sha256(selection._INSTRUCTIONS.encode()).hexdigest() == _PROMPT_SHA256


@pytest.fixture
def quote_admissions(monkeypatch):
    admitted = []

    def observe(*args, **kwargs):
        request = build_visual_quote_request(*args, **kwargs)
        admitted.append(request)
        return request

    monkeypatch.setattr(selection, "build_visual_quote_request", observe)
    return admitted


@pytest.mark.parametrize("changes", [
    {"question": ""}, {"question": " \n"}, {"question": b"synthetic"},
    {"question": ForeignString("synthetic")}, {"question": "x" * 8193},
    {"question": "\ud800"}, {"request_id": "\udfff"}, {"request_id": "x" * 129},
    {"max_output_tokens": True}, {"max_output_tokens": 0}, {"deadline_seconds": 1},
    {"deadline_seconds": float("inf")}, {"deadline_seconds": float("nan")},
])
def test_invalid_request_fields_have_fixed_refusal(binding, model, changes, quote_admissions):
    with pytest.raises(ValueError, match=_REFUSED) as caught:
        build_layout_choice_request(binding, choices=(), **(_options(model) | changes))
    assert caught.value.__cause__ is caught.value.__context__ is None
    assert not quote_admissions


def test_request_model_and_binding_checks_precede_choices(binding, model, quote_admissions):
    unchecked = replace(binding)
    object.__setattr__(unchecked, "page_number", True)
    denied = model.model_copy(update={"declared_capabilities": frozenset({Capability.TEXT})})
    for image, configured in ((unchecked, model), (binding.image_ref, model), (binding, denied)):
        with pytest.raises(ValueError, match=_REFUSED):
            build_layout_choice_request(image, choices=(), **_options(configured))
    assert not quote_admissions


@pytest.mark.parametrize(("wire", "count", "expected"), [
    ('{"choice":1}', 1, 1), ('{"choice":64}', 64, 64), ('{"choice":null}', 64, None),
    ('{"choic\\u0065":2}', 2, 2),
])
def test_parse_valid_selection(wire, count, expected):
    assert parse_layout_selection(wire, count=count) == expected


def test_parse_exact_byte_boundary():
    wire = '{"choice":null}'
    padding = " " * (1024 - len(wire))
    assert parse_layout_selection(wire + padding, count=1) is None
    with pytest.raises(ValueError, match=_REFUSED):
        parse_layout_selection(wire + padding + " ", count=1)


@pytest.mark.parametrize("wire", [
    "", "null", "[]", '{"choice":1}{}', '{"choice":1,"choice":null}',
    '{"choice":1,"choic\\u0065":null}', '{"choice":1,"other":"synthetic"}',
    '{"Choice":1}', '{"choice":true}', '{"choice":false}', '{"choice":"1"}',
    '{"choice":1.0}', '{"choice":1e0}', '{"choice":-1}', '{"choice":0}', '{"choice":-0}',
    '{"choice":3}', '{"choice":65}', '{"choice":01}', '{"choice":+1}',
    '{"choice":NaN}', '{"choice":Infinity}', '{"choice":-Infinity}',
    '{"choice":[1]}', '{"choice":{"index":1}}', '{"choice":"\ud800"}',
    b'{"choice":1}', ForeignString('{"choice":1}'),
])
def test_parse_invalid_selection_has_fixed_refusal(wire):
    with pytest.raises(ValueError, match=_REFUSED) as caught:
        parse_layout_selection(wire, count=2)
    assert type(caught.value) is ValueError
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize("count", [0, -1, 65, True, 1.0, "1", None])
def test_parse_invalid_count_refuses_even_null(count):
    with pytest.raises(ValueError, match=_REFUSED):
        parse_layout_selection('{"choice":null}', count=count)
