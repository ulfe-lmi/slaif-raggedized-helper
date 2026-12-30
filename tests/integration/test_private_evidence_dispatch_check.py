"""Call-local evidence dispatch observations through the real Gateway adapter."""

import weakref
from types import SimpleNamespace

import pytest
from test_gateway_dispatch_check import _Clock, _SyntheticTransport
from test_gateway_rendered_budget_witness import (
    _guarded_generator,
    completed_json,
    expected_payload,
    make_config,
    make_observation,
    message_item,
)
from test_private_evidence_generation import (
    ANSWER_TEXT,
    ANSWERED_JSON,
    HISTORY,
    QUESTION,
    REQUEST_ID,
    RESERVE,
    RESPONSES_PATH,
    _rendered_request,
    _setup,
    excerpt_world,  # noqa: F401
)

from slaif_raggedized_helper import private_evidence_generation as generation
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayRenderedBudgetObserverWithEnd,
    gateway_backend_fingerprint,
)
from slaif_raggedized_helper.model_clients.guarded_completion import _GuardedCompletionScope
from slaif_raggedized_helper.model_clients.transport import (
    TransportConnectError,
    TransportTimeoutError,
)
from slaif_raggedized_helper.schema import CompletionOutcome

_OWNER_END = 110.0
_DISPATCH_END = 104.0
_ALLOWANCE = 4.0
_CAPACITY = 1024


@pytest.fixture
def answer(excerpt_world, tmp_path):  # noqa: F811
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    owner, _, _, tail, full, pack = _setup(excerpt_world, root, tmp_path)
    try:
        yield _answer_fixture(pack, tail, full)
    finally:
        owner.close()


def _answer_fixture(pack, tail, full):
    events = []
    counts = []
    checks = []
    clock = _Clock()
    transport = _SyntheticTransport(events)
    transport.response = completed_json(
        [message_item("m0", ANSWERED_JSON)],
        usage={"input_tokens": 5, "output_tokens": 1, "total_tokens": 6},
    )
    config = make_config("http://127.0.0.1:1", max_retries=1)
    request, _ = _rendered_request(QUESTION, HISTORY, tail, full)
    wire = expected_payload(request, config)
    backend = gateway_backend_fingerprint(config.route)
    control = SimpleNamespace(on_count=None, on_guard=None)

    def observe(request, payload, render_attempt, end):
        events.append("count")
        counts.append((payload, render_attempt, end))
        if control.on_count is not None:
            control.on_count()
        return make_observation(
            payload, request_id=request.request_id, backend_fingerprint=backend,
            capacity=_CAPACITY, render_attempt=render_attempt,
        )

    generator = _guarded_generator(
        config, observe=GatewayRenderedBudgetObserverWithEnd(observe),
        capacity=_CAPACITY, clock=clock, transport=transport,
    )

    def guard(stage, supplied_pack, **kwargs):
        events.append(stage)
        checks.append((stage, supplied_pack, kwargs))
        if control.on_guard is not None:
            return control.on_guard(stage)
        return True

    def generate(**options):
        kwargs = {"release_guard": guard, **options}
        return generation.generate_evidence_answer(
            question=QUESTION, history=HISTORY, pack=pack, request_id=REQUEST_ID,
            generator=generator, operation_end=_OWNER_END, output_reserve=RESERVE,
            deadline_seconds=_ALLOWANCE, clock=clock, **kwargs,
        )

    def first_pre_send_fault():
        clock.now += 1.0
        transport.before_delivery = None
        raise TransportConnectError("synthetic pre-send fault")

    return SimpleNamespace(
        events=events, counts=counts, checks=checks, clock=clock,
        control=control, transport=transport, first_pre_send_fault=first_pre_send_fault,
        pack=pack, wire=wire, excerpts=(tail, full), generate=generate,
    )


def _assert_checks(answer, *stages):
    assert [stage for stage, _, _ in answer.checks] == list(stages)
    for stage, pack, kwargs in answer.checks:
        assert pack is answer.pack
        assert kwargs == ({"dispatch_end": _DISPATCH_END} if stage == "before_dispatch" else {})


def _assert_attempts(answer, *, counts, entries, deliveries):
    assert len(answer.counts) == counts
    assert len({marker for _, marker, _ in answer.counts}) == counts
    assert all(wire == answer.wire and end == _DISPATCH_END for wire, _, end in answer.counts)
    entry = (RESPONSES_PATH, answer.wire, _DISPATCH_END)
    assert answer.transport.entries == [entry] * entries
    assert answer.transport.deliveries == [entry] * deliveries


def _assert_refusal(caught, reason):
    assert type(caught.value) is generation.EvidenceGenerationRefused
    assert caught.value.reason == reason
    assert str(caught.value) == "evidence generation refused"
    assert caught.value.__cause__ is None
    assert caught.value.__context__ is None


@pytest.mark.parametrize("retry", [False, True], ids=["first", "stable-retry"])
def test_dispatch_checks_same_pack_and_clipped_end(answer, retry):
    if retry:
        answer.transport.before_delivery = answer.first_pre_send_fault

    result = answer.generate(require_dispatch_check=True)

    attempts = 2 if retry else 1
    dispatch_events = ["count", "before_dispatch", "post_json"] * attempts
    assert answer.events == ["before_exposure", *dispatch_events, "after_completion"]
    _assert_checks(answer, "before_exposure", *(["before_dispatch"] * attempts), "after_completion")
    _assert_attempts(answer, counts=attempts, entries=attempts, deliveries=1)
    assert type(result) is generation.EvidenceAnswer
    assert result.answer == ANSWER_TEXT
    assert len(result.citations) == len(answer.excerpts)
    assert all(c.evidence is excerpt for c, excerpt in zip(result.citations, answer.excerpts))
    assert result.usage == generation.EvidenceUsageObservation(REQUEST_ID, 5, 1)
    assert result.generation_timing.is_valid_for(REQUEST_ID)


@pytest.mark.parametrize("changed", ["first-count", "before-retry"])
def test_changed_policy_refuses_dispatch(answer, changed):
    def withdraw():
        answer.control.on_guard = lambda stage: stage != "before_dispatch"

    if changed == "first-count":
        answer.control.on_count = withdraw
        prior_entries = 0
    else:
        def pre_send_fault():
            withdraw()
            answer.first_pre_send_fault()

        answer.transport.before_delivery = pre_send_fault
        prior_entries = 1

    with pytest.raises(generation.EvidenceGenerationRefused) as caught:
        answer.generate(require_dispatch_check=True)

    _assert_refusal(caught, "guard")
    prior = ["count", "before_dispatch", "post_json"] * prior_entries
    assert answer.events == ["before_exposure", *prior, "count", "before_dispatch"]
    _assert_checks(answer, "before_exposure", *(["before_dispatch"] * (1 + prior_entries)))
    _assert_attempts(answer, counts=1 + prior_entries, entries=prior_entries, deliveries=0)


@pytest.mark.parametrize("offset", [0.0, 0.125], ids=["at-cutoff", "past-cutoff"])
def test_late_positive_observation_stops_transport(answer, offset):
    def late_guard(stage):
        if stage == "before_dispatch":
            answer.clock.now = _DISPATCH_END + offset
        return True

    answer.control.on_guard = late_guard
    result = answer.generate(require_dispatch_check=True)

    assert result == generation.EvidenceProviderFailure(reason="provider-failed")
    assert answer.events == ["before_exposure", "count", "before_dispatch", "after_completion"]
    _assert_checks(answer, "before_exposure", "before_dispatch", "after_completion")
    _assert_attempts(answer, counts=1, entries=0, deliveries=0)


class _Truthy:
    def __bool__(self):
        pytest.fail("the dispatch policy result was coerced")


@pytest.mark.parametrize(
    "value", [False, None, 1, _Truthy()], ids=["false", "none", "one", "object"],
)
def test_dispatch_requires_exact_true(answer, value):
    answer.control.on_guard = lambda stage: value if stage == "before_dispatch" else True

    with pytest.raises(generation.EvidenceGenerationRefused) as caught:
        answer.generate(require_dispatch_check=True)

    _assert_refusal(caught, "guard")
    assert answer.events == ["before_exposure", "count", "before_dispatch"]
    _assert_attempts(answer, counts=1, entries=0, deliveries=0)


@pytest.mark.parametrize("fault_type", [OSError, TransportConnectError])
def test_ordinary_observation_fault_is_fixed_guard_refusal(answer, fault_type):
    fault = fault_type("synthetic observation fault")

    def faulty_guard(stage):
        if stage == "before_dispatch":
            raise fault
        return True

    answer.control.on_guard = faulty_guard
    scope = _GuardedCompletionScope(REQUEST_ID)
    with scope.activate(), pytest.raises(generation.EvidenceGenerationRefused) as caught:
        answer.generate(require_dispatch_check=True)

    _assert_refusal(caught, "guard")
    assert answer.events == ["before_exposure", "count", "before_dispatch"]
    _assert_attempts(answer, counts=1, entries=0, deliveries=0)
    assert scope.observation is None


@pytest.mark.parametrize("fault_type", [KeyboardInterrupt, SystemExit])
def test_dispatch_observation_interruption_preserves_identity(answer, fault_type):
    interruption = fault_type("synthetic interruption")

    def interrupted_guard(stage):
        if stage == "before_dispatch":
            raise interruption
        return True

    answer.control.on_guard = interrupted_guard
    scope = _GuardedCompletionScope(REQUEST_ID)
    with scope.activate(), pytest.raises(fault_type) as caught:
        answer.generate(require_dispatch_check=True)

    assert caught.value is interruption
    assert answer.events == ["before_exposure", "count", "before_dispatch"]
    _assert_attempts(answer, counts=1, entries=0, deliveries=0)
    assert scope.observation is None


@pytest.mark.parametrize("release", [True, False], ids=["released-status", "refused-release"])
def test_possible_prior_delivery_records_unknown_completion_before_release(answer, release):
    scope = _GuardedCompletionScope(REQUEST_ID)
    answer.transport.after_delivery = TransportTimeoutError("synthetic late reply", dispatched=True)

    def guard(stage):
        if stage == "after_completion":
            assert scope.observation.request_id == REQUEST_ID
            assert scope.observation.outcome is CompletionOutcome.UNKNOWN_COMPLETION
            return release
        return True

    answer.control.on_guard = guard
    with scope.activate():
        if release:
            result = answer.generate(require_dispatch_check=True)
            assert result == generation.EvidenceProviderFailure(
                reason="provider-unknown-completion")
        else:
            with pytest.raises(generation.EvidenceGenerationRefused) as caught:
                answer.generate(require_dispatch_check=True)
            _assert_refusal(caught, "release")

    assert answer.events == [
        "before_exposure", "count", "before_dispatch", "post_json", "after_completion",
    ]
    _assert_checks(answer, "before_exposure", "before_dispatch", "after_completion")
    _assert_attempts(answer, counts=1, entries=1, deliveries=1)
    assert scope.observation.outcome is CompletionOutcome.UNKNOWN_COMPLETION


@pytest.mark.parametrize("stage", ["before_exposure", "after_completion"])
def test_original_guards_still_refuse_at_their_boundaries(answer, stage):
    answer.control.on_guard = lambda observed_stage: observed_stage != stage
    with pytest.raises(generation.EvidenceGenerationRefused) as caught:
        answer.generate(require_dispatch_check=True)

    if stage == "before_exposure":
        _assert_refusal(caught, "guard")
        assert answer.events == ["before_exposure"]
        _assert_attempts(answer, counts=0, entries=0, deliveries=0)
    else:
        _assert_refusal(caught, "release")
        assert answer.events == [
            "before_exposure", "count", "before_dispatch", "post_json", "after_completion",
        ]
        _assert_attempts(answer, counts=1, entries=1, deliveries=1)


def test_standalone_guard_uses_two_stages_and_adapter_keeps_no_prior_guard(answer):
    def checked_guard(stage, pack, **kwargs):
        assert pack is answer.pack
        return True

    guard_reference = weakref.ref(checked_guard)
    result = answer.generate(require_dispatch_check=True, release_guard=checked_guard)
    assert type(result) is generation.EvidenceAnswer
    del checked_guard
    assert guard_reference() is None
    answer.events.clear()

    def legacy_guard(stage, pack):
        assert pack is answer.pack
        answer.events.append(stage)
        return True

    default = answer.generate(release_guard=legacy_guard)
    explicit = answer.generate(release_guard=legacy_guard, require_dispatch_check=False)
    assert type(default) is type(explicit) is generation.EvidenceAnswer
    assert default.answer == explicit.answer == result.answer
    assert default.usage == explicit.usage == result.usage
    assert answer.events == ["before_exposure", "count", "post_json", "after_completion"] * 2
    _assert_attempts(answer, counts=3, entries=3, deliveries=3)


@pytest.mark.parametrize("flag", [None, 0, 1, _Truthy()], ids=["none", "zero", "one", "object"])
def test_dispatch_flag_requires_exact_bool(answer, flag):
    with pytest.raises(generation.EvidenceGenerationRefused) as caught:
        answer.generate(require_dispatch_check=flag)

    _assert_refusal(caught, "request")
    assert answer.events == []
    _assert_attempts(answer, counts=0, entries=0, deliveries=0)
