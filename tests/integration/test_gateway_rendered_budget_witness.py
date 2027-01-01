"""Witness: rendered-budget admission gate on the configured gateway route.

PAR-013-GATEWAY-BUDGET-A (013 software gate; deterministic software
behavior only; zero inference, zero live model/build).

Exact paths:
- adapter:   src/slaif_raggedized_helper/model_clients/gateway.py
- fixture:   tests/integration/test_gateway_rendered_budget_witness.py
- loopback:  tests/integration/conftest.py (owned 127.0.0.1 RecordingServer)

The witness uses the real GatewayGenerator guarded evidence-owner entry
(generate_guarded) with the private owner's pre-established FIXED
absolute monotonic operation end, against a private owned loopback
recorder and the real GatewayTransport where a dispatch actually
happens; the ordinary generate entry stays intact and is exercised for
the unconfigured behavior. The deterministic synthetic
observation counts the rendered input under the declared synthetic
tokenizer policy ``synthetic-unit-4b-v1`` (one token unit per 4 UTF-8
payload bytes, rounded up); the stated context capacity is a small
declared fixture parameter. The observation binds the exact sent
payload bytes (the client-visible render of the input: text, history and
the serialized admitted image descriptors), the nominal request, the
complete gateway route identity (the existing actual gateway backend
fingerprint, which keeps the pinned API contract), the declared render
identity (the explicitly trusted configured template/build that the
guarded route names, distinct from the pinned contract), the stated
tokenizer policy, the stated context capacity and the adapter-generated
call-local render-attempt correlation value.

Coverage:
- exact-fit equality: rendered input + the separately requested output
  reserve (the exact dispatched max_output_tokens value) equals the
  stated small context capacity; exactly one owned /v1/responses POST
  carries the admitted payload byte-for-byte and the explicit reserve;
  one fresh observation per render; usage stays post-execution;
- refusals, each with zero /v1/responses POSTs and a safe bounded
  diagnostic: one synthetic token unit over the stated capacity, missing
  rendered-payload observation, stale payload/request/template-build
  bindings, incompatible tokenizer policy/capacity, a same-model
  observation from another gateway deployment (complete route identity
  mismatch) and a stale second observation across an identical retry
  (render-attempt correlation);
- a fresh observation follows any permitted new render (one positively
  pre-send connect failure, then the retry re-admits a fresh
  observation before the single real POST), while a pinned stale
  observation refuses the retry with zero recorder POSTs;
- visual: the independent synthetic overhead term is included in the
  observed prompt tokens, the exact ordered input_image descriptors in
  the DECODED payload are validated against the authorized material list
  and the matching request references (a byte substring anywhere in the
  envelope is insufficient), and one synthetic unit lower than the exact
  fit produces zero POSTs (a resolver material the observation authority
  did not authorize is a missing observation, zero POSTs);
- missing or malformed observer values refuse with the bounded safe typed
  diagnostic under EXACT nominal types: a non-observation stand-in, a
  record with broken field values, a nominal record with absent fields,
  a nominal subclass record, a noncanonical bytes field (bytearray) and a
  noncanonical str scalar (a str subclass);
- an ordinary observer failure (a synthetic counting source raising
  OSError) returns a stable content-free FAILED before any POST, with
  non-ordinary interruptions preserved;
- the guarded entry takes the owner's pre-established fixed absolute
  monotonic operation end, clipped to the retained request/adapter
  allowance: a malformed end (not an exact finite positive float) and an
  already spent end refuse before image resolution or any observation or
  dispatch (zero resolver, observer and transport effects), a shorter
  owner end with a longer allowance limits dispatch, expiry before the
  observation refuses with zero observer calls, expiry after the
  observation refuses the POST dispatch, the one end is preserved across
  materialization, observation, dispatch and retry (carried into every
  dispatch call, retries clip against the same end), the same end is also
  checked at EACH guarded image-resolver entry (a resolver completing
  after expiry cannot start a second resolver or any observer/transport
  effect), and the entry requires the guarded route;
+- the guarded context capacity must stay at or below the configured
+  context expectation (a constructor configuration error, the boundary
+  admitted);
- the ordinary generate entry keeps its existing byte-for-byte behavior
  (the gate lives only in generate_guarded; identical payload).

Qualification limit (explicit): these observations qualify the admission
MECHANICS only — binding verification, the single total check, the
reserve, refusal semantics, deadline coverage and byte-for-byte payload
carry-through. The counts are synthetic fixture units under the declared
policy, never an installed-tokenizer claim; the installed model
tokenizer, the installed profile capacity, the real gateway
template/build and the installed visual accounting are live configured
gateway/template/model/visual accounting and remain UNQUALIFIED — they
require separate evidence and authority.
"""

from __future__ import annotations

import json
import time as _real_time

import pytest

from conftest import SYNTHETIC_API_KEY

from slaif_raggedized_helper.config import (
    GeneratorConfig,
    RouteCapabilities,
    RouteConfig,
)
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayGenerator,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
    RESPONSES_PATH,
    build_responses_envelope,
    gateway_backend_fingerprint,
)
from slaif_raggedized_helper.model_clients.transport import (
    GatewayTransport,
    TransportConnectError,
)
from slaif_raggedized_helper.schema import (
    Capability,
    CompletionOutcome,
    GeneratorPurpose,
    GeneratorRequest,
    GeneratorResult,
    ImageRef,
    ModelIdentity,
    TextItem,
)

# Unique synthetic identities for this witness (never real
# credentials/data/model identities).
POLICY = "synthetic-unit-4b-v1"
MODEL = "synthetic-qwen"  # must equal the configured route model
# The declared render identity for the guarded route: an explicitly
# trusted configured template/build, distinct from the pinned API
# contract that stays in the gateway backend fingerprint.
SYNTHETIC_BUILD = "synthetic-gateway-render-1"
SYNTHETIC_IMAGE_OVERHEAD_UNITS = 7


def count_units(payload: bytes) -> int:
    """Declared synthetic tokenizer policy: 1 unit per 4 UTF-8 bytes."""
    return (len(payload) + 3) // 4


def expected_payload(request: GeneratorRequest, config: GeneratorConfig,
                     materials: list[str] | None = None) -> bytes:
    """The exact /v1/responses body the adapter must send (byte-for-byte)."""
    envelope = build_responses_envelope(request, config.route, stream=False,
                                        image_materials=materials)
    return json.dumps(envelope, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True).encode("utf-8")


def make_config(base_url: str, caps: RouteCapabilities | None = None, *,
                timeout_seconds: float = 5.0, max_retries: int = 2) -> GeneratorConfig:
    return GeneratorConfig(
        route=RouteConfig(
            base_url=base_url,
            model=MODEL,
            timeout_seconds=timeout_seconds,
            capabilities=caps or RouteCapabilities(),
        ),
        context_expected_tokens=1024,
        output_reserve_tokens=64,
        deadline_seconds=30,
        max_retries=max_retries,
    )


def make_request(*, text: str = "gateway budget reference one",
                 request_id: str = "gwreq-1", reserve: int = 16,
                 deadline: float = 30.0, **kwargs) -> GeneratorRequest:
    return GeneratorRequest(
        request_id=request_id,
        purpose=GeneratorPurpose.ANSWER,
        items=[TextItem(text=text)],
        model=ModelIdentity(name=MODEL,
                            declared_capabilities=frozenset({Capability.TEXT})),
        required_capabilities=frozenset(),
        max_output_tokens=reserve,
        deadline_seconds=deadline,
        **kwargs,
    )


def make_visual_request(*, request_id: str = "gwreq-vis", reserve: int = 16,
                        deadline: float = 30.0,
                        **kwargs) -> GeneratorRequest:
    return GeneratorRequest(
        request_id=request_id,
        purpose=GeneratorPurpose.VISUAL,
        items=[TextItem(text="describe the synthetic plate")],
        images=[ImageRef(image_id="vis-1", source_revision="rev-1")],
        model=ModelIdentity(name=MODEL,
                            declared_capabilities=frozenset(
                                {Capability.TEXT, Capability.VISION})),
        required_capabilities=frozenset(),
        max_output_tokens=reserve,
        deadline_seconds=deadline,
        **kwargs,
    )


def make_observation(
    payload: bytes,
    *,
    request_id: str,
    backend_fingerprint: str,
    build_id: str = SYNTHETIC_BUILD,
    policy: str = POLICY,
    capacity: int,
    render_attempt: str,
    prompt_tokens: int | None = None,
) -> GatewayRenderedBudgetObservation:
    return GatewayRenderedBudgetObservation(
        prompt_bytes=payload,
        prompt_tokens=(count_units(payload) if prompt_tokens is None
                       else prompt_tokens),
        request_id=request_id,
        backend_fingerprint=backend_fingerprint,
        template_build_id=build_id,
        tokenizer_policy=policy,
        context_capacity=capacity,
        render_attempt=render_attempt,
    )


def broken_observation(payload: bytes, *, request_id: str,
                       backend_fingerprint: str, capacity: int) -> object:
    """A record that slipped around the dataclass validation (broken
    field values); the admission boundary must still refuse it."""
    broken = object.__new__(GatewayRenderedBudgetObservation)
    object.__setattr__(broken, "prompt_bytes", b"")
    object.__setattr__(broken, "prompt_tokens", -5)
    object.__setattr__(broken, "request_id", request_id)
    object.__setattr__(broken, "backend_fingerprint", backend_fingerprint)
    object.__setattr__(broken, "template_build_id", SYNTHETIC_BUILD)
    object.__setattr__(broken, "tokenizer_policy", POLICY)
    object.__setattr__(broken, "context_capacity", capacity)
    object.__setattr__(broken, "render_attempt", "stale-attempt")
    return broken


class _StrSub(str):
    """A noncanonical str scalar shape (a str subclass)."""


class _SubObservation(GatewayRenderedBudgetObservation):
    """A nominal subclass record (noncanonical nominal type)."""


def _canonical_fields(expected: bytes, request: GeneratorRequest,
                      fingerprint: str, capacity: int) -> dict:
    return {
        "prompt_bytes": expected,
        "prompt_tokens": count_units(expected),
        "request_id": request.request_id,
        "backend_fingerprint": fingerprint,
        "template_build_id": SYNTHETIC_BUILD,
        "tokenizer_policy": POLICY,
        "context_capacity": capacity,
        "render_attempt": "witness-attempt-1",
    }


def make_observe(
    capacity: int,
    fingerprint: str,
    *,
    stale_payload: bytes | None = None,
    stale_request_id: str | None = None,
    stale_build_id: str | None = None,
    stale_policy: str | None = None,
    stale_capacity: int | None = None,
    stale_fingerprint: str | None = None,
    missing: bool = False,
    return_stand_in: bool = False,
    broken_fields: bool = False,
    absent_fields: bool = False,
    observer_error: bool = False,
    pin_first: bool = False,
    materials: tuple[str, ...] = (),
    constant_return: object | None = None,
):
    """Deterministic synthetic observation authority for the fixture.

    The visual contribution is an independent synthetic overhead term
    INCLUDED in the observed prompt tokens: the ``materials`` tuple must
    match ``request.images`` 1:1 (the authorized material list against
    the matching request references), and the exact ordered input_image
    descriptors in the DECODED payload (after the text parts, one per
    reference, in order) must equal the authorized materials — a byte
    substring anywhere in the envelope is insufficient evidence. Any
    structural mismatch is a missing observation. ``pin_first`` returns a
    fresh observation for the first render and the SAME old observation
    for every later render (the stale-observation case across an
    identical retry).
    """
    calls: list[tuple[bytes, str]] = []
    counts: list[tuple[int, int]] = []
    pinned: dict = {}

    def observe(request: GeneratorRequest, payload: bytes,
                render_attempt: str) -> GatewayRenderedBudgetObservation | None:
        calls.append((payload, render_attempt))
        if observer_error:
            raise OSError("synthetic counting source failure")
        if absent_fields:
            return object.__new__(GatewayRenderedBudgetObservation)
        effective = stale_payload if stale_payload is not None else payload
        refs = request.images or []
        if len(materials) != len(refs):
            return None  # the authority list must match the references 1:1
        visual_units = 0
        if refs:
            # Validate the exact ordered input_image descriptors in the
            # DECODED payload against the authorized material list and
            # the matching request references (structural, in order).
            try:
                doc = json.loads(effective)
            except ValueError:
                return None
            if not isinstance(doc, dict):
                return None
            input_items = doc.get("input")
            if not isinstance(input_items, list) or len(input_items) != 1:
                return None
            first = input_items[0]
            content = first.get("content") if isinstance(first, dict) else None
            if not isinstance(content, list):
                return None
            n_text = len(request.items)
            if len(content) != n_text + len(refs):
                return None
            for index in range(len(refs)):
                expected_part = {"type": "input_image",
                                 "image_url": materials[index]}
                if content[n_text + index] != expected_part:
                    return None  # the authorized descriptor is not rendered
            visual_units = len(refs) * SYNTHETIC_IMAGE_OVERHEAD_UNITS
        if constant_return is not None:
            return constant_return
        if pin_first and "obs" not in pinned:
            pinned["obs"] = make_observation(
                effective,
                request_id=request.request_id,
                backend_fingerprint=fingerprint,
                capacity=capacity,
                render_attempt=render_attempt,
                prompt_tokens=count_units(effective) + visual_units,
            )
            counts.append((count_units(effective), visual_units))
            return pinned["obs"]
        if pin_first:
            counts.append((count_units(effective), visual_units))
            return pinned["obs"]  # stale: the first render's observation
        if missing:
            return None
        if return_stand_in:
            return {"prompt_bytes": effective}
        if broken_fields:
            return broken_observation(
                effective,
                request_id=request.request_id,
                backend_fingerprint=fingerprint,
                capacity=capacity,
            )
        obs = make_observation(
            effective,
            request_id=(stale_request_id if stale_request_id is not None
                        else request.request_id),
            backend_fingerprint=(stale_fingerprint
                                 if stale_fingerprint is not None
                                 else fingerprint),
            build_id=stale_build_id if stale_build_id is not None
            else SYNTHETIC_BUILD,
            policy=stale_policy if stale_policy is not None else POLICY,
            capacity=stale_capacity if stale_capacity is not None
            else capacity,
            render_attempt=render_attempt,
            prompt_tokens=count_units(effective) + visual_units,
        )
        counts.append((count_units(effective), visual_units))
        return obs

    return observe, calls, counts


class _StaticImageResolver:
    """Trusted bounded resolver: one authorized material for the
    fixture, counting its resolution calls (zero-effect proofs)."""

    def __init__(self, material: str) -> None:
        self.material = material
        self.calls = 0

    def resolve(self, image_ref: ImageRef) -> str:
        self.calls += 1
        return self.material


class _SteppingImageResolver:
    """Bounded multi-image resolver: each resolution consumes one step
    of the injected deterministic clock (bounded resolution work)."""

    def __init__(self, materials, clock) -> None:
        self.materials = list(materials)
        self.clock = clock
        self.calls = 0

    def resolve(self, image_ref: ImageRef) -> str:
        self.calls += 1
        self.clock()  # the resolution takes (bounded) clock time
        return self.materials[self.calls - 1]


def completed_json(output, usage=None, status="completed", **extra):
    """Pinned top-level completed/failed/incomplete response shape."""
    doc = {
        "id": "resp_pinned_1",
        "object": "response",
        "created_at": 123,
        "status": status,
        "model": MODEL,
        "output": output,
    }
    if usage is not None:
        doc["usage"] = usage
    doc.update(extra)
    return doc


def message_item(item_id: str, text: str, status: str = "completed", **extra):
    """One final-dialect message item: array-ordered, NO output_index."""
    if status == "refusal":
        content = [{"type": "refusal", "refusal": "content_filter"}]
    else:
        content = [{"type": "output_text", "text": text,
                    "annotations": [], "logprobs": None}]
    item = {
        "id": item_id,
        "type": "message",
        "status": status,
        "role": "assistant",
        "content": content,
        "phase": None,
    }
    item.update(extra)
    return item


def loopback_scenario(server, *, answer_text: str = "witness answer"):
    """Private owned loopback /v1/responses completion recorder."""
    def scenario(h, r):
        if r.path == RESPONSES_PATH:
            h._send_json(200, completed_json(
                [message_item("m0", answer_text)],
                usage={"input_tokens": 5, "output_tokens": 1}))
        else:
            h._send_json(404, {"error": {"message": "no such path"}})
    return server(scenario)


class _PreSendFailOnceTransport:
    """Wrapper over the real GatewayTransport: every post_json ENTRY is
    recorded; the first entry is a definite pre-send connect failure,
    later entries delegate to the real transport."""

    def __init__(self, inner: GatewayTransport) -> None:
        self.inner = inner
        self.entries: list[str] = []
        self._posts = 0

    def post_json(self, path: str, body: bytes, *,
                  deadline: float | None = None) -> tuple[int, bytes]:
        self.entries.append(path)
        self._posts += 1
        if self._posts == 1:
            raise TransportConnectError("synthetic pre-send connect failure")
        return self.inner.post_json(path, body, deadline=deadline)

    def open_stream(self, path: str, body: bytes, *,
                    deadline: float | None = None):
        return self.inner.open_stream(path, body, deadline=deadline)


def _real_transport(srv) -> GatewayTransport:
    return GatewayTransport(srv.url, timeout_seconds=5.0,
                            api_key=SYNTHETIC_API_KEY)


def _guarded_generator(config, *, observe, capacity, api_key=SYNTHETIC_API_KEY,
                       transport=None, image_resolver=None, clock=None):
    return GatewayGenerator(
        config, api_key=api_key, transport=transport,
        image_resolver=image_resolver, clock=clock,
        rendered_budget=GatewayRenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY,
            template_build_id=SYNTHETIC_BUILD,
            observe=observe))


def owner_end(horizon: float = 30.0, clock=None) -> float:
    """The private owner's pre-established absolute monotonic end,
    established BEFORE the guarded call (on the same clock when a
    deterministic clock is in use)."""
    base = clock() if clock is not None else _real_time.monotonic()
    return base + horizon


def guarded_call(generator, request, *, horizon: float = 30.0) -> GeneratorResult:
    """One guarded entry call with a long pre-established owner end."""
    return generator.generate_guarded(request,
                                      operation_end=owner_end(horizon))


def test_exact_fit_admits_one_post_with_identical_payload(server):
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    expected = expected_payload(request, config)
    units = count_units(expected)
    capacity = units + 16  # exact-fit equality: input + reserve == capacity
    fp = gateway_backend_fingerprint(config.route)
    observe, calls, counts = make_observe(capacity, fp)
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.TERMINAL
    assert result.text == "witness answer"
    assert result.attempts == 1
    assert result.fingerprint == fp
    assert srv.count(RESPONSES_PATH) == 1
    # The single owned POST carries the admitted payload byte-for-byte
    # and the reserve equal to the exact separately requested value.
    assert srv.requests[0].body == expected
    assert json.loads(srv.requests[0].body)["max_output_tokens"] == 16
    # One fresh observation bound to THIS exact render attempt.
    assert len(calls) == 1
    assert calls[0][0] == expected
    assert len(calls[0][1]) == 32  # the call-local render-attempt value
    assert counts == [(units, 0)]
    # Usage reporting stays post-execution (from the provider response).
    assert result.usage is not None
    assert result.usage.input_tokens == 5
    assert result.usage.output_tokens == 1


def test_one_unit_over_refuses_with_zero_posts(server):
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    units = count_units(expected_payload(request, config))
    # total = capacity + 1: exactly one synthetic token unit over budget.
    capacity = units + 16 - 1
    observe, calls, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route))
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == (
        "rendered budget refused: rendered input plus output reserve "
        "exceeds the stated context capacity")
    assert result.attempts == 1
    assert len(calls) == 1  # the observation was made, then the total refused
    assert srv.count(RESPONSES_PATH) == 0


def test_missing_observation_refuses_with_zero_posts(server):
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    capacity = count_units(expected_payload(request, config)) + 16
    observe, calls, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route), missing=True)
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == ("rendered budget refused: rendered-payload "
                            "observation missing")
    assert result.attempts == 1
    assert len(calls) == 1
    assert srv.count(RESPONSES_PATH) == 0


def test_stale_payload_binding_refuses_with_zero_posts(server):
    # A stale observation from a different (history) envelope render:
    # its payload bytes do not match the sent payload -> refusal.
    request = make_request(reserve=16)
    other = make_request(text="stale history reference")
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    capacity = count_units(expected_payload(request, config)) + 16
    observe, _, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route),
        stale_payload=expected_payload(other, config))
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == (
        "rendered budget refused: observation payload bytes do not match "
        "the sent payload (stale payload binding)")
    assert srv.count(RESPONSES_PATH) == 0


def test_stale_request_binding_refuses_with_zero_posts(server):
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    capacity = count_units(expected_payload(request, config)) + 16
    observe, _, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route),
        stale_request_id="gwreq-other")
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == ("rendered budget refused: stale observation "
                            "request binding")
    assert srv.count(RESPONSES_PATH) == 0


def test_same_model_observation_from_another_gateway_refuses(server):
    # Complete route identity: same model and every other field, but the
    # observation is bound to the actual backend fingerprint of ANOTHER
    # configured gateway deployment -> refusal before any POST.
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    other_config = make_config("http://127.0.0.1:1")
    assert other_config.route.model == config.route.model  # same model
    capacity = count_units(expected_payload(request, config)) + 16
    observe, _, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route),
        stale_fingerprint=gateway_backend_fingerprint(other_config.route))
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == ("rendered budget refused: stale observation "
                            "route identity binding")
    assert srv.count(RESPONSES_PATH) == 0


def test_stale_template_build_binding_refuses_with_zero_posts(server):
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    capacity = count_units(expected_payload(request, config)) + 16
    observe, _, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route),
        stale_build_id="synthetic-build-stale")
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == ("rendered budget refused: stale observation "
                            "template/build binding")
    assert srv.count(RESPONSES_PATH) == 0


def test_incompatible_tokenizer_policy_refuses_with_zero_posts(server):
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    capacity = count_units(expected_payload(request, config)) + 16
    observe, _, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route),
        stale_policy="synthetic-unit-8b-v9")
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == (
        "rendered budget refused: observation tokenizer policy is "
        "incompatible with the stated route policy")
    assert srv.count(RESPONSES_PATH) == 0


def test_incompatible_capacity_refuses_with_zero_posts(server):
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    capacity = count_units(expected_payload(request, config)) + 16
    observe, _, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route),
        stale_capacity=capacity + 1)
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == (
        "rendered budget refused: observation context capacity differs "
        "from the stated route capacity")
    assert srv.count(RESPONSES_PATH) == 0


def test_unauthorized_visual_material_refuses_with_zero_posts(server):
    # The resolver materialized a material the observation authority did
    # NOT authorize: the authorized material is not in the render, so the
    # observation is missing (no silent fallback to raw payload units).
    request = make_visual_request(reserve=16)
    resolver_material = "data:image/png;base64,AAAA"
    authority_material = "data:image/png;base64,BBBB"
    srv = loopback_scenario(server)
    config = make_config(srv.url, caps=RouteCapabilities(vision=True))
    expected = expected_payload(request, config,
                                materials=[resolver_material])
    capacity = count_units(expected) + SYNTHETIC_IMAGE_OVERHEAD_UNITS + 16
    observe, calls, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route),
        materials=(authority_material,))
    generator = _guarded_generator(
        config, observe=observe, capacity=capacity,
        image_resolver=_StaticImageResolver(resolver_material))
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == ("rendered budget refused: rendered-payload "
                            "observation missing")
    assert len(calls) == 1
    assert srv.count(RESPONSES_PATH) == 0


def test_exact_fit_visual_admits_with_independent_overhead(server):
    # The visual contribution is an independent synthetic overhead term
    # bound to the exact authorized material identity; the total is an
    # exact fit (payload units + overhead + reserve == capacity).
    request = make_visual_request(reserve=16)
    material = "data:image/png;base64,CCCC"
    srv = loopback_scenario(server)
    config = make_config(srv.url, caps=RouteCapabilities(vision=True))
    expected = expected_payload(request, config, materials=[material])
    units = count_units(expected)
    capacity = units + SYNTHETIC_IMAGE_OVERHEAD_UNITS + 16
    observe, calls, counts = make_observe(
        capacity, gateway_backend_fingerprint(config.route),
        materials=(material,))
    generator = _guarded_generator(
        config, observe=observe, capacity=capacity,
        image_resolver=_StaticImageResolver(material))
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.TERMINAL
    assert result.attempts == 1
    assert srv.count(RESPONSES_PATH) == 1
    assert srv.requests[0].body == expected
    content = json.loads(srv.requests[0].body)["input"][0]["content"]
    assert content[1] == {"type": "input_image", "image_url": material}
    # The overhead term is independent of the payload byte count.
    assert counts == [(units, SYNTHETIC_IMAGE_OVERHEAD_UNITS)]


def test_one_unit_over_visual_refuses_with_zero_posts(server):
    # The SAME exact payload at a capacity exactly one synthetic unit
    # below the exact fit: the total check refuses with zero POSTs.
    request = make_visual_request(reserve=16)
    material = "data:image/png;base64,CCCC"
    srv = loopback_scenario(server)
    config = make_config(srv.url, caps=RouteCapabilities(vision=True))
    expected = expected_payload(request, config, materials=[material])
    units = count_units(expected)
    capacity = units + SYNTHETIC_IMAGE_OVERHEAD_UNITS + 16 - 1
    observe, calls, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route),
        materials=(material,))
    generator = _guarded_generator(
        config, observe=observe, capacity=capacity,
        image_resolver=_StaticImageResolver(material))
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == (
        "rendered budget refused: rendered input plus output reserve "
        "exceeds the stated context capacity")
    assert len(calls) == 1  # the observation was made, then the total refused
    assert srv.count(RESPONSES_PATH) == 0


def test_ordinary_observer_failure_refuses_before_post(server):
    # A synthetic counting source raising OSError inside the observer:
    # generate() returns the stable content-free FAILED before any POST;
    # no OSError escapes the typed result.
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    capacity = count_units(expected_payload(request, config)) + 16
    observe, calls, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route),
        observer_error=True)
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "rendered budget refused: observer failure"
    assert "synthetic counting source" not in (result.error or "")
    assert len(calls) == 1
    assert srv.count(RESPONSES_PATH) == 0


def test_malformed_observer_values_refuse_with_zero_posts(server):
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    capacity = count_units(expected_payload(request, config)) + 16
    fp = gateway_backend_fingerprint(config.route)
    # (a) a non-observation stand-in from the observer;
    observe, _, _ = make_observe(capacity, fp, return_stand_in=True)
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "rendered budget refused: malformed observation"
    assert srv.count(RESPONSES_PATH) == 0
    # (b) a record with broken field values that slipped around the
    # dataclass validation.
    observe, _, _ = make_observe(capacity, fp, broken_fields=True)
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "rendered budget refused: malformed observation"
    assert srv.count(RESPONSES_PATH) == 0


def test_nominal_observation_with_absent_fields_refuses_typed(server):
    # A nominal observation object with absent fields: the admission
    # boundary refuses it with the bounded safe diagnostic (one render,
    # zero POSTs) instead of an escaping AttributeError.
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    capacity = count_units(expected_payload(request, config)) + 16
    observe, calls, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route),
        absent_fields=True)
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "rendered budget refused: malformed observation"
    assert len(calls) == 1
    assert srv.count(RESPONSES_PATH) == 0


class _RealOffsetSteppingClock:
    """Real monotonic base plus deterministic steps: the computed deadline
    is a genuine future real-time instant (the transport's own deadline
    checks stay meaningful) while the generator-local budget advances in
    exact steps."""

    def __init__(self, step: float) -> None:
        self.step = step
        self.base = _real_time.monotonic()
        self.calls = 0

    def __call__(self) -> float:
        value = self.base + self.step * self.calls
        self.calls += 1
        return value


def test_noncanonical_observation_shapes_refuse_typed(server):
    # EXACT nominal types are required at admission: a nominal subclass
    # record, a noncanonical bytes field (bytearray) and a noncanonical
    # str scalar (a str subclass) each refuse with the bounded typed
    # diagnostic (one render each, zero POSTs).
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    expected = expected_payload(request, config)
    capacity = count_units(expected) + 16
    fp = gateway_backend_fingerprint(config.route)
    fields = _canonical_fields(expected, request, fp, capacity)
    # (a) a nominal subclass record (exact nominal type required); it
    # can only exist constructed around the dataclass validation.
    sub = object.__new__(_SubObservation)
    for name, value in fields.items():
        object.__setattr__(sub, name, value)
    observe, calls, _ = make_observe(capacity, fp, constant_return=sub)
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "rendered budget refused: malformed observation"
    assert len(calls) == 1
    assert srv.count(RESPONSES_PATH) == 0
    # (b) a nominal record with a noncanonical BYTES field (bytearray:
    # the constructor normalizes bytes, so this slipped around it).
    broken = object.__new__(GatewayRenderedBudgetObservation)
    for name, value in fields.items():
        object.__setattr__(broken, name, value)
    object.__setattr__(broken, "prompt_bytes", bytearray(expected))
    observe, calls, _ = make_observe(capacity, fp, constant_return=broken)
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "rendered budget refused: malformed observation"
    assert len(calls) == 1
    assert srv.count(RESPONSES_PATH) == 0
    # (c) a nominal record with a noncanonical str scalar (a str subclass
    # is not the exact built-in comparison type).
    broken2 = object.__new__(GatewayRenderedBudgetObservation)
    for name, value in fields.items():
        object.__setattr__(broken2, name, value)
    object.__setattr__(broken2, "request_id", _StrSub(request.request_id))
    observe, calls, _ = make_observe(capacity, fp, constant_return=broken2)
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "rendered budget refused: malformed observation"
    assert len(calls) == 1
    assert srv.count(RESPONSES_PATH) == 0


def test_expired_owner_end_covers_the_observation_step(server):
    # Stepping clock calls: owner end establishment (0), the ONE initial
    # entry sample admitting and clipping the end (0.4 < 1.0), loop
    # check (0.8 < 1.0), post-admission check (1.2 >= 1.0): the one
    # total owner end refuses the POST dispatch after the observation,
    # with zero POSTs.
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    capacity = count_units(expected_payload(request, config)) + 16
    clock = _RealOffsetSteppingClock(step=0.4)
    end = owner_end(1.0, clock)
    observe, calls, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route))
    generator = _guarded_generator(
        config, observe=observe, capacity=capacity, clock=clock)
    result = generator.generate_guarded(request, operation_end=end)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "deadline exhausted before dispatch"
    assert len(calls) == 1  # the observation was made inside the end
    assert srv.count(RESPONSES_PATH) == 0


def test_expired_owner_end_before_observation_refuses(server):
    # The owner end expires after the entry sample but BEFORE the
    # observation: the loop check refuses before any observation or
    # dispatch. Calls: owner (0), entry sample (0.6 < 0.9), loop
    # (1.2 >= 0.9) -> zero observer calls, zero POSTs.
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    capacity = count_units(expected_payload(request, config)) + 16
    clock = _RealOffsetSteppingClock(step=0.6)
    end = owner_end(0.9, clock)
    observe, calls, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route))
    generator = _guarded_generator(
        config, observe=observe, capacity=capacity, clock=clock)
    result = generator.generate_guarded(request, operation_end=end)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "deadline exhausted before dispatch"
    assert calls == []  # the observer was never called
    assert srv.count(RESPONSES_PATH) == 0


def test_guarded_capacity_above_context_expectation_refuses_configuration():
    # The guarded capacity must stay at or below the configured context
    # expectation: strictly above is a configuration error at
    # construction; the boundary (equal) is admitted.
    config = make_config("http://127.0.0.1:1")
    expected_tokens = config.context_expected_tokens
    observe, _, _ = make_observe(expected_tokens, "synthetic-fingerprint")
    with pytest.raises(ValueError):
        GatewayGenerator(
            config, api_key=SYNTHETIC_API_KEY,
            rendered_budget=GatewayRenderedBudgetRoute(
                context_capacity=expected_tokens + 1,
                tokenizer_policy=POLICY,
                template_build_id=SYNTHETIC_BUILD,
                observe=observe))
    # The boundary itself is admitted at construction.
    gateway = GatewayGenerator(
        config, api_key=SYNTHETIC_API_KEY,
        rendered_budget=GatewayRenderedBudgetRoute(
            context_capacity=expected_tokens,
            tokenizer_policy=POLICY,
            template_build_id=SYNTHETIC_BUILD,
            observe=observe))
    assert gateway._rendered_budget.context_capacity == expected_tokens


def test_shorter_owner_end_limits_dispatch(server):
    # A shorter owner end with a longer request/adapter allowance (30 s)
    # limits the call: the longer end (>= the allowance) admits the
    # single real POST, the shorter end refuses after the observation
    # with zero additional POSTs.
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    expected = expected_payload(request, config)
    capacity = count_units(expected) + 16
    # (a) the longer owner end admits the dispatch.
    clock = _RealOffsetSteppingClock(step=0.4)
    observe, _, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route))
    generator = _guarded_generator(
        config, observe=observe, capacity=capacity, clock=clock)
    result = generator.generate_guarded(request,
                                        operation_end=owner_end(30.0, clock))
    assert result.outcome is CompletionOutcome.TERMINAL
    assert srv.count(RESPONSES_PATH) == 1
    assert srv.requests[0].body == expected
    # (b) the shorter owner end refuses after the observation, sending
    # no POST (the recorder still shows exactly (a)'s one POST).
    # Calls: owner (0), entry sample (0.4 < 1.0), loop (0.8 < 1.0),
    # post-admission (1.2 >= 1.0).
    clock = _RealOffsetSteppingClock(step=0.4)
    observe, calls, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route))
    generator = _guarded_generator(
        config, observe=observe, capacity=capacity, clock=clock)
    result = generator.generate_guarded(request,
                                        operation_end=owner_end(1.0, clock))
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "deadline exhausted before dispatch"
    assert len(calls) == 1  # the observation was made inside the end
    assert srv.count(RESPONSES_PATH) == 1


def test_spent_owner_end_starts_zero_effects(server):
    # A spent end refuses BEFORE image resolution or any observation or
    # dispatch: zero resolver, observer and transport effects.
    request = make_visual_request(reserve=16)
    material = "data:image/png;base64,CCCC"
    resolver = _StaticImageResolver(material)
    srv = loopback_scenario(server)
    config = make_config(srv.url, caps=RouteCapabilities(vision=True))
    expected = expected_payload(request, config, materials=[material])
    capacity = count_units(expected) + SYNTHETIC_IMAGE_OVERHEAD_UNITS + 16
    observe, calls, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route),
        materials=(material,))
    generator = _guarded_generator(
        config, observe=observe, capacity=capacity,
        image_resolver=resolver)
    result = generator.generate_guarded(request, operation_end=owner_end(-1.0))
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == ("rendered budget refused: operation end "
                            "spent before start")
    assert resolver.calls == 0  # no image resolution
    assert calls == []  # no observation
    assert srv.count(RESPONSES_PATH) == 0  # no transport effect


def test_guarded_end_expiry_between_resolver_entries(server):
    # A bounded multi-image call whose FIRST resolver completes after
    # the owner end expires: the same end is checked at EACH resolver
    # entry, so the second resolver, any observation and any POST are
    # unreached. Calls (step 0.5): owner (0), entry sample (0.5 < 1.5),
    # resolver 1 check (1.0 < 1.5), resolver 1 work (1.5, expired),
    # resolver 2 check (2.0 >= 1.5) -> refused.
    request = GeneratorRequest(
        request_id="gwreq-vis2",
        purpose=GeneratorPurpose.VISUAL,
        items=[TextItem(text="describe the synthetic plates")],
        images=[ImageRef(image_id="vis-1", source_revision="rev-1"),
                ImageRef(image_id="vis-2", source_revision="rev-2")],
        model=ModelIdentity(name=MODEL,
                            declared_capabilities=frozenset(
                                {Capability.TEXT, Capability.VISION})),
        required_capabilities=frozenset(),
        max_output_tokens=16,
        deadline_seconds=30.0,
    )
    material1 = "data:image/png;base64,MM11"
    material2 = "data:image/png;base64,MM22"
    srv = loopback_scenario(server)
    config = make_config(srv.url, caps=RouteCapabilities(vision=True))
    expected = expected_payload(request, config,
                                materials=[material1, material2])
    capacity = count_units(expected) + 2 * SYNTHETIC_IMAGE_OVERHEAD_UNITS + 16
    clock = _RealOffsetSteppingClock(step=0.5)
    end = owner_end(1.5, clock)
    observe, calls, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route),
        materials=(material1, material2))
    resolver = _SteppingImageResolver([material1, material2], clock)
    generator = _guarded_generator(
        config, observe=observe, capacity=capacity,
        image_resolver=resolver, clock=clock)
    result = generator.generate_guarded(request, operation_end=end)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "deadline exhausted before dispatch"
    assert resolver.calls == 1  # the second resolver is unreached
    assert calls == []  # no observation
    assert srv.count(RESPONSES_PATH) == 0  # no POST


def test_malformed_owner_end_refuses_before_any_effect(server):
    # A malformed end (not an exact finite positive float) refuses with
    # the bounded diagnostic before image resolution or any observation
    # or dispatch.
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    capacity = count_units(expected_payload(request, config)) + 16
    for bad_end in ("soon", True, 30, float("inf"), float("nan"), -1.0, 0.0):
        observe, calls, _ = make_observe(
            capacity, gateway_backend_fingerprint(config.route))
        generator = _guarded_generator(
            config, observe=observe, capacity=capacity)
        result = generator.generate_guarded(request, operation_end=bad_end)
        assert result.outcome is CompletionOutcome.FAILED
        assert result.error == ("rendered budget refused: malformed "
                                "operation end")
        assert calls == []
        assert srv.count(RESPONSES_PATH) == 0


def test_guarded_entry_requires_guarded_route(server):
    # The guarded entry requires the guarded route: a generator without
    # a configured route refuses before any effect.
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    result = GatewayGenerator(config, api_key=SYNTHETIC_API_KEY).generate_guarded(
        request, operation_end=owner_end())
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "rendered budget route not configured"
    assert srv.count(RESPONSES_PATH) == 0


def test_stale_second_observation_refuses_across_identical_retries(server):
    # One definite pre-send connect failure, then the pinned stale
    # observation (the first render's) for the identical second render:
    # the render-attempt correlation refuses it. One transport-method
    # entry overall (the refused second attempt never re-enters the
    # transport) and zero recorder POSTs.
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url, max_retries=1)
    expected = expected_payload(request, config)
    capacity = count_units(expected) + 16
    wrapper = _PreSendFailOnceTransport(_real_transport(srv))
    observe, calls, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route), pin_first=True)
    generator = _guarded_generator(config, observe=observe, capacity=capacity,
                                   transport=wrapper)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == ("rendered budget refused: stale observation "
                            "render-attempt binding")
    assert result.attempts == 2
    assert wrapper.entries == [RESPONSES_PATH]  # one entry, no later ones
    assert len(calls) == 2
    assert calls[0][0] == calls[1][0] == expected  # identical renders
    assert calls[0][1] != calls[1][1]  # distinct correlation values
    assert srv.count(RESPONSES_PATH) == 0


def test_fresh_observation_follows_each_permitted_render(server):
    # One positively pre-send connect failure, then the retry re-renders
    # and admits a FRESH observation before the single real POST.
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url, max_retries=1)
    expected = expected_payload(request, config)
    capacity = count_units(expected) + 16
    wrapper = _PreSendFailOnceTransport(_real_transport(srv))
    observe, calls, _ = make_observe(
        capacity, gateway_backend_fingerprint(config.route))
    generator = _guarded_generator(config, observe=observe, capacity=capacity,
                                   transport=wrapper)
    result = guarded_call(generator, request)
    assert result.outcome is CompletionOutcome.TERMINAL
    assert result.attempts == 2
    assert wrapper.entries == [RESPONSES_PATH, RESPONSES_PATH]
    assert srv.count(RESPONSES_PATH) == 1  # exactly one real POST overall
    assert srv.requests[0].body == expected
    assert len(calls) == 2
    assert calls[0][0] == calls[1][0] == expected
    assert calls[0][1] != calls[1][1]  # each render admits a fresh observation


def test_unconfigured_route_preserves_existing_behavior(server):
    # No rendered-budget route: the gate is absent; the ordinary
    # unconfigured path keeps its existing byte-for-byte behavior (one
    # POST, identical payload, terminal).
    request = make_request(reserve=16)
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    expected = expected_payload(request, config)
    result = GatewayGenerator(config, api_key=SYNTHETIC_API_KEY).generate(
        request)
    assert result.outcome is CompletionOutcome.TERMINAL
    assert result.text == "witness answer"
    assert result.attempts == 1
    assert srv.count(RESPONSES_PATH) == 1
    assert srv.requests[0].body == expected


@pytest.mark.parametrize("case", ["missing", "malformed", "failed"])
def test_end_aware_observer_refusal_and_ordinary_wire(server, case):
    srv = loopback_scenario(server)
    config = make_config(srv.url)
    request = make_request()
    payload = expected_payload(request, config)
    end = owner_end(5.0)
    calls = []

    def observe(observed_request, body, attempt, dispatch_end):
        calls.append((observed_request, body, attempt, dispatch_end))
        if case == "failed":
            raise OSError("synthetic non-authoritative observer detail")
        return object() if case == "malformed" else None

    route = GatewayRenderedBudgetRoute(
        512, POLICY, SYNTHETIC_BUILD, GatewayRenderedBudgetObserverWithEnd(observe),
    )
    generator = GatewayGenerator(
        config, transport=_real_transport(srv), rendered_budget=route,
    )
    result = generator.generate_guarded(request, operation_end=end)
    assert result.outcome is CompletionOutcome.FAILED and result.attempts == 1
    assert result.error == {
        "missing": "rendered budget refused: rendered-payload observation missing",
        "malformed": "rendered budget refused: malformed observation",
        "failed": "rendered budget refused: observer failure",
    }[case]
    [(observed_request, body, attempt, dispatch_end)] = calls
    assert observed_request is request and body == payload
    assert type(attempt) is str and attempt and dispatch_end is end
    assert srv.requests == []

    ordinary = generator.generate(request)
    assert ordinary.outcome is CompletionOutcome.TERMINAL and ordinary.attempts == 1
    assert ordinary.usage.input_tokens == 5 and ordinary.usage.output_tokens == 1
    assert len(calls) == 1
    assert srv.count(RESPONSES_PATH) == 1 and srv.requests[0].body == payload
