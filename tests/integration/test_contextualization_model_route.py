"""Witness: the bounded selected-model route for the contextualize command.

PAR-010-CONTEXTUALIZE-MODEL-ROUTE-A (selected gateway/direct annotation
generator over the real BudgetedTransport; deterministic software
behavior only; zero inference, zero live model/build, loopback routes).

The witness uses the REAL GatewayGenerator / DirectNativeGenerator
normal entries against the real GatewayTransport wrapped in the real
BudgetedTransport, with focused owned 127.0.0.1 loopback recorders
(conftest RecordingServer, the direct rendered-budget witness scenario
and the pinned gateway completed shape).  Preparation is asserted to
make zero HTTP calls and spend no allowance; every actual call goes
through the prepared client's normal generate entry.

The explicit guarded Gateway selection uses the same prepared client
with a synthetic rendered observation and a dispatch check. The
loopback recorder and boundary counts cover guarded admission, the
fixed end and the finite retry allowance.

Coverage:
- an explicit gateway selection reaches only its intended route (the
  live direct route stays at zero requests), admits a genuine
  one-target JSON annotation request under the configured exact output
  reserve, and travels the exact resolved trusted secret reference as
  the Bearer supplied_bytes of the selected route;
- the prepared identity's JSON_MODE capability reflects only the
  selected configuration's JSON declaration (the configured gateway
  route's JSON-mode capability, or the selected direct configuration's
  tested JSON grammar declaration): with the matching selected flag the
  real trusted ParentRequestBuilder admits the real prepared identity,
  and without it the builder refuses and the identity does not claim
  support, in both modes, with the name, adapter and any revision
  preserved exactly;
- an explicit direct selection with the existing trusted
  RenderedBudgetRoute consumes one template unit before the single
  completion, admits the JSON request on the declared counting policy,
  and carries the exact modeled output budget on the wire;
- an unavailable selected route is a safe adapter result with no
  fallback (the other live route stays at zero requests), in both
  modes;
- budget exhaustion at the boundary prevents the next HTTP call (the
  template unit is consumed, the completion is never dispatched), with
  no fill-in counts on the denied work;
- an ambiguous dispatch (accepted POST, closed before headers) is
  retained in its own category with zero known responses, never
  replayed, and the safe accounting stays content-free int categories;
- the admission table refuses unsupported or unconfigured mode, a
  configured fallback, an absent gateway supplied_bytes, an unmaterialized
  direct mode, an elapsed or malformed caller deadline, a malformed
  budget and a mis-modeled rendered-budget route, all before any
  transport activity (every recorder stays at zero requests);
- the nominal annotation purpose and the selected model are guarded at
  the generate entry before any transport activity (a non-annotation
  request and a request addressed to another model are refused with
  zero HTTP calls);
- the configured exact output reserve limit is enforced with
  pre-dispatch refusal and zero HTTP calls in both modes.
"""

from __future__ import annotations

import time
from dataclasses import fields, replace

import pytest

from conftest import SYNTHETIC_API_KEY
from test_direct_rendered_budget_witness import (
    BUILD_ID,
    MODEL,
    POLICY,
    count_units,
    expected_messages,
    loopback_scenario,
    make_observe,
    render,
)
from test_gateway_generator import completed_json, message_item
from test_gateway_rendered_budget_witness import (
    POLICY as GATEWAY_POLICY,
    SYNTHETIC_BUILD as GATEWAY_BUILD,
    count_units as count_gateway_units,
    expected_payload as expected_gateway_payload,
    make_observation as make_gateway_observation,
)
from test_parent_request_seam_composition import (
    GRANTS_OK,
    TEMPLATE_ID,
    build_journey,
)

from slaif_raggedized_helper import context_model_route as cmr
from slaif_raggedized_helper.context_generation import (
    ANNOTATION_INSTRUCTION_V1,
    ContextualizationError,
    ParentRequestBuilder,
    Sampling,
)
from slaif_raggedized_helper.config import (
    DirectCapabilities,
    DirectDestination,
    DirectGenerationConfig,
    DirectTemplateQualification,
    DegradationPolicy,
    DegradationStep,
    GeneratorConfig,
    RaggedizedConfig,
    RouteCapabilities,
    RouteConfig,
    SecretRef,
)
from slaif_raggedized_helper.model_clients.direct import (
    APPLY_TEMPLATE_PATH,
    COMPLETION_PATH,
    RenderedBudgetRoute,
    direct_backend_fingerprint,
)
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
    gateway_backend_fingerprint,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport, TransportConnectError
from slaif_raggedized_helper.schema import (
    Capability,
    CompletionOutcome,
    GeneratorPurpose,
    GeneratorRequest,
    ModelIdentity,
    TextItem,
)

MODEL_GW = "synthetic-route-gw-witness"
GW_KEY_ENV = "MODEL_ROUTE_GW_KEY_CANARY_ABSENT_UNLESS_SET"
INSTRUCTIONS = "trusted annotation instructions"


def make_route_request(*, model_name, request_id, reserve=16, json_mode=False):
    """One genuine one-target annotation request (JSON-admitted when asked)."""
    caps = {Capability.TEXT}
    required = frozenset()
    extra = {}
    if json_mode:
        caps.add(Capability.JSON_MODE)
        required = frozenset({Capability.JSON_MODE})
        extra["response_format"] = "json_object"
    return GeneratorRequest(
        request_id=request_id,
        purpose=GeneratorPurpose.ANNOTATION,
        items=[TextItem(text=f"route witness {request_id}")],
        model=ModelIdentity(name=model_name, declared_capabilities=frozenset(caps)),
        required_capabilities=required,
        max_output_tokens=reserve,
        deadline_seconds=30.0,
        instructions=INSTRUCTIONS,
        **extra,
    )


def make_gateway_config(
    port, *, caps=None, api_key_ref=None, fallback=None, max_retries=0, reserve=64, route=True
):
    kwargs = dict(
        context_expected_tokens=1024,
        output_reserve_tokens=reserve,
        deadline_seconds=30.0,
        max_retries=max_retries,
    )
    if route:
        kwargs["route"] = RouteConfig(
            base_url=f"http://127.0.0.1:{port}/v1",
            model=MODEL_GW,
            api="v1-responses",
            timeout_seconds=5,
            capabilities=caps or RouteCapabilities(),
        )
    if fallback is not None:
        kwargs["fallback"] = fallback
        kwargs["degradation"] = DegradationPolicy(
            enabled=True, allow=[DegradationStep(name=fallback)]
        )
    secrets = {}
    if api_key_ref is not None:
        kwargs["api_key_ref"] = api_key_ref
        secrets[api_key_ref] = SecretRef(kind="env", name=GW_KEY_ENV)
    return RaggedizedConfig(schema_version=1, generator=GeneratorConfig(**kwargs), secrets=secrets)


def make_direct_config(
    base_url, *, max_output_tokens=64, deadline_seconds=30.0, max_retries=0, json_tested=True
):
    return DirectGenerationConfig(
        mode="offline_diagnostic",
        destination=DirectDestination(base_url=base_url),
        trusted_policy="private_trusted",
        capabilities=DirectCapabilities(json_grammar_tested=json_tested),
        model=MODEL,
        chat_template=None,
        template_qualification=DirectTemplateQualification(
            template=None,
            build_id=BUILD_ID,
            method="apply-template",
            recorded_at="2026-12-21T00:00:00+00:00",
        ),
        slot_id=None,
        max_output_tokens=max_output_tokens,
        deadline_seconds=deadline_seconds,
        max_retries=max_retries,
    )


def make_direct_root_config(direct_cfg):
    return RaggedizedConfig(
        schema_version=1,
        generator=GeneratorConfig(
            context_expected_tokens=1024, output_reserve_tokens=64, deadline_seconds=30.0
        ),
        direct_generation=direct_cfg,
    )


def gateway_ok_scenario(h, r):
    if r.path == RESPONSES_PATH:
        h._send_json(
            200,
            completed_json(
                [message_item("msg_route_1", "synthetic route annotation [1, 2]")],
                usage={"input_tokens": 9, "output_tokens": 3},
            ),
        )
    else:
        h._send_json(404, {"error": {"message": "no such path"}})


def trap_scenario(h, r):
    h._send_json(500, {"error": {"message": "trap route reached"}})


def assert_content_free_evidence(boundary):
    """The safe accounting is exactly the fixed int categories."""
    assert {f.name for f in fields(boundary)} == {
        "attempted_template_work",
        "attempted_model_calls",
        "pre_dispatch_failures",
        "known_responses",
        "ambiguous_dispatches",
        "remaining_dispatches",
    }
    assert all(type(getattr(boundary, f.name)) is int for f in fields(boundary))


def assert_prepared(client, max_dispatches, *recorders):
    """Preparation made zero HTTP calls and spent no allowance."""
    for recorder in recorders:
        assert len(recorder.requests) == 0
    assert client.boundary_evidence() == cmr.RouteBoundaryEvidence(0, 0, 0, 0, 0, max_dispatches)


def test_gateway_selection_reaches_only_intended_route_with_json_admission(server, monkeypatch):
    gw = server(gateway_ok_scenario)
    trap = server(trap_scenario)
    config = make_gateway_config(
        gw.port, caps=RouteCapabilities(json_mode=True), api_key_ref="gw-key"
    )
    monkeypatch.setenv(GW_KEY_ENV, SYNTHETIC_API_KEY)
    request = make_route_request(model_name=MODEL_GW, request_id="rte-gw-1", json_mode=True)
    client = cmr.prepare_annotation_route(
        "gateway", config, end=time.monotonic() + 20.0, max_dispatches=2
    )
    assert client.identity == ModelIdentity(
        name=MODEL_GW,
        adapter="gateway-responses",
        declared_capabilities=frozenset({Capability.TEXT, Capability.JSON_MODE}),
    )
    assert_prepared(client, 2, gw, trap)
    result = client.generate(request)
    assert result.outcome is CompletionOutcome.TERMINAL
    assert result.text == "synthetic route annotation [1, 2]"
    assert result.attempts == 1
    assert gw.count(RESPONSES_PATH) == 1
    assert len(trap.requests) == 0
    assert client.boundary_evidence() == cmr.RouteBoundaryEvidence(0, 1, 0, 1, 0, 1)
    # the existing trusted secret reference resolution is reused: the exact
    # resolved canary travels as the Bearer supplied_bytes on the selected route
    assert gw.requests[0].headers["authorization"] == f"Bearer {SYNTHETIC_API_KEY}"
    assert_content_free_evidence(client.boundary_evidence())


def test_direct_selection_consumes_one_unit_before_completion(server):
    srv, state = loopback_scenario(server)
    trap = server(trap_scenario)
    direct_cfg = make_direct_config(srv.url, max_output_tokens=64, json_tested=True)
    config = make_direct_root_config(direct_cfg)
    expected_prompt = render(expected_messages(INSTRUCTIONS, ["route witness rte-dir-1"]))
    capacity = count_units(expected_prompt) + 16
    observe, calls = make_observe(capacity, direct_backend_fingerprint(direct_cfg))
    rendered_budget = RenderedBudgetRoute(
        context_capacity=capacity, tokenizer_policy=POLICY, observe=observe
    )
    request = make_route_request(
        model_name=MODEL, request_id="rte-dir-1", reserve=16, json_mode=True
    )
    client = cmr.prepare_annotation_route(
        "direct",
        config,
        end=time.monotonic() + 20.0,
        max_dispatches=3,
        rendered_budget=rendered_budget,
    )
    assert client.identity == ModelIdentity(
        name=MODEL,
        adapter="native-completion",
        declared_capabilities=frozenset({Capability.TEXT, Capability.JSON_MODE}),
    )
    assert_prepared(client, 3, srv, trap)
    result = client.generate(request)
    assert result.outcome is CompletionOutcome.TERMINAL
    assert result.text == "witness annotation [3, 11]"
    assert result.attempts == 1
    # one template unit is consumed before the single completion
    assert srv.paths == [APPLY_TEMPLATE_PATH, COMPLETION_PATH]
    assert len(trap.requests) == 0
    assert client.boundary_evidence() == cmr.RouteBoundaryEvidence(1, 1, 0, 2, 0, 1)
    # one fresh observation for the single permitted render
    assert [c[0] for c in calls] == [expected_prompt]
    # the exact modeled output budget is the exact request value on the wire
    comp = state["completions"][0]
    assert comp["n_predict"] == 16
    assert comp["prompt"] == expected_prompt
    assert_content_free_evidence(client.boundary_evidence())


def test_prepared_identity_json_capability_matches_selected_configuration(tmp_path):
    """The prepared identity's JSON_MODE comes only from the selected configuration.

    With the matching selected flag, the real trusted ParentRequestBuilder
    admits the real prepared identity; without that flag the builder
    refuses and the identity does not claim support, in both modes.  The
    journey over the owned structured-text fixture supplies the real
    registry and grants, and the exact shipped template and instruction
    bound the builder; every preparation is zero HTTP.
    """
    store, rev_a, rev_b, struct_a, struct_b, registry, result_a, result_b = build_journey(
        tmp_path
    )
    try:
        sampling = Sampling(temperature=0.2)

        def real_builder(model):
            return ParentRequestBuilder(
                registry,
                grants=GRANTS_OK,
                model=model,
                template_id=TEMPLATE_ID,
                instruction=ANNOTATION_INSTRUCTION_V1,
                sampling=sampling,
                deadline_seconds=30.0,
            )

        # Enabled gateway: the configured route's JSON-mode capability is
        # the only source of the prepared identity's JSON_MODE, and the
        # real builder admits the real prepared identity.
        client = cmr.prepare_annotation_route(
            "gateway",
            make_gateway_config(9, caps=RouteCapabilities(json_mode=True)),
            end=time.monotonic() + 20.0,
            max_dispatches=2,
        )
        assert client.identity == ModelIdentity(
            name=MODEL_GW,
            adapter="gateway-responses",
            declared_capabilities=frozenset({Capability.TEXT, Capability.JSON_MODE}),
        )
        real_builder(client.identity)
        # Missing selected gateway capability: no claim, and the builder
        # refuses the identity.
        client = cmr.prepare_annotation_route(
            "gateway", make_gateway_config(9), end=time.monotonic() + 20.0, max_dispatches=2
        )
        assert client.identity == ModelIdentity(name=MODEL_GW, adapter="gateway-responses")
        assert Capability.JSON_MODE not in client.identity.declared_capabilities
        with pytest.raises(ContextualizationError):
            real_builder(client.identity)
        # Enabled direct: the selected configuration's tested JSON
        # grammar declaration is the only source, and the real builder
        # admits the real prepared identity.
        client = cmr.prepare_annotation_route(
            "direct",
            make_direct_root_config(make_direct_config("http://127.0.0.1:9", json_tested=True)),
            end=time.monotonic() + 20.0,
            max_dispatches=2,
        )
        assert client.identity == ModelIdentity(
            name=MODEL,
            adapter="native-completion",
            declared_capabilities=frozenset({Capability.TEXT, Capability.JSON_MODE}),
        )
        real_builder(client.identity)
        # Missing selected direct capability: no claim, and the builder
        # refuses the identity.
        client = cmr.prepare_annotation_route(
            "direct",
            make_direct_root_config(make_direct_config("http://127.0.0.1:9", json_tested=False)),
            end=time.monotonic() + 20.0,
            max_dispatches=2,
        )
        assert client.identity == ModelIdentity(name=MODEL, adapter="native-completion")
        assert Capability.JSON_MODE not in client.identity.declared_capabilities
        with pytest.raises(ContextualizationError):
            real_builder(client.identity)
    finally:
        store.close()


def test_unavailable_selected_route_has_no_fallback(server, closed_port):
    # gateway selected, gateway unavailable, the live direct trap stays cold
    trap = server(trap_scenario)
    config = make_gateway_config(closed_port)
    request = make_route_request(model_name=MODEL_GW, request_id="rte-gw-2")
    client = cmr.prepare_annotation_route(
        "gateway", config, end=time.monotonic() + 20.0, max_dispatches=2
    )
    assert_prepared(client, 2, trap)
    result = client.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.attempts == 1
    assert client.boundary_evidence() == cmr.RouteBoundaryEvidence(0, 1, 1, 0, 0, 1)
    assert len(trap.requests) == 0
    # direct selected, direct unavailable, the live gateway trap stays cold
    gw_trap = server(trap_scenario)
    direct_cfg = make_direct_config(f"http://127.0.0.1:{closed_port}")
    config = make_direct_root_config(direct_cfg)
    request = make_route_request(model_name=MODEL, request_id="rte-dir-2")
    client = cmr.prepare_annotation_route(
        "direct", config, end=time.monotonic() + 20.0, max_dispatches=2
    )
    assert_prepared(client, 2, gw_trap)
    result = client.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.attempts == 1
    assert client.boundary_evidence() == cmr.RouteBoundaryEvidence(1, 0, 1, 0, 0, 1)
    assert len(gw_trap.requests) == 0


def test_budget_exhaustion_prevents_next_http_call(server):
    srv, state = loopback_scenario(server)
    direct_cfg = make_direct_config(srv.url, max_output_tokens=64, json_tested=True)
    config = make_direct_root_config(direct_cfg)
    request = make_route_request(
        model_name=MODEL, request_id="rte-dir-3", reserve=16, json_mode=True
    )
    client = cmr.prepare_annotation_route(
        "direct", config, end=time.monotonic() + 20.0, max_dispatches=1
    )
    assert_prepared(client, 1, srv)
    result = client.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert "dispatch allowance exhausted" in result.error
    assert result.attempts == 1
    assert srv.count(APPLY_TEMPLATE_PATH) == 1
    assert srv.count(COMPLETION_PATH) == 0  # the next HTTP call was never made
    assert state["completions"] == []
    assert client.boundary_evidence() == cmr.RouteBoundaryEvidence(1, 0, 0, 1, 0, 0)
    # no fill-in counts on the denied work: no model call is counted and no
    # response is invented; only the real template response is known
    assert client.boundary_evidence().attempted_model_calls == 0
    assert client.boundary_evidence().ambiguous_dispatches == 0
    assert_content_free_evidence(client.boundary_evidence())


def test_ambiguous_dispatch_is_retained_without_fill_in_counts(server):
    def scenario(h, r):
        h._accept_then_close()

    srv = server(scenario)
    config = make_gateway_config(srv.port, caps=RouteCapabilities(json_mode=True))
    request = make_route_request(model_name=MODEL_GW, request_id="rte-gw-3", json_mode=True)
    client = cmr.prepare_annotation_route(
        "gateway", config, end=time.monotonic() + 20.0, max_dispatches=2
    )
    assert_prepared(client, 2, srv)
    result = client.generate(request)
    assert result.outcome is CompletionOutcome.UNKNOWN_COMPLETION
    assert result.attempts == 1
    assert client.boundary_evidence() == cmr.RouteBoundaryEvidence(0, 1, 0, 0, 1, 1)
    assert srv.count(RESPONSES_PATH) == 1  # accepted exactly once, never replayed
    assert_content_free_evidence(client.boundary_evidence())


def test_admission_table_refuses_before_any_transport(server, monkeypatch):
    trap = server(trap_scenario)
    good_gw = make_gateway_config(9, caps=RouteCapabilities(json_mode=True))
    good_direct = make_direct_root_config(make_direct_config("http://127.0.0.1:9"))
    rendered = RenderedBudgetRoute(
        context_capacity=16, tokenizer_policy=POLICY, observe=lambda *a: None
    )

    def refuse(**overrides):
        kwargs = dict(mode="gateway", config=good_gw, end=time.monotonic() + 20.0, max_dispatches=2)
        kwargs.update(overrides)
        with pytest.raises(cmr.ModelRouteError) as caught:
            cmr.prepare_annotation_route(**kwargs)
        assert len(trap.requests) == 0  # still before any transport activity
        return caught.value.code

    assert refuse(mode="auto") == "mode"
    assert refuse(mode=3) == "mode"
    assert refuse(rendered_budget=rendered) == "mode"
    assert refuse(config={}) == "config"
    assert refuse(config=make_gateway_config(9, route=False)) == "config"
    assert refuse(config=make_gateway_config(9, fallback="degraded-step")) == "config"
    monkeypatch.delenv(GW_KEY_ENV, raising=False)
    assert refuse(config=make_gateway_config(9, api_key_ref="gw-key")) == "config"
    assert (
        refuse(mode="direct", config=make_direct_root_config(DirectGenerationConfig())) == "config"
    )
    assert refuse(mode="direct", config=good_direct, rendered_budget={}) == "config"
    assert refuse(end=time.monotonic() - 0.001) == "deadline"
    assert refuse(end=60) == "deadline"
    assert refuse(end=float("nan")) == "deadline"
    assert refuse(max_dispatches=0) == "budget"
    assert refuse(max_dispatches=True) == "budget"
    assert refuse(max_dispatches="4") == "budget"
    assert len(trap.requests) == 0


def test_generate_guards_nominal_purpose_and_selected_model_before_transport(server):
    gw = server(gateway_ok_scenario)
    config = make_gateway_config(gw.port, caps=RouteCapabilities(json_mode=True))
    client = cmr.prepare_annotation_route(
        "gateway", config, end=time.monotonic() + 20.0, max_dispatches=2
    )
    assert_prepared(client, 2, gw)
    answer_request = GeneratorRequest(
        request_id="rte-adm-ans",
        purpose=GeneratorPurpose.ANSWER,
        items=[TextItem(text="route witness answer")],
        model=ModelIdentity(name=MODEL_GW),
        max_output_tokens=16,
        deadline_seconds=30.0,
    )
    with pytest.raises(cmr.ModelRouteError) as caught:
        client.generate(answer_request)
    assert caught.value.code == "request"
    other_model = make_route_request(model_name="some-other-model", request_id="rte-adm-other")
    with pytest.raises(cmr.ModelRouteError) as caught:
        client.generate(other_model)
    assert caught.value.code == "request"
    assert len(gw.requests) == 0  # both refusals before any transport activity
    assert client.boundary_evidence() == cmr.RouteBoundaryEvidence(0, 0, 0, 0, 0, 2)
    # the actual prepared direct client: the selected model name with an
    # explicitly different request adapter, and an explicitly supplied
    # foreign revision, are both refused before transport
    srv, _state = loopback_scenario(server)
    direct_cfg = make_direct_config(srv.url, max_output_tokens=64, json_tested=True)
    client = cmr.prepare_annotation_route(
        "direct", make_direct_root_config(direct_cfg), end=time.monotonic() + 20.0, max_dispatches=2
    )
    assert_prepared(client, 2, srv)
    wrong_adapter = make_route_request(model_name=MODEL, request_id="rte-adm-adp")
    wrong_adapter = wrong_adapter.model_copy(
        update={
            "model": ModelIdentity(
                name=MODEL,
                adapter="gateway-responses",
                declared_capabilities=frozenset({Capability.TEXT}),
            )
        }
    )
    with pytest.raises(cmr.ModelRouteError) as caught:
        client.generate(wrong_adapter)
    assert caught.value.code == "request"
    foreign_revision = make_route_request(model_name=MODEL, request_id="rte-adm-rev")
    foreign_revision = foreign_revision.model_copy(
        update={
            "model": ModelIdentity(
                name=MODEL,
                adapter="native-completion",
                revision="some-other-revision",
                declared_capabilities=frozenset({Capability.TEXT}),
            )
        }
    )
    with pytest.raises(cmr.ModelRouteError) as caught:
        client.generate(foreign_revision)
    assert caught.value.code == "request"
    assert len(srv.requests) == 0  # zero renderer/completion calls
    assert client.boundary_evidence() == cmr.RouteBoundaryEvidence(0, 0, 0, 0, 0, 2)


def test_configured_output_reserve_limit_refuses_before_dispatch(server):
    gw = server(gateway_ok_scenario)
    config = make_gateway_config(gw.port, caps=RouteCapabilities(json_mode=True), reserve=64)
    request = make_route_request(model_name=MODEL_GW, request_id="rte-gw-4", reserve=65)
    client = cmr.prepare_annotation_route(
        "gateway", config, end=time.monotonic() + 20.0, max_dispatches=2
    )
    result = client.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert "output budget refused" in result.error
    assert gw.count(RESPONSES_PATH) == 0
    assert client.boundary_evidence() == cmr.RouteBoundaryEvidence(0, 0, 0, 0, 0, 2)
    direct_srv, state = loopback_scenario(server)
    direct_cfg = make_direct_config(direct_srv.url, max_output_tokens=64, json_tested=True)
    config = make_direct_root_config(direct_cfg)
    request = make_route_request(model_name=MODEL, request_id="rte-dir-4", reserve=65)
    client = cmr.prepare_annotation_route(
        "direct", config, end=time.monotonic() + 20.0, max_dispatches=2
    )
    result = client.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert "output budget refused" in result.error
    assert direct_srv.count(APPLY_TEMPLATE_PATH) == 0
    assert state["completions"] == []
    assert client.boundary_evidence() == cmr.RouteBoundaryEvidence(0, 0, 0, 0, 0, 2)


@pytest.fixture
def guarded_gateway(server):
    gw = server(gateway_ok_scenario)
    config = make_gateway_config(gw.port, caps=RouteCapabilities(json_mode=True), max_retries=1)
    request = make_route_request(model_name=MODEL_GW, request_id="rte-gw-guarded", json_mode=True)
    return gw, config, request


def guarded_gateway_budget(config, request, observe, *, extra_units=0):
    expected = expected_gateway_payload(request, config.generator)
    capacity = count_gateway_units(expected) + request.max_output_tokens + extra_units
    backend = gateway_backend_fingerprint(config.generator.route)

    def count(call, payload, render_attempt, dispatch_end):
        assert call is request
        assert payload == expected
        observation = make_gateway_observation(
            payload,
            request_id=call.request_id,
            backend_fingerprint=backend,
            capacity=capacity,
            render_attempt=render_attempt,
        )
        return observe(observation, dispatch_end)

    return GatewayRenderedBudgetRoute(
        context_capacity=capacity,
        tokenizer_policy=GATEWAY_POLICY,
        template_build_id=GATEWAY_BUILD,
        observe=GatewayRenderedBudgetObserverWithEnd(count),
    )


@pytest.mark.parametrize(
    "invalid",
    ["missing-budget", "missing-check", "null-budget", "wrong-budget", "null-check", "wrong-check"],
)
def test_guarded_gateway_selection_requires_both_inputs(guarded_gateway, invalid):
    gw, config, request = guarded_gateway
    inputs = {
        "rendered_budget": guarded_gateway_budget(config, request, lambda obs, end: obs),
        "dispatch_check": lambda end: True,
    }
    if invalid.startswith("missing"):
        inputs.pop("rendered_budget" if invalid.endswith("budget") else "dispatch_check")
        with pytest.raises(TypeError):
            cmr.prepare_guarded_gateway_annotation_route(
                config, end=time.monotonic() + 10.0, max_dispatches=1, **inputs
            )
    else:
        field = "rendered_budget" if invalid.endswith("budget") else "dispatch_check"
        inputs[field] = None if invalid.startswith("null") else {}
        with pytest.raises(cmr.ModelRouteError) as caught:
            cmr.prepare_guarded_gateway_annotation_route(
                config, end=time.monotonic() + 10.0, max_dispatches=1, **inputs
            )
        assert caught.value.code == "config"
    assert gw.requests == []


@pytest.mark.parametrize("mismatch", ["purpose", "name", "adapter", "revision"])
def test_guarded_gateway_checks_annotation_identity_before_count(guarded_gateway, mismatch):
    gw, config, request = guarded_gateway
    events = []
    budget = guarded_gateway_budget(config, request, lambda obs, end: events.append(obs))
    client = cmr.prepare_guarded_gateway_annotation_route(
        config,
        end=time.monotonic() + 10.0,
        max_dispatches=1,
        rendered_budget=budget,
        dispatch_check=events.append,
    )
    if mismatch == "purpose":
        supplied = request.model_copy(update={"purpose": GeneratorPurpose.ANSWER})
    else:
        model = request.model.model_copy(update={mismatch: "synthetic-other-identity"})
        supplied = request.model_copy(update={"model": model})
    with pytest.raises(cmr.ModelRouteError) as caught:
        client.generate(supplied)
    assert caught.value.code == "request"
    assert events == []
    assert_prepared(client, 1, gw)


@pytest.mark.parametrize(
    ("owner_seconds", "request_seconds"),
    [(8.0, 30.0), (50.0, 40.0), (50.0, 15.0)],
    ids=["owner-end", "config-end", "request-end"],
)
def test_guarded_gateway_exact_fit_observes_and_posts_once(
    guarded_gateway, monkeypatch, owner_seconds, request_seconds
):
    gw, config, request = guarded_gateway
    request = request.model_copy(update={"deadline_seconds": request_seconds})
    now = time.monotonic()
    owner_end = now + owner_seconds
    clipped = min(owner_end, now + config.generator.deadline_seconds, now + request_seconds)
    events = []
    seen = []
    real_post = GatewayTransport.post_json

    def observe(observation, end):
        events.append(("count", end))
        seen.append(observation)
        return observation

    def check(end):
        events.append(("check", end))
        assert gw.requests == []
        return True

    def post(transport, path, body, *, deadline=None):
        events.append(("dispatch", deadline))
        return real_post(transport, path, body, deadline=deadline)

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    client = cmr.prepare_guarded_gateway_annotation_route(
        config,
        end=owner_end,
        max_dispatches=2,
        rendered_budget=guarded_gateway_budget(config, request, observe),
        dispatch_check=check,
        clock=lambda: now,
    )
    assert client.deadline == owner_end
    assert client.identity == ModelIdentity(
        name=MODEL_GW,
        adapter="gateway-responses",
        declared_capabilities=frozenset({Capability.TEXT, Capability.JSON_MODE}),
    )
    assert events == []
    assert_prepared(client, 2, gw)
    result = client.generate(request)
    assert result.outcome is CompletionOutcome.TERMINAL
    assert result.attempts == 1
    assert result.usage.input_tokens == 9
    assert result.usage.output_tokens == 3
    assert events == [("count", clipped), ("check", clipped), ("dispatch", clipped)]
    assert len(seen) == len(gw.requests) == 1
    observation = seen[0]
    assert observation.prompt_tokens + request.max_output_tokens == observation.context_capacity
    assert gw.requests[0].path == RESPONSES_PATH
    assert gw.requests[0].body == observation.prompt_bytes
    assert client.boundary_evidence() == cmr.RouteBoundaryEvidence(0, 1, 0, 1, 0, 1)


@pytest.mark.parametrize(
    ("case", "error", "expected_events"),
    [
        ("missing", "observation missing", ["count"]),
        ("invalid", "malformed observation", ["count"]),
        ("stale", "stale payload binding", ["count"]),
        ("over-capacity", "capacity", ["count"]),
        ("changed", "dispatch check refused", ["count", "check"]),
        ("expired", "dispatch check refused", ["count", "check"]),
    ],
)
def test_guarded_gateway_refusals_leave_http_and_allowance_untouched(
    guarded_gateway, case, error, expected_events
):
    gw, config, request = guarded_gateway
    now = time.monotonic()
    events = []
    approved = True

    def observe(observation, end):
        nonlocal approved
        events.append("count")
        if case == "missing":
            return None
        if case == "invalid":
            return object()
        if case == "stale":
            return replace(observation, prompt_bytes=b'{"synthetic":"different"}')
        if case == "changed":
            approved = False
        return observation

    def check(end):
        nonlocal now
        events.append("check")
        if case == "expired":
            now = end
        return approved

    client = cmr.prepare_guarded_gateway_annotation_route(
        config,
        end=now + 10.0,
        max_dispatches=1,
        rendered_budget=guarded_gateway_budget(
            config, request, observe, extra_units=-1 if case == "over-capacity" else 0
        ),
        dispatch_check=check,
        clock=lambda: now,
    )
    result = client.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert error in result.error
    assert result.attempts == 1
    assert events == expected_events
    assert_prepared(client, 1, gw)


@pytest.mark.parametrize("point", ["count", "check"])
def test_guarded_gateway_interruption_propagates_before_post(guarded_gateway, point):
    gw, config, request = guarded_gateway
    interruption = KeyboardInterrupt()
    events = []

    def observe(observation, end):
        events.append("count")
        if point == "count":
            raise interruption
        return observation

    def check(end):
        events.append("check")
        raise interruption

    client = cmr.prepare_guarded_gateway_annotation_route(
        config,
        end=time.monotonic() + 10.0,
        max_dispatches=1,
        rendered_budget=guarded_gateway_budget(config, request, observe),
        dispatch_check=check,
    )
    with pytest.raises(KeyboardInterrupt) as caught:
        client.generate(request)
    assert caught.value is interruption
    assert events == (["count"] if point == "count" else ["count", "check"])
    assert_prepared(client, 1, gw)


@pytest.mark.parametrize("case", ["permitted", "changed", "exhausted"])
def test_guarded_gateway_retry_rechecks_before_spending_original_allowance(
    guarded_gateway, monkeypatch, case
):
    gw, config, request = guarded_gateway
    now = time.monotonic()
    owner_end = now + 50.0
    clipped = now + request.deadline_seconds
    allowance = 1 if case == "exhausted" else 2
    observations = []
    events = []
    real_post = GatewayTransport.post_json

    def observe(observation, end):
        events.append(("count", end))
        observations.append(observation)
        return observation

    def check(end):
        events.append(("check", end))
        assert gw.requests == []
        return case != "changed" or len(observations) == 1

    def post(transport, path, body, *, deadline=None):
        nonlocal now
        events.append(("dispatch", deadline))
        if len(observations) == 1:
            now += 1.0
            raise TransportConnectError("synthetic pre-send connect failure")
        return real_post(transport, path, body, deadline=deadline)

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    client = cmr.prepare_guarded_gateway_annotation_route(
        config,
        end=owner_end,
        max_dispatches=allowance,
        rendered_budget=guarded_gateway_budget(config, request, observe),
        dispatch_check=check,
        clock=lambda: now,
    )
    assert_prepared(client, allowance, gw)
    result = client.generate(request)
    assert result.attempts == 2
    assert len(observations) == 2
    first, second = observations
    assert first.prompt_bytes == second.prompt_bytes
    assert first.render_attempt != second.render_attempt
    expected_events = [("count", clipped), ("check", clipped), ("dispatch", clipped)]
    expected_events += [("count", clipped), ("check", clipped)]
    if case == "permitted":
        expected_events.append(("dispatch", clipped))
        assert result.outcome is CompletionOutcome.TERMINAL
        assert len(gw.requests) == 1
        assert gw.requests[0].path == RESPONSES_PATH
        assert gw.requests[0].body == second.prompt_bytes
        assert client.boundary_evidence() == cmr.RouteBoundaryEvidence(0, 2, 1, 1, 0, 0)
    else:
        assert result.outcome is CompletionOutcome.FAILED
        error = "dispatch check refused" if case == "changed" else "allowance exhausted"
        assert error in result.error
        assert gw.requests == []
        assert client.boundary_evidence() == cmr.RouteBoundaryEvidence(0, 1, 1, 0, 0, allowance - 1)
    assert events == expected_events
