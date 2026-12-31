"""One real retained observation from a synthetic Gateway result."""

import json
from dataclasses import replace
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import context_command_input
from slaif_raggedized_helper import private_page_preparation as preparation
from slaif_raggedized_helper.config import GeneratorConfig, RouteCapabilities, RouteConfig
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
    gateway_backend_fingerprint,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport, TransportTimeoutError
from slaif_raggedized_helper.private_page_attempt import claim_page
from slaif_raggedized_helper.private_page_observation_record import PageWork, page_work_key
from slaif_raggedized_helper.private_page_observation_store import read_observation
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.schema import (
    Capability,
    CompletionOutcome,
    ModelIdentity,
    UsageMetrics,
    fingerprint,
)
from test_private_page_observation_journey import (
    _BASE_URL,
    _LINES,
    _PROJECTOR,
    _provider_response,
    _verify_original,
    page,  # noqa: F401
)
from test_private_page_observation_reuse import _scope_fingerprint

_FIRST = "a" * 32
_LATER = "b" * 32
_USAGE = UsageMetrics(input_tokens=31, output_tokens=4)
_FAILURE = "^private page preparation refused$"


@pytest.fixture
def setup(page, tmp_path, monkeypatch):  # noqa: F811
    route = RouteConfig(
        base_url=_BASE_URL, model="synthetic-qwen", timeout_seconds=5,
        capabilities=RouteCapabilities(vision=True, json_mode=True),
    )
    config = GeneratorConfig(
        route=route, context_expected_tokens=256, output_reserve_tokens=64,
        deadline_seconds=5.0, max_retries=0,
    )
    transport = GatewayTransport(route.base_url, timeout_seconds=route.timeout_seconds)
    model = ModelIdentity(
        name=route.model, adapter="gateway-responses",
        declared_capabilities=frozenset({Capability.TEXT, Capability.VISION, Capability.JSON_MODE}),
    )
    scope, = catalog((page.record.revision,))
    work = PageWork(
        binding=page.record.binding, model=model,
        backend_fingerprint=gateway_backend_fingerprint(route),
        projector_fingerprint=_PROJECTOR, producer_fingerprint=fingerprint("synthetic-producer"),
        scope_fingerprint=_scope_fingerprint(scope),
    )
    attempt_root = tmp_path / "attempts"
    attempt_root.mkdir(mode=0o700)
    end = monotonic() + 15.0
    state = SimpleNamespace(denied=None, reply="success", posts=[], phases=[], publications=[])

    def authorize(candidate, phase, cutoff):
        assert candidate is work and monotonic() < cutoff <= end
        state.phases.append(phase)
        if phase != state.denied:
            _verify_original(page, cutoff)
            return True
        return False

    def observe(request, payload, render_attempt, cutoff):
        assert request.request_id in (_FIRST, _LATER)
        assert request.images == [work.binding.image_ref]
        assert monotonic() < cutoff <= end
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=work.backend_fingerprint, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-page-count", context_capacity=256,
            render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        assert owner is transport and path == RESPONSES_PATH and monotonic() < deadline <= end
        state.posts.append(body)
        if state.reply == "unknown":
            raise TransportTimeoutError("synthetic reply lost", dispatched=True)
        if state.reply == "withdraw":
            state.denied = "retain"
        text = '{"lines":[]}' if state.reply == "bad-output" else json.dumps(
            {"lines": _LINES, "unreadable": True}, ensure_ascii=False,
        )
        return 200, _provider_response(text, {"input_tokens": 31, "output_tokens": 4})

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    real_publish = preparation.publish_observation

    def publish(store, work, observation):
        state.publications.append(store)
        return real_publish(store, work, observation)

    monkeypatch.setattr(preparation, "publish_observation", publish)
    options = dict(
        work=work, png=page.record.png, attempt_root=str(attempt_root), derived_root=page.root,
        request_id=_FIRST, config=config, transport=transport,
        budget=GatewayRenderedBudgetRoute(
            256, "synthetic-page-count", "synthetic-template",
            GatewayRenderedBudgetObserverWithEnd(observe),
        ),
        authorize=authorize, end=end,
    )
    return state, options


def _refused(options):
    with pytest.raises(ValueError, match=_FAILURE) as caught:
        preparation.prepare_page(**options)
    assert caught.value.__cause__ is caught.value.__context__ is None


def _attempt(options):
    return claim_page(
        options["attempt_root"], page_work_key(options["work"]), _LATER, end=options["end"],
    )


def test_durable_page_reuse_keeps_original_request_and_usage(setup):
    state, options = setup
    first = preparation.prepare_page(**options)
    assert first == preparation.PreparedPage(
        "retained", page_work_key(options["work"]), _FIRST, first.manifest_id, _USAGE,
    )
    assert state.phases[0] == "retain" and "infer" in state.phases
    assert state.phases[-3:] == ["retain", "reopen", "reopen"]
    retained = read_observation(
        options["derived_root"], first.manifest_id, options["work"],
        authorize=lambda work, cutoff: options["authorize"](work, "reopen", cutoff),
        end=options["end"],
    )
    assert retained.transcription.lines == _LINES
    state.phases.clear()
    second = preparation.prepare_page(**(options | dict(request_id=_LATER)))
    assert second == replace(first, status="reused")
    assert state.phases == ["retain", "reopen", "reopen"]
    assert len(state.posts) == len(state.publications) == 1
    assert state.publications[0]._closed

    state.denied = "reopen"
    _refused(options | dict(request_id=_LATER))
    assert len(state.posts) == len(state.publications) == 1


def test_unresolved_claim_is_never_replayed(setup):
    state, options = setup
    claimed = claim_page(
        options["attempt_root"], page_work_key(options["work"]), _FIRST, end=options["end"],
    )
    assert claimed.created and claimed.outcome is None and claimed.manifest_id is None
    _refused(options | dict(request_id=_LATER))
    assert state.posts == state.publications == []


@pytest.mark.parametrize("reply", ["unknown", "bad-output", "withdraw"])
def test_accounted_result_without_manifest_remains_unresolved(setup, reply):
    state, options = setup
    state.reply = reply
    _refused(options)
    attempt = _attempt(options)
    expected = (
        CompletionOutcome.UNKNOWN_COMPLETION if reply == "unknown" else CompletionOutcome.TERMINAL
    )
    assert not attempt.created and attempt.request_id == _FIRST
    assert attempt.outcome is expected and attempt.manifest_id is None
    if reply != "unknown":
        assert attempt.usage == _USAGE
    state.denied = None
    state.reply = "success"
    _refused(options | dict(request_id=_LATER))
    assert len(state.posts) == 1 and state.publications == []


@pytest.mark.parametrize("case", ["backend", "png", "roots", "request", "cutoff", "denied"])
def test_invalid_preparation_does_not_claim(setup, monkeypatch, case):
    state, options = setup
    if case == "backend":
        options["work"] = replace(options["work"], backend_fingerprint="sha256:" + "0" * 64)
    elif case == "png":
        options["png"] += b"x"
    elif case == "roots":
        options["derived_root"] = options["attempt_root"]
    elif case == "request":
        options["request_id"] = "machine-generated-invalid-id"
    elif case == "cutoff":
        options["end"] = monotonic() - 1.0
    else:
        state.denied = "retain"

    def unexpected_claim(*args, **kwargs):
        pytest.fail("invalid preparation reached the attempt claim")

    monkeypatch.setattr(preparation, "claim_page", unexpected_claim)
    _refused(options)
    assert state.posts == state.publications == []


@pytest.mark.parametrize("field", ["request_id", "usage", "manifest_id"])
def test_reuse_refuses_incorrect_retained_association(setup, monkeypatch, field):
    state, options = setup
    preparation.prepare_page(**options)
    attempt = _attempt(options)
    wrong = {"request_id": _LATER, "usage": None, "manifest_id": "0" * 64}[field]
    monkeypatch.setattr(
        preparation, "claim_page", lambda *_args, **_kwargs: replace(attempt, **{field: wrong}),
    )
    _refused(options | dict(request_id=_LATER))
    assert len(state.posts) == len(state.publications) == 1


@pytest.mark.parametrize("failure", ["publication", "close", "late", "interrupt"])
def test_publication_failure_never_attaches_manifest(setup, monkeypatch, failure):
    state, options = setup
    primary = KeyboardInterrupt("synthetic publication interruption")
    real_publish, real_close = Store.publish, Store.close

    with monkeypatch.context() as fault:
        def publish(store, *args):
            if failure == "interrupt":
                raise primary
            if failure == "publication":
                raise OSError("synthetic publication refusal")
            manifest = real_publish(store, *args)
            if failure == "late":
                fault.setattr(
                    context_command_input, "time",
                    SimpleNamespace(monotonic=lambda: options["end"]),
                )
            return manifest

        def close(store):
            real_close(store)
            if failure in ("close", "interrupt"):
                raise OSError("synthetic close refusal")

        fault.setattr(Store, "publish", publish)
        fault.setattr(Store, "close", close)
        if failure == "interrupt":
            with pytest.raises(KeyboardInterrupt) as caught:
                preparation.prepare_page(**options)
            assert caught.value is primary
        else:
            _refused(options)

    attempt = _attempt(options)
    assert attempt.outcome is CompletionOutcome.TERMINAL
    assert attempt.usage == _USAGE and attempt.manifest_id is None
    _refused(options | dict(request_id=_LATER))
    assert len(state.posts) == len(state.publications) == 1 and state.publications[0]._closed
