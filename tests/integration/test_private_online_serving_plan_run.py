"""One approved plan through caller-held serving and quiescent settlement."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import signal
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import context_command_input
from slaif_raggedized_helper import private_online_serving_plan_run as plan_run

import test_private_online_serving_launch as checked
from test_private_online_serving_launch import (  # noqa: F401
    declaration, retained_proof_world, search_owner_world, short_titled_product, support_world,
)
from test_private_online_serving_plan import _wire, _write, plan_input  # noqa: F401
from test_private_online_serving_plan_answer import OWNER, answer_plan  # noqa: F401
from test_private_online_serving_plan_journey import journey  # noqa: F401
from test_private_online_serving_plan_supply import (  # noqa: F401
    app_data, approved_supply, checked_supply, dual, lease_world,
)
from test_private_online_serving_supply_journey import _scoped_search

Outcome = plan_run.ServingSupplyLifetimeOutcome
_CUSTODIES = ("search_store_custody", "answer_store_custody", "span_store_custody")


def _dormant(*args, **kwargs):
    pytest.fail("the bounded case reached a dormant operation")


def _inputs(fixture, end, sequence):
    return dict(startup_end=end, gateway_count=fixture.gateway_count, count_sequence=sequence)


def _holders(supply):
    return {name: getattr(supply, name) for name in _CUSTODIES}


def test_approved_plan_answers_through_the_owner_and_confirms_clean_stop(
    answer_plan, monkeypatch,  # noqa: F811
):
    fixture = answer_plan
    owner = plan_run.ServingPlanRunOwner()
    end = time.monotonic() + 28.0
    inputs = _inputs(fixture, end, fixture.count_evidence)
    prepare = plan_run.plan_supply.prepare_approved_serving_supply
    run = plan_run.lifetime.run_serving_operator_supply
    release = plan_run.lifetime.release_serving_operator_supply
    release_owner = plan_run.supply_release._release_owner
    support = checked.checked_fixture
    transport = fixture.retained["transport"]
    prior_results = set(transport.results(OWNER))
    support._prefer_fixture_document(fixture.retained["collaborator"],
                                    fixture.retained["transport"], "Data Titre")
    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)
    events, released = [], []
    assert owner.pending_supply is None and owner.reconcile() is False

    def observe_prepare(path, pin, **kwargs):
        assert path is fixture.path and pin is fixture.pin
        for name, value in inputs.items():
            assert kwargs[name] is value
        assert events == []
        supply = prepare(path, pin, **kwargs)
        assert type(supply) is plan_run.PreparedServingOperatorSupply
        fixture.cleanup.callback(supply.startup_rerank.client.close)
        assert owner.pending_supply is None
        assert not fixture.evidence_counts and not fixture.rendered
        events.append(("prepare", supply))
        return supply

    def observe_run(supply):
        assert supply is owner.pending_supply is events[0][1]
        fixture.prepared = supply.prepared
        fixture.bundle = supply.prepared.resources
        fixture.holders = _holders(supply)
        fixture.deps = {"span_store_custody": supply.span_store_custody}
        fixture.startup = fixture.bundle.startup_resources.resources
        assert fixture.bundle.prepared.startup_end is supply.prepared.inventory.end is end
        assert fixture.startup.pair.end is fixture.startup.resident.end is end
        assert supply.count_sequence is inputs["count_sequence"]
        assert fixture.startup.resident.encoder is None
        fixture.state = checked._observe_checked_answer_launch(
            fixture, monkeypatch, single_request=support._question(),
        )
        bootstrap = checked.launch.process.pol.bootstrap_private_listener

        def listen(*args):
            listener = bootstrap(*args)
            host, port = listener.getsockname()
            assert host == "127.0.0.1" and port > 0
            return listener

        monkeypatch.setattr(checked.launch.process.pol, "bootstrap_private_listener", listen)
        result = run(supply)
        assert (result.kind, result.reason) == (checked.launch.process.KIND_STOPPED, None)
        events.append(("stop", supply))
        return result

    def observe_release(supply):
        assert events == [("prepare", supply), ("stop", supply)]
        assert supply is owner.pending_supply
        listener, = fixture.state.listeners
        assert listener.fileno() == -1
        assert fixture.state.listener_closes == [(listener, None)]
        assert tuple(signal.getsignal(number) for number in checked._SIGNALS) == dispositions
        with ThreadPoolExecutor(max_workers=1) as pool:
            assert pool.submit(owner.run, fixture.path, fixture.pin, **inputs).result(2) is (
                Outcome.REFUSED
            )
            assert pool.submit(owner.reconcile).result(2) is False
        result = release(supply)
        assert result is True
        events.append(("release", supply))
        return result

    def observe_release_owner(resource):
        released.append(resource)
        return release_owner(resource)

    monkeypatch.setattr(plan_run.plan_supply, "prepare_approved_serving_supply", observe_prepare)
    monkeypatch.setattr(plan_run.lifetime, "run_serving_operator_supply", observe_run)
    monkeypatch.setattr(plan_run.lifetime, "release_serving_operator_supply", observe_release)
    monkeypatch.setattr(plan_run.supply_release, "_release_owner", observe_release_owner)
    assert owner.run(fixture.path, fixture.pin, **inputs) is Outcome.CLEAN_STOP
    supply = events[0][1]
    assert events == [("prepare", supply), ("stop", supply), ("release", supply)]
    assert released == [*fixture.holders.values(), fixture.startup.pair, fixture.startup.resident]
    assert owner.pending_supply is None
    assert fixture.startup.resident.encoder._state == "closed"
    assert fixture.bundle.slots._active == fixture.bundle.slots._answer_active == 0
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in fixture.holders.values())
    for pair in fixture.state.pairs:
        checked._assert_pair_closed(pair)
    ((stream, request_id, operation_end),) = fixture.state.connections
    assert stream.fileno() == -1 and operation_end is not end
    assert fixture.state.pairs[1].end is fixture.state.deliveries[0] is operation_end
    answer, = fixture.state.responses
    assert answer["status"] == "answered" and answer["request_id"] == request_id
    block = fixture.world["data_block"]
    assert fixture.evidence_counts == [(((block.text,),), len(block.text))]
    (body, count), = fixture.rendered
    provider_request, = fixture.gateway_server.requests
    assert body == provider_request.body and count == (len(body) + 3) // 4
    assert set(transport.results(OWNER)) - prior_results == {request_id}
    assert transport.live_operations() == ()
    assert all(path.read_bytes() == initial for path, initial in fixture.checked_files.items())
    monkeypatch.setattr(plan_run.supply_release, "release_serving_operator_supply", _dormant)
    assert owner.reconcile() is owner.reconcile() is True
    assert owner.run(fixture.path, fixture.pin, **inputs) is Outcome.REFUSED
    assert len(events) == 3


@pytest.mark.parametrize("case", ["pending", "interrupted"])
def test_owner_reconciles_the_original_quiescent_search_pair(
    journey, monkeypatch, case,  # noqa: F811
):
    owner = plan_run.ServingPlanRunOwner()
    end = time.monotonic() + 28.0
    inputs = _inputs(journey, end, _dormant)
    run = plan_run.lifetime.run_serving_operator_supply
    release = plan_run.supply_release.release_serving_operator_supply
    attempts = []

    def observe_run(supply):
        assert supply is owner.pending_supply
        journey.supply = supply
        journey.cleanup.callback(supply.startup_rerank.client.close)
        journey.launch = SimpleNamespace(
            prepared=supply.prepared, gateway=supply.startup_gateway, rerank=supply.startup_rerank,
            holders=_holders(supply), world=journey.world, fx=journey.fx, cleanup=journey.cleanup,
        )
        journey.state = checked._observe_launch(
            journey.launch, monkeypatch, [_scoped_search()], case,
        )
        journey.state.hold_pending = True
        return run(supply)

    def observe_release(supply):
        assert supply is owner.pending_supply is journey.supply
        state = journey.state
        primary = state.fault if case == "interrupted" else None
        checked._assert_cleanup(state, journey.launch, primary)
        original_pair = state.pairs[1]
        assert supply.search_store_custody.pair is original_pair
        assert owner.reconcile() is False
        attempts.append((supply, original_pair))
        return release(supply)

    monkeypatch.setattr(plan_run.lifetime, "run_serving_operator_supply", observe_run)
    monkeypatch.setattr(plan_run.lifetime, "release_serving_operator_supply", observe_release)
    monkeypatch.setattr(plan_run.supply_release, "release_serving_operator_supply", observe_release)
    if case == "interrupted":
        with pytest.raises(KeyboardInterrupt) as caught:
            owner.run(journey.path, journey.pin, **inputs)
        assert caught.value is journey.state.fault
    else:
        assert owner.run(journey.path, journey.pin, **inputs) is Outcome.CLEANUP_UNCONFIRMED
        assert journey.state.entry_result.kind == checked.launch.process.KIND_STOPPED
    supply = owner.pending_supply
    startup_pair, search_pair = journey.state.pairs
    assert startup_pair.end is end
    assert search_pair.end is journey.state.accepted[0][2]
    assert attempts == [(supply, search_pair)]
    assert search_pair.original._closed and not search_pair.derived._closed
    assert repr(owner) == "ServingPlanRunOwner(<redacted>)"
    monkeypatch.setattr(plan_run.plan_supply, "prepare_approved_serving_supply", _dormant)
    monkeypatch.setattr(plan_run.lifetime, "run_and_release_serving_supply", _dormant)
    assert owner.run(journey.path, journey.pin, **inputs) is Outcome.REFUSED
    assert owner.reconcile() is False
    assert attempts == [(supply, search_pair)] * 2 and owner.pending_supply is supply
    journey.state.hold_pending = False
    assert owner.reconcile() is True
    assert attempts == [(supply, search_pair)] * 3 and owner.pending_supply is None
    assert owner.reconcile() is True and len(attempts) == 3
    checked._assert_pair_closed(startup_pair)
    checked._assert_pair_closed(search_pair)
    assert len(journey.state.accepted) == 1
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in journey.launch.holders.values())


@pytest.mark.parametrize("case", ["spent", "nonfinite", "wrong-pin", "unavailable", "foreign",
                                  "ordinary", "interrupted"])
def test_preparation_refusals_leave_serving_and_release_dormant(
    plan_input, monkeypatch, capsys, caplog, case,  # noqa: F811
):
    owner = plan_run.ServingPlanRunOwner()
    path, row = plan_input
    pin = _write(path, _wire(row))
    end = time.monotonic() + 15.0
    if case == "spent":
        end = time.monotonic()
    elif case == "nonfinite":
        end = float("inf")
    elif case == "wrong-pin":
        pin = "0" * 64
    path_text = str(path)
    count = plan_run.GatewayTextCountDeclaration("route", "runtime", "tokenizer", "template",
                                                 512, 16_384, _dormant)
    actual = plan_run.plan_supply.prepare_approved_serving_supply
    calls = []
    marker = "synthetic non-authoritative stage marker"
    interruption = KeyboardInterrupt(marker)

    def prepare(original_path, original_pin, **kwargs):
        assert original_path is path_text and original_pin is pin
        assert kwargs["startup_end"] is end
        assert kwargs["gateway_count"] is count and kwargs["count_sequence"] is _dormant
        calls.append(case)
        if case == "foreign":
            return SimpleNamespace(prepared=None)
        if case == "unavailable":
            return checked._fixed_setup()
        if case == "ordinary":
            raise OSError(marker)
        if case == "interrupted":
            raise interruption
        assert case == "wrong-pin"
        return actual(original_path, original_pin, **kwargs)

    monkeypatch.setattr(plan_run.plan_supply, "prepare_approved_serving_supply", prepare)
    monkeypatch.setattr(plan_run.plan_supply.plan_file, "_decode", _dormant)
    monkeypatch.setattr(plan_run.plan_supply.annotation_authority,
                        "read_approved_serving_annotation_authority", _dormant)
    monkeypatch.setattr(plan_run.lifetime, "run_and_release_serving_supply", _dormant)
    monkeypatch.setattr(plan_run.supply_release, "release_serving_operator_supply", _dormant)
    inputs = dict(startup_end=end, gateway_count=count, count_sequence=_dormant)
    if case == "interrupted":
        with pytest.raises(KeyboardInterrupt) as caught:
            owner.run(path_text, pin, **inputs)
        assert caught.value is interruption
    else:
        result = owner.run(path_text, pin, **inputs)
        assert result is Outcome.REFUSED and marker not in repr(result)
    assert owner.run(path_text, pin, **inputs) is Outcome.REFUSED
    assert calls == ([] if case in ("spent", "nonfinite") else [case])
    assert owner.pending_supply is None and owner.reconcile() is True
    captured = capsys.readouterr()
    assert (captured.out, captured.err, caplog.text) == ("", "", "")


@pytest.mark.parametrize("case", ["clean", "uncertain", "interrupted", "ordinary"])
def test_end_spent_after_preparation_settles_without_dispatch(
    approved_supply, monkeypatch, case,  # noqa: F811
):
    fixture = approved_supply
    owner = plan_run.ServingPlanRunOwner()
    end = fixture.arguments["startup_end"]
    prepare = plan_run.plan_supply.prepare_approved_serving_supply
    release = plan_run.supply_release.release_serving_operator_supply
    fault = KeyboardInterrupt("bounded quiescent release interruption")
    attempts = []
    prepared = None

    def prepare_then_expire(*args, **kwargs):
        nonlocal prepared
        prepared = prepare(*args, **kwargs)
        assert type(prepared) is plan_run.PreparedServingOperatorSupply
        monkeypatch.setattr(context_command_input, "time", SimpleNamespace(monotonic=lambda: end))
        return prepared

    def observe_release(supply):
        assert supply is owner.pending_supply is prepared
        assert owner.reconcile() is False
        attempts.append(supply)
        if len(attempts) == 1:
            if case == "uncertain":
                return False
            if case == "interrupted":
                raise fault
            if case == "ordinary":
                raise OSError("synthetic non-authoritative cleanup marker")
        return release(supply)

    monkeypatch.setattr(plan_run.plan_supply, "prepare_approved_serving_supply",
                        prepare_then_expire)
    monkeypatch.setattr(plan_run.lifetime, "run_and_release_serving_supply", _dormant)
    monkeypatch.setattr(plan_run.supply_release, "release_serving_operator_supply", observe_release)
    if case == "interrupted":
        with pytest.raises(KeyboardInterrupt) as caught:
            owner.run(str(fixture.path), fixture.pin, **fixture.arguments)
        assert caught.value is fault
    else:
        outcome = Outcome.REFUSED if case == "clean" else Outcome.CLEANUP_UNCONFIRMED
        assert owner.run(str(fixture.path), fixture.pin, **fixture.arguments) is outcome
    assert attempts == [prepared] and fixture.counted == []
    assert owner.pending_supply is (None if case == "clean" else prepared)
    assert owner.reconcile() is owner.reconcile() is True
    assert owner.pending_supply is None
    assert attempts == [prepared] * (1 if case == "clean" else 2)


def test_prepared_run_refusal_keeps_the_confirmed_release(journey, monkeypatch):  # noqa: F811
    owner = plan_run.ServingPlanRunOwner()
    release = plan_run.lifetime.release_serving_operator_supply
    calls = []
    counted = []

    def count_bytes(payload):
        counted.append(payload)
        _dormant()

    def refuse(supply):
        assert supply is owner.pending_supply
        calls.append(("refusal", supply))
        return checked._fixed_setup()

    def confirm(supply):
        assert supply is owner.pending_supply
        assert calls == [("refusal", supply)]
        calls.append(("release", supply))
        return release(supply)

    monkeypatch.setattr(checked.launch, "run_private_serving_launch", _dormant)
    monkeypatch.setattr(checked.launch.process.pol, "bootstrap_private_listener", _dormant)
    monkeypatch.setattr(plan_run.lifetime, "run_serving_operator_supply", refuse)
    monkeypatch.setattr(plan_run.lifetime, "release_serving_operator_supply", confirm)
    monkeypatch.setattr(plan_run.supply_release, "release_serving_operator_supply", _dormant)
    inputs = _inputs(journey, time.monotonic() + 28.0, _dormant)
    inputs["gateway_count"] = replace(journey.gateway_count, count_bytes=count_bytes)
    assert owner.run(journey.path, journey.pin, **inputs) is Outcome.REFUSED
    assert owner.pending_supply is None and owner.reconcile() is True
    assert [action for action, _ in calls] == ["refusal", "release"]
    assert counted == []
