"""Bounded choices over checked synthetic table and diagram layouts."""

from dataclasses import FrozenInstanceError, replace
import json

import pytest

from slaif_raggedized_helper.private_layout_choices import (
    LayoutChoice,
    encode_choices,
    layout_choices,
)
from slaif_raggedized_helper.private_page_layout import PageLayout, PageTable, parse_page_layout

_FAILURE = "^private layout choices refused$"
_TABLE = (
    '{"arrows":[],"lines":["PRETOK / FLOW (L/min)","Postaja","Cilj","Dejansko",'
    '"ORION","37","42","NIX","84","79"],"tables":[{"headers":[2,3,4],'
    '"rows":[[5,6,7],[8,9,10]],"title":1}],"unreadable":false}'
)
_DIAGRAM = (
    '{"arrows":[[2,3],[2,4]],"lines":["PUMP OUTLETS","PUMP","RAVEN","LARCH",'
    '"RAVEN LIMIT 53 L/min"],"tables":[],"unreadable":false}'
)


def test_checked_table_cells_keep_exact_roles_and_order():
    choices = layout_choices(parse_page_layout(_TABLE))
    assert tuple(choice.positions for choice in choices) == (
        (1, 2, 5, 3, 6), (1, 2, 5, 4, 7), (1, 2, 8, 3, 9), (1, 2, 8, 4, 10),
    )
    assert encode_choices(choices) == (
        '[{"cell":["PRETOK / FLOW (L/min)","Postaja","ORION","Cilj","37"]},'
        '{"cell":["PRETOK / FLOW (L/min)","Postaja","ORION","Dejansko","42"]},'
        '{"cell":["PRETOK / FLOW (L/min)","Postaja","NIX","Cilj","84"]},'
        '{"cell":["PRETOK / FLOW (L/min)","Postaja","NIX","Dejansko","79"]}]'
    )
    assert not hasattr(choices[0], "__dict__")
    assert "ORION" not in repr(choices[0])
    with pytest.raises(FrozenInstanceError):
        choices[0].kind = "line"


def test_checked_diagram_keeps_complete_outgoing_group_and_unused_lines():
    choices = layout_choices(parse_page_layout(_DIAGRAM))
    assert choices == (
        LayoutChoice("outgoing", (2, 3, 4), ("PUMP", "RAVEN", "LARCH")),
        LayoutChoice("line", (1,), ("PUMP OUTLETS",)),
        LayoutChoice("line", (5,), ("RAVEN LIMIT 53 L/min",)),
    )
    assert encode_choices(choices) == (
        '[{"outgoing":["PUMP","RAVEN","LARCH"]},{"line":"PUMP OUTLETS"},'
        '{"line":"RAVEN LIMIT 53 L/min"}]'
    )


def test_order_follows_tables_and_edge_positions_without_merging_printed_labels():
    layout = parse_page_layout(json.dumps({
        "lines": ["Title A", "Key", "Value", "K", "7", "Title B", "Key", "Value", "K", "7",
                  "Node", "Node", "Črpalka", "Next", "Printed"],
        "unreadable": False,
        "tables": [
            {"title": 6, "headers": [7, 8], "rows": [[9, 10]]},
            {"title": 1, "headers": [2, 3], "rows": [[4, 5]]},
        ],
        "arrows": [[12, 14], [11, 14], [12, 13], [11, 12]],
    }))
    choices = layout_choices(layout)
    assert tuple(choice.positions for choice in choices) == (
        (6, 7, 9, 8, 10), (1, 2, 4, 3, 5), (12, 14, 13), (11, 14, 12), (15,),
    )
    output = encode_choices(choices)
    assert '"outgoing":["Node","Next","Črpalka"]' in output
    assert '"outgoing":["Node","Next","Node"]' in output


@pytest.mark.parametrize("layout", [
    object(),
    PageLayout((), True, (), ()),
    PageLayout(("A",), True, (), ()),
    PageLayout(("A", "[unreadable]"), False, (), ()),
    PageLayout(("A", "B", "C", "D"), False, (PageTable(None, (1, 2), ((3, 4),)),), ()),
    PageLayout(("A", "B"), False, (), ((True, 2),)),
    PageLayout(("A", "B"), False, (), ((1, 2), (1, 2))),
    PageLayout(("A", "B", "C"), False, (), ((1, 1),)),
    PageLayout(("Same", "Same"), False, (), ()),
    PageLayout(("A", "B", "A", "B"), False, (), ((1, 2), (3, 4))),
    PageLayout(tuple(str(i) for i in range(65)), False, (), ()),
    PageLayout(tuple(str(i) for i in range(256)), False, (
        PageTable(1, (2, 3, 4), tuple((i, i + 1, i + 2) for i in range(5, 104, 3))),
    ), ()),
])
def test_bad_layouts_refuse_as_a_whole(layout):
    with pytest.raises(ValueError, match=_FAILURE) as caught:
        layout_choices(layout)
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize("choices", [
    (), [], [LayoutChoice("line", (1,), ("A",))],
    (object(),), (LayoutChoice("unknown", (1,), ("A",)),),
    (LayoutChoice("cell", (1,), ("A",)),), (LayoutChoice("outgoing", (1,), ("A",)),),
    (LayoutChoice("line", (1, 2), ("A", "B")),),
    (LayoutChoice("line", (1,), ["A"]),), (LayoutChoice("line", [1], ("A",)),),
    (LayoutChoice("line", (True,), ("A",)),), (LayoutChoice("line", (1.0,), ("A",)),),
    (LayoutChoice("line", (0,), ("A",)),), (LayoutChoice("line", (257,), ("A",)),),
    (LayoutChoice("outgoing", (1, 1), ("A", "A")),),
    (LayoutChoice("outgoing", tuple(range(1, 67)), ("A",) * 66),),
    (LayoutChoice("line", (1,), ("[unreadable]",)),), (LayoutChoice("line", (1,), (" ",)),),
    (LayoutChoice("line", (1,), ("A\nB",)),), (LayoutChoice("line", (1,), ("A\u2028B",)),),
    (LayoutChoice("line", (1,), ("\ud800",)),), (LayoutChoice("line", (1,), ("A" * 1025,)),),
    (LayoutChoice("line", (1,), (True,)),),
    (LayoutChoice("line", (1,), ("A",)), LayoutChoice("line", (2,), ("A",))),
    (LayoutChoice("outgoing", (1, 2), ("A", "B")), LayoutChoice("line", (2,), ("C",))),
    (LayoutChoice("outgoing", (1, 2), ("A", "B")), LayoutChoice("line", (2,), ("B",))),
    (LayoutChoice("outgoing", (1, 2), ("A", "B")), LayoutChoice("outgoing", (1, 3), ("A", "C"))),
    (LayoutChoice("cell", (1, 2, 3, 4, 5), ("A", "B", "C", "D", "E")),
     LayoutChoice("cell", (1, 2, 3, 6, 5), ("A", "B", "C", "F", "E"))),
])
def test_forged_records_or_conflicting_displays_are_refused(choices):
    with pytest.raises(ValueError, match=_FAILURE) as caught:
        encode_choices(choices)
    assert caught.value.__cause__ is caught.value.__context__ is None


def test_choice_count_and_outgoing_arity_limits():
    value = PageLayout(tuple(str(i) for i in range(1, 65)), False, (), ())
    assert len(layout_choices(value)) == 64
    lines = tuple(str(i) for i in range(1, 66))
    sixty_five_lines = PageLayout(lines, False, (), tuple((1, i) for i in range(2, 66)))
    assert layout_choices(sixty_five_lines) == (
        LayoutChoice("outgoing", tuple(range(1, 66)), lines),
    )
    with pytest.raises(ValueError, match=_FAILURE):
        encode_choices(tuple(LayoutChoice("line", (i,), (str(i),)) for i in range(1, 66)))


def test_escaped_utf8_counts_toward_exact_byte_limit():
    positions = tuple(range(1, 17))
    prefix = ('"' * 512, "Č" * 512, "a" * 1024) + ("b" * 1024,) * 12
    empty_last = json.dumps(
        [{"outgoing": (*prefix, "")}], ensure_ascii=False, separators=(",", ":"),
    )
    remaining = 16_384 - len(empty_last.encode("utf-8"))
    row = LayoutChoice("outgoing", positions, (*prefix, "z" * remaining))
    encoded = encode_choices((row,))
    assert len(encoded.encode("utf-8")) == 16_384
    assert json.loads(encoded) == [{"outgoing": list(row.lines)}]
    too_large = replace(row, lines=(*prefix, "z" * (remaining + 1)))
    with pytest.raises(ValueError, match=_FAILURE):
        encode_choices((too_large,))


def test_layout_projection_refuses_byte_overflow_without_dropping_choices():
    title = '"' * 1024
    lines = (title, "Key", "Value") + tuple(str(i) for i in range(1, 17))
    rows = tuple((i, i + 1) for i in range(4, 20, 2))
    value = PageLayout(lines, False, (PageTable(1, (2, 3), rows),), ())
    with pytest.raises(ValueError, match=_FAILURE):
        layout_choices(value)
