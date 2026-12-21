"""Witness: rendered-budget admission gate on the direct native route.

PAR-010-DIRECT-RENDERED-BUDGET-A (A10.2 software gate; deterministic
software behavior only; zero inference, zero live model/build).

Exact paths:
- adapter:   src/slaif_raggedized_helper/model_clients/direct.py
- fixture:   tests/integration/test_direct_rendered_budget_witness.py
- loopback:  tests/integration/conftest.py (owned 127.0.0.1 RecordingServer)

The witness uses the REAL DirectNativeGenerator normal entry (generate())
against a private owned loopback renderer (deterministic synthetic
template application, no local template rendering in the adapter) and a
private completion recorder. The deterministic synthetic observation
counts rendered input under the declared synthetic tokenizer policy
``synthetic-unit-4b-v1`` (one token unit per 4 UTF-8 bytes, rounded up);
the stated context capacity is a small declared fixture parameter. The
observation binds the exact UTF-8 prompt bytes, the nominal request, the
complete route identity (the existing actual direct backend fingerprint),
the qualified template/build, the stated tokenizer policy, the stated
context capacity and the adapter-generated call-local render-attempt
correlation value.

Coverage:
- exact-fit equality: rendered input + output reserve (the exact
  completion request value, n_predict) equals the stated small context
  capacity; exactly one owned /completion carries the admitted prompt
  byte-for-byte and the explicit reserve; the /apply-template wire stays
  the exact messages contract; one fresh observation per render;
- refusals, each with zero /completion calls and a safe bounded
  diagnostic: one synthetic token unit over the stated capacity, missing
  rendered-prompt observation, stale prompt/request/template-build
  bindings, incompatible tokenizer policy/capacity, a same-model
  observation from another destination (complete route identity mismatch)
  and a stale second observation across an identical retry (render-attempt
  correlation);
- a fresh observation follows any permitted new render (one positively
  pre-dispatch connect failure, then the retry re-renders and admits a
  fresh observation before the single completion);
- a mock /apply-template response containing an isolated surrogate is
  refused as an unencodable render BEFORE the observer and any
  /completion dispatch (no escaping UnicodeEncodeError);
- missing or malformed observer values (a non-observation stand-in, a
  record with broken field values, a nominal record with absent fields)
  refuse with the bounded safe typed diagnostic;
- an ordinary observer failure (a synthetic counting source raising
  OSError) returns a stable content-free FAILED before any /completion
  dispatch, with non-ordinary interruptions preserved;
- the one total deadline still covers template, observation and
  completion: expiry after the observation refuses the /completion
  dispatch;
- the ordinary unconfigured route keeps its existing API behavior, and
  the visual/JSON-mode controls keep their current pre-dispatch refusal
  even on a configured route.

Qualification limit (explicit): these observations qualify the admission
MECHANICS only — binding verification, the single total check, the
reserve, refusal semantics, deadline coverage and byte-for-byte prompt
carry-through. The installed model tokenizer and installed profile
capacity, gateway budgeting, visual overhead and cold/warm prefix reuse
require separate evidence and authority.
"""

from __future__ import annotations

import json
import time as _real_time

from slaif_raggedized_helper.config import (
    DirectCapabilities,
    DirectDestination,
    DirectGenerationConfig,
    DirectTemplateQualification,
)
from slaif_raggedized_helper.model_clients.direct import (
    APPLY_TEMPLATE_PATH,
    COMPLETION_PATH,
    DirectNativeGenerator,
    RenderedBudgetObservation,
    RenderedBudgetRoute,
    direct_backend_fingerprint,
)
from slaif_raggedized_helper.model_clients.transport import TransportConnectError
from slaif_raggedized_helper.schema import (
    Capability,
    CompletionOutcome,
    GeneratorPurpose,
    GeneratorRequest,
    ImageRef,
    ModelIdentity,
    TextItem,
)

# Unique synthetic identities for this witness (never real
# credentials/data/model identities).
POLICY = "synthetic-unit-4b-v1"
MODEL = "synthetic-qwen-native-wbudget"
BUILD_ID = "synthetic-build-wbudget"


def count_units(prompt: str) -> int:
    """Declared synthetic tokenizer policy: 1 unit per 4 UTF-8 bytes."""
    return (len(prompt.encode("utf-8")) + 3) // 4


def render(messages: list[dict]) -> str:
    """Private deterministic synthetic server-side template rendering."""
    parts = []
    for message in messages:
        role = message.get("role")
        text = message.get("content")
        if not isinstance(role, str) or not isinstance(text, str):
            raise ValueError("cannot render non-string message")
        parts.append("<|" + role + "|>" + text)
    return "WBUDGET-TPL::" + chr(1).join(parts)


def expected_messages(instructions: str | None, texts: list[str]) -> list[dict]:
    """The exact /apply-template messages contract for the fixture."""
    messages = []
    if instructions:
        messages.append({"role": "system", "content": instructions})
    messages.extend({"role": "user", "content": t} for t in texts)
    return messages


def make_observation(
    rendered_prompt: str,
    *,
    request_id: str,
    backend_fingerprint: str,
    build_id: str = BUILD_ID,
    policy: str = POLICY,
    capacity: int,
    render_attempt: str,
) -> RenderedBudgetObservation:
    return RenderedBudgetObservation(
        prompt_bytes=rendered_prompt.encode("utf-8"),
        prompt_tokens=count_units(rendered_prompt),
        request_id=request_id,
        backend_fingerprint=backend_fingerprint,
        template_build_id=build_id,
        tokenizer_policy=policy,
        context_capacity=capacity,
        render_attempt=render_attempt,
    )


def broken_observation(rendered_prompt: str, *, request_id: str,
                       backend_fingerprint: str, capacity: int) -> object:
    """A record that slipped around the dataclass validation (broken
    field values); the admission boundary must still refuse it."""
    broken = object.__new__(RenderedBudgetObservation)
    object.__setattr__(broken, "prompt_bytes", b"")
    object.__setattr__(broken, "prompt_tokens", -5)
    object.__setattr__(broken, "request_id", request_id)
    object.__setattr__(broken, "backend_fingerprint", backend_fingerprint)
    object.__setattr__(broken, "template_build_id", BUILD_ID)
    object.__setattr__(broken, "tokenizer_policy", POLICY)
    object.__setattr__(broken, "context_capacity", capacity)
    object.__setattr__(broken, "render_attempt", "stale-attempt")
    return broken


def make_observe(
    capacity: int,
    fingerprint: str,
    *,
    stale_prompt: str | None = None,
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
):
    """Deterministic synthetic observation authority for the fixture.

    ``pin_first`` returns a fresh observation for the first render and
    the SAME old observation for every later render (the stale-observation
    case across an identical retry).
    """
    calls: list[tuple[str, str]] = []
    pinned: dict = {}

    def observe(request: GeneratorRequest, rendered_prompt: str,
                render_attempt: str) -> RenderedBudgetObservation | None:
        calls.append((rendered_prompt, render_attempt))
        if observer_error:
            raise OSError("synthetic counting source failure")
        if absent_fields:
            return object.__new__(RenderedBudgetObservation)
        if pin_first and "obs" not in pinned:
            pinned["obs"] = make_observation(
                rendered_prompt,
                request_id=request.request_id,
                backend_fingerprint=fingerprint,
                capacity=capacity,
                render_attempt=render_attempt,
            )
            return pinned["obs"]
        if pin_first:
            return pinned["obs"]  # stale: the first render's observation
        if missing:
            return None
        if return_stand_in:
            return {"prompt_bytes": rendered_prompt.encode("utf-8")}
        if broken_fields:
            return broken_observation(
                rendered_prompt,
                request_id=request.request_id,
                backend_fingerprint=fingerprint,
                capacity=capacity,
            )
        prompt = stale_prompt if stale_prompt is not None else rendered_prompt
        return make_observation(
            prompt,
            request_id=(stale_request_id if stale_request_id is not None
                        else request.request_id),
            backend_fingerprint=(stale_fingerprint
                                 if stale_fingerprint is not None
                                 else fingerprint),
            build_id=stale_build_id if stale_build_id is not None else BUILD_ID,
            policy=stale_policy if stale_policy is not None else POLICY,
            capacity=stale_capacity if stale_capacity is not None else capacity,
            render_attempt=render_attempt,
        )

    return observe, calls


def make_config(base_url: str, *, max_output_tokens: int = 64,
                deadline_seconds: float = 30.0,
                max_retries: int = 0) -> DirectGenerationConfig:
    return DirectGenerationConfig(
        mode="offline_diagnostic",
        destination=DirectDestination(base_url=base_url),
        trusted_policy="private_trusted",
        capabilities=DirectCapabilities(),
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


def make_request(*, texts: tuple[str, ...] = ("budget reference one",
                                              "budget reference two"),
                 instructions: str | None = "trusted annotation instructions",
                 request_id: str = "wreq-1",
                 reserve: int = 16,
                 deadline: float = 30.0,
                 **kwargs) -> GeneratorRequest:
    return GeneratorRequest(
        request_id=request_id,
        purpose=GeneratorPurpose.ANNOTATION,
        items=[TextItem(text=t) for t in texts],
        model=ModelIdentity(name=MODEL,
                            declared_capabilities=frozenset({Capability.TEXT})),
        required_capabilities=frozenset(),
        max_output_tokens=reserve,
        deadline_seconds=deadline,
        instructions=instructions,
        **kwargs,
    )


def completion_doc(prompt: str) -> dict:
    """Pinned native non-OAI final /completion response shape (TERMINAL)."""
    return {
        "index": 0,
        "content": "witness annotation [3, 11]",
        "tokens": [],
        "id_slot": 0,
        "stop": True,
        "model": MODEL,
        "tokens_predicted": 2,
        "tokens_evaluated": 10,
        "generation_settings": {"n_predict": 16},
        "prompt": prompt,
        "has_new_line": False,
        "truncated": False,
        "stop_type": "eos",
        "stopping_word": "",
        "tokens_cached": 0,
        "timings": {
            "cache_n": 0,
            "prompt_n": 10,
            "prompt_ms": 12.5,
            "predicted_n": 2,
            "predicted_ms": 8.0,
        },
    }


def loopback_scenario(server, template_body: dict | None = None):
    """Private owned loopback renderer + completion recorder.

    ``template_body`` serves a fixed /apply-template response instead of
    the deterministic render (the unencodable-render fault-injection).
    """
    state = {"completions": []}

    def scenario(h, r):
        if r.path == APPLY_TEMPLATE_PATH:
            if template_body is None:
                doc = json.loads(r.body)
                prompt = render(doc.get("messages") or [])
                h._send_json(200, {"prompt": prompt})
            else:
                h._send_json(200, template_body)
        elif r.path == COMPLETION_PATH:
            body = json.loads(r.body)
            state["completions"].append(body)
            h._send_json(200, completion_doc(body.get("prompt") or ""))
        else:
            h._send_json(404, {"error": {"message": "no such path"}})

    srv = server(scenario)
    return srv, state


def test_exact_fit_admits_one_completion_with_identical_prompt_and_reserve(server):
    request = make_request(reserve=16)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    units = count_units(expected_prompt)
    capacity = units + 16  # exact-fit equality: input + reserve == capacity
    srv, state = loopback_scenario(server)
    config = make_config(srv.url)
    observe, calls = make_observe(capacity, direct_backend_fingerprint(config))
    generator = DirectNativeGenerator(
        config, rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    result = generator.generate(request)
    assert result.outcome is CompletionOutcome.TERMINAL
    assert result.text == "witness annotation [3, 11]"
    assert result.attempts == 1
    assert srv.count(APPLY_TEMPLATE_PATH) == 1
    assert srv.count(COMPLETION_PATH) == 1
    assert [c[0] for c in calls] == [expected_prompt]  # one fresh observation
    assert len(calls[0][1]) == 32  # the call-local render-attempt value
    # The /apply-template wire stays the exact messages contract.
    assert json.loads(srv.requests[0].body) == {
        "messages": expected_messages(
            request.instructions, [item.text for item in request.items])}
    # The normal completion payload carries the admitted prompt
    # byte-for-byte and the reserve equal to the exact request value.
    comp = state["completions"][0]
    assert comp["prompt"] == expected_prompt
    assert json.loads(srv.requests[1].body)["prompt"].encode("utf-8") == (
        expected_prompt.encode("utf-8"))
    assert comp["n_predict"] == 16
    assert comp["stream"] is False
    assert set(comp) == {"prompt", "n_predict", "stream"}


def test_one_token_overflow_refuses_with_zero_completions(server):
    request = make_request(reserve=16)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    units = count_units(expected_prompt)
    # total = capacity + 1: exactly one synthetic token unit over budget.
    capacity = units + 16 - 1
    srv, _ = loopback_scenario(server)
    config = make_config(srv.url)
    observe, calls = make_observe(capacity, direct_backend_fingerprint(config))
    generator = DirectNativeGenerator(
        config, rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    result = generator.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == (
        "rendered budget refused: rendered input plus output reserve "
        "exceeds the stated context capacity")
    assert result.attempts == 1
    assert len(calls) == 1  # the observation was made, then the total refused
    assert srv.count(APPLY_TEMPLATE_PATH) == 1
    assert srv.count(COMPLETION_PATH) == 0


def test_missing_observation_refuses_with_zero_completions(server):
    request = make_request(reserve=16)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    capacity = count_units(expected_prompt) + 16
    srv, _ = loopback_scenario(server)
    config = make_config(srv.url)
    observe, calls = make_observe(capacity, direct_backend_fingerprint(config),
                                  missing=True)
    generator = DirectNativeGenerator(
        config, rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    result = generator.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == ("rendered budget refused: rendered-prompt "
                            "observation missing")
    assert srv.count(APPLY_TEMPLATE_PATH) == 1
    assert srv.count(COMPLETION_PATH) == 0
    assert len(calls) == 1


def test_stale_prompt_binding_refuses_with_zero_completions(server):
    request = make_request(reserve=16)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    capacity = count_units(expected_prompt) + 16
    stale = render(expected_messages(request.instructions, ["stale reference"]))
    srv, _ = loopback_scenario(server)
    config = make_config(srv.url)
    observe, _ = make_observe(capacity, direct_backend_fingerprint(config),
                              stale_prompt=stale)
    generator = DirectNativeGenerator(
        config, rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    result = generator.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == (
        "rendered budget refused: observation prompt bytes do not match "
        "the rendered prompt (stale prompt binding)")
    assert srv.count(COMPLETION_PATH) == 0


def test_stale_request_binding_refuses_with_zero_completions(server):
    request = make_request(reserve=16)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    capacity = count_units(expected_prompt) + 16
    srv, _ = loopback_scenario(server)
    config = make_config(srv.url)
    observe, _ = make_observe(capacity, direct_backend_fingerprint(config),
                              stale_request_id="wreq-other")
    generator = DirectNativeGenerator(
        config, rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    result = generator.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == ("rendered budget refused: stale observation "
                            "request binding")
    assert srv.count(COMPLETION_PATH) == 0


def test_same_model_observation_from_another_destination_refuses(server):
    # Complete route identity: same model and every other field, but the
    # observation is bound to the actual backend fingerprint of ANOTHER
    # configured destination -> refusal before any /completion dispatch.
    request = make_request(reserve=16)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    capacity = count_units(expected_prompt) + 16
    srv, _ = loopback_scenario(server)
    config = make_config(srv.url)
    other_config = make_config("http://127.0.0.1:1")
    assert other_config.model == config.model  # same model, other route
    observe, _ = make_observe(
        capacity, direct_backend_fingerprint(config),
        stale_fingerprint=direct_backend_fingerprint(other_config))
    generator = DirectNativeGenerator(
        config, rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    result = generator.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == ("rendered budget refused: stale observation "
                            "route identity binding")
    assert srv.count(APPLY_TEMPLATE_PATH) == 1
    assert srv.count(COMPLETION_PATH) == 0


def test_stale_template_build_binding_refuses_with_zero_completions(server):
    request = make_request(reserve=16)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    capacity = count_units(expected_prompt) + 16
    srv, _ = loopback_scenario(server)
    config = make_config(srv.url)
    observe, _ = make_observe(capacity, direct_backend_fingerprint(config),
                              stale_build_id="synthetic-build-stale")
    generator = DirectNativeGenerator(
        config, rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    result = generator.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == ("rendered budget refused: stale observation "
                            "template/build binding")
    assert srv.count(COMPLETION_PATH) == 0


def test_incompatible_tokenizer_policy_refuses_with_zero_completions(server):
    request = make_request(reserve=16)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    capacity = count_units(expected_prompt) + 16
    srv, _ = loopback_scenario(server)
    config = make_config(srv.url)
    observe, _ = make_observe(capacity, direct_backend_fingerprint(config),
                              stale_policy="synthetic-unit-8b-v9")
    generator = DirectNativeGenerator(
        config, rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    result = generator.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == (
        "rendered budget refused: observation tokenizer policy is "
        "incompatible with the stated route policy")
    assert srv.count(COMPLETION_PATH) == 0


def test_incompatible_capacity_refuses_with_zero_completions(server):
    request = make_request(reserve=16)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    capacity = count_units(expected_prompt) + 16
    srv, _ = loopback_scenario(server)
    config = make_config(srv.url)
    observe, _ = make_observe(capacity, direct_backend_fingerprint(config),
                              stale_capacity=capacity + 1)
    generator = DirectNativeGenerator(
        config, rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    result = generator.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == (
        "rendered budget refused: observation context capacity differs "
        "from the stated route capacity")
    assert srv.count(COMPLETION_PATH) == 0


class _FreshObserveRetryTransport:
    """Private renderer + completion recorder over an injected transport:
    one positively pre-dispatch connect failure on the first /completion,
    then success (the retry re-renders and must admit a fresh
    observation)."""

    def __init__(self) -> None:
        self.paths: list[str] = []
        self.completions: list[dict] = []
        self._completion_attempts = 0

    def post_json(self, path, body, *, deadline=None):
        self.paths.append(path)
        if path == APPLY_TEMPLATE_PATH:
            doc = json.loads(body)
            return 200, json.dumps({"prompt": render(doc["messages"])}).encode("utf-8")
        self._completion_attempts += 1
        if self._completion_attempts == 1:
            raise TransportConnectError("fake pre-dispatch connect failure")
        comp = json.loads(body)
        self.completions.append(comp)
        return 200, json.dumps(completion_doc(comp.get("prompt") or "")).encode("utf-8")


def test_fresh_observation_follows_each_permitted_render(server):
    request = make_request(reserve=16)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    capacity = count_units(expected_prompt) + 16
    fake = _FreshObserveRetryTransport()
    config = make_config("http://127.0.0.1:9", max_retries=1)
    observe, calls = make_observe(capacity, direct_backend_fingerprint(config))
    generator = DirectNativeGenerator(
        config, transport=fake,
        rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    result = generator.generate(request)
    assert result.outcome is CompletionOutcome.TERMINAL
    assert result.attempts == 2
    assert fake.paths.count(APPLY_TEMPLATE_PATH) == 2  # the retry re-renders
    assert len(calls) == 2
    assert [c[0] for c in calls] == [expected_prompt, expected_prompt]
    # Each render attempt carries its own call-local correlation value;
    # each admitted observation is fresh for its exact render attempt.
    assert calls[0][1] != calls[1][1]
    assert len(fake.completions) == 1  # exactly one completion overall
    assert fake.completions[0]["prompt"] == expected_prompt
    assert fake.completions[0]["n_predict"] == 16


def test_stale_second_observation_refuses_across_identical_retries(server):
    # The same old observation returned for BOTH identical renders after
    # a definite pre-dispatch failure must NOT admit the second render:
    # the render-attempt correlation refuses it, with zero completions.
    request = make_request(reserve=16)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    capacity = count_units(expected_prompt) + 16
    fake = _FreshObserveRetryTransport()
    config = make_config("http://127.0.0.1:9", max_retries=1)
    observe, calls = make_observe(capacity, direct_backend_fingerprint(config),
                                  pin_first=True)
    generator = DirectNativeGenerator(
        config, transport=fake,
        rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    result = generator.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == ("rendered budget refused: stale observation "
                            "render-attempt binding")
    assert result.attempts == 2
    assert fake.paths.count(APPLY_TEMPLATE_PATH) == 2  # two identical renders
    assert fake.completions == []  # zero actual completions
    assert len(calls) == 2
    assert calls[0][0] == calls[1][0] == expected_prompt  # identical renders
    assert calls[0][1] != calls[1][1]  # distinct correlation values


def test_unencodable_render_refused_before_observer_and_completion(server):
    # A mock /apply-template response with an isolated surrogate: the
    # guarded branch refuses the unencodable render BEFORE the observer
    # and any /completion dispatch; no UnicodeEncodeError escapes.
    request = make_request(reserve=16)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    capacity = count_units(expected_prompt) + 16
    srv, _ = loopback_scenario(
        server, template_body={"prompt": chr(0xD800)})
    config = make_config(srv.url)
    observe, calls = make_observe(capacity, direct_backend_fingerprint(config))
    generator = DirectNativeGenerator(
        config, rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    result = generator.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == ("rendered budget refused: rendered prompt is "
                            "not encodable UTF-8")
    assert calls == []  # the observer was never called
    assert srv.count(APPLY_TEMPLATE_PATH) == 1
    assert srv.count(COMPLETION_PATH) == 0


def test_malformed_observer_values_refuse_with_zero_completions(server):
    request = make_request(reserve=16)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    capacity = count_units(expected_prompt) + 16
    srv, _ = loopback_scenario(server)
    config = make_config(srv.url)
    # (a) a non-observation stand-in from the observer;
    observe, _ = make_observe(capacity, direct_backend_fingerprint(config),
                              return_stand_in=True)
    generator = DirectNativeGenerator(
        config, rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    result = generator.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "rendered budget refused: malformed observation"
    assert srv.count(COMPLETION_PATH) == 0
    # (b) a record with broken field values that slipped around the
    # dataclass validation.
    observe, _ = make_observe(capacity, direct_backend_fingerprint(config),
                              broken_fields=True)
    generator = DirectNativeGenerator(
        config, rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    result = generator.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "rendered budget refused: malformed observation"
    assert srv.count(COMPLETION_PATH) == 0


def test_nominal_observation_with_absent_fields_refuses_typed(server):
    # A nominal observation object with absent fields: the admission
    # boundary refuses it with the bounded safe diagnostic (one render,
    # zero completions) instead of an escaping AttributeError.
    request = make_request(reserve=16)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    capacity = count_units(expected_prompt) + 16
    srv, _ = loopback_scenario(server)
    config = make_config(srv.url)
    observe, calls = make_observe(capacity, direct_backend_fingerprint(config),
                                  absent_fields=True)
    generator = DirectNativeGenerator(
        config, rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    result = generator.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "rendered budget refused: malformed observation"
    assert len(calls) == 1
    assert srv.count(APPLY_TEMPLATE_PATH) == 1
    assert srv.count(COMPLETION_PATH) == 0


def test_ordinary_observer_failure_refuses_before_completion(server):
    # A synthetic counting source raising OSError inside the observer:
    # generate() returns the stable content-free FAILED before any
    # /completion dispatch (one render, zero completions); no OSError
    # escapes the typed result.
    request = make_request(reserve=16)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    capacity = count_units(expected_prompt) + 16
    srv, _ = loopback_scenario(server)
    config = make_config(srv.url)
    observe, calls = make_observe(capacity, direct_backend_fingerprint(config),
                                  observer_error=True)
    generator = DirectNativeGenerator(
        config, rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    result = generator.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "rendered budget refused: observer failure"
    assert "synthetic counting source" not in (result.error or "")
    assert len(calls) == 1
    assert srv.count(APPLY_TEMPLATE_PATH) == 1
    assert srv.count(COMPLETION_PATH) == 0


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


def test_expired_deadline_covers_the_observation_step(server):
    # Clock calls: deadline base, loop check (0.4 < 1.0), post-template
    # check (0.8 < 1.0), post-observation check (1.2 >= 1.0): the one
    # total deadline refuses the /completion dispatch after the
    # observation, with zero completions.
    request = make_request(reserve=16, deadline=1.0)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    capacity = count_units(expected_prompt) + 16
    srv, _ = loopback_scenario(server)
    config = make_config(srv.url, deadline_seconds=1.0)
    observe, calls = make_observe(capacity, direct_backend_fingerprint(config))
    generator = DirectNativeGenerator(
        config, clock=_RealOffsetSteppingClock(step=0.4),
        rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    result = generator.generate(request)
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == "deadline exhausted before dispatch"
    assert len(calls) == 1  # the observation was made inside the budget
    assert srv.count(APPLY_TEMPLATE_PATH) == 1
    assert srv.count(COMPLETION_PATH) == 0


def test_unconfigured_route_preserves_existing_behavior(server):
    # No rendered-budget route: the gate is absent; the ordinary
    # unconfigured path keeps its existing API behavior (one render, one
    # completion, terminal) with the same prompt carry-through.
    request = make_request(reserve=16)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    srv, state = loopback_scenario(server)
    config = make_config(srv.url)
    result = DirectNativeGenerator(config).generate(request)
    assert result.outcome is CompletionOutcome.TERMINAL
    assert result.text == "witness annotation [3, 11]"
    assert srv.count(APPLY_TEMPLATE_PATH) == 1
    assert srv.count(COMPLETION_PATH) == 1
    assert state["completions"][0]["prompt"] == expected_prompt
    assert state["completions"][0]["n_predict"] == 16


def test_visual_and_json_controls_keep_current_behavior_on_configured_route(server):
    request = make_request(reserve=16)
    expected_prompt = render(expected_messages(
        request.instructions, [item.text for item in request.items]))
    capacity = count_units(expected_prompt) + 16
    srv, _ = loopback_scenario(server)
    config = make_config(srv.url)
    observe, calls = make_observe(capacity, direct_backend_fingerprint(config))
    generator = DirectNativeGenerator(
        config, rendered_budget=RenderedBudgetRoute(
            context_capacity=capacity, tokenizer_policy=POLICY, observe=observe))
    # Visual input: the current pre-dispatch refusal is unchanged, before
    # any render or observation (zero network).
    result = generator.generate(
        make_request(images=[ImageRef(image_id="i1", source_revision="rev1")]))
    assert result.outcome is CompletionOutcome.FAILED
    assert "visual/image" in (result.error or "")
    # JSON shape on an untested build: default deny, still before any
    # render or observation.
    result = generator.generate(make_request(response_format="json_object"))
    assert result.outcome is CompletionOutcome.FAILED
    assert "JSON control refused" in (result.error or "")
    assert srv.paths == []
    assert calls == []
    assert srv.count(COMPLETION_PATH) == 0
