"""Synthetic loopback evidence for explicitly qualified annotation effort."""

import json

import pytest
import test_direct_rendered_budget_witness as native
import test_gateway_rendered_budget_witness as gateway
from pydantic import ValidationError

from slaif_raggedized_helper.config import RouteCapabilities
from slaif_raggedized_helper.model_clients.gateway import (
    GATEWAY_CONTRACT_COMMIT,
    gateway_backend_fingerprint,
)
from slaif_raggedized_helper.private_online_serving_status import (
    ServingStatusError,
    nominal_route_evidence,
)
from slaif_raggedized_helper.schema import Capability, CompletionOutcome, GeneratorPurpose
from slaif_raggedized_helper.schema import fingerprint


def annotation(**updates):
    return gateway.make_request().model_copy(update={
        "purpose": GeneratorPurpose.ANNOTATION,
        "response_format": "json_object",
        "reasoning_effort": "none",
    } | updates)


@pytest.mark.parametrize("effort", ["none", None])
@pytest.mark.parametrize("status", ["completed", "incomplete"])
def test_annotation_count_and_post(server, effort, status):
    candidate = annotation(reasoning_effort=effort)
    request = type(candidate).model_validate(candidate.model_dump())

    def scenario(handler, recorded):
        assert recorded.path == gateway.RESPONSES_PATH
        assert handler.command == "POST"
        handler._send_json(200, gateway.completed_json(
            [gateway.message_item("m0", '{"label":"synthetic"}')],
            usage={"input_tokens": 5, "output_tokens": 1},
            status=status,
            incomplete_details={"reason": "max_output_tokens"},
        ))

    srv = server(scenario)
    config = gateway.make_config(
        srv.url, RouteCapabilities(json_mode=True, reasoning_none=True))
    expected = {
        "model": config.route.model,
        "input": [{"type": "message", "role": "user", "content": [
            {"type": "input_text", "text": request.items[0].text},
        ]}],
        "max_output_tokens": 16,
        "store": False,
        "text": {"format": {"type": "json_object"}},
    }
    if effort is not None:
        expected["reasoning"] = {"effort": "none"}
    payload = json.dumps(expected, sort_keys=True, separators=(",", ":")).encode()
    capacity = gateway.count_units(payload) + 16
    observe, calls, counts = gateway.make_observe(
        capacity, gateway_backend_fingerprint(config.route))
    result = gateway.guarded_call(
        gateway._guarded_generator(config, observe=observe, capacity=capacity), request)

    assert len(srv.requests) == result.attempts == 1
    assert srv.requests[0].body == calls[0][0] == payload
    assert len(calls) == 1
    assert counts == [(gateway.count_units(payload), 0)]
    assert result.usage.input_tokens == 5
    assert result.usage.output_tokens == 1
    if status == "completed":
        assert result.outcome is CompletionOutcome.TERMINAL
        assert result.text == '{"label":"synthetic"}'
    else:
        assert result.outcome is CompletionOutcome.INCOMPLETE
        assert result.error == "incomplete: max_output_tokens"
        assert not result.text


@pytest.mark.parametrize("updates", [
    {"reasoning_effort": "low"},
    {"reasoning_effort": True},
    {"items": []},
    {"purpose": GeneratorPurpose.ANSWER},
    {"response_format": "text"},
    {"json_schema": {}},
    {"images": [gateway.make_visual_request().images[0]]},
    {"prompt_cache_key": "synthetic"},
    {"required_capabilities": frozenset({Capability.STREAMING})},
])
def test_invalid_annotation_shape(server, updates):
    request = annotation(**updates)
    with pytest.raises(ValidationError):
        type(request).model_validate(request.model_dump(warnings=False))
    assert_gateway_refusal(server, request, RouteCapabilities(
        streaming=True, vision=True, json_mode=True, prompt_caching=True, reasoning_none=True))


@pytest.mark.parametrize("json_mode,effort", [(True, False), (False, True), (True, 1), (1, True)])
def test_unqualified_route(server, json_mode, effort):
    caps = RouteCapabilities().model_copy(update={"json_mode": json_mode, "reasoning_none": effort})
    assert_gateway_refusal(server, annotation(), caps)


def assert_gateway_refusal(server, request, caps):
    srv = gateway.loopback_scenario(server)
    config = gateway.make_config(srv.url, caps)
    capacity = 1024
    observe, calls, _ = gateway.make_observe(capacity, gateway_backend_fingerprint(config.route))
    result = gateway.guarded_call(
        gateway._guarded_generator(config, observe=observe, capacity=capacity), request)
    assert result.error == "reasoning effort refused: requires qualified JSON object annotation"
    assert not calls
    assert not srv.requests


def test_direct_refuses_before_count_or_http(server):
    srv, _ = native.loopback_scenario(server)
    config = native.make_config(srv.url)
    observe, calls = native.make_observe(1024, native.direct_backend_fingerprint(config))
    generator = native.DirectNativeGenerator(
        config, rendered_budget=native.RenderedBudgetRoute(
            context_capacity=1024, tokenizer_policy=native.POLICY, observe=observe))
    result = generator.generate(annotation())
    assert result.error == "native generation refused: reasoning effort is unsupported"
    assert not calls
    assert not srv.requests


def test_legacy_and_qualified_route_identity():
    route = gateway.make_config("http://127.0.0.1:1234").route
    legacy = fingerprint({
        "kind": "gateway", "dialect": "v1-responses",
        "contract_commit": GATEWAY_CONTRACT_COMMIT, "model": route.model,
        "endpoint": route.base_url, "timeout_seconds": route.timeout_seconds,
        "capabilities": dict.fromkeys((
            "streaming", "vision", "json_mode", "structured_outputs",
            "prompt_caching", "stored_responses"), False),
        "runtime_identity": "unverified",
    })
    explicit = route.model_copy(update={"capabilities": RouteCapabilities(reasoning_none=False)})
    qualified = route.model_copy(update={"capabilities": RouteCapabilities(reasoning_none=True)})
    assert gateway_backend_fingerprint(route) == gateway_backend_fingerprint(explicit) == legacy
    assert gateway_backend_fingerprint(qualified) != legacy
    assert nominal_route_evidence(qualified) != nominal_route_evidence(route)

    with pytest.raises(ValidationError):
        RouteCapabilities(reasoning_none=1)
    malformed = route.model_copy(update={
        "capabilities": RouteCapabilities().model_copy(update={"reasoning_none": 1}),
    })
    with pytest.raises(ServingStatusError):
        nominal_route_evidence(malformed)


def test_count_for_legacy_envelope_is_stale_for_explicit_effort(server):
    srv = gateway.loopback_scenario(server)
    config = gateway.make_config(
        srv.url, RouteCapabilities(json_mode=True, reasoning_none=True))
    legacy = gateway.expected_payload(annotation(reasoning_effort=None), config)
    capacity = 1024
    observe, calls, _ = gateway.make_observe(
        capacity, gateway_backend_fingerprint(config.route), stale_payload=legacy)
    result = gateway.guarded_call(
        gateway._guarded_generator(config, observe=observe, capacity=capacity), annotation())
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == (
        "rendered budget refused: observation payload bytes do not match "
        "the sent payload (stale payload binding)")
    assert len(calls) == 1
    assert not srv.requests
