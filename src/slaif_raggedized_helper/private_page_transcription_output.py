"""Private admission of one literal page observation for human review.

The caller supplies model output that lists visible lines in reading order,
preserves literal text and marks illegible portions with [unreadable].
The parser checks shape and bounds. Human review still establishes fidelity.
The result carries neither native-text provenance nor authorization.
"""

from dataclasses import dataclass
import json
from unicodedata import category

_MAX_WIRE_BYTES = 65_536
_MAX_LINES = 256
_MAX_LINE_CHARS = 1_024
_MAX_LINE_BYTES = 8_192
_UNREADABLE = "[unreadable]"
_FAILURE = "private page transcription refused"


@dataclass(frozen=True, slots=True, repr=False)
class PageTranscription:
    """Immutable model observation with a content-free representation."""

    lines: tuple[str, ...]
    unreadable: bool


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError
        result[key] = value
    return result


def parse_page_transcription(text: str) -> PageTranscription:
    """Admit bounded JSON while preserving every accepted line verbatim."""
    try:
        if (
            type(text) is not str
            or len(text) > _MAX_WIRE_BYTES
            or len(text.encode("utf-8")) > _MAX_WIRE_BYTES
        ):
            raise ValueError
        record = json.loads(text, object_pairs_hook=_unique_object)
        if type(record) is not dict or record.keys() != {"lines", "unreadable"}:
            raise ValueError

        lines, unreadable = record["lines"], record["unreadable"]
        if (
            type(lines) is not list
            or len(lines) > _MAX_LINES
            or type(unreadable) is not bool
            or (not lines and not unreadable)
        ):
            raise ValueError

        total_bytes = 0
        for line in lines:
            if (
                type(line) is not str
                or len(line) > _MAX_LINE_CHARS
                or not line.strip()
                or any(category(char) in ("Cc", "Zl", "Zp") for char in line)
                or (_UNREADABLE in line and not unreadable)
            ):
                raise ValueError
            total_bytes += len(line.encode("utf-8"))
            if total_bytes > _MAX_LINE_BYTES:
                raise ValueError
        return PageTranscription(tuple(lines), unreadable)
    except (ValueError, RecursionError):
        pass
    raise ValueError(_FAILURE) from None
