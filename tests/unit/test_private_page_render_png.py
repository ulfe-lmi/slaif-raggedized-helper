import struct
import zlib
from time import monotonic

import pytest

from slaif_raggedized_helper import private_page_render_png as png_validation

_SIGNATURE = b"\x89PNG\r\n\x1a\n"
_FAILURE = "^private rendered page PNG unavailable$"


def chunk(kind, data=b""):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))


def header(width=1, height=1, profile=b"\x08\x02\x00\x00\x00"):
    return chunk(b"IHDR", struct.pack(">II", width, height) + profile)


def physical(horizontal=2834, vertical=2834, unit=1):
    return chunk(b"pHYs", struct.pack(">IIB", horizontal, vertical, unit))


def image(*chunks):
    return _SIGNATURE + b"".join(chunks)


_DATA = chunk(b"IDAT", zlib.compress(bytes(4)))
_END = chunk(b"IEND")
_VALID = image(header(), _DATA, _END)


@pytest.mark.parametrize("density", [None, 2834, 2835])
def test_multichunk_rows(density):
    compressed = zlib.compress(b"".join(bytes([row % 5]) + bytes(6) for row in range(10)))
    metadata = [] if density is None else [physical(density, density)]
    pieces = [chunk(b"IDAT", bytes([byte])) for byte in compressed]
    png = image(header(2, 10), *metadata, chunk(b"IDAT"), *pieces, chunk(b"IDAT"), _END)
    assert png_validation.validate_rendered_png(png, end=monotonic() + 2.0) == (2, 10)


def test_single_idat_across_input_and_output_blocks():
    width, height = 612, 80
    rows = (b"\x04" + bytes(width * 3)) * height
    png = image(header(width, height), chunk(b"IDAT", zlib.compress(rows, level=0)), _END)
    assert png_validation.validate_rendered_png(png, end=monotonic() + 2.0) == (width, height)


def test_synthetic_poppler_shape_across_output_blocks():
    width, height = 612, 792
    row = b"\x01" + bytes(width * 3)
    png = image(
        header(width, height), physical(), chunk(b"IDAT", zlib.compress(row * height)), _END
    )
    assert png_validation.validate_rendered_png(png, end=monotonic() + 2.0) == (width, height)


@pytest.mark.parametrize(("width", "height"), [(8192, 2048), (2048, 8192)])
def test_exact_dimension_and_pixel_limits(width, height):
    rows = bytes((1 + width * 3) * height)
    png = image(header(width, height), chunk(b"IDAT", zlib.compress(rows)), _END)
    assert png_validation.validate_rendered_png(png, end=monotonic() + 2.0) == (width, height)


@pytest.mark.parametrize(
    "png",
    [
        b"X" + _VALID[1:],
        bytearray(_VALID),
        memoryview(_VALID),
        type("DerivedBytes", (bytes,), {})(_VALID),
        _VALID[:-1],
        _VALID + b"x",
        _VALID[:-1] + bytes([_VALID[-1] ^ 1]),
        image(header(), struct.pack(">I", 2**31) + b"IDAT", _END),
        image(chunk(b"IHDR", bytes(12)), _DATA, _END),
        image(header(), header(), _DATA, _END),
        image(_DATA, header(), _END),
        image(header(), _END),
        image(header(), chunk(b"IDAT"), _END),
        image(header(), _DATA),
        image(header(), _DATA, chunk(b"IEND", b"x")),
        image(header(), _DATA, _END, _END),
        image(header(), chunk(b"tEXt"), _DATA, _END),
        image(header(), physical(), physical(), _DATA, _END),
        image(header(), physical(2834, 2835), _DATA, _END),
        image(header(), physical(2833, 2833), _DATA, _END),
        image(header(), physical(unit=0), _DATA, _END),
        image(header(), chunk(b"pHYs", bytes(8)), _DATA, _END),
        image(header(), _DATA, physical(), chunk(b"IDAT"), _END),
        image(header(0, 1), _DATA, _END),
        image(header(1, 0), _DATA, _END),
        image(header(8193, 1), _DATA, _END),
        image(header(1, 8193), _DATA, _END),
        image(header(4097, 4096), _DATA, _END),
    ],
)
def test_invalid_container_is_refused(png):
    with pytest.raises(ValueError, match=_FAILURE):
        png_validation.validate_rendered_png(png, end=monotonic() + 2.0)


@pytest.mark.parametrize(("index", "value"), [(0, 16), (1, 6), (2, 1), (3, 1), (4, 1)])
def test_other_header_profiles_are_refused(index, value):
    profile = bytearray(b"\x08\x02\x00\x00\x00")
    profile[index] = value
    png = image(header(profile=profile), _DATA, _END)
    with pytest.raises(ValueError, match=_FAILURE):
        png_validation.validate_rendered_png(png, end=monotonic() + 2.0)


def test_byte_limit(monkeypatch):
    monkeypatch.setattr(png_validation, "_MAX_PNG_BYTES", len(_VALID) - 1)
    with pytest.raises(ValueError, match=_FAILURE):
        png_validation.validate_rendered_png(_VALID, end=monotonic() + 2.0)
    monkeypatch.setattr(png_validation, "_MAX_PNG_BYTES", len(_VALID))
    assert png_validation.validate_rendered_png(_VALID, end=monotonic() + 2.0) == (1, 1)


@pytest.mark.parametrize(
    "compressed",
    [
        b"bad stream",
        zlib.compress(bytes(4))[:-1],
        zlib.compress(bytes(4)) + b"x",
        zlib.compress(bytes(4)) + zlib.compress(b""),
        zlib.compress(bytes(3)),
        zlib.compress(bytes(5)),
        zlib.compress(bytes(1024 * 1024)),
        zlib.compress(b"\x05\x00\x00\x00"),
    ],
)
def test_invalid_row_stream_is_refused(compressed):
    png = image(header(), chunk(b"IDAT", compressed), _END)
    with pytest.raises(ValueError, match=_FAILURE) as refusal:
        png_validation.validate_rendered_png(png, end=monotonic() + 2.0)
    assert refusal.value.__cause__ is refusal.value.__context__ is None


def test_second_idat_with_data_after_zlib_end_is_refused():
    png = image(header(), _DATA, chunk(b"IDAT", zlib.compress(b"")), _END)
    with pytest.raises(ValueError, match=_FAILURE):
        png_validation.validate_rendered_png(png, end=monotonic() + 2.0)


def test_bad_filter_after_output_block_boundary_is_refused():
    row = bytes(1 + 612 * 3)
    png = image(header(612, 41), chunk(b"IDAT", zlib.compress(row * 40 + b"\xff" + row[1:])), _END)
    with pytest.raises(ValueError, match=_FAILURE):
        png_validation.validate_rendered_png(png, end=monotonic() + 2.0)


@pytest.mark.parametrize("end", [100, 100.0, 99.0, 130.01, float("inf"), float("nan")])
def test_invalid_end_is_refused(monkeypatch, end):
    monkeypatch.setattr(png_validation, "monotonic", lambda: 100.0)
    with pytest.raises(ValueError, match=_FAILURE):
        png_validation.validate_rendered_png(_VALID, end=end)


@pytest.mark.parametrize("stop_at", [2, 3, 4, 5, 6, 7, 8])
def test_expiry_during_validation_is_refused(monkeypatch, stop_at):
    readings = iter([100.0] * (stop_at - 1))
    monkeypatch.setattr(png_validation, "monotonic", lambda: next(readings, 101.0))
    with pytest.raises(ValueError, match=_FAILURE):
        png_validation.validate_rendered_png(_VALID, end=101.0)


@pytest.mark.parametrize("successful_reads", [0, 5])
def test_clock_fault_has_no_chained_exception(monkeypatch, successful_reads):
    readings = iter([100.0] * successful_reads)

    def clock():
        value = next(readings, None)
        if value is None:
            raise OSError("synthetic observation failed")
        return value

    monkeypatch.setattr(png_validation, "monotonic", clock)
    with pytest.raises(ValueError, match=_FAILURE) as refusal:
        png_validation.validate_rendered_png(_VALID, end=101.0)
    assert refusal.value.__cause__ is refusal.value.__context__ is None


@pytest.mark.parametrize("interruption", [KeyboardInterrupt, SystemExit])
@pytest.mark.parametrize("stage", ["clock", "crc", "inflate"])
def test_processing_interruptions_propagate(monkeypatch, interruption, stage):
    failure = interruption()

    def interrupted(*args):
        raise failure

    end = monotonic() + 2.0
    if stage == "clock":
        monkeypatch.setattr(png_validation, "monotonic", interrupted)
    elif stage == "crc":
        monkeypatch.setattr(png_validation.zlib, "crc32", interrupted)
    else:
        class InterruptedStream:
            decompress = staticmethod(interrupted)

        monkeypatch.setattr(png_validation.zlib, "decompressobj", InterruptedStream)

    with pytest.raises(interruption) as caught:
        png_validation.validate_rendered_png(_VALID, end=end)
    assert caught.value is failure
