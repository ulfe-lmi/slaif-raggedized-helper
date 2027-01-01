"""Checked synthetic layout shapes and strict wire/record admission."""

from dataclasses import FrozenInstanceError, replace
from hashlib import sha256
import json

import pytest

from slaif_raggedized_helper.private_page_layout import (
    LAYOUT_PROMPT,
    PageLayout,
    PageTable,
    encode_page_layout,
    parse_page_layout,
)

_FAILURE = "^private page layout refused$"
_TABLE = PageLayout(
    ("PRETOK / FLOW (L/min)", "Postaja", "Cilj", "Dejansko",
     "ORION", "37", "42", "NIX", "84", "79"),
    False, (PageTable(1, (2, 3, 4), ((5, 6, 7), (8, 9, 10))),), (),
)
_ARROWS = PageLayout(
    ("PUMP OUTLETS", "PUMP", "RAVEN", "LARCH", "RAVEN LIMIT 53 L/min"),
    False, (), ((2, 3), (2, 4)),
)
_EMPTY = PageLayout((), True, (), ())


def test_exact_pinned_prompt():
    prompt = LAYOUT_PROMPT.encode("utf-8")
    assert len(prompt) == 1497
    expected = "5d7829c477b4ec908d5f6de92f8fe5cb0e32de4d449d25b3dd4d32239eb6c5f7"
    assert sha256(prompt).hexdigest() == expected
    assert prompt.endswith(b"\n")


@pytest.mark.parametrize(("value", "canonical"), [
    (_TABLE, b'{"arrows":[],"lines":["PRETOK / FLOW (L/min)","Postaja","Cilj","Dejansko",'
             b'"ORION","37","42","NIX","84","79"],"tables":[{"headers":[2,3,4],'
             b'"rows":[[5,6,7],[8,9,10]],"title":1}],"unreadable":false}'),
    (_ARROWS, b'{"arrows":[[2,3],[2,4]],"lines":["PUMP OUTLETS","PUMP","RAVEN","LARCH",'
              b'"RAVEN LIMIT 53 L/min"],"tables":[],"unreadable":false}'),
    (_EMPTY, b'{"arrows":[],"lines":[],"tables":[],"unreadable":true}'),
])
def test_checked_shapes_roundtrip_exactly(value, canonical):
    parsed = parse_page_layout(canonical.decode())
    assert parsed == value
    assert encode_page_layout(parsed) == canonical
    assert not hasattr(parsed, "__dict__")
    with pytest.raises(FrozenInstanceError):
        parsed.lines = ()
    if parsed.tables:
        assert not hasattr(parsed.tables[0], "__dict__")
        with pytest.raises(FrozenInstanceError):
            parsed.tables[0].rows = ()


def test_literal_text_and_independent_overlapping_arrows_stay_exact():
    raw = (
        '{"lines":["Tlak","Cilj","Črpalka","7 bar","Znak [unreadable]"],'
        '"unreadable":true,"tables":[{"title":null,"headers":[1,2],"rows":[[3,4]]}],'
        '"arrows":[[1,2],[1,3],[2,1]]}'
    )
    typed = parse_page_layout(raw)
    assert typed == PageLayout(
        ("Tlak", "Cilj", "Črpalka", "7 bar", "Znak [unreadable]"),
        True, (PageTable(None, (1, 2), ((3, 4),)),), ((1, 2), (1, 3), (2, 1)),
    )
    encoded = encode_page_layout(typed)
    assert "Črpalka".encode() in encoded
    assert not encoded.endswith(b"\n")
    assert parse_page_layout(encoded.decode()) == typed


def _wire(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


@pytest.mark.parametrize("changes", [
    {"extra": 0}, {"unreadable": 1}, {"lines": {}}, {"tables": {}}, {"arrows": {}},
    {"tables": [{"headers": [2, 3], "rows": [[5, 6]]}]},
    {"tables": [{"title": None, "headers": [2, 3], "rows": [[5, 6]], "extra": 1}]},
    {"tables": [{"title": "printed", "headers": [2, 3], "rows": [[5, 6]]}]},
    {"tables": [{"title": True, "headers": [2, 3], "rows": [[5, 6]]}]},
    {"tables": [{"title": 1.0, "headers": [2, 3], "rows": [[5, 6]]}]},
    {"arrows": [[1, "relation", 2]]}, {"arrows": [[1, 0]]}, {"arrows": [[1, -2]]},
    {"arrows": [[True, 2]]}, {"arrows": [[1, 11]]}, {"arrows": [[1, 1]]},
    {"arrows": [[1, 2], [1, 2]]}, {"arrows": [{"from": 1, "to": 2}]},
    {"arrows": [[1, 2]] * 65},
])
def test_bad_wire_shape_is_refused(changes):
    document = json.loads(encode_page_layout(_TABLE))
    with pytest.raises(ValueError, match=_FAILURE) as caught:
        parse_page_layout(_wire(document | changes))
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize("text", [
    '{"lines":[],"unreadable":true,"tables":[],"arrows":[],"lines":[]}',
    '{"lines":[],"unreadable":true,"tables":[],"arrows":[],"l\\u0069nes":[]}',
    '{"lines":["A"],"unreadable":false,"tables":[{"title":null,"title":1,'
    '"headers":[],"rows":[]}],"arrows":[]}',
    '{"lines":[],"unreadable":true,"tables":[],"arrows":[[1,NaN]]}',
    '{"lines":[],"unreadable":true,"tables":[],"arrows":[[1,Infinity]]}',
    '{"lines":[],"unreadable":true,"tables":[],"arrows":[[1,1000000000000]]}',
    '{"lines":[],"unreadable":true,"tables":[]}',
    '[[]]', 'null',
])
def test_bad_json_is_refused(text):
    with pytest.raises(ValueError, match=_FAILURE):
        parse_page_layout(text)


def test_exact_wire_byte_ceiling():
    wire = encode_page_layout(replace(_EMPTY, lines=("ž",))).decode()
    accepted = wire + " " * (65_536 - len(wire.encode()))
    assert parse_page_layout(accepted) == replace(_EMPTY, lines=("ž",))
    with pytest.raises(ValueError, match=_FAILURE):
        parse_page_layout(accepted + " ")


@pytest.mark.parametrize(("lines", "unreadable"), [
    ((), False), ((" ",), True), (("a\nb",), False), (("a\u2028b",), False),
    (("x" * 1025,), False), (("č" * 1024,) * 5, False), (("x",) * 257, False),
    (("[unreadable]",), False), (("non-scalar surrogate \ud800",), True),
])
def test_literal_limits_apply_to_wire_and_records(lines, unreadable):
    forged = PageLayout(lines, unreadable, (), ())
    with pytest.raises(ValueError, match=_FAILURE):
        encode_page_layout(forged)
    wire = json.dumps(dict(lines=lines, unreadable=unreadable, tables=[], arrows=[]))
    with pytest.raises(ValueError, match=_FAILURE):
        parse_page_layout(wire)


@pytest.mark.parametrize("tables", [
    (PageTable(None, (1,), ((2,),)),),
    (PageTable(None, tuple(range(1, 18)), (tuple(range(18, 35)),)),),
    (PageTable(None, (1, 2), ()),),
    (PageTable(None, (1, 2), ((3, 4),) * 65),),
    (PageTable(None, (1, 2), ((3, 4), (5,))),),
    (PageTable(1, (1, 2), ((3, 4),)),),
    (PageTable(None, (1, 1), ((3, 4),)),),
    (PageTable(None, (1, 2), ((2, 4),)),),
    (PageTable(None, (1, 2), ((3, 4), (3, 5))),),
    (PageTable(None, (1, 2), ((3, 4),)), PageTable(None, (5, 6), ((7, 4),))),
    (PageTable(None, (1, 2), ((3, 4),)),) * 9,
])
def test_invalid_table_constraints_apply_to_wire_and_records(tables):
    lines = tuple(str(i) for i in range(1, 257))
    wire_tables = [dict(title=t.title, headers=t.headers, rows=t.rows) for t in tables]
    with pytest.raises(ValueError, match=_FAILURE):
        parse_page_layout(_wire(dict(lines=lines, unreadable=False, tables=wire_tables, arrows=[])))
    with pytest.raises(ValueError, match=_FAILURE):
        encode_page_layout(PageLayout(lines, False, tables, ()))


@pytest.mark.parametrize("value", [
    {}, object(), replace(_TABLE, lines=list(_TABLE.lines)), replace(_TABLE, unreadable=0),
    replace(_TABLE, lines=(object(),)), replace(_TABLE, tables=list(_TABLE.tables)),
    replace(_TABLE, tables=({"title": None},)),
    replace(_TABLE, tables=(replace(_TABLE.tables[0], headers=[2, 3, 4]),)),
    replace(_TABLE, tables=(replace(_TABLE.tables[0], rows=([5, 6, 7],)),)),
    replace(_TABLE, tables=(replace(_TABLE.tables[0], title=True),)),
    replace(_ARROWS, arrows=([2, 3],)), replace(_ARROWS, arrows=((2, False),)),
    replace(_ARROWS, lines=("secret text",) * 5, arrows=((2, "foreign"),)),
])
def test_encoder_rejects_noncanonical_record_types_without_content(value):
    with pytest.raises(ValueError, match=_FAILURE):
        encode_page_layout(value)


@pytest.mark.parametrize("table,arrows", [
    (PageTable(1, (2, 3), ((4, 5),)), ()),
    (PageTable(None, (1, 2), ((3, 4),)), ()),
    (PageTable(None, (2, 3), ((1, 4),)), ()),
    (None, ((1, 2),)),
    (None, ((2, 1),)),
])
def test_unreadable_position_cannot_take_a_layout_role(table, arrows):
    lines = ("[unreadable]", "a", "b", "c", "d")
    wire_tables = [] if table is None else [
        dict(title=table.title, headers=table.headers, rows=table.rows),
    ]
    wire = _wire(dict(lines=lines, unreadable=True, tables=wire_tables, arrows=arrows))
    with pytest.raises(ValueError, match=_FAILURE):
        parse_page_layout(wire)
    with pytest.raises(ValueError, match=_FAILURE):
        encode_page_layout(PageLayout(lines, True, () if table is None else (table,), arrows))


def test_accepts_maximum_rectangular_row_and_column_counts():
    lines = tuple(str(i) for i in range(1, 257))
    wide = PageTable(None, tuple(range(1, 17)), (tuple(range(17, 33)),))
    tall = PageTable(None, (33, 34), tuple((i, i + 1) for i in range(35, 163, 2)))
    value = PageLayout(lines, False, (wide, tall), tuple((1, i) for i in range(2, 66)))
    assert parse_page_layout(encode_page_layout(value).decode()) == value
