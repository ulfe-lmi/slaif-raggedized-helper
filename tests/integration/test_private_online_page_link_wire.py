"""Exact source-span wire bytes with a synthetic page link."""

import pytest
from test_private_online_source_wire import _refused, _span

from slaif_raggedized_helper import private_online_source_wire as wire

_IMAGE_ID = "0123456789abcdef" * 4
_BASE = (
    b'{"request_id":"req-1","snapshot_id":"sha256:' + b"a" * 64
    + b'","document_id":"doc-1","revision_id":"sha256:' + b"b" * 64
    + '","excerpt":"café — original","source_span":'.encode()
    + b'{"block_id":"blk-1","start":2,"end":17,"anchor":"anchor-1"}}'
)
_LINKED = _BASE[:-1] + (
    b',"image_path":"/v1/images/' + _IMAGE_ID.encode("ascii") + b'"}'
)


class _StringSubclass(str):
    pass


def test_optional_image_path_has_exact_wire_bytes():
    span = _span()
    assert wire.stage_source_span_wire(span, "req-1", 4096).payload == _BASE
    assert wire.stage_source_span_wire(
        span, "req-1", 4096, image_id=None,
    ).payload == _BASE
    assert wire.stage_source_span_wire(
        span, "req-1", 4096, image_id=_IMAGE_ID,
    ).payload == _LINKED


@pytest.mark.parametrize(("ceiling", "expected"), [
    (len(_LINKED), _LINKED),
    (len(_LINKED) - 1, _BASE),
    (len(_BASE), _BASE),
    (len(_BASE) - 1, None),
])
def test_image_path_respects_exact_multibyte_ceiling(ceiling, expected):
    result = wire.stage_source_span_wire(_span(), "req-1", ceiling, image_id=_IMAGE_ID)
    if expected is None:
        _refused(result)
    else:
        assert result.payload == expected


@pytest.mark.parametrize("image_id", [
    "", "a" * 63, "a" * 65, "A" * 64, "g" * 64,
    "a" * 63 + "\n", "a" * 63 + "é", "a" * 63 + "/",
    "/v1/images/" + _IMAGE_ID, b"a" * 64, 42, False, _StringSubclass(_IMAGE_ID),
])
def test_malformed_image_id_returns_fixed_refusal(image_id):
    _refused(wire.stage_source_span_wire(_span(), "req-1", 4096, image_id=image_id))


def test_link_preserves_preflight_and_excerpt_validation(monkeypatch):
    def unexpected_render(*args, **kwargs):
        pytest.fail("The span reached rendering after admission refused it")

    monkeypatch.setattr(wire._JSON_ENCODER, "iterencode", unexpected_render)
    _refused(wire.stage_source_span_wire(_span(), "req-1", 1, image_id=_IMAGE_ID))
    _refused(wire.stage_source_span_wire(
        _span(span_bytes=b"\xff" * 15), "req-1", 4096, image_id=_IMAGE_ID,
    ))


def test_image_path_with_coalesced_encoder_output(monkeypatch):
    iterencode = wire._JSON_ENCODER.iterencode

    def coalesced(payload):
        yield "".join(iterencode(payload))

    monkeypatch.setattr(wire._JSON_ENCODER, "iterencode", coalesced)
    assert wire.stage_source_span_wire(
        _span(), "req-1", len(_LINKED), image_id=_IMAGE_ID,
    ).payload == _LINKED
