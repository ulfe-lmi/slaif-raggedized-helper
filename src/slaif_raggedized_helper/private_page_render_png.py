"""Validate the fixed offline Poppler RGB output profile.

Validation checks the PNG container and filtered row stream. The caller
separately verifies renderer identity and binds the image to original evidence.
"""

import math
import struct
import zlib
from time import monotonic

from .private_online_page_image import _MAX_DIMENSION, _MAX_PIXELS, _MAX_PNG_BYTES

_SIGNATURE = b"\x89PNG\r\n\x1a\n"
_FAILURE = "private rendered page PNG unavailable"
_BLOCK = 64 * 1024


def _check_end(end: float) -> None:
    if monotonic() >= end:
        raise ValueError(_FAILURE)


def _chunk(png: memoryview, offset: int, end: float) -> tuple[bytes, memoryview, int]:
    _check_end(end)
    if len(png) - offset < 12:
        raise ValueError(_FAILURE)
    size, kind = struct.unpack_from(">I4s", png, offset)
    data_start = offset + 8
    data_end = data_start + size
    next_offset = data_end + 4
    if next_offset > len(png):
        raise ValueError(_FAILURE)
    expected_crc, = struct.unpack_from(">I", png, data_end)
    crc = zlib.crc32(kind)
    for start in range(data_start, data_end, _BLOCK):
        _check_end(end)
        crc = zlib.crc32(png[start:min(start + _BLOCK, data_end)], crc)
    if crc != expected_crc:
        raise ValueError(_FAILURE)
    return kind, png[data_start:data_end], next_offset


def validate_rendered_png(png: bytes, *, end: float) -> tuple[int, int]:
    """Return dimensions for one immutable PNG within the original time budget."""
    try:
        return _validate(png, end)
    except Exception:
        pass
    raise ValueError(_FAILURE) from None


def _validate(png: bytes, end: float) -> tuple[int, int]:
    if (
        type(end) is not float
        or not math.isfinite(end)
        or not 0 < end - monotonic() <= 30
        or type(png) is not bytes
        or not 33 <= len(png) <= _MAX_PNG_BYTES
        or not png.startswith(_SIGNATURE)
    ):
        raise ValueError(_FAILURE)

    view = memoryview(png)
    kind, header, offset = _chunk(view, len(_SIGNATURE), end)
    if kind != b"IHDR" or len(header) != 13:
        raise ValueError(_FAILURE)
    width, height, profile = struct.unpack(">II5s", header)
    if (
        profile != b"\x08\x02\x00\x00\x00"
        or not 1 <= width <= _MAX_DIMENSION
        or not 1 <= height <= _MAX_DIMENSION
        or width * height > _MAX_PIXELS
    ):
        raise ValueError(_FAILURE)

    kind, data, offset = _chunk(view, offset, end)
    if kind == b"pHYs":
        if len(data) != 9:
            raise ValueError(_FAILURE)
        horizontal, vertical, unit = struct.unpack(">IIB", data)
        if horizontal not in (2834, 2835) or horizontal != vertical or unit != 1:
            raise ValueError(_FAILURE)
        kind, data, offset = _chunk(view, offset, end)

    stride = 1 + 3 * width
    expected = stride * height
    produced = 0
    stream = zlib.decompressobj()
    while kind == b"IDAT":
        for start in range(0, len(data), _BLOCK):
            pending = data[start:start + _BLOCK]
            while True:
                _check_end(end)
                limit = min(_BLOCK, expected - produced + 1)
                output = stream.decompress(pending, limit)
                if stream.unused_data or produced + len(output) > expected:
                    raise ValueError(_FAILURE)
                # Check filter positions even when a row spans output blocks.
                first_filter = -produced % stride
                if any(value > 4 for value in output[first_filter::stride]):
                    raise ValueError(_FAILURE)
                produced += len(output)
                pending = stream.unconsumed_tail
                if stream.eof or (not pending and len(output) < limit):
                    break
        kind, data, offset = _chunk(view, offset, end)

    if kind != b"IEND" or data or offset != len(png) or not stream.eof or produced != expected:
        raise ValueError(_FAILURE)
    _check_end(end)
    return width, height
