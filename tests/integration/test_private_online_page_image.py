"""Synthetic full-page binding and controlled Gateway transport observations."""

import base64
import hashlib
import json
import re
import struct
import zlib
from dataclasses import FrozenInstanceError, replace

import pytest
from test_gateway_generator import completed_json, make_config, make_request, message_item

from slaif_raggedized_helper import private_online_page_image as page_image
from slaif_raggedized_helper.config import RouteCapabilities
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.private_online_page_image import (
    OriginalPageImageBinding,
    PrivatePageImageResolver,
)
from slaif_raggedized_helper.schema import Capability, CompletionOutcome, ModelIdentity


@pytest.fixture
def page():
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 2, 8, 0, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(b"\x00\x40\x00\x80"))
        + chunk(b"IEND", b"")
    )
    binding = OriginalPageImageBinding(
        "sha256:" + "a" * 64, hashlib.sha256(b"synthetic original").hexdigest(),
        1, 1, 2, "synthetic-renderer:v1", hashlib.sha256(png).hexdigest(),
    )
    return binding, png


@pytest.fixture
def clock(monkeypatch):
    now = [10.0]
    monkeypatch.setattr(page_image, "monotonic", lambda: now[0])
    return now


class RecordingTransport:
    def __init__(self):
        self.posts = []

    def post_json(self, path, payload, *, deadline):
        self.posts.append((path, json.loads(payload)))
        body = completed_json([message_item("m1", "synthetic page")])
        return 200, json.dumps(body).encode()


def generate(resolver, ref, transport):
    request = make_request(
        images=[ref],
        model=ModelIdentity(
            name="synthetic-qwen", declared_capabilities={Capability.TEXT, Capability.VISION}
        ),
    )
    generator = GatewayGenerator(
        make_config("http://127.0.0.1:1", RouteCapabilities(vision=True)),
        image_resolver=resolver, transport=transport,
    )
    return generator.generate(request)


def test_binding_identity_and_redaction(page):
    binding, _ = page
    assert re.fullmatch(r"[a-f0-9]{64}", binding.image_ref.image_id)
    assert binding.image_ref == replace(binding).image_ref
    assert binding.image_ref.source_revision == binding.source_revision
    changes = {
        "source_revision": "sha256:" + "b" * 64, "original_sha256": "b" * 64,
        "page_number": 2, "width": 2, "height": 1,
        "renderer_fingerprint": "synthetic-renderer:v2", "png_sha256": "b" * 64,
    }
    for field, value in changes.items():
        assert replace(binding, **{field: value}).image_ref.image_id != binding.image_ref.image_id
    assert binding.source_revision not in repr(binding)
    assert binding.renderer_fingerprint not in repr(binding)
    assert binding.png_sha256 not in repr(binding)
    with pytest.raises(FrozenInstanceError):
        binding.page_number = 2


def test_invalid_binding_inputs(page):
    binding, _ = page
    cases = (
        {"source_revision": "a" * 64}, {"original_sha256": "A" * 64},
        {"page_number": 0}, {"page_number": True}, {"width": 1.0}, {"height": 8193},
        {"width": 8192, "height": 8192}, {"renderer_fingerprint": "x" * 257},
        {"png_sha256": b"a" * 64},
    )
    for change in cases:
        with pytest.raises(ValueError, match="^private page image unavailable$"):
            replace(binding, **change)


def test_exact_inline_png_handoff(page, clock):
    binding, png = page
    calls = []

    def recheck(record, end):
        calls.append((record, end))
        return True

    resolver = PrivatePageImageResolver(binding, png, 15.0, recheck)
    transport = RecordingTransport()
    result = generate(resolver, binding.image_ref, transport)
    assert result.outcome is CompletionOutcome.TERMINAL
    assert len(calls) == 2 and all(record is binding and end == 15.0 for record, end in calls)
    [(path, envelope)] = transport.posts
    assert path == "/v1/responses"
    [image] = [part for part in envelope["input"][0]["content"] if part["type"] == "input_image"]
    assert image == {
        "type": "input_image",
        "image_url": "data:image/png;base64," + base64.b64encode(png).decode("ascii"),
    }


def test_invalid_material_and_deadlines(page, clock):
    binding, png = page
    for material, end in (
        (bytearray(png), 15.0), (b"", 15.0), (b"x" * (4 * 1024 * 1024), 15.0),
        (png, True), (png, float("inf")), (png, float("nan")),
    ):
        with pytest.raises(ValueError, match="^private page image unavailable$"):
            PrivatePageImageResolver(binding, material, end, lambda *_: True)

    bad_header = b"x" + png[1:]
    cases = (
        (binding, png[:-1]),
        (replace(binding, png_sha256=hashlib.sha256(bad_header).hexdigest()), bad_header),
        (replace(binding, width=2), png),
        (replace(binding, height=1), png),
    )
    for record, material in cases:
        resolver = PrivatePageImageResolver(record, material, 15.0, lambda *_: True)
        transport = RecordingTransport()
        assert generate(resolver, record.image_ref, transport).outcome is CompletionOutcome.FAILED
        assert transport.posts == []


def test_wrong_pair_never_checks_or_dispatches(page, clock):
    binding, png = page

    def unexpected_check(*_):
        pytest.fail("the wrong-pair test reached authorization")

    resolver = PrivatePageImageResolver(binding, png, 15.0, unexpected_check)
    transport = RecordingTransport()
    for change in ({"image_id": "b" * 64}, {"source_revision": "sha256:" + "b" * 64}):
        ref = binding.image_ref.model_copy(update=change)
        assert generate(resolver, ref, transport).outcome is CompletionOutcome.FAILED
    assert transport.posts == []


def test_current_denials_latch_with_zero_dispatch(page, clock):
    binding, png = page
    for scenario, expected_calls in (
        ("expired", 0), ("late-first", 1), ("late-second", 2),
        ("narrowed", 2), ("non-true", 1), ("observer-error", 1),
    ):
        clock[0] = 15.0 if scenario == "expired" else 10.0
        calls = []

        def recheck(record, end):
            calls.append((record, end))
            if scenario == "observer-error":
                raise OSError("synthetic observer detail")
            if scenario == "non-true":
                return 1
            if scenario == "late-first" or (scenario == "late-second" and len(calls) == 2):
                clock[0] = end
            return scenario != "narrowed" or len(calls) == 1

        resolver = PrivatePageImageResolver(binding, png, 15.0, recheck)
        transport = RecordingTransport()
        result = generate(resolver, binding.image_ref, transport)
        assert result.outcome is CompletionOutcome.FAILED, scenario
        assert result.error == "image resolution failed for authorized reference"
        assert len(calls) == expected_calls
        clock[0] = 10.0
        with pytest.raises(ValueError, match="^private page image unavailable$"):
            resolver.resolve(binding.image_ref)
        assert len(calls) == expected_calls and transport.posts == []


def test_interruption_is_preserved(page, clock):
    binding, png = page

    def recheck(*_):
        raise KeyboardInterrupt

    resolver = PrivatePageImageResolver(binding, png, 15.0, recheck)
    with pytest.raises(KeyboardInterrupt):
        resolver.resolve(binding.image_ref)
    with pytest.raises(ValueError, match="^private page image unavailable$"):
        resolver.resolve(binding.image_ref)
