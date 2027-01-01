"""Bounded request-local choices over exact retained page positions."""

from dataclasses import dataclass
import json

from . import private_page_layout as page
from . import private_page_transcription_output as literal

__all__ = ["LayoutChoice", "layout_choices", "encode_choices"]

_MAX_CHOICES = 64
_MAX_BYTES = 16_384
_ARITIES = {"cell": (5, 5), "outgoing": (2, 65), "line": (1, 1)}
_FAILURE = "private layout choices refused"


@dataclass(frozen=True, slots=True, repr=False)
class LayoutChoice:
    """One provisional choice with its exact one-based source positions."""

    kind: str
    positions: tuple[int, ...]
    lines: tuple[str, ...]


def _encode(choices: tuple[LayoutChoice, ...]) -> str:
    if type(choices) is not tuple or not 1 <= len(choices) <= _MAX_CHOICES:
        raise ValueError
    seen_displays = set()
    seen_positions = {}
    seen_values = set()
    seen_sources = set()
    singles = set()
    structured = set()
    records = []
    raw_size = 2
    encoded_size = 2
    for choice in choices:
        if type(choice) is not LayoutChoice or type(choice.kind) is not str:
            raise ValueError
        kind, positions, lines = choice.kind, choice.positions, choice.lines
        low, high = _ARITIES[kind]
        if (type(positions) is not tuple or type(lines) is not tuple
                or not low <= len(positions) == len(lines) <= high
                or any(type(index) is not int or not 1 <= index <= literal._MAX_LINES
                       for index in positions)
                or len(set(positions)) != len(positions)):
            raise ValueError
        for index, line in zip(positions, lines, strict=True):
            if type(line) is not str or len(line) > literal._MAX_LINE_CHARS:
                raise ValueError
            raw_size += len(line.encode("utf-8"))
            if raw_size > _MAX_BYTES:
                raise ValueError
            if index in seen_positions:
                if seen_positions[index] != line:
                    raise ValueError
            else:
                page._literal((line,), False, tuple)
                seen_positions[index] = line

        display = (kind, lines)
        if display in seen_displays:
            raise ValueError
        seen_displays.add(display)
        if kind == "line":
            singles.add(positions[0])
        else:
            structured.update(positions)
            if kind == "cell":
                if positions[-1] in seen_values:
                    raise ValueError
                seen_values.add(positions[-1])
            else:
                if positions[0] in seen_sources:
                    raise ValueError
                seen_sources.add(positions[0])
        if singles & structured:
            raise ValueError

        record = json.dumps(
            {kind: lines[0] if kind == "line" else lines},
            ensure_ascii=False, separators=(",", ":"),
        )
        encoded_size += len(record.encode("utf-8")) + bool(records)
        if encoded_size > _MAX_BYTES:
            raise ValueError
        records.append(record)
    return "[" + ",".join(records) + "]"


def encode_choices(choices: tuple[LayoutChoice, ...]) -> str:
    """Encode an admitted choice array without including source positions."""
    try:
        return _encode(choices)
    except (AttributeError, KeyError, ValueError):
        pass
    raise ValueError(_FAILURE) from None


def layout_choices(layout: page.PageLayout) -> tuple[LayoutChoice, ...]:
    """Enumerate cells, outgoing groups and unused lines in layout order."""
    try:
        page.encode_page_layout(layout)
        if layout.unreadable or any(table.title is None for table in layout.tables):
            raise ValueError
        outgoing: dict[int, list[int]] = {}
        used = set()
        for source, destination in layout.arrows:
            outgoing.setdefault(source, []).append(destination)
            used.update((source, destination))
        cell_count = 0
        for table in layout.tables:
            used.add(table.title)
            used.update(table.headers)
            for row in table.rows:
                used.update(row)
            cell_count += len(table.rows) * (len(table.headers) - 1)
        if not 1 <= cell_count + len(outgoing) + len(layout.lines) - len(used) <= _MAX_CHOICES:
            raise ValueError

        def choice(kind, positions):
            return LayoutChoice(kind, positions, tuple(layout.lines[i - 1] for i in positions))

        cells = (
            choice("cell", (table.title, table.headers[0], row[0], table.headers[col], row[col]))
            for table in layout.tables
            for row in table.rows
            for col in range(1, len(table.headers))
        )
        groups = (
            choice("outgoing", (source, *destinations))
            for source, destinations in outgoing.items()
        )
        lines = (choice("line", (i,)) for i in range(1, len(layout.lines) + 1) if i not in used)
        choices = (*cells, *groups, *lines)
        encode_choices(choices)
        return choices
    except (AttributeError, ValueError):
        pass
    raise ValueError(_FAILURE) from None
