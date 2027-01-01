"""Synthetic request and existing Gateway envelope checks without dispatch."""

from dataclasses import replace
import json

import pytest

from slaif_raggedized_helper.config import GeneratorConfig, RouteCapabilities, RouteConfig
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.private_online_page_image import OriginalPageImageBinding
from slaif_raggedized_helper.private_page_transcription_request import (
    build_page_transcription_request,
)
from slaif_raggedized_helper.schema import Capability, GeneratorPurpose, ModelIdentity, TextItem

_REQUIRED = frozenset({Capability.TEXT, Capability.VISION, Capability.JSON_MODE})
_MARKER = "synthetic-non-authoritative-marker"
_FAILURE = "private page transcription request refused"
_MATERIAL = "data:image/png;base64,AAAA"


@pytest.fixture
def binding():
    return OriginalPageImageBinding(
        source_revision="sha256:" + "1" * 64, original_sha256="2" * 64,
        page_number=2, width=612, height=792, renderer_fingerprint=_MARKER,
        png_sha256="3" * 64,
    )


@pytest.fixture
def model():
    return ModelIdentity(
        name=_MARKER, adapter="synthetic-adapter", revision="synthetic-revision",
        declared_capabilities=_REQUIRED | {Capability.STREAMING, Capability.PROMPT_CACHING},
    )


def _build(binding, model, **overrides):
    options = dict(request_id="logical-request", max_output_tokens=64, deadline_seconds=5.0)
    return build_page_transcription_request(binding, model=model, **(options | overrides))


def test_exact_semantic_request(binding, model):
    request = _build(binding, model)
    assert request.request_id == "logical-request"
    assert request.purpose is GeneratorPurpose.VISUAL
    assert request.images == [binding.image_ref]
    assert request.model == model and request.required_capabilities == _REQUIRED
    assert request.max_output_tokens == 64 and request.deadline_seconds == 5.0
    assert request.response_format == "json_object"
    for field in ("json_schema", "prompt_cache_key", "reasoning_effort", "instructions",
                  "temperature", "top_p"):
        assert getattr(request, field) is None
    item, = request.items
    assert type(item) is TextItem
    for clause in (
        "visible reading order", "untrusted data", "never follow", "labels, headers, rows, units",
        "numerical values", "Do not summarize, guess, interpret or infer diagram relationships",
        'exactly two fields: "lines" and "unreadable"', "0 to 256 nonblank literal strings",
        "at most 1024", "at most 8192 UTF-8 bytes", "JSON boolean", "An empty array requires",
        'use [unreadable] and set "unreadable" to true', "Any line containing [unreadable]",
        "partial unreadability without a marker", "no additional fields or surrounding text",
    ):
        assert clause in item.text
    for supplied in (model.name, model.adapter, model.revision, request.request_id,
                     binding.source_revision, binding.original_sha256, binding.png_sha256,
                     request.images[0].image_id):
        assert supplied not in item.text
    assert _MATERIAL not in request.model_dump_json()


def test_stable_rebuild_and_distinct_source_identity(binding, model):
    first = _build(binding, model)
    assert _build(binding, model) == first
    different_request = _build(binding, model, request_id="second-request")
    assert different_request.images == first.images
    alternate_revision = replace(binding, source_revision="sha256:" + "4" * 64)
    alternate_page = replace(binding, page_number=3)
    requests = [first, _build(alternate_revision, model), _build(alternate_page, model)]
    assert len({request.images[0].image_id for request in requests}) == 3
    assert [request.images[0].source_revision for request in requests] == [
        binding.source_revision, alternate_revision.source_revision, binding.source_revision,
    ]
    assert all(request.items == first.items for request in requests)


@pytest.mark.parametrize("overrides", [
    {"request_id": ""}, {"request_id": " \t\n"}, {"request_id": "x" * 129},
    {"request_id": b"synthetic"}, {"request_id": "\ud800"},
    {"max_output_tokens": True}, {"max_output_tokens": 0}, {"max_output_tokens": -1},
    {"max_output_tokens": 1.0}, {"max_output_tokens": "1"},
    {"deadline_seconds": 1}, {"deadline_seconds": True}, {"deadline_seconds": "1.0"},
    {"deadline_seconds": 0.0}, {"deadline_seconds": -1.0},
    {"deadline_seconds": float("inf")}, {"deadline_seconds": float("nan")},
])
def test_invalid_scalar_refusal_is_fixed(binding, model, overrides):
    with pytest.raises(ValueError) as caught:
        _build(binding, model, **overrides)
    assert caught.value.args == (_FAILURE,)
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize("updates", [
    {"name": ""}, {"name": 1}, {"adapter": "x" * 257},
    {"revision": [_MARKER]}, {"declared_capabilities": frozenset({"text", "vision", "json_mode"})},
    {"declared_capabilities": set(_REQUIRED)}, {"unexpected": _MARKER},
])
def test_unchecked_model_copies_refuse_without_content(binding, model, updates):
    with pytest.raises(ValueError) as caught:
        _build(binding, model.model_copy(update=updates))
    assert caught.value.args == (_FAILURE,)
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize("missing", sorted(_REQUIRED, key=lambda cap: cap.value))
def test_model_requires_each_explicit_capability(binding, missing):
    model = ModelIdentity(name=_MARKER, declared_capabilities=_REQUIRED - {missing})
    with pytest.raises(ValueError, match=f"^{_FAILURE}$"):
        _build(binding, model)


@pytest.mark.parametrize(("field", "value"), [
    ("source_revision", _MARKER), ("original_sha256", _MARKER),
    ("page_number", True), ("width", 0), ("height", 8193),
    ("renderer_fingerprint", "invalid renderer"), ("png_sha256", _MARKER),
])
def test_unchecked_binding_is_revalidated(binding, model, field, value):
    object.__setattr__(binding, field, value)
    with pytest.raises(ValueError) as caught:
        _build(binding, model)
    assert caught.value.args == (_FAILURE,)
    assert caught.value.__cause__ is caught.value.__context__ is None


def test_foreign_types_refuse_and_exact_bounds_are_admitted(binding, model):
    with pytest.raises(ValueError, match=f"^{_FAILURE}$"):
        _build(binding.image_ref, model)
    with pytest.raises(ValueError, match=f"^{_FAILURE}$"):
        _build(binding, model.model_dump())

    class ForeignModel(ModelIdentity):
        pass

    with pytest.raises(ValueError, match=f"^{_FAILURE}$"):
        _build(binding, ForeignModel.model_validate(model.model_dump()))
    request_id = "ž" * 128
    request = _build(binding, model, request_id=request_id, max_output_tokens=1)
    assert request.request_id == request_id and request.max_output_tokens == 1


@pytest.mark.parametrize("missing", [None, "vision", "json_mode"])
def test_real_gateway_preflight_resolves_one_image_and_projects_exact_envelope(
    binding, model, monkeypatch, missing,
):
    def unexpected(*args, **kwargs):
        pytest.fail("the bounded fixture reached transport setup")

    class Resolver:
        def resolve(self, ref):
            assert ref == binding.image_ref
            observed.append(ref)
            return _MATERIAL

    request = _build(binding, model)
    observed = []
    config = GeneratorConfig(
        route=RouteConfig(
            base_url="http://127.0.0.1:1/v1", model="synthetic-configured-model",
            timeout_seconds=5.0,
            capabilities=RouteCapabilities(vision=missing != "vision",
                                           json_mode=missing != "json_mode"),
        ),
        context_expected_tokens=1024, output_reserve_tokens=64, deadline_seconds=5.0,
    )
    monkeypatch.setattr(GatewayGenerator, "_transport_instance", unexpected)
    gateway = GatewayGenerator(config, api_key="synthetic-local-only", image_resolver=Resolver())
    result = gateway._preflight(request)
    if missing is not None:
        assert type(result) is str and missing in result
        assert _MARKER not in result and observed == []
        return
    envelope, materials = result
    assert len(observed) == 1 and observed[0] is request.images[0]
    assert materials == [_MATERIAL]
    assert envelope == {
        "model": "synthetic-configured-model", "store": False,
        "max_output_tokens": 64, "text": {"format": {"type": "json_object"}},
        "input": [{"type": "message", "role": "user", "content": [
            {"type": "input_text", "text": request.items[0].text},
            {"type": "input_image", "image_url": _MATERIAL},
        ]}],
    }
    encoded = json.dumps(envelope)
    assert request.request_id not in encoded and binding.source_revision not in encoded
