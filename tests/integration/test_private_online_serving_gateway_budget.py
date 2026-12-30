"""A produced text-count provider through the owned guarded Gateway consumer."""

from dataclasses import replace
import json
import time

import pytest

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import private_evidence_generation as generation
from slaif_raggedized_helper import private_evidence_release as release
from slaif_raggedized_helper import private_online_serving_gateway as owner
from slaif_raggedized_helper import private_online_serving_gateway_budget as provider
from slaif_raggedized_helper import private_online_serving_status as status
from slaif_raggedized_helper.model_clients.gateway import RESPONSES_PATH, GatewayGenerator
from slaif_raggedized_helper.schema import CompletionOutcome, GeneratorRequest

import test_gateway_rendered_budget_witness as wire
import test_private_evidence_guarded_answer_fixture as retained
import test_private_online_serving_configured_selection as configured
from test_private_evidence_guarded_answer_fixture import dual_world  # noqa: F401
from test_private_online_serving_gateway import _association, _synthetic_current


_MISSING = "rendered budget refused: rendered-payload observation missing"


def _declaration(selection, count, *, capacity=512, payload_cap=4096):
    return provider.GatewayTextCountDeclaration(
        route_identity=selection.route_identity,
        runtime_scope=selection.runtime_scope,
        tokenizer_policy=wire.POLICY,
        template_build_id=wire.SYNTHETIC_BUILD,
        context_capacity=capacity,
        payload_cap_bytes=payload_cap,
        count_bytes=count,
    )


def _prepare(config, count, *, capacity=512, payload_cap=4096, selection=None, declared=None):
    if selection is None:
        selection, declared = _association(config)
    current = _synthetic_current(selection, declared)
    end = wire.owner_end()
    produced = provider.prepare_serving_gateway_budget(
        config, selection.runtime_scope,
        _declaration(selection, count, capacity=capacity, payload_cap=payload_cap), end=end,
    )
    prepared = owner.prepare_serving_gateway(
        config, selection, declared, end=end, budget=produced, current=current,
    )
    assert type(produced) is owner.ServingGatewayBudget
    assert type(prepared) is owner.PreparedServingGateway
    assert type(prepared.generator) is GatewayGenerator
    assert prepared.generator._config is config
    assert prepared.generator._rendered_budget is produced.route
    assert prepared.generator._transport is None
    assert prepared.end is end
    assert prepared.observation is current.observation
    return prepared


def test_produced_provider_measures_actual_retained_answer_wire(
    dual_world, server, tmp_path,  # noqa: F811
):
    pin_owner, held, source, first, second, pack = retained._setup(dual_world)
    try:
        srv = wire.loopback_scenario(server, answer_text=retained.ANSWERED_JSON)
        application = cfg.RaggedizedConfig(
            generator=wire.make_config(srv.url, max_retries=0),
            profiles=configured._default_profiles(),
        )
        path = tmp_path / "gateway-budget.json"
        path.write_text(application.model_dump_json(), encoding="utf-8")
        admitted = cfg.load_config(path)
        config = admitted.generator
        selection, declared = status.configured_online_selection(
            admitted, status.SnapshotObservation(dual_world["final"], 3, True),
            configured.RERANK_NAME, configured.QUERY_NAME,
            code_scope=configured.CODE_SCOPE, model_scope=configured.MODEL_SCOPE,
            runtime_scope=configured.RUNTIME_SCOPE,
        )
        request, _ = retained._rendered_request(first, second)
        expected = wire.expected_payload(request, config)
        measured = []

        def count(payload):
            assert type(payload) is bytes
            measured.append(payload)
            return wire.count_units(payload)

        prepared = _prepare(
            config, count, capacity=wire.count_units(expected) + retained.RESERVE,
            payload_cap=len(expected), selection=selection, declared=declared,
        )
        assert prepared.observation.ready is True
        assert declared.qualification is None
        assert measured == srv.requests == []
        authorization, phases = retained._identity_provider({
            "x": [retained._authority_for(dual_world, "x")],
            "y": [retained._authority_for(dual_world, "y")],
        })
        end = wire.owner_end()
        guard = release.build_release_guard(
            pin_owner=pin_owner, held_value=held, catalog_id=source.catalog_id,
            pack=pack, operation_end=end, authorization_provider=authorization,
        )
        answer = generation.generate_evidence_answer(
            question=retained.QUESTION, history=retained.HISTORY, pack=pack,
            request_id=retained.REQUEST_ID, generator=prepared.generator, release_guard=guard,
            operation_end=end, output_reserve=retained.RESERVE,
            deadline_seconds=retained.DEADLINE,
        )
        assert type(answer) is generation.EvidenceAnswer and answer.answer == retained.ANSWER_TEXT
        assert tuple(c.association for c in answer.citations) == pack.allocate()
        assert answer.citations[0].evidence is first and answer.citations[1].evidence is second
        assert [(phase, admission.document_id) for phase, admission in phases] == [
            ("before_exposure", "x"), ("before_exposure", "y"),
            ("after_completion", "x"), ("after_completion", "y"),
        ]
        assert srv.count(RESPONSES_PATH) == 1
        assert measured == [srv.requests[0].body] == [expected]
        assert json.loads(measured[0])["max_output_tokens"] == retained.RESERVE
    finally:
        pin_owner.close()


@pytest.mark.parametrize("case", ["over", "missing", "bool", "negative", "wide", "failure"])
def test_measurement_refusal_keeps_zero_posts(server, case):
    srv = wire.loopback_scenario(server)
    config = wire.make_config(srv.url, max_retries=0)
    request = wire.make_request()
    payload = wire.expected_payload(request, config)
    exact = wire.count_units(payload)
    measured = []

    def count(body):
        measured.append(body)
        if case == "failure":
            raise OSError("synthetic non-authoritative measurement detail")
        return {"over": exact + 1, "missing": None, "bool": True,
                "negative": -1, "wide": 2_147_483_648}[case]

    prepared = _prepare(config, count, capacity=exact + request.max_output_tokens)
    result = wire.guarded_call(prepared.generator, request)
    expected = {
        "over": "rendered budget refused: rendered input plus output reserve exceeds "
                "the stated context capacity",
        "failure": "rendered budget refused: observer failure",
    }
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == expected.get(case, _MISSING)
    assert measured == [payload] and srv.requests == []


def _unexpected(*args):
    pytest.fail("the bounded admission reached measurement or transport")


@pytest.mark.parametrize("overrides", [
    {"route_identity": "sha256:" + "a" * 64}, {"route_identity": object()},
    {"runtime_scope": "other-runtime"}, {"runtime_scope": "x" * 257},
    {"tokenizer_policy": ""}, {"tokenizer_policy": "x" * 257},
    {"template_build_id": True}, {"template_build_id": "x" * 257},
    {"context_capacity": 0}, {"context_capacity": True}, {"context_capacity": 1025},
    {"payload_cap_bytes": 0}, {"payload_cap_bytes": True}, {"payload_cap_bytes": 1_048_577},
    {"count_bytes": None},
])
def test_malformed_declaration_refuses_before_work(overrides, monkeypatch):
    config = wire.make_config("http://127.0.0.1:1/v1")
    selection, _ = _association(config)
    declaration = replace(_declaration(selection, _unexpected), **overrides)
    monkeypatch.setattr(GatewayGenerator, "_transport_instance", _unexpected)
    _assert_setup_refused(config, selection.runtime_scope, declaration, end=wire.owner_end())


def _assert_setup_refused(config, runtime_scope, declaration, *, end):
    with pytest.raises(provider.ServingGatewayBudgetError) as caught:
        provider.prepare_serving_gateway_budget(config, runtime_scope, declaration, end=end)
    error = caught.value
    assert error.args == ("private serving Gateway budget refused",)
    assert error.__cause__ is error.__context__ is None


@pytest.mark.parametrize("case", ["expired", "crossed", "infinite", "boolean", "foreign-config",
                                   "foreign-declaration", "invalid-runtime", "scope-mismatch"])
def test_malformed_setup_and_original_end_keep_fixed_refusal(monkeypatch, case):
    config = wire.make_config("http://127.0.0.1:1/v1")
    selection, _ = _association(config)
    runtime = selection.runtime_scope
    declaration = _declaration(selection, _unexpected)
    end = wire.owner_end()
    if case == "crossed":
        clock = iter((end - 1.0, end))
        monkeypatch.setattr(provider, "monotonic", lambda: next(clock))
    elif case == "expired":
        end = time.monotonic()
    elif case == "infinite":
        end = float("inf")
    elif case == "boolean":
        end = True
    elif case == "foreign-config":
        config = object()
    elif case == "foreign-declaration":
        declaration = object()
    elif case == "invalid-runtime":
        runtime = "x" * 257
    else:
        runtime = "other-expected-runtime"
    _assert_setup_refused(config, runtime, declaration, end=end)


def test_setup_and_measurement_interruptions_keep_identity(server, monkeypatch):
    srv = wire.loopback_scenario(server)
    config = wire.make_config(srv.url)
    selection, _ = _association(config)
    error = KeyboardInterrupt("bounded synthetic counting interruption")

    def stop(*args):
        raise error

    with monkeypatch.context() as setup:
        setup.setattr(provider, "monotonic", stop)
        with pytest.raises(KeyboardInterrupt) as caught:
            provider.prepare_serving_gateway_budget(
                config, selection.runtime_scope, _declaration(selection, _unexpected),
                end=wire.owner_end(),
            )
        assert caught.value is error
    prepared = _prepare(config, stop)
    with pytest.raises(KeyboardInterrupt) as caught:
        wire.guarded_call(prepared.generator, wire.make_request())
    assert caught.value is error and srv.requests == []


def test_payload_shape_guard_starts_no_counter_and_preserves_wire_cap(server):
    srv = wire.loopback_scenario(server)
    config = wire.make_config(srv.url)
    selection, _ = _association(config)
    budget = provider.prepare_serving_gateway_budget(
        config, selection.runtime_scope, _declaration(selection, _unexpected, payload_cap=8),
        end=wire.owner_end(),
    )
    request = wire.make_request()
    for payload in (b"", b"123456789", bytearray(b"short"), "not bytes"):
        assert budget.route.observe(request, payload, "fixture-attempt") is None
    for malformed in (object(), GeneratorRequest.model_construct(),
                      request.model_copy(update={"items": []}), wire.make_visual_request()):
        assert budget.route.observe(malformed, b"sample", "fixture-attempt") is None
    for attempt in (None, "", "x" * 257):
        assert budget.route.observe(request, b"sample", attempt) is None
    prepared = _prepare(config, _unexpected, payload_cap=8)
    result = wire.guarded_call(prepared.generator, request)
    assert result.outcome is CompletionOutcome.FAILED and result.error == _MISSING
    assert srv.requests == []


def test_text_provider_refuses_visual_payload_before_counting(server):
    srv = wire.loopback_scenario(server)
    config = wire.make_config(srv.url, cfg.RouteCapabilities(vision=True))
    prepared = _prepare(config, _unexpected)
    resolver = wire._StaticImageResolver("data:image/png;base64,AA==")
    prepared.generator._image_resolver = resolver
    result = wire.guarded_call(prepared.generator, wire.make_visual_request())
    assert resolver.calls == 1
    assert result.outcome is CompletionOutcome.FAILED and result.error == _MISSING
    assert srv.requests == []


@pytest.mark.parametrize("count", [0, 2_147_483_647])
def test_exact_payload_and_count_bounds_bind_nominal_observation(count):
    config = wire.make_config("http://127.0.0.1:1/v1")
    selection, _ = _association(config)
    declaration = _declaration(selection, lambda _: count, payload_cap=1_048_576)
    budget = provider.prepare_serving_gateway_budget(
        config, selection.runtime_scope, declaration, end=wire.owner_end(),
    )
    payload = b"x" * 1_048_576
    request = wire.make_request()
    result = budget.route.observe(request, payload, "fixture-attempt")
    assert type(result) is provider.GatewayRenderedBudgetObservation
    assert result.prompt_bytes is payload and result.prompt_tokens == count
    assert result.request_id == request.request_id and result.render_attempt == "fixture-attempt"
    assert result.backend_fingerprint == selection.route_identity
    assert result.context_capacity == declaration.context_capacity
    assert result.template_build_id == declaration.template_build_id
    assert result.tokenizer_policy == declaration.tokenizer_policy


@pytest.mark.parametrize("case", ["spent", "crossed"])
def test_operation_end_covers_produced_observation(server, case):
    srv = wire.loopback_scenario(server)
    config = wire.make_config(srv.url)
    end = wire.owner_end()
    now = end if case == "spent" else end - 1.0
    measured = []

    def count(payload):
        nonlocal now
        measured.append(payload)
        now = end
        return wire.count_units(payload)

    prepared = _prepare(config, count)
    prepared.generator._clock = lambda: now
    request = wire.make_request()
    result = prepared.generator.generate_guarded(request, operation_end=end)
    assert result.outcome is CompletionOutcome.FAILED
    expected = "rendered budget refused: operation end spent before start"
    assert result.error == (expected if case == "spent" else "deadline exhausted before dispatch")
    assert measured == ([] if case == "spent" else [wire.expected_payload(request, config)])
    assert srv.requests == []


def test_produced_observation_counts_each_permitted_retry(server, monkeypatch):
    srv = wire.loopback_scenario(server)
    config = wire.make_config(srv.url, max_retries=1)
    request = wire.make_request()
    payload = wire.expected_payload(request, config)
    measured, observations = [], []
    observation_type = provider.GatewayRenderedBudgetObservation

    def count(body):
        measured.append(body)
        return wire.count_units(body)

    def observe(**kwargs):
        result = observation_type(**kwargs)
        observations.append(result)
        return result

    monkeypatch.setattr(provider, "GatewayRenderedBudgetObservation", observe)
    capacity = wire.count_units(payload) + request.max_output_tokens
    prepared = _prepare(config, count, capacity=capacity)
    transport = wire._PreSendFailOnceTransport(wire._real_transport(srv))
    prepared.generator._transport = transport
    assert observations == measured == srv.requests == []
    result = wire.guarded_call(prepared.generator, request)
    assert result.outcome is CompletionOutcome.TERMINAL and result.attempts == 2
    assert transport.entries == [RESPONSES_PATH, RESPONSES_PATH]
    assert measured == [payload, payload] and len(observations) == 2
    assert observations[0].prompt_bytes is measured[0]
    assert observations[1].prompt_bytes is measured[1]
    assert observations[0].render_attempt != observations[1].render_attempt
    assert srv.count(RESPONSES_PATH) == 1 and srv.requests[0].body == payload
    assert result.usage.input_tokens == 5 and result.usage.output_tokens == 1


@pytest.mark.parametrize(
    ("owner_seconds", "config_seconds", "request_seconds", "clipped_seconds"),
    [(2.0, 3.0, 4.0, 2.0), (4.0, 2.0, 3.0, 2.0), (3.0, 4.0, 2.0, 2.0)],
    ids=["owner", "config", "request"],
)
def test_end_aware_counter_measures_exact_post_under_clipped_end(
    server, monkeypatch, owner_seconds, config_seconds, request_seconds, clipped_seconds,
):
    srv = wire.loopback_scenario(server)
    config = wire.make_config(srv.url).model_copy(update={"deadline_seconds": config_seconds})
    request = wire.make_request(deadline=request_seconds)
    payload = wire.expected_payload(request, config)
    measured, dispatched = [], []

    def count(body, dispatch_end):
        measured.append((body, dispatch_end))
        return wire.count_units(body)

    capacity = wire.count_units(payload) + request.max_output_tokens
    prepared = _prepare(
        config, provider.GatewayTextCounterWithEnd(count),
        capacity=capacity, payload_cap=len(payload),
    )
    transport = wire._real_transport(srv)
    original_post = transport.post_json

    def post(path, body, *, deadline):
        dispatched.append((path, body, deadline))
        return original_post(path, body, deadline=deadline)

    monkeypatch.setattr(transport, "post_json", post)
    prepared.generator._transport = transport
    now = time.monotonic()
    monkeypatch.setattr(provider, "monotonic", lambda: now)
    prepared.generator._clock = lambda: now
    assert measured == dispatched == srv.requests == []

    result = prepared.generator.generate_guarded(request, operation_end=now + owner_seconds)
    assert result.outcome is CompletionOutcome.TERMINAL and result.attempts == 1
    assert result.usage.input_tokens == 5 and result.usage.output_tokens == 1
    assert measured == [(payload, now + clipped_seconds)]
    assert dispatched == [(RESPONSES_PATH, payload, now + clipped_seconds)]
    assert measured[0][0] is dispatched[0][1] and measured[0][1] is dispatched[0][2]
    assert srv.count(RESPONSES_PATH) == 1 and srv.requests[0].body == payload


@pytest.mark.parametrize(
    "case", ["live", "spent", "crossed", "spent-before-retry", "crossed-on-retry"],
)
def test_end_aware_retry_retains_end_and_stops_on_expiry(server, monkeypatch, case):
    srv = wire.loopback_scenario(server)
    config = wire.make_config(srv.url, max_retries=1)
    request = wire.make_request(deadline=4.0)
    payload = wire.expected_payload(request, config)
    measured, observations, dispatched = [], [], []
    observation_type = provider.GatewayRenderedBudgetObservation
    start = now = time.monotonic()
    deadline = start + 4.0
    end = now if case == "spent" else start + 10.0

    def count(body, dispatch_end):
        nonlocal now
        measured.append((body, dispatch_end))
        if case == "crossed" or (case == "crossed-on-retry" and len(measured) == 2):
            now = dispatch_end
        return wire.count_units(body)

    def observe(**kwargs):
        result = observation_type(**kwargs)
        observations.append(result)
        return result

    prepared = _prepare(config, provider.GatewayTextCounterWithEnd(count))
    transport = wire._PreSendFailOnceTransport(wire._real_transport(srv))
    original_post = transport.post_json

    def post(path, body, *, deadline):
        nonlocal now
        dispatched.append((path, body, deadline))
        if len(dispatched) == 1:
            now = deadline if case == "spent-before-retry" else start + 0.5
        return original_post(path, body, deadline=deadline)

    monkeypatch.setattr(transport, "post_json", post)
    monkeypatch.setattr(provider, "GatewayRenderedBudgetObservation", observe)
    monkeypatch.setattr(provider, "monotonic", lambda: now)
    prepared.generator._clock = lambda: now
    prepared.generator._transport = transport

    result = prepared.generator.generate_guarded(request, operation_end=end)
    counts, dispatches = {
        "live": (2, 2), "spent": (0, 0), "crossed": (1, 0),
        "spent-before-retry": (1, 1), "crossed-on-retry": (2, 1),
    }[case]
    assert measured == [(payload, deadline)] * counts
    assert dispatched == [(RESPONSES_PATH, payload, deadline)] * dispatches
    assert len(observations) == counts
    for (body, dispatch_end), observation in zip(measured, observations, strict=True):
        assert observation.prompt_bytes is body and observation.request_id == request.request_id
        assert dispatch_end is measured[0][1]
    assert len({observation.render_attempt for observation in observations}) == counts
    assert result.attempts == (None if case == "spent" else counts)
    if case == "live":
        assert result.outcome is CompletionOutcome.TERMINAL
        assert srv.count(RESPONSES_PATH) == 1 and srv.requests[0].body == payload
    else:
        assert result.outcome is CompletionOutcome.FAILED and srv.requests == []
        assert result.error == (
            "rendered budget refused: operation end spent before start" if case == "spent"
            else "deadline exhausted before dispatch"
        )


def test_end_aware_provider_refuses_missing_invalid_or_spent_end_before_count(monkeypatch):
    config = wire.make_config("http://127.0.0.1:1/v1")
    selection, _ = _association(config)
    declaration = _declaration(
        selection, provider.GatewayTextCounterWithEnd(_unexpected), payload_cap=6,
    )
    now = time.monotonic()
    monkeypatch.setattr(provider, "monotonic", lambda: now)
    budget = provider.prepare_serving_gateway_budget(
        config, selection.runtime_scope, declaration, end=now + 5.0,
    )
    observe = budget.route.observe
    request = wire.make_request()
    assert callable(declaration.count_bytes) and callable(observe)
    assert observe(request, b"sample", "fixture-attempt") is None
    for end in (None, True, 1, str(now + 1.0), float("nan"), float("inf"), 0.0, now):
        assert observe(request, b"sample", "fixture-attempt", dispatch_end=end) is None
    assert observe(request, b"too long", "fixture-attempt", dispatch_end=now + 1.0) is None


@pytest.mark.parametrize("case", ["malformed", "type-error", "interrupted"])
def test_end_aware_counter_is_called_once_with_no_downgrade(server, monkeypatch, case):
    srv = wire.loopback_scenario(server)
    config = wire.make_config(srv.url)
    request = wire.make_request()
    payload = wire.expected_payload(request, config)
    marker = "synthetic non-authoritative counter detail"
    interruption = KeyboardInterrupt(marker)
    calls = []

    def count(*args):
        calls.append(args)
        if case == "interrupted":
            raise interruption
        if case == "type-error":
            raise TypeError(marker)
        return True

    prepared = _prepare(config, provider.GatewayTextCounterWithEnd(count))
    transport = wire._real_transport(srv)
    monkeypatch.setattr(transport, "post_json", _unexpected)
    prepared.generator._transport = transport
    end = wire.owner_end(5.0)
    if case == "interrupted":
        with pytest.raises(KeyboardInterrupt) as caught:
            prepared.generator.generate_guarded(request, operation_end=end)
        assert caught.value is interruption
    else:
        result = prepared.generator.generate_guarded(request, operation_end=end)
        assert result.outcome is CompletionOutcome.FAILED and result.attempts == 1
        assert result.error == (
            "rendered budget refused: observer failure" if case == "type-error" else _MISSING
        )
    assert calls == [(payload, end)] and srv.requests == []


@pytest.mark.parametrize("case", ["missing-current", "stale-route"])
def test_budget_preserves_current_qualification_gate(server, case):
    srv = wire.loopback_scenario(server)
    config = wire.make_config(srv.url)
    selection, declared = _association(config)
    end = wire.owner_end()
    budget = provider.prepare_serving_gateway_budget(
        config, selection.runtime_scope, _declaration(selection, _unexpected), end=end,
    )
    current = None
    if case == "stale-route":
        other_selection, other_route = _association(wire.make_config("http://127.0.0.1:1/v1"))
        assert other_route.route_identity != declared.route_identity
        current = _synthetic_current(other_selection, other_route)
    prepared = owner.prepare_serving_gateway(
        config, selection, declared, end=end, budget=budget, current=current,
    )
    assert prepared.observation == status.GatewayObservation(
        selection.route_identity, selection.policy_epoch, False, declared,
    )
    result = wire.guarded_call(prepared.generator, wire.make_request())
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "rendered budget route not configured" and srv.requests == []
