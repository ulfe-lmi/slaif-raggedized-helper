"""Per-attempt dispatch checks through the Gateway adapter with synthetic transport."""

import json
from contextlib import contextmanager
from types import SimpleNamespace

import pytest
from test_gateway_rendered_budget_witness import (
    _guarded_generator,
    completed_json,
    make_config,
    make_observation,
    make_request,
    message_item,
)

from slaif_raggedized_helper.config import RouteCapabilities
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayRenderedBudgetObserverWithEnd,
    gateway_backend_fingerprint,
)
from slaif_raggedized_helper.model_clients.guarded_completion import _GuardedCompletionScope
from slaif_raggedized_helper.model_clients.transport import (
    SSEStream,
    TransportConnectError,
    TransportError,
    TransportTimeoutError,
)
from slaif_raggedized_helper.schema import Capability, CompletionOutcome

_SYNTHETIC_REPLY = "synthetic completion"
_REFUSAL = "dispatch check refused"


def _assert_refusal(result, *, attempts=1):
    assert result.outcome is CompletionOutcome.FAILED
    assert result.error == _REFUSAL
    assert result.attempts == attempts


class _Clock:
    def __init__(self):
        self.now = 100.0
        self.samples = 0

    def __call__(self):
        self.samples += 1
        return self.now


class _SyntheticTransport:
    def __init__(self, events):
        self.events = events
        self.entries = []
        self.before_delivery = None
        self.after_delivery = None
        self.deliveries = []
        self.response = completed_json([message_item("m0", _SYNTHETIC_REPLY)])

    def _record(self, method, path, body, deadline):
        self.events.append(method)
        entry = (path, body, deadline)
        self.entries.append(entry)
        if self.before_delivery is not None:
            self.before_delivery()
        self.deliveries.append(entry)
        if self.after_delivery is not None:
            raise self.after_delivery

    def post_json(self, path, body, *, deadline):
        self._record("post_json", path, body, deadline)
        return 200, json.dumps(self.response).encode()

    @contextmanager
    def open_stream(self, path, body, *, deadline):
        self._record("open_stream", path, body, deadline)
        data = json.dumps({"type": "response.completed", "response": self.response})
        chunk = f"event: response.completed\ndata: {data}\n\n".encode()
        frames = SSEStream(iter([chunk]), max_event_bytes=4096, max_stream_bytes=4096)
        yield SimpleNamespace(frames=lambda: frames)


@pytest.fixture(params=[False, True], ids=["json", "stream"])
def adapter(request):
    streaming = request.param
    clock = _Clock()
    events = []
    transport = _SyntheticTransport(events)
    config = make_config("http://127.0.0.1:1", RouteCapabilities(streaming=streaming))
    backend = gateway_backend_fingerprint(config.route)
    counts = []
    control = SimpleNamespace(oversize_at=None, count_end=None)
    capacity = 512

    def observe(request, payload, render_attempt, end):
        events.append("count")
        counts.append((payload, render_attempt, end))
        if control.count_end is not None:
            clock.now = control.count_end
        return make_observation(
            payload,
            request_id=request.request_id,
            backend_fingerprint=backend,
            capacity=capacity,
            render_attempt=render_attempt,
            prompt_tokens=capacity if len(counts) == control.oversize_at else None,
        )

    generator = _guarded_generator(
        config, observe=GatewayRenderedBudgetObserverWithEnd(observe), capacity=capacity,
        clock=clock, transport=transport,
    )
    capabilities = {Capability.STREAMING} if streaming else set()
    call = make_request(deadline=4.0).model_copy(
        update={"required_capabilities": frozenset(capabilities)})
    return SimpleNamespace(
        generator=generator, call=call, clock=clock, events=events, transport=transport,
        counts=counts, control=control, branch="open_stream" if streaming else "post_json",
    )


@pytest.mark.parametrize("decision", ["initial", "stable-retry", "changed-retry"])
def test_dispatch_follows_each_fresh_admission(adapter, decision):
    a = adapter
    checked_ends = []
    allowed = True

    def first_pre_send_failure():
        nonlocal allowed
        a.clock.now += 1.0
        allowed = decision == "stable-retry"
        a.transport.before_delivery = None
        raise TransportConnectError("synthetic pre-send failure")

    def check(end):
        a.events.append("check")
        checked_ends.append(end)
        return allowed

    retry = decision != "initial"
    changed = decision == "changed-retry"
    if retry:
        a.transport.before_delivery = first_pre_send_failure
    scope = _GuardedCompletionScope(a.call.request_id)
    with scope.activate():
        result = a.generator.generate_guarded(a.call, operation_end=110.0, dispatch_check=check)

    expected_events = ["count", "check", a.branch]
    if retry:
        expected_events += ["count", "check"]
        if not changed:
            expected_events += [a.branch]
    assert a.events == expected_events
    assert a.transport.deliveries == ([] if changed else a.transport.entries[-1:])
    assert result.attempts == (2 if retry else 1)
    assert checked_ends == [104.0] * result.attempts
    assert len({marker for _, marker, _ in a.counts}) == result.attempts
    assert all(end == 104.0 for _, _, end in a.counts)
    payload = a.counts[0][0]
    assert all(body == payload for body, _, _ in a.counts)
    assert all(entry == ("/v1/responses", payload, 104.0) for entry in a.transport.entries)
    assert result.outcome is (CompletionOutcome.FAILED if changed else CompletionOutcome.TERMINAL)
    assert result.error == (_REFUSAL if changed else None)
    assert result.text == (None if changed else _SYNTHETIC_REPLY)
    assert scope.observation is None


@pytest.mark.parametrize("boundary", ["spent-at-start", "count", "count-expiry", "retry-count"])
def test_earlier_refusal_precedes_dispatch_check(adapter, boundary):
    a = adapter
    operation_end = 100.0 if boundary == "spent-at-start" else 103.0
    if boundary == "count":
        a.control.oversize_at = 1
    if boundary == "count-expiry":
        a.control.count_end = 103.0
    if boundary == "retry-count":
        a.control.oversize_at = 2

        def pre_send_failure():
            raise TransportConnectError("synthetic pre-send failure")

        a.transport.before_delivery = pre_send_failure

    def check(end):
        a.events.append("check")
        assert end == 103.0
        return True

    result = a.generator.generate_guarded(a.call, operation_end=operation_end, dispatch_check=check)
    assert result.outcome is CompletionOutcome.FAILED
    assert a.transport.deliveries == []
    if boundary == "spent-at-start":
        assert a.events == []
        assert result.attempts is None
        assert "spent before start" in result.error
    elif boundary == "retry-count":
        assert a.events == ["count", "check", a.branch, "count"]
        assert result.attempts == 2
        assert "exceeds" in result.error
    else:
        assert a.events == ["count"]
        assert result.attempts == 1
        reason = "exceeds" if boundary == "count" else "deadline exhausted before dispatch"
        assert reason in result.error


@pytest.mark.parametrize("offset", [-0.125, 0.0, 0.125], ids=["before", "at", "after"])
@pytest.mark.parametrize("retry", [False, True], ids=["initial", "retry"])
def test_check_must_finish_strictly_before_clipped_end(adapter, offset, retry):
    a = adapter
    checked_ends = []

    def first_pre_send_failure():
        a.clock.now += 1.0
        a.transport.before_delivery = None
        raise TransportConnectError("synthetic pre-send failure")

    def check(end):
        a.events.append("check")
        checked_ends.append(end)
        if len(checked_ends) == (2 if retry else 1):
            a.clock.now = 104.0 + offset
        return True

    if retry:
        a.transport.before_delivery = first_pre_send_failure
    result = a.generator.generate_guarded(a.call, operation_end=110.0, dispatch_check=check)
    assert result.attempts == (2 if retry else 1)
    assert checked_ends == [104.0] * result.attempts
    expected_events = ["count", "check", a.branch] if retry else []
    expected_events += ["count", "check"]
    if offset < 0:
        assert a.events == [*expected_events, a.branch]
        assert a.transport.deliveries[0][2] == 104.0
        assert result.outcome is CompletionOutcome.TERMINAL
    else:
        assert a.events == expected_events
        assert a.transport.deliveries == []
        assert result.outcome is CompletionOutcome.FAILED
        assert result.error == _REFUSAL


class _Truthy:
    def __bool__(self):
        pytest.fail("the dispatch check result was coerced")


@pytest.mark.parametrize("value", [False, None, 1, _Truthy()],
                         ids=["false", "none", "one", "truthy-object"])
def test_dispatch_requires_literal_true(adapter, value):
    a = adapter

    def check(_end):
        a.events.append("check")
        return value

    result = a.generator.generate_guarded(a.call, operation_end=110.0, dispatch_check=check)
    _assert_refusal(result)
    assert a.events == ["count", "check"]


def test_noncallable_check_is_fixed_refusal(adapter):
    a = adapter
    result = a.generator.generate_guarded(a.call, operation_end=110.0, dispatch_check=True)
    _assert_refusal(result)
    assert a.events == ["count"]


@pytest.mark.parametrize("fault", [
    pytest.param(OSError("synthetic callback detail"), id="os-error"),
    pytest.param(TransportConnectError("synthetic callback detail"), id="connect"),
    pytest.param(TransportTimeoutError("synthetic callback detail", dispatched=False),
                 id="pre-send-timeout"),
    pytest.param(TransportTimeoutError("synthetic callback detail", dispatched=True),
                 id="post-send-timeout"),
    pytest.param(TransportError("synthetic callback detail", dispatched=True),
                 id="ambiguous-transport"),
])
def test_callback_fault_is_local_refusal_without_ambiguity(adapter, fault):
    a = adapter

    def check(_end):
        a.events.append("check")
        raise fault

    scope = _GuardedCompletionScope(a.call.request_id)
    with scope.activate():
        result = a.generator.generate_guarded(a.call, operation_end=110.0, dispatch_check=check)
    _assert_refusal(result)
    assert a.events == ["count", "check"]
    assert result.text is result.usage is scope.observation is None


@pytest.mark.parametrize("fault_type", [KeyboardInterrupt, SystemExit])
def test_check_interruption_preserves_identity(adapter, fault_type):
    a = adapter
    interruption = fault_type()

    def check(_end):
        a.events.append("check")
        raise interruption

    scope = _GuardedCompletionScope(a.call.request_id)
    with scope.activate(), pytest.raises(fault_type) as caught:
        a.generator.generate_guarded(a.call, operation_end=110.0, dispatch_check=check)
    assert caught.value is interruption
    assert a.events == ["count", "check"]
    assert scope.observation is None


def test_possible_delivery_observes_one_unknown_completion(adapter):
    a = adapter
    a.transport.after_delivery = TransportTimeoutError("synthetic delayed reply", dispatched=True)

    def check(_end):
        a.events.append("check")
        return True

    scope = _GuardedCompletionScope(a.call.request_id)
    with scope.activate():
        result = a.generator.generate_guarded(a.call, operation_end=110.0, dispatch_check=check)
    assert a.events == ["count", "check", a.branch]
    assert a.transport.deliveries == a.transport.entries
    assert result.outcome is CompletionOutcome.UNKNOWN_COMPLETION
    assert result.attempts == 1
    if a.branch == "post_json":
        assert scope.observation.request_id == a.call.request_id
        assert scope.observation.outcome is CompletionOutcome.UNKNOWN_COMPLETION
    else:
        assert scope.observation is None


def test_callback_is_call_local_and_ordinary_keeps_wire_and_timing(adapter):
    a = adapter

    def check(_end):
        a.events.append("check")
        return True

    checked = a.generator.generate_guarded(a.call, operation_end=110.0, dispatch_check=check)
    checked_samples = a.clock.samples
    guarded = a.generator.generate_guarded(a.call, operation_end=110.0)
    guarded_samples = a.clock.samples - checked_samples
    ordinary = a.generator.generate(a.call)

    assert a.events == ["count", "check", a.branch, "count", a.branch, a.branch]
    assert guarded_samples == 4
    assert checked_samples == guarded_samples + 1
    assert a.clock.samples - checked_samples - guarded_samples == 2
    assert checked == guarded == ordinary
    assert ordinary.outcome is CompletionOutcome.TERMINAL
    assert ordinary.attempts == 1
    assert a.transport.entries == [a.transport.entries[0]] * 3
    wire = json.loads(a.transport.entries[0][1])
    if a.branch == "open_stream":
        assert wire["stream"] is True
    else:
        assert "stream" not in wire
    assert "dispatch_check" not in wire
