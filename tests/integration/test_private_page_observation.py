"""One real Gateway adapter with synthetic authorization, counts and transport."""

import base64
from dataclasses import FrozenInstanceError, replace
from hashlib import sha256
import json
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_online_page_image as page_image
from slaif_raggedized_helper import private_page_transcription as observation
from slaif_raggedized_helper.config import (
    DegradationPolicy,
    DegradationStep,
    GeneratorConfig,
    RouteCapabilities,
    RouteConfig,
)
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayGenerator,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
    gateway_backend_fingerprint,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport, TransportConnectError
from slaif_raggedized_helper.private_online_page_image import OriginalPageImageBinding
from slaif_raggedized_helper.schema import (
    Capability,
    CompletionOutcome,
    ModelIdentity,
    TextItem,
    fingerprint,
)

_PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000020000000108020000007b40e8"
    "dd0000000b49444154789c636000030000070001b286acf40000000049454e44"
    "ae426082"
)
_MARKER = "synthetic-non-authoritative-marker"
_TEXT = json.dumps({"lines": [_MARKER, "Flow: [unreadable] L/min"], "unreadable": True})
_FAILURE = "private page observation refused"
_BACKEND = "http://127.0.0.1:1"
_PROJECTOR = "sha256:" + "3" * 64


def _response(text=_TEXT, usage=None, status="completed"):
    return json.dumps({
        "status": status, "usage": usage,
        "output": [{
            "id": "synthetic-message", "type": "message",
            "role": "assistant", "status": "completed",
            "content": [{"type": "output_text", "text": text}],
        }],
    }).encode()


@pytest.fixture
def world(monkeypatch):
    cfg = GeneratorConfig(
        route=RouteConfig(
            base_url=_BACKEND + "/v1", model="synthetic-qwen", timeout_seconds=4.0,
            capabilities=RouteCapabilities(vision=True, json_mode=True),
        ),
        context_expected_tokens=1024, output_reserve_tokens=64, deadline_seconds=5.0, max_retries=0,
    )
    model = ModelIdentity(name=cfg.route.model, declared_capabilities=frozenset({
        Capability.TEXT, Capability.VISION, Capability.JSON_MODE,
    }))
    binding = OriginalPageImageBinding(
        "sha256:" + "1" * 64, "2" * 64, 2, 2, 1, "synthetic-renderer", sha256(_PNG).hexdigest(),
    )
    trace = []
    transport = GatewayTransport(_BACKEND, timeout_seconds=4.0)
    world = SimpleNamespace(
        trace=trace, now=100.0, reply=_response(), count=12, authorize_result=True,
        binding=binding, model=model, config=cfg, transport=transport, end=120.0,
    )

    def authorize(current, cutoff):
        assert current is binding
        trace.append(("authorize", cutoff))
        return world.authorize_result

    def observe(request, payload, attempt, cutoff):
        trace.append(("budget", cutoff, request, payload))
        return GatewayRenderedBudgetObservation(
            payload, world.count, request.request_id, gateway_backend_fingerprint(cfg.route),
            "synthetic-template", "synthetic-count-policy", 512, attempt,
        )

    def post(owner, path, body, *, deadline):
        assert owner is transport
        trace.append(("post", deadline, path, body))
        return 200, world.reply

    world.authorize = authorize
    world.budget = GatewayRenderedBudgetRoute(
        512, "synthetic-count-policy", "synthetic-template",
        GatewayRenderedBudgetObserverWithEnd(observe),
    )
    monkeypatch.setattr(observation, "monotonic", lambda: world.now)
    monkeypatch.setattr(page_image, "monotonic", lambda: world.now)
    monkeypatch.setattr(GatewayTransport, "post_json", post)
    return world


def _observe(world, **overrides):
    options = dict(
        binding=world.binding, png=_PNG, request_id="observation-1", model=world.model,
        projector_fingerprint=_PROJECTOR, config=world.config, transport=world.transport,
        budget=world.budget, authorize=world.authorize, end=world.end,
    )
    return observation.observe_page(**(options | overrides))


def _refused(world, **overrides):
    with pytest.raises(ValueError) as caught:
        _observe(world, **overrides)
    assert caught.value.args == (_FAILURE,)
    assert caught.value.__cause__ is caught.value.__context__ is None


def _events(world):
    return [event[0] for event in world.trace]


@pytest.mark.parametrize("usage", [None, {"output_tokens": 0}])
@pytest.mark.parametrize(("end", "cutoff"), [(120.0, 105.0), (103.0, 103.0)])
def test_exact_guarded_observation(world, usage, end, cutoff):
    world.reply = _response(usage=usage)
    result = _observe(world, end=end)
    assert type(result) is observation.PageObservation
    assert _events(world) == ["authorize", "authorize", "budget", "authorize", "post", "authorize"]
    assert [event[1] for event in world.trace] == [cutoff] * 5 + [end]
    _, _, request, payload = world.trace[2]
    _, _, path, posted = world.trace[4]
    assert payload is posted and path == "/v1/responses"
    assert request.model == world.model and request.images == [world.binding.image_ref]
    assert request.deadline_seconds == cutoff - world.now
    assert request.max_output_tokens == 64
    envelope = json.loads(payload)
    assert envelope == {
        "model": world.model.name, "store": False,
        "max_output_tokens": 64, "text": {"format": {"type": "json_object"}},
        "input": [{"type": "message", "role": "user", "content": [
            {"type": "input_text", "text": request.items[0].text},
            {"type": "input_image", "image_url":
             "data:image/png;base64," + base64.b64encode(_PNG).decode("ascii")},
        ]}],
    }
    assert result.binding == world.binding and result.request_id == request.request_id
    assert result.model == world.model and result.projector_fingerprint == _PROJECTOR
    assert result.backend_fingerprint == gateway_backend_fingerprint(world.config.route)
    assert result.prompt_fingerprint == fingerprint(request.items[0].text)
    assert result.transcription.lines == (_MARKER, "Flow: [unreadable] L/min")
    assert result.transcription.unreadable is True
    if usage is None:
        assert result.usage is None
    else:
        assert result.usage.output_tokens == 0 and result.usage.input_tokens is None
        assert result.usage.prefill_tokens is result.usage.cache_hit_tokens is None
    assert _MARKER not in repr(result) and "data:image/" not in repr(result)
    with pytest.raises(FrozenInstanceError):
        result.request_id = "another"


@pytest.mark.parametrize(("field", "value"), [
    ("binding", object()), ("png", bytearray(_PNG)), ("png", _PNG + b"x"),
    ("model", object()), ("authorize", None), ("authorize", True), ("transport", object()),
    ("config", object()), ("budget", object()), ("projector_fingerprint", "4" * 64),
    ("projector_fingerprint", "sha256:" + "A" * 64),
    ("end", 120), ("end", 100.0), ("end", 131.0), ("end", float("inf")),
])
def test_bad_public_arguments_do_not_expose_material(world, field, value):
    _refused(world, **{field: value})
    assert world.trace == [] or (field == "png" and _events(world) == ["authorize"])


@pytest.mark.parametrize("kind", [
    "model_name", "model_adapter", "model_capability", "revision", "route_type", "route_api",
    "route_caps", "retry", "fallback", "degrade", "reserve_bool", "deadline_nan",
    "transport_dialect", "transport_endpoint", "transport_userinfo",
    "budget_type", "budget_callback", "budget_capacity", "budget_policy", "budget_template",
])
def test_mismatched_trusted_roles_refuse_before_authorization(world, kind):
    cfg = world.config
    budget = world.budget
    if kind == "model_name":
        world.model = world.model.model_copy(update={"name": _MARKER})
    elif kind == "model_adapter":
        world.model = world.model.model_copy(update={"adapter": "native"})
    elif kind == "model_capability":
        world.model = world.model.model_copy(update={"declared_capabilities": frozenset()})
    elif kind == "revision":
        object.__setattr__(world.binding, "source_revision", _MARKER)
    elif kind == "route_type":
        world.config = cfg.model_copy(update={"route": cfg.route.model_dump()})
    elif kind == "route_api":
        route = cfg.route.model_copy(update={"api": "native"})
        world.config = cfg.model_copy(update={"route": route})
    elif kind == "route_caps":
        caps = cfg.route.capabilities.model_copy(update={"vision": "true"})
        world.config = cfg.model_copy(update={"route": cfg.route.model_copy(
            update={"capabilities": caps},
        )})
    elif kind == "retry":
        world.config = cfg.model_copy(update={"max_retries": 1})
    elif kind == "fallback":
        world.config = cfg.model_copy(update={"fallback": "native"})
    elif kind == "degrade":
        policy = DegradationPolicy(enabled=True, allow=[DegradationStep(name="fallback")])
        world.config = cfg.model_copy(update={"degradation": policy})
    elif kind == "reserve_bool":
        world.config = cfg.model_copy(update={"output_reserve_tokens": True})
    elif kind == "deadline_nan":
        world.config = cfg.model_copy(update={"deadline_seconds": float("nan")})
    elif kind == "transport_dialect":
        world.transport.endpoint_contract = "native"
    elif kind == "transport_endpoint":
        world.transport.base_url = "http://127.0.0.1:2"
    elif kind == "transport_userinfo":
        world.transport.base_url = "http://synthetic@127.0.0.1:1"
    elif kind == "budget_type":
        world.budget = replace(budget, observe=lambda *args: None)
    elif kind == "budget_callback":
        object.__setattr__(budget.observe, "callback", _MARKER)
    elif kind == "budget_capacity":
        world.budget = replace(budget, context_capacity=2048)
    elif kind == "budget_policy":
        object.__setattr__(budget, "tokenizer_policy", "")
    elif kind == "budget_template":
        object.__setattr__(budget, "template_build_id", [])
    _refused(world)
    assert world.trace == []


@pytest.mark.parametrize(("boundary", "expected"), [
    (1, ["authorize"]), (2, ["authorize", "authorize"]),
    (3, ["authorize", "authorize", "budget", "authorize"]),
    (4, ["authorize", "authorize", "budget", "authorize", "post", "authorize"]),
])
@pytest.mark.parametrize("denial", [False, 1, "expire"])
def test_authority_boundaries_allow_no_late_or_denied_release(world, boundary, expected, denial):
    prior = world.authorize
    calls = 0

    def authorize(binding, cutoff):
        nonlocal calls
        calls += 1
        prior(binding, cutoff)
        if calls != boundary:
            return True
        if denial == "expire":
            world.now = 105.0
            return True
        return denial

    _refused(world, authorize=authorize)
    assert _events(world) == expected


def test_over_budget_stops_before_dispatch_check(world):
    world.count = 449
    _refused(world)
    assert _events(world) == ["authorize", "authorize", "budget"]


@pytest.mark.parametrize("phase", ["budget", "post", "parse"])
def test_expiry_during_each_later_call_refuses(world, monkeypatch, phase):
    def expire():
        world.now = 105.0

    if phase == "budget":
        callback = world.budget.observe.callback

        def observe(*args):
            result = callback(*args)
            expire()
            return result

        world.budget = replace(world.budget, observe=GatewayRenderedBudgetObserverWithEnd(observe))
    elif phase == "post":
        post = GatewayTransport.post_json

        def late_post(*args, **kwargs):
            result = post(*args, **kwargs)
            expire()
            return result

        monkeypatch.setattr(GatewayTransport, "post_json", late_post)
    else:
        parse = observation.parse_page_transcription

        def late_parse(text):
            result = parse(text)
            expire()
            return result

        monkeypatch.setattr(observation, "parse_page_transcription", late_parse)

    _refused(world)
    assert _events(world) == (
        ["authorize", "authorize", "budget"] if phase == "budget"
        else ["authorize", "authorize", "budget", "authorize", "post"]
    )


@pytest.mark.parametrize(("text", "status"), [
    (_TEXT, "incomplete"), ("invalid " + _MARKER, "completed"),
    ('{"lines":[],"unreadable":false}', "completed"),
])
def test_nonterminal_and_bad_json_withhold_observation(world, text, status):
    world.reply = _response(text, status=status)
    _refused(world)
    assert _events(world) == ["authorize", "authorize", "budget", "authorize", "post"]


@pytest.mark.parametrize("updates", [
    {"request_id": _MARKER}, {"fingerprint": _PROJECTOR}, {"attempts": True}, {"attempts": 2},
    {"error": _MARKER}, {"outcome": CompletionOutcome.REFUSAL}, {"usage": {}},
])
def test_unchecked_terminal_mismatch_is_refused(world, monkeypatch, updates):
    generate = GatewayGenerator.generate_guarded

    def mutate(*args, **kwargs):
        return generate(*args, **kwargs).model_copy(update=updates)

    monkeypatch.setattr(GatewayGenerator, "generate_guarded", mutate)
    _refused(world)
    assert _events(world) == ["authorize", "authorize", "budget", "authorize", "post"]


def test_terminal_without_guard_is_refused(world, monkeypatch):
    from slaif_raggedized_helper.schema import GeneratorResult

    def bypass(owner, request, **kwargs):
        return GeneratorResult(
            request_id=request.request_id, outcome=CompletionOutcome.TERMINAL,
            text=_TEXT, fingerprint=gateway_backend_fingerprint(world.config.route), attempts=1,
        )

    monkeypatch.setattr(GatewayGenerator, "generate_guarded", bypass)
    _refused(world)
    assert world.trace == []


def test_connect_failure_has_one_attempt_without_replay(world, monkeypatch):
    def fail_connect(*args, **kwargs):
        world.trace.append(("post",))
        raise TransportConnectError(_MARKER)

    monkeypatch.setattr(GatewayTransport, "post_json", fail_connect)
    _refused(world)
    assert _events(world) == ["authorize", "authorize", "budget", "authorize", "post"]


@pytest.mark.parametrize("fault_type", [OSError, KeyboardInterrupt, SystemExit])
def test_authorization_fault_is_fixed_or_propagates_by_identity(world, fault_type):
    fault = fault_type(_MARKER)

    def fail(*args):
        raise fault

    if fault_type is OSError:
        _refused(world, authorize=fail)
    else:
        with pytest.raises(fault_type) as caught:
            _observe(world, authorize=fail)
        assert caught.value is fault
    assert world.trace == []


@pytest.mark.parametrize("phase", ["budget", "post", "release"])
@pytest.mark.parametrize("field", ["items", "images", "model"])
def test_callback_mutation_of_the_serialized_request_blocks_observation(
    world, monkeypatch, phase, field,
):
    original_observer = world.budget.observe.callback
    original_post = GatewayTransport.post_json
    original_authorize = world.authorize
    requests = []

    def mutate(request):
        if field == "items":
            request.items[0] = TextItem(text="changed synthetic observation")
        elif field == "images":
            request.images.clear()
        else:
            object.__setattr__(request.model, "revision", "changed-synthetic-revision")

    def observe(request, *args):
        result = original_observer(request, *args)
        requests.append(request)
        if phase == "budget":
            mutate(request)
        return result

    def post(*args, **kwargs):
        result = original_post(*args, **kwargs)
        if phase == "post":
            mutate(requests[0])
        return result

    def authorize(binding, cutoff):
        allowed = original_authorize(binding, cutoff)
        if phase == "release" and _events(world).count("authorize") == 4:
            mutate(requests[0])
        return allowed

    world.budget = replace(world.budget, observe=GatewayRenderedBudgetObserverWithEnd(observe))
    monkeypatch.setattr(GatewayTransport, "post_json", post)
    _refused(world, authorize=authorize)
    expected = ["authorize", "authorize", "budget"]
    if phase != "budget":
        expected.extend(("authorize", "post"))
    if phase == "release":
        expected.append("authorize")
    assert _events(world) == expected
