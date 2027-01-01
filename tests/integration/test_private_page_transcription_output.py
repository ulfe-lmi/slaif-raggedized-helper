"""Bounded synthetic inputs to the literal page transcription parser."""

from dataclasses import FrozenInstanceError
import json
import traceback

import pytest

from slaif_raggedized_helper import private_page_transcription_output as output

_ERROR = "^private page transcription refused$"


def _wire(lines, unreadable=False):
    return json.dumps({"lines": lines, "unreadable": unreadable}, ensure_ascii=False)


def test_same_unicode_whitespace_and_repeated_rows_are_preserved():
    lines = ["  e\u0301 ž 🧪 \u00a0", "測定  0.05 mL ", "測定  0.05 mL "]
    record = output.parse_page_transcription(_wire(lines))
    assert type(record) is output.PageTranscription
    assert record.lines == tuple(lines)
    assert record.unreadable is False
    assert not hasattr(record, "__dict__")
    with pytest.raises(FrozenInstanceError):
        record.unreadable = True


@pytest.mark.parametrize(("lines", "unreadable"), [
    ([], True),
    (["[unreadable]"], True),
    (["  1.[unreadable] mL  ", "row remains visible"], True),
    (["only the visible portion"], True),
    (["row remains visible"], False),
])
def test_unreadable_contract_accepts_literal_observations(lines, unreadable):
    record = output.parse_page_transcription(_wire(lines, unreadable))
    assert record.lines == tuple(lines)
    assert record.unreadable is unreadable


@pytest.mark.parametrize("lines", [
    ["r"] * 256,
    ["🧪" * 1024],
    ["é" * 1024] * 4,
])
def test_exact_line_count_character_and_aggregate_byte_caps(lines):
    assert output.parse_page_transcription(_wire(lines)).lines == tuple(lines)


@pytest.mark.parametrize("lines", [
    ["r"] * 257,
    ["x" * 1025],
    ["é" * 1024] * 4 + ["x"],
])
def test_one_beyond_each_line_limit_refuses(lines):
    with pytest.raises(ValueError, match=_ERROR):
        output.parse_page_transcription(_wire(lines))


def test_wire_byte_cap_is_checked_before_decode(monkeypatch):
    wire = _wire(["é"])
    exact = wire + " " * (65_536 - len(wire.encode("utf-8")))
    assert len(exact.encode("utf-8")) == 65_536
    assert output.parse_page_transcription(exact).lines == ("é",)

    def decode(*args, **kwargs):
        pytest.fail("the over-cap wire reached JSON decoding")

    monkeypatch.setattr(output.json, "loads", decode)
    with pytest.raises(ValueError, match=_ERROR):
        output.parse_page_transcription(exact + " ")


@pytest.mark.parametrize("text", [
    b'{"lines":["row"],"unreadable":false}',
    None,
    "{" + "[" * 1100 + "]" * 1100 + "}",
    "[" * 3000 + "null" + "]" * 3000,
    '["row", false]',
    '{"lines":["row"]}',
    '{"unreadable":false}',
    '{"lines":["row"],"unreadable":false,"extra":null}',
    '{"lines":["row"],"lines":["another row"],"unreadable":false}',
    '{"lines":["row"],"unreadable":false,"unreadable":true}',
    r'{"lines":["row"],"l\u0069nes":["another row"],"unreadable":false}',
    '{"lines":["row"],"unreadable":false} another object',
    '{"lines":["row",],"unreadable":false}',
    '{"lines":"row","unreadable":false}',
    '{"lines":[["row"]],"unreadable":false}',
    '{"lines":[1],"unreadable":false}',
    '{"lines":[null],"unreadable":false}',
    '{"lines":[true],"unreadable":false}',
    '{"lines":[NaN],"unreadable":false}',
    '{"lines":["row"],"unreadable":0}',
    '{"lines":["row"],"unreadable":1}',
    '{"lines":["row"],"unreadable":"true"}',
    '{"lines":["row"],"unreadable":null}',
    '{"lines":[],"unreadable":false}',
    '{"lines":["a [unreadable] b"],"unreadable":false}',
    r'{"lines":["\ud800"],"unreadable":true}',
    r'{"lines":["a\udfff"],"unreadable":false}',
    '{"lines":["\ud800"],"unreadable":true}',
])
def test_invalid_wire_has_a_fixed_content_free_error(text):
    with pytest.raises(ValueError, match=_ERROR) as caught:
        output.parse_page_transcription(text)
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize("line", [
    "", "   ", "\u00a0", "a\x00b", "a\x1fb", "a\x7fb", "a\x85b",
    "a\tb", "a\rb", "a\nb", "a\u2028b", "a\u2029b",
])
def test_blank_lines_and_controls_refuse(line):
    with pytest.raises(ValueError, match=_ERROR):
        output.parse_page_transcription(_wire([line], True))


def test_repr_and_error_diagnostics_omit_the_literal_observation():
    marker = "synthetic non-authoritative marker"
    record = output.parse_page_transcription(_wire([marker]))
    assert marker not in repr(record)
    assert marker not in str(record)
    with pytest.raises(ValueError) as caught:
        output.parse_page_transcription(_wire([marker + "\n"]))
    error = caught.value
    assert traceback.format_exception_only(type(error), error) == [
        "ValueError: private page transcription refused\n",
    ]


def test_parser_preserves_the_original_interruption(monkeypatch):
    fault = KeyboardInterrupt("synthetic non-authoritative marker")

    def decode(*args, **kwargs):
        raise fault

    monkeypatch.setattr(output.json, "loads", decode)
    with pytest.raises(KeyboardInterrupt) as caught:
        output.parse_page_transcription(_wire(["row"]))
    assert caught.value is fault
