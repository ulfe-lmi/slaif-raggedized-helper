"""Guarded completion observation with owned loopback and scoped return fixtures."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError, asdict
from threading import Event
from types import SimpleNamespace

import pytest
from test_gateway_rendered_budget_witness import (
    RESPONSES_PATH,
    _guarded_generator,
    completed_json,
    gateway_backend_fingerprint,
    guarded_call,
    make_config,
    make_observe,
    make_request,
    message_item,
    owner_end,
)
from test_private_evidence_generation import (
    DEADLINE,
    HISTORY,
    QUESTION,
    REQUEST_ID,
    RESERVE,
    _gateway,
    _setup,
    _SteppingClock,
    excerpt_world,  # noqa: F401
)

from slaif_raggedized_helper import private_evidence_generation as evidence
from slaif_raggedized_helper.config import RouteCapabilities
from slaif_raggedized_helper.model_clients.guarded_completion import _GuardedCompletionScope
from slaif_raggedized_helper.schema import (
    Capability,
    CompletionOutcome,
    GeneratorPurpose,
    GeneratorRequest,
    GeneratorResult,
)


def _generator(url, *, timeout=5.0, capacity=512, streaming=False):
    config = make_config(url, RouteCapabilities(streaming=streaming),
                         timeout_seconds=timeout, max_retries=2)
    observe, calls, _ = make_observe(capacity, gateway_backend_fingerprint(config.route))
    return _guarded_generator(config, observe=observe, capacity=capacity), calls


def _assert_unknown(scope, request_id):
    observation = scope.observation
    assert scope.request_id is request_id
    assert observation.request_id is request_id
    assert asdict(observation) == {"request_id": request_id,
                                   "outcome": CompletionOutcome.UNKNOWN_COMPLETION}
    return observation


@pytest.mark.parametrize("mode", ["response-loss", "delayed-headers"])
def test_guarded_loopback_records_single_unknown(server, mode):
    release_headers = Event()

    def scenario(handler, _record):
        if mode == "response-loss":
            handler._accept_then_close()
        elif release_headers.wait(5):
            try:
                handler._send_json(200, completed_json([message_item("m0", "late")]))
            except (BrokenPipeError, ConnectionResetError):
                pass

    srv = server(scenario)
    generator, calls = _generator(srv.url, timeout=0.4)
    request = make_request(request_id=REQUEST_ID)
    scope = _GuardedCompletionScope(REQUEST_ID)
    try:
        with scope.activate():
            result = guarded_call(generator, request)
    finally:
        release_headers.set()

    assert result.outcome is CompletionOutcome.UNKNOWN_COMPLETION
    assert result.request_id == request.request_id
    assert result.attempts == 1
    assert len(calls) == 1
    assert srv.paths == [RESPONSES_PATH]
    observation = _assert_unknown(scope, REQUEST_ID)
    with pytest.raises(FrozenInstanceError):
        observation.request_id = "other"


@pytest.mark.parametrize("boundary", ["guard", "end", "interruption"])
def test_observation_survives_evidence_release_boundary(
        excerpt_world, tmp_path, server, boundary):  # noqa: F811
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    owner, _, _, tail, full, pack = _setup(excerpt_world, root, tmp_path)
    srv = server(lambda handler, _record: handler._accept_then_close())
    clock = _SteppingClock()
    generator, calls, _, _, _ = _gateway(srv, QUESTION, HISTORY, tail, full, clock=clock)
    scope = _GuardedCompletionScope(REQUEST_ID)
    interruption = KeyboardInterrupt()
    stages = []

    def release_guard(stage, _pack):
        stages.append(stage)
        if stage == "after_completion":
            _assert_unknown(scope, REQUEST_ID)
            if boundary == "guard":
                return False
            if boundary == "end":
                clock.advance(60.0)
            if boundary == "interruption":
                raise interruption
        return True

    expected_error = KeyboardInterrupt if boundary == "interruption" else (
        evidence.EvidenceGenerationRefused)
    try:
        with pytest.raises(expected_error) as caught, scope.activate():
            evidence.generate_evidence_answer(
                question=QUESTION, history=HISTORY, pack=pack, request_id=REQUEST_ID,
                generator=generator, release_guard=release_guard,
                operation_end=owner_end(clock=clock), output_reserve=RESERVE,
                deadline_seconds=DEADLINE, clock=clock,
            )
    finally:
        owner.close()

    if boundary == "interruption":
        assert caught.value is interruption
    else:
        assert caught.value.reason == {"guard": "release", "end": "end"}[boundary]
    assert stages == ["before_exposure", "after_completion"]
    assert srv.paths == [RESPONSES_PATH]
    assert len(calls) == 1
    _assert_unknown(scope, REQUEST_ID)


@pytest.mark.parametrize(("wire", "outcome"), [
    ("refusal", CompletionOutcome.REFUSAL),
    ("malformed", CompletionOutcome.FAILED),
    ("incomplete", CompletionOutcome.INCOMPLETE),
    ("failed", CompletionOutcome.FAILED),
    ("completed", CompletionOutcome.TERMINAL),
])
def test_definite_loopback_results_leave_observation_empty(server, wire, outcome):
    def scenario(handler, _record):
        if wire == "malformed":
            handler._send_raw(200, b"{", "application/json")
        elif wire == "refusal":
            handler._send_json(200, completed_json([message_item("m0", "", "refusal")]))
        else:
            handler._send_json(200, completed_json([message_item("m0", "ok")], status=wire))

    srv = server(scenario)
    generator, _ = _generator(srv.url)
    scope = _GuardedCompletionScope(REQUEST_ID)
    with scope.activate():
        result = guarded_call(generator, make_request(request_id=REQUEST_ID))
    assert result.outcome is outcome
    assert result.request_id == REQUEST_ID
    assert srv.paths == [RESPONSES_PATH]
    assert scope.observation is None


def test_budget_refusal_uses_scope_before_any_post(server):
    srv = server(lambda handler, _record: handler._accept_then_close())
    generator, calls = _generator(srv.url, capacity=16)
    admitted_generator, _ = _generator(srv.url)
    scope = _GuardedCompletionScope(REQUEST_ID)
    request = make_request(request_id=REQUEST_ID)
    with scope.activate():
        result = guarded_call(generator, request)
        assert result.outcome is CompletionOutcome.FAILED
        assert "rendered budget" in result.error
        assert len(calls) == 1
        assert srv.paths == []
        assert guarded_call(admitted_generator, request).outcome is (
            CompletionOutcome.UNKNOWN_COMPLETION)
    assert srv.paths == [RESPONSES_PATH]
    assert scope.observation is None
    with pytest.raises(RuntimeError, match="already been used"), scope.activate():
        pytest.fail("a spent scope entered again")


def test_definite_preconnect_failure_leaves_observation_empty(closed_port):
    generator, calls = _generator(f"http://127.0.0.1:{closed_port}")
    scope = _GuardedCompletionScope(REQUEST_ID)
    with scope.activate():
        result = guarded_call(generator, make_request(request_id=REQUEST_ID))
    assert result.outcome is CompletionOutcome.FAILED
    assert result.attempts == len(calls) == 3
    assert scope.observation is None


class _StringSubclass(str):
    pass


class _RequestSubclass(GeneratorRequest):
    pass


class _ResultSubclass(GeneratorResult):
    pass


@pytest.mark.parametrize("request_id", [None, 42, "", "x" * 129, _StringSubclass("id")])
def test_scope_refuses_noncanonical_server_ids(request_id):
    with pytest.raises(ValueError, match="bounded server request ID"):
        _GuardedCompletionScope(request_id)


@pytest.mark.parametrize("request_id", ["x", "č" * 128])
def test_scope_accepts_existing_server_id_bounds(request_id):
    scope = _GuardedCompletionScope(request_id)
    with scope.activate():
        assert scope.request_id is request_id
    assert scope.observation is None
    with pytest.raises(RuntimeError, match="already been used"), scope.activate():
        pytest.fail("an exited scope entered again")


@pytest.fixture
def dispatch_return(monkeypatch):
    """The return fixture exercises the guarded call boundary without provider I/O."""
    generator, _ = _generator("http://127.0.0.1:1", streaming=True)
    result = GeneratorResult(request_id=REQUEST_ID, outcome=CompletionOutcome.UNKNOWN_COMPLETION,
                             error="synthetic bounded diagnostic", attempts=1)
    monkeypatch.setattr(generator, "_dispatch_bounded", lambda *args, **kwargs: result)
    return generator, result


@pytest.mark.parametrize("case", [
    "generic", "annotation", "streaming", "raw-purpose", "stand-in-request", "request-subclass",
    "request-id-subclass", "other-request", "other-result", "result-id-subclass", "raw-outcome",
    "missing-outcome", "stand-in-result", "result-subclass",
])
def test_ineligible_dispatch_returns_original_object(dispatch_return, monkeypatch, case):
    generator, result = dispatch_return
    request = make_request(request_id=REQUEST_ID)
    request_changes = {
        "annotation": {"purpose": GeneratorPurpose.ANNOTATION},
        "streaming": {"required_capabilities": frozenset({Capability.STREAMING})},
        "raw-purpose": {"purpose": "answer"},
        "request-id-subclass": {"request_id": _StringSubclass(REQUEST_ID)},
        "other-request": {"request_id": "other"},
    }
    result_changes = {
        "other-result": {"request_id": "other"},
        "result-id-subclass": {"request_id": _StringSubclass(REQUEST_ID)},
        "raw-outcome": {"outcome": "unknown_completion"},
    }
    if case in request_changes:
        request = request.model_copy(update=request_changes[case])
    elif case == "request-subclass":
        request = _RequestSubclass.model_validate(request.model_dump())
    elif case == "stand-in-request":
        request = SimpleNamespace(**dict(request))
    if case in result_changes:
        result = result.model_copy(update=result_changes[case])
    elif case == "missing-outcome":
        result = GeneratorResult.model_construct(request_id=REQUEST_ID)
    elif case == "result-subclass":
        result = _ResultSubclass.model_validate(result.model_dump())
    elif case == "stand-in-result":
        result = SimpleNamespace(**dict(result))
    monkeypatch.setattr(generator, "_dispatch_bounded", lambda *args, **kwargs: result)

    scope = _GuardedCompletionScope(REQUEST_ID)
    with scope.activate():
        returned = (generator.generate(request) if case == "generic"
                    else guarded_call(generator, request))
    assert returned is result
    assert scope.observation is None


def test_nested_scope_restores_outer_after_interruption(dispatch_return, monkeypatch):
    generator, result = dispatch_return
    interruption = KeyboardInterrupt()

    def interrupted_dispatch(*args, **kwargs):
        raise interruption

    request = make_request(request_id=REQUEST_ID)
    outer = _GuardedCompletionScope(REQUEST_ID)
    inner = _GuardedCompletionScope(REQUEST_ID)
    with outer.activate():
        with monkeypatch.context() as patch:
            patch.setattr(generator, "_dispatch_bounded", interrupted_dispatch)
            with pytest.raises(KeyboardInterrupt) as caught, inner.activate():
                guarded_call(generator, request)
        assert caught.value is interruption
        assert inner.observation is outer.observation is None
        assert guarded_call(generator, request) is result
    _assert_unknown(outer, REQUEST_ID)
    assert inner.observation is None


def test_nested_scopes_keep_observations_separate(dispatch_return):
    generator, result = dispatch_return
    request = make_request(request_id=REQUEST_ID)
    outer = _GuardedCompletionScope(REQUEST_ID)
    inner = _GuardedCompletionScope(REQUEST_ID)
    with outer.activate():
        with inner.activate():
            assert guarded_call(generator, request) is result
        inner_observation = _assert_unknown(inner, REQUEST_ID)
        assert outer.observation is None
        assert guarded_call(generator, request) is result
    assert _assert_unknown(outer, REQUEST_ID) is not inner_observation
    assert inner.observation is inner_observation


def test_exited_scope_cannot_observe_a_later_unscoped_request(dispatch_return):
    generator, result = dispatch_return
    scope = _GuardedCompletionScope(REQUEST_ID)
    with scope.activate():
        assert scope.observation is None
    assert guarded_call(generator, make_request(request_id=REQUEST_ID)) is result
    assert scope.observation is None


def test_scope_isolates_threads_and_keeps_first_observation(dispatch_return):
    generator, result = dispatch_return
    request = make_request(request_id=REQUEST_ID)
    main_scope = _GuardedCompletionScope(REQUEST_ID)

    def worker():
        assert guarded_call(generator, request) is result
        with pytest.raises(RuntimeError, match="already been used"), main_scope.activate():
            pytest.fail("an active scope entered on another thread")
        worker_scope = _GuardedCompletionScope(REQUEST_ID)
        with worker_scope.activate():
            assert guarded_call(generator, request) is result
        return _assert_unknown(worker_scope, REQUEST_ID)

    with main_scope.activate(), ThreadPoolExecutor(max_workers=1) as pool:
        worker_observation = pool.submit(worker).result(timeout=5)
        assert main_scope.observation is None
        assert guarded_call(generator, request) is result
        first_observation = _assert_unknown(main_scope, REQUEST_ID)
        assert first_observation is not worker_observation
        assert guarded_call(generator, request) is result
        assert main_scope.observation is first_observation
    assert main_scope.observation is first_observation
